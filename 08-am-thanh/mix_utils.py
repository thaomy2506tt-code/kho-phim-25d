# -*- coding: utf-8 -*-
"""mix_utils — Hàm trộn âm chuẩn xưởng Xứ Mực (48 kHz stereo, BGM ~40%, −14 LUFS, TP ≤ −1.2 dBFS).

Giúp mọi build_mix_epXX.py (Tập 03 → 50) chỉ cần ~30 dòng khai báo timeline + SFX cue.
"""
import json, os, subprocess, tempfile
import numpy as np

SR = 48000
BGM_RMS_PRE_DB = -17.5
DUCK_MUSIC = 0.35
DYN_SEP_DB = 8.0


def load_pcm_mono(path, sr=SR):
    """Giải mã mọi file audio (mp3/wav) sang float32 mono 48kHz qua ffmpeg."""
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", path,
           "-f", "s16le", "-acodec", "pcm_s16le", "-ac", "1", "-ar", str(sr), "-"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def place_mono(buf, clip, t_sec, gain=1.0):
    """Đặt SFX/voice mono vào buffer tại mốc giây tuyệt đối t_sec."""
    i0 = int(round(float(t_sec) * SR))
    if i0 >= buf.size or i0 + clip.size <= 0:
        return
    s0 = max(0, -i0)
    d0 = max(0, i0)
    n = min(clip.size - s0, buf.size - d0)
    buf[d0:d0 + n] += clip[s0:s0 + n] * float(gain)


def set_rms_db(x, target_db):
    rms = float(np.sqrt(np.mean(x * x) + 1e-12))
    target = 10.0 ** (target_db / 20.0)
    return x * (target / rms)


def duck_envelope(voice_mono, duck_floor=DUCK_MUSIC, att_ms=45, rel_ms=260):
    """Envelope ducking mượt theo năng lượng giọng đọc."""
    win = int(SR * 0.02)
    if voice_mono.size == 0:
        return np.ones(0, dtype=np.float32)
    env = np.convolve(np.abs(voice_mono), np.ones(win, dtype=np.float32) / win, mode="same")
    speaking = (env > 0.018).astype(np.float32)
    a = np.exp(-1.0 / max(1.0, SR * att_ms / 1000.0))
    r = np.exp(-1.0 / max(1.0, SR * rel_ms / 1000.0))
    out = np.empty_like(speaking)
    cur = 1.0
    for i in range(speaking.size):
        tgt = duck_floor if speaking[i] > 0.5 else 1.0
        coef = a if tgt < cur else r
        cur = coef * cur + (1.0 - coef) * tgt
        out[i] = cur
    return out


def write_wav_stereo(path, mono_or_stereo):
    arr = np.asarray(mono_or_stereo, dtype=np.float32)
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=1)
    arr = np.clip(arr, -0.99, 0.99)
    pcm = (arr * 32767.0).astype(np.int16)
    import wave
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def loudnorm_two_pass(in_wav, out_wav, target_i=-14.0, target_tp=-1.2, lra=11.0):
    """Chuẩn hóa EBU R128 2-pass thật bằng FFmpeg."""
    p1 = subprocess.run(
        ["ffmpeg", "-hide_banner", "-y", "-i", in_wav,
         "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA={lra}:print_format=json",
         "-f", "null", "-"],
        capture_output=True, text=True, check=True
    )
    txt = p1.stderr
    js = txt[txt.rfind("{"):txt.rfind("}") + 1]
    stats = json.loads(js)
    filt = (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA={lra}"
        f":measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
        f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
        f":offset={stats['target_offset']}:linear=true"
    )
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", in_wav,
         "-af", filt, "-ar", str(SR), "-ac", "2", out_wav],
        check=True
    )
    return stats


def save_cue_sheet(path, total, bgm_theme, sfx_cues, notes=""):
    data = {
        "total_sec": float(total),
        "bgm_theme": bgm_theme,
        "bgm_rms_pre_db": BGM_RMS_PRE_DB,
        "duck_music": DUCK_MUSIC,
        "dyn_sep_db": DYN_SEP_DB,
        "sfx_count": len(sfx_cues),
        "sfx_cues": [{"t": round(float(t), 3), "name": nm, "gain": round(float(g), 3)} for t, nm, g in sfx_cues],
        "notes": notes,
    }
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)

# -*- coding: utf-8 -*-
"""Build audio narration cho phim XỨ MỰC (ST1M) tập 01 — v3 (143.20s, 35 shot).

- edge-tts 7.4.2, voice vi-VN-NamMinhNeural. Cache key = md5(text|rate|pitch|volume)[:12].mp3.
  Nếu cache đã có → dùng ngay, KHÔNG gọi mạng. Chỉ gọi mạng khi thật thiếu cache.
- Người dẫn chuyện (N): rate +8%, pitch -3Hz, volume +5%.
- Câu Vối nói (V): rate +10%, pitch +20Hz, volume +15%. (V chỉ ở 7 dòng: L06,L11,L16,L21,L25,L30,L32)
- Whisper "Vối…" ở shot 1: rate +4%, pitch -4Hz, volume -6%, đặt t=0.45.
- Mỗi clip: cắt khoảng lặng đầu/đuôi (giữ ~0.03s trước tiếng + 0.12s sau tiếng) để lời nói
  vào đúng nhịp phụ đề; câu dài hơn khung: tăng rate (tối đa +16%) theo độ dài tiếng nói thật.
- Trộm theo mốc thời gian tuyệt đối bằng adelay + amix (KHÔNG concat các clip đã delay).
Kết quả: 08-am-thanh/narration.mp3 (dài đúng 143.20s) + clips/line_XX.mp3 + narration_timing.json.
Lưu ý: dòng CTA mới ở S35 ("Theo dõi để xem tập tiếp nhé") dùng giọng người dẫn chuyện (N)
và đã có sẵn file TTS trong 08-am-thanh/tts_cache/ để chạy offline.
"""
import os
import sys
import json
import math
import shutil
import subprocess

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "07-render")):
    if p not in sys.path:
        sys.path.insert(0, p)
import timeline_v3 as TL   # ← nguồn sự thật thời gian v3 (TOTAL=143.20, LINES, NFRAMES)
sys.path.insert(0, os.path.join(ROOT, "08-am-thanh"))
import ttslib

OUT = os.path.join(ROOT, "08-am-thanh")
CLIPS = os.path.join(OUT, "clips")
os.makedirs(CLIPS, exist_ok=True)
FF = "ffmpeg"
SR = 48000
TOTAL = float(TL.TOTAL)   # 143.20s (S35 nới 137.20–143.20)
WHISPER_T = 0.45
WHISPER_GAIN = 0.55

# Dòng Vối nói (1-based theo STATE): 6,11,16,21,25,30,32 → 0-based:
VOI_INDICES = {5, 10, 15, 20, 24, 29, 31}


def role_params(text, is_voi):
    """Người dẫn chuyện: trầm, chậm nhẹ. Câu của Vối: trẻ hơn, nhanh hơn, to hơn."""
    if is_voi:
        return dict(rate="+10%", pitch="+20Hz", volume="+15%")
    return dict(rate="+8%", pitch="-3Hz", volume="+5%")


def synth_robust(text, params, tries=3, sleep=0.7):
    """TTS service hay ngắt quãng: thử đúng role trước, rồi fallback nhẹ.
    Nếu cache đã có (ttslib.synthesize kiểm tra trước) → trả về ngay, không gọi mạng."""
    primary = dict(params)
    variants = [primary]
    if primary.get("volume") != "+0%":
        variants.append({**primary, "volume": "+0%"})
    if primary.get("rate") != "+8%":
        variants.append({**primary, "rate": "+8%"})
    variants.append(dict(rate="+8%", pitch=primary.get("pitch", "+0Hz"), volume="+0%"))
    variants.append(dict())
    seen = set()
    last_err = None
    for v in variants:
        key = (v.get("rate"), v.get("pitch"), v.get("volume"))
        if key in seen:
            continue
        seen.add(key)
        try:
            p, d = ttslib.synthesize(text, tries=tries, sleep=sleep, **v)
            if v != primary:
                print("  [fallback TTS] %s -> %s" % (primary, v), flush=True)
            return p, d, v
        except Exception as e:  # service ngắt quãng
            last_err = e
            print("  [TTS fail] %s | %s" % (v, str(e)[:90]), flush=True)
    raise RuntimeError("TTS thất bại cho %r: %s" % (text, last_err))


def _rate_pct(rate_str):
    try:
        return int(str(rate_str).strip().rstrip("%").replace("+", ""))
    except Exception:
        return 8


def decode_audio(path):
    raw = subprocess.check_output(
        [FF, "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"])
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def speech_span(x, win=0.02, rel=0.05, floor=0.004, pre=0.03, post=0.12):
    """Khoảng [bắt đầu, kết thúc] của tiếng nói thật trong file TTS (bỏ lặng đầu/đuôi)."""
    w = int(win * SR)
    n = len(x) // w
    if n == 0:
        return 0.0, len(x) / SR
    rms = np.sqrt(np.mean(x[:n * w].reshape(n, w) ** 2, axis=1) + 1e-12)
    th = max(floor, rel * float(rms.max()))
    idx = np.where(rms > th)[0]
    if len(idx) == 0:
        return 0.0, len(x) / SR
    st = max(0.0, idx[0] * win - pre)
    en = min(len(x) / SR, (idx[-1] + 1) * win + post)
    return st, en


def trim_compress(x, win=0.02, rel=0.05, floor=0.004, pre=0.03, post=0.12,
                  min_gap=0.24, keep_gap=0.12, merge_gap=0.07):
    """Cắt lặng đầu/đuôi + nén các khoảng lặng nội bộ dài về keep_gap."""
    w = int(win * SR)
    n = len(x) // w
    if n == 0:
        return x.astype(np.float64)
    rms = np.sqrt(np.mean(x[:n * w].reshape(n, w) ** 2, axis=1) + 1e-12)
    th = max(floor, rel * float(rms.max()))
    on = rms > th
    segs = []
    s = None
    for i, v in enumerate(on):
        if v and s is None:
            s = i
        elif (not v) and s is not None:
            segs.append([s * win, i * win])
            s = None
    if s is not None:
        segs.append([s * win, n * win])
    if not segs:
        return x.astype(np.float64)
    merged = [segs[0]]
    for a, b in segs[1:]:
        if a - merged[-1][1] < merge_gap:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    if len(merged) > 1:
        merged = [sg for sg in merged if sg[1] - sg[0] >= 0.04] or merged
    x = x.astype(np.float64)
    pieces = []
    i0 = max(0, int(round((merged[0][0] - pre) * SR)))
    for k, (a, b) in enumerate(merged):
        ia = int(round(a * SR))
        ib = min(len(x), int(round(b * SR)))
        pieces.append(x[i0:ib])
        if k + 1 < len(merged):
            gap = merged[k + 1][0] - b
            if gap > min_gap:
                i0 = int(round((merged[k + 1][0] - keep_gap) * SR))
                i0 = max(int(round(b * SR)), i0)
            else:
                i0 = int(round(b * SR))
    y = np.concatenate(pieces)
    tail = int(round(post * SR))
    if len(y) < tail or merged[-1][1] < len(x) / SR - 0.001:
        pass
    return y


def encode_from_array(y, out, dur):
    dur = max(0.05, min(dur, len(y) / SR))
    af = "afade=t=in:st=0:d=0.012"
    if dur > 0.12:
        af += ",afade=t=out:st=%.3f:d=0.04" % (dur - 0.04)
    data = np.ascontiguousarray(y[:int(round(dur * SR))], dtype=np.float32).tobytes()
    subprocess.run([FF, "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                    "-i", "-", "-af", af, "-c:a", "libmp3lame", "-q:a", "3", out],
                   input=data, check=True)


def atempo_compress(y, factor):
    """Nén thời gian offline bằng ffmpeg atempo (giữ cao độ); factor > 1 = nhanh hơn."""
    if factor <= 1.0005:
        return y
    data = np.ascontiguousarray(y, dtype=np.float32).tobytes()
    af = "atempo=%.6f" % factor
    p = subprocess.run([FF, "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                        "-i", "-", "-af", af, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                       input=data, capture_output=True)
    if p.returncode != 0 or len(p.stdout) == 0:
        return y
    return np.frombuffer(p.stdout, dtype=np.float32).astype(np.float64)


def fit_line(idx, text, t0, t1):
    """v3 offline: decode cache TTS + trim_compress; nếu dài hơn khung → nén atempo (KHÔNG gọi mạng)."""
    window = t1 - t0
    is_voi = idx in VOI_INDICES
    primary = role_params(text, is_voi)
    p, d, used = synth_robust(text, primary)
    y = trim_compress(decode_audio(p))
    vdur = len(y) / SR
    orig_rate = used.get("rate", "")
    atempo = 1.0
    target = max(0.30, window - 0.06)
    if vdur > window - 0.02:
        atempo = min(1.8, vdur / target)
        y = atempo_compress(y, atempo)
        vdur = len(y) / SR
    cut = False
    if vdur > window:
        vdur = window
        cut = True
    out = os.path.join(CLIPS, "line_%02d.mp3" % (idx + 1))
    encode_from_array(y, out, vdur)
    return dict(idx=idx + 1, text=text, t0=t0, t1=t1, window=round(window, 3),
                dur=round(vdur, 3), mrate=used.get("rate", ""), mpitch=used.get("pitch", ""),
                mvol=used.get("volume", ""), orig_rate=orig_rate,
                is_voi=is_voi, atempo=round(atempo, 3),
                fallback=(used != primary), cut=cut, out=out)


def make_whisper():
    """Whisper 'Vối…' rất khẽ ở shot 1 (bắt đầu ~0.45s), cắt lặng đầu/đuôi."""
    p, d, used = synth_robust("Vối…", dict(rate="+4%", pitch="-4Hz", volume="-6%"))
    y = trim_compress(decode_audio(p))
    vdur = min(len(y) / SR, 0.9)
    out = os.path.join(CLIPS, "whisper_trimmed.mp3")
    encode_from_array(y, out, vdur)
    return out, round(vdur, 3), used


def main():
    infos = []
    for idx, (t0, t1, text) in enumerate(TL.LINES):
        info = fit_line(idx, text, t0, t1)
        infos.append(info)
        flag = (" FALLBACK" if info["fallback"] else "") + (" CUT" if info["cut"] else "")
        print("line %02d t=[%.2f,%.2f] win=%.2f speech=%.3fs %-5s%s | %s" %
              (info["idx"], t0, t1, info["window"], info["dur"], info["mrate"], flag, text),
              flush=True)
    clips = [(info["out"], info["t0"], "line%02d" % info["idx"], 1.0) for info in infos]
    clips.sort(key=lambda c: c[1])

    n = len(clips)
    parts = []
    for i, (p, st, _, gain) in enumerate(clips):
        g = "" if gain == 1.0 else "volume=%.2f," % gain
        parts.append("[%d:a]aresample=48000,%sadelay=delays=%d:all=1[v%d]" %
                     (i, g, int(round(st * 1000)), i))
    mix_in = "".join("[v%d]" % i for i in range(n))
    fc = ";".join(parts) + ";" + mix_in + \
        "amix=inputs=%d:duration=longest:dropout_transition=0:normalize=0[mix];" % n + \
        "[mix]alimiter=limit=0.97:level=false,apad=whole_dur=%.1f,atrim=0:%.1f[out]" % (TOTAL, TOTAL)
    cmd = [FF, "-y", "-v", "error"]
    for p, _, _, _ in clips:
        cmd += ["-i", p]
    out_mp3 = os.path.join(OUT, "narration.mp3")
    cmd += ["-filter_complex", fc, "-map", "[out]",
            "-c:a", "libmp3lame", "-q:a", "2", out_mp3]
    subprocess.run(cmd, check=True)
    dur = ttslib._dur(out_mp3)
    print("saved %s (%.3fs, %d clips)" % (out_mp3, dur or -1, n), flush=True)

    with open(os.path.join(OUT, "narration_timing.json"), "w", encoding="utf-8") as f:
        json.dump({"total": TOTAL, "lines": infos}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

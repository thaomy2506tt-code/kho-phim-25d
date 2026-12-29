# -*- coding: utf-8 -*-
"""Trộn âm thanh Tập 02 (113.22s): ep02_narration.mp3 + BGM ~40% + SFX/foley đồng bộ -> master.wav (-14 LUFS)."""
import subprocess
import sys
import numpy as np
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = 48000
DUR = 113.22
N = int(round(SR * DUR))
FF = "ffmpeg"


def read_wav_stereo(path):
    raw = subprocess.check_output([FF, "-v", "error", "-i", str(path), "-f", "f32le", "-acodec", "pcm_f32le", "-ar", str(SR), "-ac", "2", "-"])
    y = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    if len(y) < N:
        y = np.vstack([y, np.zeros((N - len(y), 2), dtype=np.float64)])
    return y[:N]


def _add(buf, sig, t_sec, gain=1.0, pan=0.0):
    i0 = int(round(t_sec * SR))
    if i0 >= N or i0 < 0:
        return
    n = min(len(sig), N - i0)
    l_g = gain * (1.0 - max(0.0, pan))
    r_g = gain * (1.0 + min(0.0, pan))
    buf[i0:i0 + n, 0] += sig[:n] * l_g
    buf[i0:i0 + n, 1] += sig[:n] * r_g


def _sfx_chop(rng):
    n = int(0.14 * SR)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * (170 - 110 * t / 0.14) * t) * np.exp(-t * 32)
    click = rng.normal(0, 1, n) * np.exp(-t * 55) * 0.45
    return thump + click


def _sfx_snap(rng):
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    return (rng.normal(0, 1, n) * np.exp(-t * 28) * 0.7 +
            np.sin(2 * np.pi * 620 * t) * np.exp(-t * 45) * 0.45)


def _sfx_slap(rng):
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (280 - 190 * t / 0.16) * t) * np.exp(-t * 26) * 0.8 +
            rng.normal(0, 1, n) * np.exp(-t * 40) * 0.5)


def _sfx_sizzle(rng, dur=1.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.sin(np.pi * t / dur) ** 0.7
    noise = rng.normal(0, 1, n)
    # simple high-pass via diff
    hp = np.concatenate([[0.0], np.diff(noise)])
    return hp * env * 0.35


def _sfx_clink():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1950 * t) * np.exp(-t * 14) * 0.45 +
            np.sin(2 * np.pi * 2980 * t) * np.exp(-t * 20) * 0.30)


def _sfx_gear(rng, dur=2.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    pulse = (np.sin(2 * np.pi * 7.5 * t) > 0.6).astype(np.float64)
    return pulse * (np.sin(2 * np.pi * 165 * t) * 0.25 + rng.normal(0, 0.15, n)) * np.sin(np.pi * t / dur)


def _sfx_page(rng):
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    return np.concatenate([[0.0], np.diff(rng.normal(0, 1, n))]) * np.sin(np.pi * t / 0.28) * 0.25


def _sfx_drop():
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    freq = 420 + 680 * (t / 0.25) ** 1.4
    return np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 18) * 0.45


def build_sfx():
    rng = np.random.default_rng(2026)
    sfx = np.zeros((N, 2), dtype=np.float64)
    # Lật sách S02 & S12
    _add(sfx, _sfx_page(rng), 7.1, 0.55)
    _add(sfx, _sfx_page(rng), 105.0, 0.55)
    # Chế rìu cốp S03
    _add(sfx, _sfx_chop(rng), 13.1, 0.65)
    # Chặt cây 4 nhịp cộp + rìu gãy rắc S04
    for ht in (19.16, 19.96, 20.76, 21.56):
        _add(sfx, _sfx_chop(rng), ht, 0.65, pan=0.2)
    _add(sfx, _sfx_snap(rng), 25.56, 0.72, pan=0.1)
    # Bầy ếch quật lưỡi bốp S06
    for bt in (38.8, 39.6, 40.9, 42.1, 43.4, 44.8):
        _add(sfx, _sfx_slap(rng), bt, 0.52, pan=float(rng.uniform(-0.35, 0.35)))
    # Tách nhóm lửa + xèo nướng chân ếch S08
    _add(sfx, _sfx_clink(), 61.5, 0.55)
    _add(sfx, _sfx_sizzle(rng, 1.4), 62.7, 0.55)
    # Gõ đá vàng keng S10
    for kt in (82.9, 83.8, 84.7, 85.6):
        _add(sfx, _sfx_clink(), kt, 0.55, pan=0.2)
    # Bánh răng Máy Khoa Học S11
    _add(sfx, _sfx_gear(rng, 2.4), 90.0, 0.45, pan=0.25)
    # Giọt mực kết S13
    _add(sfx, _sfx_drop(), 109.9, 0.55)
    return sfx


def main():
    nar_path = HERE / "ep02_narration.mp3"
    bgm_wav = HERE / "music" / "original" / "xu-muc-tap02-bgm.wav"
    if not bgm_wav.exists():
        bgm_mp3 = HERE / "music" / "original" / "xu-muc-tap02-bgm.mp3"
        subprocess.run([sys.executable, str(HERE / "compose_bgm.py"),
                        "--theme", "storytime", "--seed", "7", "--duration", f"{DUR:.2f}",
                        "--out", str(bgm_mp3)], check=True)

    voice = read_wav_stereo(nar_path)
    bgm = read_wav_stereo(bgm_wav)
    sfx = build_sfx()

    # Chuẩn hóa voice RMS về -15.5 dBFS và BGM RMS về -22.0 dBFS (~40% cảm nhận dưới giọng)
    v_rms = np.sqrt(np.mean(voice ** 2)) + 1e-9
    voice *= (10 ** (-15.5 / 20.0)) / v_rms
    b_rms = np.sqrt(np.mean(bgm ** 2)) + 1e-9
    bgm *= (10 ** (-22.0 / 20.0)) / b_rms

    # Ducking nhẹ (-3.2 dB) khi có giọng nói để nhạc vẫn nghe rõ ~40%
    env = np.abs(voice[:, 0])
    win = int(0.15 * SR)
    smooth = np.convolve(env, np.ones(win) / win, mode="same")
    gate = np.clip((smooth - 0.015) / 0.04, 0.0, 1.0)
    duck = 1.0 - 0.30 * gate
    bgm_ducked = bgm * duck[:, None]

    # Fade in/out mượt
    fi, fo = int(0.6 * SR), int(1.2 * SR)
    bgm_ducked[:fi] *= np.linspace(0, 1, fi)[:, None]
    bgm_ducked[-fo:] *= np.linspace(1, 0, fo)[:, None]

    premix = np.clip(voice + bgm_ducked + sfx * 0.60, -0.98, 0.98)
    out_wav = HERE / "master.wav"
    subprocess.run([
        FF, "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
        "-af", "loudnorm=I=-14:TP=-1.4:LRA=7",
        "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "2", str(out_wav)
    ], input=premix.astype(np.float32).tobytes(), check=True)
    print("WROTE:", out_wav, f"DUR={DUR}s (voice + 40% BGM + SFX)")


if __name__ == "__main__":
    main()

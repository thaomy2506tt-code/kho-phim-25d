# -*- coding: utf-8 -*-
"""Trộn âm thanh Tập 02 (113.22s): ep02_narration.mp3 + BGM ~40% rõ nét -> master.wav (-14 LUFS)."""
import os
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
        pad = np.zeros((N - len(y), 2), dtype=np.float64)
        y = np.vstack([y, pad])
    return y[:N]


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

    # Chuẩn hóa voice RMS về -15.5 dBFS và BGM RMS về -22.5 dBFS (~40% cảm nhận dưới giọng)
    v_rms = np.sqrt(np.mean(voice ** 2)) + 1e-9
    voice *= (10 ** (-15.5 / 20.0)) / v_rms
    b_rms = np.sqrt(np.mean(bgm ** 2)) + 1e-9
    bgm *= (10 ** (-22.0 / 20.0)) / b_rms

    # Ducking nhẹ (-3.2 dB) khi có giọng nói để nhạc vẫn nghe rõ ~40%
    env = np.abs(voice[:, 0])
    win = int(0.15 * SR)
    ker = np.ones(win) / win
    smooth = np.convolve(env, ker, mode="same")
    gate = np.clip((smooth - 0.015) / 0.04, 0.0, 1.0)
    duck = 1.0 - 0.30 * gate
    bgm_ducked = bgm * duck[:, None]

    # Fade in/out mượt ở đầu/cuối
    fi = int(0.6 * SR)
    fo = int(1.2 * SR)
    bgm_ducked[:fi] *= np.linspace(0, 1, fi)[:, None]
    bgm_ducked[-fo:] *= np.linspace(1, 0, fo)[:, None]

    premix = np.clip(voice + bgm_ducked, -0.98, 0.98)
    out_wav = HERE / "master.wav"
    subprocess.run([
        FF, "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
        "-af", "loudnorm=I=-14:TP=-1.4:LRA=7",
        "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "2", str(out_wav)
    ], input=premix.astype(np.float32).tobytes(), check=True)
    print("WROTE:", out_wav, f"DUR={DUR}s")


if __name__ == "__main__":
    main()

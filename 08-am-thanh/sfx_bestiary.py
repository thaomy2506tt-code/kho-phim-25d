#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sở thú âm thanh XỨ MỰC — tiếng động vật & quái mực ORIGINAL 100% (numpy/scipy).

Không tải/cắt bất kỳ file âm thanh có bản quyền nào: mọi tiếng đều tổng hợp
offline từ toán (formant, dao động, nhiễu lọc, hồi âm) trên điện thoại.

Xuất thư viện nghe thử:   python3 sfx_bestiary.py
  → 08-am-thanh/sfx/bestiary/*.wav  (48 kHz stereo 16-bit)
  → 08-am-thanh/sfx/bestiary/bestiary.json (tên, loài, mô tả, thời lượng)
  → 08-am-thanh/sfx/bestiary/preview_bestiary.mp3 (bản ghép nghe thử)

Các hàm make_*() được build_mix.py gọi trực tiếp để đặt đúng mốc phim.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import fftconvolve, resample_poly, sawtooth

HERE = Path(__file__).resolve().parent
LIB_DIR = HERE / "sfx" / "bestiary"
TMP_DIR = Path("/data/user/0/ai.antigem/files/usr/tmp/opencode")

SR = 48000
K = 2.0 * np.pi


# ============================================================ DSP cơ bản
def tgrid(dur: float) -> tuple[np.ndarray, int]:
    n = max(1, int(round(dur * SR)))
    return np.arange(n, dtype=np.float64) / SR, n


def peak_norm(y: np.ndarray, peak: float = 0.9) -> np.ndarray:
    y = np.asarray(y, dtype=np.float64)
    y = y - y.mean(axis=0, keepdims=True)
    return y * (peak / (np.max(np.abs(y)) + 1e-9))


def true_peak_db(y: np.ndarray, sr: int = SR) -> float:
    """Đỉnh thật (true peak) dBFS, ước lượng bằng oversampling 4x."""
    x = np.asarray(y, dtype=np.float64)
    if x.ndim == 1:
        x = x[:, None]
    up = resample_poly(x, 4, 1, axis=0)
    return float(20.0 * np.log10(np.max(np.abs(up)) + 1e-12))


def tp_norm(y: np.ndarray, ceiling_db: float = -1.5) -> np.ndarray:
    """Chuẩn hoá true peak về đúng trần ceiling_db (mặc định −1.5 dBFS, chừa biên cho MP3)."""
    y = np.asarray(y, dtype=np.float64)
    tp = true_peak_db(y)
    return y * (10.0 ** (ceiling_db / 20.0) / (10.0 ** (tp / 20.0)))


def _measure_loudness(path: Path) -> tuple[float, float]:
    """Đo (integrated LUFS, true peak dBFS) bằng ffmpeg ebur128."""
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
                        "-filter_complex", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    txt = p.stderr
    mi = re.findall(r"I:\s+(-?[\d.]+)\s+LUFS", txt)
    mp = re.findall(r"Peak:\s+(-?[\d.]+)\s+dBFS", txt)
    if not mi or not mp:
        raise RuntimeError("Không đo được ebur128: " + txt[-400:])
    return float(mi[-1]), float(mp[-1])


def master_preview(montage_wav: Path, out_mp3: Path, target_lufs: float = -14.0,
                   target_tp: float = -1.5) -> tuple[float, float]:
    """Đưa bản ghép nghe thử về −14 LUFS, true peak ≤ −1.5 dBFS (MP3 192k)."""
    with tempfile.TemporaryDirectory(dir=str(TMP_DIR) if TMP_DIR.exists() else None) as td:
        td = Path(td)
        i0, _ = _measure_loudness(montage_wav)
        gain_db = target_lufs - i0
        limit = 10.0 ** (target_tp / 20.0)
        final_tmp = td / "final.wav"
        i_final, tp_final = i0, 0.0
        for _ in range(5):
            af = f"volume={gain_db:.3f}dB,alimiter=limit={limit:.4f}:attack=5:release=60:level=false"
            q = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(montage_wav), "-af", af,
                                "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(final_tmp)],
                               capture_output=True, text=True)
            if q.returncode != 0:
                raise RuntimeError(q.stderr.strip())
            i_final, tp_final = _measure_loudness(final_tmp)
            err = target_lufs - i_final
            if abs(err) <= 0.15:
                break
            gain_db += err
        q = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(final_tmp), "-c:a", "libmp3lame",
                            "-b:a", "192k", "-ar", str(SR), "-ac", "2", str(out_mp3)],
                           capture_output=True, text=True)
        if q.returncode != 0:
            raise RuntimeError(q.stderr.strip())
    return i_final, tp_final


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def band_noise(dur: float, lo: float, hi: float, seed: int = 0) -> np.ndarray:
    """Nhiễu trắng lọc băng tần 4 cực trong miền FFT (đỉnh ≈ 1)."""
    t, n = tgrid(dur)
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(n)
    X = np.fft.rfft(x)
    f = np.maximum(np.fft.rfftfreq(n, 1.0 / SR), 1e-3)
    H = 1.0 / np.sqrt(1.0 + (lo / f) ** 4) / np.sqrt(1.0 + (f / hi) ** 4)
    y = np.fft.irfft(X * H, n)
    return y / (np.max(np.abs(y)) + 1e-9)


def fft_filter(x: np.ndarray, lo: float = 0.0, hi: float = 20000.0, order: int = 4) -> np.ndarray:
    n = len(x)
    X = np.fft.rfft(x)
    f = np.maximum(np.fft.rfftfreq(n, 1.0 / SR), 1e-3)
    H = np.ones_like(f)
    if lo > 0:
        H /= np.sqrt(1.0 + (lo / f) ** order)
    if hi < SR / 2:
        H /= np.sqrt(1.0 + (f / hi) ** order)
    return np.fft.irfft(X * H, n)


def formants(x: np.ndarray, specs: list[tuple[float, float, float]]) -> np.ndarray:
    """Lọc tiếng qua cộng hưởng formant: [(tần_số_Hz, độ_rộng_quãng_tám, khuếch_đại), ...]."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.maximum(np.fft.rfftfreq(n, 1.0 / SR), 1.0)
    H = np.zeros_like(f)
    for fc, bw, g in specs:
        H += g * np.exp(-0.5 * (np.log2(f / fc) / max(bw, 1e-3)) ** 2)
    y = np.fft.irfft(X * H, n)
    return y / (np.max(np.abs(y)) + 1e-9)


def smooth_rand(n: int, win_s: float, seed: int, amp: float = 1.0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    w = max(1, int(win_s * SR))
    z = uniform_filter1d(rng.standard_normal(n), size=w, mode="nearest")
    z -= z.mean()
    return amp * z / (np.std(z) + 1e-9)


def env_hann(n: int, p: float = 1.0) -> np.ndarray:
    w = np.clip(np.sin(np.pi * np.arange(n) / max(1, n - 1)), 0.0, None)
    return w ** p


def env_asym(n: int, attack_s: float, release_s: float, hold: float = 0.0) -> np.ndarray:
    t = np.arange(n) / SR
    a = np.clip(t / max(attack_s, 1e-4), 0.0, 1.0)
    rel_start = max(attack_s + hold, n / SR - release_s)
    r = np.clip((n / SR - t) / max(release_s, 1e-4), 0.0, 1.0)
    return smoothstep(a) * smoothstep(r)


def pan_mono(x: np.ndarray, pan: float = 0.0) -> np.ndarray:
    pan = float(np.clip(pan, -1.0, 1.0))
    gl = 1.0 - 0.72 * max(0.0, pan)
    gr = 1.0 + 0.72 * min(0.0, pan)
    return np.stack([x * gl, x * gr], axis=1)


def add_at(buf: np.ndarray, sig: np.ndarray, t0: float, gain: float = 1.0, pan: float = 0.0) -> None:
    i0 = int(round(t0 * SR))
    if i0 >= len(buf):
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    m = min(len(sig), len(buf) - i0)
    if m <= 0:
        return
    if buf.ndim == 1:
        buf[i0:i0 + m] += sig[:m] * gain
        return
    if sig.ndim == 1:
        st = pan_mono(sig[:m], pan)
        buf[i0:i0 + m] += st * gain
    else:
        buf[i0:i0 + m] += sig[:m] * gain


def reverb_stereo(x: np.ndarray, decay: float = 1.2, mix: float = 0.28, seed: int = 0,
                  predelay: float = 0.02, damp_hi: float = 6500.0) -> np.ndarray:
    """Hồi âm không gian bằng IR nhiễu tắt dần (độc lập L/R), giữ nguyên độ dài tín hiệu."""
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    n = len(x)
    ir_n = int((decay * 3.4 + predelay) * SR)
    t = np.arange(ir_n) / SR
    tau = decay / 4.6
    pre = int(predelay * SR)
    irs = []
    for ch in range(2):
        rng = np.random.default_rng(seed + 1009 * ch + 17)
        ir = np.zeros(ir_n)
        body = rng.standard_normal(ir_n - pre) * np.exp(-t[:ir_n - pre] / tau)
        ir[pre:] = fft_filter(body, 120.0, damp_hi, order=3)
        ir /= np.sqrt(np.sum(ir ** 2) + 1e-12)
        irs.append(ir)
    wet = np.stack([fftconvolve(x[:, ch], irs[ch], mode="full")[:n] for ch in range(2)], axis=1)
    wet_rms = np.sqrt(np.mean(wet ** 2)) + 1e-9
    dry_rms = np.sqrt(np.mean(x ** 2)) + 1e-9
    wet *= dry_rms / wet_rms
    return x + mix * wet


def fade_edges(buf: np.ndarray, fade_in: float = 0.01, fade_out: float = 0.05) -> np.ndarray:
    n = len(buf)
    ni = min(n, int(fade_in * SR))
    no = min(n, int(fade_out * SR))
    out = buf.copy()
    if ni > 0:
        out[:ni] *= np.linspace(0.0, 1.0, ni)[:, None] if out.ndim == 2 else np.linspace(0.0, 1.0, ni)
    if no > 0:
        out[-no:] *= np.linspace(1.0, 0.0, no)[:, None] if out.ndim == 2 else np.linspace(1.0, 0.0, no)
    return out


# ============================================================ KHÔNG KHÍ / MÔI TRƯỜNG
def make_forest_birds(dur: float = 10.0, density: float = 0.6, seed: int = 101) -> np.ndarray:
    """Chim rừng ban ngày: tiếng hót lảnh lót thưa (original, tổng hợp)."""
    t, n = tgrid(dur)
    rng = np.random.default_rng(seed)
    buf = np.zeros((n, 2))
    n_events = max(3, int(round(dur * density * 0.95)))
    for e in range(n_events):
        t0 = rng.uniform(0.15, max(0.3, dur - 0.8))
        pan = rng.uniform(-0.8, 0.8)
        kind = rng.integers(0, 3)
        base = rng.uniform(2600.0, 4300.0)
        notes = []
        if kind == 0:  # tweet 2–4 tiếng lên/xuống
            k = int(rng.integers(2, 5))
            for j in range(k):
                f1 = base * rng.uniform(0.85, 1.15) * (1.0 + 0.06 * j * (1 if j % 2 == 0 else -1))
                f2 = f1 * rng.uniform(1.15, 1.42)
                d = rng.uniform(0.065, 0.105)
                notes.append((j * rng.uniform(0.11, 0.135), f1, f2, d, rng.uniform(0.6, 1.0), 0))
        elif kind == 1:  # trill: chuỗi nốt ngắn rơi nhẹ
            k = int(rng.integers(6, 11))
            for j in range(k):
                f1 = base * rng.uniform(1.08, 1.25) * (1.0 - 0.018 * j)
                d = rng.uniform(0.028, 0.040)
                notes.append((0.0 + j * 0.052, f1, f1 * 0.94, d, 0.5 + 0.5 * (j == 0), 1))
        else:  # chip-chip
            for j in range(2):
                f1 = base * (1.0 if j == 0 else 1.12)
                notes.append((j * rng.uniform(0.14, 0.19), f1, f1 * 0.82, 0.06, 0.8, 0))
        for dt, f1, f2, d, amp, mode in notes:
            m = max(8, int(d * SR))
            tt = np.arange(m) / SR
            u = tt / max(d, 1e-4)
            f = f1 * (f2 / f1) ** u
            ph = K * np.cumsum(f) / SR
            if mode == 1:
                ph += 0.9 * np.sin(K * 42.0 * tt) * np.sin(np.pi * u)
            sig = np.sin(ph) + 0.16 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph)
            sig *= env_hann(m, 0.8) * amp
            add_at(buf, sig, t0 + dt, 0.75, pan)
    # gió ngày rất khẽ
    air = band_noise(dur, 150.0, 900.0, seed + 5) * (0.55 + 0.45 * np.sin(K * 0.13 * t + 0.7) ** 2)
    buf[:, 0] += air * 0.018
    buf[:, 1] += np.roll(air, 311) * 0.018
    buf = reverb_stereo(buf, decay=0.95, mix=0.18, seed=seed + 9, predelay=0.03)
    return peak_norm(fade_edges(buf, 0.25, 0.35), 0.88)


def make_cricket_bed(dur: float = 4.0, density: float = 1.0, seed: int = 201,
                     fade: tuple[float, float] = (0.35, 0.55)) -> np.ndarray:
    """Dế đêm: nhiều con gáy ri ri theo nhịp, trải stereo."""
    t, n = tgrid(dur)
    rng = np.random.default_rng(seed)
    buf = np.zeros((n, 2))
    n_insects = max(3, int(round(4 + 3 * density)))
    for ins in range(n_insects):
        fc = rng.uniform(3500.0, 5000.0)
        rate = rng.uniform(2.1, 3.9)
        pulses = int(rng.choice([3, 4]))
        pw = rng.uniform(0.011, 0.016)
        gap = rng.uniform(0.007, 0.010)
        chirp_dur = pulses * pw + (pulses - 1) * gap
        pan = rng.uniform(-0.85, 0.85)
        amp = rng.uniform(0.45, 1.0)
        period = 1.0 / rate
        tc = rng.uniform(0.0, period)
        while tc + chirp_dur < dur - 0.03:
            for k in range(pulses):
                p0 = tc + k * (pw + gap)
                m = int(pw * SR)
                tt = np.arange(m) / SR
                env = env_hann(m, 1.25)
                car = np.sin(K * fc * tt + 0.35 * np.sin(K * 46.0 * tt)) + 0.18 * np.sin(K * 2 * fc * tt)
                add_at(buf, car * env, p0, amp * rng.uniform(0.82, 1.0), pan)
            tc += period * rng.uniform(0.93, 1.07)
    # không khí đêm
    air = band_noise(dur, 2300.0, 7500.0, seed + 3)
    buf[:, 0] += air * 0.018
    buf[:, 1] += np.roll(air, 733) * 0.018
    buf = reverb_stereo(buf, decay=0.7, mix=0.10, seed=seed + 8, predelay=0.015)
    return peak_norm(fade_edges(buf, fade[0], fade[1]), 0.9)


def make_owl_hoots(n_hoots: int = 3, seed: int = 301) -> np.ndarray:
    """Cú mèo: "hú… hú-hú" trầm ấm vang rừng."""

    def hoot(d: float, f0: float, amp: float, rng) -> np.ndarray:
        tt, m = tgrid(d)
        u = tt / d
        f = f0 * (1.0 + 0.012 * np.sin(K * 4.8 * tt + rng.uniform(0, K))) * (1.0 - 0.045 * u ** 1.4)
        ph = K * np.cumsum(f) / SR
        y = (np.sin(ph) + 0.34 * np.sin(2 * ph + 0.3) + 0.11 * np.sin(3 * ph + 0.1)
             + 0.045 * np.sin(4 * ph))
        breath = band_noise(d, 220.0, 1100.0, int(rng.integers(1, 9999)))
        y = y * 0.92 + breath * 0.10
        y = formants(y, [(320.0, 0.35, 1.0), (690.0, 0.30, 0.35), (1850.0, 0.4, 0.10)])
        env = smoothstep(np.clip(tt / 0.085, 0, 1)) * smoothstep(np.clip((d - tt) / 0.17, 0, 1))
        env *= 0.92 + 0.08 * np.sin(K * 5.2 * tt + 0.4)
        return peak_norm(y * env, 1.0) * amp

    rng = np.random.default_rng(seed)
    if n_hoots == 2:
        seq = [(0.64, 292.0, 1.0, 0.34)]
        seq2 = 0.0
        h1 = hoot(seq[0][0], seq[0][1], 1.0, rng)
        h2 = hoot(0.52, 286.0, 0.82, rng)
        total = 0.64 + 0.30 + 0.52 + 0.9
        buf = np.zeros(int(total * SR))
        add_at(buf, h1, 0.0)
        add_at(buf, h2, 0.94)
    else:
        total = 0.60 + 0.27 + 0.36 + 0.15 + 0.46 + 1.0
        buf = np.zeros(int(total * SR))
        add_at(buf, hoot(0.60, 298.0, 1.0, rng), 0.0)
        add_at(buf, hoot(0.36, 288.0, 0.72, rng), 0.87)
        add_at(buf, hoot(0.46, 280.0, 0.86, rng), 1.38)
    st = pan_mono(buf, 0.22)
    st = reverb_stereo(st, decay=1.9, mix=0.36, seed=seed + 5, predelay=0.06, damp_hi=4600.0)
    st = np.stack([fft_filter(st[:, 0], 80.0, 5200.0), fft_filter(st[:, 1], 80.0, 5200.0)], axis=1)
    return peak_norm(fade_edges(st, 0.02, 0.35), 0.9)


def make_crow_caws(n_caws: int = 2, seed: int = 401, harsh: float = 1.0) -> np.ndarray:
    """Quạ mực: tiếng quạ khàn khàn "quạ… quạ…" vang xa."""
    rng = np.random.default_rng(seed)
    events = []
    t_cur = 0.0
    for i in range(n_caws):
        d = rng.uniform(0.30, 0.42)
        f_hi = rng.uniform(650.0, 760.0) * (1.0 - 0.04 * i)
        f_lo = rng.uniform(500.0, 590.0)
        events.append((t_cur, d, f_hi, f_lo, rng.uniform(0.82, 1.0)))
        t_cur += d + rng.uniform(0.17, 0.26)
    total = t_cur + 1.15
    n = int(total * SR)
    buf = np.zeros(n)
    for (t0, d, f_hi, f_lo, amp) in events:
        tt, m = tgrid(d)
        u = tt / d
        # cao độ rơi + rung giọng khàn
        f = (f_hi * (f_lo / f_hi) ** (u ** 0.8)) * (1.0 + 0.04 * smooth_rand(m, 0.018, int(rng.integers(1, 1 << 30))))
        ph = np.cumsum(f) / SR
        src = sawtooth(K * ph + rng.uniform(0, K)) * 0.75 + 0.25 * np.sin(K * 2.02 * ph)
        rough = 0.68 + 0.32 * np.sin(K * rng.uniform(82.0, 104.0) * tt + 0.4) ** 2
        src *= rough * harsh
        voiced = formants(src, [(720.0, 0.35, 0.5), (1320.0, 0.30, 1.0), (2550.0, 0.30, 0.78), (3650.0, 0.32, 0.42)])
        nz = band_noise(d, 900.0, 5200.0, int(rng.integers(1, 1 << 30))) * 0.26
        nz *= 0.65 + 0.35 * np.sin(K * 88.0 * tt) ** 2
        y = voiced * 0.9 + formants(nz, [(1500.0, 0.5, 1.0), (2900.0, 0.45, 0.6)])
        env = smoothstep(np.clip(tt / 0.014, 0, 1)) * smoothstep(np.clip((d - tt) / 0.085, 0, 1))
        env *= 0.86 + 0.14 * np.sin(np.pi * u) ** 0.5
        add_at(buf, y * env, t0, amp)
    # vang xa + lọc bớt chói
    buf = fft_filter(buf, 180.0, 5400.0)
    st = pan_mono(buf, 0.28)
    st = reverb_stereo(st, decay=1.35, mix=0.30, seed=seed + 3, predelay=0.05, damp_hi=4200.0)
    return peak_norm(fade_edges(st, 0.01, 0.3), 0.9)


def make_rabbit_rustle(dur: float = 0.8, seed: int = 501) -> np.ndarray:
    """Sột soạt cỏ khi Thỏ Mực nhảy/ẩn."""
    t, n = tgrid(dur)
    rng = np.random.default_rng(seed)
    nz = band_noise(dur, 850.0, 5600.0, seed)
    env = np.zeros(n)
    for _ in range(5):
        c = rng.uniform(0.05, dur - 0.1)
        w = rng.uniform(0.035, 0.09)
        env += rng.uniform(0.4, 1.0) * np.exp(-0.5 * ((t - c) / w) ** 2)
    env = env / (env.max() + 1e-9)
    st = np.stack([nz * env, np.roll(nz, 173) * env], axis=1)
    return peak_norm(st, 0.82)


def make_tho_muc(seed: int = 502) -> np.ndarray:
    """Thỏ Mực: khịt mũi + rít khe khẽ + sột soạt — vừa đáng yêu vừa hơi rợn."""
    rng = np.random.default_rng(seed)
    total = 1.22
    n = int(total * SR)
    buf = np.zeros(n)
    # 3 tiếng khịt mũi ngắn
    for k, t0 in enumerate((0.02, 0.105, 0.195)):
        d = 0.056
        tt, m = tgrid(d)
        nz = band_noise(d, 1900.0, 4800.0, seed + 10 + k) * env_hann(m, 1.1)
        add_at(buf, nz, t0, 0.34)
    # tiếng rít nhỏ kiểu thỏ (hơi mực)
    for k, (t0, f1, f2, f3, d, amp) in enumerate([
        (0.33, 1020.0, 1520.0, 1240.0, 0.115, 0.85),
        (0.73, 1160.0, 1690.0, 1390.0, 0.095, 0.72),
    ]):
        tt, m = tgrid(d)
        u = tt / d
        f = np.where(u < 0.45, f1 + (f2 - f1) * smoothstep(u / 0.45),
                     f2 + (f3 - f2) * smoothstep((u - 0.45) / 0.55))
        f = f * (1.0 + 0.022 * np.sin(K * 55.0 * tt + k))
        ph = K * np.cumsum(f) / SR
        y = np.sin(ph) + 0.36 * np.sin(2 * ph + 0.3) + 0.12 * np.sin(3 * ph)
        y += 0.10 * np.sin(K * 178.0 * tt) * np.sin(np.pi * u)  # chút ghèn ghẹn dưới cổ
        br = band_noise(d, 1400.0, 4500.0, seed + 40 + k) * 0.08
        y = (y + br) * (env_hann(m, 0.72) ** 0.9) * (0.9 + 0.1 * np.sin(K * 72.0 * tt))
        add_at(buf, y, t0, amp * 0.9)
    # sột soạt cỏ
    rustle = make_rabbit_rustle(0.9, seed + 77)[:, 0] * 0.22
    add_at(buf, rustle, 0.16, 0.5)
    st = pan_mono(buf, 0.15)
    st = reverb_stereo(st, decay=0.55, mix=0.10, seed=seed + 2, predelay=0.01)
    return peak_norm(fade_edges(st, 0.01, 0.12), 0.9)


def make_wolf_howl(seed: int = 601) -> np.ndarray:
    """Chó Mực hoang / sói mực: tiếng tru dài, xa, lạnh gáy."""
    rng = np.random.default_rng(seed)
    d = 2.75
    total = d + 0.85
    tt, m = tgrid(d)
    u = tt / d
    # lên → giữ → hạ
    f = np.where(u < 0.16, 238.0 + (338.0 - 238.0) * smoothstep(u / 0.16),
                 338.0 + (318.0 - 338.0) * smoothstep((u - 0.16) / 0.56))
    f = np.where(u > 0.72, 318.0 + (252.0 - 318.0) * smoothstep((u - 0.72) / 0.28), f)
    f *= 1.0 + 0.012 * np.sin(K * 5.1 * tt + 0.3) + 0.008 * smooth_rand(m, 0.05, seed + 4)
    ph = K * np.cumsum(f) / SR
    y = (np.sin(ph) + 0.30 * np.sin(2 * ph + 0.2) + 0.10 * np.sin(3 * ph)
         + 0.035 * np.sin(4 * ph + 0.5) + 0.02 * np.sin(5 * ph))
    breath = band_noise(d, 250.0, 1500.0, seed + 9) * 0.07
    y = formants(y + breath, [(380.0, 0.42, 0.75), (760.0, 0.38, 0.85), (1500.0, 0.35, 0.35),
                              (2550.0, 0.35, 0.16)])
    env = smoothstep(np.clip(tt / 0.30, 0, 1)) * smoothstep(np.clip((d - tt) / 0.72, 0, 1))
    env *= 0.82 + 0.18 * np.sin(K * 0.85 * tt + 0.4)
    y = y * env
    buf = np.zeros(int(total * SR))
    add_at(buf, y, 0.0)
    buf = fft_filter(buf, 180.0, 3600.0)
    st = pan_mono(buf, -0.28)
    st = reverb_stereo(st, decay=2.2, mix=0.44, seed=seed + 12, predelay=0.07, damp_hi=3200.0)
    return peak_norm(fade_edges(st, 0.02, 0.35), 0.9)


# ============================================================ BÓNG ĐÓI
def _creature_saw(f: np.ndarray, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    m = len(f)
    f2 = f * (1.0 + 0.035 * smooth_rand(m, 0.028, seed + 2))
    ph = np.cumsum(f2) / SR
    return sawtooth(K * ph + rng.uniform(0, K))


def make_bong_doi_roar(dur: float = 1.4, seed: int = 701) -> np.ndarray:
    """Bóng Đói gầm lên khi trồi khỏi mực."""
    rng = np.random.default_rng(seed)
    tt, m = tgrid(dur)
    u = tt / dur
    f = np.where(u < 0.3, 54.0 + (96.0 - 54.0) * smoothstep(u / 0.3),
                 96.0 + (58.0 - 96.0) * smoothstep((u - 0.3) / 0.7))
    src = _creature_saw(f, seed)
    voiced = formants(src, [(300.0, 0.42, 1.0), (760.0, 0.36, 0.72), (1480.0, 0.32, 0.36),
                            (2550.0, 0.36, 0.14)])
    rough = 0.60 + 0.40 * np.sin(K * 17.5 * tt + 0.4) ** 2
    nz = band_noise(dur, 160.0, 1500.0, seed + 5) * (0.55 + 0.45 * np.sin(K * 8.3 * tt + 1.0) ** 2)
    wet = band_noise(dur, 240.0, 900.0, seed + 7) * smooth_rand(m, 0.05, seed + 11).clip(0, 3) / 3
    sub = np.sin(K * 41.0 * tt + 0.3) * (0.75 + 0.25 * np.sin(K * 3.1 * tt))
    env = smoothstep(np.clip(tt / 0.07, 0, 1)) * smoothstep(np.clip((dur - tt) / 0.42, 0, 1))
    y = (voiced * 0.88 + nz * 0.32 + wet * 0.3) * rough * env + sub * 0.55 * env
    st = pan_mono(y, 0.0)
    st = reverb_stereo(st, decay=1.5, mix=0.26, seed=seed + 21, predelay=0.025, damp_hi=4200.0)
    return peak_norm(fade_edges(st, 0.01, 0.12), 0.93)


def make_bong_doi_emerge(dur: float = 2.7, seed: int = 702) -> np.ndarray:
    """Bóng Đói trồi lên từ vũng mực: ùng ục trầm dâng dần."""
    rng = np.random.default_rng(seed)
    tt, m = tgrid(dur)
    u = tt / dur
    f = 34.0 + 36.0 * smoothstep(u ** 1.2)
    src = _creature_saw(f, seed)
    voiced = formants(src, [(220.0, 0.5, 1.0), (520.0, 0.4, 0.55), (1080.0, 0.4, 0.24)])
    rough = 0.55 + 0.45 * np.sin(K * 6.8 * tt + 0.3) ** 2
    bubbles = np.zeros(m)
    for _ in range(26):
        c = rng.uniform(0.05, dur - 0.15)
        d = rng.uniform(0.05, 0.14)
        g = rng.uniform(0.3, 1.0)
        bf = rng.uniform(75.0, 190.0)
        t0i = int(c * SR)
        k = min(int(d * SR), m - t0i)
        if k <= 0:
            continue
        tloc = np.arange(k) / SR
        sig = np.sin(K * (bf * (1.0 - 0.35 * tloc / d) * tloc)) * np.sin(np.pi * tloc / d) ** 1.2
        bubbles[t0i:t0i + k] += sig * g
    nz = band_noise(dur, 80.0, 700.0, seed + 4) * (0.4 + 0.6 * u)
    sub = np.sin(K * 32.0 * tt) * (0.8 + 0.2 * np.sin(K * 4.0 * tt))
    env = smoothstep(np.clip(u / 0.12, 0, 0.72)) * smoothstep(np.clip((1.0 - u) / 0.18, 0, 1))
    y = (voiced * 0.62 + nz * 0.5) * rough * env + sub * 0.6 * env + bubbles * 0.16 * (0.2 + 0.8 * env)
    st = pan_mono(y, 0.0)
    st = reverb_stereo(st, decay=1.8, mix=0.32, seed=seed + 9, predelay=0.03, damp_hi=3600.0)
    return peak_norm(fade_edges(st, 0.03, 0.2), 0.9)


def make_bong_doi_breath(dur: float = 1.7, seed: int = 703) -> np.ndarray:
    """Hơi thở ọc ọc của Bóng Đói trong bóng tối."""
    tt, m = tgrid(dur)
    u = tt / dur
    inh = (u < 0.5).astype(np.float64)
    exh = 1.0 - inh
    e_in = np.sin(np.pi * np.clip(u / 0.5, 0, 1)) ** 1.4
    e_ex = np.sin(np.pi * np.clip((u - 0.47) / 0.53, 0, 1)) ** 1.2
    n1 = band_noise(dur, 420.0, 1900.0, seed + 2) * e_in
    n1 = formants(n1, [(650.0, 0.6, 1.0), (1350.0, 0.45, 0.6), (2300.0, 0.4, 0.2)])
    n2 = band_noise(dur, 160.0, 1000.0, seed + 5) * e_ex
    n2 = formants(n2, [(320.0, 0.5, 1.0), (720.0, 0.4, 0.5)])
    tone = np.sin(K * 63.0 * tt + 0.3) * (0.6 + 0.4 * np.sin(K * 7.0 * tt) ** 2)
    y = n1 * 0.75 + n2 * 1.0 + tone * 0.22 * e_ex
    # bọt nước nhỏ trong cổ
    y += band_noise(dur, 250.0, 800.0, seed + 8) * (smooth_rand(m, 0.03, seed + 12).clip(0, 3) / 3) * 0.35
    st = pan_mono(y, -0.05)
    st = reverb_stereo(st, decay=1.4, mix=0.22, seed=seed + 4, predelay=0.025, damp_hi=3800.0)
    return peak_norm(fade_edges(st, 0.03, 0.15), 0.86)


def make_bong_doi_screech(dur: float = 0.95, seed: int = 704) -> np.ndarray:
    """Bóng Đói rít lên đau đớn khi bị đuốc quét trúng (31.68s)."""
    rng = np.random.default_rng(seed)
    tt, m = tgrid(dur)
    u = tt / dur
    f = 760.0 * (300.0 / 760.0) ** (u ** 0.72) * (1.0 + 0.07 * smooth_rand(m, 0.03, seed + 2))
    src = _creature_saw(f, seed)
    voiced = formants(src, [(1050.0, 0.35, 1.0), (2050.0, 0.30, 0.72), (3250.0, 0.32, 0.45),
                            (700.0, 0.4, 0.4)])
    noise = band_noise(dur, 700.0, 5200.0, seed + 5) * 0.45
    tone = 0.55 + 0.45 * np.sin(K * 38.0 * tt + 0.2) ** 2
    env = smoothstep(np.clip(tt / 0.012, 0, 1)) * smoothstep(np.clip((dur - tt) / 0.36, 0, 1))
    y = (voiced * 0.85 + noise) * tone * env
    st = pan_mono(y, 0.18)
    st = reverb_stereo(st, decay=1.0, mix=0.26, seed=seed + 8, predelay=0.02, damp_hi=5000.0)
    return peak_norm(fade_edges(st, 0.008, 0.1), 0.93)


# ============================================================ BÓNG MỰC
def make_bong_muc_chitter(dur: float = 0.62, seed: int = 801) -> np.ndarray:
    """Bóng Mực rít răng lách tách."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    buf = np.zeros(n)
    t = 0.005
    while t < dur - 0.05:
        f = rng.uniform(1700.0, 4300.0)
        m = int(rng.uniform(0.007, 0.014) * SR)
        tt = np.arange(m) / SR
        sig = (np.sin(K * f * tt) + 0.55 * np.sin(K * f * 1.47 * tt + 0.4)) * np.exp(-tt / 0.0035)
        sig += rng.standard_normal(m) * np.exp(-tt / 0.0015) * 0.55
        add_at(buf, sig, t, rng.uniform(0.45, 1.0))
        interval = rng.uniform(0.022, 0.038) * (0.86 + 0.28 * t / dur)
        t += interval
    wet = band_noise(dur, 260.0, 760.0, seed + 4) * (0.5 + 0.5 * np.sin(K * 9.0 * np.arange(n) / SR) ** 2)
    y = buf + wet * 0.20 * env_hann(n, 0.8)
    st = pan_mono(y, 0.14)
    st = reverb_stereo(st, decay=0.55, mix=0.14, seed=seed + 3, predelay=0.01, damp_hi=5200.0)
    return peak_norm(fade_edges(st, 0.005, 0.06), 0.9)


def make_bong_muc_skitter(dur: float = 0.92, seed: int = 802) -> np.ndarray:
    """Bóng Mực bò rào rào: chân nhỏ gõ lách tách trên cỏ."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    buf = np.zeros(n)
    t = 0.01
    while t < dur - 0.12:
        cluster = int(rng.integers(3, 7))
        for _ in range(cluster):
            if t >= dur - 0.06:
                break
            m = int(rng.uniform(0.008, 0.014) * SR)
            tt = np.arange(m) / SR
            sig = rng.standard_normal(m) * np.exp(-tt / 0.0028)
            sig = fft_filter(sig, 1300.0, 4600.0)
            sig += 0.35 * np.sin(K * rng.uniform(950.0, 1700.0) * tt) * np.exp(-tt / 0.004)
            add_at(buf, sig, t, rng.uniform(0.35, 1.0))
            t += rng.uniform(0.027, 0.047)
        t += rng.uniform(0.055, 0.105)
    tt = np.arange(n) / SR
    rustle = band_noise(dur, 300.0, 1500.0, seed + 5) * (0.45 + 0.55 * np.sin(K * 11.0 * tt + 0.3) ** 2)
    y = buf + rustle * 0.17 * env_hann(n, 0.7)
    st = pan_mono(y, -0.12)
    st = reverb_stereo(st, decay=0.6, mix=0.12, seed=seed + 4, predelay=0.01, damp_hi=4800.0)
    return peak_norm(fade_edges(st, 0.006, 0.08), 0.88)


def make_bong_muc_hiss(dur: float = 0.58, seed: int = 803) -> np.ndarray:
    """Bóng Mực xì hơi bị đuốc xua."""
    tt, m = tgrid(dur)
    u = tt / dur
    nz = band_noise(dur, 1800.0, 7400.0, seed + 2)
    am = 0.60 + 0.40 * np.sin(K * 32.0 * tt + 0.2) ** 2
    hi = nz * am * smoothstep(np.clip(tt / 0.02, 0, 1)) * smoothstep(np.clip((dur - tt) / 0.26, 0, 1))
    f = 128.0 + (84.0 - 128.0) * u
    low = formants(_creature_saw(f, seed + 3), [(480.0, 0.4, 1.0), (1120.0, 0.32, 0.55)])
    env_l = smoothstep(np.clip(tt / 0.015, 0, 1)) * smoothstep(np.clip((dur - tt) / 0.2, 0, 1))
    wet = band_noise(dur, 350.0, 1100.0, seed + 6) * env_l
    y = hi * 0.85 + low * 0.35 * env_l + wet * 0.2
    st = pan_mono(y, -0.2)
    st = reverb_stereo(st, decay=0.6, mix=0.18, seed=seed + 5, predelay=0.012, damp_hi=5500.0)
    return peak_norm(fade_edges(st, 0.006, 0.08), 0.88)


def make_bong_muc_bite(dur: float = 0.40, seed: int = 804) -> np.ndarray:
    """Cú cắn của Bóng Mực: tách răng + ực mực ướt + thịt trẹo."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    buf = np.zeros(n)
    # 2 tiếng tách răng
    for t0, amp in ((0.004, 1.0), (0.030, 0.78)):
        m = int(0.016 * SR)
        tt = np.arange(m) / SR
        crack = rng.standard_normal(m) * np.exp(-tt / 0.0032)
        crack = fft_filter(crack, 1700.0, 6800.0)
        crack += 0.5 * np.sin(K * rng.uniform(2400.0, 3600.0) * tt) * np.exp(-tt / 0.004)
        add_at(buf, crack, t0, amp)
    # ực mực ướt
    tt, m = tgrid(0.24)
    f = 165.0 * (64.0 / 165.0) ** (tt / 0.24)
    ph = K * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-tt / 0.055) * smoothstep(np.clip(tt / 0.006, 0, 1))
    nz = band_noise(0.24, 220.0, 1550.0, seed + 5) * np.exp(-tt / 0.05)
    chirp = np.sin(K * 470.0 * tt * np.exp(-tt / 0.04)) * np.exp(-tt / 0.022) * 0.3
    wet = body * 0.95 + nz * 0.55 + chirp
    add_at(buf, wet, 0.018, 0.9)
    # thịt trẹo (3 tiếng lép bép)
    for k in range(3):
        m = int(0.022 * SR)
        t = np.arange(m) / SR
        c = rng.standard_normal(m) * np.exp(-t / 0.004) * env_hann(m, 0.6)
        c = fft_filter(c, 500.0, 2800.0)
        add_at(buf, c, 0.12 + 0.045 * k + rng.uniform(0, 0.008), rng.uniform(0.25, 0.42))
    # thump ngực
    tom = np.sin(K * 74.0 * tt + 0.2) * np.exp(-tt / 0.06) * smoothstep(np.clip(tt / 0.005, 0, 1))
    add_at(buf, tom, 0.008, 0.42)
    st = pan_mono(buf, 0.0)
    st = reverb_stereo(st, decay=0.5, mix=0.10, seed=seed + 2, predelay=0.008, damp_hi=5200.0)
    return peak_norm(fade_edges(st, 0.003, 0.05), 0.95)


# ============================================================ ĐÔI MẮT LỚN / MỰC SỐNG
def make_mat_lon(dur: float = 3.2, seed: int = 901, peak_pos: float = 0.46) -> np.ndarray:
    """Đôi mắt lớn trong mực: ù trầm + thì thầm không khí + hợp âm bóng tối."""
    t, n = tgrid(dur)
    rng = np.random.default_rng(seed)
    u = t / dur
    if u.ndim == 0:
        pass
    if peak_pos > 0:
        env = np.where(u <= peak_pos, (u / peak_pos) ** 1.6, ((1.0 - u) / (1.0 - peak_pos)) ** 1.45)
    else:
        env = env_hann(n, 1.2)
    env = np.clip(env, 0.0, 1.0)
    # sub đập chậm
    sub = 0.55 * np.sin(K * 31.0 * t) + 0.38 * np.sin(K * 46.5 * t + 0.4)
    sub *= 0.78 + 0.22 * np.sin(K * 0.55 * t + 0.2)
    # không khí thì thầm
    airL = band_noise(dur, 850.0, 3200.0, seed + 2) * (0.6 + 0.4 * np.sin(K * 0.7 * t + 0.3) ** 2)
    airR = band_noise(dur, 900.0, 3400.0, seed + 5) * (0.6 + 0.4 * np.sin(K * 0.63 * t + 1.1) ** 2)
    # hợp âm bóng tối (Dm + Eb)
    choirL = np.zeros(n)
    choirR = np.zeros(n)
    for f in (146.83, 220.0, 293.66, 311.13, 440.0):
        for ch, dst in ((0, choirL), (1, choirR)):
            det = 1.0 + (0.0012 if ch == 0 else -0.0012)
            lfo = 0.65 + 0.35 * np.sin(K * rng.uniform(0.16, 0.34) * t + rng.uniform(0, K))
            dst += (np.sin(K * f * det * t + rng.uniform(0, K)) + 0.2 * np.sin(K * 2 * f * det * t + rng.uniform(0, K))) * lfo
    choirL /= 5.0
    choirR /= 5.0
    high = np.sin(K * 1174.66 * t + 0.3) * (0.6 + 0.4 * np.sin(K * 4.1 * t)) * 0.07
    L = sub * 0.55 + airL * 0.20 + choirL * 0.42 + high
    R = sub * 0.55 + airR * 0.20 + choirR * 0.42 + high
    st = np.stack([L, R], axis=1) * env[:, None]
    st = reverb_stereo(st, decay=2.0, mix=0.34, seed=seed + 8, predelay=0.04, damp_hi=3600.0)
    return peak_norm(fade_edges(st, 0.05, 0.12), 0.88)


def make_muc_slither(dur: float = 3.0, seed: int = 1001) -> np.ndarray:
    """Mực sống tràn vào từ bốn phía: trườn ướt + bong bóng + rùng mình trầm."""
    rng = np.random.default_rng(seed)
    t, n = tgrid(dur)
    u = t / dur
    buf = np.zeros((n, 2))
    # nền trườn
    ooze = band_noise(dur, 110.0, 560.0, seed + 2) * (0.4 + 0.6 * np.sin(np.pi * u) ** 0.7)
    ooze *= 0.65 + 0.35 * np.sin(K * 0.85 * t + 0.3) ** 2
    buf[:, 0] += ooze * 0.30
    buf[:, 1] += np.roll(ooze, 517) * 0.30
    sub = np.sin(K * 38.0 * t) * np.sin(np.pi * u) ** 1.1
    buf[:, 0] += sub * 0.25
    buf[:, 1] += sub * 0.25
    # từng đợt glop trườn (chia đều 2 bên trái/phải)
    n_events = 22
    for i in range(n_events):
        c = rng.uniform(0.04, dur - 0.25)
        pan = rng.uniform(-0.95, 0.95)
        d = rng.uniform(0.10, 0.26)
        pitch = rng.uniform(0.65, 1.55)
        tt, m = tgrid(d)
        f = (290.0 * pitch) * (88.0 * pitch / (290.0 * pitch)) ** (tt / d)
        ph = K * np.cumsum(f) / SR
        env = smoothstep(np.clip(tt / 0.01, 0, 1)) * np.exp(-tt / (d * 0.36))
        body = np.sin(ph) * env
        nz = band_noise(d, 240.0, 1700.0, seed + 30 + i) * env * 0.55
        chirp = np.sin(K * 560.0 * pitch * tt * np.exp(-tt / 0.035)) * np.exp(-tt / 0.028) * 0.22
        sig = body + nz + chirp
        g = rng.uniform(0.25, 0.75) * (0.55 + 0.45 * np.sin(np.pi * c / dur))
        add_at(buf, sig, c, g, pan)
    buf = reverb_stereo(buf, decay=1.5, mix=0.22, seed=seed + 7, predelay=0.03, damp_hi=4200.0)
    return peak_norm(fade_edges(buf, 0.2, 0.35), 0.9)


def make_muc_drip(seed: int = 1101) -> np.ndarray:
    """Giọt mực rơi "tõm" + gợn sóng cuối phim."""
    dur = 1.3
    n = int(dur * SR)
    buf = np.zeros(n)
    # tõm: bloop trầm rơi xuống
    tt, m = tgrid(0.26)
    f = 560.0 * (165.0 / 560.0) ** (tt / 0.26)
    ph = K * np.cumsum(f) / SR
    env = smoothstep(np.clip(tt / 0.004, 0, 1)) * np.exp(-tt / 0.062)
    bloop = np.sin(ph) * env + 0.35 * np.sin(2 * ph + 0.2) * np.exp(-tt / 0.03)
    add_at(buf, bloop, 0.01, 1.0)
    # plip nhỏ hơn lên theo sau
    tt2, m2 = tgrid(0.12)
    f2 = 250.0 * (480.0 / 250.0) ** (tt2 / 0.12)
    plip = np.sin(K * np.cumsum(f2) / SR) * smoothstep(np.clip(tt2 / 0.006, 0, 1)) * np.exp(-tt2 / 0.032)
    add_at(buf, plip, 0.058, 0.32)
    # bắn mực
    tt3, m3 = tgrid(0.32)
    splash = band_noise(0.32, 900.0, 4600.0, seed + 4)
    senv = smoothstep(np.clip(tt3 / 0.008, 0, 1)) * np.exp(-tt3 / 0.07)
    add_at(buf, splash * senv, 0.012, 0.42)
    # thump ngực
    tt4, m4 = tgrid(0.35)
    th = np.sin(K * (95.0 * np.exp(-tt4 / 0.05) + 45.0) * tt4) * np.exp(-tt4 / 0.09) * smoothstep(np.clip(tt4 / 0.005, 0, 1))
    add_at(buf, th, 0.008, 0.6)
    # gợn sóng nhỏ còn lại
    for k, ts in enumerate((0.42, 0.66)):
        tt5, m5 = tgrid(0.25)
        g = band_noise(0.25, 700.0, 2600.0, seed + 10 + k) * np.clip(np.sin(np.pi * tt5 / 0.25), 0.0, None) ** 1.7
        add_at(buf, g, ts, 0.08 * (1 - 0.3 * k))
    st = pan_mono(buf, 0.0)
    st = reverb_stereo(st, decay=1.5, mix=0.26, seed=seed + 8, predelay=0.03, damp_hi=4200.0)
    return peak_norm(fade_edges(st, 0.004, 0.25), 0.93)


# ============================================================ LỬA / GIÓ
def make_fire_bed(dur: float = 6.0, intensity: float = 0.7, seed: int = 1201,
                  fade: tuple[float, float] = (0.3, 0.5)) -> np.ndarray:
    """Lửa đuốc: tiếng rì rào + lép bép nổ tí tách (nền nhiệt)."""
    rng = np.random.default_rng(seed)
    t, n = tgrid(dur)
    buf = np.zeros((n, 2))
    # lửa rì
    roar = band_noise(dur, 85.0, 780.0, seed + 2)
    mod = 0.55 + 0.30 * smooth_rand(n, 0.22, seed + 3).clip(-1, 1) * 0.5 + 0.25 * np.sin(K * 0.9 * t + 0.4) ** 2
    roar *= np.clip(mod, 0.25, 1.2)
    buf[:, 0] += roar * 0.26
    buf[:, 1] += np.roll(roar, 233) * 0.26
    hiss = band_noise(dur, 450.0, 1500.0, seed + 4) * (0.5 + 0.5 * np.sin(K * 1.3 * t + 1.0) ** 2)
    buf[:, 0] += hiss * 0.05
    buf[:, 1] += np.roll(hiss, 311) * 0.05
    # tí tách
    n_pops = int(dur * (5.0 + 11.0 * intensity))
    for _ in range(n_pops):
        c = rng.uniform(0.03, dur - 0.04)
        pan = rng.uniform(-0.75, 0.75)
        m = int(rng.uniform(0.004, 0.014) * SR)
        tt = np.arange(m) / SR
        f = rng.uniform(1900.0, 5200.0)
        pop = np.sin(K * f * tt) * np.exp(-tt / (m / SR * 0.28))
        pop += rng.standard_normal(m) * np.exp(-tt / (m / SR * 0.22)) * 0.7
        pop *= env_hann(m, 0.35)
        add_at(buf, pop, c, 0.12 + 0.42 * rng.random() ** 2, pan)
    buf = fade_edges(buf, fade[0], fade[1])
    return peak_norm(buf, 0.9)


def make_night_wind(dur: float = 8.0, seed: int = 1301,
                    fade: tuple[float, float] = (0.8, 1.0)) -> np.ndarray:
    """Gió đêm rít qua đồng cỏ mực (nền không khí)."""
    rng = np.random.default_rng(seed)
    t, n = tgrid(dur)
    buf = np.zeros((n, 2))
    for ch in range(2):
        a = band_noise(dur, 140.0, 480.0, seed + 2 + ch * 11)
        b = band_noise(dur, 420.0, 1150.0, seed + 5 + ch * 11)
        c = band_noise(dur, 680.0, 980.0, seed + 8 + ch * 11)
        l1 = 0.5 + 0.5 * np.sin(K * 0.11 * t + 0.6 + ch)
        l2 = 0.5 + 0.5 * np.sin(K * 0.17 * t + 2.0 + 0.7 * ch) ** 2
        l3 = 0.5 + 0.5 * np.sin(K * 0.23 * t + 0.3 * ch) ** 3
        y = a * (0.55 + 0.45 * l1) + b * 0.55 * l2 + c * 0.35 * l3
        y *= 0.65 + 0.35 * np.sin(K * 0.07 * t + 1.2 + ch) ** 2
        buf[:, ch] = y
    buf = fade_edges(buf, fade[0], fade[1])
    return peak_norm(buf, 0.86)


# ============================================================ THƯ VIỆN NGHE THỬ
LIBRARY = [
    ("chim_rung.wav", "Chim rừng ban ngày", "Không khí — ban ngày", "Tiếng chim hót lảnh lót thưa trong đồng cỏ Xứ Mực.",
     lambda: make_forest_birds(10.0, density=0.65, seed=101)),
    ("de_dem.wav", "Dế đêm", "Không khí — chạng vạng/đêm", "Nhiều con dế gáy ri ri, nền báo đêm xuống.",
     lambda: make_cricket_bed(6.0, density=1.2, seed=201)),
    ("gio_dem.wav", "Gió đêm", "Không khí — đêm", "Gió rít nhẹ qua đồng cỏ mực.",
     lambda: make_night_wind(8.0, seed=1301)),
    ("cu_meo.wav", "Cú mèo", "Động vật — đêm", "Cú mèo hú 'hú… hú-hú' trầm ấm vang xa.",
     lambda: make_owl_hoots(3, seed=301)),
    ("qua_muc.wav", "Quạ mực", "Động vật — ban ngày", "Quạ đen mực kêu khàn khàn 'quạ… quạ…'.",
     lambda: make_crow_caws(2, seed=401)),
    ("tho_muc.wav", "Thỏ Mực", "Động vật — ban ngày", "Thỏ Mực khịt mũi, rít khe khẽ và sột soạt cỏ.",
     lambda: make_tho_muc(seed=502)),
    ("cho_muc_howl.wav", "Chó Mực hoang", "Động vật — đêm", "Tiếng tru dài, xa, lạnh gáy của chó mực hoang.",
     lambda: make_wolf_howl(seed=601)),
    ("bong_doi_emerge.wav", "Bóng Đói trồi lên", "Quái — Bóng Đói", "Ùng ục trầm dâng lên từ vũng mực.",
     lambda: make_bong_doi_emerge(2.7, seed=702)),
    ("bong_doi_roar.wav", "Bóng Đói gầm", "Quái — Bóng Đói", "Tiếng gầm trầm đục, ọc ọc khi trồi khỏi mực.",
     lambda: make_bong_doi_roar(1.4, seed=701)),
    ("bong_doi_breath.wav", "Bóng Đói thở", "Quái — Bóng Đói", "Hơi thở ọc ọc trong bóng tối.",
     lambda: make_bong_doi_breath(1.7, seed=703)),
    ("bong_doi_screech.wav", "Bóng Đói rít", "Quái — Bóng Đói", "Tiếng rít đau đớn khi bị đuốc quét trúng.",
     lambda: make_bong_doi_screech(0.95, seed=704)),
    ("bong_muc_chitter.wav", "Bóng Mực rít răng", "Quái — Bóng Mực", "Răng lách tách + gầm gừ ướt.",
     lambda: make_bong_muc_chitter(0.62, seed=801)),
    ("bong_muc_skitter.wav", "Bóng Mực bò", "Quái — Bóng Mực", "Chân nhỏ rào rào lướt trên cỏ.",
     lambda: make_bong_muc_skitter(0.92, seed=802)),
    ("bong_muc_hiss.wav", "Bóng Mực xì hơi", "Quái — Bóng Mực", "Hít hà xì hơi khi bị lửa xua.",
     lambda: make_bong_muc_hiss(0.58, seed=803)),
    ("bong_muc_bite.wav", "Bóng Mực cắn", "Quái — Bóng Mực", "Tách răng + ực mực ướt + thịt trẹo.",
     lambda: make_bong_muc_bite(0.40, seed=804)),
    ("mat_lon.wav", "Đôi mắt lớn", "Quái — Đôi mắt lớn", "Ù trầm + thì thầm không khí + hợp âm bóng tối.",
     lambda: make_mat_lon(3.2, seed=901)),
    ("muc_slither.wav", "Mực sống trườn", "Quái — Mực sống", "Mực sống trườn ướt, bong bóng, ập vào bốn phía.",
     lambda: make_muc_slither(3.0, seed=1001)),
    ("muc_drip.wav", "Giọt mực rơi", "Quái — Mực sống", "Giọt mực 'tõm' + plip + gợn sóng.",
     lambda: make_muc_drip(seed=1101)),
    ("lua_crackle.wav", "Lửa đuốc", "Vật phẩm — lửa", "Lửa rì rào + lép bép tí tách.",
     lambda: make_fire_bed(6.0, intensity=0.8, seed=1201)),
]


def write_wav(path: Path, x: np.ndarray, sr: int = SR) -> None:
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    y = np.clip(x, -0.999, 0.999)
    pcm = (y * 32767.0).astype(np.int16)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(pcm.shape[1])
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def build_library() -> list[dict]:
    LIB_DIR.mkdir(parents=True, exist_ok=True)
    meta = []
    preview_chunks = []
    gap = np.zeros((int(0.35 * SR), 2))
    for fname, label, category, desc, fn in LIBRARY:
        x = tp_norm(fn(), -1.5)  # true peak ≤ −1.5 dBFS (chừa biên cho MP3/AAC)
        write_wav(LIB_DIR / fname, x)
        dur = len(x) / SR
        rms = float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9))
        pk = float(20 * np.log10(np.max(np.abs(x)) + 1e-9))
        tp = true_peak_db(x)
        meta.append({"file": fname, "label": label, "category": category, "desc": desc,
                     "duration": round(dur, 2), "peak_dbfs": round(pk, 1), "true_peak_dbfs": round(tp, 1),
                     "rms_dbfs": round(rms, 1)})
        # chuẩn hoá nhẹ từng clip khi ghép nghe thử (tránh clip quá nhỏ / quá to)
        g = min(1.0, 0.80 / (np.max(np.abs(x)) + 1e-9))
        preview_chunks.append(x * g)
        preview_chunks.append(gap)
        print(f"  {fname:24s} {dur:5.2f}s  peak {pk:5.1f} dBFS  TP {tp:5.1f} dBFS  rms {rms:5.1f} dBFS", flush=True)
    out_json = LIB_DIR / "bestiary.json"
    out_json.write_text(json.dumps({"sr": SR, "count": len(meta), "sounds": meta}, ensure_ascii=False, indent=1),
                        encoding="utf-8")

    # bản ghép nghe thử tất cả tiếng (mp3) — chuẩn −14 LUFS, true peak ≤ −1 dBFS
    montage = np.concatenate(preview_chunks, axis=0)
    montage = peak_norm(montage, 0.89)
    tmp_dir = TMP_DIR if TMP_DIR.exists() else Path(tempfile.gettempdir())
    tmp_wav = tmp_dir / "bestiary_montage.wav"
    write_wav(tmp_wav, montage)
    out_mp3 = LIB_DIR / "preview_bestiary.mp3"
    i_final, tp_final = master_preview(tmp_wav, out_mp3)
    try:
        tmp_wav.unlink()
    except OSError:
        pass
    print(f"Thư viện {len(meta)} tiếng → {LIB_DIR} (+ preview_bestiary.mp3, {len(montage)/SR:.1f}s, "
          f"{i_final:.1f} LUFS, TP {tp_final:.1f} dBFS)", flush=True)
    return meta


if __name__ == "__main__":
    build_library()

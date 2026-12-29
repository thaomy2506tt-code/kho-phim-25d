# -*- coding: utf-8 -*-
"""Trộn âm thanh Tập 02 (160.45s): ep02_narration.mp3 + BGM ~40% + SFX/foley đồng bộ -> master.wav (-14 LUFS)."""
import subprocess
import sys
import numpy as np
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = 48000
DUR = 160.45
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


def _sfx_splash(rng, dur=0.72):
    """Nước bắn: burst noise + vài giọt lộp bõm rơi sau."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    # lowpass-ish thân nước + highpass giọt
    body = np.convolve(noise, np.ones(24) / 24, mode="same")
    hi = np.concatenate([[0.0], np.diff(noise)])
    env = np.exp(-t * 5.5) * (1.0 - np.exp(-t * 65))
    sig = body * env * 0.55 + hi * np.exp(-t * 10) * 0.30
    for k in range(4):
        t0 = 0.12 + 0.11 * k + 0.02 * k * k
        i0 = int(t0 * SR)
        if i0 >= n:
            break
        m = n - i0
        tt = np.arange(m) / SR
        f = 680 + 190 * k
        sig[i0:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 34) * 0.16
    return sig


def _sfx_ignite(rng, dur=0.75):
    """Lửa bùng TÁCH: whoosh trầm + crackle lách tách."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    low = np.convolve(noise, np.ones(42) / 42, mode="same")
    env = np.exp(-t * 4.2) * (1.0 - np.exp(-t * 45))
    sig = low * env * 1.35
    for k in range(7):
        t0 = 0.03 + 0.085 * k
        i0 = int(t0 * SR)
        m = min(n - i0, int(0.04 * SR))
        if m <= 0:
            break
        tt = np.arange(m) / SR
        sig[i0:i0 + m] += rng.normal(0, 1, m) * np.exp(-tt * 95) * (0.30 - 0.03 * k)
    return sig


def _sfx_munch(rng, dur=0.24):
    """Tiếng nhai giòn nhỏ."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    return rng.normal(0, 1, n) * np.exp(-((t - 0.06) ** 2) / 0.0022) * 0.28 + \
        rng.normal(0, 1, n) * np.exp(-((t - 0.15) ** 2) / 0.0024) * 0.20


def _sfx_boing(rng, dur=0.38):
    """Nhân sâm bật dậy: tiếng lò xo tưng tửng."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 260 + 520 * t / dur
    wob = np.sin(2 * np.pi * 18 * t) * 0.18
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + wob) * np.exp(-t * 7.5) * 0.42


def build_sfx():
    rng = np.random.default_rng(2026)
    sfx = np.zeros((N, 2), dtype=np.float64)
    # Lật sách S02 & S08 & S10 & S11 & S12 & S13
    _add(sfx, _sfx_page(rng), 7.05, 0.55)
    _add(sfx, _sfx_page(rng), 57.91, 0.55, pan=-0.1)   # S08 53.99+3.92
    _add(sfx, _sfx_page(rng), 82.5, 0.40, pan=0.05)    # S10 night2 nhẹ
    _add(sfx, _sfx_page(rng), 114.92, 0.52, pan=0.05)  # S12 (science_backpack) 109.32+5.60
    _add(sfx, _sfx_page(rng), 138.74, 0.58)            # S13 (night3) 135.32+3.42
    # S03 chế rìu: CỐP! lúc 1.42
    _add(sfx, _sfx_chop(rng), 13.05, 0.65)
    # S04 chặt cây 4 nhịp cộp + thân đổ + rìu gãy rắc + ghép rìu mới
    for ht in (19.11, 19.91, 20.71, 21.51):
        _add(sfx, _sfx_chop(rng), ht, 0.66, pan=0.2)
    _add(sfx, _sfx_snap(rng), 22.18, 0.74, pan=0.1)        # 17.96+4.22 rìu gãy
    _add(sfx, _sfx_ignite(rng, 0.9), 22.56, 0.42, pan=0.15)  # cây đổ ầm + bụi
    _add(sfx, _sfx_chop(rng), 22.62, 0.60, pan=0.2)
    _add(sfx, _sfx_chop(rng), 29.51, 0.52)                 # 17.96+11.55 rìu mới hoàn thành
    # S05 ếch nhảy ùm xuống hố nước 31.25+4.02
    _add(sfx, _sfx_splash(rng, 0.78), 35.27, 0.62, pan=0.32)
    _add(sfx, _sfx_splash(rng, 0.45), 35.68, 0.30, pan=0.32)
    # S06 bầy ếch quật lưỡi bốp + đồ đạc rơi lả tả
    _add(sfx, _sfx_slap(rng), 39.60, 0.55, pan=-0.12)
    _add(sfx, _sfx_slap(rng), 41.10, 0.55, pan=0.10)
    _add(sfx, _sfx_slap(rng), 42.60, 0.55, pan=-0.05)
    for dt, pn, gn in ((40.82, -0.35, 0.30), (42.12, -0.15, 0.30), (42.14, 0.05, 0.26),
                       (43.70, -0.42, 0.30), (43.72, 0.30, 0.28)):
        _add(sfx, _sfx_chop(rng), dt, gn, pan=pn)
    # S07 né đòn vung tay hạ 2 con (48.5+1.86, +2.78) + chiến lợi phẩm rơi
    _add(sfx, _sfx_slap(rng), 50.36, 0.46, pan=0.18)
    _add(sfx, _sfx_slap(rng), 51.28, 0.46, pan=0.22)
    for dt, pn in ((52.04, -0.3), (52.12, -0.05), (52.18, 0.1)):
        _add(sfx, _sfx_chop(rng), dt, 0.22, pan=pn)
    # S08 TÁCH! lửa bùng 53.99+8.62=62.61 + xèo nướng tới lúc ăn + nhai
    _add(sfx, _sfx_ignite(rng, 0.9), 62.61, 0.62, pan=0.16)
    _add(sfx, _sfx_sizzle(rng, 2.6), 62.78, 0.50, pan=0.14)
    _add(sfx, _sfx_sizzle(rng, 2.7), 65.30, 0.46, pan=0.14)
    _add(sfx, _sfx_munch(rng), 68.50, 0.62)
    _add(sfx, _sfx_munch(rng), 69.12, 0.60)
    # S09 nhân sâm bật dậy chạy trốn (71.49+2.02, +3.04, +3.68)
    _add(sfx, _sfx_boing(rng), 73.51, 0.52, pan=-0.05)
    _add(sfx, _sfx_boing(rng), 74.53, 0.58, pan=0.25)
    _add(sfx, _sfx_chop(rng), 75.17, 0.30, pan=0.25)
    _add(sfx, _sfx_slap(rng), 76.64, 0.34, pan=-0.1)      # Vối hụt đà ngã sấp
    # S10 Đêm 2: lửa lách tách nền + bóng đen rụt (nhẹ)
    _add(sfx, _sfx_sizzle(rng, 1.8), 86.0, 0.18, pan=0.10)
    _add(sfx, _sfx_sizzle(rng, 1.6), 92.0, 0.16, pan=0.10)
    # S11 chế cuốc (100.0+3.32=103.32) + KENG 4 nhịp + đá nứt vàng rơi
    _add(sfx, _sfx_chop(rng), 103.32, 0.56, pan=-0.05)
    for kt, pn in ((104.05, 0.22), (105.05, 0.18), (106.05, 0.24), (107.05, 0.20)):
        _add(sfx, _sfx_clink(), kt, 0.58, pan=pn)
    _add(sfx, _sfx_snap(rng), 107.65, 0.62, pan=0.2)        # 100.0+7.65 đá nứt
    _add(sfx, _sfx_chop(rng), 107.69, 0.50, pan=0.2)
    for k in range(7):                                      # vàng rơi lộp bộp
        _add(sfx, _sfx_clink(), 107.83 + 0.075 * k, 0.10 + 0.02 * (k % 3), pan=float(rng.uniform(-0.25, 0.35)))
    # S12 dựng Máy Khoa Học (109.32+2.15=111.47) + bánh răng quay + ba lô cỏ (18.9s từ S12 start)
    _add(sfx, _sfx_clink(), 111.47, 0.46, pan=0.26)
    _add(sfx, _sfx_gear(rng, 0.34), 111.49, 0.50, pan=0.26)   # thân mở máy bật rì rầm
    for gt in (113.89, 116.29, 118.69, 121.09, 123.49):
        _add(sfx, _sfx_gear(rng, 2.5), gt, 0.32, pan=0.24)
    _add(sfx, _sfx_chop(rng), 128.22, 0.44, pan=-0.15)        # 109.32+18.9 ba lô rơi xuống đất
    _add(sfx, _sfx_clink(), 128.82, 0.22, pan=-0.15)          # khoác ba lô lên lưng
    # S13 đêm 3: máy chạy rì rầm + lật trang cảnh báo (135.32+3.42=138.74)
    for gt in (135.60, 138.10, 140.60, 143.10, 145.60, 148.10, 150.60, 153.10):
        _add(sfx, _sfx_gear(rng, 2.5), gt, 0.20, pan=0.26)
    # S14 giọt mực rơi (157.32+0.32=157.64) + bắn tung tóe
    _add(sfx, _sfx_drop(), 157.64, 0.55)
    _add(sfx, _sfx_splash(rng, 0.5), 157.85, 0.42)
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
        "-af", "loudnorm=I=-14:TP=-1:LRA=7",
        "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "2", str(out_wav)
    ], input=premix.astype(np.float32).tobytes(), check=True)
    print("WROTE:", out_wav, f"DUR={DUR}s (voice + 40% BGM + SFX)")


if __name__ == "__main__":
    main()

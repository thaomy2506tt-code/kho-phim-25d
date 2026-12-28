# -*- coding: utf-8 -*-
"""Trộn phim XỨ MỰC Tập 01 (v3 — âm thanh ma mị + sở thú động vật/quái mực, 143.20s).

Nguồn âm thanh (100% original):
  • Giọng kể + lời Vối:  08-am-thanh/narration.mp3 (TTS vi-VN-NamMinhNeural, TOTAL=143.20)
  • Nhạc nền:            08-am-thanh/music/original/xu-muc-tap01-bgm.wav
                          (compose_bgm.py: MIDI → FluidSynth + GeneralUser-GS → −14 LUFS, 143.20s)
  • Tiếng động vật/quái: sfx_bestiary.py (numpy/scipy thuần, offline)
  • Tiếng động foley:    các hàm tổng hợp trong file này (whoosh, chime, spark…)

Đọc:  narration.mp3 + BGM wav
Ghi:  master.wav (48 kHz stereo, 143.20s, −14 LUFS, TP ≤ −1.2 dBFS)
      stems/{voice,music,sfx,bestiary,ambience}.wav
      cue_sheet.json (mốc mọi tiếng + thống kê)

Chạy:
  python3 build_mix.py                         # ghi chính thức vào 08-am-thanh/
  python3 build_mix.py --out /tmp/pre.wav --stems /tmp/stems_pre
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, lfilter, sosfiltfilt

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
if str(OUT) not in sys.path:
    sys.path.insert(0, str(OUT))
import sfx_bestiary as B  # noqa: E402

BGM_PATH = OUT / "music" / "original" / "xu-muc-tap01-bgm.wav"
STEMS = OUT / "stems"

SR = 48000
DUR = 143.20          # S35 nới 137.20–143.20 (giọt mực → mắt → nụ cười quỷ mị + CTA)
TOTAL = 143.20
N = int(SR * DUR)
K = 2.0 * np.pi
FF = "ffmpeg"
FP = "ffprobe"
TMP_ROOT = Path(os.environ.get("TMPDIR") or tempfile.gettempdir())

# mốc khớp scene_v3 / timeline_v3 (35 shot, 143.20s)
BITE_TIMES = [106.95, 107.55, 108.15, 108.75, 109.35, 109.95, 110.55, 111.15, 111.75, 112.35, 112.95, 113.55]
BGM_RMS_PRE_DB = -17.5          # RMS nhạc nền trước khi duck (dBFS) — đủ rõ giai điệu nhưng không lấn giọng
TARGET_LUFS = -14.0
TARGET_TP_MAX = -1.2               # chừa biên cho AAC overshoot để MP4 giải mã vẫn ≤ −1.0 dBFS
# trộm giọng kể: ducking vừa phải + dynamic EQ nhẹ băng tiếng nói (280–4500 Hz)
DUCK_MUSIC = 0.35               # giảm tối đa 35% (−3,7 dB) khi có giọng
DUCK_SFX = 0.30                 # giảm tối đa 30% (−3,1 dB) khi có giọng
DYN_BAND_LO = 280.0
DYN_BAND_HI = 4500.0
DYN_SEP_DB = 8.0                # băng tiếng nói của nền thấp hơn giọng ~8 dB để nhạc vẫn nghe rõ
DYN_MAX_CUT_DB = 8.0            # cắt vừa đủ nhường giọng mà không làm chìm nhạc nền
DYN_FLOOR_DB = -52.0            # ngưỡng coi là có giọng trong băng tiếng nói
DYN_GATE_RAMP_DB = 6.0          # act = 1 khi giọng ≥ floor + ramp (−46 dB)


# ================================================================ tiện ích
def tgrid(dur):
    n = int(round(dur * SR))
    return np.arange(n, dtype=np.float64) / SR, n


def norm_peak(y):
    return y / (np.max(np.abs(y)) + 1e-9)


def band_noise(dur, lo, hi, seed=0):
    t, n = tgrid(dur)
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(n)
    X = np.fft.rfft(x)
    f = np.maximum(np.fft.rfftfreq(n, 1.0 / SR), 1e-3)
    H = 1.0 / np.sqrt(1.0 + (lo / f) ** 4) / np.sqrt(1.0 + (f / hi) ** 4)
    y = np.fft.irfft(X * H, n)
    return norm_peak(y)


def add_mono(buf, sig, t0, gain=1.0, pan=0.0):
    i0 = int(round(t0 * SR))
    if i0 >= N:
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    n = min(len(sig), N - i0)
    if n <= 0:
        return
    gl = gain * (1.0 - 0.35 * pan)
    gr = gain * (1.0 + 0.35 * pan)
    s = sig[:n]
    buf[i0:i0 + n, 0] += s * gl
    buf[i0:i0 + n, 1] += s * gr


def add_st(buf, sig, t0, gain=1.0, pan=0.0):
    """Thêm tín hiệu stereo (hoặc mono) vào buf; pan = −1 trái … +1 phải (cân bằng nhẹ)."""
    if sig.ndim == 1:
        add_mono(buf, sig, t0, gain, pan)
        return
    i0 = int(round(t0 * SR))
    if i0 >= N:
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    n = min(len(sig), N - i0)
    if n <= 0:
        return
    gl = gain * (1.0 - 0.55 * max(0.0, pan))
    gr = gain * (1.0 - 0.55 * max(0.0, -pan))
    s = sig[:n]
    buf[i0:i0 + n, 0] += s[:, 0] * gl
    buf[i0:i0 + n, 1] += s[:, 1] * gr


def thump(f0=110.0, f1=44.0, dur=0.5, tau=0.12, attack=0.004, click=0.0):
    t, n = tgrid(dur)
    f = f1 + (f0 - f1) * np.exp(-t / max(tau * 0.6, 1e-3))
    ph = K * np.cumsum(f) / SR
    env = np.minimum(1.0, t / max(attack, 1e-4)) * np.exp(-t / max(tau, 1e-4))
    y = np.sin(ph) * env
    if click > 0:
        rng = np.random.default_rng(99)
        y += rng.standard_normal(n) * np.exp(-t / 0.004) * click * 0.5
    return norm_peak(y)


def whoosh(dur, lo=250.0, hi=2400.0, peak=0.55, seed=0, shape=1.5, sweep=True):
    t, n = tgrid(dur)
    u = t / max(dur, 1e-6)
    a = band_noise(dur, lo, lo * 3.0 + 60.0, seed)
    if sweep:
        b = band_noise(dur, max(hi / 3.0, hi - 120.0), hi, seed + 11)
        y = a * (1.0 - u) ** 0.7 + b * (u ** 0.7)
    else:
        y = a
    env = np.where(u < peak, (u / max(peak, 1e-3)) ** shape, ((1.0 - u) / max(1.0 - peak, 1e-3)) ** shape)
    return norm_peak(y * env)


def riser(dur, f0=160.0, f1=900.0, seed=0, noise_amt=0.45):
    t, n = tgrid(dur)
    u = t / max(dur, 1e-6)
    f = f0 * (f1 / f0) ** u
    ph = K * np.cumsum(f) / SR
    tone = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * 0.5
    nz = band_noise(dur, 300.0, 3500.0, seed)
    env = u ** 2.2
    env *= 0.85 + 0.15 * np.sin(K * (4.0 + 14.0 * u) * t)
    y = (tone * (1.0 - noise_amt) + nz * noise_amt * 1.4) * env
    m = min(int(0.03 * SR), n)
    y[-m:] *= np.linspace(1.0, 0.0, m)
    return norm_peak(y)


def chime(freqs, dur=0.55, gap=0.0, tau=0.28):
    n = int((dur + gap * len(freqs)) * SR)
    y = np.zeros(n)
    for k, f in enumerate(freqs):
        t, nk = tgrid(dur)
        w = np.sin(K * f * t) + 0.35 * np.sin(K * 2.01 * f * t) + 0.15 * np.sin(K * 3.0 * t)
        env = np.minimum(1.0, t / 0.003) * np.exp(-t / (dur * tau))
        i = int(k * gap * SR)
        m = min(nk, n - i)
        if m > 0:
            y[i:i + m] += w[:m] * env[:m]
    return norm_peak(y)


def spark(seed=0, dur=0.22):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    y = np.zeros(n)
    for k in range(4):
        t0 = rng.uniform(0, dur * 0.55)
        m = int(0.03 * SR)
        tt = np.arange(m) / SR
        f = rng.uniform(2800.0, 5200.0)
        sig = np.sin(K * f * tt) * np.exp(-tt / 0.006) + 0.5 * rng.standard_normal(m) * np.exp(-tt / 0.003)
        i = int(t0 * SR)
        mm = min(m, n - i)
        y[i:i + mm] += sig[:mm] * rng.uniform(0.5, 1.0)
    return norm_peak(y)


def squelch(seed=0, dur=0.24, pitch=1.0):
    t, n = tgrid(dur)
    f = (120.0 + 80.0 * np.exp(-t / 0.04)) * pitch
    ph = K * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.055) * np.minimum(1.0, t / 0.004)
    nz = band_noise(dur, 180.0, 1400.0, seed + 3) * np.exp(-t / 0.035)
    chirp = np.sin(K * (520.0 * pitch) * t * np.exp(-t / 0.03)) * np.exp(-t / 0.025) * 0.25
    return norm_peak(body * 0.9 + nz * 0.55 + chirp)


def tick(f=1250.0, dur=0.09, seed=0):
    t, n = tgrid(dur)
    y = (np.sin(K * f * t) + 0.5 * np.sin(K * f * 1.52 * t) + 0.25 * np.sin(K * f * 2.13 * t)) * np.exp(-t / 0.018)
    y += band_noise(dur, 1500.0, 5000.0, seed) * 0.35 * np.exp(-t / 0.006)
    y *= np.minimum(1.0, t / 0.0015)
    return norm_peak(y)


def growl(dur=1.1, f=58.0, seed=0):
    t, n = tgrid(dur)
    am = 0.55 + 0.45 * np.sin(K * 7.5 * t - 0.5) ** 2
    pulse = 0.4 + 0.6 * np.abs(np.sin(K * 2.3 * t + 0.3)) ** 3
    w = np.sin(K * f * t) + 0.5 * np.sin(K * 2 * f * t + 0.4) + 0.3 * np.sin(K * 3 * f * t)
    nz = band_noise(dur, 60.0, 320.0, seed)
    y = (w * 0.5 + nz * 0.6) * am * pulse
    u = t / dur
    y *= np.sin(np.pi * np.clip(u, 0.0, 1.0)) ** 0.8
    return norm_peak(y)


# ================================================================ NHẠC NỀN (FluidSynth score)
def read_wav_stereo(path, n=N):
    w = wave.open(str(path), "rb")
    sr = w.getframerate()
    ch = w.getnchannels()
    raw = w.readframes(w.getnframes())
    w.close()
    x = np.frombuffer(raw, dtype=np.int16).astype(float) / 32768.0
    if ch == 1:
        x = np.stack([x, x], axis=1)
    else:
        x = x.reshape(-1, ch)[:, :2]
    if sr != SR:
        raise RuntimeError(f"Sample rate {sr} != {SR}: {path}")
    out = np.zeros((n, 2))
    m = min(len(x), n)
    out[:m] = x[:m]
    return out


def build_music(bgm_path, cues):
    if not os.path.exists(bgm_path):
        raise RuntimeError("Thiếu nhạc nền — chạy trước: python3 compose_bgm.py --theme investigation --seed 3 --duration 143.20 --out music/original/xu-muc-tap01-bgm.mp3")
    m = read_wav_stereo(bgm_path)
    rms = math.sqrt(float(np.mean(m ** 2)) + 1e-12)
    g = 10.0 ** (BGM_RMS_PRE_DB / 20.0) / rms
    m *= g
    cues.append({"t": 0.0, "name": "BGM: Xứ Mực — Tập 01 (FluidSynth + GeneralUser-GS)", "category": "music",
                 "gain": round(g, 4), "note": "nhạc nền chính, duck −55% + dynamic EQ băng tiếng nói khi có giọng kể"})
    # lớp sub thiết kế (thêm lực cho các cú đập lớn — rất khẽ, cùng stem music)
    subs = [
        (4.04, 0.075, 90, 36, 0.75, 0.24),
        (24.35, 0.085, 86, 34, 1.2, 0.30),     # HUD trượt vào / mực sống
        (59.10, 0.150, 94, 32, 1.4, 0.36),     # lửa bùng S16
        (72.40, 0.170, 100, 36, 1.2, 0.28),    # Bóng Đói trồi S19
        (92.75, 0.090, 82, 38, 1.0, 0.25),    # đuốc tụt S25
        (106.32, 0.130, 90, 34, 1.2, 0.30),   # cắn bắt đầu S28
        (118.26, 0.130, 112, 32, 1.35, 0.32), # relight S30
        (132.94, 0.090, 82, 38, 1.0, 0.25),   # thẻ NGÀY 2 S34
    ]
    for t, gs, f0, f1, d, tau in subs:
        if t >= DUR:
            continue
        add_mono(m, thump(f0, f1, d, tau), t, gs)
        cues.append({"t": round(t, 2), "name": "sub thump", "category": "music", "gain": gs})
    return m


# ================================================================ FOLEY (người / đồ vật)
def build_foley(cues):
    s = np.zeros((N, 2))

    def P(name, sig, t, gain, pan=0.0, cat="foley"):
        if t >= DUR:
            return
        add_mono(s, sig, t, gain, pan)
        cues.append({"t": round(t, 3), "name": name, "category": cat, "gain": gain, "pan": round(pan, 2)})

    # s01-s02: hộp mực rơi + dòng xoáy
    P("hộp mực rơi", whoosh(0.4, 100.0, 900.0, peak=0.3, seed=201, shape=1.4), 1.6, 0.14, cat="foley")
    P("dòng xoáy kéo", whoosh(1.6, 60.0, 700.0, peak=0.5, seed=202, shape=1.2), 5.4, 0.12, cat="foley")
    # HUD trượt vào
    P("HUD trượt vào", whoosh(0.28, 300.0, 1400.0, peak=0.5, seed=203), 24.35, 0.055, cat="hud")
    # nhặt đồ
    P("nhặt Cỏ Khô #1", chime([523.25, 783.99], 0.42, tau=0.22), 39.43, 0.11, cat="hud")
    P("nhặt Cỏ Khô #2", chime([587.33, 880.0], 0.42, tau=0.22), 41.57, 0.11, cat="hud")
    P("nhặt Cành Khô #1", chime([659.25, 987.77], 0.40, tau=0.22), 43.85, 0.105, pan=-0.1, cat="hud")
    P("nhặt Cành Khô #2", chime([698.46, 1046.5], 0.40, tau=0.22), 44.45, 0.105, pan=0.1, cat="hud")
    # đá lửa
    P("đá lửa tách 1", spark(seed=204), 52.1, 0.15, pan=-0.1, cat="foley")
    P("đá lửa tách 2", spark(seed=205), 52.25, 0.13, pan=0.1, cat="foley")
    P("đá lửa chime", chime([740.0, 1108.7], 0.42, tau=0.22), 52.15, 0.09, cat="hud")
    # đóng dấu XONG + Bó Đuốc
    P("đóng dấu XONG", thump(150, 70, 0.25, 0.06), 54.53, 0.15, cat="hud")
    P("Bó Đuốc! chime", chime([523.25, 659.25, 783.99], 0.5, gap=0.05, tau=0.26), 54.70, 0.10, cat="hud")
    # quẹt đá lửa → lửa bùng
    P("quẹt đá lửa 1", spark(seed=206), 59.10, 0.14, pan=-0.15, cat="foley")
    P("quẹt đá lửa 2", spark(seed=207), 59.25, 0.16, pan=0.15, cat="foley")
    P("lửa bùng whoosh", whoosh(0.62, 160.0, 2200.0, peak=0.18, seed=208, shape=1.6), 59.4, 0.21, cat="foley")
    P("lửa bùng thump", thump(95, 55, 0.4, 0.10), 59.5, 0.13, cat="foley")
    # 3 nhịp tick chạng vạng (S17: 66.6/67.2/67.8)
    for i, tk in enumerate((66.6, 67.2, 67.8)):
        P(f"tick chạng vạng #{i+1}", tick(1300 + 110 * i, 0.09, seed=210 + i), tk, 0.15, pan=-0.25 + 0.25 * i, cat="hud")
    # mực sống + Bóng Đói trồi (S19/S20 ~72.4)
    P("mực sống trườn vào", squelch(seed=221, dur=0.4, pitch=0.7), 72.4, 0.12, cat="foley")
    P("Bóng Đói trồi lên", whoosh(1.2, 80.0, 600.0, peak=0.7, seed=222), 72.8, 0.14, cat="foley")
    # tay đen thò vào / bỏng (S21 ~79.57)
    P("bàn tay đen XÈO", whoosh(0.5, 400.0, 3000.0, peak=0.25, seed=223, shape=1.5), 79.57, 0.16, cat="foley")
    P("bốc khói sizzle", squelch(seed=224, dur=0.5, pitch=0.9), 80.5, 0.10, cat="foley")
    # 3 nhịp tick đêm (S18: 68.35/68.95/69.55)
    for i, tk in enumerate((68.35, 68.95, 69.55)):
        P(f"tick đêm #{i+1}", tick(1250 + 90 * i, 0.09, seed=230 + i), tk, 0.14, pan=-0.2 + 0.2 * i, cat="hud")
    # đuốc tụt từ 62% → 31% (S25)
    P("thanh đuốc tick", tick(1100.0, 0.07, seed=240), 92.75, 0.10, cat="hud")
    P("thanh đuốc chime", chime([880.0], 0.35, tau=0.2), 92.9, 0.05, cat="hud")
    # BÓNG ĐUỐC rơi + XÈO + splash (S27 ~101.27–103.6)
    P("đuốc tuột tay", whoosh(0.5, 200.0, 1600.0, peak=0.3, seed=244, shape=1.3), 101.6, 0.12, cat="foley")
    P("đuốc rơi XÈO", whoosh(0.8, 150.0, 2600.0, peak=0.2, seed=245, shape=1.4), 102.6, 0.20, cat="foley")
    P("đuốc chìm splash", squelch(seed=246, dur=0.5, pitch=0.6), 103.6, 0.17, cat="foley")
    P("lửa tắt sizzle", squelch(seed=247, dur=0.6, pitch=0.7), 104.0, 0.11, cat="foley")
    # 12 nhịp cắn Bóng Mực theo BITE_TIMES (S28)
    for i, bt in enumerate(BITE_TIMES):
        g = 0.125 if i >= 5 else 0.115
        add_mono(s, thump(140, 60, 0.2, 0.05), bt, g * 0.7, pan=0.12 * (-1) ** i)
        cues.append({"t": round(bt, 2), "name": f"cắn — thump ngực #{i+1}", "category": "foley", "gain": round(g * 0.7, 3)})
    # vung đuốc đè lại (S30 ~118.26)
    P("vung đuốc riser", riser(0.42, 240, 1400, seed=251, noise_amt=0.75), 118.26, 0.13, cat="foley")
    P("vung đuốc whoosh", whoosh(0.5, 700.0, 5200.0, peak=0.15, seed=252, shape=2.0), 118.6, 0.24, cat="foley")
    # bụng đói growl (S33 ~131.8, S34 ~133.4)
    P("bụng đói ọc ọc (S33)", growl(1.15, 62.0, seed=260), 131.8, 0.095, cat="foley")
    P("bụng đói growl (S34)", growl(0.7, 64.0, seed=261), 133.4, 0.09, cat="foley")
    # thẻ NGÀY 2 (S34 ~134.22)
    P("thẻ NGÀY 2 whoosh", whoosh(0.45, 250.0, 900.0, peak=0.35, seed=264), 134.22, 0.10, cat="hud")
    P("thẻ NGÀY 2 thump", thump(80, 42, 0.8, 0.2), 134.3, 0.14, cat="hud")
    # giọt mực cuối (S35 ~137.2)
    P("giọt mực squelch", squelch(seed=270, dur=0.32, pitch=0.62), 137.2, 0.18, cat="foley")
    P("giọt mực whoosh", whoosh(0.45, 600.0, 2600.0, peak=0.25, seed=271), 137.2, 0.085, cat="foley")
    for i, ts in enumerate((137.6, 137.95, 138.3)):
        P(f"gợn sóng chime #{i+1}", chime([660.0 - 40.0 * i, 990.0 - 60.0 * i], 0.9, tau=0.35),
          ts, 0.045 * (1.0 - 0.22 * i), cat="foley")
    t, n = tgrid(1.05)
    rip = band_noise(1.05, 900.0, 2000.0, seed=272) * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5
    P("gợn sóng noise", rip, 137.6, 0.028, cat="foley")
    # S35 mới: nụ cười quỷ mị nở đồng bộ mắt (1.26–2.12s → abs 138.46–139.32) + khép mắt tan vào đen (~142.45)
    P("nụ cười quỷ mị — whoosh nở", whoosh(0.62, 180.0, 1500.0, peak=0.45, seed=273, shape=1.45), 138.46, 0.060, cat="foley")
    P("nụ cười quỷ mị — chime Dm/Eb", chime([392.0, 466.16, 554.37], 0.85, gap=0.045, tau=0.36), 138.52, 0.042, cat="foley")
    P("khép mắt — whoosh tan", whoosh(0.55, 900.0, 220.0, peak=0.38, seed=274, shape=1.6), 142.42, 0.055, cat="foley")
    return s


# ================================================================ KHÔNG KHÍ (beds)
def build_ambience(cues):
    s = np.zeros((N, 2))

    def P(name, arr, t, gain, pan=0.0, cat="ambience"):
        if t >= DUR:
            return
        add_st(s, arr, t, gain, pan)
        cues.append({"t": round(t, 3), "name": name, "category": cat, "gain": gain, "pan": round(pan, 2),
                     "dur": round(len(arr) / SR, 2)})

    # chim rừng ban ngày (0 → 20)
    P("chim rừng ban ngày", B.make_forest_birds(14.0, density=0.6, seed=101), 0.5, 0.27)
    # cú mèo ban đầu
    P("Cú mèo (hú… hú-hú)", B.make_owl_hoots(3, seed=301), 20.55, 0.13, pan=0.25, cat="ambience")
    # dế đêm (chạng vạng)
    P("dế đêm — chạng vạng", B.make_cricket_bed(5.0, density=1.15, seed=201, fade=(0.45, 1.0)), 63.88, 0.30, cat="ambience")
    # gió đêm (71 → 118)
    P("gió đêm rít", B.make_night_wind(20.5, seed=1301, fade=(1.2, 1.6)), 71.0, 0.22, cat="ambience")
    # dế trở lại lúc lắng
    P("dế đêm — lắng sau", B.make_cricket_bed(2.0, density=0.95, seed=202, fade=(0.35, 0.6)), 119.0, 0.20, cat="ambience")
    # lửa đuốc (3 chặng: êm → đêm dữ → tắt trước S28)
    P("lửa đuốc — êm", B.make_fire_bed(6.0, intensity=0.65, seed=1201, fade=(0.25, 0.55)), 59.10, 0.34, cat="ambience")
    P("lửa đuốc — đêm", B.make_fire_bed(19.5, intensity=1.0, seed=1202, fade=(0.3, 0.55)), 63.88, 0.30, cat="ambience")
    P("lửa đuốc — ấm lại", B.make_fire_bed(10.5, intensity=0.6, seed=1203, fade=(0.3, 0.8)), 118.26, 0.34, cat="ambience")
    return s


# ================================================================ SỞ THÚ: ĐỘNG VẬT + QUÁI MỰC
def build_bestiary(cues):
    s = np.zeros((N, 2))

    def P(name, arr, t, gain, pan=0.0, cat="animal"):
        if t >= DUR:
            return
        add_st(s, arr, t, gain, pan)
        cues.append({"t": round(t, 3), "name": name, "category": cat, "gain": gain, "pan": round(pan, 2),
                     "dur": round(len(arr) / SR, 2)})

    # ---- ĐỘNG VẬT
    # quạ mực ban ngày
    P("Quạ mực (caw)", B.make_crow_caws(2, seed=401), 5.45, 0.15, pan=0.35, cat="animal")
    P("Quạ mực (caw)", B.make_crow_caws(2, seed=402), 9.72, 0.13, pan=-0.32, cat="animal")
    P("Quạ mực (caw)", B.make_crow_caws(2, seed=403), 14.32, 0.13, pan=0.28, cat="animal")
    # Thỏ Mực (S13 ~44.86)
    P("Thỏ Mực (khịt mũi + rít + cỏ)", B.make_tho_muc(seed=502), 44.86, 0.22, pan=0.15, cat="animal")
    # cú mèo đêm
    P("Cú mèo (hú… hú-hú)", B.make_owl_hoots(3, seed=302), 72.0, 0.12, pan=-0.30, cat="animal")
    P("Cú mèo (2 tiếng)", B.make_owl_hoots(2, seed=303), 120.0, 0.095, pan=0.30, cat="animal")
    # chó mực hoang
    P("Chó Mực hoang (tru)", B.make_wolf_howl(seed=601), 73.0, 0.14, pan=-0.20, cat="animal")
    P("Chó Mực hoang (vọng xa)", B.make_wolf_howl(seed=602), 100.0, 0.055, pan=0.35, cat="animal")

    # ---- QUÁI MỰC
    # Bóng Đói trồi lên (S19/S20)
    P("Bóng Đói trồi lên (ùng ục)", B.make_bong_doi_emerge(2.7, seed=702), 72.4, 0.16, cat="monster")
    P("Bóng Đói gầm lên", B.make_bong_doi_roar(1.4, seed=701), 76.25, 0.24, cat="monster")
    P("Bóng Đói thở", B.make_bong_doi_breath(1.7, seed=703), 79.0, 0.13, cat="monster")
    # 5 nhịp cắn đầu (S23 rule_probe ~86.73–92.2) → dùng BITE_TIMES đầu? không, S28 mới cắn. Giữ gãy rít răng trước cắn.
    P("Bóng Mực rít răng", B.make_bong_muc_chitter(0.62, seed=801), 87.0, 0.20, pan=-0.35, cat="monster")
    P("Bóng Mực rít răng", B.make_bong_muc_chitter(0.62, seed=811), 88.5, 0.16, pan=0.30, cat="monster")
    P("Bóng Mực bò rào rạt", B.make_bong_muc_skitter(0.92, seed=821), 90.0, 0.14, pan=0.20, cat="monster")
    # Bóng Đói rít khi đuốc xua (S25)
    P("Bóng Đói rít (trúng đuốc)", B.make_bong_doi_screech(0.95, seed=704), 94.45, 0.22, pan=0.20, cat="monster")
    P("Bóng Mực xì hơi", B.make_bong_muc_hiss(0.58, seed=803), 95.0, 0.17, pan=0.30, cat="monster")
    # đôi mắt lớn mở (S25/S28)
    P("Đôi mắt lớn mở ra", B.make_mat_lon(3.4, seed=901, peak_pos=0.45), 94.0, 0.22, cat="monster")
    # 12 nhịp cắn Bóng Mực theo BITE_TIMES (S28)
    for i, bt in enumerate(BITE_TIMES):
        seed = 830 + i * 7
        g = 0.275 if i >= 5 else 0.25
        pan = 0.22 * (-1) ** i
        P(f"Bóng Mực cắn #{i+1}", B.make_bong_muc_bite(0.40, seed=seed), bt, g, pan=pan, cat="monster")
    # Bóng Đói thở sau cắn
    P("Bóng Đói thở (sau cắn)", B.make_bong_doi_breath(1.7, seed=713), 114.13, 0.095, pan=-0.15, cat="monster")
    # Bóng Mực rút lui (S30)
    P("Bóng Mực xì hơi (rút lui)", B.make_bong_muc_hiss(0.58, seed=804), 119.0, 0.11, pan=-0.25, cat="monster")
    # giọt mực + mắt + nụ cười cuối (S35 ~137.2–143.2)
    P("Giọt mực rơi (tõm)", B.make_muc_drip(seed=1101), 137.2, 0.30, cat="monster")
    P("Đôi mắt lớn — mở ra cuối phim", B.make_mat_lon(1.15, seed=903, peak_pos=0.42), 137.6, 0.10, cat="monster")
    P("Nụ cười quỷ mị — hợp âm bóng tối", B.make_mat_lon(3.6, seed=905, peak_pos=0.28), 138.40, 0.105, cat="monster")
    return s


# ================================================================ TRỞN / MASTER
def read_voice():
    raw = subprocess.check_output(
        [FF, "-v", "error", "-i", str(OUT / "narration.mp3"),
         "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"])
    v = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    out = np.zeros(N, dtype=np.float32)
    n = min(len(v), N)
    out[:n] = v[:n]
    st = np.stack([out, out], axis=1).astype(np.float64)
    return out.astype(np.float64), st


def follower(x, attack, release):
    a = 1.0 - math.exp(-1.0 / (attack * SR))
    r = 1.0 - math.exp(-1.0 / (release * SR))
    fa = lfilter([a], [1.0, -(1.0 - a)], x)
    fr = lfilter([r], [1.0, -(1.0 - r)], x)
    return np.maximum(fa, fr)


def split_speechband(x, lo=DYN_BAND_LO, hi=DYN_BAND_HI):
    """Tách băng tiếng nói (mặc định 280–4500 Hz) khỏi tín hiệu; trả (mid, phần_còn_lại)."""
    sos = butter(2, [lo, hi], btype="bandpass", fs=SR, output="sos")
    if x.ndim == 1:
        mid = sosfiltfilt(sos, x)
    else:
        mid = np.stack([sosfiltfilt(sos, x[:, c]) for c in range(x.shape[1])], axis=1)
    return mid, x - mid


def intelligibility_duck(voice_mid, bg_mid_mono, sep_db=DYN_SEP_DB, max_cut_db=DYN_MAX_CUT_DB,
                         floor_db=DYN_FLOOR_DB):
    """Dynamic-EQ sidechain: khi có giọng, hạ băng tiếng nói của nền để giọng luôn rõ sep_db."""
    win_v = max(1, int(0.020 * SR))
    win_b = max(1, int(0.030 * SR))
    v2 = uniform_filter1d(voice_mid ** 2, size=win_v, mode="nearest") + 1e-12
    b2 = uniform_filter1d(bg_mid_mono ** 2, size=win_b, mode="nearest") + 1e-12
    v_db = 10.0 * np.log10(v2)
    b_db = 10.0 * np.log10(b2)
    v_hold = follower(v_db, 0.005, 0.070)
    act = np.clip((v_hold - floor_db) / DYN_GATE_RAMP_DB, 0.0, 1.0)
    cut_req = np.clip(b_db - (v_hold - sep_db), 0.0, max_cut_db) * act
    cut_db = follower(cut_req, 0.025, 0.30)
    la = int(0.030 * SR)
    if la > 0:
        cut_db = np.concatenate([cut_db[la:], np.full(la, cut_db[-1])])
    return 10.0 ** (-cut_db / 20.0), cut_db


def write_wav(path, data):
    path = str(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    x = np.clip(data, -0.9995, 0.9995)
    pcm = (x * 32767.0).astype(np.int16)
    ch = 1 if pcm.ndim == 1 else pcm.shape[1]
    with wave.open(path, "wb") as w:
        w.setnchannels(ch)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def soft_limit(x, knee=0.80, ceil=0.97):
    a = np.abs(x)
    over = a > knee
    if not np.any(over):
        return x
    y = x.copy()
    s = np.sign(x)
    y[over] = s[over] * (knee + (ceil - knee) * np.tanh((a[over] - knee) / (ceil - knee)))
    return y


def measure_loudness(path):
    p = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(path), "-filter_complex",
                        "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    import re
    mi = re.findall(r"I:\s+(-?[\d.]+)\s+LUFS", p.stderr)
    mp = re.findall(r"Peak:\s+(-?[\d.]+)\s+dBFS", p.stderr)
    if not mi or not mp:
        raise RuntimeError("ebur128 parse fail: " + p.stderr[-400:])
    return float(mi[-1]), float(mp[-1])


def db(x):
    return round(20.0 * math.log10(max(float(x), 1e-9)), 2)


def rms_db(x):
    return db(np.sqrt(np.mean(np.asarray(x, dtype=np.float64) ** 2)))


def master_to_target(premix, stems_path, out_path, cues, stats_extra):
    """Kéo gain + soft-limit tới −14.0 LUFS, true peak ≤ −1.0 dBFS; ghi master + stems."""
    os.makedirs(stems_path, exist_ok=True)
    tmp_wav = Path(stems_path) / "_premix_tmp.wav"
    write_wav(tmp_wav, np.clip(premix, -0.999, 0.999))
    l0, tp0 = measure_loudness(tmp_wav)
    g_db = TARGET_LUFS - l0
    final = premix
    g_final = 10.0 ** (g_db / 20.0)
    l_final, tp_final = l0, tp0
    ceil = 0.850          # trần mềm ~−1.4 dBFS, chừa biên cho AAC overshoot
    knee = 0.70
    for attempt in range(16):
        g = 10.0 ** (g_db / 20.0)
        y = premix * g
        if float(np.max(np.abs(y))) > knee:
            y = soft_limit(y, knee, ceil)
        tmp_wav2 = Path(stems_path) / "_master_tmp.wav"
        write_wav(tmp_wav2, y)
        l_final, tp_final = measure_loudness(tmp_wav2)
        if tp_final > TARGET_TP_MAX:
            ceil = max(0.60, ceil - 0.008)
            knee = max(0.55, knee - 0.004)
            continue
        err = TARGET_LUFS - l_final
        final = y
        g_final = g
        if abs(err) <= 0.06:
            break
        g_db += err
    # dọn file tạm
    for p in (tmp_wav, Path(stems_path) / "_master_tmp.wav"):
        try:
            p.unlink()
        except OSError:
            pass
    write_wav(out_path, final)
    l_ver, tp_ver = measure_loudness(out_path)
    g_all = g_final
    scaled = premix * g_all
    g_lim = np.ones_like(scaled)
    nz = np.abs(scaled) > 1e-12
    g_lim[nz] = final[nz] / scaled[nz]
    gain_lim = g_all * g_lim
    for nm, arr in stats_extra["_stem_arrays"].items():
        n2 = arr.shape[0]
        arr2 = arr.reshape(n2, -1)
        if arr2.shape[1] > 1:
            write_wav(Path(stems_path) / nm, arr2 * gain_lim)
        else:
            write_wav(Path(stems_path) / nm, arr2[:, 0] * gain_lim[:, 0])
    info = {"master_lufs": round(l_ver, 2), "master_true_peak_dbfs": round(tp_ver, 2),
            "premaster_lufs": round(l0, 2), "premaster_tp": round(tp0, 2),
            "gain_db": round(g_db, 2), "gain_linear": round(g_all, 4),
            "duration": round(len(final) / SR, 3)}
    return info


def main():
    ap = argparse.ArgumentParser(description="Trộn master XỨ MỰC Tập 01 (v3).")
    ap.add_argument("--out", default=str(OUT / "master.wav"))
    ap.add_argument("--stems", default=str(STEMS))
    ap.add_argument("--bgm", default=str(BGM_PATH))
    ap.add_argument("--cues", default=None, help="Đường dẫn cue_sheet.json (mặc định cạnh --out)")
    args = ap.parse_args()
    out_path = Path(args.out)
    stems_dir = Path(args.stems)
    cues_path = Path(args.cues) if args.cues else out_path.with_name("cue_sheet.json")

    voice_m, voice_st = read_voice()

    music_cues, foley_cues, amb_cues, best_cues = [], [], [], []
    music = build_music(args.bgm, music_cues)
    foley = build_foley(foley_cues)
    ambience = build_ambience(amb_cues)
    bestiary = build_bestiary(best_cues)
    sfx = foley + ambience + bestiary
    cues = music_cues + foley_cues + amb_cues + best_cues
    cues.sort(key=lambda c: (float(c["t"]), c["category"]))

    # ducking rộng theo giọng nói
    rms = np.sqrt(uniform_filter1d(voice_m ** 2, size=int(0.03 * SR)))
    act = np.clip((rms - 0.006) / (0.020 - 0.006), 0.0, 1.0)
    env = follower(act, 0.05, 0.30)
    env = np.clip(env, 0.0, 1.0)
    duck_m = 1.0 - DUCK_MUSIC * env
    duck_s = 1.0 - DUCK_SFX * env

    music_d = music * duck_m[:, None]
    sfx_d = sfx * duck_s[:, None]

    # dynamic EQ băng tiếng nói
    voice_mid, _ = split_speechband(voice_m)
    m_mid, m_rest = split_speechband(music_d)
    s_mid, s_rest = split_speechband(sfx_d)
    bg_mid_mono = (m_mid + s_mid).mean(axis=1)
    g_dyn, cut_db = intelligibility_duck(voice_mid, bg_mid_mono)
    music_out = m_rest + m_mid * g_dyn[:, None]
    sfx_out = s_rest + s_mid * g_dyn[:, None]

    def dyn_part(arr):
        d = arr * duck_s[:, None]
        mid, rest = split_speechband(d)
        return rest + mid * g_dyn[:, None]

    foley_out = dyn_part(foley)
    ambience_out = dyn_part(ambience)
    bestiary_out = dyn_part(bestiary)

    mix = voice_st + music_out + sfx_out
    # fade vào/ra tổng
    fi = int(0.04 * SR)
    fo = int(0.35 * SR)
    mix[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    mix[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    stems_arrays = {
        "voice.wav": voice_st,
        "music.wav": music_out,
        "sfx.wav": sfx_out,
        "bestiary.wav": bestiary_out,
        "ambience.wav": ambience_out,
    }
    info = master_to_target(mix, stems_dir, out_path, cues, {"_stem_arrays": stems_arrays})

    # thống kê SNR trong lúc có giọng
    voiced = rms > 0.025
    v_rms = np.sqrt(np.mean(voice_m[voiced] ** 2))
    m_rms = np.sqrt(np.mean(music_out[voiced].mean(axis=1) ** 2))
    s_rms = np.sqrt(np.mean(sfx_out[voiced].mean(axis=1) ** 2))
    b_rms = np.sqrt(np.mean((music_out[voiced] + sfx_out[voiced]).mean(axis=1) ** 2))
    v_sm = uniform_filter1d(voice_mid ** 2, size=int(0.020 * SR), mode="nearest")
    sp_active = v_sm > 10.0 ** (DYN_FLOOR_DB / 10.0)
    bg_mid_out = (m_mid * g_dyn[:, None] + s_mid * g_dyn[:, None]).mean(axis=1)
    sb_v = np.sqrt(np.mean(voice_mid[sp_active] ** 2))
    sb_b = np.sqrt(np.mean(bg_mid_out[sp_active] ** 2))
    info.update({
        "voiced_fraction": round(float(voiced.mean()), 3),
        "voice_voiced_rms_dbfs": rms_db(v_rms),
        "music_ducked_voiced_rms_dbfs": rms_db(m_rms),
        "sfx_ducked_voiced_rms_dbfs": rms_db(s_rms),
        "voice_to_music_db": round(db(v_rms) - rms_db(m_rms), 2),
        "voice_to_sfx_db": round(db(v_rms) - rms_db(s_rms), 2),
        "voice_to_bg_db": round(db(v_rms) - rms_db(b_rms), 2),
        "speechband_voice_to_bg_db": round(db(sb_v) - db(sb_b), 2),
        "dynamic_eq": {
            "band_hz": [DYN_BAND_LO, DYN_BAND_HI], "target_sep_db": DYN_SEP_DB,
            "max_cut_db": DYN_MAX_CUT_DB,
            "mean_cut_while_voice_db": round(float(cut_db[sp_active].mean()), 2),
            "p90_cut_while_voice_db": round(float(np.percentile(cut_db[sp_active], 90)), 2),
            "max_cut_db_applied": round(float(cut_db.max()), 2),
        },
        "stem_rms_premaster_dbfs": {
            "voice": rms_db(voice_st), "music_ducked": rms_db(music_out),
            "sfx_ducked": rms_db(sfx_out),
            "foley_ducked": rms_db(foley_out),
            "ambience_ducked": rms_db(ambience_out),
            "bestiary_ducked": rms_db(bestiary_out),
        },
        "cues_count": len(cues),
        "out": str(out_path), "stems": str(stems_dir),
    })
    payload = {
        "film": "XU MUC (ST1M) — Tập 01 Ngày 1: Bóng Tối Đầu Tiên",
        "version": "audio v3 (BGM FluidSynth + sở thú động vật/quái mực + dynamic EQ, 143.20s)",
        "master": "48 kHz stereo · 143.20s · −14 LUFS · TP ≤ −1.2 dBFS",
        "stats": info,
        "cues": cues,
    }
    cues_path.parent.mkdir(parents=True, exist_ok=True)
    cues_path.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False, indent=1), flush=True)
    print("ĐÃ TRỘN:", out_path, f"({os.path.getsize(out_path)/1e6:.1f} MB)", flush=True)
    print("CUE SHEET:", cues_path, flush=True)


if __name__ == "__main__":
    main()

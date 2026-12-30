# -*- coding: utf-8 -*-
"""Trộn âm thanh Tập 02 (160.45s): ep03_narration.mp3 + BGM ~40% + SFX/foley đồng bộ -> master.wav (-14 LUFS)."""
import subprocess
import sys
import numpy as np
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for p in (str(ROOT), str(ROOT / "07-render")):
    if p not in sys.path:
        sys.path.insert(0, p)
import timeline_ep03 as TL

SR = 48000
DUR = float(TL.TOTAL)
N = int(round(SR * DUR))
FF = "ffmpeg"

S_IDX = {n: i for i, n in enumerate(TL.SHOT_NAMES)}


def _B(name):
    return float(TL.BOUNDS[S_IDX[name]])


def _D(name):
    i = S_IDX[name]
    return float(TL.BOUNDS[i + 1] - TL.BOUNDS[i])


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


def _sfx_rustle(rng, dur=0.18):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return np.concatenate([[0.0], np.diff(rng.normal(0, 1, n))]) * np.sin(np.pi * t / dur) * 0.28


def _sfx_burrow(rng, dur=0.45):
    n = int(dur * SR)
    t = np.arange(n) / SR
    low = np.convolve(rng.normal(0, 1, n), np.ones(36) / 36, mode="same")
    return low * np.sin(np.pi * t / dur) * 0.72 + np.sin(2 * np.pi * (220 - 150 * t / dur) * t) * np.exp(-t * 8) * 0.25


def build_sfx():
    rng = np.random.default_rng(2026)
    sfx = np.zeros((N, 2), dtype=np.float64)
    has = lambda n: n in S_IDX

    # Lật Sổ Tay ở các mốc giao nhiệm vụ / công thức / cảnh báo
    if has("book_mission_axe"):
        _add(sfx, _sfx_page(rng), _B("book_mission_axe") + 0.12, 0.56)
    if has("campfire_roast_eat"):
        _add(sfx, _sfx_page(rng), _B("campfire_roast_eat") + 3.92, 0.55, pan=-0.10)
    if has("night2_rest"):
        _add(sfx, _sfx_page(rng), _B("night2_rest") + 2.8, 0.36, pan=0.05)
    if has("sci_unlock_shortage"):
        _add(sfx, _sfx_page(rng), _B("sci_unlock_shortage") + 0.25, 0.50, pan=0.05)
    if has("science_backpack"):
        _add(sfx, _sfx_page(rng), _B("science_backpack") + 5.60, 0.52, pan=0.05)
    if has("night3_peace_warn"):
        _add(sfx, _sfx_page(rng), _B("night3_peace_warn") + 3.42, 0.58)

    # Nhặt đồ sáng ngày 2 (+2 cành, +2 đá lửa, +4 cỏ, +3 dâu + ăn 2 dâu)
    if has("gather_morning"):
        t0, d = _B("gather_morning"), _D("gather_morning")
        for u, pn in ((0.17, -0.2), (0.31, -0.05), (0.45, 0.12), (0.59, 0.28)):
            _add(sfx, _sfx_rustle(rng), t0 + u * d, 0.52, pan=pn)
        _add(sfx, _sfx_munch(rng), t0 + 0.76 * d, 0.48, pan=0.10)
        _add(sfx, _sfx_munch(rng), t0 + 0.84 * d, 0.46, pan=0.10)

    # Chế rìu đá #1: CỐP!
    if has("craft_axe"):
        _add(sfx, _sfx_chop(rng), _B("craft_axe") + 1.42, 0.66)

    # Chặt 2 cây thông lớn (6 nhát CỘP + 2 cây đổ)
    if has("chop_two_trees"):
        t0, d = _B("chop_two_trees"), _D("chop_two_trees")
        for u in (0.10, 0.22, 0.34, 0.58, 0.70, 0.82):
            _add(sfx, _sfx_chop(rng), t0 + u * d, 0.68, pan=0.18)
        for u_fall in (0.42, 0.90):
            _add(sfx, _sfx_ignite(rng, 0.85), t0 + u_fall * d, 0.40, pan=0.16)
            _add(sfx, _sfx_chop(rng), t0 + (u_fall + 0.01) * d, 0.56, pan=0.22)

    # Cây thứ 3: 4 nhát cộp + rìu gãy rắc + thân đổ + rìu #2 hoàn thành
    if has("chop_axe_breaks"):
        t0 = _B("chop_axe_breaks")
        for ht in (1.15, 1.95, 2.75, 3.55):
            _add(sfx, _sfx_chop(rng), t0 + ht, 0.66, pan=0.20)
        _add(sfx, _sfx_snap(rng), t0 + 4.22, 0.76, pan=0.10)
        _add(sfx, _sfx_ignite(rng, 0.9), t0 + 4.60, 0.42, pan=0.15)
        _add(sfx, _sfx_chop(rng), t0 + 4.66, 0.60, pan=0.20)
        _add(sfx, _sfx_chop(rng), t0 + 11.55, 0.56)

    # Trưa ngày 2: gom đầy túi + bỏ 3 hạt thông
    if has("gather_fullbag"):
        t0, d = _B("gather_fullbag"), _D("gather_fullbag")
        for u, pn in ((0.15, 0.25), (0.29, 0.08), (0.42, -0.08), (0.54, -0.22)):
            _add(sfx, _sfx_rustle(rng), t0 + u * d, 0.50, pan=pn)
        for k in range(3):
            _add(sfx, _sfx_chop(rng), t0 + (0.76 + k * 0.03) * d, 0.22, pan=-0.12 + k * 0.08)

    # Đồng cỏ & hố nước đàn ếch
    if has("meadow_frogs"):
        t0 = _B("meadow_frogs")
        _add(sfx, _sfx_splash(rng, 0.78), t0 + 4.02, 0.62, pan=0.32)
        _add(sfx, _sfx_splash(rng, 0.45), t0 + 4.43, 0.30, pan=0.32)

    # Bầy ếch phục kích + rớt đồ
    if has("frogs_ambush_drop"):
        t0 = _B("frogs_ambush_drop")
        for dt, pn in ((2.18, -0.12), (3.68, 0.10), (5.18, -0.05)):
            _add(sfx, _sfx_slap(rng), t0 + dt, 0.55, pan=pn)
        for dt, pn, gn in ((3.40, -0.35, 0.30), (4.70, -0.15, 0.30), (4.72, 0.05, 0.26),
                           (6.28, -0.42, 0.30), (6.30, 0.30, 0.28)):
            _add(sfx, _sfx_chop(rng), t0 + dt, gn, pan=pn)

    # Né đòn, hạ 2 ếch & gom chân ếch
    if has("dodge_collect_legs"):
        t0 = _B("dodge_collect_legs")
        _add(sfx, _sfx_slap(rng), t0 + 1.86, 0.46, pan=0.18)
        _add(sfx, _sfx_slap(rng), t0 + 2.78, 0.46, pan=0.22)
        for dt, pn in ((3.54, -0.30), (3.62, -0.05), (3.68, 0.10)):
            _add(sfx, _sfx_chop(rng), t0 + dt, 0.22, pan=pn)

    # Chạng vạng ngày 2: TÁCH! lửa bùng + nướng xèo + ăn
    if has("campfire_roast_eat"):
        t0 = _B("campfire_roast_eat")
        _add(sfx, _sfx_ignite(rng, 0.9), t0 + 8.62, 0.64, pan=0.16)
        _add(sfx, _sfx_sizzle(rng, 2.6), t0 + 8.79, 0.50, pan=0.14)
        _add(sfx, _sfx_sizzle(rng, 2.7), t0 + 11.31, 0.46, pan=0.14)
        _add(sfx, _sfx_munch(rng), t0 + 14.51, 0.62)
        _add(sfx, _sfx_munch(rng), t0 + 15.13, 0.60)

    # Củ nhân sâm #1 ngủ im
    if has("dead_mandrake"):
        t0, d = _B("dead_mandrake"), _D("dead_mandrake")
        _add(sfx, _sfx_rustle(rng, 0.25), t0 + 0.34 * d, 0.55, pan=0.15)
        _add(sfx, _sfx_burrow(rng, 0.24), t0 + 0.42 * d, 0.30, pan=0.15)

    # Củ nhân sâm #2 bật dậy chạy
    if has("mandrake_chase"):
        t0 = _B("mandrake_chase")
        _add(sfx, _sfx_boing(rng), t0 + 2.02, 0.52, pan=-0.05)
        _add(sfx, _sfx_boing(rng), t0 + 3.04, 0.58, pan=0.25)
        _add(sfx, _sfx_chop(rng), t0 + 3.68, 0.30, pan=0.25)
        _add(sfx, _sfx_slap(rng), t0 + 5.15, 0.34, pan=-0.10)

    # Đêm 2: lửa lách tách + bóng rụt XÈO!
    if has("night2_rest"):
        t0, d = _B("night2_rest"), _D("night2_rest")
        _add(sfx, _sfx_sizzle(rng, 1.8), t0 + 6.8, 0.24, pan=0.25)
        _add(sfx, _sfx_sizzle(rng, 1.6), t0 + d * 0.58, 0.16, pan=0.10)

    # Sáng ngày 3: sâm chui đất ngủ + ăn dâu cuối
    if has("mandrake_burrow"):
        t0, d = _B("mandrake_burrow"), _D("mandrake_burrow")
        _add(sfx, _sfx_burrow(rng, 0.50), t0 + 0.20 * d, 0.56, pan=0.05)
        _add(sfx, _sfx_munch(rng), t0 + 0.74 * d, 0.48, pan=-0.08)

    # Chế cuốc chim + KENG! đá vàng rơi
    if has("gold_boulder_pick"):
        t0 = _B("gold_boulder_pick")
        _add(sfx, _sfx_chop(rng), t0 + 3.32, 0.58, pan=-0.05)
        for kt, pn in ((4.05, 0.22), (5.05, 0.18), (6.05, 0.24), (7.05, 0.20)):
            _add(sfx, _sfx_clink(), t0 + kt, 0.60, pan=pn)
        _add(sfx, _sfx_snap(rng), t0 + 7.65, 0.62, pan=0.20)
        _add(sfx, _sfx_chop(rng), t0 + 7.69, 0.50, pan=0.20)
        for k in range(7):
            _add(sfx, _sfx_clink(), t0 + 7.83 + 0.075 * k, 0.10 + 0.02 * (k % 3), pan=float(rng.uniform(-0.25, 0.35)))

    # Thiếu 1 cành + đi hái bổ sung
    if has("sci_unlock_shortage"):
        _add(sfx, _sfx_boing(rng, 0.24), _B("sci_unlock_shortage") + 0.40 * _D("sci_unlock_shortage"), 0.26, pan=0.08)
    if has("gather_for_bag"):
        t0, d = _B("gather_for_bag"), _D("gather_for_bag")
        _add(sfx, _sfx_rustle(rng), t0 + 0.28 * d, 0.54, pan=0.20)
        _add(sfx, _sfx_rustle(rng), t0 + 0.59 * d, 0.54, pan=-0.16)

    # Máy Khoa Học + may Ba Lô Cỏ (khớp lt_adj = lt + 4.4 trong s11_science_backpack!)
    if has("sci_unlock_shortage"):
        _add(sfx, _sfx_clink(), _B("sci_unlock_shortage") + 0.55, 0.48, pan=0.26)
        _add(sfx, _sfx_gear(rng, 0.34), _B("sci_unlock_shortage") + 0.60, 0.48, pan=0.26)
    if has("science_backpack"):
        t0 = _B("science_backpack")
        for gt in (0.4, 2.8, 5.2, 7.6, 10.0):
            _add(sfx, _sfx_gear(rng, 2.5), t0 + gt, 0.30, pan=0.24)
        _add(sfx, _sfx_chop(rng), t0 + 14.50, 0.46, pan=-0.15)
        _add(sfx, _sfx_clink(), t0 + 15.10, 0.26, pan=-0.15)

    # Chiều ngày 3: đeo ba lô chặt gỗ, nhặt cỏ/cành/dâu
    if has("day3_afternoon"):
        t0, d = _B("day3_afternoon"), _D("day3_afternoon")
        for u in (0.14, 0.20, 0.26):
            _add(sfx, _sfx_chop(rng), t0 + u * d, 0.52, pan=-0.20)
        _add(sfx, _sfx_rustle(rng), t0 + 0.56 * d, 0.48, pan=0.14)
        _add(sfx, _sfx_rustle(rng), t0 + 0.76 * d, 0.48, pan=0.30)

    # Chạng vạng ngày 3: tiếp +2 gỗ giữ lửa + ăn 2 dâu
    if has("day3_dusk"):
        t0, d = _B("day3_dusk"), _D("day3_dusk")
        _add(sfx, _sfx_ignite(rng, 0.75), t0 + 0.46 * d, 0.50, pan=0.05)
        _add(sfx, _sfx_munch(rng), t0 + 0.72 * d, 0.48, pan=-0.14)
        _add(sfx, _sfx_munch(rng), t0 + 0.80 * d, 0.46, pan=-0.14)

    # Đêm 3: máy chạy rì rầm + lửa lách tách
    if has("night3_peace_warn"):
        t0, d = _B("night3_peace_warn"), _D("night3_peace_warn")
        gt = t0 + 0.30
        while gt < t0 + d - 2.0:
            _add(sfx, _sfx_gear(rng, 2.5), gt, 0.18, pan=0.26)
            gt += 2.6
        _add(sfx, _sfx_sizzle(rng, 1.5), t0 + d * 0.32, 0.18, pan=0.12)

    # Stinger giọt mực rơi + bắn
    if has("stinger_eye_ep02"):
        t0 = _B("stinger_eye_ep02")
        _add(sfx, _sfx_drop(), t0 + 0.32, 0.58)
        _add(sfx, _sfx_splash(rng, 0.50), t0 + 0.53, 0.44)
    return sfx


def main():
    nar_path = HERE / "ep03_narration.mp3"
    bgm_wav = HERE / "music" / "original" / "xu-muc-tap03-bgm.wav"
    # Always regenerate BGM if missing or shorter than DUR - 1s
    need_bgm = not bgm_wav.exists()
    if not need_bgm:
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(bgm_wav)],
            capture_output=True, text=True,
        )
        try:
            need_bgm = float(probe.stdout.strip()) < DUR - 1.0
        except Exception:
            need_bgm = True
    if need_bgm:
        bgm_mp3 = HERE / "music" / "original" / "xu-muc-tap03-bgm.mp3"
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

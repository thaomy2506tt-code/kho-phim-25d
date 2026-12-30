# -*- coding: utf-8 -*-
"""Trộn âm thanh Tập 03: ep03_narration.mp3 + BGM ~40% + SFX/foley đồng bộ -> master.wav (-14 LUFS)."""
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


def _sfx_buzz(rng, dur=1.4):
    n=int(dur*SR); t=np.arange(n)/SR
    f=180+30*np.sin(2*np.pi*7*t)
    sig=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/dur)
    return sig*0.35 + rng.normal(0,1,n)*np.exp(-t*2)*0.08

def _sfx_howl(rng, dur=2.4):
    n=int(dur*SR); t=np.arange(n)/SR
    f=420+260*np.sin(np.pi*np.clip(t/dur,0,1))**1.5 - 120*(t/dur)
    sig=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/dur)**0.8
    # echo xa
    dly=int(0.35*SR); out=sig*0.5
    out[dly:]+=sig[:-dly]*0.22
    return out

def _sfx_rain(rng, dur=3.0):
    n=int(dur*SR); t=np.arange(n)/SR
    noise=rng.normal(0,1,n)
    hp=np.concatenate([[0.0],np.diff(noise)])
    low=np.convolve(noise,np.ones(18)/18,mode="same")
    env=np.sin(np.pi*np.clip(t/dur,0,1))**0.5
    return (hp*0.10+low*0.16)*env

def build_sfx():
    rng = np.random.default_rng(2026)
    sfx = np.zeros((N, 2), dtype=np.float64)
    has = lambda n: n in S_IDX
    def U(name, frac, sig, gain=0.5, pan=0.0):
        if has(name):
            _add(sfx, sig, _B(name) + frac * _D(name), gain, pan=pan)
    def A(name, dt, sig, gain=0.5, pan=0.0):
        if has(name):
            _add(sfx, sig, _B(name) + dt, gain, pan=pan)

    # Lật Sổ Tay
    for nm, fr in (("book_mission_pot",0.06),("dawn_rain_book",0.32),("book_warn_fullmoon",0.18)):
        U(nm, fr, _sfx_page(rng), 0.55)
    # S02 nhiệm vụ: nhặt cành bù
    U("book_mission_pot", 0.45, _sfx_rustle(rng), 0.4, pan=-0.1)
    # S03 đập 2 tảng: KENG x6 + đá nứt
    if has("smash_two_boulders"):
        t0,d=_B("smash_two_boulders"),_D("smash_two_boulders")
        for u,pn in ((0.12,0.15),(0.22,0.2),(0.32,0.12),(0.55,0.22),(0.65,0.18),(0.75,0.25)):
            _add(sfx,_sfx_clink(),t0+u*d,0.6,pan=pn)
        _add(sfx,_sfx_snap(rng),t0+0.43*d,0.7,pan=0.15)
        _add(sfx,_sfx_snap(rng),t0+0.79*d,0.7,pan=0.2)
        for k in range(7):
            _add(sfx,_sfx_clink(),t0+(0.80+0.012*k)*d,0.10,pan=float(rng.uniform(-0.3,0.3)))
    # S04 ghép đá cắt: cộp cộp
    if has("cut_stone_merge"):
        t0,d=_B("cut_stone_merge"),_D("cut_stone_merge")
        for u in (0.24,0.42,0.60):
            _add(sfx,_sfx_clink(),t0+u*d,0.5)
    # S05 đốt than: xèo bùng + cây gãy + cát dập phù
    if has("burn_charcoal"):
        t0,d=_B("burn_charcoal"),_D("burn_charcoal")
        _add(sfx,_sfx_ignite(rng,1.0),t0+0.16*d,0.6,pan=0.15)
        _add(sfx,_sfx_sizzle(rng,2.2),t0+0.20*d,0.45,pan=0.15)
        _add(sfx,_sfx_snap(rng),t0+0.45*d,0.6,pan=0.15)
        _add(sfx,_sfx_splash(rng,0.5),t0+0.58*d,0.35,pan=-0.1)
    # S06 lửa trại đá bùng
    U("fire_pit_build", 0.62, _sfx_ignite(rng,0.9), 0.62, pan=0.12)
    U("fire_pit_build", 0.20, _sfx_rustle(rng), 0.4, pan=-0.15)
    # S07 nồi thành hình: keng + gear nhẹ
    U("crock_pot_build", 0.55, _sfx_clink(), 0.55, pan=0.1)
    U("crock_pot_build", 0.57, _sfx_ignite(rng,0.7), 0.4, pan=0.1)
    # S08 nấu thịt viên: sôi xèo + nhai
    if has("first_stew_eat"):
        t0,d=_B("first_stew_eat"),_D("first_stew_eat")
        _add(sfx,_sfx_sizzle(rng,2.4),t0+0.25*d,0.5,pan=0.12)
        _add(sfx,_sfx_munch(rng),t0+0.68*d,0.6)
        _add(sfx,_sfx_munch(rng),t0+0.80*d,0.55)
    # S09 ong vo ve + BÙM kẹo + rắc
    if has("honey_taffy_trap"):
        t0,d=_B("honey_taffy_trap"),_D("honey_taffy_trap")
        _add(sfx,_sfx_buzz(rng,1.6),t0+0.10*d,0.35,pan=0.3)
        _add(sfx,_sfx_sizzle(rng,1.8),t0+0.38*d,0.45,pan=0.12)
        _add(sfx,_sfx_ignite(rng,0.6),t0+0.55*d,0.6,pan=0.1)
        _add(sfx,_sfx_snap(rng),t0+0.72*d,0.65,pan=-0.1)
        _add(sfx,_sfx_munch(rng),t0+0.70*d,0.5)
    # S10 đêm 4 kì bí: lửa nền + XÈO
    if has("night4_mystery"):
        t0,d=_B("night4_mystery"),_D("night4_mystery")
        for fr,pn in ((0.12,0.1),(0.34,0.12),(0.60,0.1),(0.80,0.08)):
            _add(sfx,_sfx_sizzle(rng,1.6),t0+fr*d,0.20,pan=pn)
        _add(sfx,_sfx_sizzle(rng,1.2),t0+0.50*d,0.5,pan=0.3)
        _add(sfx,_sfx_rustle(rng,0.3),t0+0.22*d,0.45,pan=0.4)
    # S11-14 mưa + xẻng xúc + hái hoa
    for nm in ("dawn_rain_book","rain_shovel_craft","transplant_garden","flower_garland"):
        if has(nm):
            t0,d=_B(nm),_D(nm)
            _add(sfx,_sfx_rain(rng,3.0),t0+0.15*d,0.30,pan=0.05)
    if has("rain_shovel_craft"):
        t0,d=_B("rain_shovel_craft"),_D("rain_shovel_craft")
        _add(sfx,_sfx_chop(rng),t0+0.45*d,0.5,pan=-0.1)
        _add(sfx,_sfx_burrow(rng,0.4),t0+0.65*d,0.45)
    if has("transplant_garden"):
        t0,d=_B("transplant_garden"),_D("transplant_garden")
        for fr in (0.2,0.4,0.6):
            _add(sfx,_sfx_burrow(rng,0.35),t0+fr*d,0.4,pan=-0.1)
    if has("flower_garland"):
        t0,d=_B("flower_garland"),_D("flower_garland")
        for fr in (0.2,0.4,0.62):
            _add(sfx,_sfx_rustle(rng,0.22),t0+fr*d,0.4,pan=0.15)
    # S15 đầm lầy: nước + xúc tu phì
    if has("swamp_glimpse"):
        t0,d=_B("swamp_glimpse"),_D("swamp_glimpse")
        _add(sfx,_sfx_splash(rng,0.7),t0+0.35*d,0.5,pan=0.2)
        _add(sfx,_sfx_boing(rng,0.3),t0+0.40*d,0.3,pan=0.2)
    # S16 gà tây: bước chân lá + đuổi
    if has("gobbler_garden"):
        t0,d=_B("gobbler_garden"),_D("gobbler_garden")
        for fr in (0.25,0.45,0.65):
            _add(sfx,_sfx_rustle(rng,0.2),t0+fr*d,0.45,pan=0.3)
    # S17 chạng vạng: sizzle nhẹ
    U("dusk_prep_rainpot", 0.3, _sfx_sizzle(rng,1.4), 0.22, pan=0.1)
    # S18 đêm 5: tru xa + XÈO + lửa
    if has("night5_howl"):
        t0,d=_B("night5_howl"),_D("night5_howl")
        _add(sfx,_sfx_howl(rng,2.4),t0+0.22*d,0.55,pan=0.35)
        for fr,pn in ((0.15,0.1),(0.45,0.12),(0.7,0.1)):
            _add(sfx,_sfx_sizzle(rng,1.5),t0+fr*d,0.20,pan=pn)
        _add(sfx,_sfx_sizzle(rng,1.1),t0+0.62*d,0.5,pan=0.3)
    # S19 cảnh báo: trang sách đã có ở trên, thêm gear máy xa rất nhẹ
    U("book_warn_fullmoon", 0.5, _sfx_gear(rng,1.2), 0.16, pan=0.2)
    # S20 bình minh nhà: gà sáng bằng splash nhẹ? dùng drop chim: boing rất nhẹ bỏ qua, chỉ lửa tắt dần
    U("base_dawn_home", 0.2, _sfx_rustle(rng,0.25), 0.35, pan=-0.1)
    # Stinger
    if has("stinger_eye_ep03"):
        t0=_B("stinger_eye_ep03")
        _add(sfx,_sfx_drop(),t0+0.32,0.58)
        _add(sfx,_sfx_splash(rng,0.50),t0+0.53,0.44)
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
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=7",
        "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "2", str(out_wav)
    ], input=premix.astype(np.float32).tobytes(), check=True)
    print("WROTE:", out_wav, f"DUR={DUR}s (voice + 40% BGM + SFX)")


if __name__ == "__main__":
    main()

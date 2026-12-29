# -*- coding: utf-8 -*-
"""sfx_dst_lib — Thư viện 15 SFX tự sinh offline (48 kHz mono float32) theo chuẩn dst-kb/12.

Tất cả hàm đều trả về mảng numpy float32 trong [-1.0, 1.0], không NaN, không clip.
Dùng được ngay trong mọi build_mix_epXX.py (đã chuẩn bị cho Tập 03 → Tập 50).
"""
import math
import numpy as np

SR = 48000


def _norm(x, peak=0.88):
    x = np.asarray(x, dtype=np.float32)
    x = np.nan_to_num(x, nan=0.0, posinf=0.0, neginf=0.0)
    m = float(np.max(np.abs(x))) if x.size else 0.0
    if m > 1e-6:
        x = x * (peak / m)
    return x


def _t(dur):
    return np.linspace(0.0, float(dur), max(1, int(round(dur * SR))), endpoint=False, dtype=np.float32)


def _lp(x, cutoff_hz):
    """One-pole low-pass filter (no scipy dependency needed)."""
    a = min(0.999, max(0.001, 2.0 * math.pi * cutoff_hz / SR))
    y = np.empty_like(x)
    acc = 0.0
    for i in range(x.size):
        acc += a * (float(x[i]) - acc)
        y[i] = acc
    return y


def _hp(x, cutoff_hz):
    return x - _lp(x, cutoff_hz)


def _bp(x, lo_hz, hi_hz):
    return _hp(_lp(x, hi_hz), lo_hz)


def _rng(seed):
    return np.random.default_rng(seed)


def axe_chop(seed=1):
    """CỘP! — tiếng rìu bổ gỗ trầm ấm."""
    tt = _t(0.16)
    f = 135.0 * np.exp(-tt * 22.0) + 48.0
    ph = 2.0 * math.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-tt * 26.0)
    crack = _bp(_rng(seed).normal(0, 1, tt.size).astype(np.float32), 550, 1600) * np.exp(-tt * 55.0)
    return _norm(body * 0.8 + crack * 0.45)


def tool_break(seed=2):
    """RẮC!! — công cụ gãy đôi."""
    tt = _t(0.24)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    b1 = _bp(n, 1400, 3200) * np.exp(-tt * 48.0)
    tt2 = np.maximum(0.0, tt - 0.045)
    m2 = (tt >= 0.045).astype(np.float32)
    b2 = _bp(n, 700, 1800) * np.exp(-tt2 * 38.0) * m2
    return _norm(b1 * 0.9 + b2 * 0.75)


def pickaxe_clang(seed=3):
    """KENG! — cuốc gõ đá / vàng ngân kim loại."""
    tt = _t(0.28)
    metal = (0.65 * np.sin(2 * math.pi * 1780 * tt) +
             0.45 * np.sin(2 * math.pi * 2690 * tt) +
             0.25 * np.sin(2 * math.pi * 4120 * tt)) * np.exp(-tt * 15.0)
    grit = _bp(_rng(seed).normal(0, 1, tt.size).astype(np.float32), 2000, 6000) * np.exp(-tt * 50.0)
    return _norm(metal + grit * 0.32)


def flint_spark(seed=4):
    """TÁCH → PHÙ! — đá lửa đánh tóe & bén lửa."""
    tt = _t(0.45)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    snap = _hp(n, 3200) * np.exp(-tt * 110.0)
    tt2 = np.maximum(0.0, tt - 0.04)
    whoosh = _bp(n, 260, 1100) * np.exp(-((tt2 - 0.09) ** 2) / 0.008) * (tt >= 0.04)
    return _norm(snap * 0.95 + whoosh * 0.68)


def sizzle(dur=0.65, seed=5):
    """XÈO! — nướng thịt / bóng rụt khi chạm lửa."""
    tt = _t(dur)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    env = np.sin(np.clip(tt / dur, 0, 1) * math.pi) ** 0.5
    crack = 0.65 + 0.35 * np.sin(2 * math.pi * 18 * tt) * np.cos(2 * math.pi * 31 * tt)
    return _norm(_bp(n, 2400, 6800) * env * crack)


def pot_boil_ding(seed=6):
    """TING! — Nồi Nấu Ăn sôi xong & báo chuông."""
    tt = _t(0.72)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    boil = _bp(n, 320, 900) * (0.5 + 0.5 * np.sin(2 * math.pi * 14 * tt)) * (tt < 0.30) * 0.30
    td = np.maximum(0.0, tt - 0.25)
    ding = (np.sin(2 * math.pi * 1046.5 * td) + 0.45 * np.sin(2 * math.pi * 2093.0 * td)) * np.exp(-td * 7.5) * (tt >= 0.25)
    return _norm(boil + ding)


def frog_slap(seed=7):
    """BỐP! — ếch quật lưỡi đánh rơi đồ."""
    tt = _t(0.18)
    f = 310.0 + 520.0 * np.exp(-tt * 42.0)
    ph = 2 * math.pi * np.cumsum(f) / SR
    zip_ = np.sin(ph) * np.exp(-tt * 34.0) * (tt < 0.08)
    ts = np.maximum(0.0, tt - 0.04)
    slap = _bp(_rng(seed).normal(0, 1, tt.size).astype(np.float32), 200, 1500) * np.exp(-ts * 48.0) * (tt >= 0.04)
    return _norm(zip_ * 0.65 + slap * 0.9)


def hammer_smash(seed=8):
    """RẦM! — búa đập đồ cháy / đập rau khổng lồ."""
    tt = _t(0.32)
    th = np.sin(2 * math.pi * 88.0 * tt) * np.exp(-tt * 18.0)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    wood = _bp(n, 420, 1900) * np.exp(-tt * 28.0)
    return _norm(th * 0.85 + wood * 0.55)


def page_flip(seed=9):
    """SOẠT — lật trang Sổ Tay."""
    tt = _t(0.22)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    env = (tt / 0.05).clip(0, 1) * np.exp(-np.maximum(0, tt - 0.04) * 18.0)
    return _norm(_bp(n, 1300, 4800) * env, peak=0.72)


def pan_flute_lullaby(seed=10):
    """Sáo Ngủ 4 nốt dịu êm ru ngủ boss."""
    notes = [523.25, 587.33, 659.25, 493.88]
    seg = int(0.34 * SR)
    out = np.zeros(seg * len(notes) + int(0.25 * SR), dtype=np.float32)
    rng = _rng(seed)
    for k, freq in enumerate(notes):
        tt = _t(0.46)
        env = np.sin(np.clip(tt / 0.46, 0, 1) * math.pi) ** 0.7
        vib = 1.0 + 0.012 * np.sin(2 * math.pi * 5.2 * tt)
        ph = 2 * math.pi * np.cumsum(freq * vib) / SR
        tone = np.sin(ph) + 0.18 * np.sin(2 * ph)
        breath = _bp(rng.normal(0, 1, tt.size).astype(np.float32), freq * 0.8, freq * 2.2) * 0.10
        i0 = k * seg
        out[i0:i0 + tt.size] += (tone + breath) * env
    return _norm(out, peak=0.78)


def hound_howl(seed=11):
    """Tiếng chó săn hú rợn từ xa."""
    tt = _t(1.15)
    f = 240.0 + 180.0 * np.sin(np.clip(tt / 1.15, 0, 1) * math.pi) ** 0.8 + 14.0 * np.sin(2 * math.pi * 6.5 * tt)
    ph = 2 * math.pi * np.cumsum(f) / SR
    env = np.sin(np.clip(tt / 1.15, 0, 1) * math.pi) ** 1.1
    sig = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)) * env
    return _norm(_lp(sig, 1800), peak=0.80)


def thunder_boom(seed=12):
    """ĐOÀNG! — tia sét mùa Xuân & sấm kéo dài."""
    tt = _t(1.35)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    crack = _bp(n, 1800, 7500) * np.exp(-tt * 28.0)
    rumble = _lp(n, 220) * (np.exp(-tt * 2.2) * (0.7 + 0.3 * np.sin(2 * math.pi * 7.5 * tt)))
    return _norm(crack * 0.72 + rumble * 1.45)


def shadow_hiss(seed=13):
    """Bàn Tay Bóng Tối rụt về / thì thầm tối."""
    tt = _t(0.55)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    env = (tt / 0.35).clip(0, 1) * np.exp(-np.maximum(0, tt - 0.35) * 18.0)
    return _norm(_bp(n, 900, 4200) * env, peak=0.70)


def freeze_shiver(seed=14):
    """Răng va lập cập / gió bấc đóng băng."""
    tt = _t(0.65)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    wind = _bp(n, 300, 1200) * np.sin(np.clip(tt / 0.65, 0, 1) * math.pi)
    chatter = np.sin(2 * math.pi * 1650 * tt) * ((np.sin(2 * math.pi * 16 * tt) > 0.7).astype(np.float32)) * 0.25
    return _norm(wind * 0.7 + chatter, peak=0.72)


def bee_buzz(dur=0.80, seed=15):
    """Vo ve đàn Ong Hộ Vệ."""
    tt = _t(dur)
    mod = 140.0 + 18.0 * np.sin(2 * math.pi * 5.0 * tt)
    ph = 2 * math.pi * np.cumsum(mod) / SR
    saw = 2.0 * ((ph / (2 * math.pi)) % 1.0) - 1.0
    env = np.sin(np.clip(tt / dur, 0, 1) * math.pi) ** 0.35
    return _norm(_bp(saw.astype(np.float32), 180, 1400) * env, peak=0.68)


def rock_crumble(seed=16):
    """LẠO XẠO RẦM — tảng đá/băng vỡ vụn."""
    tt = _t(0.55)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    out = _lp(n, 260) * np.exp(-tt * 9.0) * 0.85
    for d, f0 in ((0.0, 900), (0.07, 1300), (0.14, 760), (0.23, 1500)):
        tm = np.maximum(0.0, tt - d)
        out += _bp(n, f0 * 0.7, f0 * 1.6) * np.exp(-tm * 34.0) * (tt >= d) * 0.45
    return _norm(out, peak=0.84)


def tree_fall_thud(seed=17):
    """RẮC... ẦM! — cây thông ngả & đập đất."""
    tt = _t(0.95)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    creak = _bp(n, 500, 1700) * (0.4 + 0.6 * np.sin(2 * math.pi * 24 * tt) ** 2) * (tt < 0.38) * 0.55
    t2 = np.maximum(0.0, tt - 0.38)
    m2 = (tt >= 0.38).astype(np.float32)
    thud = np.sin(2 * math.pi * 62.0 * np.exp(-t2 * 4.5) * t2) * np.exp(-t2 * 9.5) * m2 * 1.25
    rustle = _bp(n, 900, 3400) * np.exp(-t2 * 5.2) * m2 * 0.55
    return _norm(creak + thud + rustle, peak=0.88)


def eat_chomp(seed=18):
    """NHAI NHAI — 2 nhịp cắn đồ ăn giòn."""
    tt = _t(0.42)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    out = np.zeros_like(tt)
    for d in (0.0, 0.20):
        tm = np.maximum(0.0, tt - d)
        m = (tt >= d).astype(np.float32)
        out += _bp(n, 480, 2400) * np.exp(-tm * 32.0) * m
        out += np.sin(2 * math.pi * 165 * tm) * np.exp(-tm * 42.0) * m * 0.35
    return _norm(out, peak=0.76)


def craft_pop(seed=19):
    """BỤP TING! — chế tạo xong 1 món đồ."""
    tt = _t(0.32)
    pop_f = 220.0 + 420.0 * np.clip(tt / 0.08, 0, 1)
    pop = np.sin(2 * math.pi * np.cumsum(pop_f) / SR) * np.exp(-tt * 28.0) * (tt < 0.14)
    tm = np.maximum(0.0, tt - 0.07)
    ding = (np.sin(2 * math.pi * 880 * tm) + 0.35 * np.sin(2 * math.pi * 1320 * tm)) * np.exp(-tm * 12.0) * (tt >= 0.07)
    return _norm(pop * 0.75 + ding * 0.85, peak=0.80)


def equip_clink(seed=20):
    """CÁCH! — đeo giáp / mũ / cầm vũ khí."""
    tt = _t(0.18)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    m1 = np.sin(2 * math.pi * 1240 * tt) * np.exp(-tt * 38.0)
    t2 = np.maximum(0.0, tt - 0.04)
    m2 = np.sin(2 * math.pi * 1860 * t2) * np.exp(-t2 * 32.0) * (tt >= 0.04)
    hit = _bp(n, 1600, 4200) * np.exp(-tt * 65.0) * 0.5
    return _norm(m1 * 0.6 + m2 * 0.7 + hit, peak=0.76)


def footstep_grass(seed=21):
    """SỘT — bước chân trên cỏ thu."""
    tt = _t(0.14)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    env = np.sin(np.clip(tt / 0.14, 0, 1) * math.pi) ** 0.7
    return _norm(_bp(n, 600, 2900) * env, peak=0.62)


def footstep_snow(seed=22):
    """LẠP XẠP — bước chân lún tuyết mùa Đông."""
    tt = _t(0.19)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    env = (np.sin(np.clip(tt / 0.19, 0, 1) * math.pi) ** 0.8) * (0.65 + 0.35 * np.sin(2 * math.pi * 34 * tt))
    return _norm(_bp(n, 1400, 5600) * env, peak=0.66)


def wind_winter(dur=1.40, seed=23):
    """VÙÙÙ... — gió bấc mùa Đông quét qua."""
    tt = _t(dur)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    w1 = _bp(n, 220, 680) * (0.6 + 0.4 * np.sin(2 * math.pi * 1.4 * tt))
    w2 = _bp(n, 700, 1500) * (0.4 + 0.6 * np.sin(2 * math.pi * 0.8 * tt + 1.1)) * 0.42
    env = np.sin(np.clip(tt / dur, 0, 1) * math.pi) ** 0.6
    return _norm((w1 + w2) * env, peak=0.72)


def rain_drizzle(dur=1.40, seed=24):
    """LÁCH TÁCH — mưa rào mùa Xuân."""
    tt = _t(dur)
    rng = _rng(seed)
    n = rng.normal(0, 1, tt.size).astype(np.float32)
    base = _bp(n, 1200, 5200) * 0.48
    drops = np.zeros_like(tt)
    for idx in rng.integers(0, tt.size - 400, size=34):
        dlen = 320
        dtt = np.linspace(0.0, dlen / SR, dlen, dtype=np.float32)
        drops[idx:idx + dlen] += _hp(n[idx:idx + dlen], 2800) * np.exp(-dtt * 140.0) * 0.85
    env = np.sin(np.clip(tt / dur, 0, 1) * math.pi) ** 0.35
    return _norm((base + drops) * env, peak=0.68)


def frog_croak(seed=25):
    """ỘP... ỘP — ếch ao mùa Xuân."""
    tt = _t(0.45)
    out = np.zeros_like(tt)
    for d in (0.0, 0.22):
        tm = np.maximum(0.0, tt - d)
        m = (tt >= d).astype(np.float32)
        f = 165.0 + 48.0 * np.exp(-tm * 16.0)
        am = 0.55 + 0.45 * np.sin(2 * math.pi * 38 * tm)
        out += np.sin(2 * math.pi * np.cumsum(f) / SR) * am * np.exp(-tm * 14.0) * m
    return _norm(_lp(out, 1100), peak=0.78)


def pig_oink(seed=26):
    """ỤT ỊT — tiếng Heo rừng / Vua Lợn."""
    tt = _t(0.32)
    f = 220.0 + 140.0 * np.sin(np.clip(tt / 0.32, 0, 1) * math.pi) ** 0.7
    saw = 2.0 * ((np.cumsum(f) / SR) % 1.0) - 1.0
    env = np.sin(np.clip(tt / 0.32, 0, 1) * math.pi) ** 0.8
    return _norm(_bp(saw.astype(np.float32), 260, 1450) * env, peak=0.74)


def beefalo_bellow(seed=27):
    """ỤM BÒÒÒ — tiếng Bò Lông Rậm gầm mùa động dục."""
    tt = _t(0.95)
    f = 95.0 + 18.0 * np.sin(2 * math.pi * 2.5 * tt) - 16.0 * (tt / 0.95)
    ph = 2 * math.pi * np.cumsum(f) / SR
    sig = (np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.28 * np.sin(3 * ph)) * np.sin(np.clip(tt / 0.95, 0, 1) * math.pi) ** 0.65
    return _norm(_lp(sig, 950), peak=0.82)


def bearger_roar(seed=28):
    """GRÀOOOO! — Gấu Lửng / Deerclops gầm trầm rung nền."""
    tt = _t(1.10)
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    f = 68.0 - 18.0 * (tt / 1.10) + 9.0 * np.sin(2 * math.pi * 19 * tt)
    ph = 2 * math.pi * np.cumsum(f) / SR
    growl = (np.sin(ph) + 0.45 * np.sin(2 * ph)) * 0.75 + _bp(n, 160, 900) * 0.65
    env = (tt / 0.12).clip(0, 1) * np.exp(-np.maximum(0, tt - 0.18) * 2.3)
    return _norm(_lp(growl, 1200) * env, peak=0.88)


def wormhole_gulp(seed=29):
    """ỰCH! — Hố Giun nuốt chửng rồi nhả."""
    tt = _t(0.55)
    f = 180.0 * np.exp(-tt * 4.5) + 75.0 + 210.0 * np.exp(-((tt - 0.34) ** 2) / 0.008)
    ph = 2 * math.pi * np.cumsum(f) / SR
    env = np.sin(np.clip(tt / 0.55, 0, 1) * math.pi) ** 0.7
    return _norm(_lp(np.sin(ph) + 0.25 * np.sin(2 * ph), 1200) * env, peak=0.82)


def ghost_wail(seed=30):
    """Uuuuu... — tiếng ma rền gần bia mộ / đêm trăng."""
    tt = _t(1.05)
    f = 420.0 + 65.0 * np.sin(2 * math.pi * 1.6 * tt) + 18.0 * np.sin(2 * math.pi * 5.8 * tt)
    ph = 2 * math.pi * np.cumsum(f) / SR
    env = np.sin(np.clip(tt / 1.05, 0, 1) * math.pi) ** 1.15
    n = _rng(seed).normal(0, 1, tt.size).astype(np.float32)
    return _norm((np.sin(ph) * 0.8 + _bp(n, 450, 1400) * 0.18) * env, peak=0.68)


CATALOG = {
    "axe_chop": axe_chop, "tool_break": tool_break, "pickaxe_clang": pickaxe_clang,
    "flint_spark": flint_spark, "sizzle": sizzle, "pot_boil_ding": pot_boil_ding,
    "frog_slap": frog_slap, "hammer_smash": hammer_smash, "page_flip": page_flip,
    "pan_flute_lullaby": pan_flute_lullaby, "hound_howl": hound_howl,
    "thunder_boom": thunder_boom, "shadow_hiss": shadow_hiss,
    "freeze_shiver": freeze_shiver, "bee_buzz": bee_buzz,
    "rock_crumble": rock_crumble, "tree_fall_thud": tree_fall_thud,
    "eat_chomp": eat_chomp, "craft_pop": craft_pop, "equip_clink": equip_clink,
    "footstep_grass": footstep_grass, "footstep_snow": footstep_snow,
    "wind_winter": wind_winter, "rain_drizzle": rain_drizzle,
    "frog_croak": frog_croak, "pig_oink": pig_oink,
    "beefalo_bellow": beefalo_bellow, "bearger_roar": bearger_roar,
    "wormhole_gulp": wormhole_gulp, "ghost_wail": ghost_wail,
}


if __name__ == "__main__":
    bad = 0
    for name, fn in CATALOG.items():
        y = fn()
        peak = float(np.max(np.abs(y)))
        finite = bool(np.all(np.isfinite(y)))
        ok = finite and y.size > 100 and 0.1 < peak <= 0.99
        print(f"  {name:20s} len={y.size/SR:.2f}s peak={peak:.2f} finite={finite} {'OK' if ok else 'BAD'}")
        bad += (not ok)
    raise SystemExit(bad)

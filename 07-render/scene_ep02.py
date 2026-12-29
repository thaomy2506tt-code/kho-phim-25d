# -*- coding: utf-8 -*-
"""SCENE EP02 — XỨ MỰC Tập 02 "Ngày 2–3: Bầy Ếch Trộm Đồ & Máy Khoa Học" (13 shot, 113.22s).
Nâng cấp đúng chuẩn đồ họa & chất lượng Tập 01 (scene_v3.py):
- Công cụ (Rìu Đá, Cuốc Chim) gắn vào TAY Vối qua RIG.draw(...) anchors (hand_near/hand_far), xoay theo cánh tay — KHÔNG để công cụ lơ lửn.
- Ba Lô Cỏ gắn đúng Lưng Vối.
- Mỗi shot có bố cục riêng, camera zoom/pan/shake, lớp nền/tiền cảnh, VFX khói/lửa/bụi/nước/mồ hôi/popup tượng thanh (CỐP! RẮC! BỐP! XÈO! KENG!).
- Giữ nguyên: phụ đề 3–5 chữ (V3._sub_chunk), HUD Đói dir="down" báo đỏ < 30% (24% → 18% → 75%), Mission cụ thể, Toast, Durbar, thẻ NGÀY 4 — NỒI CƠM ĐẦU TIÊN, kết S13 giọt mực + mắt + nụ cười quỷ mị + CTA.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for sub in ("03-nhan-vat", "04-props", "05-bo-canh"):
    p = os.path.join(ROOT, sub)
    if p not in sys.path:
        sys.path.insert(0, p)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import cairo
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, blob, glow, PAL
import bo_canh as BC
import voi as VOI
from voi import Voi, pose
import hud as HUD
import props as PR
import props_v3 as PV3
import props_ep02 as P2
import scene_v3 as V3
import timeline_ep02 as TL

W, H = 1080, 1920
TAU = math.tau
BOUNDS = list(TL.BOUNDS)
TOTAL = TL.TOTAL
NFRAMES = TL.NFRAMES
SHOT_NAMES = list(TL.SHOT_NAMES)
LINES = list(TL.LINES)

WORLD = V3.WORLD
RIG = V3.RIG
clamp = V3.clamp
seg = V3.seg
ease_out = V3.ease_out
ease_io = V3.ease_io
ease_in = V3.ease_in
bump = V3.bump
pick = V3.pick
begin_zoom = V3.begin_zoom
end_zoom = V3.end_zoom
vignette = V3.vignette
walk_pose = V3.walk_pose
draw_flame = V3.draw_flame
night_light = V3.night_light
ink_puddle = V3.ink_puddle
draw_growl = V3.draw_growl
draw_growl_text = V3.draw_growl_text
_lunge_state = V3._lunge_state
_zoom_pt = V3._zoom_pt
draw_eyes = V3.draw_eyes
draw_muc = V3.draw_muc
draw_bite_fx = V3.draw_bite_fx
bite_kick = V3.bite_kick
_text_wipe = V3._text_wipe
_sparks = V3._sparks

# Cấp mực giấy theo 13 shot (như scene_v3)
PAPER_ALPHA = [0.44, 0.42, 0.42, 0.00, 0.42, 0.00, 0.42, 0.00, 0.42, 0.42, 0.42, 0.40, 0.00]

# ---------------------------------------------------------------- CÔNG CỤ TRONG TAY (anchors)
def _axe_in_hand(ctx, anchors, ang, s=2.1, broken=False, seed=10, ox=0.0, oy=-10.0):
    """Vẽ Rìu Đá kẹp nắm tay Vối (hand_near), xoay theo cánh tay — không lơ lửn."""
    hx, hy = anchors["hand_near"]
    P2.axe(ctx, hx + ox, hy + oy, s=s, ang=ang, broken=broken, seed=seed)

def _pick_in_hand(ctx, anchors, ang, s=2.1, seed=20, ox=0.0, oy=-10.0):
    """Vẽ Cuốc Chim kẹp nắm tay Vối."""
    hx, hy = anchors["hand_near"]
    P2.pickaxe(ctx, hx + ox, hy + oy, s=s, ang=ang, seed=seed)

def _backpack_on_back(ctx, px, py, s=1.9, seed=30, worn=True):
    """Vẽ Ba Lô Cỏ ở Lưng Vối (trước khi vẽ thân → bị thân che phần sâu)."""
    P2.backpack(ctx, px - 7, py - 46, s=s, seed=seed, worn=True)

# ---------------------------------------------------------------- HUD Đói (dir="down", <30% báo đỏ!)
DOI_CFG_EP02 = dict(
    dir="down", limit=0.30,
    stages=[(0.30, "ĐÓI LẢ"), (0.60, "hơi đói"), (1.01, "no bụng")],
    crit_sub="phải kiếm ăn",
)
_ORIG_DOI = dict(HUD.STAT_CFG["doi"])

# Nhịp cắn Ếch trong S06 (37.42–48.5) -> rút Máu
BITE_TIMES_EP02 = [39.60, 41.10, 42.60]
BITE_DMG_EP02 = 8.0

# Chỉ số sinh tồn Tập 02: Đói (24% → 18% → 75%), Máu, Mất não, Bị ướt
STAT_TABLE_EP02 = [
    (0.0,     (0.24, 0.30, 1.00, 0.10)),   # S01 sáng: Đói 24% (đỏ + !)
    (17.96,   (0.24, 0.35, 1.00, 0.10)),   # S03 xong rìu
    (37.42,   (0.22, 0.40, 0.92, 0.10)),   # S05 ếch hiện, Máu hơi tụt
    (53.99,   (0.18, 0.35, 0.92, 0.10)),   # S08 chạng vạng: Đói 18% (đỏ + !)
    (68.50,   (0.75, 0.35, 0.95, 0.10)),   # sau khi ăn: Đói 75% (ổn định)
    (101.63,  (0.70, 0.40, 0.93, 0.10)),   # S12 đêm 3
    (113.22,  (0.68, 0.45, 0.90, 0.10)),   # S13 kết
]
STAT_RATES_EP02 = {"uot": 5.8, "doi": 0.0}
HP_T0, HP_T1, HP_DT = 0.0, 113.22, 0.01

def core_at_ep02(t):
    tt = STAT_TABLE_EP02
    if t <= tt[0][0]: return tt[0][1]
    if t >= tt[-1][0]: return tt[-1][1]
    for k in range(len(tt) - 1):
        t0, v0 = tt[k]; t1, v1 = tt[k + 1]
        if t0 <= t <= t1:
            f = ease_io((t - t0) / (t1 - t0))
            return tuple(v0[i] + (v1[i] - v0[i]) * f for i in range(4))
    return tt[-1][1]

def _build_hp_curve_ep02():
    n = int(round((HP_T1 - HP_T0) / HP_DT)) + 1
    arr = [1.0] * n
    dmg = 0.0
    lim = HUD.STAT_LIMIT
    for i in range(1, n):
        tm = HP_T0 + (i - 1) * HP_DT + 0.5 * HP_DT
        _, _, mau, _ = core_at_ep02(tm)
        for th in BITE_TIMES_EP02:
            if tm - HP_DT < th <= tm:
                dmg += BITE_DMG_EP02 / 100.0
        arr[i] = max(0.0, 1.0 - dmg)
    return arr

_HP_CURVE_EP02 = _build_hp_curve_ep02()
def hp_at_ep02(t):
    if t <= HP_T0: return 1.0
    x = (min(t, HP_T1) - HP_T0) / HP_DT
    i = int(x)
    if i >= len(_HP_CURVE_EP02) - 1: return _HP_CURVE_EP02[-1]
    f = x - i
    return _HP_CURVE_EP02[i] * (1 - f) + _HP_CURVE_EP02[i + 1] * f

def stats_at_ep02(t):
    doi, nao, mau_base, uot = core_at_ep02(t)
    mau = hp_at_ep02(t)
    return [("Đói", doi, "doi"), ("Mất não", nao, "nao"), ("Máu", mau, "mau"), ("Bị ướt", uot, "uot")]

def stat_over_ep02(t):
    d = {k: v for (_, v, k) in stats_at_ep02(t)}
    lim, mlim = HUD.STAT_LIMIT, HUD.MAU_LIMIT
    return {"doi": clamp((d["doi"] - lim) / (1.0 - lim)),
            "nao": clamp((d["nao"] - lim) / (1.0 - lim)),
            "uot": clamp((d["uot"] - lim) / (1.0 - lim)),
            "mau": clamp((mlim - d["mau"]) / mlim)}

def mau_pulse_ep02(t):
    p = 0.0
    for th in BITE_TIMES_EP02:
        dt = t - th
        if 0.0 <= dt < 0.55:
            p = max(p, (1.0 - dt / 0.55) ** 1.6)
    return clamp(p)

EXPR_HUD_EP02 = [
    (0.0,   "worried"), (7.0,   "tense"), (11.7, "happy"), (15.0, "excited"),
    (18.0,  "tense"), (22.0,  "shock"), (26.0, "worried"), (31.5, "happy"),
    (35.0,  "shock"), (39.0,  "scared"), (44.0, "tense"), (48.5, "relieved"),
    (54.0,  "worried"), (60.0,  "happy"), (68.0,  "smug"), (72.0, "shock"),
    (79.2,  "tense"), (85.0,  "excited"), (90.0, "happy"), (101.7, "hopeful"),
    (109.4, "tired"),
]

def phase_at_ep02(t):
    if t < 53.99: return "day"
    if t < 79.11: return "dusk"
    return "night"

def mission_at_ep02(t):
    """Nhiệm vụ cụ thể từng việc (Sổ Tay)."""
    if 6.93 <= t < 17.96:
        return {"items": [("Rìu Đá", 1 if t >= 11.7 else 0, 1)]}
    if 17.96 <= t < 31.25:
        return {"items": [("Chặt Thông", 1, 1), ("Gỗ", 1, 1)]}
    if 53.99 <= t < 71.49:
        return {"items": [("Bãi Lửa Nhỏ", 1 if t >= 62.0 else 0, 1)]}
    if 79.11 <= t < 88.43:
        return {"items": [("Cuốc Chim", 1 if t >= 82.0 else 0, 1), ("Vàng", 1, 1)]}
    if 88.43 <= t < 101.63:
        return {"items": [("Máy Khoa Học", 1, 1), ("Ba Lô Cỏ", 1 if t >= 94.0 else 0, 1)]}
    return None

def prog_at_ep02(t):
    return pick([(0.0, 0.05), (17.96, 0.20), (37.42, 0.40), (62.0, 0.60), (88.43, 0.80), (101.63, 0.95)], t)

# ---------------------------------------------------------------- NÊN MẸO (common layers)
def _bg_day(ctx, cam, t=0.0, dusk=0.0, night=0.0):
    WORLD.draw(ctx, cam)
    if dusk > 0.002: V3.V2.grade(ctx, "dusk", dusk)
    if night > 0.002: V3.V2.grade(ctx, "night", night)
    PR.boulder(ctx, 905, 1160, 4.0, seed=41)
    PR.bush(ctx, 130, 1265, 3.4, seed=31, sway=math.sin(t * 1.7) * 0.5)
    PR.dry_grass(ctx, 880, 1320, 3.2, seed=42, t=t, sway_amp=0.8)

def _bg_meadow(ctx, t, night=False):
    WORLD.draw(ctx, (60, 40))
    if night:
        V3.V2.grade(ctx, "night", 0.85)
    else:
        V3.V2.grade(ctx, "dusk", 0.30)
    PR.boulder(ctx, 900, 1320, 3.7, seed=44)
    PR.bush(ctx, 160, 1270, 3.5, seed=32, sway=math.sin(t * 1.6) * 0.5)
    PR.small_tuft(ctx, 380, 1330, 3.4, seed=64, sway=0.4)
    PR.small_tuft(ctx, 820, 1360, 3.2, seed=65, sway=0.5)

# ================================================================ S01 — ĐÓI BÁO ĐỎ (0.00–6.93)
def s01_day2_hungry(ctx, lt, dur, t):
    _bg_day(ctx, (60 + 4 * ease_io(lt / dur), 40 + 2 * ease_io(lt / dur)), t)
    shake = math.sin(t * 16.0) * 1.5
    # Vối ngồi thụp, ôm bụng, đói dữ dội
    pp = pose(x=540 + shake, y=1285, s=3.9, facing=1, crouch=12.0, lean=0.10, head_tilt=-0.14,
              hand_near=(6.0, -30.0), hand_far=(-3.6, -36.0), gaze=(0.45, 0.25))
    expr = "worried" if lt < 3.0 else "tired"
    RIG.draw(ctx, pp, expr=expr)
    # sóng bụng đói (ocr ocr) vẽ sau người
    growl = bump(lt, 0.4, 2.6) + bump(lt, 4.2, 6.2)
    if growl > 0.02:
        draw_growl(ctx, 590, 1175, u=clamp(growl * 1.3), flip=1, t=t, seed=65, scale=1.1)
        draw_growl_text(ctx, 690, 1135, alpha=clamp(growl * 1.3), scale=1.1)
    # mồ hôi honộ trên trán khi đói
    for k in range(2):
        uu = (lt * 1.4 + k * 0.5) % 1.0
        K.blob(ctx, 532 + 8 * math.sin(lt * 7 + k), 1228 - 16 * uu, 4 + 3 * uu, PAL["paper_lt"],
               seed=900 + k, points=6, amp=0.5, alpha=0.6 * (1 - uu), sx=1.1, sy=0.8)
    vignette(ctx, 0.14, col=(0.20, 0.14, 0.08))

# ================================================================ S02 — SỔ TAY: NHIỆM VỤ TẠO RÌU (6.93–11.63)
def s02_book_mission_axe(ctx, lt, dur, t):
    _bg_day(ctx, (196, 82), t, dusk=0.25)
    open_k = ease_out(seg(lt, 0.0, 0.7))
    ctx.save()
    ctx.translate(650, 880)
    ctx.scale(0.70 + 0.16 * open_k, 0.70 + 0.16 * open_k)
    shape(ctx, [(-340, -210), (340, -210), (340, 210), (-340, 210)], PAL["paper_lt"], "ink", 5.0, seed=12, amp=1.5)
    brush(ctx, [(0, -200), (0, 200)], 4.0, "ink_fade", seed=13, amp=0.5, pass2=False)
    a = ease_out(seg(lt, 0.5, 1.3))
    if a > 0.02:
        K.draw_text(ctx, "NHIỆM VỤ", -175, -140, K.FONT_BLACK, 44, "ink", alpha=min(1.0, a * 1.5))
        K.draw_text(ctx, "1. Tạo Rìu Đá", -175, -40, K.FONT_HAND2, 38, "ink", alpha=a)
        K.draw_text(ctx, "(1 Cành · 1 Đá Lửa)", -175, 16, K.FONT_HAND2, 30, "ink_fade", alpha=a)
        K.draw_text(ctx, "2. Tìm thức ăn", -175, 100, K.FONT_HAND2, 38, "red", alpha=a)
        # Icon Rìu Đá minh họa trang phải
        P2.axe(ctx, 170, -10, s=3.4, ang=-0.28, seed=19)
    ctx.restore()
    # Vối đứng tách bên trái nhìn sang sách (không đè lên trang sách)
    pp = pose(x=185, y=1278, s=3.6, facing=1, crouch=0.35, lean=0.08,
              hand_near=(8.0, -40.0), hand_far=(-3.6, -38.0),
              gaze=(0.75, -0.15))
    anchors = RIG.draw(ctx, pp, expr="tense")
    if open_k > 0.35:
        u = clamp((open_k - 0.35) / 0.4)
        _axe_in_hand(ctx, anchors, -0.35 + 0.35 * u, s=1.9 * (0.6 + 0.4 * u), seed=14)
    vignette(ctx, 0.18, col=(0.22, 0.14, 0.08))

# ================================================================ S03 — CHẾ RÌU ĐÁ (11.63–17.96)
def s03_craft_axe(ctx, lt, dur, t):
    begin_zoom(ctx, 1.02, 540, 1080)
    _bg_day(ctx, (250, 92), t, dusk=0.35)
    crafted = lt >= 1.5
    crouch = 0.5 * (1.0 - ease_out(seg(lt, 1.1, 1.8)))
    stamp = bump(lt, 1.0, 1.55)  # fermeture "CỐP!"
    pp = pose(x=520, y=1276, s=3.9, facing=1, crouch=crouch, lean=0.06,
              hand_near=(7.0, -42.0 + 3.0 * stamp), hand_far=(-3.6, -38.0),
              head_tilt=-0.05 * stamp, gaze=(0.52, -0.10 * stamp))
    expr = "excited" if not crafted else "smug"
    anchors = RIG.draw(ctx, pp, expr=expr)
    # rìu trong tay Vối (gắn tay) — hiện dần khi chế xong
    if crafted or lt > 0.9:
        u = clamp(seg(lt, 0.7, 1.5))
        _axe_in_hand(ctx, anchors, -0.25 + 0.15 * math.sin(lt * 3), s=2.1 * (0.5 + 0.5 * u), seed=14)
    # hiệu ứng "CỐP!" khi hoàn thành
    ST = 1.35
    if ST <= lt < ST + 0.62:
        u = (lt - ST) / 0.62
        sc = 1.30 - 0.30 * ease_out(min(1.0, u * 3.4))
        PV3.sfx_text(ctx, "CỐP!", 812, 606, 102, "paper_lt", "ink", rot=0.14,
                     alpha=clamp(2.4 * (1 - u)), scale=sc, seed=15)
        if u < 0.45:
            PR.pink_light_ring(ctx, 540, 1174, 70 + 150 * ease_out(u * 2.2), t=t, alpha=0.5 * (1 - u * 2.2))
    if 1.6 < lt < 2.7:
        HUD.draw_popup(ctx, "RÌU ĐÁ", 540, 1392, life=seg(lt, 1.6, 2.7), color="fire_lt", size=70)
        if lt < 1.95:
            u = (lt - 1.6) / 0.35
            PR.sparkle(ctx, 540, 1330, 72 * (1 - u * 0.4), alpha=1 - u * 0.7, rot=u * 1.5)
    # toast RÌU ĐÁ
    if 13.1 <= t <= 15.1:
        ta = ease_out(seg(t, 13.1, 13.4)) * (1.0 - ease_io(seg(t, 14.7, 15.1)))
        HUD.draw_toast(ctx, "RÌU ĐÁ", alpha=ta, y=355, slide=ease_out(seg(t, 13.1, 13.4)), icon="flame", t=t)
    end_zoom(ctx)

# ================================================================ S04 — CHẠT THÔNG & RÌU GẢY (17.96–31.25)
# Cây thông ở bên phải, VOIN chặt, cây đổ, rìu gãy (RẮC!), Vội shock rồi chế rìu mới.
def s04_chop_axe_breaks(ctx, lt, dur, t):
    _bg_day(ctx, (196, 78), t, dusk=0.45)
    tree_x, tree_y = 740.0, 1275.0
    # giai đoạn
    chop_start, chop_end = 0.6, 4.2      # vung rìu chặt
    fall_start, fall_end = 4.2, 7.2      # cây ngã
    break_start, break_end = 7.6, 8.6    # rìu gãy
    repaired = lt > 9.6
    # gió rung cây khi chặt
    shake_tree = 0.0
    if chop_start <= lt < chop_end:
        shake_tree = 6.0 * math.sin(lt * 22.0) * bump(lt, chop_start, chop_end)
    # góc nghiêng cây (ngã sang trái)
    fall = 0.0
    if lt >= fall_start:
        fall = ease_out(seg(lt, fall_start, fall_end)) * 1.55
    # độ bền rìu (durbar): 1 → 0 trong lúc chặt
    dur_p = 1.0
    if chop_start <= lt < chop_end:
        dur_p = 1.0 - 0.62 * ease_io(seg(lt, chop_start, chop_end))
    if break_start <= lt:
        dur_p = 0.0
    # ----- nền: bóng cây + cỏ
    PR.dry_grass(ctx, 620, 1340, 3.3, seed=2, t=t, sway_amp=1.0)
    PR.dry_grass(ctx, 900, 1360, 3.1, seed=3, t=t, sway_amp=0.8)
    # ----- vẽ cây thông (có zoom-offset qua _zoom_pt để quay quanh gốc)
    cx0, cy0 = _zoom_pt(tree_x, tree_y, 1.02, 540, 1080)
    ctx.save(); ctx.translate(cx0, cy0); ctx.rotate(fall)
    if fall > 0.02:
        # cây đã ngã: tán lá đỡ đất, gốc trơ
        P2.pine_tree(ctx, 0, 0, 3.4, seed=101, sway=shake_tree * 0.1, fallen=True)
    else:
        P2.pine_tree(ctx, 0, 0, 3.6, seed=101, sway=shake_tree * 0.3)
    ctx.restore()
    # bụi khi cây đập đất
    if fall_start + 0.5 < lt < fall_start + 1.6:
        u = (lt - (fall_start + 0.5)) / 1.1
        for k in range(8):
            dx = math.cos(math.pi * (0.1 + 0.8 * k / 7)) * 140 * ease_out(u) * (1 if k % 2 else -1)
            dy = -math.sin(math.pi * (0.1 + 0.8 * k / 7)) * 50 * ease_out(u)
            K.blob(ctx, cx0 + dx, cy0 + 40 + dy, (16 - 8 * u) * (0.7 + 0.3 * (k % 3)), "paper_sh",
                   seed=400 + k, points=8, amp=2.5, alpha=0.5 * (1 - u) ** 1.1, sx=1.25, sy=0.8)
    # gỗ + hạt thông rơi sau khi ngã
    if lt >= fall_end:
        P2.pine_log(ctx, cx0 - 10, cy0 + 36, 2.6, ang=0.35, seed=11)
        for k, (dx, dy, a) in enumerate([(-22, 14, -0.4), (18, 12, 0.5), (40, 18, -0.2), (-8, 24, 0.6)]):
            P2.pine_cone(ctx, cx0 + dx, cy0 + dy, 1.8, seed=31 + k)
    # ----- Vối đứng sát cây, vung rìu vào thân
    swing = 0.0
    if chop_start <= lt < chop_end:
        u = seg(lt, chop_start, chop_end)
        # vung rồi đập: ang dao động
        swing = -0.4 + 0.9 * math.sin(u * math.pi * 2.0) * bump(lt, chop_start, chop_end)
    vx = 520.0
    recoil = bump(lt, 4.0, 4.5) * 10  # giật khi rìu gãy
    pp = pose(x=vx + recoil, y=1276, s=3.9, facing=1, crouch=2.0 + 2.5 * bump(lt, chop_start, chop_end),
              lean=0.12 + 0.18 * bump(lt, chop_start, chop_end) - 0.10 * (lt > break_start),
              hand_near=(8.0 + 6.0 * bump(lt, chop_start, chop_end), -44.0 + 4.0 * bump(lt, chop_start, chop_end)),
              hand_far=(-3.6, -38.0), head_tilt=0.05 * swing, gaze=(0.6, 0.2))
    if lt < chop_start:
        expr = "tense"
    elif lt < break_start:
        expr = "determined"
    elif lt < 9.6:
        expr = "shock"
    else:
        expr = "happy"
    anchors = RIG.draw(ctx, pp, expr=expr)
    # RÌU ĐÁ gắn tay VOIN, xoay theo vung tay
    if lt < break_end or repaired:
        _axe_in_hand(ctx, anchors, swing, s=2.15, broken=(break_start <= lt and not repaired), seed=14)
    # hiệu ứng chém: träi gỗ, lá kim bay, chữ CỐP! mỗi nhịp
    chop_hits = [1.2, 2.0, 2.8, 3.6]
    for k, ht in enumerate(chop_hits):
        u = (lt - ht) / 0.45
        if 0.0 <= u < 1.0:
            # tia gỗ bay từ thân cây
            tx, ty = _zoom_pt(tree_x - 10, tree_y - 40 - k * 10, 1.02, 540, 1080)
            _sparks(ctx, tx + 8, ty - 12, min(1.0, u * 1.4), seed=500 + k, n=5, scale=0.8,
                    cols=("umber_lt", "paper_sh"))
            PV3.sfx_text(ctx, "CỐP!", tree_x + 40, tree_y - 90 - k * 14, 86, "paper_lt", "ink",
                         rot=0.10 * (k % 2), alpha=clamp(2.2 * (1 - u)), scale=1.05 - 0.25 * u, seed=200 + k)
    # RẮC! khi rìu gãy
    if break_start <= lt < break_start + 0.7:
        u = (lt - break_start) / 0.7
        sc = 1.25 - 0.25 * ease_out(min(1.0, u * 3.0))
        PV3.sfx_text(ctx, "RẮC!", 760, 700, 110, "fire_lt", "ink", rot=-0.12,
                     alpha=clamp(2.6 * (1 - u)), scale=sc, seed=300)
        if u < 0.4:
            PR.pink_light_ring(ctx, 760, 700, 90 + 260 * ease_out(u * 2), t=t, alpha=0.55 * (1 - u * 2.2))
    # màn hình rung nhẹ khi rìu gãy
    shake = 0.0
    # ----- thanh độ bền rìu (durbar)
    if chop_start <= lt < break_end:
        fr = max(0.0, dur_p)
        HUD.draw_durbar(ctx, 540, 1385, frac=fr, alpha=0.9, label="Rìu Đá")
    # chế lại rìu mới (xuất hiện khi repaired)
    if repaired:
        u = ease_io(seg(lt, 9.6, 10.6))
        if u > 0.02:
            _axe_in_hand(ctx, anchors, -0.2, s=2.15 * u, broken=False, seed=14, ox=6.0, oy=-8.0)

# ================================================================ S05 — ĐỒNG CỎ & HỎ ẾCH (31.25–37.42)
def s05_meadow_frogs(ctx, lt, dur, t):
    _bg_meadow(ctx, t)
    # hố nước giữa đồng
    P2.pond_edge(ctx, 740, 1290, s=2.4, t=t, ripple=0.6, seed=90)
    # ếch ngồi trong hố
    for k, (fx, fy, sd) in enumerate([(690, 1280, 71), (795, 1290, 73), (860, 1275, 75)]):
        P2.frog(ctx, fx, fy, s=1.7, facing=-1, hop=t * 3.0 + k * 1.5, tongue=0.0, seed=sd)
    # đàn bò xa pô trong nền
    for k, (cx, cy) in enumerate([(200, 1080), (360, 1060), (520, 1090)]):
        P2.cow_distant(ctx, cx, cy, s=1.9, seed=110 + k * 5, tone=0.25, grazing=True)
    # Vối đứng bên trái, hôi hả, tay trỏ về ếch
    walk = ease_out(seg(lt, 0.0, 1.4))
    vx = 300 + 240 * walk
    pp = pose(x=vx, y=1276, s=3.8, facing=1, crouch=0.6, lean=0.05,
              hand_near=(8.0, -40.0), hand_far=(-3.6, -38.0), gaze=(0.7, 0.1))
    expr = "happy"
    RIG.draw(ctx, pp, expr=expr)
    vignette(ctx, 0.16, col=(0.24, 0.16, 0.10))

# ================================================================ S06 — ẾCH CHIẾN ĐỘI & RÚNG ĐỒ (37.42–48.5)
def s06_frogs_ambush_drop(ctx, lt, dur, t):
    _bg_meadow(ctx, t)
    shake = math.sin(t * 26.0) * 7.0 if lt > 1.0 else 0.0
    # Vỗ giật bị đòn lưỡi
    flinch = bump(lt, 1.6, 2.4) + bump(lt, 3.4, 4.2)
    pp = pose(x=430 + shake, y=1276, s=3.9, facing=1, crouch=2.5 + 5.0 * flinch,
              lean=0.15 - 0.25 * flinch, head_tilt=0.10 * flinch,
              hand_near=(10.0, -48.0 + 8.0 * flinch), hand_far=(-3.6, -38.0),
              gaze=(0.55, 0.0))
    expr = "scared" if flinch > 0.2 else ("tense" if lt < 1.0 else "determined")
    anchors = RIG.draw(ctx, pp, expr=expr)
    # rìu trong tay (gắn tay)
    _axe_in_hand(ctx, anchors, -0.3, s=2.0, seed=14)
    # ếch nhảy xổ ra từ hố, quật lưỡi
    frogs = [(610, 1290, 81), (705, 1310, 83), (790, 1275, 85)]
    for k, (fx, fy, sd) in enumerate(frogs):
        hop = max(0.0, math.sin(lt * 5.0 + k * 1.4))
        tongue = bump(lt, 1.5 + k * 0.5, 2.1 + k * 0.5)
        P2.frog(ctx, fx - k * 16, fy, s=1.8, facing=-1, hop=t * 5.0 + k, tongue=tongue, seed=sd)
        # lưỡi đỏ quật ra
        if tongue > 0.05:
            L = 100 * tongue
            pts = [(fx + 14, fy - 3)]
            for m in range(1, 9):
                uu = m / 8
                pts.append((fx + 14 + L * uu, fy - 3 - L * uu * 0.06 + 8 * math.sin(uu * TAU * 1.5) * tongue))
            brush(ctx, pts, 5.0, PAL["red"], seed=sd + 9, amp=0.6, taper_start=0.4, taper_end=0.8,
                  pass2=False, spacing=3.0)
            blob(ctx, fx + 14 + L, fy - 7, 5.0, PAL["red"], seed=sd + 10)
    # chữ BỐP! khi lưỡi đập
    for k, (fx, fy, sd) in enumerate(frogs):
        tt0 = 1.5 + k * 0.5
        u = (lt - tt0) / 0.5
        if 0.0 <= u < 1.0 and bump(lt, tt0, tt0 + 0.5) > 0.05:
            PV3.sfx_text(ctx, "BỐP!", 540 + (k - 1) * 110, 970, 96, "fire_lt", "ink",
                         rot=0.12 * k, alpha=clamp(2.4 * (1 - u)), scale=1.15 - 0.4 * u, seed=400 + k)
            PR.pink_light_ring(ctx, 540 + (k - 1) * 110, 1030, 60 + 200 * ease_out(u), t=t, alpha=0.5 * (1 - u))
    # đồ đạc văng tung tóe ra đất khi bị đòn
    drop = ease_out(seg(lt, 2.5, 5.0))
    if drop > 0.05:
        P2.axe(ctx, 260 - drop * 50, 1325, s=1.5, ang=1.2, broken=True, seed=14)
        blob(ctx, 310 - drop * 40, 1340, 14, "sage", seed=91)
        blob(ctx, 355 - drop * 20, 1345, 13, PAL["ink_fade"], seed=92)
        # bụi văng
        for k in range(4):
            K.blob(ctx, 290 + k * 22 - drop * 30, 1335 - 20 * k, 9 * (1 - drop), "paper_sh", seed=930 + k,
                   points=7, amp=1.5, alpha=0.4 * (1 - drop))
    vignette(ctx, 0.20, col=(0.26, 0.16, 0.10))

# ================================================================ S07 — NÉ ĐÓN & THU CHÂN ẾCH (48.5–53.99)
def s07_dodge_collect_legs(ctx, lt, dur, t):
    _bg_meadow(ctx, t)
    vx = 480 + math.sin(lt * 3.0) * 55
    duck = bump(lt, 0.8, 1.9)
    pp = pose(x=vx, y=1276, s=3.9, facing=1, crouch=1.0 + 7.0 * duck, lean=0.18 * duck - 0.10,
              hand_near=(9.0, -46.0 + 6.0 * duck), hand_far=(-3.6, -38.0),
              head_tilt=-0.08 * duck, gaze=(0.6, 0.1))
    expr = "tense" if duck > 0.4 else ("determined" if lt < 1.0 else "relieved")
    anchors = RIG.draw(ctx, pp, expr=expr)
    # rìu trong tay (gắn tay)
    _axe_in_hand(ctx, anchors, -0.25, s=2.0, seed=14)
    # ếch còn lại ở phải, bị hạ gọn
    if lt < 3.0:
        P2.frog(ctx, 760, 1310, s=1.7, facing=-1, hop=lt * 4.0, tongue=0.0, seed=95)
    # chân ếch rơi xuống đất (chiến lợi phẩm) + ba lô cỏ (vẽ sau, gần lưng)
    collect = ease_out(seg(lt, 1.8, 3.2))
    if collect > 0.05:
        P2.frog_leg_skewer(ctx, 330 - collect * 40, 1340, s=2.0, ang=0.15, seed=121, roasted=True)
        blob(ctx, 380 - collect * 35, 1350, 11, "paper_sh", seed=94)
    # ba lô cỏ trên lưng VOIN (gắn lưng, sau thân)
    _backpack_on_back(ctx, vx, 1276, s=1.7, seed=30)
    vignette(ctx, 0.16, col=(0.24, 0.16, 0.10))

# ================================================================ S08 — BÃI LỬA & NƯỚNG CHÂN ẾCH (53.99–71.49)
def s08_campfire_roast_eat(ctx, lt, dur, t):
    dusk_k = ease_io(seg(lt, 0.0, 3.0))
    begin_zoom(ctx, 1.02, 540, 1080)
    _bg_day(ctx, (190, 84), t, dusk=0.55 * dusk_k, night=0.15 * dusk_k)
    # bãi lửa nhỏ ở bên phải
    P2.campfire(ctx, 640, 1310, s=2.4, t=t, lit=(lt >= 4.5), seed=60, size_mult=1.05)
    lit = lt >= 4.5
    if lit:
        night_light(ctx, t, (640, 1255), 340, amount=0.0, dark=0.72 * dusk_k, warm=0.65)
    # Vối cầm xiên chân ếch về phía lửa
    hold = ease_out(seg(lt, 2.0, 3.0))
    cheer = ease_out(seg(lt, 7.5, 8.6))
    pp = pose(x=440, y=1280, s=3.9, facing=1, crouch=0.8 + 1.0 * hold, lean=0.05,
              hand_near=(10.0 + 4.0 * cheer, -48.0 - 5.0 * hold + 2.0 * cheer),
              hand_far=(-3.6, -38.0), head_tilt=-0.04 * cheer, gaze=(0.58, -0.10 * hold))
    if lt < 2.0:
        expr = "worried"
    elif lt < 8.5:
        expr = "tense"
    else:
        expr = "happy"
    anchors = RIG.draw(ctx, pp, expr=expr)
    # xiên chân ếch trên lửa (gắn tay VOIN)
    if lit and hold > 0.3:
        hx, hy = anchors["hand_near"]
        P2.frog_leg_skewer(ctx, hx + 12, hy - 26, s=2.2, ang=-0.25 + 0.1 * math.sin(t * 3), seed=122, roasted=True)
    # lửa bùng "Tách!" + XÈO! nướng
    if 7.5 <= lt < 8.6:
        u = (lt - 7.5) / 1.1
        PV3.sfx_text(ctx, "TÁCH!", 600, 930, 92, "fire_lt", "ink", rot=-0.09,
                     alpha=clamp(2.4 * (1 - u)), scale=1.1 - 0.3 * u, seed=50)
        _sparks(ctx, 640, 1230, min(1.0, u * 1.3), seed=70, n=7, scale=1.0)
    if 8.5 <= lt < 10.2:
        u = (lt - 8.5) / 1.7
        PV3.sfx_text(ctx, "XÈO!", 620, 950, 90, "fire_lt", "ink", rot=0.10,
                     alpha=clamp(2.2 * (1 - u)), scale=1.12 - 0.35 * u, seed=60)
        PV3.sizzle(ctx, 640, 1250, min(1.0, u * 1.4), s=1.0, seed=510)
    # (toast vẽ tập trung trong draw_overlays để tránh trùng lớp)
    # HUD: Đói 18% đỏ (S08 đầu) → sau ăn 75%
    end_zoom(ctx)
    # ánh lửa lan sáng vùng đồng
    if lit:
        K.glow(ctx, 640, 1244, 420 + 150 * dusk_k, PAL["fire_lt"], (0.20 + 0.12 * dusk_k), additive=True)

# ================================================================ S09 — NHÂN SÂM BIẾT CHẠY (71.49–79.11)
def s09_mandrake_chase(ctx, lt, dur, t):
    _bg_meadow(ctx, t, night=True)
    # Vối chạy theo nhân sasm sau lưng
    chase = ease_io(seg(lt, 0.4, 1.6))
    vx = 360 + 260 * chase
    run = math.sin(lt * 18.0) * 4
    pp = pose(x=vx + run, y=1276, s=3.8, facing=1, lean=0.18, crouch=3.0,
              bob=0.5 * math.sin(t * 3.0), hand_near=(10.0, -46.0), hand_far=(-3.6, -38.0),
              head_tilt=-0.10, gaze=(0.75, 0.05))
    expr = "shock"
    anchors = RIG.draw(ctx, pp, expr=expr)
    # nhân sâm biết chạy ở trước VOIN
    mx = vx - 130 + 40 * math.sin(lt * 10)
    P2.mandrake(ctx, mx, 1300, s=2.4, t=t, pulled=True, seed=105)
    # bụi soil bay sau nhân sâm
    if chase > 0.2:
        for k in range(3):
            uu = (lt * 1.2 + k * 0.3) % 1.0
            K.blob(ctx, mx + 18 + 30 * k * uu, 1310 - 10 * uu, 7 * (1 - 0.6 * uu), "paper_sh",
                   seed=950 + k, points=7, amp=1.5, alpha=0.4 * (1 - uu), sx=1.2, sy=0.8)
    # chữ "Ờ kìa!"
    if 1.2 < lt < 2.2:
        u = (lt - 1.2) / 1.0
        PV3.sfx_text(ctx, "Ơ KÌA!", 540, 720, 96, "fire_lt", "ink", rot=-0.08,
                     alpha=clamp(2.5 * (1 - u)), scale=1.2 - 0.4 * u, seed=310)
    vignette(ctx, 0.20, col=(0.12, 0.08, 0.12))

# ================================================================ S10 — TẢNG VÀNG & CUỐC CHIM (79.11–88.43)
def s10_gold_boulder_pick(ctx, lt, dur, t):
    _bg_day(ctx, (250 + 6 * ease_io(lt / dur), 92), t)
    crack = seg(lt, 3.0, 7.5)
    P2.gold_boulder(ctx, 730, 1275, s=2.2, crack=crack, seed=41, nuggets=(3 if lt > 6.5 else 0))
    # mảnh vàng rơi
    if lt > 6.5:
        u = seg(lt, 6.5, 8.2)
        for k in range(3):
            P2.pine_cone(ctx, 710 + k * 30, 1320 + 20 * math.sin(u * 5 + k), 1.6, seed=130 + k)
    # VOIN vung cuốc chim (gắn tay)
    swing = 0.0
    if lt >= 2.5:
        swing = -0.5 + 1.0 * math.sin((lt - 2.5) * math.pi * 1.8) * bump(lt, 2.5, 5.5)
    vx = 510.0
    pp = pose(x=vx, y=1276, s=3.9, facing=1, crouch=1.2 + 2.0 * bump(lt, 2.5, 5.5),
              lean=0.10 + 0.25 * bump(lt, 2.5, 5.5),
              hand_near=(8.0 + 5.0 * bump(lt, 2.5, 5.5), -44.0 + 3.0 * bump(lt, 2.5, 5.5)),
              hand_far=(-3.6, -38.0), head_tilt=0.08 * swing, gaze=(0.65, 0.15))
    expr = "tense" if lt < 5.5 else ("excited" if lt < 8.0 else "happy")
    anchors = RIG.draw(ctx, pp, expr=expr)
    _pick_in_hand(ctx, anchors, swing, s=2.15, seed=20)
    # KENG! mỗi cú gõ vào đá
    for k, ht in enumerate([3.0, 4.2, 5.4]):
        u = (lt - ht) / 0.5
        if 0.0 <= u < 1.0:
            bx, by = _zoom_pt(730, 1240, 1.02, 540, 1080)
            _sparks(ctx, bx + 6, by - 10, min(1.0, u * 1.4), seed=600 + k, n=6, scale=1.0,
                    cols=("paper_lt", "fire_lt"))
            PV3.sfx_text(ctx, "KENG!", 700 + k * 14, 700 - k * 10, 100, "fire_lt", "ink",
                         rot=0.10 * k, alpha=clamp(2.6 * (1 - u)), scale=1.15 - 0.35 * u, seed=700 + k)
            if u < 0.35:
                PR.pink_light_ring(ctx, bx, by, 70 + 180 * ease_out(u * 2), t=t, alpha=0.5 * (1 - u * 2.2))
    vignette(ctx, 0.16, col=(0.24, 0.16, 0.10))

# ================================================================ S11 — MÁY KHOA HỌC & BA LÔ CỎ (88.43–101.63)
def s11_science_backpack(ctx, lt, dur, t):
    begin_zoom(ctx, 1.02, 540, 1080)
    _bg_day(ctx, (250, 92), t)
    # Máy Khoa Học bên phải, bánh răng xoay
    P2.science_machine(ctx, 710, 1255, s=2.4, t=t, seed=50)
    # VOIN đứng bên trái, nhìn máy
    admire = ease_out(seg(lt, 0.0, 1.5))
    wear = lt >= 5.5
    pp = pose(x=460, y=1276, s=3.9, facing=1, crouch=0.6, lean=0.05,
              hand_near=(7.0, -42.0), hand_far=(-3.6, -38.0),
              head_tilt=-0.06, gaze=(0.7, 0.05))
    expr = "happy" if (wear or admire > 0.6) else ("tense" if lt < 1.5 else "hopeful")
    anchors = RIG.draw(ctx, pp, expr=expr)
    # Ba Lô Cỏ ở Lưng VOIN (trước khi vẽ người → trên lưng) và khi đeo thì trên vai
    if not wear:
        P2.backpack(ctx, 595, 1315, s=1.7, seed=30)
    else:
        _backpack_on_back(ctx, 460, 1276, s=1.9, seed=30)
        # xỏ quai trên vai VOIN
        brush(ctx, [(452, 1232), (444, 1208)], 2.8, PAL["umber"], seed=30, amp=0.3, pass2=False, spacing=2.0)
    # toast BA LÔ CỎ
    if 94.0 <= t <= 96.0:
        ta = ease_out(seg(t, 94.0, 94.3)) * (1.0 - ease_io(seg(t, 95.4, 96.0)))
        HUD.draw_toast(ctx, "BA LÔ CỎ (+8)", alpha=ta, y=355, slide=ease_out(seg(t, 94.0, 94.3)), t=t)
    # hiệu ứng máy hoạt động: khói nhẹ + tia tít
    if lt > 1.0:
        for k in range(2):
            uu = (t * 0.5 + k * 0.5) % 1.0
            P2.campfire(ctx, 710 - 22 + 6 * math.sin(t * 2 + k), 1190 - 40 * uu, s=0.8, t=t, lit=False, seed=600 + k, size_mult=0.7)
    end_zoom(ctx)
    vignette(ctx, 0.16, col=(0.22, 0.14, 0.08))

# ================================================================ S12 — ĐÊM 3 BÌNH YÊN + THẺ NGÀY 4 (101.63–109.39)
def s12_night3_peace_warn(ctx, lt, dur, t):
    begin_zoom(ctx, 1.03, 540, 1080)
    _bg_day(ctx, (190, 70), t, night=0.82)
    # Máy Khoa Học + bãi lửa khiên
    P2.science_machine(ctx, 740, 1255, s=2.2, t=t, seed=50)
    P2.campfire(ctx, 540, 1315, s=2.3, t=t, lit=True, seed=61, size_mult=1.0)
    night_light(ctx, t, (540, 1265), 380, 0.82)
    # VOIN ngồi bên lửa, vui vẻ
    happy = lt < 3.2
    tense = lt >= 3.2
    pp = pose(x=390, y=1278, s=3.8, facing=1, bob=0.5 * math.sin(t * 2.5), lean=0.02,
              hand_near=(9.0, -50.0), hand_far=(-3.6, -38.0), gaze=(0.5, 0.0))
    expr = "happy" if happy else ("tense" if lt < 4.6 else "worried")
    anchors = RIG.draw(ctx, pp, expr=expr)
    # ba lô cỏ trên lưng
    _backpack_on_back(ctx, 390, 1278, s=1.8, seed=30)
    # Sổ Tay mở cảnh báo "NGÀY 4 — NỒI CƠM ĐẦU TIÊN" (trước thẻ chuyển)
    if lt >= 3.2:
        a = ease_out(seg(lt, 3.2, 4.0))
        ctx.save()
        ctx.translate(540, 640)
        shape(ctx, [(-280, -140), (280, -140), (280, 140), (-280, 140)], PAL["paper_lt"], "red", 5.0, seed=120, amp=1.2, alpha=a)
        K.draw_text(ctx, "SẮP TỚI: NGÀY 4", 0, -55, K.FONT_BLACK, 38, "red", "cm", alpha=a)
        K.draw_text(ctx, "Xây Nồi Nấu Ăn!", 0, 30, K.FONT_HAND2, 40, "ink", "cm", alpha=a)
        ctx.restore()
    end_zoom(ctx)
    # thẻ NGÀY 4 — NỒI CƠM ĐẦU TIÊN (trùng nhẹ với HUD out)
    if 106.63 <= t <= 109.39:
        ca = ease_out(seg(t, 106.63, 107.25)) * (1.0 - ease_io(seg(t, 109.09, 109.39)))
        sc = 0.90 + 0.10 * ease_out(seg(t, 106.63, 107.45))
        HUD.draw_next_card(ctx, alpha=ca, day=4, title="NỒI CƠM ĐẦU TIÊN", scale=sc, cy=520)

# ================================================================ S13 — GIỌT MỰC → MẮT + NỤ CƯỜI QUỶ MỊ (109.39–113.22)
def s13_stinger_eye_ep02(ctx, lt, dur, t):
    ctx.set_source_rgb(0.0, 0.0, 0.0); ctx.paint()
    HIT = 0.56
    EYE_T = 0.90
    OPEN0, OPEN1 = 1.20, 1.50
    CLOSE0, CLOSE1 = 4.60, 4.95
    SMILE0, SMILE1 = 1.26, 2.12
    FADE0, FADE1 = 5.05, 5.45
    # giọt mực trắng rơi
    if lt < HIT:
        u = seg(lt, 0.03, HIT)
        y = -90.0 + (1340.0 + 90.0) * (u ** 2.2)
        x = 540.0
        trail = [(x, y - 120.0 - 260.0 * u), (x + 16.0, y - 40.0), (x - 16.0, y - 40.0)]
        ctx.set_source_rgba(0.96, 0.94, 0.88, 0.35 + 0.5 * u)
        ctx.new_path(); K.poly_path(ctx, trail); ctx.fill()
        drop = [(x, y - 46.0), (x + 24.0, y - 6.0), (x + 20.0, y + 20.0),
                (x, y + 32.0), (x - 20.0, y + 20.0), (x - 24.0, y - 6.0)]
        K.fill_shape(ctx, drop, PAL["paper_lt"], seed=31, amp=2.5)
        K.glow(ctx, x, y, 110.0, PAL["paper_lt"], 0.25, additive=True)
    else:
        v = lt - HIT
        K.blob(ctx, 540, 1348, 16 * clamp(1 - v / 0.25), PAL["paper_lt"], seed=33, points=9, amp=2,
               alpha=clamp(1 - v / 0.3))
        for k in range(9):
            a = -math.pi / 2 + (k - 4) * 0.33 + 0.15
            sp = 160 + 90 * (k % 3)
            px = 540 + math.cos(a) * sp * v * 1.5
            py = 1348 + math.sin(a) * sp * v * 1.5 + 520 * v * v
            r = max(0.0, (9 - (k % 3) * 2.2) * (1 - v / 0.62))
            K.blob(ctx, px, py, r, PAL["paper_lt"], seed=40 + k, points=7, amp=1.0,
                   alpha=clamp((1 - v / 0.62) * 1.4) if r > 0.3 else 0)
        for i in range(2):
            u = clamp((v - i * 0.12) / 0.95)
            if 0 < u < 1:
                rx = 40 + 300 * ease_out(u); ry = rx * 0.24
                ctx.save(); ctx.translate(540, 1352); ctx.scale(1, ry / rx)
                ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU)
                ctx.set_source_rgba(0.95, 0.92, 0.85, 0.85 * ((1 - u) ** 1.2) * (1 - seg(lt, 1.02, 1.22)))
                ctx.set_line_width(max(2.0, 12 * (1 - u))); ctx.stroke()
                ctx.restore()
    # gợn sóng nhẹ sau mắt
    hold = seg(lt, 1.05, 1.65) * (1.0 - ease_io(seg(lt, 5.15, 5.85)))
    if hold > 0.01:
        for k in range(2):
            ph = ((lt - 1.05) / 1.45 + 0.5 * k) % 1.0
            rx = 180.0 + 470.0 * ph; ry = rx * 0.26
            ctx.save(); ctx.translate(540.0, 1346.0); ctx.scale(1.0, ry / rx)
            ctx.new_path(); ctx.arc(0.0, 0.0, rx, 0.0, TAU)
            ctx.set_source_rgba(*PAL["paper_lt"], 0.16 * ((1.0 - ph) ** 1.6) * hold)
            ctx.set_line_width(max(1.5, 5.0 * (1.0 - ph))); ctx.stroke()
            ctx.restore()
    # nụ cười quỷ mị
    def _smile_u(lt2):
        return ease_out(seg(lt2, SMILE0, SMILE1))
    def _eye_open(lt2):
        if lt2 < OPEN0: return 0.0
        if lt2 < OPEN1: return ease_io(seg(lt2, OPEN0, OPEN1))
        if lt2 < CLOSE0: return 1.0 + 0.026 * math.sin((lt2 - OPEN1) * 2.6) * (1.0 - seg(lt2, 4.95, CLOSE0))
        if lt2 < CLOSE1: return 1.0 - ease_io(seg(lt2, CLOSE0, CLOSE1))
        return 0.0
    u = _smile_u(lt)
    fade = 1.0 - ease_io(seg(lt, FADE0, FADE1))
    if u > 0.01 and fade > 0.01:
        cx, cy = 540.0, 1524.0
        half = 96.0 + 170.0 * u
        pulse = 1.0 + 0.035 * math.sin(lt * 5.3 - 0.6)
        depth = (22.0 + 54.0 * u) * pulse
        tilt = -0.058 * u
        K.glow(ctx, cx, cy + depth * 0.46, half * 1.14, PAL["paper_lt"], 0.10 * u * fade * pulse, additive=True)
        K.glow(ctx, cx + 18.0, cy + depth * 0.36, half * 0.72, PAL["fire_lt"], 0.050 * u * fade, additive=True)
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(tilt)
        def mouth_path():
            ctx.new_path()
            ctx.move_to(-half, -8.0)
            ctx.curve_to(-half * 0.64, depth * 0.66, -half * 0.30, depth * 1.00, 0.0, depth * 1.04)
            ctx.curve_to(half * 0.30, depth * 1.00, half * 0.68, depth * 0.64, half, -16.0)
            ctx.curve_to(half * 0.62, depth * 0.22, half * 0.30, depth * 0.05, 0.0, depth * 0.05)
            ctx.curve_to(-half * 0.30, depth * 0.05, -half * 0.64, depth * 0.22, -half, -8.0)
            ctx.close_path()
        mouth_path()
        ctx.set_source_rgba(*PAL["paper_lt"], 0.94 * fade)
        ctx.fill()
        ctx.save(); mouth_path(); ctx.clip()
        g = cairo.LinearGradient(0.0, -18.0, 0.0, depth * 0.64)
        g.add_color_stop_rgba(0, 0.045, 0.038, 0.052, 0.72 * fade)
        g.add_color_stop_rgba(0.55, 0.045, 0.038, 0.052, 0.20 * fade)
        g.add_color_stop_rgba(1, 0.045, 0.038, 0.052, 0.0)
        ctx.rectangle(-half - 8.0, -56.0, 2.0 * half + 16.0, depth + 120.0)
        ctx.set_source(g); ctx.fill()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for kk, frac in enumerate((-0.80, -0.62, -0.44, -0.26, -0.08, 0.10, 0.28, 0.46, 0.64, 0.81)):
            x0 = frac * half + (K.h01(kk, 351, "x") - 0.5) * 5.0
            sway = (K.h01(kk, 352, "s") - 0.5) * 8.0 * u
            ctx.new_path()
            ctx.move_to(x0 * 0.96, -46.0)
            ctx.curve_to(x0 + sway * 0.4, depth * 0.30, x0 + sway, depth * 0.72, x0, depth * 1.18 + 12.0)
            ctx.set_source_rgba(0.055, 0.047, 0.060, 0.90 * fade)
            ctx.set_line_width(6.0 + 2.0 * K.h01(kk, 353, "w"))
            ctx.stroke()
        ctx.restore()
        mouth_path()
        ctx.set_source_rgba(*PAL["paper_lt"], 0.52 * fade)
        ctx.set_line_width(2.4); ctx.stroke()
        for sgn in (-1, 1):
            x0 = sgn * half
            y0 = -16.0 if sgn > 0 else -8.0
            pts = [(x0 - sgn * 4.0, y0), (x0 + sgn * 26.0 * u, y0 - 12.0 * u), (x0 + sgn * 48.0 * u, y0 - 34.0 * u)]
            brush(ctx, pts, 5.0, PAL["paper_lt"], seed=350 + sgn, amp=1.0 * u,
                  alpha=0.34 * fade * u, taper_start=0.25, taper_end=0.15, pass2=False, spacing=4.0)
        ctx.restore()
    # con mắt mở, liếc quét rồi khoá người xem
    o = _eye_open(lt)
    fade_e = 1.0 - ease_io(seg(lt, FADE0, FADE1))
    if lt >= EYE_T and fade_e > 0.001:
        cxe, cye = 540.0, 1342.0
        rx = 96.0 + 214.0 * ease_out(seg(lt, EYE_T, 1.42))
        pulse = 1.0 + 0.12 * math.sin(lt * 5.3 - 0.6) * u
        if o > 0.04:
            K.glow(ctx, cxe, cye, rx * 1.20, PAL["paper_lt"], 0.15 * o * fade_e * pulse, additive=True)
            K.glow(ctx, cxe, cye, rx * 1.55, PAL["fire_lt"], 0.055 * o * fade_e * (0.75 + 0.25 * pulse), additive=True)
        ry_max = 96.0
        ry = max(2.0, ry_max * (0.055 + 0.945 * max(0.0, o)) * (1.0 - 0.045 * u))
        N = 44
        ss = [-1.0 + 2.0 * i / N for i in range(N + 1)]
        top = [(cxe + rx * s, cye - ry * (max(0.0, 1.0 - s * s)) ** 0.68) for s in ss]
        bot = [(cxe + rx * s, cye + ry * (max(0.0, 1.0 - s * s)) ** 0.68) for s in ss[::-1]]
        lens = top + bot
        def lens_path():
            ctx.new_path()
            for j, (px, py) in enumerate(lens):
                if j == 0: ctx.move_to(px, py)
                else: ctx.line_to(px, py)
            ctx.close_path()
        a_ring = seg(lt, EYE_T, 1.02) * (1.0 - seg(o, 0.05, 0.30)) * fade_e
        if a_ring > 0.02:
            lens_path(); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.set_source_rgba(*PAL["white"], 0.88 * a_ring)
            ctx.set_line_width(8.5); ctx.stroke()
        a_fill = seg(o, 0.08, 0.42) * fade_e
        if a_fill > 0.01:
            lens_path()
            ctx.set_source_rgba(*PAL["white"], 0.97 * a_fill)
            ctx.fill()
            if o > 0.12:
                ctx.save(); lens_path(); ctx.clip()
                scan1 = ease_io(seg(lt, 1.46, 1.86))
                scan2 = ease_io(seg(lt, 1.98, 2.40))
                micro = seg(lt, 2.75, 3.20) * 0.03 * math.sin((lt - 2.4) * 1.35)
                lookx = -0.34 + 0.58 * scan1 - 0.24 * scan2 + micro
                looky = seg(lt, 2.90, 3.40) * 0.035 * math.sin(lt * 1.6 + 0.4)
                pxc = cxe + lookx * rx * 0.52
                pyc = cye + 3.0 + looky * ry * 0.35
                pry = ry * 0.82
                prx = max(8.0, 26.0 * (0.75 + 0.25 * max(0.0, o)) * (1.0 - 0.16 * u))
                ctx.save(); ctx.translate(pxc, pyc); ctx.scale(prx, pry)
                ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
                ctx.set_source_rgba(*PAL["ink"], 0.985 * a_fill); ctx.fill()
                ctx.save(); ctx.translate(pxc - prx * 0.36, pyc - pry * 0.36); ctx.scale(7.5, 7.5)
                ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
                ctx.set_source_rgba(*PAL["white"], 0.92 * a_fill); ctx.fill()
                ctx.save(); ctx.translate(pxc + prx * 0.34, pyc + pry * 0.40); ctx.scale(3.2, 3.2)
                ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
                ctx.set_source_rgba(*PAL["white"], 0.55 * a_fill); ctx.fill()
                ctx.restore()
        if o > 0.10:
            a_rim = seg(o, 0.10, 0.40) * fade_e
            lens_path(); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.set_source_rgba(*PAL["ink"], 0.96 * a_rim)
            ctx.set_line_width(11.0); ctx.stroke()
    # tan vào đen ở cuối
    fo = ease_io(seg(lt, 5.20, 5.83))
    if fo > 0.001:
        ctx.set_source_rgba(0.0, 0.0, 0.0, fo); ctx.paint()

SHOTS = [
    s01_day2_hungry, s02_book_mission_axe, s03_craft_axe, s04_chop_axe_breaks,
    s05_meadow_frogs, s06_frogs_ambush_drop, s07_dodge_collect_legs, s08_campfire_roast_eat,
    s09_mandrake_chase, s10_gold_boulder_pick, s11_science_backpack, s12_night3_peace_warn,
    s13_stinger_eye_ep02,
]

def shot_at(t):
    for i in range(len(SHOTS)):
        if BOUNDS[i] <= t < BOUNDS[i + 1] or (i == len(SHOTS) - 1 and t >= BOUNDS[i]):
            return i, t - BOUNDS[i], BOUNDS[i + 1] - BOUNDS[i]
    return 0, 0.0, 1.0

# ---------------------------------------------------------------- OVERLAYS (phụ đề, HUD, durbar, toast, card)
def _sub_chunk(text, t, t0, t1):
    return V3._sub_chunk(text, t, t0, t1)

def draw_overlays(ctx, t):
    # --- phụ đề 3–5 chữ/lần
    for (t0, t1, text) in LINES:
        if t0 <= t <= t1:
            sub_txt, ct0, ct1 = _sub_chunk(text, t, t0, t1)
            a = clamp((t - ct0) / 0.08) * clamp((ct1 - t) / 0.08)
            col = "paper_lt" if t >= BOUNDS[12] else "paper_lt"
            HUD.draw_subtitle(ctx, sub_txt, alpha=a, y=1688, size=50, color=col, outline_col="ink")
    # --- HUD trên (tắt khi vào stinger S13)
    if t < BOUNDS[12]:
        HUD.STAT_CFG["doi"] = DOI_CFG_EP02
        try:
            day = 2 if t < BOUNDS[9] else 3
            phase = phase_at_ep02(t)
            prog = prog_at_ep02(t)
            expr = pick(EXPR_HUD_EP02, t)
            slide_top = 1 - ease_out(seg(t, 0.0, 0.6))
            slide_bot = 1 - ease_out(seg(t, 0.1, 0.7))
            alpha = 1.0
            stats = stats_at_ep02(t)
            HUD.draw_top_bar(ctx, RIG, day=day, phase=phase, prog=prog, expr=expr, t=t, alpha=alpha,
                             slide=slide_top, mission=mission_at_ep02(t), stats=stats,
                             mau_pulse=mau_pulse_ep02(t))
            HUD.draw_bottom_banner(ctx, title="XỨ MỰC TẬP 02", sub="NGÀY 2–3", t=t, alpha=alpha, slide=slide_bot)
        finally:
            HUD.STAT_CFG["doi"] = _ORIG_DOI
    # --- thanh độ bendu rìu ở S04
    if BOUNDS[3] <= t <= BOUNDS[3] + 9.0:
        el = t - BOUNDS[3]
        fr = 1.0
        if 0.6 <= el < 4.2:
            fr = 1.0 - 0.62 * ease_io(seg(el, 0.6, 4.2))
        if el >= 7.6:
            fr = 0.0
        HUD.draw_durbar(ctx, 540, 1385, frac=max(0.0, fr), alpha=0.9, label="Rìu Đá")
    # --- toast nhận món mới
    for t_toast, lbl in [(13.1, "RÌU ĐÁ"), (62.8, "BÃI LỬA NHỎ"), (94.0, "BA LÔ CỎ (+8)")]:
        if t_toast <= t <= t_toast + 2.0:
            ta = ease_out(seg(t, t_toast, t_toast + 0.3)) * (1.0 - ease_io(seg(t, t_toast + 1.6, t_toast + 2.0)))
            HUD.draw_toast(ctx, lbl, alpha=ta, y=388, slide=ease_out(seg(t, t_toast, t_toast + 0.3)), t=t)
    # --- thẻ chuyển NGÀY 4 — NỒI CƠM ĐẦU TIÊN (trước S13)
    if BOUNDS[11] + 5.0 <= t <= BOUNDS[12]:
        ca = ease_out(seg(t, BOUNDS[11] + 5.0, BOUNDS[11] + 5.6)) * (1.0 - ease_io(seg(t, BOUNDS[12] - 0.3, BOUNDS[12])))
        sc = 0.90 + 0.10 * ease_out(seg(t, BOUNDS[11] + 5.0, BOUNDS[11] + 5.9))
        HUD.draw_next_card(ctx, alpha=ca, day=4, title="NỒI CƠM ĐẦU TIÊN", scale=sc, cy=520)

def render(ctx, t, overlays=True):
    ctx.save()
    i, lt, dur = shot_at(t)
    SHOTS[i](ctx, lt, dur, t)
    ctx.restore()
    pa = PAPER_ALPHA[i]
    if pa > 0:
        K.apply_paper(ctx, pa)
    if overlays:
        vignette(ctx, 0.14, col=(0.20, 0.14, 0.08)) if t < BOUNDS[8] else None
        draw_overlays(ctx, t)

def render_frame_png(path, t):
    surf, ctx = K.new_frame("paper")
    render(ctx, t)
    K.save_png(surf, path)

if __name__ == "__main__":
    import time
    out = os.path.join(ROOT, "06-shotlist", "frames")
    os.makedirs(out, exist_ok=True)
    times = [1.3, 8.0, 14.0, 24.0, 34.0, 42.0, 50.0, 62.0, 74.0, 84.0, 95.0, 105.0, 111.0]
    t0 = time.time()
    for i, tt in enumerate(times):
        t1 = time.time()
        render_frame_png(os.path.join(out, f"ep02_shot_{i+1:02d}.png"), tt)
        print(f"ep02 shot {i+1:02d} t={tt:5.2f}  {time.time()-t1:5.2f}s")
    print("total", round(time.time() - t0, 1), "s")

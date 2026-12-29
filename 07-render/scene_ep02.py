# -*- coding: utf-8 -*-
"""SCENE EP02 — XỨ MỰC Tập 02 "Ngày 2–3: Bầy Ếch Trộm Đồ & Máy Khoa Học" (13 shot, 113.22s)."""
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
from inkcore import brush, fill_shape, outline, shape, blob, glow, draw_text, draw_text_outline, PAL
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

# Cấu hình HUD chuẩn DST cho Tập 02: Bụng/Đói dir="down", < 30% báo động đỏ!
DOI_CFG_EP02 = dict(
    dir="down", limit=0.30,
    stages=[(0.30, "ĐÓI LẢ"), (0.60, "hơi đói"), (1.01, "no bụng")],
    crit_sub="phải kiếm ăn",
)


def _bg_meadow(ctx, t, grade_mode=None, grade_amt=0.0):
    WORLD.draw(ctx, t=t)
    if grade_mode and grade_amt > 0:
        V3.V2.grade(ctx, grade_mode, grade_amt)
    PR.bush(ctx, 130, 1265, 3.4, seed=31, sway=math.sin(t * 1.5) * 0.5)
    PR.dry_grass(ctx, 880, 1320, 3.2, seed=42, t=t, sway_amp=0.8)


def _s01_day2_hungry(ctx, lt, dur, t):
    _bg_meadow(ctx, t)
    shake = math.sin(t * 18.0) * 2.0
    RIG.draw(ctx, pose(x=540 + shake, y=1285, s=3.9, facing=1, crouch=0.55, head_tilt=-0.15), expr="shock")


def _s02_book_mission(ctx, lt, dur, t):
    _bg_meadow(ctx, t)
    RIG.draw(ctx, pose(x=320, y=1280, s=3.7, facing=1, crouch=0.35), expr="tense")
    open_k = ease_out(seg(lt, 0.0, 0.7))
    ctx.save()
    ctx.translate(540, 860)
    ctx.scale(0.8 + 0.2 * open_k, 0.8 + 0.2 * open_k)
    shape(ctx, [(-340, -210), (340, -210), (340, 210), (-340, 210)], "paper_lt", "ink", 5.0, seed=12, amp=1.5)
    brush(ctx, [(0, -200), (0, 200)], 4.0, "ink_fade", seed=13, amp=0.5, pass2=False)
    a = ease_out(seg(lt, 0.5, 1.3))
    draw_text(ctx, "NHIỆM VỤ", -175, -135, K.FONT_BLACK, 42, "ink", alpha=a)
    draw_text(ctx, "1. Tạo Rìu Đá", -175, -35, K.FONT_HAND2, 36, "ink", alpha=a)
    draw_text(ctx, "(1 Cành + 1 Đá Lửa)", -175, 20, K.FONT_HAND2, 28, "ink_fade", alpha=a)
    draw_text(ctx, "2. Tìm thức ăn", -175, 100, K.FONT_HAND2, 36, "red", alpha=a)
    P2.axe(ctx, 175, -30, s=2.2, ang=0.3, seed=14)
    ctx.restore()


def _s03_craft_axe(ctx, lt, dur, t):
    _bg_meadow(ctx, t)
    crafted = lt >= 1.3
    crouch = 0.45 * (1.0 - ease_out(seg(lt, 1.1, 1.8)))
    RIG.draw(ctx, pose(x=520, y=1276, s=3.9, facing=1, crouch=crouch, arm_near=-0.5 if crafted else 0.3),
             expr="happy" if crafted else "tense")
    if not crafted:
        P2.axe(ctx, 640, 1230, s=1.8, ang=0.2)
        blob(ctx, 640, 1230, 18 * math.sin(seg(lt, 0.7, 1.3) * math.pi), "fire_lt", seed=9)
    else:
        P2.axe(ctx, 625, 1135, s=2.0, ang=-0.4)


def _s04_chop_axe_breaks(ctx, lt, dur, t):
    _bg_meadow(ctx, t)
    tree_x, tree_y = 740, 1275
    chop = math.sin(lt * 10.0) * 0.6 if lt < 4.5 else 0.0
    broken = 4.6 <= lt <= 8.8
    rebuilt = lt > 9.5
    # Cây thông bên phải (ngã khi lt > 3.5)
    ctx.save()
    ctx.translate(tree_x, tree_y)
    if lt > 3.5:
        ctx.rotate(ease_out(seg(lt, 3.5, 4.4)) * 1.35)
    shape(ctx, [(-18, 0), (18, 0), (12, -160), (-12, -160)], "umber", "ink", 3.4, seed=21, amp=0.8)
    for ty, w in [(-140, 95), (-220, 75), (-290, 52)]:
        shape(ctx, [(-w, ty), (0, ty - 110), (w, ty)], "sage_dk", "ink", 3.2, seed=22 + int(-ty), amp=1.0)
    ctx.restore()
    expr = "shock" if (4.5 <= lt <= 8.8) else ("tense" if not rebuilt else "happy")
    RIG.draw(ctx, pose(x=520, y=1276, s=3.9, facing=1, arm_near=-0.4 + chop), expr=expr)
    P2.axe(ctx, 630, 1150 + chop * 40, s=1.9, ang=-0.4 + chop, broken=broken)


def _s05_meadow_frogs(ctx, lt, dur, t):
    _bg_meadow(ctx, t)
    # Hố nước & 3 con ếch
    shape(ctx, [(620, 1320), (880, 1315), (920, 1365), (590, 1370)], "ink_fade", "ink", 3.0, seed=31, amp=1.2)
    for k, (fx, fy) in enumerate([(690, 1295), (795, 1310), (870, 1290)]):
        P2.frog(ctx, fx, fy, s=1.6, facing=-1, hop=t * 4.5 + k * 1.3, seed=70 + k * 5)
    RIG.draw(ctx, pose(x=320 + lt * 22, y=1276, s=3.8, facing=1), expr="happy")


def _s06_frogs_ambush_drop(ctx, lt, dur, t):
    _bg_meadow(ctx, t)
    shake = math.sin(t * 28.0) * 8.0
    RIG.draw(ctx, pose(x=430 + shake, y=1276, s=3.9, facing=1, crouch=0.25), expr="pain" if int(lt * 4) % 2 == 0 else "shock")
    for k, (fx, fy) in enumerate([(610, 1285), (705, 1310), (790, 1275)]):
        tg = max(0.0, math.sin(lt * 5.2 + k * 1.4))
        P2.frog(ctx, fx - k * 18, fy, s=1.7, facing=-1, hop=t * 6.0 + k, tongue=tg, seed=80 + k * 4)
    # Đồ văng ra đất
    drop_k = ease_out(seg(lt, 2.5, 5.0))
    if drop_k > 0.05:
        P2.axe(ctx, 260 - drop_k * 50, 1325, s=1.4, ang=1.2)
        blob(ctx, 310 - drop_k * 40, 1340, 14, "sage", seed=91)
        blob(ctx, 355 - drop_k * 20, 1345, 13, "ink_fade", seed=92)


def _s07_dodge_collect(ctx, lt, dur, t):
    _bg_meadow(ctx, t)
    vx = 480 + math.sin(lt * 3.0) * 60
    RIG.draw(ctx, pose(x=vx, y=1276, s=3.9, facing=1, arm_near=-0.6 * math.cos(lt * 6.0)), expr="tense")
    P2.axe(ctx, vx + 95, 1140, s=1.8, ang=-0.3)
    if lt < 3.0:
        P2.frog(ctx, 760, 1310, s=1.6, facing=-1, hop=lt * 5.0, seed=95)


def _s08_campfire_roast_eat(ctx, lt, dur, t):
    dusk_k = ease_io(seg(lt, 0.0, 2.5))
    _bg_meadow(ctx, t, "dusk", 0.55 * dusk_k)
    lit = lt >= 7.5
    P2.campfire(ctx, 640, 1310, s=2.2, t=t, lit=lit)
    if lit:
        V3.V2.night_light(ctx, t, (640, 1265), 340, 0.45 * dusk_k)
    crouch = 0.45 if lt < 12.0 else 0.15
    expr = "shock" if lt < 4.0 else ("tense" if lt < 12.5 else "happy")
    RIG.draw(ctx, pose(x=440, y=1280, s=3.9, facing=1, crouch=crouch), expr=expr)
    if 8.5 <= lt <= 13.5:
        # Xiên chân ếch nướng trên lửa
        brush(ctx, [(515, 1210), (635, 1255)], 4.0, "umber", seed=99, amp=0.3, pass2=False)
        blob(ctx, 635, 1255, 14, "fire", seed=100)


def _s09_mandrake_chase(ctx, lt, dur, t):
    _bg_meadow(ctx, t, "dusk", 0.4)
    vx = 360 + lt * 38
    RIG.draw(ctx, pose(x=vx, y=1276, s=3.8, facing=1, lean=0.12), expr="shock")
    P2.mandrake(ctx, vx - 135, 1315, s=2.1, t=t, pulled=True, seed=105)


def _s10_gold_boulder_pick(ctx, lt, dur, t):
    _bg_meadow(ctx, t)
    crack = seg(lt, 3.0, 8.5)
    P2.gold_boulder(ctx, 730, 1275, s=2.0, crack=crack)
    swing = math.sin(lt * 9.0) * 0.55 if lt >= 2.5 else 0.0
    RIG.draw(ctx, pose(x=510, y=1276, s=3.9, facing=1, arm_near=-0.4 + swing), expr="tense")
    P2.pickaxe(ctx, 620, 1140 + swing * 45, s=1.9, ang=-0.3 + swing)
    if lt > 5.5:
        for gx, gy in [(690, 1340), (775, 1348)]:
            blob(ctx, gx, gy, 13, "fire", seed=gx)


def _s11_science_backpack(ctx, lt, dur, t):
    _bg_meadow(ctx, t)
    P2.science_machine(ctx, 710, 1255, s=2.2, t=t)
    wear_bp = lt >= 5.5
    RIG.draw(ctx, pose(x=460, y=1276, s=3.9, facing=1), expr="happy")
    if wear_bp:
        P2.backpack(ctx, 415, 1155, s=1.8)
    else:
        P2.backpack(ctx, 595, 1315, s=1.6)


def _s12_night3_peace_warn(ctx, lt, dur, t):
    _bg_meadow(ctx, t, "night", 0.85)
    P2.science_machine(ctx, 740, 1255, s=2.1, t=t)
    P2.campfire(ctx, 540, 1315, s=2.2, t=t, lit=True)
    RIG.draw(ctx, pose(x=390, y=1278, s=3.8, facing=1), expr="happy" if lt < 3.5 else "tense")
    P2.backpack(ctx, 345, 1160, s=1.7)
    V3.V2.night_light(ctx, t, (540, 1275), 390, 0.82)
    if lt >= 3.2:
        # Sổ tay mở cảnh báo Nồi Nấu Ăn
        a = ease_out(seg(lt, 3.2, 4.0))
        ctx.save()
        ctx.translate(540, 620)
        shape(ctx, [(-270, -135), (270, -135), (270, 135), (-270, 135)], "paper_lt", "red", 5.0, seed=120, amp=1.2, alpha=a)
        draw_text(ctx, "SẮP TỚI: NGÀY 4", 0, -55, K.FONT_BLACK, 38, "red", "cm", alpha=a)
        draw_text(ctx, "Dựng Nồi Nấu Ăn!", 0, 25, K.FONT_HAND2, 40, "ink", "cm", alpha=a)
        ctx.restore()


def _s13_stinger_eye_ep02(ctx, lt, dur, t):
    V3.s19_v2(ctx, lt * 0.55, dur, t)


SHOTS = [
    _s01_day2_hungry, _s02_book_mission, _s03_craft_axe, _s04_chop_axe_breaks,
    _s05_meadow_frogs, _s06_frogs_ambush_drop, _s07_dodge_collect, _s08_campfire_roast_eat,
    _s09_mandrake_chase, _s10_gold_boulder_pick, _s11_science_backpack, _s12_night3_peace_warn,
    _s13_stinger_eye_ep02,
]


def shot_at(t):
    for i in range(len(SHOTS)):
        if BOUNDS[i] <= t < BOUNDS[i + 1] or (i == len(SHOTS) - 1 and t >= BOUNDS[i]):
            return i, t - BOUNDS[i], BOUNDS[i + 1] - BOUNDS[i]
    return 0, 0.0, 1.0


def _hud_values(t):
    if t < 54.0:
        doi = 0.24 - 0.06 * seg(t, 0.0, 54.0)
    elif t < 68.5:
        doi = 0.18
    else:
        doi = 0.18 + 0.57 * ease_out(seg(t, 68.5, 71.2))
    mau = 1.0 - 0.28 * seg(t, 38.0, 48.0) + 0.15 * seg(t, 68.5, 71.2)
    return clamp(doi), 0.18, clamp(mau), 0.05


def draw_overlays(ctx, t):
    # Phụ đề 3–5 chữ/lần
    for (t0, t1, text) in LINES:
        if t0 <= t <= t1:
            sub_txt, ct0, ct1 = V3._sub_chunk(text, t, t0, t1)
            a = clamp((t - ct0) / 0.08) * clamp((ct1 - t) / 0.08)
            col = "paper_lt" if t >= BOUNDS[12] else "paper_lt"
            HUD.draw_subtitle(ctx, sub_txt, alpha=a, y=1688, size=50, color=col, outline_col="ink")

    # HUD trên (ẩn khi vào stinger S13)
    if t < BOUNDS[12]:
        orig_doi = HUD.STAT_CFG["doi"]
        HUD.STAT_CFG["doi"] = DOI_CFG_EP02
        try:
            day = 2 if t < BOUNDS[9] else 3
            phase = "dusk" if BOUNDS[7] <= t < BOUNDS[9] else ("night" if t >= BOUNDS[11] else "day")
            doi, nao, mau, uot = _hud_values(t)
            stats = [("Đói", doi, "doi"), ("Mất não", nao, "nao"), ("Máu", mau, "mau"), ("Bị ướt", uot, "uot")]
            mission = dict(items=[
                ("Rìu Đá", 1 if t >= 13.0 else 0, 1),
                ("Bãi Lửa", 1 if t >= 62.6 else 0, 1),
                ("Ba Lô", 1 if t >= 94.0 else 0, 1),
            ])
            HUD.draw_top_bar(ctx, RIG, day=day, phase=phase, prog=(t % 50) / 50.0,
                             stats=stats, t=t, mission=mission)
        finally:
            HUD.STAT_CFG["doi"] = orig_doi

    # Thanh độ bền Rìu Đá ở S04
    if BOUNDS[3] <= t <= BOUNDS[3] + 5.2:
        dur_p = max(0.0, 1.0 - seg(t, BOUNDS[3], BOUNDS[3] + 4.5))
        HUD.draw_durbar(ctx, 540, 1385, frac=dur_p, alpha=0.9, label="Rìu Đá")

    # Toast nhận món mới
    for t_toast, lbl in [(13.1, "RÌU ĐÁ"), (62.8, "BÃI LỬA NHỎ"), (94.0, "BA LÔ CỎ (+8)")]:
        if t_toast <= t <= t_toast + 2.0:
            a = ease_out(seg(t, t_toast, t_toast + 0.3)) * (1.0 - ease_io(seg(t, t_toast + 1.6, t_toast + 2.0)))
            HUD.draw_toast(ctx, lbl, alpha=a, y=355, slide=ease_out(seg(t, t_toast, t_toast + 0.3)), t=t)

    # Thẻ chuyển Ngày 4 trước S13
    if BOUNDS[11] + 5.0 <= t <= BOUNDS[12]:
        ca = ease_out(seg(t, BOUNDS[11] + 5.0, BOUNDS[11] + 5.6)) * (1.0 - ease_io(seg(t, BOUNDS[12] - 0.3, BOUNDS[12])))
        sc = 0.90 + 0.10 * ease_out(seg(t, BOUNDS[11] + 5.0, BOUNDS[11] + 5.9))
        HUD.draw_next_card(ctx, alpha=ca, day=4, title="NỒI CƠM ĐẦU TIÊN", scale=sc, cy=520)


def render(ctx, t):
    idx, lt, dur = shot_at(t)
    SHOTS[idx](ctx, lt, dur, t)
    K.apply_paper(ctx, 0.22)
    draw_overlays(ctx, t)


def render_frame_png(path, t):
    surf, ctx = K.new_frame("paper")
    render(ctx, t)
    K.save_png(surf, path)

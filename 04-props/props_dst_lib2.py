# -*- coding: utf-8 -*-
"""props_dst_lib2 — Bổ sung 14 đạo cụ, quái, bẫy & boss còn lại (Tập 03 → Tập 50).

Phối hợp cùng props_dst_lib.py & props_dst_bosses.py để phủ kín 100% lộ trình 50 tập:
  stagehand, pig_king, gobbler, killer_bee, tentacle, merm, clockwork_rook,
  alchemy_engine, salt_box, trap_icon (rabbit/tooth), bearger, antlion, klaus, bee_queen.

Chạy trực tiếp để xuất 2 bảng QA vào $TMPDIR/kb_qa/props_dst_lib2_qa{1,2}.png.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07-render"))
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, hatch, blob, glow, PAL
import cairo

TAU = math.tau


def _shadow(ctx, x, y, rx, ry, a=0.22):
    """Bóng tiếp đất mềm RadialGradient chuẩn Tập 01 & 02."""
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, ry / max(1e-3, rx))
    g = cairo.RadialGradient(0, 0, 0, 0, 0, rx)
    g.add_color_stop_rgba(0, 0.09, 0.08, 0.07, a)
    g.add_color_stop_rgba(0.68, 0.09, 0.08, 0.07, a * 0.52)
    g.add_color_stop_rgba(1, 0.09, 0.08, 0.07, 0.0)
    ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU); ctx.set_source(g); ctx.fill(); ctx.restore()


# ---------------------------------------------------------------- 1. BÀN TAY SÂN KHẤU (STAGEHAND)
def stagehand(ctx, x, y, s=1.0, t=0.0, seed=401):
    """Bàn tròn thấp phủ khăn đỏ viền lượn sóng + lọ hoa trắng."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 8, 44, 12, 0.22)
    for lx in (-22, 0, 22):
        brush(ctx, [(lx, -28), (lx * 1.05, 8)], 5.5, "ink", seed=seed + lx, amp=0.6, pass2=False)
    cloth = [(-38, -22), (-42, -52), (42, -52), (38, -22), (24, -14), (10, -24), (-4, -14), (-20, -24)]
    shape(ctx, cloth, K.mix("red_dk", "ink", 0.24), "ink", 3.0, seed=seed + 5, amp=1.0)
    hatch(ctx, [(-38, -50), (0, -18), (-36, -24)], angle=50, spacing=4.4, width=0.9, color="ink", seed=seed + 25, alpha=0.52)
    for fx in (-20, 0, 20):
        brush(ctx, [(fx, -50), (fx * 0.92, -20)], 1.3, "ink", seed=seed + 26 + fx, alpha=0.55, pass2=False)
    top = [(42 * math.cos(a), -52 + 12 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]]
    shape(ctx, top, K.mix("red", "ink", 0.16), "ink", 2.8, seed=seed + 6)
    # bình hoa + 3 bông trắng
    vase = [(-10, -52), (-13, -72), (-6, -80), (6, -80), (13, -72), (10, -52)]
    shape(ctx, vase, "cream", "ink", 2.2, seed=seed + 8)
    hatch(ctx, [(0, -78), (11, -72), (9, -54), (0, -54)], angle=46, spacing=3.9, width=0.9, color="ink", seed=seed + 27, alpha=0.46)
    for fx, fy in ((-9, -90), (0, -98), (9, -90)):
        brush(ctx, [(0, -78), (fx, fy)], 2.2, "sage_dk", seed=seed + 10 + fx, pass2=False)
        blob(ctx, fx, fy, 6.2, "white", seed=seed + 15 + fx)
        blob(ctx, fx, fy, 2.2, "fire_lt", seed=seed + 20 + fx)
    ctx.restore()


# ---------------------------------------------------------------- 2. VUA LỢN (PIG KING)
def pig_king(ctx, x, y, s=1.0, t=0.0, seed=410):
    """Vua Lợn béo ệch ngồi khểnh trên bệ gỗ, vương miện vàng, râu vàng & mắt lim dim."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 14, 80, 22, 0.27)
    # bệ gỗ tròn dày 2 lớp + ván + đinh
    side = [(-88, 4), (-82, 18), (0, 30), (82, 18), (88, 4), (0, 16)]
    shape(ctx, side, K.mix("umber_dk", "ink", 0.22), "ink", 3.2, seed=seed + 1, amp=0.9)
    hatch(ctx, [(-78, 16), (0, 28), (-70, 8)], angle=6, spacing=4.4, width=0.9, color="ink", seed=seed + 2, alpha=0.52)
    dais = [(88 * math.cos(a), 4 + 27 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, dais, K.mix("umber", "umber_dk", 0.28), "ink", 3.2, seed=seed + 3)
    hatch(ctx, [(-84, 6), (0, 30), (80, 12)], angle=4, spacing=4.8, width=1.0, color="ink", seed=seed + 4, alpha=0.48)
    for vx in (-56, -22, 14, 50):
        brush(ctx, [(vx, -18 + abs(vx) * -0.18), (vx + 3, 24 - abs(vx) * 0.14)], 1.6, "ink", seed=seed + 5 + vx, alpha=0.62, pass2=False)
    brush(ctx, [(-74, 0), (-36, -14), (4, -18)], 1.7, "paper_sh", seed=seed + 9, alpha=0.62, pass2=False)
    for rx in (-64, -30, 4, 38, 68):
        blob(ctx, rx, 11 - abs(rx) * 0.1, 2.0, "paper_lt", seed=seed + 10 + rx, alpha=0.7)
    # đống thỏi vàng nhỏ quanh bệ
    for k, (gx, gy, r) in enumerate(((-70, 6, 6.0), (72, 8, 5.4), (-82, 12, 4.2), (60, 16, 4.0))):
        blob(ctx, gx, gy, r, K.mix("umber_lt", "fire_lt", 0.3), seed=seed + 12 + k, points=6)
        outline(ctx, [(gx + (r + 1.4) * math.cos(a), gy + (r * 0.72) * math.sin(a)) for a in [i / 10 * TAU for i in range(10)]], 1.8, "ink", seed=seed + 16 + k, closed=True, double=False)
        blob(ctx, gx - r * 0.3, gy - r * 0.3, r * 0.3, "white", seed=seed + 20 + k, alpha=0.8)
    # thân phệ thở nhẹ
    breath = math.sin(t * 2.4) * 3.0
    skin = K.mix("skin_sh", "red_dk", 0.22)
    skin_dk = K.mix(skin, "red_dk", 0.42)
    body = [(64 * math.cos(a), -38 - breath + 46 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, body, skin, "ink", 3.4, seed=seed + 24, amp=1.1)
    fill_shape(ctx, [(-46, -18 - breath), (0, 6 - breath), (48, -20 - breath), (36, 2 - breath), (0, 12 - breath), (-34, 2 - breath)], skin_dk, seed=seed + 25, amp=0.8, alpha=0.55)
    hatch(ctx, [(-60, -36 - breath), (-2, 4 - breath), (-52, -6 - breath)], angle=42, spacing=4.8, width=1.0, color="ink", seed=seed + 26, alpha=0.48)
    hatch(ctx, [(28, -62 - breath), (58, -30 - breath), (32, -22 - breath)], angle=52, spacing=4.8, width=0.9, color="ink", seed=seed + 27, alpha=0.44)
    brush(ctx, [(-42, -64 - breath), (-10, -80 - breath), (24, -74 - breath)], 2.0, "paper_lt", seed=seed + 28, alpha=0.72, pass2=False)
    blob(ctx, -18, -58 - breath, 15, "white", seed=seed + 29, alpha=0.16, sx=1.5, sy=0.55)
    # 2 tay ngắn ú nu đặt hờ hai bên bụng + móng
    for side in (-1, 1):
        arm = [(side * 46, -44 - breath), (side * 64, -22 - breath), (side * 54, -8 - breath)]
        brush(ctx, arm, 17.0, "ink", seed=seed + 30 + side, amp=0.7, pass2=False)
        brush(ctx, arm, 11.0, skin, seed=seed + 30 + side, amp=0.6, pass2=False)
        for k, dx in enumerate((-4, 2, 7)):
            brush(ctx, [(side * 54 + side * dx, -8 - breath), (side * (56 + dx), -2 - breath)], 2.2, "ink", seed=seed + 32 + side * 3 + k, pass2=False)
    # 2 bàn chân béo có guốc
    for fx in (-28, 26):
        blob(ctx, fx, 4, 13, skin, seed=seed + 36 + fx, sx=1.3, sy=0.65)
        outline(ctx, [(fx + 15 * math.cos(a), 4 + 8 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 2.2, "ink", seed=seed + 38 + fx, closed=True, double=False)
        for k, dx in enumerate((-7, 0, 7)):
            blob(ctx, fx + dx, 8, 2.4, "ink", seed=seed + 40 + fx + k, alpha=0.85)
    # đầu to + tai + má hồng + mõm sáng + mắt lim dim + ngà
    shape(ctx, [(-40, -78 - breath), (-62, -100 - breath), (-30, -104 - breath)], skin, "ink", 2.8, seed=seed + 44, smooth=False)
    shape(ctx, [(40, -78 - breath), (62, -100 - breath), (30, -104 - breath)], skin, "ink", 2.8, seed=seed + 45, smooth=False)
    shape(ctx, [(-40, -84 - breath), (-54, -98 - breath), (-34, -98 - breath)], K.mix("red_dk", "skin_sh", 0.4), "ink", 1.6, seed=seed + 46, smooth=False)
    shape(ctx, [(40, -84 - breath), (54, -98 - breath), (34, -98 - breath)], K.mix("red_dk", "skin_sh", 0.4), "ink", 1.6, seed=seed + 47, smooth=False)
    head = [(44 * math.cos(a), -84 - breath + 34 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, head, K.mix("skin", "red_dk", 0.14), "ink", 3.2, seed=seed + 48, amp=0.9)
    hatch(ctx, [(12, -114 - breath), (42, -86 - breath), (16, -74 - breath)], angle=48, spacing=4.6, width=0.9, color="ink", seed=seed + 49, alpha=0.44)
    brush(ctx, [(-32, -104 - breath), (-8, -114 - breath), (18, -110 - breath)], 1.7, "paper_lt", seed=seed + 50, alpha=0.7, pass2=False)
    for cx in (-26, 26):
        blob(ctx, cx, -78 - breath, 7.0, K.mix("red", "skin", 0.45), seed=seed + 52 + cx, alpha=0.5)
    snout = [(24 * math.cos(a), -76 - breath + 16 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]]
    shape(ctx, snout, K.mix("paper_lt", "skin", 0.5), "ink", 2.6, seed=seed + 54)
    outline(ctx, [(24 * math.cos(a), -76 - breath + 16 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]], 2.4, "ink", seed=seed + 55, closed=True, double=False)
    blob(ctx, -7, -78 - breath, 3.8, "ink", seed=seed + 56)
    blob(ctx, 7, -78 - breath, 3.8, "ink", seed=seed + 57)
    blob(ctx, -8, -79.4 - breath, 1.2, "paper_lt", seed=seed + 58, alpha=0.6)
    for ex in (-20, 20):
        brush(ctx, [(ex - 9, -96 - breath), (ex, -101 - breath), (ex + 9, -96 - breath)], 3.0, "ink", seed=seed + 60 + ex, pass2=False)
        brush(ctx, [(ex - 8, -103 - breath), (ex, -107 - breath), (ex + 8, -103 - breath)], 1.8, "ink", seed=seed + 62 + ex, alpha=0.75, pass2=False)
    # ria vàng + răng nanh nhỏ + nụ cười khểnh
    for side in (-1, 1):
        for k in range(3):
            brush(ctx, [(side * 14, -68 - breath), (side * (26 + k * 5), -64 - breath + k * 4), (side * (34 + k * 6), -58 - breath + k * 8)], 2.4, K.mix("umber_lt", "fire_lt", 0.34), seed=seed + 64 + side * 3 + k, taper_end=0.2, pass2=False)
        shape(ctx, [(side * 12, -64 - breath), (side * 8, -54 - breath), (side * 17, -62 - breath)], "paper_lt", "ink", 1.6, seed=seed + 68 + side, smooth=False)
    brush(ctx, [(-16, -64 - breath), (0, -58 - breath), (16, -64 - breath)], 2.6, "ink", seed=seed + 70, alpha=0.8, pass2=False)
    # vương miện vàng 5 mấu đỉnh đầu + nạm đá
    crown = [(-30, -108 - breath), (-36, -142 - breath), (-16, -124 - breath), (0, -150 - breath), (16, -124 - breath), (36, -142 - breath), (30, -108 - breath)]
    shape(ctx, crown, K.mix("umber_lt", "fire_lt", 0.36), "ink", 2.8, seed=seed + 72, smooth=False)
    fill_shape(ctx, [(2, -146 - breath), (34, -140 - breath), (29, -110 - breath), (4, -110 - breath)], K.mix("umber", "umber_dk", 0.35), seed=seed + 73, alpha=0.48, smooth=False)
    brush(ctx, [(-30, -112 - breath), (-32, -136 - breath), (-20, -126 - breath)], 1.5, "paper_lt", seed=seed + 74, alpha=0.8, pass2=False)
    for k, (rx, ry, rr, cc) in enumerate(((-17, -117 - breath, 3.4, "red_dk"), (0, -122 - breath, 4.0, "paper_lt"), (17, -117 - breath, 3.4, "red_dk"))):
        blob(ctx, rx, ry, rr, cc, seed=seed + 76 + k)
        outline(ctx, [(rx + rr * math.cos(a), ry + rr * math.sin(a)) for a in [i / 8 * TAU for i in range(8)]], 1.3, "ink", seed=seed + 80 + k, closed=True, double=False)
        if cc != "paper_lt":
            blob(ctx, rx - 1.0, ry - 1.0, rr * 0.35, "paper_lt", seed=seed + 84 + k, alpha=0.75)
    ctx.restore()


# ---------------------------------------------------------------- 3. GÀ TÂY RANH (GOBBLER)
def gobbler(ctx, x, y, s=1.0, t=0.0, facing=1, seed=420):
    hop = abs(math.sin(t * 9 + seed)) * -6.0
    ctx.save(); ctx.translate(x, y + hop); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 8 - hop, 28, 9, 0.22)
    for lx in (-8, 8):
        brush(ctx, [(lx, -22), (lx, 8)], 4.0, "fire_dk", seed=seed + lx, pass2=False)
    # đuôi xòe quạt + nan lông woodcut
    tail = [(-10, -40), (-54, -76), (-62, -46), (-50, -18), (-12, -26)]
    shape(ctx, tail, K.mix("umber_dk", "ink", 0.24), "ink", 2.8, seed=seed + 2)
    for tx, ty in ((-46, -64), (-52, -46), (-44, -28)):
        brush(ctx, [(-14, -34), (tx, ty)], 1.3, "paper_sh", seed=seed + abs(ty), alpha=0.35, pass2=False)
    shape(ctx, [(28 * math.cos(a), -38 + 24 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]], K.mix("umber", "umber_dk", 0.30), "ink", 3.0, seed=seed + 5)
    hatch(ctx, [(-24, -40), (0, -16), (-20, -20)], angle=44, spacing=4.2, width=0.9, color="ink", seed=seed + 6, alpha=0.50)
    # cổ + đầu đỏ nhỏ
    brush(ctx, [(14, -52), (24, -84)], 10.0, "ink", seed=seed + 8, pass2=False)
    brush(ctx, [(14, -52), (24, -84)], 5.8, "skin_sh", seed=seed + 8, pass2=False)
    blob(ctx, 26, -88, 12, "red", seed=seed + 10)
    shape(ctx, [(34, -90), (50, -84), (34, -78)], "fire_lt", "ink", 2.0, seed=seed + 12, smooth=False)
    blob(ctx, 28, -90, 2.8, "white", seed=seed + 14)
    blob(ctx, 29, -90, 1.3, "ink", seed=seed + 15)
    ctx.restore()


# ---------------------------------------------------------------- 4. ONG HỘ VỆ (KILLER BEE)
def killer_bee(ctx, x, y, s=1.0, t=0.0, facing=1, seed=430):
    """Ong sát thủ thân sọc đỏ-đen, ngòi nhọn, cánh mờ rung nhanh, bóng đổ mặt đất."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    hov = math.sin(t * 22 + seed) * 7.0
    _shadow(ctx, 0, 28 - hov, 28, 9, 0.20)
    ctx.translate(0, hov)
    # 4 cánh (2 lớn 2 nhỏ) có gân mực
    wf = math.sin(t * 48) * 0.4
    for side in (-1, 1):
        ctx.save(); ctx.translate(-2, -14); ctx.rotate(side * (0.42 + wf))
        shape(ctx, [(0, 0), (-17, -32), (4, -36), (14, -12)], K.mix("cream", "paper_lt", 0.4), "ink", 2.2, seed=seed + 2 + side, fill_alpha=0.7)
        brush(ctx, [(0, -2), (-4, -30)], 1.3, "ink_mist", seed=seed + 4 + side, alpha=0.6, pass2=False)
        brush(ctx, [(4, -10), (2, -28)], 1.0, "ink_mist", seed=seed + 6 + side, alpha=0.5, pass2=False)
        ctx.restore()
        ctx.save(); ctx.translate(2, -6); ctx.rotate(side * (0.22 + wf * 0.7))
        shape(ctx, [(0, 0), (-10, -20), (8, -20), (12, -6)], K.mix("cream", "paper_sh", 0.2), "ink", 1.8, seed=seed + 8 + side, fill_alpha=0.62)
        ctx.restore()
    # ngòi nhọn + bụng sọc đỏ đen
    shape(ctx, [(-30, 0), (-46, 2), (-30, 5)], "ink", "ink", 1.8, seed=seed + 10, smooth=False)
    body = [(30 * math.cos(a), 2 + 21 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, body, K.mix("red", "ink", 0.26), "ink", 3.2, seed=seed + 12, amp=0.8)
    fill_shape(ctx, [(-18, 12), (18, 14), (24, 2), (0, 8)], K.mix("red_dk", "ink", 0.35), seed=seed + 13, amp=0.6, alpha=0.55)
    hatch(ctx, [(-24, 8), (10, 18), (-14, 18)], angle=36, spacing=4.0, width=0.9, color="ink", seed=seed + 14, alpha=0.5)
    for sx in (-14, 2, 16):
        brush(ctx, [(sx + 2, -16), (sx - 2, 20)], 7.0, "ink", seed=seed + 16 + sx, amp=0.4, pass2=False)
    brush(ctx, [(-18, -10), (2, -15), (18, -10)], 1.6, "paper_lt", seed=seed + 20, alpha=0.7, pass2=False)
    # ngực xù + đầu + mắt đỏ + râu + hàm
    blob(ctx, 28, 0, 14, K.mix("umber_dk", "ink", 0.3), seed=seed + 22)
    outline(ctx, [(28 + 14 * math.cos(a), 0 + 13 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]], 2.2, "ink", seed=seed + 23, closed=True, double=False)
    for k in range(4):
        brush(ctx, [(20 + k * 4, -9), (19 + k * 4, 9)], 1.0, "paper_sh", seed=seed + 24 + k, alpha=0.5, pass2=False)
    shape(ctx, [(38 + 10 * math.cos(a), 0 + 10 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], K.mix("umber_dk", "ink", 0.35), "ink", 2.4, seed=seed + 28)
    blob(ctx, 42, -4, 4.6, "red", seed=seed + 30)
    blob(ctx, 43, -4, 2.0, "ink", seed=seed + 31)
    blob(ctx, 41.8, -5.2, 1.0, "white", seed=seed + 32, alpha=0.85)
    for k, dy in enumerate((-2, 3)):
        brush(ctx, [(44, dy), (52, dy * 2 - 8), (58, dy * 2 - 15)], 1.5, "ink", seed=seed + 33 + k, pass2=False)
        blob(ctx, 58, dy * 2 - 16, 1.8, "ink", seed=seed + 35 + k)
        brush(ctx, [(46, dy + 3), (52, dy + 5), (48, dy + 8)], 1.8, "ink", seed=seed + 37 + k, pass2=False)
    # 4 chân nhỏ
    for k, (lx, ly) in enumerate(((-8, 18), (8, 19), (22, 14))):
        brush(ctx, [(lx, ly), (lx + 2, ly + 10), (lx - 3, ly + 14)], 2.2, "ink", seed=seed + 39 + k, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 5. XÚC TU & NGƯỜI CÁ ĐẦM LẦY
def tentacle(ctx, x, y, s=1.0, t=0.0, rise=1.0, seed=440):
    """Xúc tu đầm lầy trồi lên uốn lượn, giác mút trắng, gạch bóng & highlight."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 8, 46, 14, 0.25)
    # bùn đầm lầy quanh gốc + bọt bùn
    mud = [(-38, 8), (-26, 0), (0, -3), (26, 0), (38, 8), (22, 14), (-22, 14)]
    shape(ctx, mud, K.mix("ink_fade", "dusk_dk", 0.42), "ink", 2.8, seed=seed, amp=0.8)
    hatch(ctx, [(4, 2), (36, 8), (20, 13), (-2, 10)], angle=20, spacing=4.2, width=0.9, color="ink", seed=seed + 1, alpha=0.52)
    brush(ctx, [(-30, 2), (-8, 0), (14, 1)], 1.3, "paper_sh", seed=seed + 2, alpha=0.6, pass2=False)
    for k, (bx, by, r) in enumerate(((-28, 11, 3.0), (24, 11, 2.4), (34, 5, 2.0))):
        blob(ctx, bx, by, r, "ink_mist", seed=seed + 3 + k, points=6, alpha=0.8)
        blob(ctx, bx - 0.8, by - 0.8, r * 0.4, "paper_sh", seed=seed + 6 + k, alpha=0.7)
    # thân xúc tu uốn lượn
    rise_c = max(0.15, min(1.0, rise))
    h = 156 * rise_c
    sw1 = math.sin(t * 6.5 + seed) * 18
    sw2 = math.sin(t * 6.5 + seed + 0.9) * 12
    pts = [(0, 4), (sw1 * 0.35 - 4, -h * 0.36), (sw1, -h * 0.68), (sw2 * 0.7 + 10, -h * 0.92), (sw2 * 0.4 + 18, -h)]
    body_c = K.mix("dusk_dk", "red_dk", 0.42)
    body_lt = K.mix(body_c, "paper_sh", 0.36)
    brush(ctx, pts, 33.0, "ink", seed=seed + 10, amp=1.4, taper_start=1.08, taper_end=0.24, pass2=False)
    brush(ctx, pts, 23.5, body_c, seed=seed + 10, amp=1.2, taper_start=1.04, taper_end=0.22, pass2=False)
    brush(ctx, [(p[0] - 6, p[1]) for p in pts[:-1]] + [(pts[-1][0] - 1, pts[-1][1] - 4)], 3.6, body_lt, seed=seed + 11, amp=1.0, alpha=0.68, taper_start=0.6, taper_end=0.3, pass2=False)
    # gạch bóng dọc thân + mụn sần
    hatch(ctx, [(4, -8), (sw1 * 0.35 + 10, -h * 0.36), (sw1 + 10, -h * 0.68), (sw1 * 0.35 - 4, -h * 0.4), (8, -h * 0.16)], angle=58, spacing=4.4, width=1.0, color="ink", seed=seed + 14, alpha=0.5)
    for k in range(5):
        u = 0.16 + k * 0.16
        px = sw1 * u * 1.4 + (k % 2) * 6 - 3
        py = -h * u
        brush(ctx, [(px - 5, py + 3), (px, py - 1), (px + 5, py + 3)], 1.3, "ink", seed=seed + 20 + k, alpha=0.55, pass2=False)
    # 2 hàng giác mút tròn có viền mực
    for k in (0.2, 0.34, 0.48, 0.62, 0.76):
        px = sw1 * k * 1.6 + 9
        py = -h * k
        blob(ctx, px + 5, py, 5.2, "ink", seed=seed + 30 + int(k * 100))
        blob(ctx, px + 5, py, 3.8, K.mix("cream", "paper_sh", 0.25), seed=seed + 32 + int(k * 100))
        blob(ctx, px + 5.6, py - 0.4, 1.8, K.mix("red_dk", "ink", 0.35), seed=seed + 34 + int(k * 100), alpha=0.85)
        blob(ctx, px + 4.2, py - 1.2, 1.0, "white", seed=seed + 36 + int(k * 100), alpha=0.8)
        if k < 0.7:
            blob(ctx, px - 7, py + 5, 4.0, "ink", seed=seed + 40 + int(k * 100), alpha=0.85)
            blob(ctx, px - 7, py + 5, 2.8, K.mix("cream", "paper_sh", 0.35), seed=seed + 42 + int(k * 100))
            blob(ctx, px - 6.4, py + 4.6, 1.3, K.mix("red_dk", "ink", 0.4), seed=seed + 44 + int(k * 100), alpha=0.8)
    # giọt nước bùn rơi + gợn sóng chân
    for k in range(3):
        u = (t * 0.9 + k * 0.34) % 1.0
        blob(ctx, -22 + k * 22, 10 - u * 20, 2.4 * (1 - u * 0.5), K.mix("ink_mist", "paper_sh", 0.35), seed=seed + 50 + k, sy=1.4, alpha=(1 - u) * 0.7)
    outline(ctx, [(-30 * math.cos(a), 12 + 6 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]], 1.6, "ink_mist", seed=seed + 55, alpha=0.55, closed=False, double=False)
    ctx.restore()


def merm(ctx, x, y, s=1.0, t=0.0, facing=1, seed=450):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 10, 36, 12, 0.22)
    c = K.mix("sage_dk", "ink", 0.22)
    for lx in (-12, 12):
        brush(ctx, [(lx, -24), (lx, 8)], 9.5, "ink", seed=seed + lx, pass2=False)
        brush(ctx, [(lx, -24), (lx, 8)], 5.2, c, seed=seed + lx, pass2=False)
    shape(ctx, [(28 * math.cos(a), -46 + 32 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]], c, "ink", 3.2, seed=seed + 4)
    hatch(ctx, [(-26, -48), (0, -18), (-22, -22)], angle=45, spacing=4.4, width=0.9, color="ink", seed=seed + 5, alpha=0.52)
    for sx, sy in ((-8, -56), (4, -40), (-10, -34)):
        brush(ctx, [(sx - 4, sy), (sx + 4, sy + 2)], 1.2, "paper_sh", seed=seed + 20 + sx, alpha=0.35, pass2=False)
    # vây đầu cá có gân + mắt lác to
    fin = [(-18, -76), (-26, -108), (-6, -88), (2, -112), (12, -84)]
    shape(ctx, fin, K.mix("sage", "ink", 0.24), "ink", 2.4, seed=seed + 6, smooth=False)
    brush(ctx, [(-16, -82), (-23, -104)], 1.2, "ink", seed=seed + 22, alpha=0.55, pass2=False)
    brush(ctx, [(-2, -82), (1, -108)], 1.2, "ink", seed=seed + 23, alpha=0.55, pass2=False)
    blob(ctx, 12, -62, 8.5, "white", seed=seed + 10)
    blob(ctx, 15, -62, 3.8, "ink", seed=seed + 11)
    brush(ctx, [(4, -46), (26, -42)], 3.0, "ink", seed=seed + 14, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 6. TÊ GIÁC MÁY (CLOCKWORK ROOK)
def clockwork_rook(ctx, x, y, s=1.0, t=0.0, facing=1, seed=460):
    """Tê giác máy đồng hồ: thân thùng sắt gỉ, tháp cờ vua sau lưng, sừng khoan thép."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 14, 72, 21, 0.27)
    bob = math.sin(t * 8 + seed) * 1.5
    ctx.translate(0, bob)
    shell = K.mix("paper_sh", "ink_fade", 0.34)
    shell_dk = K.mix(shell, "ink", 0.42)
    shell_lt = K.mix("paper_lt", "paper_sh", 0.35)
    brass = K.mix("umber_lt", "fire", 0.34)
    # 4 chân trụ có khớp & đinh tán
    for lx in (-34, -12, 14, 34):
        sw = math.sin(t * 8 + lx) * 3
        leg = [(lx - 8, -26), (lx + 8, -26), (lx + 9 + sw, 10), (lx - 8 + sw, 10)]
        shape(ctx, leg, K.mix("ink_fade", "ink", 0.42), "ink", 2.6, seed=seed + lx, smooth=False)
        hatch(ctx, [(lx - 7, -24), (lx + 2 + sw, 8), (lx - 7 + sw, 8)], angle=86, spacing=3.9, width=0.9, color="ink", seed=seed + 20 + lx, alpha=0.54)
        brush(ctx, [(lx + 2, -22), (lx + 3 + sw, 6)], 1.2, "paper_sh", seed=seed + 30 + lx, alpha=0.65, pass2=False)
        blob(ctx, lx + sw, 10, 8.0, "ink_soft", seed=seed + 32 + lx, sx=1.15, sy=0.5)
        blob(ctx, lx - 4 + sw, -18, 1.8, brass, seed=seed + 34 + lx)
    # thân thùng tròn + bóng dưới + gạch bóng + highlight trên
    body = [(58 * math.cos(a), -58 + 40 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, body, shell, "ink", 3.4, seed=seed + 5, amp=0.7)
    fill_shape(ctx, [(10, -20), (54, -48), (56, -64), (20, -28)], shell_dk, seed=seed + 6, alpha=0.55)
    hatch(ctx, [(-52, -62), (-8, -26), (-44, -28)], angle=42, spacing=4.4, width=1.0, color="ink", seed=seed + 7, alpha=0.54)
    brush(ctx, [(-42, -78), (-14, -94), (18, -92)], 2.2, shell_lt, seed=seed + 8, alpha=0.8, pass2=False)
    blob(ctx, -16, -82, 13, "white", seed=seed + 9, alpha=0.16, sx=1.5, sy=0.55)
    # đai sắt dọc thân + ốp bụng có đinh tán
    brush(ctx, [(-30, -84), (-32, -34)], 2.6, "ink", seed=seed + 10, pass2=False)
    brush(ctx, [(24, -88), (30, -36)], 2.6, "ink", seed=seed + 11, pass2=False)
    plate = [(-18, -30), (18, -30), (14, -18), (-14, -18)]
    shape(ctx, plate, K.mix("ink_fade", "ink", 0.3), "ink", 2.0, seed=seed + 12, smooth=False)
    for k, rx in enumerate((-12, -4, 4, 12)):
        blob(ctx, rx, -24, 1.8, brass, seed=seed + 14 + k)
        blob(ctx, rx - 0.5, -24.5, 0.7, "paper_lt", seed=seed + 18 + k, alpha=0.7)
    # tháp cờ vua sau lưng có lỗ châu mai + cửa sổ tối + gạch
    tower = [(-24, -90), (-24, -118), (-14, -118), (-14, -108), (-5, -108), (-5, -118), (5, -118), (5, -108), (14, -108), (14, -118), (24, -118), (24, -90)]
    shape(ctx, tower, K.mix("ink_fade", "ink", 0.34), "ink", 2.8, seed=seed + 22, smooth=False)
    hatch(ctx, [(2, -116), (23, -116), (23, -92), (2, -92)], angle=82, spacing=4.0, width=0.9, color="ink", seed=seed + 23, alpha=0.52)
    brush(ctx, [(-22, -94), (-22, -116)], 1.5, shell_lt, seed=seed + 24, alpha=0.78, pass2=False)
    shape(ctx, [(-4, -100), (4, -100), (4, -108), (-4, -108)], "night", "ink", 1.8, seed=seed + 25, smooth=False)
    # sừng khoan thép khổng lồ phía trước + vòng xoắn + mũi đồng
    horn_pts = [(44, -66), (82, -76), (116, -62)]
    shape(ctx, [(40, -82), (98, -74), (122, -62), (98, -52), (44, -54)], K.mix("cream", "paper_sh", 0.28), "ink", 3.2, seed=seed + 30, smooth=False)
    hatch(ctx, [(50, -60), (102, -62), (118, -60), (96, -54), (50, -54)], angle=14, spacing=4.4, width=0.9, color="ink", seed=seed + 31, alpha=0.5)
    brush(ctx, [(46, -78), (94, -72)], 1.7, "paper_lt", seed=seed + 32, alpha=0.82, pass2=False)
    for k, sx in enumerate((58, 72, 86, 100)):
        brush(ctx, [(sx, -80 + k * 0.6), (sx + 8, -54 + k * 0.2)], 1.8, "ink", seed=seed + 34 + k, alpha=0.7, pass2=False)
    shape(ctx, [(112, -70), (128, -62), (112, -54)], brass, "ink", 2.2, seed=seed + 38, smooth=False)
    blob(ctx, 118, -66, 2.2, "paper_lt", seed=seed + 39, alpha=0.8)
    # cổ nối + mắt đỏ + bánh răng đồng trên vai
    brush(ctx, [(36, -64), (44, -60)], 12.0, "ink", seed=seed + 40, pass2=False)
    blob(ctx, 38, -72, 5.6, "red", seed=seed + 41)
    outline(ctx, [(6.2 * math.cos(a), -72 + 6.2 * math.sin(a)) for a in [i / 10 * TAU for i in range(10)]], 1.8, "ink", seed=seed + 42, closed=True, double=False)
    glow(ctx, 38, -72, 22, "red", 0.42, additive=True)
    blob(ctx, 36.6, -73.6, 1.8, "white", seed=seed + 43, alpha=0.85)
    gear_c = (0, -54)
    for k in range(8):
        a = k / 8 * TAU + t * 0.8
        blob(ctx, gear_c[0] + math.cos(a) * 10, gear_c[1] + math.sin(a) * 10, 2.6, brass, seed=seed + 44 + k, points=5)
    blob(ctx, gear_c[0], gear_c[1], 8.0, brass, seed=seed + 52)
    outline(ctx, [(8 * math.cos(a), -54 + 8 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 2.0, "ink", seed=seed + 53, closed=True, double=False)
    blob(ctx, gear_c[0], gear_c[1], 2.8, "ink", seed=seed + 54)
    # vết gỉ sét + đinh tán thân
    for k, (rx, ry, rr) in enumerate(((-38, -46, 3.2), (-20, -72, 2.4), (28, -34, 3.0), (44, -46, 2.2))):
        blob(ctx, rx, ry, rr, K.mix("umber_dk", "ink", 0.25), seed=seed + 56 + k, points=6, alpha=0.85)
        blob(ctx, rx - rr * 0.3, ry - rr * 0.3, rr * 0.35, "paper_sh", seed=seed + 60 + k, alpha=0.55)
    ctx.restore()


# ---------------------------------------------------------------- 7. MÁY GIẢ KIM & TỦ MUỐI & BẪY
def alchemy_engine(ctx, x, y, s=1.0, t=0.0, seed=470):
    """Máy Giả Kim vẽ chuẩn chị em với science_machine Tập 02 (dùng chung _gear, woodcut hatch, đinh tán đồng)."""
    import props_ep02 as PE
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    wood = K.mix("umber", "umber_dk", 0.30)
    wood_dk = K.mix("umber_dk", "ink", 0.32)
    iron = K.mix("ink_fade", "ink", 0.42)
    iron_lt = K.mix("paper_sh", "ink_fade", 0.35)
    brass = K.mix("umber_lt", "fire", 0.38)
    brass_dk = K.mix("umber", "fire_dk", 0.36)
    brass_lt = K.mix("paper_dk", "fire_lt", 0.52)
    _shadow(ctx, 2, 4, 82, 18, 0.25)
    # 2 ống piston đồng 2 bên (chuyển động ngược pha!)
    for side in (-1, 1):
        px = side * 50
        pipe = [(px - 10, 6), (px - 10, -108), (px + 10, -108), (px + 10, 6)]
        shape(ctx, pipe, iron, "ink", 2.4, seed=seed + side, smooth=False)
        hatch(ctx, [(px - 9, -106), (px - 1, 4), (px - 9, 4)], angle=86, spacing=3.8, width=0.9, color="ink", seed=seed + 2 + side, alpha=0.58)
        brush(ctx, [(px + 4, -104), (px + 4, 2)], 1.4, iron_lt, seed=seed + 3 + side, alpha=0.75, pass2=False)
        py = -114 + math.sin(t * 5.5 + (0 if side == -1 else math.pi)) * 8
        cap = [(px - 14, py), (px + 14, py), (px + 11, py - 12), (px - 11, py - 12)]
        shape(ctx, cap, brass, "ink", 2.2, seed=seed + 5 + side, smooth=False)
        for by in (-30, -70):
            shape(ctx, [(px - 12, by), (px + 12, by), (px + 12, by + 6), (px - 12, by + 6)], brass_dk, "ink", 1.5, seed=seed + 10 + abs(by) + side, smooth=False)
    # thân thùng gỗ ghép ván + hatch dọc + 2 đai sắt đinh tán
    body = [(-42, 6), (-46, -54), (-40, -110), (40, -110), (46, -54), (42, 6)]
    shape(ctx, body, wood, "ink", 3.0, seed=seed + 12, amp=0.6)
    hatch(ctx, [(-44, -106), (44, -106), (42, 4), (-42, 4)], angle=86, spacing=6.0, width=0.9, color="ink", seed=seed + 13, alpha=0.45)
    for fx in (-26, -13, 0, 13, 26):
        brush(ctx, [(fx, -108), (fx * 1.1, -54), (fx, 4)], 1.4, "ink", seed=seed + 14 + fx, alpha=0.72, pass2=False)
    for yb, hw in ((-96, 42), (-16, 44)):
        band = [(-hw, yb), (hw, yb), (hw, yb + 9), (-hw, yb + 9)]
        shape(ctx, band, iron, "ink", 2.0, seed=seed + abs(yb), smooth=False)
        for k in range(7):
            rx = -hw + 6 + k * (2 * hw - 12) / 6.0
            blob(ctx, rx, yb + 4.5, 1.8, iron_lt, seed=seed + 40 + k)
            blob(ctx, rx + 0.4, yb + 4.9, 0.9, "ink", seed=seed + 50 + k)
    # 2 bánh răng nan ăn khớp (tái sử dụng từ props_ep02._gear!)
    PE._gear(ctx, -10, -56, 20.0, 12, t * 1.1, seed + 60, spokes=4)
    PE._gear(ctx, 20, -40, 12.0, 8, -t * 1.65 + 0.3, seed + 70, spokes=4)
    # mái vòm đồng lớn + bevel highlight + ống khói đỉnh
    dome = [(-56 * math.cos(i / 18 * math.pi), -108 - 60 * math.sin(i / 18 * math.pi)) for i in range(19)]
    shape(ctx, dome, brass_dk, "ink", 3.2, seed=seed + 80)
    fill_shape(ctx, [(2, -165), (28, -155), (48, -118), (6, -110)], brass_lt, seed=seed + 81, alpha=0.52)
    brush(ctx, [(-46, -116), (-32, -144), (-10, -160)], 2.0, "paper_lt", seed=seed + 83, alpha=0.78, pass2=False)
    blob(ctx, -18, -138, 12, "white", seed=seed + 85, alpha=0.16, sx=1.3, sy=0.55)
    hatch(ctx, [(-54, -112), (-8, -164), (-2, -112)], angle=50, spacing=4.2, width=1.1, color="ink", seed=seed + 82, alpha=0.48)
    rim = [(-58, -112), (58, -112), (55, -102), (-55, -102)]
    shape(ctx, rim, iron, "ink", 2.2, seed=seed + 84, smooth=False)
    # lõi ánh sáng nhỏ + ang-ten quả cầu
    glow(ctx, -10, -56, 40, "fire_lt", 0.32, additive=True)
    brush(ctx, [(0, -168), (0, -206)], 4.2, "ink", seed=seed + 88, pass2=False)
    blob(ctx, 0, -212, 9.0, brass_lt, seed=seed + 90)
    outline(ctx, [(9 * math.cos(a), -212 + 9 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 2.0, "ink", seed=seed + 91, closed=True, double=False)
    ctx.restore()


def salt_box(ctx, x, y, s=1.0, seed=480):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 8, 52, 14, 0.22)
    box = [(-42, 6), (-44, -64), (44, -64), (42, 6)]
    shape(ctx, box, K.mix("cream", "paper_sh", 0.30), "ink", 3.2, seed=seed)
    hatch(ctx, [(16, -62), (42, -62), (40, 4), (16, 4)], angle=46, spacing=4.2, width=1.0, color="ink", seed=seed + 2, alpha=0.52)
    for vx in (-22, 0, 22):
        brush(ctx, [(vx, -62), (vx, 4)], 1.2, "ink_fade", seed=seed + 30 + vx, alpha=0.52, pass2=False)
    for rx, ry in ((-36, -56), (36, -56), (-36, -2), (36, -2)):
        blob(ctx, rx, ry, 1.8, "ink", seed=seed + 40 + rx + ry, alpha=0.75)
    lid = [(-48, -62), (-40, -78), (40, -78), (48, -62)]
    shape(ctx, lid, K.mix("umber", "umber_dk", 0.32), "ink", 3.0, seed=seed + 1)
    brush(ctx, [(-40, -75), (36, -75)], 1.4, "paper_lt", seed=seed + 3, alpha=0.52, pass2=False)
    for ox, oy in ((-18, -32), (10, -22), (0, -46)):
        blob(ctx, ox, oy, 7.0, "white", seed=seed + 10 + ox, alpha=0.85)
    ctx.restore()


def trap_icon(ctx, x, y, s=1.0, kind="tooth", sprung=False, seed=490):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 6, 40, 11, 0.20)
    if kind == "rabbit":
        dome = [(-38 * math.cos(i / 14 * math.pi), 4 - 44 * math.sin(i / 14 * math.pi)) for i in range(15)]
        shape(ctx, dome, K.mix("umber_lt", "umber_dk", 0.28), "ink", 3.0, seed=seed, fill_alpha=0.68)
        hatch(ctx, [(-34, -2), (0, -40), (34, -2)], angle=28, spacing=6.0, width=0.9, color="ink", seed=seed + 2, alpha=0.45)
        for ox in (-20, 0, 20):
            brush(ctx, [(ox, -36 + abs(ox) * 0.4), (ox, 4)], 2.2, "umber_dk", seed=seed + ox, pass2=False)
    else:
        jaw = [(-34, 4), (-26, -12), (26, -12), (34, 4), (0, 12)]
        shape(ctx, jaw, K.mix("umber_dk", "ink", 0.26), "ink", 3.0, seed=seed)
        hatch(ctx, [(0, -10), (32, 2), (0, 10)], angle=45, spacing=4.2, width=0.9, color="ink", seed=seed + 3, alpha=0.52)
        teeth = [(-22, -4), (-8, -8), (8, -8), (22, -4)] if not sprung else [(-16, -2), (16, -2)]
        for tx, ty in teeth:
            shape(ctx, [(tx - 6, ty + 6), (tx, ty - 26 if not sprung else ty - 10), (tx + 6, ty + 6)], "white", "ink", 2.2, seed=seed + tx, smooth=False)
            brush(ctx, [(tx - 2.5, ty + 3), (tx, ty - 16 if not sprung else ty - 5)], 1.1, "paper_sh", seed=seed + 30 + tx, alpha=0.8, pass2=False)
        for rx in (-24, 24):
            blob(ctx, rx, 2, 1.8, "paper_sh", seed=seed + 15 + rx)
    ctx.restore()


# ---------------------------------------------------------------- 8. 4 BOSS ĐẠI CẢNH (BEARGER, ANTLION, KLAUS, BEE QUEEN)
def bearger(ctx, x, y, s=1.0, t=0.0, facing=1, seed=500):
    """Gấu Lửng khổng lồ lông xù kem nâu, mõm đen, 2 tay vuốt giơ cao."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 14, 92, 25, 0.29)
    fur = K.mix("paper_dk", "umber_lt", 0.32)
    fur_dk = K.mix(fur, "umber_dk", 0.52)
    fur_lt = K.mix("cream", "paper_dk", 0.35)
    # 2 chân to có bàn chân & móng
    for lx in (-34, 34):
        leg = [(lx - 17, -46), (lx + 17, -46), (lx + 16, 10), (lx - 16, 10)]
        shape(ctx, leg, K.mix("umber_dk", "ink", 0.32), "ink", 3.6, seed=seed + lx, amp=0.8)
        hatch(ctx, [(lx - 14, -42), (lx + 2, 8), (lx - 14, 8)], angle=84, spacing=4.4, width=1.0, color="ink", seed=seed + 40 + lx, alpha=0.58)
        fill_shape(ctx, [(lx - 14, -42), (lx - 4, -44), (lx - 2, 8), (lx - 14, 8)], fur_dk, seed=seed + 46 + lx, alpha=0.6)
        brush(ctx, [(lx + 6, -36), (lx + 8, 4)], 1.6, "paper_sh", seed=seed + 41 + lx, alpha=0.5, pass2=False)
        blob(ctx, lx, 11, 15, "ink_soft", seed=seed + 42 + lx, sx=1.2, sy=0.55)
        for k in (-9, 0, 9):
            brush(ctx, [(lx + k, 10), (lx + k * 1.1, 18)], 3.2, "ink", seed=seed + 44 + lx + k, taper_end=0.2, pass2=False)
    # tai tròn nhỏ
    for ex in (-38, 38):
        blob(ctx, ex, -178, 14, fur_dk, seed=seed + 50 + ex)
        outline(ctx, [(ex + 14 * math.cos(a), -178 + 14 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 2.8, "ink", seed=seed + 52 + ex, closed=True, double=False)
        blob(ctx, ex, -177, 7.5, K.mix("umber_dk", "ink", 0.3), seed=seed + 54 + ex)
    # 2 cánh tay khổng lồ giơ cao + vuốt đen
    wave = math.sin(t * 3 + seed) * 5
    for side in (-1, 1):
        arm = [(side * 46, -128), (side * 84, -170 + wave * side), (side * 74, -220 + wave)]
        brush(ctx, arm, 28.0, "ink", seed=seed + 5 + side, amp=0.9, pass2=False)
        brush(ctx, arm, 19.5, fur_dk if side > 0 else fur, seed=seed + 5 + side, amp=0.8, pass2=False)
        brush(ctx, [(side * 44, -132), (side * 60, -158), (side * 64, -186)], 2.0, "ink", seed=seed + 6 + side, alpha=0.5, pass2=False)
        brush(ctx, [(side * 54, -136), (side * 76, -166), (side * 72, -196)], 2.2, fur_lt, seed=seed + 7 + side, alpha=0.7, pass2=False)
        for cl in (-11, 0, 11):
            claw = [(side * 74 + cl, -216 + wave), (side * 74 + cl * 1.7, -244 + wave)]
            brush(ctx, claw, 6.4, "ink", seed=seed + 10 + cl + side * 20, taper_end=0.1, pass2=False)
            brush(ctx, claw, 2.0, "paper_sh", seed=seed + 12 + cl + side * 20, alpha=0.55, taper_end=0.1, pass2=False)
    # thân xù to + lông gờ vai
    body = [(76 * math.cos(a) * (1.0 + 0.07 * math.sin(a * 11)), -106 + 78 * math.sin(a)) for a in [i / 24 * TAU for i in range(24)]]
    shape(ctx, body, fur, "ink", 3.8, seed=seed + 20, amp=1.5)
    fill_shape(ctx, [(-44, -76), (0, -28), (46, -78), (34, -40), (0, -24), (-34, -40)], fur_dk, seed=seed + 21, amp=0.9, alpha=0.6)
    hatch(ctx, [(-66, -112), (-12, -40), (-54, -52)], angle=48, spacing=4.6, width=1.1, color="ink", seed=seed + 22, alpha=0.5)
    hatch(ctx, [(30, -156), (64, -104), (34, -92)], angle=52, spacing=4.8, width=0.9, color="ink", seed=seed + 23, alpha=0.42)
    fill_shape(ctx, [(-30, -106), (-8, -84), (18, -86), (34, -104), (22, -142), (-14, -144)], K.mix("cream", "paper_dk", 0.25), seed=seed + 27, amp=1.0, alpha=0.5)
    hatch(ctx, [(20, -150), (62, -108), (58, -64), (32, -78)], angle=52, spacing=4.6, width=1.0, color="ink", seed=seed + 19, alpha=0.46)
    brush(ctx, [(-38, -150), (-4, -170), (32, -152)], 2.6, fur_lt, seed=seed + 24, alpha=0.82, pass2=False)
    blob(ctx, -12, -142, 22, "white", seed=seed + 25, alpha=0.16, sx=1.5, sy=0.55)
    for k, (fx, fy) in enumerate(((-34, -96), (26, -92), (-24, -66), (22, -62), (-6, -50), (-46, -120), (42, -120), (10, -146))):
        brush(ctx, [(fx, fy), (fx - 7, fy + 15)], 2.0, "ink", seed=seed + 60 + k, alpha=0.48, pass2=False)
        brush(ctx, [(fx + 1.6, fy + 1), (fx - 3.8, fy + 12)], 1.1, fur_lt, seed=seed + 70 + k, alpha=0.6, pass2=False)
    for k, (sx, sy) in enumerate(((-56, -150), (-38, -166), (38, -166), (56, -150))):
        shape(ctx, [(sx - 6, sy), (sx, sy - 14), (sx + 6, sy + 2)], fur_dk, "ink", 2.2, seed=seed + 80 + k, smooth=False)
    # mảng mặt tối quanh mắt + mõm kem + mũi đen + miệng răng
    for sx in (-22, 22):
        blob(ctx, sx, -146, 16, K.mix("umber_dk", "ink", 0.42), seed=seed + 26 + sx, sx=0.88, sy=1.35, alpha=0.92)
        blob(ctx, sx, -150, 4.4, "white", seed=seed + 28 + sx)
        blob(ctx, sx + (1 if sx > 0 else -1), -150, 2.0, "ink", seed=seed + 29 + sx)
        brush(ctx, [(sx - 10, -160), (sx + 8, -156)], 2.8, "ink", seed=seed + 30 + sx, pass2=False)
    blob(ctx, 0, -112, 19, fur_lt, seed=seed + 31, sx=1.15, sy=0.85)
    outline(ctx, [(21 * math.cos(a), -112 + 16 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]], 2.2, "ink", seed=seed + 32, closed=True, double=False)
    blob(ctx, 0, -122, 7.5, "ink", seed=seed + 33, sx=1.2, sy=0.8)
    blob(ctx, -2.4, -124.4, 2.0, "paper_sh", seed=seed + 34, alpha=0.65)
    brush(ctx, [(-10, -104), (0, -98), (10, -104)], 2.4, "ink", seed=seed + 35, pass2=False)
    for k, tx in enumerate((-6, 0, 6)):
        shape(ctx, [(tx - 3, -102), (tx, -93), (tx + 3, -102)], "white", "ink", 1.4, seed=seed + 36 + k, smooth=False)
    ctx.restore()


def antlion(ctx, x, y, s=1.0, t=0.0, seed=510):
    """Kiến Sư Tử cát: hố cát, 4 tháp lâu đài cát sau lưng, đầu sư tử nanh lớn mắt đen."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 14, 92, 24, 0.26)
    # miệng hố cát & gờ cát bên dưới
    pit = [(-112, 10), (-84, -8), (-40, -16), (0, -18), (44, -14), (88, -4), (112, 10), (76, 24), (20, 30), (-40, 28), (-88, 22)]
    shape(ctx, pit, K.mix("paper_dk", "umber_lt", 0.30), "ink", 3.2, seed=seed, amp=1.2)
    fill_shape(ctx, [(-10, -14), (44, -12), (86, -2), (72, 12), (10, 10)], K.mix("umber", "umber_dk", 0.3), seed=seed + 1, alpha=0.5)
    hatch(ctx, [(20, -12), (104, 8), (70, 22), (16, 18)], angle=14, spacing=4.8, width=1.0, color="ink", seed=seed + 2, alpha=0.46)
    for k, (gx, gy) in enumerate(((-92, 14), (-62, 22), (-30, 26), (34, 26), (66, 20), (94, 12))):
        blob(ctx, gx, gy, 2.6, K.mix("umber_dk", "ink", 0.2), seed=seed + 4 + k, points=5, alpha=0.75)
    # 4 tháp lâu đài cát sau lưng (2 trái 2 phải) có lỗ châu mai & gạch
    sand_c = K.mix("paper_dk", "umber_lt", 0.36)
    sand_dk = K.mix("umber", "umber_dk", 0.3)
    for ox, hh in ((-98, 60), (-64, 96), (62, 96), (98, 60)):
        tower = [(ox - 17, 6), (ox - 15, -hh), (ox + 15, -hh), (ox + 17, 6)]
        shape(ctx, tower, sand_c, "ink", 2.8, seed=seed + 10 + ox, smooth=False)
        fill_shape(ctx, [(ox + 2, -hh), (ox + 14, -hh), (ox + 16, 4), (ox + 2, 4)], sand_dk, seed=seed + 11 + ox, alpha=0.55)
        hatch(ctx, [(ox + 1, -hh + 2), (ox + 14, -hh + 2), (ox + 16, 4), (ox + 2, 4)], angle=50, spacing=4.4, width=0.9, color="ink", seed=seed + 12 + ox, alpha=0.5)
        brush(ctx, [(ox - 13, -hh + 10), (ox - 13, -8)], 1.4, "paper_lt", seed=seed + 13 + ox, alpha=0.66, pass2=False)
        for by in (-22, -44, -66):
            if by > -hh + 6:
                brush(ctx, [(ox - 14, by), (ox + 14, by + 1)], 1.2, K.mix("umber_dk", "ink", 0.2), seed=seed + 14 + ox + abs(by), alpha=0.55, pass2=False)
        blob(ctx, ox, -hh * 0.45, 7.0, "ink", seed=seed + 18 + ox, sx=0.8, sy=1.2)
        outline(ctx, [(ox + 8 * math.cos(a), -hh * 0.45 + 9 * math.sin(a)) for a in [i / 10 * TAU for i in range(10)]], 1.8, "ink", seed=seed + 19 + ox, closed=True, double=False)
        shape(ctx, [(ox - 17, -hh), (ox - 11, -hh - 13), (ox - 3, -hh), (ox + 6, -hh - 13), (ox + 17, -hh)], K.mix("paper_dk", "umber_dk", 0.36), "ink", 2.2, seed=seed + 22 + ox, smooth=False)
        brush(ctx, [(ox, -hh - 8), (ox, -hh - 26)], 1.8, "umber_dk", seed=seed + 24 + ox, pass2=False)
        shape(ctx, [(ox, -hh - 26), (ox + 14, -hh - 22), (ox, -hh - 17)], K.mix("red_dk", "red", 0.3), "ink", 1.2, seed=seed + 26 + ox, smooth=False)
    # bờm sư tử cát xù (vòng cung lượn sóng) phía sau đầu
    mane = []
    for i in range(22):
        a = i / 22 * TAU
        rr = 62 + 7 * math.sin(i * 2.4)
        mane.append((math.cos(a) * rr * 1.08, -54 + math.sin(a) * rr * 0.88))
    shape(ctx, mane, K.mix("umber_lt", "paper_dk", 0.4), "ink", 3.4, seed=seed + 28, amp=1.4)
    hatch(ctx, [(-64, -60), (-14, -2), (-58, -10)], angle=46, spacing=4.6, width=1.0, color="ink", seed=seed + 29, alpha=0.48)
    for k in range(8):
        a = 2.3 + k * 0.36
        brush(ctx, [(math.cos(a) * 46, -54 + math.sin(a) * 42), (math.cos(a) * 66, -54 + math.sin(a) * 60)], 1.8, "umber_dk", seed=seed + 30 + k, alpha=0.62, pass2=False)
    # đầu sư tử cát lớn
    head = [(50 * math.cos(a), -56 + 44 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, head, K.mix("umber_lt", "umber_dk", 0.22), "ink", 3.6, seed=seed + 34, amp=1.2)
    fill_shape(ctx, [(4, -98), (42, -86), (48, -56), (20, -40), (8, -66)], K.mix("umber", "umber_dk", 0.35), seed=seed + 35, alpha=0.5)
    hatch(ctx, [(-44, -64), (-2, -18), (-38, -24)], angle=44, spacing=4.6, width=1.0, color="ink", seed=seed + 36, alpha=0.5)
    brush(ctx, [(-26, -86), (0, -95), (26, -86)], 1.8, "paper_lt", seed=seed + 37, alpha=0.72, pass2=False)
    blob(ctx, -6, -74, 16, "white", seed=seed + 38, alpha=0.13, sx=1.4, sy=0.55)
    # mũi + miệng + răng nanh + pincer
    shape(ctx, [(0, -72), (14, -60), (0, -50), (-14, -60)], K.mix("umber_dk", "ink", 0.28), "ink", 2.2, seed=seed + 40, smooth=False)
    brush(ctx, [(-14, -44), (0, -38), (14, -44)], 2.6, "ink", seed=seed + 41, pass2=False)
    for k, tx in enumerate((-8, 0, 8)):
        shape(ctx, [(tx - 3, -42), (tx, -32), (tx + 3, -42)], "paper_lt", "ink", 1.4, seed=seed + 42 + k, smooth=False)
    for side in (-1, 1):
        # mắt đen to + đốm sáng
        blob(ctx, side * 20, -64, 8.5, "ink", seed=seed + 44 + side * 7)
        blob(ctx, side * 21, -65.5, 3.4, "white", seed=seed + 46 + side * 7, alpha=0.9)
        blob(ctx, side * 18.4, -62, 1.6, "fire_dk", seed=seed + 48 + side * 7, alpha=0.75)
        # lông mày cát giận
        brush(ctx, [(side * 8, -78), (side * 26, -74), (side * 34, -68)], 3.2, "ink", seed=seed + 50 + side, pass2=False)
        # râu dài 2 bên
        for k in range(2):
            brush(ctx, [(side * 16, -50), (side * 36, -44 + k * 8), (side * 52, -40 + k * 14)], 1.6, "ink", seed=seed + 52 + side * 2 + k, alpha=0.8, pass2=False)
        # càng lớn 2 bên hình lưỡi liềm
        pincer = [(side * 28, -26), (side * 56, -14), (side * 72, 8), (side * 56, 2), (side * 40, -8), (side * 22, -8)]
        shape(ctx, pincer, K.mix("cream", "paper_sh", 0.22), "ink", 2.8, seed=seed + 56 + side, smooth=False)
        hatch(ctx, [(side * 34, -14), (side * 66, 4), (side * 40, 0)], angle=50 if side > 0 else -50, spacing=4.2, width=0.9, color="ink", seed=seed + 58 + side, alpha=0.48)
        brush(ctx, [(side * 32, -22), (side * 56, -10)], 1.3, "paper_lt", seed=seed + 60 + side, alpha=0.75, pass2=False)
    # cát bụi bay lên (animation)
    for k in range(4):
        u = (t * 0.5 + k * 0.25) % 1.0
        blob(ctx, -36 + k * 26 + math.sin(t * 2 + k) * 8, 10 - u * 34, 5 + u * 7, K.mix("paper_dk", "umber_lt", 0.3), seed=seed + 62 + k, points=7, alpha=(1 - u) * 0.45)
    ctx.restore()


def klaus(ctx, x, y, s=1.0, t=0.0, facing=1, phase2=True, seed=520):
    """Quái Vác Túi Klaus + túi vải trắng sau lưng + miệng bụng P2!"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 12, 82, 22, 0.28)
    # túi vải trắng khổng lồ sau vai + nếp dây buộc + gạch bóng
    sack = [(-86, -68), (-78, -142), (-22, -138), (-14, -68), (-48, -46)]
    shape(ctx, sack, "cream", "ink", 3.4, seed=seed, amp=1.4)
    hatch(ctx, [(-82, -136), (-50, -52), (-80, -70)], angle=46, spacing=4.8, width=0.9, color="ink", seed=seed + 4, alpha=0.40)
    brush(ctx, [(-70, -104), (-28, -104)], 2.4, "ink", seed=seed + 2, pass2=False)
    for lx in (-20, 20):
        brush(ctx, [(lx, -34), (lx, 10)], 14.0, "ink", seed=seed + lx, pass2=False)
    body = [(52 * math.cos(a), -74 + 54 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, body, K.mix("red_dk", "ink", 0.22), "ink", 3.4, seed=seed + 10, amp=1.2)
    hatch(ctx, [(-46, -78), (-10, -32), (-40, -36)], angle=45, spacing=4.6, width=1.1, color="ink", seed=seed + 11, alpha=0.52)
    # miệng bụng P2 + răng trắng
    if phase2:
        shape(ctx, [(-22, -56), (34, -56), (26, -32), (-14, -32)], "night", "ink", 2.8, seed=seed + 15)
        for tx in (-12, 2, 16):
            shape(ctx, [(tx - 4, -56), (tx, -42), (tx + 4, -56)], "white", "ink", 1.2, seed=seed + 18 + tx, smooth=False)
    # dây xích + cổ áo lông trắng ôm vai (thấp hơn mắt!) + mắt giận rực nằm trên
    brush(ctx, [(-38, -70), (38, -62)], 6.5, "ink_mist", seed=seed + 19, pass2=False)
    for side in (-1, 1):
        brush(ctx, [(16 + side * 14, -124), (16 + side * 34, -162)], 13.0, "ink", seed=seed + 20 + side, taper_end=0.2, pass2=False)
        brush(ctx, [(16 + side * 14, -124), (16 + side * 34, -162)], 7.2, "paper_sh", seed=seed + 20 + side, taper_end=0.2, pass2=False)
    collar = [(-38, -80), (-14, -92), (24, -88), (46, -76), (22, -66), (-18, -68)]
    shape(ctx, collar, "paper_lt", "ink", 2.6, seed=seed + 28)
    blob(ctx, 14, -108, 7.2, "white", seed=seed + 25)
    blob(ctx, 16, -108, 2.8, "ink", seed=seed + 26)
    blob(ctx, 30, -106, 5.5, "white", seed=seed + 29)
    blob(ctx, 31, -106, 2.2, "ink", seed=seed + 30)
    brush(ctx, [(6, -118), (20, -113)], 2.8, "ink", seed=seed + 31, pass2=False)
    brush(ctx, [(36, -116), (24, -111)], 2.6, "ink", seed=seed + 32, pass2=False)
    ctx.restore()


def bee_queen(ctx, x, y, s=1.0, t=0.0, seed=530):
    """Tổ mật nhiều tầng có lỗ tổ + Ong Chúa khổng lồ vương miện vàng bay phía trên."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 14, 82, 23, 0.27)
    honey_c = K.mix("umber_lt", "fire_lt", 0.26)
    honey_dk = K.mix("umber", "umber_dk", 0.38)
    honey_lt = K.mix("cream", "fire_lt", 0.30)
    # tổ 3 tầng vành rơm (dưới rộng, trên nhỏ)
    tiers = ((4, 58, 22), (-30, 50, 20), (-60, 38, 18), (-84, 24, 15))
    for k, (ty, hw, hh) in enumerate(tiers):
        ring = [(-hw, ty), (-hw * 0.86, ty - hh), (0, ty - hh - 6), (hw * 0.86, ty - hh), (hw, ty), (hw * 0.55, ty + 8), (-hw * 0.55, ty + 8)]
        shape(ctx, ring, honey_c if k % 2 == 0 else K.mix("umber_lt", "umber", 0.35), "ink", 3.2, seed=seed + k * 3, amp=1.0)
        fill_shape(ctx, [(hw * 0.2, ty - hh), (hw * 0.86, ty - hh + 2), (hw - 2, ty), (hw * 0.55, ty + 7), (hw * 0.2, ty + 4)], honey_dk, seed=seed + k * 3 + 1, amp=0.6, alpha=0.55)
        hatch(ctx, [(hw * 0.1, ty - hh + 2), (hw - 4, ty - 2), (hw * 0.5, ty + 4)], angle=48, spacing=4.4, width=1.0, color="ink", seed=seed + k * 3 + 2, alpha=0.5)
        brush(ctx, [(-hw * 0.8, ty - hh * 0.5), (-hw * 0.4, ty - hh), (0, ty - hh - 4)], 1.6, honey_lt, seed=seed + 20 + k, alpha=0.75, pass2=False)
        for j in range(4):
            ux = -hw * 0.7 + j * hw * 0.46
            if abs(ux) < hw * 0.8:
                brush(ctx, [(ux, ty - hh * 0.65), (ux + 4, ty - hh * 0.2), (ux, ty + 2)], 1.1, honey_dk, seed=seed + 24 + k * 4 + j, alpha=0.6, pass2=False)
    # lỗ tổ tối + vành tổ ong + mật chảy
    arch = [(-18, 10), (-16, -8), (-7, -18), (7, -18), (16, -8), (18, 10)]
    shape(ctx, arch, "night", "ink", 2.8, seed=seed + 30, amp=0.6)
    hatch(ctx, [(-12, 6), (12, -4), (10, 8)], angle=58, spacing=4.0, width=0.9, color="ink_fade", seed=seed + 31, alpha=0.5)
    for k, (hx, hy) in enumerate(((-24, -10), (-10, -22), (10, -22), (24, -10))):
        blob(ctx, hx, hy, 4.0, honey_lt, seed=seed + 32 + k, points=6)
        blob(ctx, hx, hy, 2.0, honey_dk, seed=seed + 36 + k, points=6, alpha=0.75)
    drip = [(2, 8), (8, 8), (9, 20), (6, 28), (3, 20)]
    shape(ctx, drip, K.mix("fire", "umber_lt", 0.32), "ink", 1.8, seed=seed + 38, amp=0.4)
    blob(ctx, 5.2, 22, 1.5, honey_lt, seed=seed + 39, alpha=0.8)
    outline(ctx, [(54 * math.cos(a), -36 + 24 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]], 1.8, "ink_mist", seed=seed + 40, alpha=0.5, closed=True, double=False)
    # Ong Chúa khổng lồ bay trên đỉnh
    hov = math.sin(t * 8 + seed) * 6
    ctx.save(); ctx.translate(0, -134 + hov)
    for side in (-1, 1):
        flap = math.sin(t * 30 + side) * 5
        wing = [(side * 6, -8), (side * 22, -34 - flap), (side * 46, -40 - flap * 0.5), (side * 54, -14), (side * 30, -2)]
        shape(ctx, wing, K.mix("cream", "paper_lt", 0.4), "ink", 2.4, seed=seed + 42 + side, fill_alpha=0.72)
        brush(ctx, [(side * 8, -8), (side * 32, -24)], 1.3, "ink_mist", seed=seed + 44 + side, alpha=0.62, pass2=False)
        brush(ctx, [(side * 24, -12), (side * 44, -26)], 1.1, "ink_mist", seed=seed + 46 + side, alpha=0.5, pass2=False)
    # bụng ong chúa to sọc + ngòi
    shape(ctx, [(-54, 6), (-38, 8), (-30, 3), (-38, -2)], "ink", "ink", 1.8, seed=seed + 48, smooth=False)
    abdomen = [(34 * math.cos(a), 8 + 26 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, abdomen, K.mix("fire_lt", "umber_lt", 0.35), "ink", 3.2, seed=seed + 50, amp=0.9)
    fill_shape(ctx, [(6, 26), (30, 16), (30, -14), (10, -20), (16, 2)], honey_dk, seed=seed + 51, alpha=0.55)
    hatch(ctx, [(-14, 22), (24, 24), (10, 8), (-10, 8)], angle=34, spacing=4.2, width=0.9, color="ink", seed=seed + 52, alpha=0.46)
    for sx in (-16, 2, 20):
        band = [(sx, -18), (sx + 7, -16), (sx + 9, 24), (sx + 1, 24)]
        shape(ctx, band, "ink_soft", "ink", 1.6, seed=seed + 54 + sx, smooth=False, fill_alpha=0.85)
    brush(ctx, [(-22, -12), (-6, -20), (14, -18)], 1.6, honey_lt, seed=seed + 58, alpha=0.78, pass2=False)
    blob(ctx, -8, -10, 10, "white", seed=seed + 59, alpha=0.16, sx=1.5, sy=0.6)
    # ngực lông xù + đầu + mắt + râu + hàm
    blob(ctx, 34, 2, 17, K.mix("umber_dk", "ink", 0.25), seed=seed + 60)
    outline(ctx, [(34 + 17 * math.cos(a), 2 + 16 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]], 2.4, "ink", seed=seed + 61, closed=True, double=False)
    for k in range(5):
        brush(ctx, [(24 + k * 4, -10), (22 + k * 4, 12)], 1.1, "paper_sh", seed=seed + 62 + k, alpha=0.45, pass2=False)
    head = [(50 + 14 * math.cos(a), 0 + 14 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]]
    shape(ctx, head, K.mix("umber_dk", "ink", 0.3), "ink", 2.6, seed=seed + 64)
    for ey in (-6, 7):
        blob(ctx, 54, ey, 4.6, "white", seed=seed + 66 + ey)
        blob(ctx, 55.4, ey, 2.0, "ink", seed=seed + 68 + ey)
        blob(ctx, 54.2, ey - 1.2, 0.9, "white", seed=seed + 70 + ey, alpha=0.9)
    for k, ey in enumerate((-3, 3)):
        brush(ctx, [(58, ey), (66, ey * 2.4 - 10), (72, ey * 2.8 - 18)], 1.6, "ink", seed=seed + 72 + k, pass2=False)
        blob(ctx, 72, ey * 2.8 - 19, 2.0, "ink", seed=seed + 74 + k)
    brush(ctx, [(58, 10), (52, 16), (58, 16)], 1.8, "ink", seed=seed + 76, pass2=False)
    # 4 chân nhỏ buông
    for k, (lx, ly) in enumerate(((-8, 24), (10, 24), (30, 20), (44, 14))):
        brush(ctx, [(lx, ly), (lx + 2, ly + 12), (lx - 3, ly + 17)], 2.4, "ink", seed=seed + 78 + k, pass2=False)
    # vương miện vàng trên đầu ong chúa
    crown = [(42, -14), (38, -34), (48, -24), (54, -38), (60, -24), (68, -32), (64, -12)]
    shape(ctx, crown, K.mix("umber_lt", "fire_lt", 0.32), "ink", 2.2, seed=seed + 82, smooth=False)
    brush(ctx, [(44, -16), (54, -22), (64, -14)], 1.3, "paper_lt", seed=seed + 83, alpha=0.8, pass2=False)
    blob(ctx, 54, -20, 2.4, "red_dk", seed=seed + 84)
    blob(ctx, 54.4, -20.6, 0.9, "paper_lt", seed=seed + 85, alpha=0.8)
    ctx.restore()
    # 2 ong thợ nhỏ bay quanh + giọt mật
    for k in range(2):
        ang = t * 2.8 + k * math.pi + 0.6
        bx = math.cos(ang) * 82; by = -70 + math.sin(ang * 1.6) * 26
        blob(ctx, bx - 1.5, by - 6, 4.0, "paper_lt", seed=seed + 90 + k, alpha=0.65, sx=0.75, sy=1.2)
        blob(ctx, bx, by, 5.2, K.mix("fire_lt", "umber_lt", 0.3), seed=seed + 92 + k, sx=1.3, sy=0.9)
        brush(ctx, [(bx - 2, by - 1), (bx - 2, by + 2)], 1.5, "ink", seed=seed + 94 + k, alpha=0.8, pass2=False)
        brush(ctx, [(bx + 2, by - 1), (bx + 2, by + 2)], 1.5, "ink", seed=seed + 96 + k, alpha=0.8, pass2=False)
    ctx.restore()


if __name__ == "__main__":
    import tempfile
    out_dir = os.path.join(tempfile.gettempdir(), "kb_qa")
    os.makedirs(out_dir, exist_ok=True)
    s1, c1 = K.new_frame("paper")
    cells1 = [
        ("stagehand", lambda c, x, y: stagehand(c, x, y, 1.45, 0.4)),
        ("pig_king", lambda c, x, y: pig_king(c, x, y, 1.35, 0.4)),
        ("gobbler", lambda c, x, y: gobbler(c, x, y, 1.45, 0.4)),
        ("killer_bee", lambda c, x, y: killer_bee(c, x, y - 40, 1.9, 0.4)),
        ("tentacle", lambda c, x, y: tentacle(c, x, y + 10, 1.15, 0.4)),
        ("merm", lambda c, x, y: merm(c, x, y, 1.45, 0.4)),
        ("clockwork_rook", lambda c, x, y: clockwork_rook(c, x, y, 1.25, 0.4)),
        ("alchemy_engine", lambda c, x, y: alchemy_engine(c, x, y + 10, 1.05, 0.4)),
        ("salt + traps", lambda c, x, y: (salt_box(c, x - 75, y, 0.95), trap_icon(c, x + 20, y + 5, 0.95, "rabbit"), trap_icon(c, x + 95, y + 5, 0.95, "tooth"))),
    ]
    for i, (lbl, fn) in enumerate(cells1):
        cx = 180 + (i % 3) * 360; cy = 440 + (i // 3) * 580
        fn(c1, cx, cy)
        K.draw_text(c1, lbl, cx, cy + 72, K.FONT_SANS, 25, "ink", "cm")
    K.apply_paper(c1, 0.32)
    K.save_png(s1, os.path.join(out_dir, "props_dst_lib2_qa1.png"))

    s2, c2 = K.new_frame("paper")
    cells2 = [
        ("bearger", lambda c, x, y: bearger(c, x, y + 120, 1.2, 0.4)),
        ("antlion", lambda c, x, y: antlion(c, x, y + 90, 1.25, 0.4)),
        ("klaus (P2)", lambda c, x, y: klaus(c, x, y + 100, 1.2, 0.4, 1, True)),
        ("bee_queen", lambda c, x, y: bee_queen(c, x, y + 110, 1.2, 0.4)),
    ]
    for i, (lbl, fn) in enumerate(cells2):
        cx = 270 + (i % 2) * 540; cy = 540 + (i // 2) * 860
        fn(c2, cx, cy)
        K.draw_text(c2, lbl, cx, cy + 190, K.FONT_SANS, 34, "ink", "cm")
    K.apply_paper(c2, 0.32)
    K.save_png(s2, os.path.join(out_dir, "props_dst_lib2_qa2.png"))
    print("Saved lib2 QA sheets to", out_dir)

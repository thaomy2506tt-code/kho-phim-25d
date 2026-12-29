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
    hatch(ctx, [(0, -78), (11, -72), (9, -54), (0, -54)], angle=46, spacing=3.8, width=0.8, color="ink", seed=seed + 27, alpha=0.40)
    for fx, fy in ((-9, -90), (0, -98), (9, -90)):
        brush(ctx, [(0, -78), (fx, fy)], 2.2, "sage_dk", seed=seed + 10 + fx, pass2=False)
        blob(ctx, fx, fy, 6.2, "white", seed=seed + 15 + fx)
        blob(ctx, fx, fy, 2.2, "fire_lt", seed=seed + 20 + fx)
    ctx.restore()


# ---------------------------------------------------------------- 2. VUA LỢN (PIG KING)
def pig_king(ctx, x, y, s=1.0, t=0.0, seed=410):
    """Vua lợn béo ệch nằm khểnh trên bệ gỗ tròn + vương miện vàng."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # bệ gỗ tròn dưới đất woodcut
    dais = [(88 * math.cos(a), 4 + 28 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, dais, K.mix("umber", "umber_dk", 0.30), "ink", 3.2, seed=seed)
    hatch(ctx, [(-84, 6), (0, 30), (80, 12)], angle=4, spacing=4.8, width=0.9, color="ink", seed=seed + 2, alpha=0.46)
    for vx in (-52, -18, 18, 52):
        brush(ctx, [(vx, -16), (vx, 22)], 1.6, "ink", seed=seed + vx, alpha=0.62, pass2=False)
    # thân tròn phệ thở nhẹ + hatch bụng dưới
    breath = math.sin(t * 2.4) * 3.0
    body = [(62 * math.cos(a), -36 - breath + 44 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, body, K.mix("skin_sh", "red_dk", 0.24), "ink", 3.4, seed=seed + 5, amp=1.1)
    hatch(ctx, [(-58, -32 - breath), (-2, 6 - breath), (-50, -6 - breath)], angle=42, spacing=4.8, width=1.0, color="ink", seed=seed + 6, alpha=0.44)
    brush(ctx, [(-38, -62 - breath), (-6, -78 - breath), (26, -72 - breath)], 1.4, "paper_lt", seed=seed + 7, alpha=0.48, pass2=False)
    # mặt + mõm sáng hơn có viền mực + cười khểnh + vương miện vàng
    snout = [(24 * math.cos(a), -44 - breath + 16 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]]
    shape(ctx, snout, K.mix("paper_lt", "skin", 0.52), "ink", 2.4, seed=seed + 8)
    blob(ctx, -7, -45 - breath, 3.6, "ink", seed=seed + 9)
    blob(ctx, 7, -45 - breath, 3.6, "ink", seed=seed + 10)
    brush(ctx, [(-16, -24 - breath), (0, -18 - breath), (18, -24 - breath)], 2.4, "ink", seed=seed + 14, alpha=0.72, pass2=False)
    # mắt nhắm hiền rõ nét + chân mày rủ
    for ex in (-22, 22):
        brush(ctx, [(ex - 8, -62 - breath), (ex + 8, -62 - breath)], 3.2, "ink", seed=seed + 15 + ex, pass2=False)
    crown = [(-26, -78 - breath), (-30, -108 - breath), (-12, -92 - breath), (0, -114 - breath), (12, -92 - breath), (30, -108 - breath), (26, -78 - breath)]
    shape(ctx, crown, K.mix("umber_lt", "fire_lt", 0.42), "ink", 2.8, seed=seed + 20, smooth=False)
    for rx in (-14, 0, 14):
        blob(ctx, rx, -86 - breath, 2.6, "red_dk" if rx == 0 else "paper_lt", seed=seed + 25 + rx)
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
    hov = math.sin(t * 22 + seed) * 7.0
    ctx.save(); ctx.translate(x, y + hov); ctx.scale(s * facing, s)
    wf = math.sin(t * 48) * 0.4
    for side in (-1, 1):
        ctx.save(); ctx.translate(-4, -18); ctx.rotate(side * (0.45 + wf))
        shape(ctx, [(0, 0), (-14, -26), (8, -28), (12, -8)], "white", "ink", 2.0, seed=seed + side, fill_alpha=0.68)
        brush(ctx, [(0, -2), (-2, -24)], 1.2, "ink_soft", seed=seed + 4 + side, alpha=0.55, pass2=False)
        ctx.restore()
    # thân ong sọc đỏ đen woodcut + hatch + ngòi nhọn
    shape(ctx, [(28 * math.cos(a), 18 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]], K.mix("red", "ink", 0.22), "ink", 3.0, seed=seed + 5)
    hatch(ctx, [(-24, 4), (24, 4), (16, 16), (-16, 16)], angle=36, spacing=4.0, width=0.9, color="ink", seed=seed + 7, alpha=0.45)
    brush(ctx, [(-16, -12), (2, -16), (16, -11)], 1.3, "paper_lt", seed=seed + 8, alpha=0.50, pass2=False)
    for sx in (-12, 0, 12):
        brush(ctx, [(sx, -16), (sx, 16)], 6.5, "ink", seed=seed + 10 + sx, amp=0.4, pass2=False)
    shape(ctx, [(-26, -4), (-44, 0), (-26, 4)], "ink", "ink", 1.8, seed=seed + 15, smooth=False)
    blob(ctx, 18, -4, 4.5, "fire_lt", seed=seed + 18)
    ctx.restore()


# ---------------------------------------------------------------- 5. XÚC TU & NGƯỜI CÁ ĐẦM LẦY
def tentacle(ctx, x, y, s=1.0, t=0.0, rise=1.0, seed=440):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    blob(ctx, 0, 4, 34, "dusk_dk", seed=seed, sx=1.3, sy=0.38, alpha=0.65)
    h = 152 * max(0.15, rise)
    sw = math.sin(t * 6.5 + seed) * 18
    pts = [(0, 6), (sw * 0.4 - 6, -h * 0.4), (sw, -h * 0.78), (sw * 0.7 + 16, -h)]
    brush(ctx, pts, 30.0, "ink", seed=seed + 2, amp=1.4, taper_start=1.1, taper_end=0.22, pass2=False)
    brush(ctx, pts, 21.0, K.mix("dusk_dk", "red_dk", 0.34), seed=seed + 2, amp=1.2, taper_start=1.1, taper_end=0.22, pass2=False)
    # gạch bóng dọc + gai trắng dọc thân
    for k in (0.18, 0.36, 0.56, 0.74):
        px = sw * k; py = -h * k
        brush(ctx, [(px - 8, py + 4), (px + 2, py - 4)], 1.1, "ink", seed=seed + 30 + int(k * 100), alpha=0.55, pass2=False)
    for k in (0.28, 0.52, 0.74):
        px = sw * k; py = -h * k
        shape(ctx, [(px + 8, py - 4), (px + 24, py - 10), (px + 8, py + 6)], "cream", "ink", 1.6, seed=seed + int(k * 100), smooth=False)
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
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 12, 68, 20, 0.26)
    c = K.mix("paper_sh", "ink_fade", 0.34)
    for lx in (-32, -12, 14, 32):
        leg = [(lx - 7, -28), (lx + 7, -28), (lx + 8, 10), (lx - 8, 10)]
        shape(ctx, leg, K.mix("ink_fade", "ink", 0.45), "ink", 2.4, seed=seed + lx)
        hatch(ctx, [(lx - 6, -26), (lx + 1, 8), (lx - 6, 8)], angle=86, spacing=3.8, width=0.8, color="ink", seed=seed + 20 + lx, alpha=0.52)
        blob(ctx, lx, -20, 1.8, "paper_sh", seed=seed + 30 + lx)
    body = [(56 * math.cos(a), -58 + 38 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, body, c, "ink", 3.2, seed=seed + 5, amp=0.7)
    hatch(ctx, [(-50, -60), (-6, -26), (-42, -28)], angle=42, spacing=4.4, width=1.0, color="ink", seed=seed + 6, alpha=0.52)
    # tháp cờ vua trên lưng + sừng mũi thép + huy hiệu đồng
    shape(ctx, [(-22, -92), (-22, -106), (-12, -106), (-12, -98), (-4, -98), (-4, -106), (6, -106), (6, -98), (14, -98), (14, -106), (22, -106), (22, -92)], K.mix("ink_fade", "ink", 0.36), "ink", 2.4, seed=seed + 7, smooth=False)
    shape(ctx, [(44, -68), (104, -76), (50, -48)], K.mix("cream", "paper_sh", 0.35), "ink", 2.8, seed=seed + 8, smooth=False)
    brush(ctx, [(-26, -58), (24, -58)], 4.5, K.mix("ink_fade", "ink", 0.45), seed=seed + 10, pass2=False)
    blob(ctx, 0, -58, 12, K.mix("umber", "fire_dk", 0.32), seed=seed + 12)
    outline(ctx, [(12 * math.cos(a), -58 + 12 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 2.0, "ink", seed=seed + 13, closed=True, double=False)
    blob(ctx, 40, -72, 6.2, "red", seed=seed + 15)
    glow(ctx, 40, -72, 24, "red", 0.45, additive=True)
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
        for rx in (-24, 24):
            blob(ctx, rx, 2, 1.8, "paper_sh", seed=seed + 15 + rx)
    ctx.restore()


# ---------------------------------------------------------------- 8. 4 BOSS ĐẠI CẢNH (BEARGER, ANTLION, KLAUS, BEE QUEEN)
def bearger(ctx, x, y, s=1.0, t=0.0, facing=1, seed=500):
    """Gấu Lửng Thu 2: thân gấu kem xù đồ sộ + 2 tay vuốt đen giơ cao!"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 14, 88, 24, 0.28)
    for lx in (-34, 34):
        leg = [(lx - 15, -46), (lx + 15, -46), (lx + 14, 12), (lx - 14, 12)]
        shape(ctx, leg, K.mix("umber_dk", "ink", 0.25), "ink", 3.2, seed=seed + lx)
        hatch(ctx, [(lx - 13, -44), (lx, 10), (lx - 12, 10)], angle=84, spacing=4.4, width=0.9, color="ink", seed=seed + 40 + lx, alpha=0.55)
        blob(ctx, lx, 10, 14, "ink_soft", seed=seed + 42 + lx, sx=1.15, sy=0.55)
    # tai gấu tròn nhỏ trên đỉnh đầu
    for ex in (-36, 36):
        blob(ctx, ex, -174, 13, K.mix("umber_dk", "ink", 0.22), seed=seed + 50 + ex)
        outline(ctx, [(ex + 13 * math.cos(a), -174 + 13 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 2.6, "ink", seed=seed + 52 + ex, closed=True, double=False)
    # 2 cánh tay giơ cao + vuốt đen dài
    for side in (-1, 1):
        brush(ctx, [(side * 46, -126), (side * 86, -172), (side * 76, -220)], 26.0, "ink", seed=seed + 5 + side, pass2=False)
        brush(ctx, [(side * 46, -126), (side * 86, -172), (side * 76, -220)], 18.0, "cream", seed=seed + 5 + side, pass2=False)
        for cl in (-10, 0, 10):
            brush(ctx, [(side * 76 + cl, -218), (side * 76 + cl * 1.6, -242)], 5.0, "ink", seed=seed + 10 + cl, taper_end=0.1, pass2=False)
    body = [(74 * math.cos(a) * (1.0 + 0.08 * math.sin(a * 11)), -108 + 76 * math.sin(a)) for a in [i / 24 * TAU for i in range(24)]]
    shape(ctx, body, K.mix("paper_dk", "umber_lt", 0.25), "ink", 3.6, seed=seed + 20, amp=1.4)
    hatch(ctx, [(-64, -110), (-12, -40), (-54, -54)], angle=48, spacing=4.6, width=1.1, color="ink", seed=seed + 21, alpha=0.45)
    for fx, fy in ((-30, -90), (24, -84), (-22, -62), (18, -58)):
        brush(ctx, [(fx, fy), (fx - 8, fy + 14)], 1.6, "ink", seed=seed + fx + fy, alpha=0.42, pass2=False)
    # sọc nâu mặt lửng + mõm + mắt
    for sx in (-20, 20):
        blob(ctx, sx, -148, 12, "ink_soft", seed=seed + 25 + sx, sx=0.85, sy=1.35)
        blob(ctx, sx, -150, 3.6, "white", seed=seed + 28 + sx)
    blob(ctx, 0, -128, 16, "cream", seed=seed + 30, sx=1.2, sy=0.85)
    blob(ctx, 0, -132, 6.0, "ink", seed=seed + 31)
    ctx.restore()


def antlion(ctx, x, y, s=1.0, t=0.0, seed=510):
    """Kiến Sư Tử nhô giữa hố cát + vòng lâu đài cát sau lưng!"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # lâu đài cát xếp cung tròn 2 bên woodcut để KHÔNG bị đầu che khuất
    sand_c = K.mix("paper_dk", "umber_lt", 0.34)
    for ox, hh in ((-96, 56), (-64, 86), (64, 86), (96, 56)):
        tower = [(ox - 16, 4), (ox - 14, -hh), (ox + 14, -hh), (ox + 16, 4)]
        shape(ctx, tower, sand_c, "ink", 2.8, seed=seed + ox, smooth=False)
        hatch(ctx, [(ox, -hh + 2), (ox + 13, -hh + 2), (ox + 14, 2), (ox, 2)], angle=50, spacing=4.4, width=0.9, color="ink", seed=seed + 10 + ox, alpha=0.48)
        for by in (-22, -44, -66):
            if by > -hh + 6:
                brush(ctx, [(ox - 12, by), (ox + 12, by)], 1.1, "umber_dk", seed=seed + 12 + ox + abs(by), alpha=0.48, pass2=False)
        blob(ctx, ox, -hh * 0.45, 6.0, "umber_dk", seed=seed + 20 + ox)
        shape(ctx, [(ox - 16, -hh), (ox - 10, -hh - 12), (ox - 2, -hh), (ox + 8, -hh - 12), (ox + 16, -hh)], K.mix("paper_dk", "umber_dk", 0.36), "ink", 2.2, seed=seed + 22 + ox, smooth=False)
    # đầu sư tử cát khổng lồ woodcut
    head = [(52 * math.cos(a), -52 + 44 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, head, K.mix("umber_lt", "umber_dk", 0.25), "ink", 3.6, seed=seed + 30, amp=1.4)
    hatch(ctx, [(-48, -54), (0, -10), (-42, -16)], angle=44, spacing=4.6, width=1.0, color="ink", seed=seed + 31, alpha=0.48)
    brush(ctx, [(-24, -84), (4, -92), (28, -82)], 1.5, "paper_lt", seed=seed + 32, alpha=0.52, pass2=False)
    for side in (-1, 1):
        shape(ctx, [(side * 22, -26), (side * 56, 8), (side * 12, -4)], K.mix("cream", "paper_sh", 0.22), "ink", 2.8, seed=seed + 35 + side, smooth=False)
        brush(ctx, [(side * 10, -76), (side * 30, -68)], 3.0, "ink", seed=seed + 44 + side, pass2=False)
        blob(ctx, side * 20, -64, 7.5, "ink", seed=seed + 40 + side)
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
    """Ổ mật vàng khổng lồ nhiều tầng + Ong Chúa đội vương miện!"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    blob(ctx, 0, 12, 86, "fire_lt", seed=seed, sx=1.2, sy=0.35, alpha=0.55)
    hc = K.mix("fire_lt", "umber", 0.48)
    mound = [(72 * math.cos(a), -36 + 56 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, mound, hc, "ink", 3.2, seed=seed + 2, amp=1.2)
    hatch(ctx, [(-60, -40), (-8, 12), (-54, 4)], angle=38, spacing=4.8, width=1.0, color="ink", seed=seed + 3, alpha=0.45)
    for ry in (-68, -46, -24, -4):
        brush(ctx, [(-56, ry), (0, ry + 8), (56, ry - 2)], 2.4, K.mix("umber_dk", "ink", 0.25), seed=seed + abs(ry), alpha=0.72, pass2=False)
    # Ong Chúa bay trên đỉnh (cánh có gân + mắt + vương miện sắc nét)
    hov = math.sin(t * 14) * 6
    ctx.save(); ctx.translate(0, -118 + hov)
    for side in (-1, 1):
        shape(ctx, [(0, -8), (side * 44, -36), (side * 52, -4), (side * 12, 4)], "white", "ink", 2.4, seed=seed + 20 + side, fill_alpha=0.72)
        brush(ctx, [(side * 8, -8), (side * 40, -24)], 1.2, "ink_soft", seed=seed + 23 + side, alpha=0.55, pass2=False)
    shape(ctx, [(34 * math.cos(a), 26 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]], K.mix("fire_lt", "umber_lt", 0.30), "ink", 3.4, seed=seed + 25)
    for sx in (-12, 4, 18):
        brush(ctx, [(sx, -22), (sx, 22)], 6.5, "ink", seed=seed + 30 + sx, pass2=False)
    blob(ctx, -22, -4, 4.2, "white", seed=seed + 32)
    blob(ctx, -24, -4, 2.0, "ink", seed=seed + 33)
    shape(ctx, [(-16, -22), (-18, -46), (-6, -34), (0, -50), (6, -34), (18, -46), (16, -22)], "fire", "ink", 2.4, seed=seed + 35, smooth=False)
    ctx.restore()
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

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
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, ry / max(1e-3, rx))
    ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU)
    ctx.set_source_rgba(*K.col("ink", a)); ctx.fill(); ctx.restore()


# ---------------------------------------------------------------- 1. BÀN TAY SÂN KHẤU (STAGEHAND)
def stagehand(ctx, x, y, s=1.0, t=0.0, seed=401):
    """Bàn tròn thấp phủ khăn đỏ viền lượn sóng + lọ hoa trắng."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 8, 44, 12, 0.22)
    for lx in (-22, 0, 22):
        brush(ctx, [(lx, -28), (lx * 1.05, 8)], 5.5, "ink", seed=seed + lx, amp=0.6, pass2=False)
    cloth = [(-38, -22), (-42, -52), (42, -52), (38, -22), (24, -14), (10, -24), (-4, -14), (-20, -24)]
    shape(ctx, cloth, "red_dk", "ink", 3.0, seed=seed + 5, amp=1.0)
    top = [(42 * math.cos(a), -52 + 12 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]]
    shape(ctx, top, "red", "ink", 2.8, seed=seed + 6)
    # bình hoa + 3 bông trắng
    shape(ctx, [(-10, -52), (-13, -72), (-6, -80), (6, -80), (13, -72), (10, -52)], "cream", "ink", 2.2, seed=seed + 8)
    for fx, fy in ((-9, -90), (0, -98), (9, -90)):
        brush(ctx, [(0, -78), (fx, fy)], 2.2, "sage_dk", seed=seed + 10 + fx, pass2=False)
        blob(ctx, fx, fy, 6.2, "white", seed=seed + 15 + fx)
        blob(ctx, fx, fy, 2.2, "fire_lt", seed=seed + 20 + fx)
    ctx.restore()


# ---------------------------------------------------------------- 2. VUA LỢN (PIG KING)
def pig_king(ctx, x, y, s=1.0, t=0.0, seed=410):
    """Vua lợn béo ệch nằm khểnh trên bệ gỗ tròn + vương miện vàng."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # bệ gỗ tròn dưới đất
    dais = [(88 * math.cos(a), 4 + 28 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, dais, "umber", "ink", 3.4, seed=seed)
    for vx in (-52, -18, 18, 52):
        brush(ctx, [(vx, -16), (vx, 22)], 1.8, "umber_dk", seed=seed + vx, alpha=0.5, pass2=False)
    # thân tròn phệ thở nhẹ
    breath = math.sin(t * 2.4) * 3.0
    body = [(62 * math.cos(a), -36 - breath + 44 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, body, K.mix("skin", "red", 0.24), "ink", 3.6, seed=seed + 5, amp=1.1)
    # mặt + mõm + vương miện vàng
    blob(ctx, 0, -56 - breath, 22, K.mix("skin", "red", 0.30), seed=seed + 8, sx=1.25, sy=0.82)
    blob(ctx, -7, -56 - breath, 3.6, "ink_soft", seed=seed + 9)
    blob(ctx, 7, -56 - breath, 3.6, "ink_soft", seed=seed + 10)
    # mắt nhắm hiền
    for ex in (-22, 22):
        brush(ctx, [(ex - 7, -72 - breath), (ex + 7, -72 - breath)], 3.2, "ink", seed=seed + 15 + ex, pass2=False)
    crown = [(-26, -78 - breath), (-30, -108 - breath), (-12, -92 - breath), (0, -114 - breath), (12, -92 - breath), (30, -108 - breath), (26, -78 - breath)]
    shape(ctx, crown, "fire_lt", "ink", 2.8, seed=seed + 20, smooth=False)
    ctx.restore()


# ---------------------------------------------------------------- 3. GÀ TÂY RANH (GOBBLER)
def gobbler(ctx, x, y, s=1.0, t=0.0, facing=1, seed=420):
    hop = abs(math.sin(t * 9 + seed)) * -6.0
    ctx.save(); ctx.translate(x, y + hop); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 8 - hop, 28, 9, 0.22)
    for lx in (-8, 8):
        brush(ctx, [(lx, -22), (lx, 8)], 4.0, "fire_dk", seed=seed + lx, pass2=False)
    # đuôi xòe quạt
    tail = [(-10, -40), (-54, -76), (-62, -46), (-50, -18), (-12, -26)]
    shape(ctx, tail, "umber_dk", "ink", 2.8, seed=seed + 2)
    shape(ctx, [(28 * math.cos(a), -38 + 24 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]], "umber", "ink", 3.0, seed=seed + 5)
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
        ctx.restore()
    # thân ong sọc đỏ đen + ngòi nhọn
    shape(ctx, [(28 * math.cos(a), 18 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]], "red", "ink", 3.0, seed=seed + 5)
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
    brush(ctx, pts, 21.0, K.mix("dusk", "red", 0.36), seed=seed + 2, amp=1.2, taper_start=1.1, taper_end=0.22, pass2=False)
    # gai trắng dọc thân
    for k in (0.28, 0.52, 0.74):
        px = sw * k; py = -h * k
        shape(ctx, [(px + 8, py - 4), (px + 24, py - 10), (px + 8, py + 6)], "cream", "ink", 1.6, seed=seed + int(k * 100), smooth=False)
    ctx.restore()


def merm(ctx, x, y, s=1.0, t=0.0, facing=1, seed=450):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 10, 36, 12, 0.22)
    c = K.mix("sage_dk", "dusk", 0.38)
    for lx in (-12, 12):
        brush(ctx, [(lx, -24), (lx, 8)], 9.5, "ink", seed=seed + lx, pass2=False)
        brush(ctx, [(lx, -24), (lx, 8)], 5.2, c, seed=seed + lx, pass2=False)
    shape(ctx, [(28 * math.cos(a), -46 + 32 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]], c, "ink", 3.2, seed=seed + 4)
    # vây đầu cá + mắt lác to
    fin = [(-18, -76), (-26, -108), (-6, -88), (2, -112), (12, -84)]
    shape(ctx, fin, "sage", "ink", 2.4, seed=seed + 6, smooth=False)
    blob(ctx, 12, -62, 8.5, "white", seed=seed + 10)
    blob(ctx, 15, -62, 3.8, "ink", seed=seed + 11)
    brush(ctx, [(4, -46), (26, -42)], 3.0, "ink", seed=seed + 14, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 6. TÊ GIÁC MÁY (CLOCKWORK ROOK)
def clockwork_rook(ctx, x, y, s=1.0, t=0.0, facing=1, seed=460):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 12, 68, 20, 0.26)
    c = K.mix("paper_sh", "dusk", 0.24)
    for lx in (-32, -12, 14, 32):
        shape(ctx, [(lx - 7, -28), (lx + 7, -28), (lx + 6, 10), (lx - 6, 10)], "ink_soft", "ink", 2.6, seed=seed + lx)
    body = [(56 * math.cos(a), -58 + 38 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, body, c, "ink", 3.8, seed=seed + 5, amp=0.9)
    # sừng mũi thép dài + giáp chữ thập + mắt đỏ sáng
    shape(ctx, [(44, -68), (104, -76), (50, -48)], "cream", "ink", 3.2, seed=seed + 8, smooth=False)
    brush(ctx, [(-24, -58), (24, -58)], 4.0, "ink_soft", seed=seed + 10, pass2=False)
    blob(ctx, 0, -58, 11, "umber_dk", seed=seed + 12)
    blob(ctx, 40, -72, 6.2, "red", seed=seed + 15)
    glow(ctx, 40, -72, 24, "red", 0.45, additive=True)
    ctx.restore()


# ---------------------------------------------------------------- 7. MÁY GIẢ KIM & TỦ MUỐI & BẪY
def alchemy_engine(ctx, x, y, s=1.0, t=0.0, seed=470):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 12, 74, 22, 0.26)
    # 2 ống piston bên hông
    for side in (-1, 1):
        px = side * 52
        shape(ctx, [(px - 10, 6), (px - 10, -104), (px + 10, -104), (px + 10, 6)], "paper_sh", "ink", 3.0, seed=seed + side)
        blob(ctx, px, -110 + math.sin(t * 6 + side) * 6, 12, "umber_lt", seed=seed + 4 + side)
    # thân trụ + mái vòm đồng
    shape(ctx, [(-44, 6), (-42, -108), (42, -108), (44, 6)], "umber_dk", "ink", 3.6, seed=seed + 10)
    dome = [(-56 * math.cos(i / 18 * math.pi), -106 - 58 * math.sin(i / 18 * math.pi)) for i in range(19)]
    shape(ctx, dome, "umber_lt", "ink", 3.8, seed=seed + 12)
    # bánh răng quay + lõi sáng tròn
    ctx.save(); ctx.translate(0, -60); ctx.rotate(t * 1.4)
    for k in range(8):
        a = k / 8 * TAU
        brush(ctx, [(math.cos(a) * 18, math.sin(a) * 18), (math.cos(a) * 28, math.sin(a) * 28)], 5.5, "cream", seed=seed + 20 + k, pass2=False)
    ctx.restore()
    blob(ctx, 0, -60, 16, "fire_lt", seed=seed + 30)
    glow(ctx, 0, -60, 42, "fire_lt", 0.35, additive=True)
    brush(ctx, [(0, -162), (0, -198)], 4.5, "ink", seed=seed + 35, pass2=False)
    blob(ctx, 0, -204, 8.5, "cream", seed=seed + 36)
    ctx.restore()


def salt_box(ctx, x, y, s=1.0, seed=480):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 8, 52, 14, 0.22)
    shape(ctx, [(-42, 6), (-44, -64), (44, -64), (42, 6)], "cream", "ink", 3.4, seed=seed)
    shape(ctx, [(-48, -62), (-40, -78), (40, -78), (48, -62)], "umber", "ink", 3.0, seed=seed + 1)
    for ox, oy in ((-18, -32), (10, -22), (0, -46)):
        blob(ctx, ox, oy, 7.0, "white", seed=seed + 10 + ox, alpha=0.85)
    ctx.restore()


def trap_icon(ctx, x, y, s=1.0, kind="tooth", sprung=False, seed=490):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 6, 40, 11, 0.20)
    if kind == "rabbit":
        dome = [(-38 * math.cos(i / 14 * math.pi), 4 - 44 * math.sin(i / 14 * math.pi)) for i in range(15)]
        shape(ctx, dome, "umber_lt", "ink", 3.0, seed=seed, fill_alpha=0.55)
        for ox in (-20, 0, 20):
            brush(ctx, [(ox, -36 + abs(ox) * 0.4), (ox, 4)], 2.2, "umber_dk", seed=seed + ox, pass2=False)
    else:
        shape(ctx, [(-34, 4), (-26, -12), (26, -12), (34, 4), (0, 12)], "umber_dk", "ink", 3.0, seed=seed)
        teeth = [(-22, -4), (-8, -8), (8, -8), (22, -4)] if not sprung else [(-16, -2), (16, -2)]
        for tx, ty in teeth:
            shape(ctx, [(tx - 6, ty + 6), (tx, ty - 26 if not sprung else ty - 10), (tx + 6, ty + 6)], "white", "ink", 2.2, seed=seed + tx, smooth=False)
    ctx.restore()


# ---------------------------------------------------------------- 8. 4 BOSS ĐẠI CẢNH (BEARGER, ANTLION, KLAUS, BEE QUEEN)
def bearger(ctx, x, y, s=1.0, t=0.0, facing=1, seed=500):
    """Gấu Lửng Thu 2: thân gấu kem xù đồ sộ + 2 tay vuốt đen giơ cao!"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 14, 88, 24, 0.28)
    for lx in (-34, 34):
        shape(ctx, [(lx - 14, -42), (lx + 14, -42), (lx + 12, 12), (lx - 12, 12)], "umber_dk", "ink", 3.2, seed=seed + lx)
    # 2 cánh tay giơ cao + vuốt đen dài
    for side in (-1, 1):
        brush(ctx, [(side * 46, -126), (side * 86, -172), (side * 76, -220)], 26.0, "ink", seed=seed + 5 + side, pass2=False)
        brush(ctx, [(side * 46, -126), (side * 86, -172), (side * 76, -220)], 18.0, "cream", seed=seed + 5 + side, pass2=False)
        for cl in (-10, 0, 10):
            brush(ctx, [(side * 76 + cl, -218), (side * 76 + cl * 1.6, -242)], 5.0, "ink", seed=seed + 10 + cl, taper_end=0.1, pass2=False)
    body = [(74 * math.cos(a) * (1.0 + 0.08 * math.sin(a * 11)), -108 + 76 * math.sin(a)) for a in [i / 24 * TAU for i in range(24)]]
    shape(ctx, body, "paper_dk", "ink", 4.0, seed=seed + 20, amp=1.8)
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
    # lâu đài cát xếp cung tròn 2 bên để KHÔNG bị đầu che khuất
    for ox, hh in ((-96, 56), (-64, 86), (64, 86), (96, 56)):
        tower = [(ox - 16, 4), (ox - 14, -hh), (ox + 14, -hh), (ox + 16, 4)]
        shape(ctx, tower, K.mix("paper_dk", "umber_lt", 0.35), "ink", 2.8, seed=seed + ox, smooth=False)
        blob(ctx, ox, -hh * 0.45, 6.0, "umber_dk", seed=seed + 20 + ox)
        shape(ctx, [(ox - 16, -hh), (ox - 10, -hh - 12), (ox - 2, -hh), (ox + 8, -hh - 12), (ox + 16, -hh)], K.mix("paper_dk", "umber_lt", 0.42), "ink", 2.2, seed=seed + 22 + ox, smooth=False)
    # đầu sư tử cát khổng lồ
    head = [(52 * math.cos(a), -52 + 44 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, head, "umber_lt", "ink", 3.8, seed=seed + 30, amp=1.6)
    for side in (-1, 1):
        shape(ctx, [(side * 22, -26), (side * 56, 8), (side * 12, -4)], "cream", "ink", 2.8, seed=seed + 35 + side, smooth=False)
        blob(ctx, side * 20, -64, 7.5, "ink", seed=seed + 40 + side)
    ctx.restore()


def klaus(ctx, x, y, s=1.0, t=0.0, facing=1, phase2=True, seed=520):
    """Quái Vác Túi Klaus + túi vải trắng sau lưng + miệng bụng P2!"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 12, 82, 22, 0.28)
    # túi vải trắng khổng lồ sau vai
    sack = [(-86, -68), (-78, -142), (-22, -138), (-14, -68), (-48, -46)]
    shape(ctx, sack, "cream", "ink", 3.6, seed=seed, amp=1.6)
    brush(ctx, [(-70, -104), (-28, -104)], 2.4, "ink", seed=seed + 2, pass2=False)
    for lx in (-20, 20):
        brush(ctx, [(lx, -34), (lx, 10)], 14.0, "ink", seed=seed + lx, pass2=False)
    body = [(52 * math.cos(a), -74 + 54 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, body, "red_dk", "ink", 3.8, seed=seed + 10, amp=1.5)
    # miệng bụng P2 + răng trắng
    if phase2:
        shape(ctx, [(-22, -56), (34, -56), (26, -32), (-14, -32)], "night", "ink", 2.8, seed=seed + 15)
        for tx in (-12, 2, 16):
            shape(ctx, [(tx - 4, -56), (tx, -42), (tx + 4, -56)], "white", "ink", 1.2, seed=seed + 18 + tx, smooth=False)
    # cặp sừng có viền mực + dây xích + cổ lông trắng
    brush(ctx, [(-22, -74), (24, -64)], 7.0, "ink_mist", seed=seed + 19, pass2=False)
    for side in (-1, 1):
        brush(ctx, [(16 + side * 14, -124), (16 + side * 34, -162)], 13.0, "ink", seed=seed + 20 + side, taper_end=0.2, pass2=False)
        brush(ctx, [(16 + side * 14, -124), (16 + side * 34, -162)], 7.2, "paper_sh", seed=seed + 20 + side, taper_end=0.2, pass2=False)
    blob(ctx, 22, -108, 6.8, "white", seed=seed + 25)
    blob(ctx, 24, -108, 2.6, "ink", seed=seed + 26)
    shape(ctx, [(-16, -110), (14, -120), (42, -108), (18, -96)], "paper_lt", "ink", 2.6, seed=seed + 28)
    ctx.restore()


def bee_queen(ctx, x, y, s=1.0, t=0.0, seed=530):
    """Ổ mật vàng khổng lồ nhiều tầng + Ong Chúa đội vương miện!"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    blob(ctx, 0, 12, 86, "fire_lt", seed=seed, sx=1.2, sy=0.35, alpha=0.55)
    hc = K.mix("fire_lt", "umber_lt", 0.42)
    mound = [(72 * math.cos(a), -36 + 56 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, mound, hc, "ink", 3.6, seed=seed + 2, amp=1.6)
    for ry in (-68, -46, -24, -4):
        brush(ctx, [(-56, ry), (0, ry + 8), (56, ry - 2)], 2.6, "umber", seed=seed + abs(ry), alpha=0.65, pass2=False)
    # Ong Chúa bay trên đỉnh
    hov = math.sin(t * 14) * 6
    ctx.save(); ctx.translate(0, -118 + hov)
    for side in (-1, 1):
        shape(ctx, [(0, -8), (side * 44, -36), (side * 52, -4), (side * 12, 4)], "white", "ink", 2.4, seed=seed + 20 + side, fill_alpha=0.72)
    shape(ctx, [(34 * math.cos(a), 26 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]], "fire_lt", "ink", 3.4, seed=seed + 25)
    for sx in (-12, 4, 18):
        brush(ctx, [(sx, -22), (sx, 22)], 7.0, "ink", seed=seed + 30 + sx, pass2=False)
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

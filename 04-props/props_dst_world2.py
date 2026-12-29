# -*- coding: utf-8 -*-
"""props_dst_world2 — 12 công trình, quần xã & NPC/quái cốt lõi còn thiếu (chuẩn woodcut Tập 01–02).

Bao phủ: spider_den (tầng 1/2/3), walrus_camp, merm_house, cave_entrance, grave,
mini_glacier, berry_bush, pig_man, bunnyman, mactusk, koalefant, clockwork_knight.

Chạy trực tiếp file để xuất bảng QA vào $TMPDIR/kb_qa/props_dst_world2_qa.png.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07-render"))
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, hatch, blob, glow, PAL
import cairo

TAU = math.tau


def _rad_shadow(ctx, x, y, rx, ry, a=0.24):
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, ry / max(1e-3, rx))
    g = cairo.RadialGradient(0, 0, 0, 0, 0, rx)
    g.add_color_stop_rgba(0, 0.09, 0.08, 0.07, a)
    g.add_color_stop_rgba(0.68, 0.09, 0.08, 0.07, a * 0.52)
    g.add_color_stop_rgba(1, 0.09, 0.08, 0.07, 0.0)
    ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU); ctx.set_source(g); ctx.fill(); ctx.restore()


# ---------------------------------------------------------------- 1. TỔ NHỆN 3 TẦNG
def spider_den(ctx, x, y, s=1.0, tier=2, seed=820):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    t_ = max(1, min(3, int(tier)))
    _rad_shadow(ctx, 0, 8, 48 + t_ * 12, 16 + t_ * 3, 0.26)
    silk = K.mix("cream", "paper_sh", 0.34)
    # vẽ từ tầng đáy lên trên
    for k in range(t_):
        yy = -k * 34
        rx = 48 - k * 9
        ry = 34 - k * 4
        pts = [(rx * math.cos(a), yy - ry * 0.4 + ry * math.sin(a) * (1.08 if math.sin(a) < 0 else 0.72)) for a in [i / 20 * TAU for i in range(20)]]
        shape(ctx, pts, silk, "ink", 2.8, seed=seed + k, amp=1.1)
        hatch(ctx, [(-rx * 0.85, yy - 8), (-2, yy + ry * 0.45), (-rx * 0.75, yy + ry * 0.3)], angle=50, spacing=4.6, width=0.9, color="ink_fade", seed=seed + 10 + k, alpha=0.52)
        for sx in (-rx * 0.42, 0, rx * 0.42):
            brush(ctx, [(sx, yy - ry * 1.1), (sx * 1.08, yy + ry * 0.35)], 1.2, "ink_soft", seed=seed + 20 + k * 7 + int(sx), alpha=0.45, pass2=False)
    # lỗ tối chân tổ + sợi tơ bò ra đất
    blob(ctx, 6, -4, 15, "ink", seed=seed + 30, sx=0.9, sy=1.1)
    for sx in (-56, 56):
        brush(ctx, [(sx * 0.65, -14), (sx, 6)], 2.0, "paper_lt", seed=seed + 40 + sx, alpha=0.72, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 2. TRẠI HẢI CẨU (WALRUS CAMP)
def walrus_camp(ctx, x, y, s=1.0, winter=True, seed=830):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 8, 66, 18, 0.25)
    if winter:
        c = K.mix("paper_lt", "dusk", 0.14)
        igloo = [(-56 * math.cos(i / 16 * math.pi), 6 - 56 * math.sin(i / 16 * math.pi)) for i in range(17)]
        shape(ctx, igloo, c, "ink", 3.0, seed=seed)
        hatch(ctx, [(-50, -6), (-8, -46), (-8, 4)], angle=44, spacing=4.8, width=0.9, color="ink_fade", seed=seed + 1, alpha=0.46)
        for ry in (-16, -34):
            hw = 46 if ry == -16 else 34
            brush(ctx, [(-hw, ry), (hw, ry)], 1.3, "ink_soft", seed=seed + abs(ry), alpha=0.48, pass2=False)
        # cửa vòm nhô ra
        door = [(-18, 6), (-18, -22), (0, -34), (18, -22), (18, 6)]
        shape(ctx, door, "night", "ink", 2.8, seed=seed + 4)
        glow(ctx, 0, -10, 32, "fire_lt", 0.34, additive=True)
    else:
        ring = [(54 * math.cos(a), 18 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
        shape(ctx, ring, K.mix("umber_dk", "ink", 0.26), "ink", 2.8, seed=seed)
        hatch(ctx, [(-42, 0), (0, 14), (42, 0)], angle=12, spacing=5.2, width=0.9, color="ink", seed=seed + 1, alpha=0.45)
        shape(ctx, [(-22, 2), (22, 2), (14, -10), (-14, -10)], "ink_soft", "ink", 2.0, seed=seed + 2)
    ctx.restore()


# ---------------------------------------------------------------- 3. NHÀ NGƯỜI CÁ (MERM HOUSE)
def merm_house(ctx, x, y, s=1.0, seed=840):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 10, 62, 18, 0.26)
    wall = [(-44, 8), (-48, -74), (44, -78), (48, 8)]
    shape(ctx, wall, K.mix("sage_dk", "umber_dk", 0.42), "ink", 3.0, seed=seed, amp=1.1)
    hatch(ctx, [(-44, -70), (-6, 6), (-42, 6)], angle=84, spacing=4.6, width=1.0, color="ink", seed=seed + 1, alpha=0.56)
    for vx in (-26, -8, 12, 30):
        brush(ctx, [(vx, -72), (vx + 2, 6)], 1.5, "ink", seed=seed + 10 + vx, alpha=0.68, pass2=False)
    # cửa méo tối + mái sậy rủ + đầu cá trên nóc
    shape(ctx, [(-16, 8), (-18, -42), (14, -46), (18, 8)], "night", "ink", 2.6, seed=seed + 2)
    roof = [(-62, -68), (-18, -118), (12, -134), (58, -72), (0, -82)]
    shape(ctx, roof, K.mix("sage_dk", "ink", 0.34), "ink", 3.0, seed=seed + 4, amp=1.4)
    hatch(ctx, [(4, -126), (52, -74), (4, -80)], angle=-42, spacing=4.4, width=1.0, color="ink", seed=seed + 5, alpha=0.54)
    blob(ctx, -4, -96, 12, "cream", seed=seed + 8, sx=1.2, sy=0.85)
    blob(ctx, 2, -97, 3.2, "ink", seed=seed + 9)
    ctx.restore()


# ---------------------------------------------------------------- 4. CỬA HANG ĐỘNG (CAVE ENTRANCE)
def cave_entrance(ctx, x, y, s=1.0, open_=True, seed=850):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 8, 76, 26, 0.28)
    rim = [(68 * math.cos(a), 26 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, rim, K.mix("paper_sh", "ink_fade", 0.36), "ink", 3.2, seed=seed, amp=1.2)
    hatch(ctx, [(-60, -8), (-8, 22), (-52, 16)], angle=36, spacing=4.6, width=1.0, color="ink", seed=seed + 1, alpha=0.52)
    if open_:
        pit = [(48 * math.cos(a), 2 + 16 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]]
        fill_shape(ctx, pit, "night", seed=seed + 2)
        # dây thừng thõng xuống hố tối
        brush(ctx, [(0, -48), (2, 12)], 4.0, K.mix("umber_lt", "paper_dk", 0.32), seed=seed + 3, pass2=False)
        brush(ctx, [(-38, 4), (-22, -48), (22, -48), (38, 4)], 4.5, "umber_dk", seed=seed + 4, pass2=False)
    else:
        plug = [(-44, 6), (-36, -34), (-6, -48), (28, -36), (44, 4), (0, 14)]
        shape(ctx, plug, K.mix("paper_sh", "ink_fade", 0.44), "ink", 2.8, seed=seed + 5, amp=1.0)
        hatch(ctx, [(-38, -28), (-2, 10), (-36, 6)], angle=48, spacing=4.4, width=1.0, color="ink", seed=seed + 6, alpha=0.56)
    ctx.restore()


# ---------------------------------------------------------------- 5. BIA MỘ ĐÁ (GRAVE)
def grave(ctx, x, y, s=1.0, t=0.0, dug=False, ghost=False, seed=860):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 6, 40, 12, 0.24)
    if dug:
        shape(ctx, [(-28, 12), (-16, -8), (24, -6), (32, 12), (0, 18)], "night", "ink", 2.2, seed=seed + 1)
    else:
        shape(ctx, [(-30, 10), (-16, -4), (16, -4), (30, 10), (0, 16)], K.mix("umber_dk", "ink", 0.22), "ink", 2.0, seed=seed + 2)
    ctx.save(); ctx.translate(-4, -4); ctx.rotate(-0.10)
    stone = [(-22, 4), (-20, -48), (-8, -64), (12, -62), (22, -46), (22, 4)]
    shape(ctx, stone, K.mix("paper_sh", "ink_fade", 0.30), "ink", 2.8, seed=seed + 3, amp=0.9)
    hatch(ctx, [(-18, -46), (0, 2), (-18, 2)], angle=50, spacing=4.2, width=1.0, color="ink", seed=seed + 4, alpha=0.54)
    brush(ctx, [(0, -44), (0, -14)], 2.2, "ink", seed=seed + 5, alpha=0.65, pass2=False)
    brush(ctx, [(-9, -32), (9, -32)], 2.2, "ink", seed=seed + 6, alpha=0.65, pass2=False)
    ctx.restore()
    if ghost:
        hov = math.sin(t * 3.0) * 6.0
        glow(ctx, 18, -66 + hov, 44, (0.76, 0.90, 1.0), 0.48, additive=True)
        gh = [(18, -94 + hov), (34, -76 + hov), (32, -44 + hov), (22, -52 + hov), (14, -42 + hov), (4, -52 + hov), (2, -76 + hov)]
        shape(ctx, gh, "white", "ink_soft", 1.8, seed=seed + 10, fill_alpha=0.72)
        blob(ctx, 13, -76 + hov, 2.5, "ink", seed=seed + 11)
        blob(ctx, 23, -76 + hov, 2.5, "ink", seed=seed + 12)
    ctx.restore()


# ---------------------------------------------------------------- 6. TẢNG BĂNG MÙA ĐÔNG (MINI GLACIER)
def mini_glacier(ctx, x, y, s=1.0, seed=870):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 8, 52, 15, 0.24)
    ice_lt = K.mix("white", (0.64, 0.86, 0.98), 0.36)
    ice_dk = K.mix("paper_sh", (0.42, 0.68, 0.86), 0.48)
    crag = [(-44, 6), (-36, -34), (-16, -26), (-4, -74), (16, -42), (34, -52), (46, 6)]
    shape(ctx, crag, ice_lt, "ink", 2.8, seed=seed, smooth=False)
    fill_shape(ctx, [(-42, 4), (-34, -32), (-16, -24), (-4, -70), (-4, 4)], ice_dk, seed=seed + 1, alpha=0.68, smooth=False)
    hatch(ctx, [(-38, -24), (-8, 2), (-36, 2)], angle=56, spacing=4.4, width=0.9, color="dusk_dk", seed=seed + 2, alpha=0.45)
    brush(ctx, [(0, -64), (12, -36)], 1.6, "white", seed=seed + 3, alpha=0.92, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 7. BỤI QUẢ MỌNG (BERRY BUSH)
def berry_bush(ctx, x, y, s=1.0, berries=True, seed=880):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 6, 44, 12, 0.24)
    leaf_dk = K.mix("sage_dk", "ink", 0.38)
    leaf_md = K.mix("sage", "ink", 0.28)
    mound = [(42 * math.cos(a) * (1 + 0.08 * math.sin(a * 7)), -22 + 28 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, mound, leaf_dk, "ink", 2.8, seed=seed, amp=1.0)
    fill_shape(ctx, [(4, -46), (34, -32), (32, -8), (2, -8)], leaf_md, seed=seed + 1, alpha=0.58)
    hatch(ctx, [(-36, -26), (-4, 2), (-32, 0)], angle=48, spacing=4.6, width=0.9, color="ink", seed=seed + 2, alpha=0.54)
    if berries:
        for bx, by in ((-18, -32), (-8, -18), (12, -34), (22, -18), (4, -12), (-24, -14)):
            blob(ctx, bx, by, 5.2, K.mix("red", "ink", 0.14), seed=seed + 20 + bx + by)
            blob(ctx, bx - 1.5, by - 1.5, 1.8, "paper_lt", seed=seed + 30 + bx, alpha=0.8)
    ctx.restore()


# ---------------------------------------------------------------- 8. DÂN LÀNG HEO (PIG MAN)
def pig_man(ctx, x, y, s=1.0, t=0.0, facing=1, seed=890):
    bob = math.sin(t * 4 + seed) * 2.5
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _rad_shadow(ctx, 0, 8, 28, 9, 0.24)
    sk = K.mix("skin_sh", "red_dk", 0.20)
    for lx in (-9, 9):
        brush(ctx, [(lx, -22 + bob), (lx, 6)], 9.5, "ink", seed=seed + lx, pass2=False)
        brush(ctx, [(lx, -22 + bob), (lx, 6)], 5.6, sk, seed=seed + lx, pass2=False)
    # khố lá xanh
    shape(ctx, [(-18, -28 + bob), (18, -28 + bob), (22, -12 + bob), (-22, -12 + bob)], K.mix("sage_dk", "ink", 0.30), "ink", 2.2, seed=seed + 1, smooth=False)
    # 2 tay ngắn hai bên thân
    for side in (-1, 1):
        brush(ctx, [(side * 19, -50 + bob), (side * 28, -32 + bob)], 8.5, "ink", seed=seed + 20 + side, pass2=False)
        brush(ctx, [(side * 19, -50 + bob), (side * 28, -32 + bob)], 4.8, sk, seed=seed + 20 + side, pass2=False)
    # thân trên mũm mĩm + đầu lợn + 2 tai nhọn
    torso = [(22 * math.cos(a), -44 + bob + 20 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]]
    shape(ctx, torso, sk, "ink", 2.8, seed=seed + 2)
    hatch(ctx, [(-18, -46 + bob), (-2, -26 + bob), (-16, -28 + bob)], angle=45, spacing=4.2, width=0.9, color="ink", seed=seed + 3, alpha=0.45)
    head = [(20 * math.cos(a), -74 + bob + 18 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]]
    shape(ctx, head, sk, "ink", 2.8, seed=seed + 4)
    for ex, dx in ((-14, -10), (14, 10)):
        shape(ctx, [(ex - 4, -84 + bob), (ex + dx, -102 + bob), (ex + 6, -86 + bob)], sk, "ink", 2.2, seed=seed + 10 + ex, smooth=False)
    blob(ctx, 12, -70 + bob, 9.5, K.mix("paper_lt", "skin", 0.50), seed=seed + 5, sx=1.1, sy=0.8)
    blob(ctx, 15, -70 + bob, 2.0, "ink", seed=seed + 6)
    blob(ctx, 6, -80 + bob, 3.0, "white", seed=seed + 7)
    blob(ctx, 7.5, -80 + bob, 1.5, "ink", seed=seed + 8)
    ctx.restore()


# ---------------------------------------------------------------- 9. THỎ HANG ĐỘNG (BUNNYMAN)
def bunnyman(ctx, x, y, s=1.0, t=0.0, facing=1, angry=False, seed=900):
    hop = abs(math.sin(t * 5 + seed)) * -5.0
    ctx.save(); ctx.translate(x, y + hop); ctx.scale(s * facing, s)
    _rad_shadow(ctx, 0, 8 - hop, 28, 9, 0.24)
    fur = K.mix("paper_dk", "umber_lt", 0.16)
    for lx in (-9, 9):
        brush(ctx, [(lx, -22), (lx, 6)], 9.5, "ink", seed=seed + lx, pass2=False)
        brush(ctx, [(lx, -22), (lx, 6)], 5.6, fur, seed=seed + lx, pass2=False)
    for side in (-1, 1):
        brush(ctx, [(side * 19, -50), (side * 28, -30)], 8.5, "ink", seed=seed + 25 + side, pass2=False)
        brush(ctx, [(side * 19, -50), (side * 28, -30)], 4.8, fur, seed=seed + 25 + side, pass2=False)
    shape(ctx, [(22 * math.cos(a), -44 + 22 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]], fur, "ink", 2.8, seed=seed + 2)
    hatch(ctx, [(-18, -46), (-2, -26), (-16, -28)], angle=44, spacing=4.4, width=0.9, color="ink", seed=seed + 3, alpha=0.45)
    # đầu tròn + đôi tai thỏ dài vểnh
    for ex, ang in ((-8, -0.18), (6, 0.14)):
        ctx.save(); ctx.translate(ex, -84); ctx.rotate(ang)
        shape(ctx, [(-6, 4), (-7, -34), (0, -40), (7, -34), (6, 4)], fur, "ink", 2.4, seed=seed + 10 + ex)
        fill_shape(ctx, [(-2.5, -2), (-2.5, -28), (2.5, -28), (2.5, -2)], K.mix("skin_sh", "red", 0.28), seed=seed + 15 + ex, alpha=0.65)
        ctx.restore()
    shape(ctx, [(20 * math.cos(a), -74 + 18 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]], fur, "ink", 2.8, seed=seed + 4)
    # mắt đỏ nếu ngửi thấy thịt!
    blob(ctx, 8, -78, 4.2, "red" if angry else "white", seed=seed + 6)
    blob(ctx, 9.5, -78, 1.8, "ink", seed=seed + 7)
    # 2 răng thỏ trắng vẩu
    for tx in (6, 12):
        shape(ctx, [(tx - 2.5, -66), (tx, -56), (tx + 2.5, -66)], "white", "ink", 1.2, seed=seed + 20 + tx, smooth=False)
    ctx.restore()


# ---------------------------------------------------------------- 10. HẢI CẨU ÔNG GIÀ (MACTUSK)
def mactusk(ctx, x, y, s=1.0, t=0.0, facing=1, seed=910):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _rad_shadow(ctx, 0, 8, 40, 12, 0.26)
    sk = K.mix("paper_sh", "umber_dk", 0.28)
    # 2 bàn chân vây dưới váy caro
    for lx in (-16, 16):
        blob(ctx, lx, 2, 10.5, K.mix(sk, "ink", 0.28), seed=seed + 30 + lx, sx=1.2, sy=0.6)
        outline(ctx, [(lx + 12 * math.cos(a), 2 + 6 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 2.0, "ink", seed=seed + 34 + lx, closed=True, double=False)
    # thân béo + tay cầm ống tiêu + quần caro xanh trầm
    body = [(34 * math.cos(a), -36 + 32 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, body, sk, "ink", 3.0, seed=seed)
    hatch(ctx, [(-28, -36), (-2, -8), (-24, -10)], angle=44, spacing=4.4, width=1.0, color="ink", seed=seed + 1, alpha=0.50)
    brush(ctx, [(24, -46), (34, -62)], 9.5, "ink", seed=seed + 40, pass2=False)
    brush(ctx, [(24, -46), (34, -62)], 5.6, sk, seed=seed + 40, pass2=False)
    kilt = [(-32, -32), (32, -32), (34, -4), (-34, -4)]
    shape(ctx, kilt, K.mix("dusk_dk", "sage_dk", 0.42), "ink", 2.4, seed=seed + 2, smooth=False)
    for kx in (-16, 0, 16):
        brush(ctx, [(kx, -30), (kx, -6)], 1.4, "cream", seed=seed + 10 + kx, alpha=0.55, pass2=False)
    # đầu + cặp ngà dài + kính 1 mắt rõ nét + mũ nồi Tam o' Shanter + ống tiêu!
    shape(ctx, [(22 * math.cos(a), -76 + 19 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]], sk, "ink", 2.8, seed=seed + 3)
    for tx in (4, 18):
        shape(ctx, [(tx - 3, -68), (tx + 2, -46), (tx + 5, -68)], "cream", "ink", 2.0, seed=seed + 15 + tx, smooth=False)
    brush(ctx, [(18, -68), (64, -64)], 4.8, "umber_dk", seed=seed + 18, pass2=False)
    blob(ctx, 10, -78, 6.2, "white", seed=seed + 20)
    blob(ctx, 11.5, -78, 2.2, "ink", seed=seed + 42)
    outline(ctx, [(10 + 6.2 * math.cos(a), -78 + 6.2 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 2.0, "ink", seed=seed + 21, closed=True, double=False)
    hat = [(-26, -86), (-30, -104), (6, -110), (28, -96), (24, -84)]
    shape(ctx, hat, K.mix("red_dk", "ink", 0.18), "ink", 2.6, seed=seed + 22)
    blob(ctx, 0, -110, 5.0, "cream", seed=seed + 23)
    ctx.restore()


# ---------------------------------------------------------------- 11. VOI KOALEFANT (ĐỎ/XANH)
def koalefant(ctx, x, y, s=1.0, t=0.0, facing=1, winter=False, seed=920):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _rad_shadow(ctx, 0, 10, 58, 16, 0.25)
    c = K.mix("dusk", "paper_sh", 0.36) if winter else K.mix("red_dk", "paper_sh", 0.28)
    for lx in (-28, -10, 10, 28):
        shape(ctx, [(lx - 7, -28), (lx + 7, -28), (lx + 6, 8), (lx - 6, 8)], K.mix(c, "ink", 0.18), "ink", 2.4, seed=seed + lx)
    body = [(46 * math.cos(a), -46 + 34 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, body, c, "ink", 3.2, seed=seed + 2)
    hatch(ctx, [(-40, -48), (-2, -16), (-34, -18)], angle=46, spacing=4.6, width=1.0, color="ink", seed=seed + 3, alpha=0.52)
    # vòi dài uốn + tai lớn + sừng trắng ngắn
    trunk = [(38, -56), (62, -46), (72, -26), (62, -14)]
    brush(ctx, trunk, 15.0, "ink", seed=seed + 4, taper_end=0.55, pass2=False)
    brush(ctx, trunk, 10.0, c, seed=seed + 4, taper_end=0.55, pass2=False)
    shape(ctx, [(16, -74), (-6, -88), (2, -52), (20, -56)], K.mix(c, "ink", 0.12), "ink", 2.4, seed=seed + 5)
    brush(ctx, [(32, -68), (44, -90)], 6.5, "cream", seed=seed + 6, taper_end=0.25, pass2=False)
    blob(ctx, 30, -56, 3.8, "white", seed=seed + 7)
    blob(ctx, 31.5, -56, 1.8, "ink", seed=seed + 8)
    ctx.restore()


# ---------------------------------------------------------------- 12. KỴ SĨ MÃ MÁY (CLOCKWORK KNIGHT)
def clockwork_knight(ctx, x, y, s=1.0, t=0.0, facing=1, seed=930):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _rad_shadow(ctx, 0, 10, 40, 12, 0.26)
    iron = K.mix("paper_sh", "ink_fade", 0.34)
    brass = K.mix("umber_lt", "fire", 0.32)
    # đế lò xo + bệ cờ vua tròn
    for sy in (-6, -16, -26):
        brush(ctx, [(-18, sy), (18, sy - 4)], 4.2, "ink", seed=seed + abs(sy), pass2=False)
    shape(ctx, [(-26, 6), (26, 6), (20, -6), (-20, -6)], iron, "ink", 2.6, seed=seed + 1, smooth=False)
    # đầu ngựa quân cờ vua đồng thau + mũi nhọn + mắt đỏ
    neck = [(-16, -26), (-20, -76), (4, -104), (36, -80), (14, -66), (22, -26)]
    shape(ctx, neck, iron, "ink", 3.0, seed=seed + 2)
    hatch(ctx, [(-16, -74), (0, -28), (-14, -28)], angle=50, spacing=4.2, width=1.0, color="ink", seed=seed + 3, alpha=0.52)
    shape(ctx, [(-22, -88), (-34, -76), (-18, -56)], brass, "ink", 2.2, seed=seed + 4, smooth=False)
    blob(ctx, 8, -82, 4.8, "red", seed=seed + 5)
    blob(ctx, 7, -83.5, 1.5, "white", seed=seed + 6, alpha=0.9)
    glow(ctx, 8, -82, 18, "red", 0.42, additive=True)
    ctx.restore()


if __name__ == "__main__":
    import tempfile
    out_dir = os.path.join(tempfile.gettempdir(), "kb_qa")
    os.makedirs(out_dir, exist_ok=True)
    surf, ctx = K.new_frame("paper")
    cells = [
        ("spider_den (T3)", lambda c, x, y: spider_den(c, x, y + 35, 1.35, 3)),
        ("walrus_camp (W)", lambda c, x, y: walrus_camp(c, x, y + 25, 1.5, True)),
        ("merm_house", lambda c, x, y: merm_house(c, x, y + 35, 1.25)),
        ("cave_entrance", lambda c, x, y: cave_entrance(c, x, y + 25, 1.4, True)),
        ("grave (ghost)", lambda c, x, y: grave(c, x, y + 30, 1.6, 0.4, True, True)),
        ("mini_glacier", lambda c, x, y: mini_glacier(c, x, y + 25, 1.6)),
        ("berry_bush", lambda c, x, y: berry_bush(c, x, y + 20, 1.75, True)),
        ("pig_man", lambda c, x, y: pig_man(c, x, y + 30, 1.55, 0.4)),
        ("bunnyman (angry)", lambda c, x, y: bunnyman(c, x, y + 35, 1.45, 0.4, 1, True)),
        ("mactusk", lambda c, x, y: mactusk(c, x, y + 35, 1.45, 0.4)),
        ("koalefant (W)", lambda c, x, y: koalefant(c, x, y + 25, 1.4, 0.4, 1, True)),
        ("clockwork_knight", lambda c, x, y: clockwork_knight(c, x, y + 30, 1.45, 0.4)),
    ]
    for i, (lbl, fn) in enumerate(cells):
        cx = 180 + (i % 3) * 360; cy = 320 + (i // 3) * 410
        fn(ctx, cx, cy)
        K.draw_text(ctx, lbl, cx, cy + 125, K.FONT_SANS, 25, "ink", "cm")
    K.apply_paper(ctx, 0.40)
    p = os.path.join(out_dir, "props_dst_world2_qa.png")
    K.save_png(surf, p)
    print("Saved", p)

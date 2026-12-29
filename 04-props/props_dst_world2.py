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
    """Tổ nhện kén tơ xếp tầng 1-3, lỗ tối, mạng tơ, kén trứng & nhện con."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    t_ = max(1, min(3, int(tier)))
    _rad_shadow(ctx, 0, 10, 46 + t_ * 13, 15 + t_ * 3, 0.27)
    silk = K.mix("cream", "paper_sh", 0.34)
    silk_dk = K.mix("paper_sh", "dusk", 0.30)
    silk_lt = K.mix("paper_lt", "cream", 0.35)
    # mạng tơ nền tỏa ra đất
    for k, (sx, sy) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
        brush(ctx, [(sx * 26, sy * 8 - 4), (sx * (56 + t_ * 8), sy * 6 + 2)], 1.6, "ink_mist", seed=seed + 80 + k, alpha=0.55, pass2=False)
        brush(ctx, [(sx * 34, sy * 2 - 10), (sx * (66 + t_ * 8), sy * 12 + 4)], 1.2, "paper_lt", seed=seed + 84 + k, alpha=0.65, pass2=False)
    # vẽ từ tầng đáy lên trên
    for k in range(t_):
        yy = -k * 34 - 4
        rx = 50 - k * 10
        ry = 34 - k * 4
        pts = [(rx * math.cos(a), yy - ry * 0.4 + ry * math.sin(a) * (1.10 if math.sin(a) < 0 else 0.78)) for a in [i / 22 * TAU for i in range(22)]]
        shape(ctx, pts, silk, "ink", 3.0, seed=seed + k, amp=1.2)
        fill_shape(ctx, [(rx * 0.2, yy - ry * 0.1), (rx * 0.86, yy - ry * 0.2), (rx * 0.74, yy + ry * 0.42), (rx * 0.1, yy + ry * 0.44)], silk_dk, seed=seed + 4 + k, alpha=0.58)
        hatch(ctx, [(-rx * 0.86, yy - 8), (-2, yy + ry * 0.45), (-rx * 0.75, yy + ry * 0.3)], angle=50, spacing=4.4, width=1.0, color="ink", seed=seed + 10 + k, alpha=0.5)
        brush(ctx, [(-rx * 0.62, yy - ry * 0.36), (-rx * 0.16, yy - ry * 0.92), (rx * 0.2, yy - ry * 0.96)], 1.8, silk_lt, seed=seed + 40 + k, alpha=0.8, pass2=False)
        blob(ctx, -rx * 0.2, yy - ry * 0.62, rx * 0.24, "white", seed=seed + 44 + k, alpha=0.18, sx=1.5, sy=0.55)
        for sx in (-rx * 0.44, 0, rx * 0.44):
            brush(ctx, [(sx, yy - ry * 1.02), (sx * 1.1, yy + ry * 0.32)], 1.3, "ink", seed=seed + 20 + k * 7 + int(sx), alpha=0.5, pass2=False)
        for j in range(3):
            wx = -rx * 0.55 + j * rx * 0.55
            brush(ctx, [(wx, yy - ry * 0.5), (wx + 8, yy - ry * 0.22), (wx, yy)], 1.1, "ink_mist", seed=seed + 50 + k * 4 + j, alpha=0.55, pass2=False)
    # lỗ tối chân tổ + viền tơ
    blob(ctx, 6, -14, 17, "ink", seed=seed + 30, sx=0.92, sy=1.12)
    outline(ctx, [(6 + 17.5 * math.cos(a), -14 + 19 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]], 2.2, "paper_sh", seed=seed + 31, alpha=0.65, closed=True, double=False)
    blob(ctx, 4, -10, 4.2, "dusk_dk", seed=seed + 32, alpha=0.8)
    # kén trứng trắng + nhện con nếu tổ lớn
    for k, (ex, ey, er) in enumerate(((-32 - (t_ - 2) * 6, 0, 8.5), (30 + (t_ - 2) * 6, 2, 7.0), (14, 4, 5.5))):
        blob(ctx, ex, ey, er + 1.6, "ink", seed=seed + 60 + k)
        blob(ctx, ex, ey, er, K.mix("cream", "white", 0.35), seed=seed + 61 + k)
        brush(ctx, [(ex - er * 0.5, ey - er * 0.4), (ex, ey - er * 0.75), (ex + er * 0.4, ey - er * 0.4)], 1.2, "paper_sh", seed=seed + 64 + k, alpha=0.7, pass2=False)
    if t_ >= 2:
        for k, (bx, by) in enumerate(((-40, -62), (36, -74), (0, -104))):
            for j in range(3):
                a = 0.5 + j * 2.0
                brush(ctx, [(bx, by), (bx + math.cos(a) * 12, by + math.sin(a) * 10)], 1.4, "ink_mist", seed=seed + 66 + k * 3 + j, alpha=0.6, pass2=False)
            blob(ctx, bx, by, 4.6, "ink", seed=seed + 76 + k, sx=1.1, sy=0.85)
            blob(ctx, bx - 1, by - 1, 1.4, K.mix("dusk", "paper_sh", 0.4), seed=seed + 79 + k, alpha=0.85)
    ctx.restore()


# ---------------------------------------------------------------- 2. TRẠI HẢI CẨU (WALRUS CAMP)
def walrus_camp(ctx, x, y, s=1.0, winter=True, seed=830):
    """Trại Hải Cẩu: lều tuyết igloo (đông) hoặc lều da & vòng đá (hè)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 9, 66, 18, 0.26)
    if winter:
        c = K.mix("paper_lt", "dusk", 0.16)
        c_dk = K.mix("paper_sh", "dusk", 0.34)
        c_lt = K.mix("white", "paper_lt", 0.5)
        # igloo vòm băng xếp khối + mảng tối + gạch + highlight
        igloo = [(-56 * math.cos(i / 16 * math.pi), 6 - 58 * math.sin(i / 16 * math.pi)) for i in range(17)]
        shape(ctx, igloo, c, "ink", 3.2, seed=seed, amp=0.8)
        fill_shape(ctx, [(10, 4), (48, -16), (40, -40), (10, -26)], c_dk, seed=seed + 20, alpha=0.55)
        hatch(ctx, [(-50, -6), (-8, -46), (-8, 4)], angle=44, spacing=4.6, width=1.0, color="ink", seed=seed + 1, alpha=0.48)
        for ry, hw in ((-14, 51), (-28, 42), (-42, 29), (-53, 14)):
            brush(ctx, [(-hw, ry + hw * 0.18), (0, ry + 3), (hw, ry + hw * 0.18)], 1.6, "ink", seed=seed + 30 + abs(ry), alpha=0.62, pass2=False)
            brush(ctx, [(-hw * 0.8, ry + hw * 0.05), (0, ry - 1), (hw * 0.8, ry + hw * 0.05)], 1.0, c_dk, seed=seed + 36 + abs(ry), alpha=0.6, pass2=False)
        for k, (jx, jy) in enumerate(((-26, -22), (-8, -14), (16, -30), (30, -14), (-32, -40), (4, -48))):
            brush(ctx, [(jx, jy), (jx + 1.5, jy - 9)], 1.2, "ink", seed=seed + 40 + k, alpha=0.55, pass2=False)
        brush(ctx, [(-40, -30), (-24, -52), (0, -62)], 2.6, c_lt, seed=seed + 48, alpha=0.88, pass2=False)
        blob(ctx, -16, -46, 16, "white", seed=seed + 49, alpha=0.22, sx=1.4, sy=0.55)
        # cửa vòm nhô ra + hành lang tối + ánh lửa trong
        door = [(-18, 6), (-18, -22), (0, -34), (18, -22), (18, 6)]
        shape(ctx, door, "night", "ink", 2.8, seed=seed + 4)
        hatch(ctx, [(-14, 2), (14, -10), (-6, 4)], angle=50, spacing=4.4, width=0.9, color="ink_fade", seed=seed + 50, alpha=0.5)
        glow(ctx, 0, -10, 30, "fire_lt", 0.32 + 0.06 * math.sin(seed), additive=True)
        blob(ctx, 0, -6, 5.0, "fire", seed=seed + 51, alpha=0.55)
        outline(ctx, [(-22, 6), (-22, -22), (0, -37), (22, -22), (22, 6)], 3.2, "ink", seed=seed + 52, closed=False, double=False)
        brush(ctx, [(-20, -20), (-6, -32), (6, -32)], 1.5, c_lt, seed=seed + 53, alpha=0.8, pass2=False)
        # đống đá & băng nhỏ bên hông
        for k, (rx, ry, r) in enumerate(((-50, 8, 7.0), (-40, 12, 5.0), (46, 10, 6.2), (34, 13, 4.4))):
            blob(ctx, rx, ry, r + 1.4, "ink", seed=seed + 54 + k)
            blob(ctx, rx, ry, r, K.mix("paper_lt", "dusk", 0.28), seed=seed + 55 + k)
            blob(ctx, rx - r * 0.3, ry - r * 0.3, r * 0.35, "white", seed=seed + 59 + k, alpha=0.8)
    else:
        ring = [(54 * math.cos(a), 18 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
        shape(ctx, ring, K.mix("umber_dk", "ink", 0.26), "ink", 2.8, seed=seed)
        hatch(ctx, [(-42, 0), (0, 14), (42, 0)], angle=12, spacing=5.0, width=1.0, color="ink", seed=seed + 1, alpha=0.48)
        shape(ctx, [(-22, 2), (22, 2), (14, -10), (-14, -10)], "ink_soft", "ink", 2.0, seed=seed + 2)
        # lều da vá + cột + cờ xương
        tent = [(-44, 6), (-8, -58), (4, -66), (42, 6), (0, -2)]
        shape(ctx, tent, K.mix("paper_dk", "umber_lt", 0.35), "ink", 3.0, seed=seed + 10, amp=1.0)
        hatch(ctx, [(0, -58), (40, 2), (4, -4)], angle=58, spacing=4.4, width=1.0, color="ink", seed=seed + 11, alpha=0.5)
        brush(ctx, [(2, -64), (0, 4)], 2.4, "umber_dk", seed=seed + 12, pass2=False)
        brush(ctx, [(-34, 2), (-10, -40)], 1.5, "paper_sh", seed=seed + 13, alpha=0.68, pass2=False)
        shape(ctx, [(2, -66), (22, -60), (4, -52)], K.mix("red_dk", "ink", 0.2), "ink", 1.6, seed=seed + 14, smooth=False)
    ctx.restore()


# ---------------------------------------------------------------- 3. NHÀ NGƯỜI CÁ (MERM HOUSE)
def merm_house(ctx, x, y, s=1.0, seed=840):
    """Nhà Người Cá: vách ván rêu, mái sậy rủ, đầu cá nóc, cửa tối & đèn dầu."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 11, 64, 19, 0.27)
    wall_c = K.mix("sage_dk", "umber_dk", 0.42)
    wall_dk = K.mix(wall_c, "ink", 0.38)
    wall_lt = K.mix("sage", "paper_sh", 0.35)
    # vách ván dựng + mảng tối phải + gạch + highlight
    wall = [(-44, 8), (-48, -74), (44, -78), (48, 8)]
    shape(ctx, wall, wall_c, "ink", 3.2, seed=seed, amp=1.1)
    fill_shape(ctx, [(10, 6), (46, 6), (43, -76), (12, -74)], wall_dk, seed=seed + 20, alpha=0.58)
    hatch(ctx, [(-44, -70), (-6, 6), (-42, 6)], angle=84, spacing=4.6, width=1.0, color="ink", seed=seed + 1, alpha=0.52)
    for vx in (-26, -8, 12, 30):
        brush(ctx, [(vx, -72), (vx + 2, 6)], 1.5, "ink", seed=seed + 10 + vx, alpha=0.68, pass2=False)
        brush(ctx, [(vx - 2.2, -64), (vx - 0.8, 0)], 0.9, "paper_sh", seed=seed + 11 + vx, alpha=0.4, pass2=False)
    brush(ctx, [(-40, -66), (-38, -8)], 1.8, wall_lt, seed=seed + 16, alpha=0.72, pass2=False)
    for ry in (-18, -42):
        brush(ctx, [(-46, ry), (-2, ry + 2)], 1.3, "umber_dk", seed=seed + 18 + abs(ry), alpha=0.65, pass2=False)
    # cửa méo tối + bản lề cá + đèn dầu treo bên cửa
    shape(ctx, [(-16, 8), (-18, -42), (14, -46), (18, 8)], "night", "ink", 2.8, seed=seed + 2)
    hatch(ctx, [(-14, 4), (14, -8), (-12, -16)], angle=54, spacing=4.4, width=0.9, color="ink_fade", seed=seed + 22, alpha=0.5)
    brush(ctx, [(-16, -34), (-2, -38), (14, -36)], 1.7, "umber_dk", seed=seed + 23, pass2=False)
    brush(ctx, [(-12, -16), (-2, -18), (8, -17)], 1.6, "umber_dk", seed=seed + 24, pass2=False)
    blob(ctx, 16, -30, 2.2, "ink", seed=seed + 25)
    glow(ctx, 34, -48, 26, "fire_lt", 0.36, additive=True)
    brush(ctx, [(34, -62), (34, -54)], 1.8, "ink", seed=seed + 26, pass2=False)
    shape(ctx, [(28, -52), (40, -52), (38, -40), (30, -40)], "fire_lt", "ink", 1.8, seed=seed + 27, smooth=False)
    blob(ctx, 34, -46, 4.0, "white", seed=seed + 28, alpha=0.82)
    blob(ctx, 34, -46, 9.0, "fire_lt", seed=seed + 29, alpha=0.4)
    # cửa sổ tròn ván chắn
    outline(ctx, [(30 + 11 * math.cos(a), -54 + 11 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]], 3.0, "ink", seed=seed + 30, closed=True, double=False)
    blob(ctx, 30, -54, 9.0, "fire_dk", seed=seed + 31, alpha=0.85)
    brush(ctx, [(22, -58), (38, -50)], 2.0, "umber_dk", seed=seed + 32, pass2=False)
    brush(ctx, [(22, -50), (38, -58)], 2.0, "umber_dk", seed=seed + 33, pass2=False)
    # mái sậy rủ 2 lớp + rìa tua rua + gạch + highlight
    roof = [(-62, -68), (-18, -118), (12, -134), (58, -72), (0, -82)]
    shape(ctx, roof, K.mix("sage_dk", "ink", 0.34), "ink", 3.2, seed=seed + 4, amp=1.5)
    fill_shape(ctx, [(6, -124), (54, -74), (8, -82), (14, -100)], K.mix("sage_dk", "ink", 0.52), seed=seed + 34, alpha=0.58)
    hatch(ctx, [(4, -126), (52, -74), (4, -80)], angle=-42, spacing=4.4, width=1.0, color="ink", seed=seed + 5, alpha=0.52)
    brush(ctx, [(-40, -82), (-16, -112), (6, -126)], 2.2, K.mix("sage", "paper_sh", 0.35), seed=seed + 35, alpha=0.78, pass2=False)
    blob(ctx, -18, -100, 14, "white", seed=seed + 36, alpha=0.14, sx=1.5, sy=0.5)
    for k, (tx, ty, ex, ey) in enumerate(((-60, -66, -66, -54), (-42, -76, -46, -64), (-20, -86, -22, -72), (22, -90, 24, -78), (44, -78, 48, -66), (56, -68, 62, -58))):
        brush(ctx, [(tx, ty), ((tx + ex) / 2, (ty + ey) / 2 - 3), (ex, ey)], 2.4, "ink", seed=seed + 40 + k, taper_end=0.2, pass2=False)
        brush(ctx, [(tx, ty), ((tx + ex) / 2, (ty + ey) / 2 - 3), (ex, ey)], 1.2, K.mix("sage_dk", "paper_sh", 0.3), seed=seed + 40 + k, taper_end=0.2, pass2=False)
    # đầu cá trên nóc + mắt đỏ
    blob(ctx, -4, -96, 13, "cream", seed=seed + 8, sx=1.25, sy=0.88)
    outline(ctx, [(12 * math.cos(a), -96 + 11 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]], 2.4, "ink", seed=seed + 9, closed=True, double=False)
    shape(ctx, [(-14, -102), (-30, -112), (-14, -92)], K.mix("sage", "paper_sh", 0.3), "ink", 1.8, seed=seed + 44, smooth=False)
    blob(ctx, 4, -98, 3.4, "ink", seed=seed + 45)
    blob(ctx, 4.8, -99, 1.2, "white", seed=seed + 46, alpha=0.85)
    brush(ctx, [(12, -92), (22, -86), (18, -82)], 1.8, "ink", seed=seed + 47, pass2=False)
    shape(ctx, [(10, -90), (16, -88), (10, -86)], "cream", "ink", 1.0, seed=seed + 48, smooth=False)
    ctx.restore()


# ---------------------------------------------------------------- 4. CỬA HANG ĐỘNG (CAVE ENTRANCE)
def cave_entrance(ctx, x, y, s=1.0, open_=True, seed=850):
    """Cửa hang động viền đá rêu, hố tối sâu, dây thừng thõng nấm sáng."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 9, 78, 27, 0.29)
    rock_c = K.mix("paper_sh", "ink_fade", 0.36)
    rock_dk = K.mix("ink_fade", "dusk_dk", 0.4)
    rock_lt = K.mix("paper_lt", "paper_sh", 0.4)
    moss = K.mix("sage_dk", "ink_fade", 0.28)
    # viền đá 2 lớp lởm chởm
    rim = [(70 * math.cos(a) * (1 + 0.05 * math.sin(a * 6 + 1)), 24 * math.sin(a) + 2 * math.cos(a * 4)) for a in [i / 26 * TAU for i in range(26)]]
    shape(ctx, rim, rock_c, "ink", 3.4, seed=seed, amp=1.3)
    fill_shape(ctx, [(12, -18), (58, -12), (68, 4), (42, 20), (14, 16)], rock_dk, seed=seed + 20, alpha=0.55)
    hatch(ctx, [(-60, -8), (-8, 22), (-52, 16)], angle=36, spacing=4.6, width=1.0, color="ink", seed=seed + 1, alpha=0.5)
    hatch(ctx, [(16, -20), (60, -10), (50, 4), (18, 6)], angle=44, spacing=4.8, width=0.9, color="ink", seed=seed + 21, alpha=0.46)
    brush(ctx, [(-58, -10), (-36, -21), (-12, -25)], 2.0, rock_lt, seed=seed + 22, alpha=0.78, pass2=False)
    blob(ctx, -28, -14, 15, "white", seed=seed + 23, alpha=0.14, sx=1.6, sy=0.5)
    for k, (mx, my, mr) in enumerate(((-58, 4, 7.0), (-44, -14, 5.0), (52, 10, 6.4), (34, -18, 4.6), (-2, -26, 5.0))):
        blob(ctx, mx, my, mr, moss, seed=seed + 24 + k, points=7, alpha=0.78)
        blob(ctx, mx - mr * 0.3, my - mr * 0.3, mr * 0.32, "paper_sh", seed=seed + 30 + k, alpha=0.5)
    if open_:
        # hố tối sâu 2 lớp có viền đá trong
        pit = [(48 * math.cos(a), 4 + 17 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
        shape(ctx, pit, "night", "ink", 2.6, seed=seed + 2)
        hatch(ctx, [(-38, 0), (10, 20), (-32, 16)], angle=40, spacing=4.6, width=0.9, color="ink_fade", seed=seed + 32, alpha=0.5)
        blob(ctx, -6, 8, 14, "dusk_dk", seed=seed + 33, alpha=0.65, sx=1.5, sy=0.5)
        # bậc đá dẫn xuống + dây thừng thõng + vòng dây buộc
        for k, (sx, sy, sw) in enumerate(((-20, 12, 14), (2, 16, 13), (20, 12, 10))):
            shape(ctx, [(sx - sw, sy + 4), (sx - sw * 0.7, sy - 2), (sx + sw * 0.7, sy - 2), (sx + sw, sy + 4)], rock_dk, "ink", 1.8, seed=seed + 34 + k, smooth=False)
            brush(ctx, [(sx - sw * 0.6, sy), (sx, sy - 1.4), (sx + sw * 0.5, sy)], 1.0, rock_lt, seed=seed + 37 + k, alpha=0.6, pass2=False)
        brush(ctx, [(0, -52), (-2, -30), (2, 14)], 4.4, "ink", seed=seed + 3, pass2=False)
        brush(ctx, [(0, -52), (-2, -30), (2, 14)], 2.4, K.mix("umber_lt", "paper_dk", 0.32), seed=seed + 3, pass2=False)
        for k, ry in enumerate((-38, -24, -10, 4)):
            brush(ctx, [(-4, ry), (5, ry - 2)], 1.4, "umber_dk", seed=seed + 40 + k, alpha=0.7, pass2=False)
        # vòm khung gỗ chống hang
        frame = [(-40, 6), (-34, -30), (-16, -50), (16, -50), (34, -30), (40, 6)]
        outline(ctx, frame, 5.0, "ink", seed=seed + 4, closed=False, double=False)
        outline(ctx, frame, 2.8, "umber_dk", seed=seed + 5, closed=False, double=False)
        outline(ctx, [(-37, 2), (-31, -28), (-14, -47)], 1.1, "paper_sh", seed=seed + 44, alpha=0.6, closed=False, double=False)
        for k, (px, py) in enumerate(((-36, -28), (36, -28), (-42, 4), (42, 4))):
            shape(ctx, [(px - 12, py), (px, py - 7), (px + 12, py)], "cream", "ink", 1.4, seed=seed + 45 + k, smooth=False, fill_alpha=0.85)
        # nấm phát sáng nhỏ trong hang
        for k, (nx, ny) in enumerate(((-22, -6), (24, -2), (8, -12))):
            glow(ctx, nx, ny, 14, K.mix("fire_lt", "paper_lt", 0.3), 0.34, additive=True)
            blob(ctx, nx, ny, 3.0, K.mix("fire_lt", "cream", 0.4), seed=seed + 50 + k, sx=1.2, sy=0.7)
            brush(ctx, [(nx, ny + 2), (nx, ny + 7)], 1.2, "paper_sh", seed=seed + 54 + k, pass2=False)
        # dơi treo / đá nhỏ
        blob(ctx, -14, -42, 3.4, "ink_soft", seed=seed + 58, sx=1.3, sy=0.7)
    else:
        plug = [(-44, 8), (-36, -34), (-6, -48), (28, -36), (44, 6), (0, 16)]
        shape(ctx, plug, K.mix("paper_sh", "ink_fade", 0.44), "ink", 3.0, seed=seed + 6, amp=1.0)
        fill_shape(ctx, [(4, 4), (40, 4), (28, -32), (8, -44)], rock_dk, seed=seed + 60, alpha=0.5)
        hatch(ctx, [(-38, -28), (-2, 10), (-36, 6)], angle=48, spacing=4.4, width=1.0, color="ink", seed=seed + 7, alpha=0.54)
        brush(ctx, [(-30, -22), (-12, -40), (6, -42)], 1.8, rock_lt, seed=seed + 61, alpha=0.75, pass2=False)
        for k, (rx, ry) in enumerate(((-18, -8), (10, -22), (22, 0))):
            brush(ctx, [(rx, ry), (rx + 6, ry - 8), (rx + 2, ry - 14)], 1.3, "ink", seed=seed + 62 + k, alpha=0.7, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 5. BIA MỘ ĐÁ (GRAVE)
def grave(ctx, x, y, s=1.0, t=0.0, dug=False, ghost=False, seed=860):
    """Bia mộ đá rêu: mô đất, bia khắc chữ, hoa tưởng niệm; dug=đào, ghost=hồn trắng."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 7, 42, 13, 0.25)
    soil = K.mix("umber_dk", "ink", 0.24)
    soil_lt = K.mix("umber_lt", "umber", 0.35)
    stone = K.mix("paper_sh", "ink_fade", 0.30)
    stone_dk = K.mix("ink_fade", "dusk", 0.36)
    stone_lt = K.mix("paper_lt", "paper_sh", 0.35)
    if dug:
        # hố đào sâu tối + đất vung hai bên + xẻng cắm
        hole = [(-30, 12), (-20, -6), (22, -4), (34, 12), (0, 19)]
        shape(ctx, hole, "night", "ink", 2.4, seed=seed + 1)
        hatch(ctx, [(-22, 8), (10, 16), (-16, 14)], angle=26, spacing=4.4, width=0.9, color="ink_fade", seed=seed + 2, alpha=0.5)
        for k, (mx, my, mr) in enumerate(((-36, 10, 7.0), (38, 12, 7.6), (28, 17, 4.4))):
            blob(ctx, mx, my, mr, soil, seed=seed + 3 + k, points=7)
            blob(ctx, mx - mr * 0.25, my - mr * 0.3, mr * 0.32, soil_lt, seed=seed + 6 + k, alpha=0.7, points=6)
        brush(ctx, [(-44, 4), (-32, -24)], 4.0, "ink", seed=seed + 9, pass2=False)
        brush(ctx, [(-42, 2), (-33, -20)], 2.2, "umber", seed=seed + 9, pass2=False)
        shape(ctx, [(-42, -18), (-26, -26), (-24, -40), (-38, -34)], stone, "ink", 2.0, seed=seed + 10, smooth=False)
    else:
        # mô đất + viền cỏ + bia đá nghiêng
        shape(ctx, [(-32, 11), (-18, -3), (16, -4), (32, 11), (0, 18)], soil, "ink", 2.4, seed=seed + 2)
        brush(ctx, [(-26, 4), (-6, -1), (12, -2)], 1.5, soil_lt, seed=seed + 7, alpha=0.7, pass2=False)
        for k, (gx, gy) in enumerate(((-32, 6), (-24, 12), (28, 10), (34, 4))):
            brush(ctx, [(gx, gy), (gx - 3, gy - 8 + k % 2 * 2)], 1.8, "sage", seed=seed + 11 + k, pass2=False)
    ctx.save(); ctx.translate(-2, -4); ctx.rotate(-0.10)
    if not dug:
        # bia đá bo đỉnh + vân đá + gạch + highlight + dòng khắc
        stone_pts = [(-22, 4), (-20, -48), (-8, -64), (12, -62), (22, -46), (22, 4)]
        shape(ctx, stone_pts, stone, "ink", 3.0, seed=seed + 20, amp=0.8)
        fill_shape(ctx, [(6, 2), (21, 2), (21, -44), (8, -60)], stone_dk, seed=seed + 21, alpha=0.52)
        hatch(ctx, [(-18, -46), (0, 2), (-18, 2)], angle=50, spacing=4.2, width=1.0, color="ink", seed=seed + 22, alpha=0.54)
        hatch(ctx, [(8, -44), (20, -34), (20, 0), (8, 0)], angle=44, spacing=4.4, width=0.9, color="ink", seed=seed + 23, alpha=0.45)
        brush(ctx, [(-17, -52), (-5, -62), (9, -60)], 1.7, stone_lt, seed=seed + 24, alpha=0.82, pass2=False)
        blob(ctx, -8, -48, 9, "white", seed=seed + 25, alpha=0.16, sx=1.3, sy=0.5)
        # dòng khắc R.I.P + chữ thập góc
        brush(ctx, [(0, -46), (0, -18)], 2.4, "ink", seed=seed + 5, alpha=0.72, pass2=False)
        brush(ctx, [(-9, -35), (9, -35)], 2.4, "ink", seed=seed + 6, alpha=0.72, pass2=False)
        for k, (lx, ly) in enumerate(((-12, -14), (-4, -12), (5, -14), (12, -11))):
            brush(ctx, [(lx, ly), (lx + 4, ly)], 1.5, "ink", seed=seed + 26 + k, alpha=0.55, pass2=False)
        # nứt đá + rêu bám chân bia + hoa nhỏ
        brush(ctx, [(14, -58), (10, -46), (15, -36), (11, -26)], 1.3, "ink", seed=seed + 30, alpha=0.75, pass2=False)
        for k, (mx, my, mr) in enumerate(((-18, -6, 5.2), (16, -4, 5.8), (2, -2, 4.0))):
            blob(ctx, mx, my, mr, K.mix("sage_dk", "sage", 0.35), seed=seed + 31 + k, points=7, alpha=0.82)
            blob(ctx, mx - 1.4, my - 1.5, 1.4, "paper_sh", seed=seed + 34 + k, alpha=0.55)
        for k, (fx, fy) in enumerate(((-28, 2), (30, 4))):
            brush(ctx, [(fx, fy), (fx + 1, fy - 10)], 1.4, "sage_dk", seed=seed + 36 + k, pass2=False)
            blob(ctx, fx + 1, fy - 12, 3.4, K.mix("red", "paper_sh", 0.35), seed=seed + 38 + k, points=5)
            blob(ctx, fx + 0.4, fy - 12.8, 1.2, "paper_lt", seed=seed + 40 + k, alpha=0.8)
    else:
        # bia bị lệch nghiêng / đổ ngang
        stone_pts = [(-20, 2), (-18, -40), (-4, -52), (16, -46), (20, -34), (22, 2)]
        shape(ctx, stone_pts, stone, "ink", 2.8, seed=seed + 20, amp=0.9)
        hatch(ctx, [(-16, -38), (0, 2), (-16, 2)], angle=48, spacing=4.2, width=0.9, color="ink", seed=seed + 22, alpha=0.52)
        brush(ctx, [(-14, -40), (-2, -50)], 1.6, stone_lt, seed=seed + 24, alpha=0.78, pass2=False)
        brush(ctx, [(4, -40), (2, -26), (8, -16)], 1.3, "ink", seed=seed + 26, alpha=0.7, pass2=False)
    ctx.restore()
    if ghost:
        hov = math.sin(t * 3.0) * 6.0
        wisp = K.mix("paper_lt", "dusk", 0.28)
        glow(ctx, 18, -66 + hov, 46, wisp, 0.44 + 0.06 * math.sin(t * 3), additive=True)
        gh = [(18, -96 + hov), (34, -78 + hov), (32, -46 + hov), (22, -54 + hov), (14, -44 + hov), (4, -54 + hov), (2, -78 + hov)]
        shape(ctx, gh, K.mix("white", "paper_lt", 0.4), "ink_soft", 2.2, seed=seed + 10, fill_alpha=0.74, amp=0.8)
        fill_shape(ctx, [(16, -70 + hov), (30, -66 + hov), (26, -48 + hov), (14, -50 + hov)], K.mix("paper_sh", "dusk", 0.35), seed=seed + 13, alpha=0.45)
        hatch(ctx, [(8, -70 + hov), (24, -58 + hov), (10, -54 + hov)], angle=40, spacing=4.2, width=0.9, color="ink_mist", seed=seed + 14, alpha=0.45)
        blob(ctx, 13, -78 + hov, 2.6, "ink", seed=seed + 11)
        blob(ctx, 23, -78 + hov, 2.6, "ink", seed=seed + 12)
        brush(ctx, [(16, -68 + hov), (18, -64 + hov), (20, -68 + hov)], 1.4, "ink", seed=seed + 15, pass2=False)
        for k in range(3):
            u = (t * 0.5 + k * 0.33) % 1.0
            blob(ctx, 4 + k * 12, -92 - u * 22 + hov * 0.3, 2.0 - u * 0.7, "white", seed=seed + 16 + k, alpha=(1 - u) * 0.75)
    ctx.restore()


# ---------------------------------------------------------------- 6. TẢNG BĂNG MÙA ĐÔNG (MINI GLACIER)
def mini_glacier(ctx, x, y, s=1.0, seed=870):
    """Tảng băng mùa đông: tinh thể băng sắc cạnh, mặt tối, gạch bóng, highlight lấp lánh."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 8, 52, 15, 0.25)
    ice_lt = K.mix("white", "dusk", 0.26)
    ice_md = K.mix("paper_lt", "dusk", 0.30)
    ice_dk = K.mix("dusk", "ink_fade", 0.36)
    ice_hi = K.mix("white", "paper_lt", 0.5)
    # nền băng tuyết chân
    base = [(-46, 10), (-34, 2), (0, -2), (36, 2), (48, 10), (20, 15), (-22, 15)]
    shape(ctx, base, K.mix("paper_sh", "dusk", 0.22), "ink", 2.4, seed=seed, amp=0.8)
    # khối băng chính nhiều mặt cắt
    crag = [(-44, 8), (-38, -34), (-18, -26), (-4, -78), (18, -42), (34, -56), (48, 8)]
    shape(ctx, crag, ice_lt, "ink", 3.0, seed=seed + 1, smooth=False, amp=0.8)
    fill_shape(ctx, [(-42, 6), (-36, -32), (-18, -24), (-4, -74), (-4, 6)], ice_md, seed=seed + 2, alpha=0.68, smooth=False)
    fill_shape(ctx, [(6, 4), (44, 4), (33, -50), (18, -40), (16, -10)], ice_dk, seed=seed + 3, alpha=0.62, smooth=False)
    fill_shape(ctx, [(-38, -32), (-18, -24), (-4, -74), (-16, -40)], K.mix("dusk", "paper_lt", 0.3), seed=seed + 4, alpha=0.5, smooth=False)
    hatch(ctx, [(-38, -24), (-8, 4), (-36, 4)], angle=56, spacing=4.2, width=1.0, color="ink", seed=seed + 5, alpha=0.5)
    hatch(ctx, [(10, -36), (42, 4), (18, 4)], angle=48, spacing=4.6, width=0.9, color="ink", seed=seed + 6, alpha=0.46)
    hatch(ctx, [(-14, -62), (0, -30), (-14, -28)], angle=64, spacing=4.0, width=0.9, color="ink", seed=seed + 7, alpha=0.42)
    # cạnh sắc + highlight trắng + vệt xước
    brush(ctx, [(0, -72), (12, -38), (26, -10)], 2.0, ice_hi, seed=seed + 8, alpha=0.9, pass2=False)
    brush(ctx, [(-34, -30), (-32, -8)], 1.8, ice_hi, seed=seed + 9, alpha=0.85, pass2=False)
    brush(ctx, [(-8, -64), (-2, -58)], 1.5, "white", seed=seed + 10, alpha=0.9, pass2=False)
    blob(ctx, -18, -44, 12, "white", seed=seed + 11, alpha=0.2, sx=0.8, sy=1.3)
    for k, (sx, sy) in enumerate(((-22, -56), (10, -24), (32, -28))):
        brush(ctx, [(sx - 4, sy), (sx + 4, sy)], 1.4, "white", seed=seed + 12 + k, alpha=0.85, pass2=False)
        brush(ctx, [(sx, sy - 4), (sx, sy + 4)], 1.4, "white", seed=seed + 15 + k, alpha=0.85, pass2=False)
    # mảnh băng vụn chân + bóng tối chân crag
    for k, (rx, ry, r) in enumerate(((-32, 10, 5.0), (34, 11, 4.4), (14, 13, 3.2))):
        blob(ctx, rx, ry, r, ice_lt, seed=seed + 18 + k, points=5)
        outline(ctx, [(rx + (r + 1) * math.cos(a), ry + r * 0.8 * math.sin(a)) for a in [i / 8 * TAU for i in range(8)]], 1.4, "ink", seed=seed + 21 + k, closed=True, double=False)
        blob(ctx, rx - r * 0.25, ry - r * 0.3, r * 0.34, "white", seed=seed + 24 + k, alpha=0.85)
    ctx.restore()


# ---------------------------------------------------------------- 7. BỤI QUẢ MỌNG (BERRY BUSH)
def berry_bush(ctx, x, y, s=1.0, berries=True, seed=880):
    """Bụi quả mọng lá xanh sẫm nhiều lớp, chùm quả đỏ, gạch bóng & highlight."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 7, 46, 13, 0.25)
    leaf_dk = K.mix("sage_dk", "ink", 0.38)
    leaf_md = K.mix("sage", "ink", 0.26)
    leaf_lt = K.mix("sage", "paper_sh", 0.35)
    # cành gỗ thấp + lá nền
    for k, (ax, ay) in enumerate(((-18, -4), (0, -8), (18, -4))):
        brush(ctx, [(ax * 0.4, 6), (ax, ay - 18)], 4.0, "ink", seed=seed + 40 + k, pass2=False)
        brush(ctx, [(ax * 0.4, 6), (ax, ay - 18)], 2.2, K.mix("umber_dk", "ink", 0.25), seed=seed + 40 + k, pass2=False)
    mound = [(44 * math.cos(a) * (1 + 0.08 * math.sin(a * 7)), -22 + 29 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, mound, leaf_dk, "ink", 3.0, seed=seed, amp=1.2)
    fill_shape(ctx, [(4, -46), (36, -30), (34, -6), (2, -6)], leaf_md, seed=seed + 1, alpha=0.62)
    hatch(ctx, [(-36, -26), (-4, 2), (-32, 0)], angle=48, spacing=4.4, width=1.0, color="ink", seed=seed + 2, alpha=0.52)
    # chùm lá chồng lớp + gân lá
    for k, (lx, ly, ang, L) in enumerate(((-26, -34, -0.7, 22), (-10, -48, -0.2, 22), (12, -48, 0.3, 22), (28, -34, 0.8, 20), (-34, -16, -1.1, 18), (34, -16, 1.1, 18), (0, -30, 0.0, 20))):
        ctx.save(); ctx.translate(lx, ly); ctx.rotate(ang)
        leaf = [(0, 2), (-9, -L * 0.5), (0, -L), (9, -L * 0.5)]
        shape(ctx, leaf, leaf_md if k % 2 else leaf_dk, "ink", 2.0, seed=seed + 46 + k, amp=0.8)
        brush(ctx, [(0, 0), (0, -L * 0.86)], 1.1, leaf_lt, seed=seed + 54 + k, alpha=0.75, pass2=False)
        brush(ctx, [(-4, -L * 0.42), (0, -L * 0.56), (4, -L * 0.42)], 0.9, "ink", seed=seed + 62 + k, alpha=0.55, pass2=False)
        ctx.restore()
    brush(ctx, [(-30, -32), (-14, -44), (6, -48)], 2.2, leaf_lt, seed=seed + 70, alpha=0.8, pass2=False)
    blob(ctx, -12, -34, 16, "white", seed=seed + 71, alpha=0.14, sx=1.5, sy=0.5)
    if berries:
        # chùm quả mọng đỏ trầm có cuống + đốm sáng
        for k, (bx, by, r) in enumerate(((-20, -30, 5.6), (-8, -16, 5.2), (12, -34, 5.8), (24, -18, 5.4), (4, -10, 5.0), (-26, -12, 5.0), (16, -8, 4.4))):
            brush(ctx, [(bx, by - r), (bx + 2, by - r - 5)], 1.3, "ink", seed=seed + 72 + k, pass2=False)
            blob(ctx, bx, by, r + 1.2, "ink", seed=seed + 80 + k)
            blob(ctx, bx, by, r, K.mix("red", "red_dk", 0.26), seed=seed + 81 + k)
            fill_shape(ctx, [(bx + 1, by + 1), (bx + r * 0.8, by + 1), (bx + r * 0.4, by + r * 0.8)], K.mix("red_dk", "ink", 0.3), seed=seed + 84 + k, alpha=0.5)
            blob(ctx, bx - r * 0.34, by - r * 0.36, r * 0.32, "paper_lt", seed=seed + 88 + k, alpha=0.88)
    else:
        for k, (bx, by) in enumerate(((-20, -26), (10, -34), (22, -14), (-6, -12))):
            blob(ctx, bx, by, 3.0, "ink", seed=seed + 72 + k, alpha=0.65)
            blob(ctx, bx - 0.8, by - 0.8, 1.0, "paper_sh", seed=seed + 76 + k, alpha=0.55)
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
    fill_shape(ctx, [(2, -44 + bob), (16, -44 + bob), (14, -26 + bob), (0, -18 + bob)], K.mix("red_dk", "ink", 0.28), seed=seed + 50, alpha=0.55)
    brush(ctx, [(6, -42 + bob), (10, -30 + bob)], 1.6, K.mix("skin_sh", "red_dk", 0.4), seed=seed + 51, alpha=0.7, pass2=False)
    brush(ctx, [(0, -30 + bob), (2, -20 + bob)], 1.2, K.mix("red_dk", "ink", 0.3), seed=seed + 52, alpha=0.6, pass2=False)
    hatch(ctx, [(-18, -46 + bob), (-2, -26 + bob), (-16, -28 + bob)], angle=45, spacing=4.2, width=0.9, color="ink", seed=seed + 3, alpha=0.45)
    head = [(20 * math.cos(a), -74 + bob + 18 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]]
    shape(ctx, head, sk, "ink", 2.8, seed=seed + 4)
    for ex, dx in ((-14, -10), (14, 10)):
        shape(ctx, [(ex - 4, -84 + bob), (ex + dx, -102 + bob), (ex + 6, -86 + bob)], sk, "ink", 2.2, seed=seed + 10 + ex, smooth=False)
    blob(ctx, 12, -70 + bob, 9.5, K.mix("paper_lt", "skin", 0.50), seed=seed + 5, sx=1.1, sy=0.8)
    blob(ctx, 15, -70 + bob, 2.0, "ink", seed=seed + 6)
    blob(ctx, 6, -80 + bob, 3.0, "white", seed=seed + 7)
    blob(ctx, 7.5, -80 + bob, 1.5, "ink", seed=seed + 8)
    brush(ctx, [(9, -79 + bob), (15, -75 + bob)], 1.8, K.mix("red_dk", "ink", 0.3), seed=seed + 53, pass2=False)
    brush(ctx, [(8, -77 + bob), (14, -73 + bob)], 1.2, K.mix("red_dk", "ink", 0.3), seed=seed + 54, pass2=False)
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
    fill_shape(ctx, [(-14, -42), (0, -30), (14, -32), (10, -44)], K.mix("paper_dk", "umber_lt", 0.5), seed=seed + 60, alpha=0.6)
    brush(ctx, [(0, -40), (2, -28)], 1.4, "paper_sh", seed=seed + 61, alpha=0.75, pass2=False)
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
        brush(ctx, [(tx - 2.5, -66), (tx - 5, -60)], 1.1, "ink", seed=seed + 21 + tx, alpha=0.6, pass2=False)
    brush(ctx, [(2, -52), (0, -60)], 1.4, "ink", seed=seed + 70, alpha=0.55, pass2=False)
    brush(ctx, [(0, -52), (-2, -58)], 1.4, "ink", seed=seed + 71, alpha=0.55, pass2=False)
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
    fill_shape(ctx, [(-28, -30), (0, -26), (28, -30), (26, -4)], K.mix("dusk_dk", "sage_dk", 0.5), seed=seed + 45, alpha=0.6)
    kilt = [(-32, -32), (32, -32), (34, -4), (-34, -4)]
    shape(ctx, kilt, K.mix("dusk_dk", "sage_dk", 0.42), "ink", 2.4, seed=seed + 2, smooth=False)
    for kx in (-16, 0, 16):
        brush(ctx, [(kx, -30), (kx, -6)], 1.4, "cream", seed=seed + 10 + kx, alpha=0.55, pass2=False)
    # đầu + cặp ngà dài + kính 1 mắt rõ nét + mũ nồi Tam o' Shanter + ống tiêu!
    shape(ctx, [(22 * math.cos(a), -76 + 19 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]], sk, "ink", 2.8, seed=seed + 3)
    brush(ctx, [(10, -76), (16, -70)], 1.6, "white", seed=seed + 46, alpha=0.8, pass2=False)
    brush(ctx, [(-12, -74), (-18, -68)], 1.4, "white", seed=seed + 47, alpha=0.75, pass2=False)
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
    fill_shape(ctx, [(4, -42), (18, -32), (14, -14), (2, -20)], K.mix(c, "ink", 0.2), seed=seed + 60, alpha=0.55)
    brush(ctx, [(-28, -40), (-22, -30)], 1.8, "cream", seed=seed + 61, alpha=0.7, pass2=False)
    brush(ctx, [(20, -40), (28, -34)], 1.8, "cream", seed=seed + 62, alpha=0.7, pass2=False)
    hatch(ctx, [(-40, -48), (-2, -16), (-34, -18)], angle=46, spacing=4.6, width=1.0, color="ink", seed=seed + 3, alpha=0.52)
    # vòi dài uốn + tai lớn + sừng trắng ngắn
    trunk = [(38, -56), (62, -46), (72, -26), (62, -14)]
    brush(ctx, trunk, 15.0, "ink", seed=seed + 4, taper_end=0.55, pass2=False)
    brush(ctx, trunk, 10.0, c, seed=seed + 4, taper_end=0.55, pass2=False)
    shape(ctx, [(16, -74), (-6, -88), (2, -52), (20, -56)], K.mix(c, "ink", 0.12), "ink", 2.4, seed=seed + 5)
    brush(ctx, [(32, -68), (44, -90)], 6.5, "cream", seed=seed + 6, taper_end=0.25, pass2=False)
    blob(ctx, 30, -56, 3.8, "white", seed=seed + 7)
    blob(ctx, 31.5, -56, 1.8, "ink", seed=seed + 8)
    blob(ctx, 30.5, -56.8, 1.2, "white", seed=seed + 65, alpha=0.9)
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
    for k, (rx, ry) in enumerate(((-20, -4), (0, -2), (20, -4))):
        blob(ctx, rx, ry, 2.0, "ink", seed=seed + 70 + k)
    # đầu ngựa quân cờ vua đồng thau + mũi nhọn + mắt đỏ
    neck = [(-16, -26), (-20, -76), (4, -104), (36, -80), (14, -66), (22, -26)]
    shape(ctx, neck, iron, "ink", 3.0, seed=seed + 2)
    brush(ctx, [(6, -40), (16, -30)], 1.6, "paper_sh", seed=seed + 71, alpha=0.8, pass2=False)
    brush(ctx, [(-16, -34), (-8, -26)], 1.2, "paper_sh", seed=seed + 72, alpha=0.75, pass2=False)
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

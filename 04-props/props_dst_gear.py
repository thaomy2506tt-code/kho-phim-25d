# -*- coding: utf-8 -*-
"""props_dst_gear — 12 vũ khí, công cụ & trang bị sinh tồn chuẩn woodcut Tập 01–02.

Không trùng bất kỳ hàm nào trong props.py / props_v3.py / props_ep02.py / props_dst_lib*.py.
Dùng cho toast vật phẩm, cảnh chế tạo, icon Sổ Tay và cầm tay (Tập 03 -> Tập 50).

Chạy trực tiếp file để xuất bảng QA vào $TMPDIR/kb_qa/props_dst_gear_qa.png.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07-render"))
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, hatch, blob, glow, PAL
import cairo

TAU = math.tau


def _rad_shadow(ctx, x, y, rx, ry, a=0.22):
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, ry / max(1e-3, rx))
    g = cairo.RadialGradient(0, 0, 0, 0, 0, rx)
    g.add_color_stop_rgba(0, 0.09, 0.08, 0.07, a)
    g.add_color_stop_rgba(0.68, 0.09, 0.08, 0.07, a * 0.52)
    g.add_color_stop_rgba(1, 0.09, 0.08, 0.07, 0.0)
    ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU); ctx.set_source(g); ctx.fill(); ctx.restore()


def spear(ctx, x, y, s=1.0, ang=-0.65, seed=701):
    """Giáo đá lửa đầu nhọn + dây thừng quấn."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    wood_c = K.mix("umber", "umber_dk", 0.30)
    brush(ctx, [(-56, 0), (34, 0)], 9.5, "ink", seed=seed, amp=0.5, pass2=False)
    brush(ctx, [(-56, 0), (34, 0)], 5.6, wood_c, seed=seed, amp=0.4, pass2=False)
    brush(ctx, [(-52, -1.6), (26, -1.6)], 1.2, "paper_lt", seed=seed + 1, alpha=0.48, pass2=False)
    # đầu giáo đá lửa nhọn + hatch mặt dưới
    tip = [(24, -10), (66, 0), (24, 10), (30, 0)]
    shape(ctx, tip, K.mix("paper_sh", "ink_fade", 0.36), "ink", 2.4, seed=seed + 2, smooth=False)
    hatch(ctx, [(28, 1), (58, 0), (26, 8)], angle=28, spacing=3.8, width=0.8, color="ink", seed=seed + 3, alpha=0.52)
    brush(ctx, [(30, -6), (56, -1)], 1.2, "paper_lt", seed=seed + 4, alpha=0.62, pass2=False)
    # vòng dây buộc cổ giáo
    for ox in (20, 24, 28):
        brush(ctx, [(ox, -6), (ox, 6)], 2.2, "paper_dk", seed=seed + 10 + ox, pass2=False)
    ctx.restore()


def hambat(ctx, x, y, s=1.0, ang=-0.55, seed=710):
    """Đùi Heo ướp muối (vũ khí đánh mạnh giữa game, hỏng dần theo ngày)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    # xương cầm bên trái
    brush(ctx, [(-54, 0), (-12, 0)], 11.5, "ink", seed=seed, amp=0.5, pass2=False)
    brush(ctx, [(-54, 0), (-12, 0)], 7.2, "cream", seed=seed, amp=0.4, pass2=False)
    for oy in (-6, 6):
        blob(ctx, -56, oy, 6.2, "cream", seed=seed + 10 + oy)
        outline(ctx, [(-56 + 6.2 * math.cos(a), oy + 6.2 * math.sin(a)) for a in [i / 10 * TAU for i in range(10)]], 2.0, "ink", seed=seed + 15 + oy, closed=True, double=False)
    # khối thịt đùi heo dày màu đỏ trầm woodcut
    ham = [(-18, -12), (4, -28), (38, -26), (56, -10), (54, 14), (32, 28), (-4, 24), (-18, 12)]
    shape(ctx, ham, K.mix("red_dk", "umber", 0.34), "ink", 2.8, seed=seed + 2, amp=0.7)
    hatch(ctx, [(-8, 8), (50, 8), (34, 24), (-2, 20)], angle=36, spacing=4.2, width=0.9, color="ink", seed=seed + 3, alpha=0.52)
    # mặt cắt hồng nhạt & vòng xương trắng ở đầu to
    cut = [(44 + 12 * math.cos(a), 1 + 19 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]]
    shape(ctx, cut, K.mix("red", "paper_sh", 0.42), "ink", 2.2, seed=seed + 4)
    blob(ctx, 44, 1, 5.2, "cream", seed=seed + 5)
    brush(ctx, [(2, -22), (34, -22)], 1.4, "paper_lt", seed=seed + 6, alpha=0.48, pass2=False)
    ctx.restore()


def tentacle_spike(ctx, x, y, s=1.0, ang=-0.65, seed=720):
    """Gai Xúc Tu tím sẫm đầm lầy."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    c = K.mix("dusk_dk", "red_dk", 0.34)
    shaft = [(-52, 6), (-14, 10), (26, 7), (62, 0), (26, -7), (-14, -10), (-52, -6)]
    shape(ctx, shaft, c, "ink", 2.6, seed=seed, amp=0.6)
    hatch(ctx, [(-44, 2), (48, 2), (24, 6), (-44, 6)], angle=30, spacing=4.0, width=0.9, color="ink", seed=seed + 1, alpha=0.55)
    for tx, sy in ((-22, -1), (0, 1), (16, -1), (32, 1), (42, -1)):
        shape(ctx, [(tx - 4, sy * 7), (tx + 3, sy * 20), (tx + 7, sy * 6)], "cream", "ink", 1.8, seed=seed + 10 + tx, smooth=False)
    brush(ctx, [(-42, -4), (30, -5)], 1.2, "paper_sh", seed=seed + 2, alpha=0.48, pass2=False)
    ctx.restore()


def dark_sword(ctx, x, y, s=1.0, t=0.0, ang=-0.65, seed=730):
    """Kiếm Bóng Tối khói đen lưỡi lượn rùng rợn."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    glow(ctx, 20, 0, 58, K.mix("dusk", "ink", 0.3), 0.36 + 0.08 * math.sin(t * 7), additive=True)
    # cán gỗ quấn đai + chắn tay gai
    brush(ctx, [(-56, 0), (-22, 0)], 9.0, "ink", seed=seed, amp=0.5, pass2=False)
    brush(ctx, [(-52, 0), (-26, 0)], 5.0, K.mix("umber_dk", "ink", 0.35), seed=seed + 1, amp=0.4, pass2=False)
    for wx in (-48, -42, -36, -30):
        brush(ctx, [(wx, -4), (wx + 3, 4)], 1.5, "paper_sh", seed=seed + 60 + wx, alpha=0.62, pass2=False)
    shape(ctx, [(-24, -18), (-15, -8), (-15, 8), (-24, 18), (-10, 8), (-10, -8)], K.mix("ink_soft", "dusk_dk", 0.35), "ink", 2.2, seed=seed + 2, smooth=False)
    shape(ctx, [(-24, -16), (-34, -24), (-17, -12)], "ink_soft", "ink", 1.6, seed=seed + 64, smooth=False)
    shape(ctx, [(-24, 16), (-34, 24), (-17, 12)], "ink_soft", "ink", 1.6, seed=seed + 65, smooth=False)
    blob(ctx, -56, 0, 4.0, K.mix("dusk_dk", "ink", 0.35), seed=seed + 66)
    outline(ctx, [(-56 + 4.2 * math.cos(a), 4.2 * math.sin(a)) for a in [i / 10 * TAU for i in range(10)]], 1.8, "ink", seed=seed + 67, closed=True, double=False)
    # lưỡi hắc ám gợn sóng khói
    blade = [(-12, -10), (14, -12), (36, -7), (70, 0), (36, 9), (10, 13), (-12, 10)]
    shape(ctx, blade, K.mix("night", "dusk_dk", 0.28), "ink", 2.8, seed=seed + 3, amp=0.9)
    fill_shape(ctx, [(-6, 1), (30, -3), (64, 0), (30, 9), (8, 11)], "night", seed=seed + 68, alpha=0.6)
    hatch(ctx, [(-8, 3), (58, 0), (12, 11)], angle=32, spacing=4.2, width=1.0, color="ink", seed=seed + 4, alpha=0.55)
    hatch(ctx, [(4, -9), (44, -4), (14, -2)], angle=-18, spacing=4.6, width=0.9, color="ink", seed=seed + 69, alpha=0.45)
    brush(ctx, [(-6, -6), (26, -8), (52, -3)], 1.8, K.mix("dusk", "paper_lt", 0.45), seed=seed + 5, alpha=0.82, pass2=False)
    blob(ctx, 14, -2, 9, "white", seed=seed + 70, alpha=0.13, sx=2.2, sy=0.45)
    # cổ ngữ khắc dọc lưỡi + vệt nứt sáng
    for k, (gx, gy) in enumerate(((14, -2), (26, 0), (40, 0))):
        brush(ctx, [(gx - 3, gy - 3), (gx + 3, gy + 3)], 1.4, K.mix("dusk", "paper_sh", 0.35), seed=seed + 71 + k, alpha=0.75, pass2=False)
        brush(ctx, [(gx + 3, gy - 3), (gx - 1, gy + 3)], 1.4, K.mix("dusk", "paper_sh", 0.35), seed=seed + 74 + k, alpha=0.75, pass2=False)
    # khói đen cuộn
    for k in range(4):
        u = ((t * 0.9 + k * 0.25) % 1.0)
        blob(ctx, 4 + k * 15 + math.sin(t * 3 + k) * 4, -12 - u * 20, 4.2 + u * 4.5, K.mix("ink_soft", "dusk_dk", 0.3), seed=seed + 20 + k, alpha=(1 - u) * 0.44)
    ctx.restore()


def lantern(ctx, x, y, s=1.0, t=0.0, lit=True, seed=740):
    """Đèn Lồng Quả Đèn dùng trong hang động & đêm mưa."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s * 1.28, s * 1.28)
    _rad_shadow(ctx, 0, 8, 24, 7, 0.22)
    # quai sắt cong trên (outline thay raw arc)
    handle = [(-15, -44), (-13, -56), (-6, -62), (0, -64), (6, -62), (13, -56), (15, -44)]
    outline(ctx, handle, 4.2, "ink", seed=seed + 20, closed=False, double=False)
    outline(ctx, handle, 1.8, K.mix("paper_sh", "umber_lt", 0.35), seed=seed + 21, closed=False, double=False)
    lb_c = K.mix("paper_lt", "dusk", 0.26)
    lb_lt = K.mix("white", "paper_lt", 0.48)
    if lit:
        glow(ctx, 0, -24, 50, lb_c, 0.34 + 0.06 * math.sin(t * 6), additive=True)
    # đế & nắp đồng có viền + highlight
    brass = K.mix("umber_lt", "fire", 0.34)
    brass_dk = K.mix("umber", "umber_dk", 0.35)
    shape(ctx, [(-20, 6), (20, 6), (16, -4), (-16, -4)], brass, "ink", 2.4, seed=seed, smooth=False)
    fill_shape(ctx, [(4, 5), (18, 5), (15, -3), (4, -3)], brass_dk, seed=seed + 22, alpha=0.55, smooth=False)
    hatch(ctx, [(2, 4), (17, 4), (15, -2)], angle=40, spacing=3.8, width=0.9, color="ink", seed=seed + 23, alpha=0.5)
    brush(ctx, [(-16, 3), (-8, 2), (0, 2)], 1.3, "paper_lt", seed=seed + 24, alpha=0.72, pass2=False)
    shape(ctx, [(-18, -42), (18, -42), (10, -54), (-10, -54)], brass, "ink", 2.4, seed=seed + 1, smooth=False)
    fill_shape(ctx, [(2, -43), (17, -43), (10, -53), (2, -53)], brass_dk, seed=seed + 25, alpha=0.5, smooth=False)
    hatch(ctx, [(4, -44), (16, -44), (9, -52)], angle=50, spacing=3.8, width=0.9, color="ink", seed=seed + 26, alpha=0.5)
    brush(ctx, [(-15, -46), (-6, -52)], 1.3, "paper_lt", seed=seed + 27, alpha=0.75, pass2=False)
    blob(ctx, 0, -58, 3.4, "ink", seed=seed + 28)
    blob(ctx, -1, -59, 1.2, "paper_lt", seed=seed + 29, alpha=0.8)
    # bóng kính chứa Quả Đèn
    glass = [(-15, -4), (-19, -24), (-15, -42), (15, -42), (19, -24), (15, -4)]
    shape(ctx, glass, K.mix("paper_lt", "dusk", 0.18) if lit else "paper_sh", "ink", 3.0, seed=seed + 2, fill_alpha=0.95 if lit else 0.78)
    fill_shape(ctx, [(8, -6), (18, -22), (14, -40), (7, -40), (13, -22)], K.mix("paper_sh", "dusk", 0.3), seed=seed + 30, alpha=0.45)
    hatch(ctx, [(8, -8), (17, -24), (13, -40), (7, -36)], angle=62, spacing=3.9, width=0.9, color="ink", seed=seed + 31, alpha=0.42)
    if lit:
        blob(ctx, 0, -24, 10.5, lb_c, seed=seed + 3, alpha=0.85)
        blob(ctx, -2.4, -27, 4.6, lb_lt, seed=seed + 4, alpha=0.95)
        outline(ctx, [(10.8 * math.cos(a), -24 + 10.8 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 1.6, "ink_mist", seed=seed + 32, alpha=0.6, closed=True, double=False)
        # dây tóc + tia sáng lấp lánh
        brush(ctx, [(-4, -17), (0, -23), (4, -17)], 1.2, "ink", seed=seed + 33, alpha=0.6, pass2=False)
        for k, (sx, sy) in enumerate(((-12, -36), (13, -10))):
            blob(ctx, sx, sy, 1.6, "white", seed=seed + 34 + k, points=4, alpha=0.9)
    else:
        fill_shape(ctx, [(-10, -8), (-3, -10), (2, -36), (-8, -38)], K.mix("paper_sh", "dusk_dk", 0.35), seed=seed + 35, alpha=0.5)
    # nan bảo vệ + đinh tán
    for ox in (-10, 10):
        brush(ctx, [(ox, -4), (ox, -42)], 2.2, "ink", seed=seed + 10 + ox, pass2=False)
        brush(ctx, [(ox - 0.5, -8), (ox - 0.5, -38)], 0.8, "paper_sh", seed=seed + 12 + ox, alpha=0.55, pass2=False)
    for rx in (-14, 14):
        blob(ctx, rx, -40, 1.6, "paper_lt", seed=seed + 36 + rx, alpha=0.76)
    brush(ctx, [(-15, -28), (-16, -14), (-13, -6)], 1.5, "paper_lt", seed=seed + 38, alpha=0.82, pass2=False)
    ctx.restore()


def miner_hat(ctx, x, y, s=1.0, t=0.0, lit=True, seed=750):
    """Mũ Thợ Mỏ có đèn đội đầu rọi tia sáng."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    beam_c = K.mix("paper_lt", "dusk", 0.22)
    if lit:
        # chùm tia sáng mềm bằng nhiều lớp polygon alpha giảm dần (không raw cairo)
        fill_shape(ctx, [(28, -30), (126, -62), (126, 14), (28, -18)], beam_c, seed=seed + 90, alpha=0.12)
        fill_shape(ctx, [(28, -28), (112, -48), (112, 4), (28, -20)], beam_c, seed=seed + 91, alpha=0.12)
        fill_shape(ctx, [(28, -26), (90, -38), (90, -6), (28, -22)], K.mix("white", "paper_lt", 0.5), seed=seed + 92, alpha=0.14)
        glow(ctx, 28, -24, 50, beam_c, 0.55 + 0.06 * math.sin(t * 7), additive=True)
    brass = K.mix("umber_lt", "fire", 0.34)
    brass_dk = K.mix("umber", "umber_dk", 0.35)
    # vòm mũ đồng + mảng tối + gạch bóng + nếp khâu
    dome = [(-32 * math.cos(i / 14 * math.pi), -4 - 30 * math.sin(i / 14 * math.pi)) for i in range(15)]
    dome += [(36, 0), (-36, 0)]
    shape(ctx, dome, brass, "ink", 3.0, seed=seed, amp=0.6)
    fill_shape(ctx, [(8, -4), (18, -30), (34, -4)], brass_dk, seed=seed + 93, alpha=0.5)
    hatch(ctx, [(-30, -4), (-4, -30), (-4, -2)], angle=46, spacing=4.2, width=1.0, color="ink", seed=seed + 1, alpha=0.52)
    hatch(ctx, [(10, -6), (22, -24), (34, -4)], angle=54, spacing=4.4, width=0.9, color="ink", seed=seed + 94, alpha=0.45)
    brush(ctx, [(-22, -22), (-8, -30), (8, -30)], 1.8, "paper_lt", seed=seed + 2, alpha=0.8, pass2=False)
    blob(ctx, -12, -20, 10, "white", seed=seed + 95, alpha=0.16, sx=1.5, sy=0.5)
    for k, (sx, sy) in enumerate(((-20, -12), (-8, -22), (4, -24))):
        blob(ctx, sx, sy, 1.4, K.mix("paper_sh", "umber_lt", 0.4), seed=seed + 96 + k, alpha=0.75)
    # vành mũ + đinh tán + quai da
    shape(ctx, [(-42, 0), (42, 0), (38, 8), (-38, 8)], K.mix("umber", "umber_dk", 0.32), "ink", 2.6, seed=seed + 3, smooth=False)
    hatch(ctx, [(10, 1), (40, 1), (37, 7), (10, 7)], angle=8, spacing=3.9, width=0.9, color="ink", seed=seed + 97, alpha=0.5)
    brush(ctx, [(-36, 2), (-16, 2), (6, 2)], 1.4, "paper_sh", seed=seed + 98, alpha=0.68, pass2=False)
    # đèn pha trước có giá đỡ + ốc + chóa sáng
    shape(ctx, [(14, -34), (34, -34), (34, -14), (14, -14)], K.mix("ink_fade", "ink", 0.36), "ink", 2.4, seed=seed + 4, smooth=False)
    brush(ctx, [(16, -32), (32, -32)], 1.2, "paper_sh", seed=seed + 99, alpha=0.65, pass2=False)
    for rx, ry in ((17, -31), (31, -31), (17, -17), (31, -17)):
        blob(ctx, rx, ry, 1.5, brass, seed=seed + 100 + rx + ry)
        blob(ctx, rx - 0.5, ry - 0.5, 0.6, "white", seed=seed + 104 + rx + ry, alpha=0.8)
    blob(ctx, 33, -24, 7.0, "ink", seed=seed + 5)
    blob(ctx, 33, -24, 5.4, "paper_lt" if lit else "paper_sh", seed=seed + 6)
    blob(ctx, 34.4, -25.4, 2.0, "white", seed=seed + 108, alpha=0.9 if lit else 0.4)
    if lit:
        for k in range(3):
            u = (t * 0.7 + k * 0.33) % 1.0
            blob(ctx, 58 + k * 22, -30 + k * 6 - u * 8, 1.6, "paper_lt", seed=seed + 110 + k, alpha=(1 - u) * 0.7)
    # quai da rủ hai bên
    outline(ctx, [(-34, 6), (-42, 18), (-30, 24), (-8, 12)], 2.4, "ink", seed=seed + 120, closed=False, double=False)
    ctx.restore()


def beefalo_hat(ctx, x, y, s=1.0, seed=760):
    """Mũ Lông Bò sừng ấm nhất mùa Đông (+240 cách nhiệt!)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fur = K.mix("umber_dk", "ink", 0.24)
    # cặp sừng cong hai bên có viền mực
    for side in (-1, 1):
        brush(ctx, [(side * 22, -22), (side * 46, -42), (side * 38, -68)], 12.0, "ink", seed=seed + side, taper_end=0.22, pass2=False)
        brush(ctx, [(side * 22, -22), (side * 46, -42), (side * 38, -68)], 7.2, "paper_sh", seed=seed + side, taper_end=0.22, pass2=False)
    cap = [(-38, 6), (-42, -14), (-28, -36), (0, -40), (28, -36), (42, -14), (38, 6), (28, 22), (20, 8), (-20, 8), (-28, 22)]
    shape(ctx, cap, fur, "ink", 3.0, seed=seed + 4, amp=1.0)
    hatch(ctx, [(-34, -18), (-2, 4), (-32, 4)], angle=50, spacing=4.4, width=1.0, color="ink", seed=seed + 5, alpha=0.58)
    for fx, fy in ((-16, -24), (2, -28), (18, -22), (-10, -8), (12, -10)):
        brush(ctx, [(fx, fy), (fx - 5, fy + 10)], 1.6, "umber_lt", seed=seed + 10 + fx, alpha=0.38, pass2=False)
    ctx.restore()


def umbrella(ctx, x, y, s=1.0, ang=-0.25, seed=770):
    """Ô che mưa vá mảnh mùa Xuân (kháng mưa 90%)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    # cán gỗ + tay cầm móc chữ J
    brush(ctx, [(0, -46), (0, 38)], 5.6, "ink", seed=seed, pass2=False)
    brush(ctx, [(0, -46), (0, 38)], 3.2, K.mix("umber_dk", "umber", 0.4), seed=seed + 1, pass2=False)
    brush(ctx, [(0, 38), (-4, 48), (-14, 46), (-14, 38)], 4.0, "ink", seed=seed + 2, pass2=False)
    # vòm vải đỏ trầm + 1 múi xám vá
    canopy = [(-52 * math.cos(i / 14 * math.pi), -4 - 36 * math.sin(i / 14 * math.pi)) for i in range(15)]
    canopy += [(34, -10), (16, -2), (0, -10), (-16, -2), (-34, -10)]
    shape(ctx, canopy, K.mix("red_dk", "ink", 0.22), "ink", 2.8, seed=seed + 3, amp=0.6)
    fill_shape(ctx, [(-16, -3), (0, -39), (16, -3), (0, -10)], K.mix("paper_sh", "ink_fade", 0.32), seed=seed + 4, alpha=0.72, smooth=False)
    hatch(ctx, [(16, -30), (48, -6), (18, -6)], angle=46, spacing=4.4, width=0.9, color="ink", seed=seed + 5, alpha=0.52)
    brush(ctx, [(-44, -8), (-22, -30), (-4, -36)], 1.4, "paper_lt", seed=seed + 6, alpha=0.55, pass2=False)
    ctx.restore()


def chester_eyebone(ctx, x, y, s=1.0, t=0.0, ang=-0.4, seed=780):
    """Xương Mắt gọi Hòm Sống Chester đi theo."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    brush(ctx, [(0, 42), (0, -18)], 9.5, "ink", seed=seed, pass2=False)
    brush(ctx, [(0, 42), (0, -18)], 5.6, "cream", seed=seed + 1, pass2=False)
    for ox in (-7, 7):
        blob(ctx, ox, 44, 6.2, "cream", seed=seed + 10 + ox)
        outline(ctx, [(ox + 6.2 * math.cos(a), 44 + 6.2 * math.sin(a)) for a in [i / 10 * TAU for i in range(10)]], 2.0, "ink", seed=seed + 15 + ox, closed=True, double=False)
    # hốc xương ôm con mắt chớp nhìn quanh!
    sock = [(22 * math.cos(a), -24 + 20 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]]
    shape(ctx, sock, "cream", "ink", 2.8, seed=seed + 4)
    hatch(ctx, [(-18, -24), (2, -6), (-14, -8)], angle=44, spacing=4.0, width=0.9, color="ink", seed=seed + 5, alpha=0.38)
    look = math.sin(t * 1.8) * 3.5
    blob(ctx, 0, -24, 13.5, "white", seed=seed + 6)
    outline(ctx, [(13.5 * math.cos(a), -24 + 13.5 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]], 2.2, "ink", seed=seed + 7, closed=True, double=False)
    blob(ctx, look, -24, 5.5, "fire_dk", seed=seed + 8)
    blob(ctx, look, -24, 2.8, "ink", seed=seed + 9)
    blob(ctx, look - 2, -26, 1.8, "white", seed=seed + 20)
    ctx.restore()


def bug_net(ctx, x, y, s=1.0, ang=-0.6, seed=790):
    """Vợt bắt bướm / bắt ong làm Sáp & Mật."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    # cán gỗ + đai quấn + highlight
    brush(ctx, [(-54, 0), (6, 0)], 9.0, "ink", seed=seed, amp=0.5, pass2=False)
    brush(ctx, [(-52, 0), (4, 0)], 5.2, K.mix("umber", "umber_dk", 0.30), seed=seed + 1, amp=0.4, pass2=False)
    for ox in (-44, -34, -24, -14):
        brush(ctx, [(ox, -3.4), (ox + 3, 3.4)], 1.5, "paper_sh", seed=seed + 40 + ox, alpha=0.6, pass2=False)
    brush(ctx, [(-48, -1.6), (2, -1.6)], 1.2, "paper_lt", seed=seed + 41, alpha=0.65, pass2=False)
    blob(ctx, -56, 0, 4.2, K.mix("umber_dk", "ink", 0.3), seed=seed + 42)
    outline(ctx, [(-56 + 4.4 * math.cos(a), 4.4 * math.sin(a)) for a in [i / 10 * TAU for i in range(10)]], 1.8, "ink", seed=seed + 43, closed=True, double=False)
    # lưới vải mỏng có gạch chéo 2 chiều đều + viền vải
    net = [(12, -2), (24, -26), (58, -18), (72, 6), (46, 26), (16, 16)]
    shape(ctx, net, K.mix("cream", "paper_lt", 0.35), "ink", 2.4, seed=seed + 2, fill_alpha=0.76)
    hatch(ctx, net, angle=36, spacing=4.4, width=1.0, color="ink", seed=seed + 3, alpha=0.5)
    hatch(ctx, net, angle=-54, spacing=4.4, width=1.0, color="ink", seed=seed + 4, alpha=0.48)
    fill_shape(ctx, [(40, 16), (68, 6), (46, 22)], K.mix("paper_sh", "dusk", 0.25), seed=seed + 44, alpha=0.45)
    brush(ctx, [(28, -22), (54, -16)], 1.4, "paper_lt", seed=seed + 45, alpha=0.75, pass2=False)
    for k, (sx, sy) in enumerate(((30, -2), (44, 0), (56, 4))):
        blob(ctx, sx, sy, 1.3, "ink_mist", seed=seed + 46 + k, alpha=0.6)
    # vòng khung miệng vợt + khâu dây
    outline(ctx, [(12 + 16 * math.cos(a), 2 + 20 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]], 3.4, "ink", seed=seed + 5, closed=True, double=False)
    outline(ctx, [(12 + 16 * math.cos(a), 2 + 20 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]], 1.4, K.mix("umber_lt", "paper_sh", 0.35), seed=seed + 6, closed=True, double=False)
    for k in range(4):
        a = 0.5 + k * 0.65
        blob(ctx, 12 + 16 * math.cos(a), 2 + 20 * math.sin(a), 1.5, "paper_lt", seed=seed + 50 + k, alpha=0.7)
    ctx.restore()


def fishing_rod(ctx, x, y, s=1.0, t=0.0, seed=800):
    """Cần câu tre cong + dây câu & phao đỏ."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rod = [(-44, 34), (-10, 6), (26, -34), (48, -42)]
    brush(ctx, rod, 7.8, "ink", seed=seed, pass2=False)
    brush(ctx, rod, 4.2, K.mix("sage", "umber_lt", 0.42), seed=seed + 1, pass2=False)
    # đốt tre + gạch bóng + highlight thân cần
    for k, (nx, ny) in enumerate(((-26, 18), (-6, 0), (14, -22), (34, -38))):
        brush(ctx, [(nx - 2, ny - 2.5), (nx + 2, ny + 2.5)], 1.6, "ink", seed=seed + 20 + k, alpha=0.65, pass2=False)
    hatch(ctx, [(4, -6), (34, -32), (14, 6), (-8, 22)], angle=-42, spacing=4.2, width=0.9, color="ink", seed=seed + 24, alpha=0.45)
    brush(ctx, [(-34, 24), (-6, 0), (22, -28)], 1.5, "paper_lt", seed=seed + 28, alpha=0.68, pass2=False)
    # cần cuốn dây + dây câu & phao đỏ
    brush(ctx, [(-52, 30), (-42, 32)], 8.0, "ink", seed=seed + 30, pass2=False)
    brush(ctx, [(-51, 30), (-43, 32)], 4.6, K.mix("umber", "umber_dk", 0.32), seed=seed + 31, pass2=False)
    for wx in (-50, -47, -44):
        brush(ctx, [(wx, 27), (wx + 1.5, 35)], 1.3, "paper_sh", seed=seed + 32 + wx, alpha=0.65, pass2=False)
    bob = math.sin(t * 3.8) * 3.5
    brush(ctx, [(48, -42), (48, 12 + bob)], 1.6, "ink", seed=seed + 2, alpha=0.85, pass2=False)
    brush(ctx, [(48.6, -40), (48.6, 10 + bob)], 0.8, "paper_sh", seed=seed + 34, alpha=0.55, pass2=False)
    # phao tròn đỏ-trắng + đỉnh + highlight + gợn nước
    blob(ctx, 48, 18 + bob, 6.8, "ink", seed=seed + 3)
    blob(ctx, 48, 18 + bob, 6.0, K.mix("red", "red_dk", 0.25), seed=seed + 4)
    fill_shape(ctx, [(43, 16 + bob), (53, 16 + bob), (51, 23 + bob), (45, 23 + bob)], "cream", seed=seed + 5, smooth=False)
    outline(ctx, [(48 + 6.2 * math.cos(a), 18 + bob + 6.2 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 1.8, "ink", seed=seed + 6, closed=True, double=False)
    brush(ctx, [(48, 11 + bob), (48, 7 + bob)], 2.0, "ink", seed=seed + 36, pass2=False)
    blob(ctx, 45.6, 15.4 + bob, 1.8, "white", seed=seed + 37, alpha=0.85)
    hatch(ctx, [(-16, 36), (-4, 30), (-10, 38)], angle=10, spacing=4.0, width=0.9, color="ink", seed=seed + 38, alpha=0.45)
    brush(ctx, [(-16, 36), (-4, 30)], 1.6, "ink_mist", seed=seed + 39, alpha=0.55, pass2=False)
    ctx.restore()


def hammer(ctx, x, y, s=1.0, ang=-0.45, seed=810):
    """Búa gỗ/sắt phá công trình thu hồi 50% nguyên liệu."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    brush(ctx, [(-48, 0), (34, 0)], 9.5, "ink", seed=seed, pass2=False)
    brush(ctx, [(-48, 0), (34, 0)], 5.6, K.mix("umber", "umber_dk", 0.30), seed=seed + 1, pass2=False)
    head = [(14, -26), (38, -26), (42, 0), (38, 26), (14, 26), (10, 0)]
    shape(ctx, head, K.mix("ink_fade", "ink", 0.36), "ink", 2.8, seed=seed + 2, smooth=False)
    hatch(ctx, [(14, 2), (38, 2), (36, 24), (15, 24)], angle=0, spacing=4.0, width=0.9, color="ink", seed=seed + 3, alpha=0.55)
    brush(ctx, [(16, -22), (36, -22)], 1.4, "paper_sh", seed=seed + 4, alpha=0.62, pass2=False)
    for ry in (-16, 16):
        blob(ctx, 26, ry, 2.0, "paper_sh", seed=seed + 10 + abs(ry))
    ctx.restore()


if __name__ == "__main__":
    import tempfile
    out_dir = os.path.join(tempfile.gettempdir(), "kb_qa")
    os.makedirs(out_dir, exist_ok=True)
    surf, ctx = K.new_frame("paper")
    cells = [
        ("spear", lambda c, x, y: spear(c, x, y, 1.8)),
        ("hambat", lambda c, x, y: hambat(c, x, y, 1.7)),
        ("tentacle_spike", lambda c, x, y: tentacle_spike(c, x, y, 1.7)),
        ("dark_sword", lambda c, x, y: dark_sword(c, x, y, 1.7, 0.4)),
        ("lantern (lit)", lambda c, x, y: lantern(c, x, y + 36, 1.9, 0.4, True)),
        ("miner_hat (lit)", lambda c, x, y: miner_hat(c, x - 35, y + 20, 1.6, 0.4, True)),
        ("beefalo_hat", lambda c, x, y: beefalo_hat(c, x, y + 25, 1.75)),
        ("umbrella", lambda c, x, y: umbrella(c, x, y + 10, 1.75)),
        ("chester_eyebone", lambda c, x, y: chester_eyebone(c, x, y + 5, 1.75, 0.4)),
        ("bug_net", lambda c, x, y: bug_net(c, x, y, 1.7)),
        ("fishing_rod", lambda c, x, y: fishing_rod(c, x, y + 10, 1.75, 0.4)),
        ("hammer", lambda c, x, y: hammer(c, x, y, 1.8)),
    ]
    for i, (lbl, fn) in enumerate(cells):
        cx = 180 + (i % 3) * 360; cy = 320 + (i // 3) * 410
        fn(ctx, cx, cy)
        K.draw_text(ctx, lbl, cx, cy + 125, K.FONT_SANS, 25, "ink", "cm")
    K.apply_paper(ctx, 0.40)
    p = os.path.join(out_dir, "props_dst_gear_qa.png")
    K.save_png(surf, p)
    print("Saved", p)

# -*- coding: utf-8 -*-
"""Đạo cụ & sinh vật Tập 02 (pycairo, vẽ chi tiết gần nguyên bản DST theo phong cách mực & giấy)."""
import math
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, hatch, blob, glow, PAL


def axe(ctx, x, y, s=1.0, ang=0.0, broken=False, seed=10):
    """Rìu Đá: cán gỗ hơi cong, dây buộc chữ X ở cổ, lưỡi đá vát sắc có cạnh sáng."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    if not broken:
        # Cán gỗ hơi cong tự nhiên
        shape(ctx, [(-4.5, 26), (3.5, 26), (2.5, -24), (-3.5, -22)], "umber", "ink", 2.8, seed=seed, amp=0.5)
        # Lưỡi đá vát rộng
        shape(ctx, [(-3, -20), (18, -27), (22, -7), (-2, -8)], "ink_fade", "ink", 2.8, seed=seed + 2, amp=0.5)
        # Cạnh sắc sáng ở mép lưỡi
        brush(ctx, [(16, -24), (20, -9)], 2.8, "paper_lt", seed=seed + 3, amp=0.3, pass2=False)
        # Dây buộc cổ rìu
        brush(ctx, [(-4, -18), (5, -9)], 2.6, "umber_lt", seed=seed + 4, amp=0.2, pass2=False)
        brush(ctx, [(-4, -10), (5, -18)], 2.6, "umber_lt", seed=seed + 5, amp=0.2, pass2=False)
    else:
        shape(ctx, [(-4.5, 26), (3.5, 26), (2.5, 2), (-2.5, 5)], "umber", "ink", 2.6, seed=seed, amp=0.5)
        ctx.save()
        ctx.translate(16, 14)
        ctx.rotate(0.75)
        shape(ctx, [(-3, -8), (16, -14), (19, 3), (-3, 2)], "ink_fade", "ink", 2.6, seed=seed + 3, amp=0.5)
        brush(ctx, [(14, -11), (17, 1)], 2.2, "paper_lt", seed=seed + 4, amp=0.2, pass2=False)
        ctx.restore()
    ctx.restore()


def pickaxe(ctx, x, y, s=1.0, ang=0.0, seed=20):
    """Cuốc Chim: cán gỗ thẳng + lưỡi đá cong hai đầu nhọn buộc dây."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    shape(ctx, [(-3.5, 26), (3.5, 26), (3, -22), (-3, -22)], "umber", "ink", 2.8, seed=seed, amp=0.5)
    pts = [(-24, -8), (-12, -20), (0, -23), (12, -20), (24, -8), (13, -13), (0, -14), (-13, -13)]
    shape(ctx, pts, "ink_fade", "ink", 2.8, seed=seed + 2, amp=0.5)
    brush(ctx, [(-21, -10), (-11, -18)], 2.2, "paper_lt", seed=seed + 3, amp=0.2, pass2=False)
    brush(ctx, [(21, -10), (11, -18)], 2.2, "paper_lt", seed=seed + 4, amp=0.2, pass2=False)
    brush(ctx, [(-4, -20), (4, -13)], 2.4, "umber_lt", seed=seed + 5, amp=0.2, pass2=False)
    ctx.restore()


def backpack(ctx, x, y, s=1.0, seed=30):
    """Ba Lô Cỏ: túi rơm đan bầu bĩnh, nắp gập, dây thắt & 2 quai đeo."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    # Quai đeo
    brush(ctx, [(-13, -12), (-21, 0), (-15, 14)], 3.2, "umber", seed=seed + 1, amp=0.3, pass2=False)
    brush(ctx, [(13, -12), (21, 0), (15, 14)], 3.2, "umber", seed=seed + 2, amp=0.3, pass2=False)
    # Thân túi
    shape(ctx, [(-16, -13), (16, -13), (20, 14), (10, 20), (-10, 20), (-20, 14)], "sage", "ink", 3.0, seed=seed, amp=0.7)
    # Nắp gập trên
    shape(ctx, [(-18, -14), (18, -14), (16, -1), (0, 3), (-16, -1)], "sage_dk", "ink", 2.8, seed=seed + 3, amp=0.5)
    # Nét đan rơm & khóa dây
    for ox in (-9, 0, 9):
        brush(ctx, [(ox, 4), (ox, 16)], 1.8, "umber", seed=seed + 10 + ox, amp=0.3, pass2=False)
    shape(ctx, [(-5, -3), (5, -3), (4, 6), (-4, 6)], "umber_lt", "ink", 2.0, seed=seed + 6, amp=0.2)
    ctx.restore()


def gold_boulder(ctx, x, y, s=1.0, crack=0.0, seed=40):
    """Tảng Đá Vân Vàng: khối đá góc cạnh gồ ghề có các mạch vàng rực."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    pts = [(-46, 20), (-42, -16), (-18, -38), (16, -36), (40, -16), (48, 18), (22, 26), (-20, 26)]
    shape(ctx, pts, "ink_fade", "ink", 3.4, seed=seed, amp=1.1)
    fill_shape(ctx, [(-18, -36), (16, -34), (24, -12), (-10, -10)], "paper_sh", seed=seed + 1, amp=0.6, alpha=0.5)
    for pts_g in [[(-26, -8), (-14, -22), (-6, -10)], [(8, -22), (24, -14), (18, -2)], [(-8, 4), (8, 13), (18, 4)]]:
        fill_shape(ctx, pts_g, "fire", seed=seed + 5, amp=0.4, alpha=0.95)
        outline(ctx, pts_g, 2.0, "ink", seed=seed + 6, amp=0.3, closed=True, double=False)
    if crack > 0.05:
        for k in range(3):
            brush(ctx, [(0, -28 + k * 8), (-14 + k * 11, -8 + k * 6)], 2.8 * crack, "ink", seed=seed + 10 + k, amp=0.8, pass2=False)
    ctx.restore()


def _gear(ctx, x, y, r, teeth, rot_ang, fill_col, seed=0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot_ang)
    pts = []
    for k in range(teeth * 2):
        a = k / (teeth * 2) * math.tau
        rr = r + (4.5 if k % 2 == 0 else -1.5)
        pts.append((math.cos(a) * rr, math.sin(a) * rr))
    shape(ctx, pts, fill_col, "ink", 2.4, seed=seed, amp=0.25)
    blob(ctx, 0, 0, r * 0.34, "umber", seed=seed + 1)
    outline(ctx, [(math.cos(a) * r * 0.34, math.sin(a) * r * 0.34) for a in [j / 10 * math.tau for j in range(10)]],
            2.0, "ink", seed=seed + 2, amp=0.2, closed=True, double=False)
    ctx.restore()


def science_machine(ctx, x, y, s=1.0, t=0.0, seed=50):
    """Máy Khoa Học (gần nguyên bản DST): 4 chân gỗ choãi, thân thùng đai sắt, chóp đồng & 2 bánh răng quay."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    # 4 chân gỗ choãi
    for lx1, lx2 in [(-24, -40), (-10, -18), (10, 18), (24, 40)]:
        shape(ctx, [(lx1 - 4, 4), (lx1 + 4, 4), (lx2 + 4, 34), (lx2 - 4, 34)], "umber", "ink", 2.6, seed=seed + lx1, amp=0.4)
    # Thân thùng gỗ tròn có đai sắt ngang
    shape(ctx, [(-30, 10), (30, 10), (27, -36), (-27, -36)], "umber_lt", "ink", 3.2, seed=seed + 2, amp=0.6)
    for gy in (-24, -4):
        shape(ctx, [(-29, gy), (29, gy), (29, gy + 6), (-29, gy + 6)], "ink_fade", "ink", 2.2, seed=seed + gy, amp=0.3)
    # Ống khói / ống dẫn bên phải
    shape(ctx, [(20, -30), (36, -30), (36, -68), (26, -68), (26, -38), (20, -38)], "paper_sh", "ink", 2.4, seed=seed + 5, amp=0.3)
    # Chóp đá / đồng thuôn nhọn trên đỉnh
    shape(ctx, [(-24, -36), (24, -36), (14, -84), (-14, -84)], "paper_sh", "ink", 3.0, seed=seed + 6, amp=0.5)
    shape(ctx, [(-15, -84), (0, -104), (15, -84)], "fire", "ink", 2.8, seed=seed + 7, amp=0.4)
    blob(ctx, 0, -106, 5.5, "fire_lt", seed=seed + 8)
    # Hai bánh răng cơ khí lớn nhỏ ăn khớp
    _gear(ctx, -20, -24, 17, 8, t * 2.2, "fire", seed=seed + 12)
    _gear(ctx, 6, -46, 13, 7, -t * 2.8, "paper_sh", seed=seed + 16)
    # Tay quay bên trái
    brush(ctx, [(-30, -16), (-44, -16), (-44, -28)], 3.2, "ink", seed=seed + 20, amp=0.3, pass2=False)
    ctx.restore()


def campfire(ctx, x, y, s=1.0, t=0.0, lit=True, seed=60):
    """Bãi Lửa Nhỏ: vòng tro + 3 cụm cỏ & củi xếp chéo + ngọn lửa 2 tầng."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    fill_shape(ctx, [(-28, 12), (0, 6), (28, 12), (18, 22), (-18, 22)], "ink_mist", seed=seed, amp=0.6, alpha=0.55)
    shape(ctx, [(-24, 6), (24, 6), (19, 15), (-19, 15)], "sage", "ink", 2.4, seed=seed + 1, amp=0.7)
    shape(ctx, [(-28, 11), (20, -2), (24, 6), (-24, 18)], "umber", "ink", 2.6, seed=seed + 2, amp=0.4)
    shape(ctx, [(-20, -2), (28, 11), (24, 18), (-24, 6)], "umber_lt", "ink", 2.6, seed=seed + 3, amp=0.4)
    if lit:
        sway = math.sin(t * 10.0) * 4.0
        pts_o = [(-17, 4), (-11, -24 + sway * 0.3), (sway, -48), (12, -22), (17, 4)]
        fill_shape(ctx, pts_o, "fire", seed=seed + 5, amp=0.9, alpha=0.95)
        pts_i = [(-9, 4), (-5, -14), (sway * 0.6, -30), (6, -13), (9, 4)]
        fill_shape(ctx, pts_i, "fire_lt", seed=seed + 6, amp=0.5, alpha=0.95)
    ctx.restore()


def frog(ctx, x, y, s=1.0, facing=1, hop=0.0, tongue=0.0, seed=70):
    """Ếch Xứ Mực: thân bè ngồi xổm, chân sau gập, mắt lồi to & lưỡi đỏ quật."""
    ctx.save()
    ctx.translate(x, y - abs(math.sin(hop)) * 22 * s)
    ctx.scale(facing * s, s)
    # Chân sau gập
    shape(ctx, [(-22, 10), (-10, -2), (-4, 12), (-18, 16)], "sage_dk", "ink", 2.6, seed=seed + 1, amp=0.4)
    # Thân chính
    pts = [(-20, 8), (-16, -12), (2, -19), (20, -10), (22, 8), (6, 15), (-12, 15)]
    shape(ctx, pts, "sage", "ink", 3.0, seed=seed, amp=0.7)
    fill_shape(ctx, [(-4, 2), (14, 2), (16, 13), (-4, 13)], "paper_lt", seed=seed + 2, amp=0.4, alpha=0.88)
    for ex in (4, 14):
        shape(ctx, [(ex - 5, -17), (ex + 5, -17), (ex + 5, -26), (ex - 5, -26)], "paper_lt", "ink", 2.2, seed=seed + ex, amp=0.3)
        blob(ctx, ex + 1, -21, 2.4, "ink", seed=seed + ex + 1)
    if tongue > 0.05:
        L = 82 * tongue
        brush(ctx, [(18, -3), (18 + L, -7)], 5.5, "red", seed=seed + 9, amp=0.5, taper_start=0.4, taper_end=0.8, pass2=False)
        blob(ctx, 18 + L, -7, 5.0, "red", seed=seed + 10)
    ctx.restore()


def mandrake(ctx, x, y, s=1.0, t=0.0, pulled=True, seed=80):
    """Cây Nhân Sâm biết chạy: củ tròn bầu bĩnh có nét mặt nhăn + chùm 3 lá xanh."""
    ctx.save()
    bob = abs(math.sin(t * 14.0)) * 14 if pulled else 0.0
    ctx.translate(x, y - bob * s)
    ctx.scale(s, s)
    for ox, ang in [(-8, -0.5), (0, 0.0), (8, 0.5)]:
        ctx.save()
        ctx.translate(ox, -16 if pulled else 0)
        ctx.rotate(ang + (math.sin(t * 12) * 0.2 if pulled else 0))
        shape(ctx, [(0, 0), (-7, -17), (0, -26), (7, -17)], "sage", "ink", 2.2, seed=seed + ox, amp=0.4)
        ctx.restore()
    if pulled:
        shape(ctx, [(-13, -16), (13, -16), (11, 8), (0, 15), (-11, 8)], "cream", "ink", 2.6, seed=seed + 3, amp=0.5)
        blob(ctx, -4, -6, 2.2, "ink", seed=seed + 4)
        blob(ctx, 4, -6, 2.2, "ink", seed=seed + 5)
        brush(ctx, [(-4, 2), (0, 5), (4, 2)], 2.0, "ink", seed=seed + 6, amp=0.2, pass2=False)
        leg = math.sin(t * 16.0) * 6
        brush(ctx, [(-4, 13), (-6 + leg, 23)], 2.8, "ink", seed=seed + 7, amp=0.2, pass2=False)
        brush(ctx, [(4, 13), (6 - leg, 23)], 2.8, "ink", seed=seed + 8, amp=0.2, pass2=False)
    ctx.restore()

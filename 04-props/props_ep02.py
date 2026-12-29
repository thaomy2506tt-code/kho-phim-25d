# -*- coding: utf-8 -*-
"""ĐẠO CỤ & SINH VẬT TẬP 02 — vẽ chi tiết, hatching mực tay, gần nguyên bản DST (pycairo, 100% code).
Mọi hàm vẽ tại toạ độ "world" (được begin_zoom thu phóng rồi mới xuất màn hình).
Gồm: cây thông, rìu đá (nguyên & gãy), cuốc chim, ba lô cỏ, tảng đá vân vàng,
bãi lửa nhỏ, ếch xứ mực, nhân sâm biết chạy, hố nước đồng cỏ, khúc gỗ, hạt thông,
đàn bò xa, chân ếch xiên que.
"""
import math, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for sub in ("07-render", "04-props"):
    p = os.path.join(ROOT, sub)
    if p not in sys.path:
        sys.path.insert(0, p)
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, hatch, blob, glow, PAL
import props as PR
import cairo

TAU = math.tau
INK = PAL["ink"]

# --------------------------------------------------------------------------- helpers
def _shadow(ctx, x, y, rx, ry, a=0.16):
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, ry / rx)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, rx)
    g.add_color_stop_rgba(0, 0.09, 0.08, 0.07, a); g.add_color_stop_rgba(0.7, 0.09, 0.08, 0.07, a * 0.55); g.add_color_stop_rgba(1, 0.09, 0.08, 0.07, 0)
    ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU); ctx.set_source(g); ctx.fill(); ctx.restore()


# =============================================================== CÂY THÔNG (pine_tree)
# Gốc rễ bám đất, thân vỏ cây rãnh nứt + hatching, 4-5 tầng tán lá thông răng cưa
# nhiều nhánh rũ tự nhiên, bóng đổ dưới gốc, gốc cây/stump, khúc gỗ & hạt thông rơi khi ngã.
def pine_tree(ctx, x, y, s=1.0, seed=100, sway=0.0, tone=0.0, fallen=False, stump=False):
    """Cây thông toàn vẹn (fallen=False) hay gốc cọc (stump=True, gốc cây còn lại)."""
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    if stump:
        # Gốc cọc sau khi chặt: tron gỗ trơ trần, vết nứt, rễ bám đất.
        _shadow(ctx, 0, 0, 16, 5)
        stump_pts = [(-13, 0), (13, 0), (14, 34), (-14, 34)]
        shape(ctx, stump_pts, K.mix("umber_dk", "ink", 0.30 + 0.4 * tone), "ink", 2.0, seed=seed, amp=0.6, smooth=False)
        # vết nứt trên ngả gỗ
        hatch(ctx, [(-11, 4), (11, 4), (12, 30), (-12, 30)], angle=-20, spacing=5.0, width=1.4, color="ink",
              seed=seed + 1, alpha=0.75, amp=0.5)
        hatch(ctx, [(-11, 12), (11, 12), (12, 34), (-12, 34)], angle=22, spacing=6.0, width=1.4, color="ink",
              seed=seed + 2, alpha=0.65, amp=0.5)
        for k in range(4):
            yy = 10 + k * 6
            brush(ctx, [(-10, yy), (10, yy + 1.2)], 1.0, "umber_lt", seed=seed + 10 + k, amp=0.3,
                  pass2=False, spacing=2.0)
        # rễ bám chặt vào chân gốc
        for (rx0, ry0, rx1, ry1) in [(-12, 30, -32, 38), (12, 30, 34, 38), (-7, 32, -20, 42), (7, 32, 22, 42)]:
            brush(ctx, [(rx0, ry0), ((rx0 + rx1) / 2, (ry0 + ry1) / 2 + 2), (rx1, ry1)], 2.4,
                  K.mix("umber_dk", "ink", 0.35), seed=seed + 100 + int(abs(rx1)), amp=0.4, pass2=False, spacing=2.2)
        ctx.restore()
        return

    if fallen:
        # Cây đã ngã: thân nằm ngang, tán lá đỡ đất, gốc rễ trơ trọi bên trái.
        ang = 0.18
        ctx.rotate(ang)
        # rễ trơ lên trời (bên trái)
        for k in range(5):
            ra = -0.5 + k * 0.25
            L = 34 + k * 6
            brush(ctx, [(0, 0), (math.cos(ra) * L * 0.5, math.sin(ra) * L * 0.5 + 4), (math.cos(ra) * L, math.sin(ra) * L + 8)],
                  3.4, K.mix("umber_dk", "ink", 0.35), seed=seed + 200 + k, amp=0.5, taper_start=0.9, taper_end=0.2, pass2=False, spacing=2.4)
        # thân nằm
        trunk = [(-4, -6), (130, -6), (132, 4), (-4, 4)]
        shape(ctx, trunk, K.mix("umber_dk", "ink", 0.32 + 0.4 * tone), "ink", 2.2, seed=seed, amp=0.5, smooth=False)
        hatch(ctx, [(-3, -5), (128, -5), (130, 3), (-3, 3)], angle=10, spacing=4.5, width=1.6, color="ink",
              seed=seed + 3, alpha=0.7, amp=0.5)
        # vết nứt trên thân
        for k in range(6):
            tx = 20 + k * 20
            brush(ctx, [(tx, -7), (tx - 1, 5)], 1.6, "umber_lt", seed=seed + 50 + k, amp=0.3,
                  pass2=False, spacing=1.8)
        # tán lá xòe dọc thân (tầng rộng gần gốc, nhỏ dần về ngọn bên phải)
        tiers = [(22.0, 50.0, 36.0, 0.0), (44.0, 42.0, 33.0, 0.0), (66.0, 34.0, 30.0, 0.0),
                 (88.0, 26.0, 26.0, 0.0), (107.0, 18.0, 23.0, 0.0)]
        for i, (tx, hw, hh, _top) in enumerate(tiers):
            sw = sway * (0.3 + i * 0.15)
            ctx.save(); ctx.translate(tx, 0.0); ctx.rotate(math.pi / 2)
            pts = [(-hw * 0.25, -hh + 2), (-hw * 0.55, -hh * 0.45), (-hw, 3.0 + i * 0.4),
                   (sw - hw * 0.55, -1.6), (sw - hw * 0.25, 2.6), (sw, -2.2),
                   (sw + hw * 0.25, 2.4), (sw + hw * 0.55, -2.0), (hw, 2.6 + i * 0.4),
                   (hw * 0.55, -hh * 0.45), (hw * 0.25, -hh + 2), (0.0, -hh - 2.5)]
            leaf_c = K.mix(K.mix("sage_dk", "ink", 0.42 + 0.35 * tone), "ink", 0.0)
            leaf_lt = K.mix("sage", "ink", 0.35 + 0.35 * tone)
            shape(ctx, pts, leaf_c, "ink", 1.15, seed=seed + 5 + i, amp=0.55, smooth=False)
            hl = [(0.5, -hh + 1.5), (hw * 0.5, -hh * 0.42), (hw * 0.86, 1.4), (sw + hw * 0.2, -2.0), (sw + 2, -hh * 0.3)]
            fill_shape(ctx, hl, leaf_lt, seed=seed + 15 + i, amp=0.35, smooth=False, alpha=0.55)
            hatch(ctx, [(-hw * 0.86, -0.5), (-hw * 0.2, -1.5), (-hw * 0.15, 2.0), (-hw * 0.6, 1.2)],
                  angle=62, spacing=1.6, width=0.5, color="ink", seed=seed + 25 + i, alpha=0.5, amp=0.25)
            ctx.restore()
        ctx.restore()
        return

    # ---- Cây thông đứng nguyên: rễ bám đất + thân + tán lá 4-5 tầng
    _shadow(ctx, 0, 0, 18, 6)
    # rễ bám đất (2 bên gốc)
    for k, (rx0, ry0, rx1, ry1) in enumerate([(-15, 4, -32, 13), (15, 4, 34, 13), (-10, 6, -26, 15), (10, 6, 28, 15)]):
        brush(ctx, [(rx0, ry0), ((rx0 + rx1) / 2, (ry0 + ry1) / 2 + 2), (rx1, ry1)], 2.6,
              K.mix("umber_dk", "ink", 0.35), seed=seed + 100 + k, amp=0.45, pass2=False, spacing=2.4)
    # thân vỏ cây (cao, hơi cong)
    trunk = [(-5.2, 0), (5.2, 0), (4.2, -128), (-4.2, -128)]
    trunk_c = K.mix("umber_dk", "ink", 0.30 + 0.42 * tone)
    shape(ctx, trunk, trunk_c, "ink", 2.4, seed=seed, amp=0.7, smooth=False)
    # rãnh nứt vỏ cây dọc theo thân
    hatch(ctx, [(-4.0, -10), (-1.5, -10), (-1.2, -118), (-4.0, -118)], angle=-8, spacing=6.0, width=1.5, color="ink",
          seed=seed + 4, alpha=0.75, amp=0.5)
    hatch(ctx, [(3.6, -18), (6.2, -18), (6.0, -116), (3.8, -116)], angle=10, spacing=6.5, width=1.5, color="ink",
          seed=seed + 5, alpha=0.65, amp=0.5)
    # các nét nứt ngang ngắn trên vân
    for k in range(8):
        ty = -20 - k * 14
        brush(ctx, [(-4.6, ty), (4.6, ty + 0.8)], 1.0, "umber_lt", seed=seed + 60 + k, amp=0.3,
              pass2=False, spacing=1.8)
    # bóng đổ dưới gốc (lẹt sang phải)
    _shadow(ctx, 8, 2, 46, 7, a=0.22)

    # tán lá 5 tầng (từ dưới rộng lên trên nhọn), tán lá thông răng cưa tự nhiên
    tiers = [(-38.0, 52.0, 32.0, 0.0), (-64.0, 44.0, 30.0, 0.0), (-88.0, 35.0, 27.0, 0.0),
             (-110.0, 26.0, 24.0, 0.0), (-128.0, 17.0, 20.0, 0.0)]
    for i, (ty, hw, hh, top) in enumerate(tiers):
        sw = sway * (0.35 + i * 0.18)
        pts = [(-hw * 0.25, ty - hh + 2), (-hw * 0.55, ty - hh * 0.45), (-hw, ty + 3.0 + i * 0.4),
               (sw - hw * 0.55, ty - 1.6), (sw - hw * 0.25, ty + 2.6), (sw, ty - 2.2),
               (sw + hw * 0.25, ty + 2.4), (sw + hw * 0.55, ty - 2.0), (hw, ty + 2.6 + i * 0.4),
               (hw * 0.55, ty - hh * 0.45), (hw * 0.25, ty - hh + 2), (0.0, ty - hh - 2.5)]
        leaf_c = K.mix(K.mix("sage_dk", "ink", 0.42 + 0.35 * tone), "ink", 0.0)
        leaf_lt = K.mix("sage", "ink", 0.35 + 0.35 * tone)
        shape(ctx, pts, leaf_c, "ink", 1.15, seed=seed + 5 + i, amp=0.55, smooth=False)
        hl = [(0.5, ty - hh + 1.5), (hw * 0.5, ty - hh * 0.42), (hw * 0.86, ty + 1.4), (sw + hw * 0.2, ty - 2.0), (sw + 2, ty - hh * 0.3)]
        fill_shape(ctx, hl, leaf_lt, seed=seed + 15 + i, amp=0.35, smooth=False, alpha=0.55)
        hatch(ctx, [(-hw * 0.86, ty - 0.5), (-hw * 0.2, ty - 1.5), (-hw * 0.15, ty + 2.0), (-hw * 0.6, ty + 1.2)],
              angle=62, spacing=1.6, width=0.5, color="ink", seed=seed + 25 + i, alpha=0.5, amp=0.25)
        # nhánh rũ tự nhiên chĩa ngang trong tán lá
        for k in range(2):
            bx = (-hw + 4 + k * (hw * 0.5))
            by = ty - hh * 0.35
            brush(ctx, [(bx, by), (bx - 6, by + 4), (bx - 11, by + 7)], 1.4, "ink", seed=seed + 70 + i * 3 + k,
                  amp=0.35, taper_start=0.9, taper_end=0.2, pass2=False, spacing=1.8)
    ctx.restore()


def pine_log(ctx, x, y, s=1.0, ang=0.0, seed=10, tone=0.0):
    """Khúc gỗ (cây đã chặt / khúc gỗ): mặt cắt gỗ vân, vết nứt, bóng."""
    ctx.save()
    ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    _shadow(ctx, 0, 2, 14, 4)
    body = [(-15, 0), (15, 0), (13, 24), (-13, 24)]
    shape(ctx, body, K.mix("umber_dk", "ink", 0.30 + 0.4 * tone), "ink", 2.0, seed=seed, amp=0.5, smooth=False)
    # mặt cắt gỗ bên trái (ellipse vân tròn)
    ctx.save(); ctx.translate(-15, 12); ctx.scale(1.0, 0.5)
    g = cairo.RadialGradient(0, 0, 2, 0, 0, 14)
    g.add_color_stop_rgba(0, 0.80, 0.62, 0.42, 0.95)
    g.add_color_stop_rgba(0.45, 0.62, 0.44, 0.28, 0.85)
    g.add_color_stop_rgba(1, 0.42, 0.30, 0.20, 0.75)
    ctx.new_path(); ctx.arc(0, 0, 14, 0, TAU); ctx.set_source(g); ctx.fill(); ctx.restore()
    # vân gỗ đồng tâm tròn
    for r in (5, 9, 13):
        ctx.new_path(); ctx.arc(-15, 12, r, 0, TAU)
        ctx.set_source_rgba(*K.col("ink", 0.35)); ctx.set_line_width(1.2); ctx.stroke()
    # vết nứt gỗ
    hatch(ctx, [(-13, 2), (13, 2), (12, 22), (-12, 22)], angle=0, spacing=5.5, width=1.4, color="ink",
          seed=seed + 3, alpha=0.7, amp=0.5)
    hatch(ctx, [(-10, 6), (10, 6), (9, 18), (-9, 18)], angle=2, spacing=7.0, width=1.2, color="ink",
          seed=seed + 4, alpha=0.55, amp=0.4)
    ctx.restore()


def pine_cone(ctx, x, y, s=1.0, seed=30, tone=0.0):
    """Hạt thông rơi xuống đất: hình thoi méo, vân thô."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 1, 5, 1.5)
    pts = [(-3, -6), (-1, -9), (2, -10), (5, -7), (5, -2), (2, 2), (-1, 4), (-3, 1)]
    shape(ctx, pts, K.mix("umber_dk", "ink", 0.35 + 0.35 * tone), "ink", 1.2, seed=seed, amp=0.35, smooth=False)
    hatch(ctx, [(-2, -7), (2, -7), (3, -2), (-3, -2)], angle=40, spacing=2.2, width=0.9, color="ink",
          seed=seed + 5, alpha=0.7, amp=0.3)
    ctx.restore()


# =============================================================== RÌU ĐÁ (stone_axe)
# Cán gỗ choalari, dây buộc chữ X ở cổ, lưỡi đá vát sắc cạnh sáng; broken=True -> gãy 2 mảnh có dằm.
def axe(ctx, x, y, s=1.0, ang=0.0, broken=False, seed=10, tone=0.0):
    ctx.save()
    ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    wood = K.mix("umber", "umber_dk", 0.25 + 0.2 * tone)
    if not broken:
        # Cán gỗ hơi cong tự nhiên
        shape(ctx, [(-4.5, 28), (3.5, 28), (2.5, -26), (-3.5, -24)], wood, "ink", 3.0, seed=seed, amp=0.5, smooth=False)
        hatch(ctx, [(-3.5, 24), (2.5, 24), (1.5, -22), (-2.5, -22)], angle=0, spacing=4.5, width=1.2, color="ink",
              seed=seed + 1, alpha=0.7, amp=0.4)
        # cổ rùi (xương rìu) gắn lưỡi với cán
        shape(ctx, [(-3, -20), (4, -20), (5, -10), (-3, -10)], wood, "ink", 2.4, seed=seed + 2, amp=0.4)
        # Lưỡi đá vát rộng, sắc
        blade = [(-2, -18), (20, -26), (24, -6), (-1, -7)]
        shape(ctx, blade, PAL["ink_fade"], "ink", 3.0, seed=seed + 3, amp=0.5)
        # cạnh sắc sáng dọc mép lưỡi
        brush(ctx, [(17, -23), (23, -8)], 3.0, PAL["paper_lt"], seed=seed + 4, amp=0.3, pass2=False, spacing=2.6)
        # dây buộc chữ X ở cổ (2 nét chéo)
        brush(ctx, [(-5, -17), (6, -10)], 2.4, PAL["umber_lt"], seed=seed + 5, amp=0.25, pass2=False)
        brush(ctx, [(-5, -9), (6, -17)], 2.4, PAL["umber_lt"], seed=seed + 6, amp=0.25, pass2=False)
        # mác gỗ trên lưỡi (vết đục)
        for k in range(3):
            bx = 4 + k * 7
            blob(ctx, bx, -15 + k, 1.6, "ink", seed=seed + 20 + k, points=6, amp=0.25)
    else:
        # ----- Gãy làm đôi: cán trên + lưỡi đá lệch, dằm gỗ xơ keo kẽ
        # cán trên (còn cầm tay)
        shape(ctx, [(-4.5, 28), (3.5, 28), (2.5, 4), (-2.5, 7)], wood, "ink", 2.8, seed=seed, amp=0.5, smooth=False)
        # dằm gỗ xơ ở chân gãy
        for k in range(5):
            tx = -2 + k * 1.6
            brush(ctx, [(tx, 4), (tx + 1.2, 8), (tx + 0.4, 12)], 1.8, PAL["umber_lt"], seed=seed + 30 + k,
                  amp=0.4, taper_start=0.6, taper_end=0.2, pass2=False, spacing=1.6)
        # lưỡi đá mảnh (léo sang phải, gãy s intermédiaires)
        ctx.save(); ctx.translate(17, 12); ctx.rotate(0.7)
        shape(ctx, [(-2, -8), (17, -14), (20, 3), (-2, 2)], PAL["ink_fade"], "ink", 2.8, seed=seed + 3, amp=0.5)
        brush(ctx, [(14, -10), (18, 2)], 2.4, PAL["paper_lt"], seed=seed + 4, amp=0.3, pass2=False)
        # mác nứt trên lưỡi mảnh
        hatch(ctx, [(-1, -6), (16, -12), (17, 0), (-2, 2)], angle=15, spacing=3.5, width=1.0, color="ink",
              seed=seed + 7, alpha=0.75, amp=0.4)
        ctx.restore()
    ctx.restore()


# =============================================================== CUỐC CHIM (pickaxe)
# Cán gỗ thẳng + lưỡi đá cong hai đầu nhọn buộc dây, nan rỗng (hollow) ở đầu cuốc.
def pickaxe(ctx, x, y, s=1.0, ang=0.0, seed=20, tone=0.0):
    ctx.save()
    ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    wood = K.mix("umber", "umber_dk", 0.25 + 0.2 * tone)
    shape(ctx, [(-3.5, 30), (3.5, 30), (3, -26), (-3, -26)], wood, "ink", 3.0, seed=seed, amp=0.5, smooth=False)
    hatch(ctx, [(-2.5, 26), (2.5, 26), (2, -22), (-2, -22)], angle=0, spacing=4.5, width=1.2, color="ink",
          seed=seed + 1, alpha=0.7, amp=0.4)
    # lưỡi cuốc cong hai đầu nhọn
    pts = [(-26, -8), (-14, -20), (0, -24), (14, -20), (26, -8), (15, -13), (0, -14), (-15, -13)]
    shape(ctx, pts, PAL["ink_fade"], "ink", 3.0, seed=seed + 2, amp=0.5)
    # nan rỗng giữa lưỡi (hollow center) -> vẽ 2 lằn nội bộ
    hatch(ctx, [(-18, -12), (-6, -18), (-4, -14), (-16, -10)], angle=-10, spacing=3.2, width=1.0, color="ink",
          seed=seed + 5, alpha=0.7, amp=0.4)
    hatch(ctx, [(6, -12), (18, -18), (16, -14), (8, -10)], angle=10, spacing=3.2, width=1.0, color="ink",
          seed=seed + 6, alpha=0.7, amp=0.4)
    # cạnh sáng hai đầu
    brush(ctx, [(-23, -10), (-13, -18)], 2.4, PAL["paper_lt"], seed=seed + 7, amp=0.3, pass2=False)
    brush(ctx, [(23, -10), (13, -18)], 2.4, PAL["paper_lt"], seed=seed + 8, amp=0.3, pass2=False)
    # dây buộc cổ
    brush(ctx, [(-4, -22), (4, -14)], 2.4, PAL["umber_lt"], seed=seed + 9, amp=0.25, pass2=False)
    ctx.restore()


# =============================================================== BA LÔ CỎ (grass_backpack)
# Nan đan, nắp gập, dây thắt, quai ôm lưng.
def backpack(ctx, x, y, s=1.0, seed=30, worn=False, tone=0.0):
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    base = K.mix("sage", "sage_dk", 0.30 + 0.3 * tone)
    # quai đeo hai vai (khi worn thì đeo lên vai Vối)
    for sgn in (-1, 1):
        pts = [(sgn * 12, -16), (sgn * 20, -2), (sgn * 14, 12)]
        brush(ctx, pts, 3.6, PAL["umber"], seed=seed + 1 + (sgn + 1) * 3, amp=0.3,
              pass2=False, spacing=2.6)
    # thân túi rơm đan bầu bĩnh
    body = [(-17, -14), (17, -14), (21, 15), (11, 22), (-11, 22), (-21, 15)]
    shape(ctx, body, base, "ink", 3.2, seed=seed, amp=0.8)
    # nan đan rơm (hatching chéo lật)
    hatch(ctx, [(-14, -10), (14, -10), (16, 16), (-14, 16)], angle=-26, spacing=4.2, width=1.4, color="ink",
          seed=seed + 10, alpha=0.75, amp=0.5)
    hatch(ctx, [(-14, -2), (14, -2), (16, 14), (-14, 14)], angle=26, spacing=4.2, width=1.4, color="ink",
          seed=seed + 11, alpha=0.65, amp=0.5)
    # nắp gập trên
    lid = [(-19, -15), (19, -15), (17, -2), (0, 4), (-17, -2)]
    shape(ctx, lid, K.mix("sage_dk", "ink", 0.35 + 0.3 * tone), "ink", 3.0, seed=seed + 3, amp=0.6)
    # nếp gấp nắp
    for k in range(3):
        lx = -9 + k * 9
        brush(ctx, [(lx, -13), (lx + 2, -4)], 1.8, PAL["umber"], seed=seed + 20 + k, amp=0.3,
              pass2=False, spacing=1.8)
    # dây thắt (2 vòng ngang)
    for oy in (2, 10):
        brush(ctx, [(-15, oy), (15, oy)], 2.2, PAL["umber"], seed=seed + 30, amp=0.3, pass2=False, spacing=2.2)
        blob(ctx, 0, oy, 2.2, PAL["umber_lt"], seed=seed + 40, points=6, amp=0.3)
    # khóa dây ở giữa nắp
    shape(ctx, [(-5, -4), (5, -4), (4, 6), (-4, 6)], PAL["umber_lt"], "ink", 2.0, seed=seed + 6, amp=0.25)
    ctx.restore()


# =============================================================== TẢNG ĐÁ VÂN VÀNG (gold_boulder)
# Đa diện, rãnh nứt, mạch vàng + mảnh vàng rơi.
def gold_boulder(ctx, x, y, s=1.0, crack=0.0, seed=40, nuggets=0, tone=0.0):
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 4, 44, 10)
    base_c = K.mix("paper_sh", "ink", 0.35 + 0.35 * tone)
    pts = [(-46, 22), (-42, -16), (-18, -40), (16, -38), (42, -16), (50, 20), (24, 28), (-22, 28)]
    shape(ctx, pts, base_c, "ink", 3.6, seed=seed, amp=1.1)
    # các mặt đá (facet) sáng
    for facet in [[(-20, -36), (16, -34), (24, -12), (-10, -10)], [(12, -20), (40, -8), (44, 10), (20, 6)], [(-30, -8), (-10, -20), (2, -14), (-2, -2)]]:
        fill_shape(ctx, facet, K.mix(base_c, PAL["paper_lt"], 0.45), seed=seed + 1, amp=0.4, smooth=False, alpha=0.55)
        outline(ctx, facet, 1.4, "ink", seed=seed + 2, amp=0.3, closed=True, alpha=0.55, double=False)
    # mạch vàng lấp lánh (đa mạch)
    for pts_g in [[(-26, -8), (-14, -22), (-6, -10)], [(8, -22), (24, -14), (18, -2)], [(-8, 4), (8, 14), (18, 4)], [(30, -4), (44, 6), (42, 14)]]:
        fill_shape(ctx, pts_g, PAL["fire"], seed=seed + 5, amp=0.4, alpha=0.95)
        outline(ctx, pts_g, 2.0, "ink", seed=seed + 6, amp=0.3, closed=True, double=False)
    # rãnh nứt đá
    if crack > 0.05:
        for k in range(4):
            t = crack
            brush(ctx, [(2, -30 + k * 9), (-14 + k * 10, -10 + k * 6)], 2.8 * t, "ink", seed=seed + 10 + k,
                  amp=0.8, pass2=False)
    # mảnh vàng rơi xuống đất
    for k in range(nuggets):
        px = -18 + k * 11 + 3 * math.sin(seed + k)
        py = 24 + k * 3
        ctx.save(); ctx.translate(px, py); ctx.rotate(0.3 + k)
        shape(ctx, [(-2, 0), (4, -3), (2, 2), (-4, 3)], PAL["fire"], "ink", 1.4, seed=seed + 100 + k, amp=0.3)
        ctx.restore()
    ctx.restore()


# =============================================================== BÃI LỬA NHỎ (campfire)
# Vòng tro, cỏ, củi xếp chéo, lửa 3 lớp + tia lửa + khói.
def campfire(ctx, x, y, s=1.0, t=0.0, lit=True, seed=60, size_mult=1.0):
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    sm = size_mult
    # vòng tro đen vây quanh
    fill_shape(ctx, [(-30 * sm, 14), (0, 8), (30 * sm, 14), (20 * sm, 26), (-20 * sm, 26)], PAL["ink_mist"], seed=seed, amp=0.6, alpha=0.6)
    # tro trắng xám giữa vòng
    shape(ctx, [(-26 * sm, 8), (26 * sm, 8), (21 * sm, 18), (-21 * sm, 18)], K.mix("paper_lt", "paper_dk", 0.5), "ink", 2.6, seed=seed + 1, amp=0.7)
    # cỏ khô xung quanh
    for (gx, gy, sd) in [(-26, 10, seed + 2), (24, 12, seed + 3), (-16, 16, seed + 4), (14, 18, seed + 5)]:
        PR.dry_grass(ctx, gx, gy, 2.6 * sm, seed=sd, t=t, sway_amp=0.7)
    # củi xếp chéo ở giữa
    for (a, l) in [(-0.9, 26), (0.9, 26), (-0.45, 20), (0.45, 20)]:
        brush(ctx, [(a * 14, 6), (a * 14 + math.cos(a) * l, 6 + math.sin(a) * l)], 3.4 * sm,
              K.mix("umber_dk", "ink", 0.35), seed=seed + 10, amp=0.4, pass2=False, spacing=2.6)
    if lit:
        sway = math.sin(t * 10.0) * 3.0 * sm
        # lửa 3 lớp: ngoài (fire_dk), giữa (fire), trong (fire_lt)
        pts_o = [(-17 * sm, 6), (-11 * sm, -26 + sway * 0.3), (sway * 0.8, -54 * sm), (12 * sm, -22), (17 * sm, 6)]
        fill_shape(ctx, pts_o, PAL["fire_dk"], seed=seed + 5, amp=0.9 * sm, alpha=0.95)
        pts_m = [(-9 * sm, 6), (-5 * sm, -16), (sway * 0.6, -34 * sm), (6 * sm, -14), (9 * sm, 6)]
        fill_shape(ctx, pts_m, PAL["fire"], seed=seed + 6, amp=0.6 * sm, alpha=0.95)
        pts_i = [(-5 * sm, 6), (-2 * sm, -8), (sway * 0.4, -20 * sm), (3 * sm, -8), (5 * sm, 6)]
        fill_shape(ctx, pts_i, PAL["fire_lt"], seed=seed + 7, amp=0.4 * sm, alpha=0.95)
        # tia lửa nhỏ toé bên trái/phải
        for k in range(3):
            tk = t + k * 0.9
            lx = (-14 + k * 14) * sm
            ly = -14 - 10 * math.sin(tk * 3) * sm
            brush(ctx, [(lx, ly), (lx + 6 * math.sin(tk * 5), ly - 22 * sm)], 2.2 * sm, PAL["fire_lt"],
                  seed=seed + 50 + k, amp=1.0, alpha=0.9, taper_start=0.5, taper_end=0.1, pass2=False)
        # khói bốc lên từ lửa (vẽ sau, phía trên)
        for k in range(2):
            ph = (t * 0.9 + k * 0.5) % 1.0
            K.blob(ctx, 4 * math.sin(tk if False else t * 2 + k) * sm, -44 * sm - ph * 60 * sm,
                   (6 + 10 * ph) * sm, PAL["paper_sh"], seed=seed + 80 + k, points=8, amp=3 * sm,
                   alpha=0.55 * (1 - ph), sx=1.3, sy=0.8)
    ctx.restore()


# =============================================================== ẾCH XỨ MỰC (frog)
# Đùi sau gập, đốm lưng, mắt lồi, lưỡi đỏ uốn cong.
def frog(ctx, x, y, s=1.0, facing=1, hop=0.0, tongue=0.0, seed=70, tone=0.0):
    ctx.save()
    ctx.translate(x, y - abs(math.sin(hop)) * 24 * s)
    ctx.scale(facing * s, s)
    base = K.mix("sage", "sage_dk", 0.30 + 0.3 * tone)
    spot = K.mix("sage_dk", "ink", 0.35 + 0.3 * tone)
    # chân sau gập (bên trái)
    leg = [(-26, 12), (-12, -2), (-4, 14), (-20, 18)]
    shape(ctx, leg, base, "ink", 3.0, seed=seed + 1, amp=0.5)
    hatch(ctx, [(-24, 10), (-10, 2), (-2, 10), (-16, 16)], angle=-20, spacing=5.0, width=1.2, color="ink",
          seed=seed + 2, alpha=0.7, amp=0.4)
    # thân chính (bè ngồi xổm)
    pts = [(-22, 10), (-16, -12), (2, -20), (22, -10), (24, 10), (8, 16), (-12, 16)]
    shape(ctx, pts, base, "ink", 3.2, seed=seed, amp=0.8)
    fill_shape(ctx, [(-4, 2), (16, 2), (18, 14), (-4, 14)], PAL["paper_lt"], seed=seed + 2, amp=0.4, alpha=0.88)
    # đốm lưng
    for (ex, ey, r) in [(0, -6, 4), (8, -10, 3), (-8, -8, 3), (4, 0, 3)]:
        blob(ctx, ex, ey, r, spot, seed=seed + 10 + int(ex * 10 + ey), points=7, amp=0.5)
    # mắt lồi to (2 cái lên trên đầu)
    for ex in (4, 14):
        shape(ctx, [(ex - 5, -18), (ex + 5, -18), (ex + 5, -28), (ex - 5, -28)], PAL["paper_lt"], "ink", 2.4, seed=seed + ex, amp=0.35)
        blob(ctx, ex + 1, -22, 3.0, "ink", seed=seed + ex + 1)
        blob(ctx, ex + 1, -24, 1.4, PAL["white"], seed=seed + ex + 10, points=6, amp=0.2)
    # lưỡi đỏ uốn cong (khi tấn công)
    if tongue > 0.05:
        L = 90 * tongue
        # lưỡi cong ra phía trước (hướng facing)
        a = 0.0 if facing > 0 else TAU
        pts = [(18, -3)]
        for k in range(1, 9):
            u = k / 8
            ang = -0.15 * u
            pts.append((18 + L * u * math.cos(ang), -3 - L * u * 0.08 + 6 * math.sin(u * TAU * 1.5) * tongue))
        pts.append((18 + L, -7))
        brush(ctx, pts, 6.0 * s, PAL["red"], seed=seed + 9, amp=0.6, taper_start=0.4, taper_end=0.8, pass2=False, spacing=3.0)
        blob(ctx, 18 + L, -7, 5.5 * s, PAL["red"], seed=seed + 10)
    ctx.restore()


# =============================================================== NHÂN SÂM BIẾT CHẠY (mandrake)
# Củ rễ, mặt nhăn, lá có gân; pulled=True ->언을 ra ngoài, có 2 chân rễ cầm bước.
def mandrake(ctx, x, y, s=1.0, t=0.0, pulled=True, seed=80, tone=0.0):
    ctx.save()
    bob = abs(math.sin(t * 14.0)) * 16 if pulled else 0.0
    ctx.translate(x, y - bob * s)
    ctx.scale(s, s)
    base = K.mix("sage", "sage_dk", 0.30 + 0.3 * tone)
    # 3 lá có gân (lát xanh)
    for ox, ang in [(-8, -0.5), (0, 0.0), (8, 0.5)]:
        ctx.save()
        ctx.translate(ox, -18 if pulled else 0)
        ctx.rotate(ang + (math.sin(t * 12) * 0.2 if pulled else 0))
        shape(ctx, [(0, 0), (-7, -18), (0, -28), (7, -18)], base, "ink", 2.4, seed=seed + ox, amp=0.45)
        # gân lá
        brush(ctx, [(0, -4), (0, -22)], 1.0, "ink", seed=seed + 100 + int(ox), amp=0.3, pass2=False, spacing=2.0)
        ctx.restore()
    if pulled:
        # củ rễ tròn bầu bĩnh có mặt nhăn (2 mắt + miệng cười nhệch)
        shape(ctx, [(-14, -16), (14, -16), (12, 10), (0, 18), (-12, 10)], PAL["cream"], "ink", 3.0, seed=seed + 3, amp=0.55)
        # mặt nhăn: 2 nét trên trán
        for k in range(3):
            yy = -8 + k * 2
            brush(ctx, [(-3, yy), (-1, yy + 1.5), (1, yy)], 1.0, "ink", seed=seed + 20 + k, amp=0.3,
                  pass2=False, spacing=1.6)
        blob(ctx, -4, -6, 2.6, "ink", seed=seed + 4)
        blob(ctx, 4, -6, 2.6, "ink", seed=seed + 5)
        blob(ctx, -4, -7.5, 1.1, PAL["white"], seed=seed + 14, points=6, amp=0.2)
        blob(ctx, 4, -7.5, 1.1, PAL["white"], seed=seed + 15, points=6, amp=0.2)
        brush(ctx, [(-4, 3), (0, 6), (4, 3)], 2.2, "ink", seed=seed + 6, amp=0.25, pass2=False)
        # 2 chân rễ cầm bước khi chạy
        leg = math.sin(t * 16.0) * 7
        brush(ctx, [(-5, 12), (-6 + leg, 24)], 3.4, "ink", seed=seed + 7, amp=0.3, pass2=False, spacing=2.2)
        brush(ctx, [(5, 12), (6 - leg, 24)], 3.4, "ink", seed=seed + 8, amp=0.3, pass2=False, spacing=2.2)
    ctx.restore()


# =============================================================== HỎ NƯỚC ĐỒNG CỎ (pond_edge)
# Bờ ẩm, cỏ lau, sóng nước nhẹ.
def pond_edge(ctx, x, y, s=1.0, t=0.0, seed=90, ripple=0.0, tone=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # bờ bùn ẩm hình bầu dục phẳng nằm sát đất
    bank = [(math.cos(a) * 58, math.sin(a) * 16 + 10) for a in [k / 16 * TAU for k in range(16)]]
    fill_shape(ctx, bank, K.mix("umber_dk", "ink", 0.25 + 0.2 * tone), seed=seed, amp=0.9, alpha=0.65)
    # mặt nước bầu dục xanh xám mát
    water = [(math.cos(a) * 50, math.sin(a) * 12.5 + 10) for a in [k / 16 * TAU for k in range(16)]]
    w_col = K.mix((0.36, 0.48, 0.56), "ink", 0.22 + 0.2 * tone)
    shape(ctx, water, w_col, "ink", 2.0, seed=seed + 100, amp=0.5, alpha=0.94)
    # gợn sóng đồng tâm
    for k in range(3):
        ph = (t * 0.9 + k * 0.35) % 1.0
        rx = 12 + 28 * ph
        ctx.save(); ctx.translate(0, 10); ctx.scale(1.0, 0.24)
        ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU)
        ctx.set_source_rgba(*K.col("paper_lt", 0.55 * (1 - ph) * max(0.35, ripple)))
        ctx.set_line_width(2.0); ctx.stroke()
        ctx.restore()
    # bụi cỏ lau cong nhẹ ở 2 mép trái/phải bờ
    for side in (-1, 1):
        for k in range(3):
            bx = side * (44 + k * 4)
            L = 22 + k * 7
            bend = side * (6 + k * 3) + math.sin(t * 1.8 + k) * 2.0
            brush(ctx, [(bx, 12), (bx + bend * 0.4, 12 - L * 0.55), (bx + bend, 12 - L)], 2.0,
                  K.mix("sage_dk", "ink", 0.35), seed=seed + 20 + side * 5 + k, amp=0.35,
                  taper_start=0.85, taper_end=0.1, pass2=False, spacing=1.8)
    ctx.restore()


# =============================================================== ĐÀN BỒ XA (cow_distant)
def cow_distant(ctx, x, y, s=1.0, seed=110, tone=0.0, grazing=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    body_c = K.mix("paper_dk", "ink", 0.4 + 0.3 * tone)
    body = [(-14, 4), (14, 4), (18, 0), (14, -6), (6, -8), (-6, -8), (-12, -4)]
    shape(ctx, body, body_c, "ink", 1.8, seed=seed, amp=0.5)
    # đầu
    head = [(10, -4), (18, -6), (20, -2), (16, 0), (12, -2)]
    shape(ctx, head, body_c, "ink", 1.6, seed=seed + 1, amp=0.4)
    blob(ctx, 18, -4, 1.4, "ink", seed=seed + 2)
    # 4 chân ngắn
    for cx in (-10, -2, 6, 10):
        brush(ctx, [(cx, 2), (cx + (1 if cx > 0 else -1) * 1.5, 8)], 1.8, "ink", seed=seed + 10 + cx,
              amp=0.3, pass2=False, spacing=1.8)
    # vú / đốm đen trên lưng
    blob(ctx, 0, -2, 2.2, "ink", seed=seed + 20, points=6, amp=0.3)
    if grazing:
        brush(ctx, [(6, -8), (12, -12)], 1.6, "sage_dk", seed=seed + 30, amp=0.3, pass2=False, spacing=1.8)
    ctx.restore()


# =============================================================== CHÂN ẾCH XẾN QUE (frog_leg_skewer)
def frog_leg_skewer(ctx, x, y, s=1.0, ang=0.0, seed=120, roasted=False):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    # que gỗ
    brush(ctx, [(0, 6), (0, -20)], 2.6, PAL["umber"], seed=seed, amp=0.3, pass2=False, spacing=2.0)
    # 2 chân ếch xiên
    leg_col = PAL["fire_dk"] if roasted else K.mix("sage_dk", "ink", 0.35)
    for sgn in (-1, 1):
        leg = [(sgn * 6, -4), (sgn * 14, -14), (sgn * 10, -22), (sgn * 4, -20)]
        shape(ctx, leg, leg_col, "ink", 1.8, seed=seed + 1 + (sgn + 1), amp=0.4)
    # lát dầu/nước trên chân
    if roasted:
        for k in range(3):
            blob(ctx, (k - 1) * 7, -14 + k, 1.8, PAL["fire_lt"], seed=seed + 10 + k, points=6, amp=0.3, alpha=0.9)
    ctx.restore()


# =============================================================== MẠCH / VẾT NÚT (generic hatch helpers already in inkcore)

# =============================================================== MÁY KHOA HỌC (science_machine)
# 4 chân gỗ choãi giằng chéo, thùng gỗ ghép ván đai sắt đinh tán, chóp đồng thuôn nhọn
# + quả cầu đỉnh, ống hơi, tay quay, 2–3 bánh răng nan rỗng ăn khớp xoay mượt theo t.
def _gear(ctx, cx, cy, r, teeth, ang, seed, tone=0.0, spokes=4):
    """Bánh răng nan rỗng (vành răng + nan + may-ơ), quay theo ang."""
    brass = K.mix("umber_lt", "fire", 0.42 + 0.10 * tone)
    brass_lt = K.mix("paper_dk", "fire_lt", 0.52)
    brass_dk = K.mix("umber", "fire_dk", 0.32 + 0.10 * tone)
    pitch = TAU / teeth
    th = 0.26
    pts = []
    for k in range(teeth):
        a0 = ang + k * pitch
        for frac, rr in ((0.00, 1.0), (0.22, 1.0), (0.34, 1.0 + th), (0.66, 1.0 + th), (0.78, 1.0)):
            aa = a0 + frac * pitch
            pts.append((cx + math.cos(aa) * r * rr, cy + math.sin(aa) * r * rr))
    # vành răng rỗng (even-odd: ngoài răng - trong vành)
    r_in = r * 0.68
    ctx.save()
    ctx.new_path()
    wp = K.wobbly(pts, 0.35, seed, 5.0, closed=True)
    ctx.move_to(*wp[0])
    for q in wp[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.new_sub_path()
    ctx.arc(cx, cy, r_in, 0, TAU)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.set_source_rgba(*K.col(brass, 1.0))
    ctx.fill()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    # viền mực ngoài răng + trong vành
    outline(ctx, pts, 1.7, "ink", seed=seed + 1, amp=0.35, closed=True, smooth=False, double=False)
    ctx.new_path(); ctx.arc(cx, cy, r_in, 0, TAU)
    ctx.set_source_rgba(*K.col("ink", 0.90)); ctx.set_line_width(1.6); ctx.stroke()
    # highlight cung trên-phải của vành
    hi = []
    for k in range(7):
        aa = -1.05 + k * 0.16
        rr = (r_in + r * 0.96) * 0.5
        hi.append((cx + math.cos(aa) * rr, cy + math.sin(aa) * rr))
    brush(ctx, hi, 1.5, brass_lt, seed=seed + 2, amp=0.25, alpha=0.85, pass2=False, spacing=2.0,
          taper_start=0.2, taper_end=0.2)
    # hatching mực trên vành phía dưới-trái (cố định theo bánh răng)
    for k in range(6):
        aa = 2.05 + k * 0.16
        r0 = r_in + 0.6; r1 = r * 0.94
        p0 = (cx + math.cos(aa) * r0, cy + math.sin(aa) * r0)
        p1 = (cx + math.cos(aa + 0.10) * r1, cy + math.sin(aa + 0.10) * r1)
        brush(ctx, [p0, p1], 0.9, "ink", seed=seed + 10 + k, amp=0.2, alpha=0.55,
              pass2=False, spacing=2.2, taper_start=0.3, taper_end=0.3)
    # nan rỗng toả tròn
    hub_r = r * 0.22
    for k in range(spokes):
        sa = ang + k * TAU / spokes + 0.35
        ca, sn = math.cos(sa), math.sin(sa)
        nx, ny = -sn, ca
        hw0 = r * 0.085
        hw1 = r * 0.070
        r0, r1 = hub_r, r_in + 0.6
        quad = [(cx + ca * r0 + nx * hw0, cy + sn * r0 + ny * hw0),
                (cx + ca * r1 + nx * hw1, cy + sn * r1 + ny * hw1),
                (cx + ca * r1 - nx * hw1, cy + sn * r1 - ny * hw1),
                (cx + ca * r0 - nx * hw0, cy + sn * r0 - ny * hw0)]
        shape(ctx, quad, brass, "ink", 1.3, seed=seed + 20 + k, amp=0.22, smooth=False)
    # may-ơ + bu lông giữa
    ctx.new_path(); ctx.arc(cx, cy, hub_r, 0, TAU)
    ctx.set_source_rgba(*K.col(brass_dk, 1.0)); ctx.fill_preserve()
    ctx.set_source_rgba(*K.col("ink", 0.95)); ctx.set_line_width(1.7); ctx.stroke()
    blob(ctx, cx - hub_r * 0.25, cy - hub_r * 0.28, hub_r * 0.30, brass_lt, seed=seed + 30, points=7, amp=0.1, alpha=0.85)
    blob(ctx, cx, cy, hub_r * 0.28, "ink", seed=seed + 31, points=6, amp=0.08)
    ctx.restore()


def science_machine(ctx, x, y, s=1.0, t=0.0, seed=50, tone=0.0):
    """Máy Khoa Học gần nguyên bản DST: đứng trên mặt đất tại (x, y)."""
    import props_v3 as PV3
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    wood = K.mix("umber", "umber_dk", 0.28 + 0.20 * tone)
    wood_dk = K.mix("umber_dk", "ink", 0.30 + 0.25 * tone)
    wood_lt = K.mix("umber_lt", "paper_dk", 0.20)
    iron = K.mix("ink_fade", "ink", 0.38 + 0.15 * tone)
    iron_lt = K.mix("paper_sh", "ink_fade", 0.35)
    brass = K.mix("umber_lt", "fire", 0.42 + 0.10 * tone)
    brass_lt = K.mix("paper_dk", "fire_lt", 0.55)
    brass_dk = K.mix("umber", "fire_dk", 0.30 + 0.10 * tone)
    bronze = K.mix("umber", "fire_dk", 0.34 + 0.12 * tone)
    bronze_lt = K.mix("paper_dk", "fire", 0.42)

    # ---- bóng đổ mặt đất
    _shadow(ctx, 2, 1, 58, 10, a=0.22)

    # ---- 2 chân sau (vẽ trước, tối hơn)
    for sgn in (-1, 1):
        b0 = sgn * 13.0; b1 = sgn * 29.0
        leg = [(b0 - 4.2, -31), (b0 + 4.2, -31), (b1 + 4.8, -2), (b1 - 4.8, -2)]
        shape(ctx, leg, K.mix(wood_dk, "ink", 0.12), "ink", 2.0, seed=seed + 4 + sgn, amp=0.35, smooth=False)
        hatch(ctx, leg, angle=8 * sgn, spacing=4.6, width=0.9, color="ink", seed=seed + 8 + sgn, alpha=0.55, amp=0.25)
        foot = [(b1 - 4.6, -6.5), (b1 + 4.6, -6.5), (b1 + 4.9, -2), (b1 - 4.9, -2)]
        shape(ctx, foot, iron, "ink", 1.4, seed=seed + 12 + sgn, amp=0.25, smooth=False)
        blob(ctx, b1, -4.0, 1.0, iron_lt, seed=seed + 14 + sgn, points=6, amp=0.15)

    # ---- 4 chân trước choãi + giằng chéo chữ X
    for k, (p0, p1) in enumerate([((-30, -25), (35, -6.5)), ((30, -25), (-36, -6.5))]):
        brush(ctx, [p0, ((p0[0] + p1[0]) / 2 + (2 if k == 0 else -2), (p0[1] + p1[1]) / 2), p1],
              3.4, wood_lt, seed=seed + 20 + k, amp=0.35, pass2=False, spacing=2.3,
              taper_start=0.85, taper_end=0.85)
        for off in (-1.7, 1.7):
            ab = (p0[0] + off * 0.5, p0[1] + off)
            ae = (p1[0] - off * 0.5, p1[1] - off)
            brush(ctx, [ab, ((ab[0] + ae[0]) / 2, (ab[1] + ae[1]) / 2), ae], 0.9, "ink",
                  seed=seed + 24 + k, amp=0.25, alpha=0.7, pass2=False, spacing=3.0)
    blob(ctx, -2.5, -15.8, 2.6, brass_dk, seed=seed + 28, points=7, amp=0.2)
    blob(ctx, -3.2, -16.5, 0.9, brass_lt, seed=seed + 29, points=6, amp=0.1)
    for sgn in (-1, 1):
        b0 = sgn * 21.0; b1 = sgn * 43.5
        leg = [(b0 - 5.0, -32), (b0 + 5.0, -32), (b1 + 6.2, 0.5), (b1 - 6.2, 0.5)]
        shape(ctx, leg, wood, "ink", 2.5, seed=seed + 30 + sgn, amp=0.4, smooth=False)
        hatch(ctx, leg, angle=9 * sgn, spacing=4.4, width=1.1, color="ink", seed=seed + 34 + sgn, alpha=0.65, amp=0.28)
        brush(ctx, [(b0 - 1.2 * sgn, -28), (b1 - 0.8 * sgn, -2.5)], 1.0, wood_lt, seed=seed + 38 + sgn,
              amp=0.25, alpha=0.8, pass2=False, spacing=3.0)
        foot = [(b1 - 6.0, -5.5), (b1 + 6.0, -5.5), (b1 + 6.2, 0.5), (b1 - 6.2, 0.5)]
        shape(ctx, foot, iron, "ink", 1.5, seed=seed + 42 + sgn, amp=0.25, smooth=False)
        blob(ctx, b1 - 2.2 * sgn, -2.6, 1.0, iron_lt, seed=seed + 44 + sgn, points=6, amp=0.15)
        blob(ctx, b1 + 2.4 * sgn, -2.1, 1.0, iron_lt, seed=seed + 45 + sgn, points=6, amp=0.15)

    # ---- thùng gỗ ghép ván (bầu dục, phình giữa)
    barrel = [(-29, -100), (29, -100), (36, -64), (29, -26), (-29, -26), (-36, -64)]
    shape(ctx, barrel, wood, "ink", 2.8, seed=seed + 50, amp=0.55)
    hatch(ctx, [(-29, -99), (29, -99), (35, -64), (28, -27), (-28, -27), (-35, -64)],
          angle=86, spacing=7.2, width=0.9, color="ink", seed=seed + 52, alpha=0.45, amp=0.35)
    for k, fx in enumerate((-0.78, -0.52, -0.26, 0.0, 0.26, 0.52, 0.78)):
        x_t = fx * 29.0; x_m = fx * 36.0; x_b = fx * 29.0
        brush(ctx, [(x_t, -99), (x_m, -64), (x_b, -27)], 1.55, "ink", seed=seed + 55 + k,
              amp=0.35, alpha=0.78, pass2=False, spacing=2.6, taper_start=0.85, taper_end=0.85)
        if k < 6:
            xl = fx * 29.0 + 3.4
            brush(ctx, [(xl, -94), (fx * 36.0 + 4.0, -64), (xl, -32)], 1.0, wood_lt, seed=seed + 65 + k,
                  amp=0.3, alpha=0.7, pass2=False, spacing=3.0)
    for k in range(5):
        yy = -88 + k * 12.5
        xx = -22 + (k * 13) % 30
        brush(ctx, [(xx, yy), (xx + 8, yy + 1.0)], 1.0, "ink", seed=seed + 75 + k, amp=0.25,
              alpha=0.55, pass2=False, spacing=2.4)

    # ---- đai sắt ngang + đinh tán
    for bi, (yb0, yb1, hw0, hw1) in enumerate(((-94.5, -87.0, 30.2, 31.4), (-39.5, -31.0, 31.4, 29.6))):
        band = [(-hw0, yb0), (hw0, yb0), (hw1, yb1), (-hw1, yb1)]
        shape(ctx, band, iron, "ink", 2.0, seed=seed + 80 + bi, amp=0.35, smooth=False)
        brush(ctx, [(-hw0 + 2, yb0 + 1.6), (hw0 - 2, yb0 + 1.6)], 1.1, iron_lt, seed=seed + 82 + bi,
              amp=0.25, alpha=0.75, pass2=False, spacing=3.2)
        for k in range(7):
            rx = -hw0 + 4.5 + k * (2 * hw0 - 9.0) / 6.0
            yy = (yb0 + yb1) * 0.5 + 0.4 * math.sin(k * 1.7)
            blob(ctx, rx, yy, 1.55, iron_lt, seed=seed + 85 + bi * 10 + k, points=6, amp=0.18)
            blob(ctx, rx + 0.35, yy + 0.35, 0.75, "ink", seed=seed + 95 + bi * 10 + k, points=5, amp=0.1, alpha=0.8)
    for sgn in (-1, 1):
        strap = [(sgn * 31.0, -87), (sgn * 33.0, -87), (sgn * 32.0, -39), (sgn * 30.0, -39)]
        fill_shape(ctx, strap, iron, seed=seed + 100 + sgn, amp=0.25, smooth=False, alpha=0.92)
        for yy in (-82, -70, -58, -46):
            blob(ctx, sgn * 32.0, yy, 1.2, iron_lt, seed=seed + 102 + int(yy), points=6, amp=0.15)

    # ---- tay quay bên phải (phía sau bánh răng nhỡ)
    ang_big = t * 1.25
    ang_med = -ang_big * (19.5 / 11.0) + 0.35
    ang_small = -ang_big * (19.5 / 8.0) + 0.85
    mcx, mcy = 21.0, -42.0
    ca, sn = math.cos(ang_med), math.sin(ang_med)
    crank_len = 15.5
    hx, hy = mcx + ca * crank_len, mcy + sn * crank_len
    brush(ctx, [(mcx, mcy), (hx, hy)], 4.2, iron, seed=seed + 110, amp=0.2, pass2=False, spacing=2.2,
          taper_start=0.55, taper_end=0.55)
    brush(ctx, [(mcx, mcy), (hx, hy)], 1.5, iron_lt, seed=seed + 111, amp=0.15, alpha=0.8, pass2=False, spacing=2.4)
    ctx.save(); ctx.translate(hx, hy)
    ctx.new_path(); ctx.arc(0, 0, 4.3, 0, TAU)
    ctx.set_source_rgba(*K.col(wood_lt, 1.0)); ctx.fill_preserve()
    ctx.set_source_rgba(*K.col("ink", 0.95)); ctx.set_line_width(2.0); ctx.stroke()
    ctx.new_path(); ctx.arc(0, 0, 2.2, 0, TAU)
    ctx.set_source_rgba(*K.col(wood, 1.0)); ctx.fill_preserve()
    ctx.set_source_rgba(*K.col("ink", 0.5)); ctx.set_line_width(1.0); ctx.stroke()
    blob(ctx, -1.3, -1.5, 1.2, "paper_lt", seed=seed + 112, points=6, amp=0.1, alpha=0.75)
    ctx.restore()

    # ---- 3 bánh răng nan rỗng ăn khớp
    _gear(ctx, -4.0, -58.0, 19.5, 12, ang_big, seed + 120, tone=tone, spokes=4)
    _gear(ctx, 21.0, -42.0, 11.0, 8, ang_med, seed + 140, tone=tone, spokes=4)
    _gear(ctx, -20.0, -80.0, 8.0, 6, ang_small, seed + 160, tone=tone, spokes=3)

    # ---- đồng hồ áp kế mặt thùng (trên-phải)
    gx, gy, gr = 12.5, -86.5, 6.6
    ctx.new_path(); ctx.arc(gx, gy, gr + 1.6, 0, TAU)
    ctx.set_source_rgba(*K.col(brass_dk, 1.0)); ctx.fill_preserve()
    ctx.set_source_rgba(*K.col("ink", 0.95)); ctx.set_line_width(1.8); ctx.stroke()
    ctx.new_path(); ctx.arc(gx, gy, gr, 0, TAU)
    ctx.set_source_rgba(*K.col("paper_lt", 0.96)); ctx.fill()
    for k in range(7):
        aa = -math.pi * 0.85 + k * (math.pi * 1.7 / 6.0)
        p0 = (gx + math.cos(aa) * gr * 0.62, gy + math.sin(aa) * gr * 0.62)
        p1 = (gx + math.cos(aa) * gr * 0.88, gy + math.sin(aa) * gr * 0.88)
        brush(ctx, [p0, p1], 0.9, "ink", seed=seed + 170 + k, amp=0.1, pass2=False, spacing=2.2)
    na = -math.pi * 0.75 + (0.5 + 0.5 * math.sin(t * 4.6)) * math.pi * 1.35
    brush(ctx, [(gx, gy), (gx + math.cos(na) * gr * 0.72, gy + math.sin(na) * gr * 0.72)], 1.4,
          PAL["red"], seed=seed + 178, amp=0.1, pass2=False, spacing=2.0, taper_start=0.9, taper_end=0.2)
    blob(ctx, gx, gy, 1.5, "ink", seed=seed + 179, points=6, amp=0.1)

    # ---- chóp đồng thuôn nhọn + vành + quả cầu đỉnh
    rim = [(-35, -102), (35, -102), (33, -94.5), (-33, -94.5)]
    shape(ctx, rim, brass_dk, "ink", 2.2, seed=seed + 180, amp=0.35, smooth=False)
    for k in range(6):
        rx = -28 + k * 11.2
        blob(ctx, rx, -98.2, 1.35, brass_lt, seed=seed + 182 + k, points=6, amp=0.15, alpha=0.9)
    cone = [(-33, -96), (-25, -104), (-13, -119), (0, -141), (13, -119), (25, -104), (33, -96)]
    shape(ctx, cone, bronze, "ink", 2.6, seed=seed + 190, amp=0.45)
    fill_shape(ctx, [(1, -139), (11, -119), (21, -104), (29, -98.5), (6, -99), (0, -120)],
               bronze_lt, seed=seed + 192, amp=0.3, alpha=0.55, smooth=True)
    for k, (ex, ey) in enumerate(((-22, -103), (-9, -110), (9, -110), (22, -103))):
        brush(ctx, [(0.0, -140), (ex, ey)], 1.35, "ink", seed=seed + 194 + k, amp=0.3, alpha=0.78,
              pass2=False, spacing=2.6, taper_start=0.3, taper_end=0.8)
        blob(ctx, ex * 0.94, ey + 1.6, 1.25, brass_lt, seed=seed + 198 + k, points=6, amp=0.15)
    hatch(ctx, [(-31, -98), (-8, -98), (-3, -130), (-17, -115)], angle=64, spacing=3.4, width=0.9,
          color="ink", seed=seed + 202, alpha=0.55, amp=0.25)
    brush(ctx, [(0, -140), (0, -146)], 3.2, brass_dk, seed=seed + 206, amp=0.15, pass2=False, spacing=2.0)
    blob(ctx, 0, -150.0, 5.3, brass, seed=seed + 207, points=9, amp=0.3)
    ctx.new_path(); ctx.arc(0, -150.0, 5.3, 0, TAU)
    ctx.set_source_rgba(*K.col("ink", 0.9)); ctx.set_line_width(1.7); ctx.stroke()
    blob(ctx, -1.7, -151.8, 1.9, "paper_lt", seed=seed + 208, points=7, amp=0.12, alpha=0.8)

    # ---- ống hơi bên trái (cong chữ S vào thùng) + mặt bích
    pipe1 = [(-30, -74), (-43, -74), (-47, -84), (-46, -96), (-38, -104), (-27, -104), (-22, -99)]
    brush(ctx, pipe1, 8.4, "ink", seed=seed + 210, amp=0.35, pass2=False, spacing=2.4, taper_start=0.9, taper_end=0.9)
    brush(ctx, pipe1, 5.0, brass, seed=seed + 211, amp=0.30, pass2=False, spacing=2.2, taper_start=0.9, taper_end=0.9)
    brush(ctx, [(-32, -75.5), (-41, -75.5), (-45, -84), (-44.2, -94)], 1.4, brass_lt, seed=seed + 212,
          amp=0.2, alpha=0.85, pass2=False, spacing=2.6)
    for (fx, fy) in [(-34, -74), (-46.5, -90), (-30, -103.5)]:
        ctx.save(); ctx.translate(fx, fy); ctx.rotate(-0.12)
        shape(ctx, [(-4.2, -2.4), (4.2, -2.4), (4.2, 2.4), (-4.2, 2.4)], brass_dk, "ink", 1.5,
              seed=seed + 215 + int(fx), amp=0.2, smooth=False)
        blob(ctx, -2.2, 0, 0.95, brass_lt, seed=seed + 216 + int(fy), points=6, amp=0.1)
        blob(ctx, 2.0, 0.2, 0.95, brass_lt, seed=seed + 217 + int(fy), points=6, amp=0.1)
        ctx.restore()

    # ---- ống xả hơi trên phải + còi hơi
    pipe2 = [(28, -90), (40, -94), (45, -106), (45, -121)]
    brush(ctx, pipe2, 7.6, "ink", seed=seed + 220, amp=0.3, pass2=False, spacing=2.4, taper_start=0.9, taper_end=0.9)
    brush(ctx, pipe2, 4.4, brass, seed=seed + 221, amp=0.25, pass2=False, spacing=2.2, taper_start=0.9, taper_end=0.9)
    brush(ctx, [(31, -91.5), (39, -95.5), (43, -106), (43, -119)], 1.3, brass_lt, seed=seed + 222,
          amp=0.18, alpha=0.85, pass2=False, spacing=2.6)
    horn = [(40.5, -121), (49.5, -121), (52, -129), (48.5, -132), (41.5, -132), (38, -129)]
    shape(ctx, horn, brass, "ink", 1.8, seed=seed + 224, amp=0.28)
    brush(ctx, [(41, -122.5), (41.5, -130)], 1.2, brass_lt, seed=seed + 225, amp=0.15, alpha=0.85, pass2=False, spacing=2.2)
    ctx.new_path(); ctx.arc(42.5, -101, 4.6, 0, TAU)
    ctx.set_source_rgba(*K.col(PAL["red"], 0.95)); ctx.fill_preserve()
    ctx.set_source_rgba(*K.col("ink", 0.9)); ctx.set_line_width(1.6); ctx.stroke()
    ctx.new_path(); ctx.arc(42.5, -101, 1.8, 0, TAU)
    ctx.set_source_rgba(*K.col(brass_dk, 1.0)); ctx.fill()

    # ---- hơi nước phụt lên từ còi + xì van (mượt theo t)
    for k in range(2):
        u = (t * 0.42 + k * 0.5) % 1.0
        PV3.smoke(ctx, 46.5, -132, u=u, seed=seed + 230 + k, s=0.62, alpha=0.58, n=4)
    for k in range(2):
        u = (t * 0.55 + k * 0.5 + 0.22) % 1.0
        PV3.smoke(ctx, 49.0, -101, u=u * 0.8, seed=seed + 240 + k, s=0.38, alpha=0.42, n=3, spread=1.25)

    # ---- vít bắt chân thùng + mộng gỗ
    for ex in (-23, 23):
        blob(ctx, ex, -29, 2.0, iron_lt, seed=seed + 250 + int(ex), points=6, amp=0.15)
        blob(ctx, ex + 0.3, -28.7, 0.85, "ink", seed=seed + 252 + int(ex), points=5, amp=0.1)

    ctx.restore()



if __name__ == "__main__":
    import cairo
    out = os.path.dirname(os.path.abspath(__file__))
    surf, ctx = K.new_frame("paper")
    K.draw_text(ctx, "ĐẠO CỤ TẬP 02 (GẦN NGUYÊN BẢN DST)", 540, 30, K.FONT_GOTH, 100, "ink", "ct", wght=800)
    y = 260
    pine_tree(ctx, 150, y, 3.6, seed=101)
    K.draw_text(ctx, "Cây Thông", 150, y + 180, K.FONT_HAND2, 28, "ink_fade", "ct")
    pine_log(ctx, 420, y + 140, 2.6, ang=0.25, seed=11)
    K.draw_text(ctx, "Khúc Gỗ", 420, y + 200, K.FONT_HAND2, 28, "ink_fade", "ct")
    pine_cone(ctx, 560, y + 150, 2.2, seed=31)
    K.draw_text(ctx, "Hạt Thông", 560, y + 200, K.FONT_HAND2, 28, "ink_fade", "ct")
    pine_tree(ctx, 780, y, 3.6, seed=102, stump=True)
    K.draw_text(ctx, "Gốc Cọc", 780, y + 180, K.FONT_HAND2, 28, "ink_fade", "ct")
    y2 = 700
    axe(ctx, 150, y2, 2.6, ang=-0.2, seed=10)
    K.draw_text(ctx, "Rìu Đá", 150, y2 + 70, K.FONT_HAND2, 28, "ink_fade", "ct")
    axe(ctx, 330, y2, 2.6, ang=0.3, broken=True, seed=11)
    K.draw_text(ctx, "Rìu Gãy", 330, y2 + 70, K.FONT_HAND2, 28, "ink_fade", "ct")
    pickaxe(ctx, 540, y2, 2.6, ang=-0.15, seed=21)
    K.draw_text(ctx, "Cuốc Chim", 540, y2 + 70, K.FONT_HAND2, 28, "ink_fade", "ct")
    backpack(ctx, 800, y2 + 10, 2.2, seed=31)
    K.draw_text(ctx, "Ba Lô Cỏ", 800, y2 + 80, K.FONT_HAND2, 28, "ink_fade", "ct")
    y3 = 1100
    gold_boulder(ctx, 300, y3, 2.4, crack=0.5, seed=41, nuggets=3)
    K.draw_text(ctx, "Tảng Đá Vàng", 300, y3 + 90, K.FONT_HAND2, 28, "ink_fade", "ct")
    campfire(ctx, 620, y3 + 30, 2.4, t=0.4, lit=True, seed=61)
    K.draw_text(ctx, "Bãi Lửa Nhỏ", 620, y3 + 110, K.FONT_HAND2, 28, "ink_fade", "ct")
    frog(ctx, 200, 1620, 2.4, facing=1, hop=0.4, tongue=0.6, seed=71)
    K.draw_text(ctx, "Ếch Xứ Mực", 200, 1700, K.FONT_HAND2, 28, "ink_fade", "ct")
    mandrake(ctx, 480, 1640, 2.4, t=0.5, pulled=True, seed=81)
    K.draw_text(ctx, "Nhân Sâm Chạy", 480, 1720, K.FONT_HAND2, 28, "ink_fade", "ct")
    pond_edge(ctx, 760, 1620, 2.6, t=0.3, seed=91, ripple=1.0)
    K.draw_text(ctx, "Hố Nước", 760, 1700, K.FONT_HAND2, 28, "ink_fade", "ct")
    frog_leg_skewer(ctx, 900, 1640, 2.4, ang=0.1, seed=121, roasted=True)
    K.draw_text(ctx, "Chân Ếch Xiên", 900, 1720, K.FONT_HAND2, 28, "ink_fade", "ct")
    cow_distant(ctx, 260, 1460, 2.0, seed=111)
    K.draw_text(ctx, "Đàn Bò Xa", 260, 1520, K.FONT_HAND2, 28, "ink_fade", "ct")
    K.apply_paper(ctx, 0.5)
    K.save_png(surf, os.path.join(out, "props_ep02_sheet.png"))
    print("ok props_ep02 sheet")

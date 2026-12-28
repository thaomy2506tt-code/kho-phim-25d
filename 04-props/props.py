# -*- coding: utf-8 -*-
"""PROPS Xứ Mực — vật phẩm nhặt được, cây cỏ, đá, lửa, mực loang. Vẽ bằng code (pycairo)."""
import math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07-render"))
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, hatch, blob, splatter, glow, PAL
import cairo

TAU = math.tau
INK = PAL["ink"]

# ============================================================ LỬA
def _tongue(ctx, w, h, sway, color, seed, alpha=1.0, lift=0.0):
    pts = [
        (-w, 0.0), (-w * 0.95 + sway * 0.3, -h * 0.35), (-w * 0.45 + sway * 0.75, -h * 0.72),
        (sway, -h - lift), (w * 0.42 + sway * 0.8, -h * 0.66), (w * 0.98 + sway * 0.25, -h * 0.32), (w, 0.0),
        (w * 0.45, 2.2), (0.0, 3.0), (-w * 0.5, 2.0),
    ]
    wp = K.wobbly(pts, amp=w * 0.09, seed=seed, spacing=max(1.2, w * 0.32), closed=True, smooth=1)
    ctx.new_path(); K.catmull_path(ctx, wp, closed=True)
    ctx.set_source_rgba(*K.col(color, alpha)); ctx.fill()


def flame(ctx, x, y, s=3.6, t=0.0, size=1.0, seed=11, lit=1.0, glow_alpha=0.55, embers=True):
    """Ngọn lửa tại (x,y) = chân lửa (world px). s = px/unit. lit 0..1 (bập bùng/tắt dần)."""
    if lit <= 0.01:
        # khói mực mảnh khi tắt
        for i in range(3):
            u = (t * 0.6 + i / 3.0) % 1.0
            sx = x + math.sin(u * 5 + i * 2) * 6 * s * 0.3 + (i - 1) * 2
            sy = y - u * 20 * s * 0.5
            blob(ctx, sx, sy, (2.2 - u * 1.4) * size, "ink_fade", seed=seed + i + int(u * 7), points=8, amp=0.5, alpha=0.35 * (1 - u))
        return
    fl = 0.92 + 0.09 * math.sin(t * 17.0 + seed) + 0.05 * math.sin(t * 29.0 + seed * 2.3)
    fl = fl * (0.55 + 0.45 * lit)
    sw = 2.4 * math.sin(t * 11.0 + seed) + 1.2 * math.sin(t * 23.0 + seed * 3.1)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    # quầng sáng (vừa phải để không nuốt mất nhân vật)
    ctx.save(); ctx.scale(1 / s, 1 / s)
    K.glow(ctx, 0, -10 * size * s, 52 * s * size + 54, "fire", glow_alpha * lit * 0.42, additive=True)
    K.glow(ctx, 0, -8 * size * s, 27 * s * size + 30, "fire_lt", glow_alpha * lit * 0.62, additive=True)
    ctx.restore()
    # lưỡi phụ 2 bên (vẽ trước)
    if size > 0.45:
        _tongue(ctx, 4.3 * size, 11.5 * size * fl, sw * 1.4, "fire", seed + 5, alpha=0.95, lift=0.8 * math.sin(t * 13 + seed))
        _tongue(ctx, 3.8 * size, 10.0 * size * fl, -sw * 1.3, "fire", seed + 6, alpha=0.95, lift=0.8 * math.sin(t * 12 + seed + 2))
    _tongue(ctx, 7.4 * size, 22.5 * size * fl, sw, "fire_dk" if lit < 0.55 else "fire", seed + 1, alpha=0.97, lift=1.0 * math.sin(t * 15 + seed))
    _tongue(ctx, 5.2 * size, 16.0 * size * fl, sw * 1.05, "fire_lt", seed + 2, alpha=0.96, lift=0.9 * math.sin(t * 16 + seed + 1))
    _tongue(ctx, 2.9 * size, 9.6 * size * fl, sw * 1.1, "cream", seed + 3, alpha=0.95)
    # đốm than
    if embers:
        ctx.set_operator(cairo.OPERATOR_ADD) if False else None
        for i in range(6):
            u = (t * 0.85 + i / 6.0 + seed * 0.13) % 1.0
            ex = sw * (1 + u) * 1.4 + math.sin(u * 8 + i * 2.1) * 2.6
            ey = -22.5 * size * fl * (0.55 + u * 0.7)
            r = (0.75 - u * 0.55) * size
            blob(ctx, ex, ey, max(0.12, r), "fire_lt", seed=seed + 20 + i, points=6, amp=0.08, alpha=(1 - u) * 0.95 * lit)
    ctx.restore()


def torch_icon(ctx, x, y, s=3.0, ang=-0.28, t=0.0, lit=True, seed=21, show_flame=True, scale_len=1.0):
    """Bó Đuốc đứng riêng (world). Tâm xoay ở chỗ tay cầm."""
    ctx.save()
    ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    # stick
    stick = [(-1.0, 7.0), (1.0, 7.0), (1.4, -14.0), (-1.4, -14.0)]
    shape(ctx, stick, "umber", "ink", 0.95, seed=seed + 1, amp=0.3, smooth=False)
    brush(ctx, [(0.1, 5.5), (-0.25, -7.5)], 0.5, "umber_dk", seed=seed + 2, amp=0.2, pass2=False, spacing=2.6)
    # wrap head
    wrap = [(-2.6, -8.0), (2.6, -8.0), (3.4, -10.6), (2.9, -14.2), (0.2, -15.2), (-2.8, -14.0), (-3.3, -10.2)]
    shape(ctx, wrap, "umber_lt" if lit else "umber", "ink", 0.95, seed=seed + 3, amp=0.35)
    for i in range(3):
        brush(ctx, [(-2.7, -9.3 - i * 1.6), (2.7, -9.8 - i * 1.5)], 0.6, "umber_dk", seed=seed + 4 + i, amp=0.25, taper_start=0.4, taper_end=0.4, pass2=False, spacing=1.8)
    brush(ctx, [(-2.3, -6.8), (2.4, -7.1)], 0.85, "ink", seed=seed + 9, amp=0.2, pass2=False, spacing=1.6)
    # leaf/rag tie
    rag = [(1.4, -7.0), (4.2, -5.2), (2.8, -4.0), (3.8, -2.6), (1.2, -4.4)]
    shape(ctx, rag, "red", "ink", 0.7, seed=seed + 10, amp=0.25)
    ctx.restore()
    if show_flame and lit:
        tx = x + s * (-math.sin(ang) * -15.0) * 0  # tip computed below
        # tip offset in local coords: (0,-15)
        lx, ly = 0.0, -15.0
        tx = x + s * (lx * math.cos(ang) - ly * math.sin(ang))
        ty = y + s * (lx * math.sin(ang) + ly * math.cos(ang))
        flame(ctx, tx, ty, s, t, size=0.92, seed=seed + 30, lit=1.0, glow_alpha=0.6)


# ============================================================ VẬT PHẨM NHẶT
def _shadow(ctx, x, y, rx, ry, a=0.18):
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, ry / rx)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, rx)
    g.add_color_stop_rgba(0, 0.09, 0.08, 0.07, a); g.add_color_stop_rgba(0.7, 0.09, 0.08, 0.07, a * 0.6); g.add_color_stop_rgba(1, 0.09, 0.08, 0.07, 0)
    ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU); ctx.set_source(g); ctx.fill(); ctx.restore()


def dry_grass(ctx, x, y, s=3.6, seed=1, t=0.0, picked=False, sway_amp=1.0):
    """Bụi cỏ khô. picked=True: gốc cỏ đã nhặt (cụt)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 0.4, 9.5, 2.4)
    if picked:
        for i in range(4):
            bx = -4.5 + i * 3.0
            brush(ctx, [(bx, 0), (bx + (i - 1.5) * 0.9, -2.4 - 0.5 * (i % 2))], 1.7, "sage_dk", seed=seed + 30 + i, amp=0.3, taper_start=0.9, taper_end=0.3, pass2=False, spacing=1.6)
        ctx.restore(); return
    blades = [(-5.5, -13.0, -3.2), (-3.2, -17.5, -1.6), (-0.6, -15.0, -0.2), (1.4, -18.5, 1.0), (3.6, -16.0, 2.4), (5.6, -12.5, 3.6), (-1.8, -19.5, 0.2), (2.6, -13.0, 1.6), (-4.6, -9.0, -2.2)]
    for i, (tipx, tipy, bend) in enumerate(blades):
        ph = t * 2.2 + i * 0.9 + seed
        sw = (0.25 + 0.35 * (i % 3)) * math.sin(ph) * sway_amp
        bx = -2.4 + i * 0.55
        tip = (tipx + bend * 0.5 + sw * 2.2, tipy)
        mid = ((bx + tip[0]) * 0.5 + bend * 1.2, tipy * 0.55)
        col = ["sage", "umber_lt", "sage_dk", "sage", "umber_lt"][i % 5]
        brush(ctx, [(bx, 0.2), mid, tip], 2.5, "ink", seed=seed * 7 + i, amp=0.3, taper_start=0.85, taper_end=0.12, pass2=False, spacing=1.8)
        brush(ctx, [(bx, 0.2), mid, tip], 1.45, col, seed=seed * 7 + i, amp=0.2, taper_start=0.85, taper_end=0.10, pass2=False, spacing=1.8)
    # seed heads
    for k, (hx, hy) in enumerate([(-1.0, -15.2), (3.0, -15.8)]):
        sw = 0.4 * math.sin(t * 2.2 + k + seed)
        for j in range(3):
            blob(ctx, hx + sw + (j - 1) * 1.0, hy - abs(j - 1) * 0.9, 0.75, "umber_lt", seed=seed + 40 + k * 3 + j, points=6, amp=0.08)
    ctx.restore()


def twig(ctx, x, y, s=3.6, seed=2, t=0.0, picked=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 0.6, 12.5, 2.2)
    if picked:
        ctx.restore(); return
    # main branch
    main = [(-11.5, 0.6), (-5.0, -1.0), (2.0, -0.6), (11.0, 0.2)]
    brush(ctx, main, 3.3, "ink", seed=seed, amp=0.35, taper_start=0.8, taper_end=0.5, pass2=False, spacing=2.0)
    brush(ctx, main, 2.0, "umber", seed=seed, amp=0.25, taper_start=0.8, taper_end=0.5, pass2=False, spacing=2.0)
    # side twigs
    b1 = [(-4.0, -0.8), (-6.0, -5.2), (-8.6, -7.4)]
    b2 = [(3.2, -0.4), (5.6, -4.6), (7.0, -6.8)]
    for j, b in enumerate([b1, b2]):
        brush(ctx, b, 2.4, "ink", seed=seed + 3 + j, amp=0.3, taper_start=0.9, taper_end=0.35, pass2=False, spacing=1.8)
        brush(ctx, b, 1.35, "umber", seed=seed + 3 + j, amp=0.2, taper_start=0.9, taper_end=0.3, pass2=False, spacing=1.8)
    # dry leaves
    leaf1 = [(7.0, -6.8), (9.6, -8.2), (10.8, -6.2), (8.6, -5.2)]
    leaf2 = [(-8.6, -7.4), (-11.2, -8.0), (-11.6, -5.8), (-9.4, -5.4)]
    for j, lf in enumerate([leaf1, leaf2]):
        shape(ctx, lf, "sage_dk" if j == 0 else "umber_lt", "ink", 0.75, seed=seed + 10 + j, amp=0.3)
    # knothole
    blob(ctx, 0.6, -0.5, 0.85, "ink", seed=seed + 15, points=6, amp=0.1)
    ctx.restore()


def flint(ctx, x, y, s=3.6, seed=3, t=0.0, picked=False, spark=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 0.6, 7.0, 2.2)
    if picked:
        ctx.restore(); return
    pts = [(-5.6, 0.6), (-4.6, -3.6), (-1.2, -5.8), (3.4, -4.8), (5.8, -1.6), (4.4, 1.2), (-1.8, 1.6)]
    shape(ctx, pts, K.mix("ink_fade", "ink", 0.35), "ink", 1.0, seed=seed, amp=0.35, smooth=False)
    # facet sáng
    facet = [(-4.2, -3.2), (-1.2, -5.2), (0.6, -2.2), (-2.6, -0.6)]
    fill_shape(ctx, facet, "paper_sh", seed=seed + 2, amp=0.25, smooth=False)
    brush(ctx, [(-2.6, -0.6), (0.6, -2.2), (3.2, -4.2)], 0.7, "ink", seed=seed + 3, amp=0.2, pass2=False, spacing=1.6)
    hatch(ctx, [(1.2, -1.2), (5.0, -1.6), (3.8, 0.8), (0.2, 1.0)], angle=55, spacing=1.4, width=0.5, color="ink", seed=seed + 4, alpha=0.6, amp=0.2)
    if spark:
        # đốm lửa nhỏ màu cam
        for k in range(3):
            a = -0.9 + k * 0.5 + 0.2 * math.sin(t * 3 + k + seed)
            r0, r1 = 2.0, 4.4 + 0.6 * math.sin(t * 4 + k)
            brush(ctx, [(math.cos(a) * r0, -3.0 + math.sin(a) * r0), (math.cos(a) * r1, -3.0 + math.sin(a) * r1)], 0.9, "fire" if k == 1 else "fire_lt", seed=seed + 20 + k, amp=0.15, taper_start=0.3, taper_end=0.05, pass2=False, spacing=1.2)
    ctx.restore()


# ============================================================ CÂY CỐI / ĐÁ NỀN
def pinetree(ctx, x, y, s=4.0, seed=10, sway=0.0, tone=0, dark=False):
    """Cây thông mực. tone 0..1 làm tối cây (xa hơn)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 0.5, 15, 4.0, a=0.16)
    trunk_c = K.mix("umber_dk", "ink", 0.35 + 0.4 * tone)
    leaf_c = K.mix(K.mix("sage_dk", "ink", 0.42 + 0.35 * tone), "ink", 0.0)
    leaf_lt = K.mix("sage", "ink", 0.35 + 0.35 * tone)
    # trunk
    trunk = [(-2.4, 0.5), (2.4, 0.5), (1.5, -20), (-1.5, -20)]
    shape(ctx, trunk, trunk_c, "ink", 1.0, seed=seed, amp=0.4, smooth=False)
    # tiers (bottom to top): each tier is a drooping jagged skirt
    tiers = [(-14.0, 21.0, 9.0, 15.0), (-27.0, 18.0, 8.0, 13.5), (-39.0, 14.5, 7.0, 12.0), (-50.0, 11.0, 6.0, 10.5), (-60.0, 7.5, 4.5, 8.0)]
    for i, (ty, half_w, hh, top) in enumerate(tiers):
        sw = sway * (0.4 + i * 0.18)
        pts = [(-half_w * 0.25, ty - hh + 2), (-half_w * 0.55, ty - hh * 0.45), (-half_w, ty + 3.0 + i * 0.4),
               (sw - half_w * 0.55, ty - 1.6), (sw - half_w * 0.25, ty + 2.6), (sw, ty - 2.2), (sw + half_w * 0.25, ty + 2.4),
               (sw + half_w * 0.55, ty - 2.0), (half_w, ty + 2.6 + i * 0.4), (half_w * 0.55, ty - hh * 0.45), (half_w * 0.25, ty - hh + 2), (0.0, ty - hh - 2.5)]
        shape(ctx, pts, leaf_c, "ink", 1.15, seed=seed + 5 + i, amp=0.55, smooth=False)
        # lighter facet on right side
        hl = [(0.5, ty - hh + 1.5), (half_w * 0.5, ty - hh * 0.42), (half_w * 0.86, ty + 1.4), (sw + half_w * 0.2, ty - 2.0), (sw + 2, ty - hh * 0.3)]
        fill_shape(ctx, hl, leaf_lt, seed=seed + 15 + i, amp=0.35, smooth=False, alpha=0.55)
        # hatch shadow lines
        hatch(ctx, [(-half_w * 0.86, ty - 0.5), (-half_w * 0.2, ty - 1.5), (-half_w * 0.15, ty + 2.0), (-half_w * 0.6, ty + 1.2)], angle=62, spacing=1.6, width=0.5, color="ink", seed=seed + 25 + i, alpha=0.5, amp=0.25)
    ctx.restore()


def dead_tree(ctx, x, y, s=4.0, seed=20, tone=0.3):
    """Cây khô gãy cành (nền xa)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    c = K.mix("umber_dk", "ink", 0.5 + 0.4 * tone)
    _shadow(ctx, 0, 0.4, 10, 2.6, a=0.14)
    brush(ctx, [(0, 0), (-1.5, -18), (-0.5, -36), (2.0, -50)], 5.2, c, seed=seed, amp=0.8, taper_start=1.1, taper_end=0.45, pass2=False, spacing=2.6)
    for i, (bx, by, tx, ty, w) in enumerate([(-1.2, -22, -13, -32, 3.2), (-0.6, -34, 10, -44, 2.8), (-13, -32, -18, -40, 2.0), (10, -44, 16, -47, 1.8), (0.2, -43, -6, -56, 2.4), (-6, -56, -11, -61, 1.5), (2.0, -50, 5, -60, 2.0)]):
        mid = ((bx + tx) / 2 + (2 if i % 2 else -2), (by + ty) / 2)
        brush(ctx, [(bx, by), mid, (tx, ty)], w, c, seed=seed + 3 + i, amp=0.6, taper_start=1.0, taper_end=0.25, pass2=False, spacing=2.4)
    ctx.restore()


def bush(ctx, x, y, s=3.6, seed=30, sway=0.0, tone=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 0.5, 11, 3.0, a=0.16)
    c = K.mix("umber_dk", "ink", 0.3 + 0.4 * tone)
    leaf_c = K.mix(K.mix("sage_dk", "umber", 0.35), "ink", 0.25 + 0.3 * tone)
    # twig fan
    for i in range(7):
        a = -2.55 + i * 0.37
        L = 11 + 4 * (i % 3)
        tip = (math.cos(a) * L * 0.7 + sway * 1.5, -0.5 + math.sin(a) * L * 0.75)
        brush(ctx, [(0, 0), (tip[0] * 0.5 + (i - 3) * 0.5, tip[1] * 0.55), tip], 2.0, c, seed=seed + i, amp=0.5, taper_start=0.9, taper_end=0.25, pass2=False, spacing=1.8)
    # leaf clusters
    for i, (lx, ly, r) in enumerate([(-6.5, -9.5, 4.4), (0.5, -12.5, 5.2), (6.5, -9.0, 4.2), (-2.5, -5.0, 3.8), (3.5, -4.5, 3.6)]):
        pts = [(lx + math.cos(a) * r * (0.85 + 0.3 * K.h01(seed, i, a)) + sway, ly + math.sin(a) * r * 0.8) for a in [k / 8 * TAU for k in range(8)]]
        shape(ctx, pts, leaf_c, "ink", 0.95, seed=seed + 10 + i, amp=0.5)
    ctx.restore()


def boulder(ctx, x, y, s=3.6, seed=40, tone=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 0.6, 15, 4.2, a=0.18)
    base_c = K.mix("paper_sh", "ink", 0.35 + 0.35 * tone)
    pts = [(-12, 0.8), (-13, -5.5), (-8, -11.5), (-1.5, -14.0), (5.5, -12.0), (11.5, -7.0), (13.2, -1.0), (9.5, 1.4), (-2.0, 1.8)]
    shape(ctx, pts, base_c, "ink", 1.2, seed=seed, amp=0.6, smooth=True)
    # facets
    top_f = [(-8.5, -6.0), (-7.2, -10.5), (-1.2, -13.0), (4.6, -11.2), (1.5, -7.4), (-3.5, -5.4)]
    fill_shape(ctx, top_f, K.mix(base_c, "paper_lt", 0.45), seed=seed + 1, amp=0.4, smooth=False)
    shape(ctx, top_f, None, "ink", 0.8, seed=seed + 2, amp=0.4, smooth=False)
    brush(ctx, [(-3.5, -5.4), (2.8, -4.6), (10.6, -5.8)], 0.8, "ink", seed=seed + 3, amp=0.3, pass2=False, spacing=2.2)
    hatch(ctx, [(-11.2, -0.8), (-3.5, -1.2), (-1.2, 1.2), (-9.4, 0.8)], angle=58, spacing=1.5, width=0.55, color="ink", seed=seed + 4, alpha=0.55, amp=0.25)
    hatch(ctx, [(3.2, -3.4), (11.8, -4.8), (11.0, 0.2), (4.2, 0.8)], angle=58, spacing=1.7, width=0.55, color="ink", seed=seed + 5, alpha=0.5, amp=0.25)
    ctx.restore()


def pebble(ctx, x, y, s=3.6, seed=50, tone=0.2):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    pts = [(-3.0, 0.4), (-2.8, -1.6), (-0.6, -2.8), (2.0, -2.2), (3.0, -0.2), (1.4, 1.0), (-1.2, 1.0)]
    shape(ctx, pts, K.mix("paper_sh", "ink", 0.4 + 0.3 * tone), "ink", 0.7, seed=seed, amp=0.3)
    ctx.restore()


def small_tuft(ctx, x, y, s=3.6, seed=60, tone=0.25, sway=0.0):
    """Cỏ mực nhỏ trang trí nền (không nhặt được)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    c = K.mix("sage_dk", "ink", 0.35 + 0.3 * tone)
    for i in range(4):
        a = -1.9 + i * 0.32 + sway * 0.06
        L = 3.4 + (i % 2) * 1.2
        tip = (math.cos(a) * L * 0.9 + sway * 0.5, math.sin(a) * L)
        brush(ctx, [(i * 0.7 - 1.0, 0), (tip[0] * 0.5, tip[1] * 0.6), tip], 1.05, c, seed=seed + i, amp=0.2, taper_start=0.9, taper_end=0.1, pass2=False, spacing=1.4)
    ctx.restore()


# ============================================================ MỰC LOANG / VÒNG SÁNG
def ink_creep_contour(edge, amount, t, seed, W=K.W, H=K.H, depth=520.0):
    """Trả về list điểm contour mực loang từ 1 mép. amount 0..1 -> độ sâu (phi tuyến)."""
    d = depth * (amount ** 1.15)
    pts = []
    n = 24
    for i in range(n + 1):
        u = i / n
        if edge in ("top", "bottom"):
            x = -20 + u * (W + 40)
            phase = u * 5.0 + seed
            wob = math.sin(phase + t * 1.1) * 0.055 + math.sin(phase * 2.3 + 1.7 - t * 0.8) * 0.035 + math.sin(phase * 4.7 + t * 1.9) * 0.018
            dd = d * (0.82 + wob * 2.2 + 0.18 * math.sin(u * 2.2 + seed * 0.7))
            y = dd if edge == "top" else H - dd
            pts.append((x, y))
        else:
            y = -20 + u * (H + 40)
            phase = u * 4.0 + seed
            wob = math.sin(phase + t * 1.1) * 0.055 + math.sin(phase * 2.3 + 1.7 - t * 0.8) * 0.035 + math.sin(phase * 4.7 + t * 1.9) * 0.018
            dd = d * (0.82 + wob * 2.2 + 0.18 * math.sin(u * 2.2 + seed * 0.7))
            x = dd if edge == "left" else W - dd
            pts.append((x, y))
    return pts


def draw_ink_layer(ctx, amount, t=0.0, seed=3, W=K.W, H=K.H, depth=520.0, edges=("top", "bottom", "left", "right"), color=(0.075, 0.065, 0.08), alpha=0.97, holes=(), drips=True):
    """Vẽ mực loang từ các mép. holes: list (cx, cy, r_soft) sẽ khoét lỗ (vùng sáng lửa) bằng DEST_OUT.
    Gọi hàm này trong push_group riêng để DEST_OUT chỉ tác động lên lớp mực."""
    if amount <= 0.001:
        return
    ctx.save()
    c = color
    for e_i, edge in enumerate(edges):
        pts = ink_creep_contour(edge, amount, t, seed + e_i * 7.3, W, H, depth)
        ctx.new_path()
        if edge == "top":
            ctx.move_to(-20, -20); ctx.line_to(W + 20, -20)
            for p in reversed(pts): ctx.line_to(*p)
        elif edge == "bottom":
            ctx.move_to(-20, H + 20); ctx.line_to(W + 20, H + 20)
            for p in reversed(pts): ctx.line_to(*p)
        elif edge == "left":
            ctx.move_to(-20, -20); ctx.line_to(-20, H + 20)
            for p in reversed(pts): ctx.line_to(*p)
        else:
            ctx.move_to(W + 20, -20); ctx.line_to(W + 20, H + 20)
            for p in reversed(pts): ctx.line_to(*p)
        ctx.close_path()
        ctx.set_source_rgba(c[0], c[1], c[2], alpha)
        ctx.fill()
        # lớp viền xốp phía trong (bọt mực)
        for k in range(0, len(pts), 2):
            p = pts[k]
            r = (8 + 16 * K.h01(seed, e_i, k, "r")) * min(1.0, amount * 2.2)
            nx, ny = (0, -1) if edge == "top" else (0, 1) if edge == "bottom" else (1, 0) if edge == "left" else (-1, 0)
            blob(ctx, p[0] + nx * r * 0.4, p[1] + ny * r * 0.4, r, (c[0], c[1], c[2]), seed=seed * 31 + e_i * 100 + k, points=9, amp=r * 0.22, alpha=alpha)
            if drips and k % 4 == 0:
                rr = 4 + 8 * K.h01(seed, e_i, k, "d")
                blob(ctx, p[0] - nx * rr * 1.6 + (K.h01(seed, e_i, k, "dd") - 0.5) * 40, p[1] - ny * rr * 1.6, rr * 0.55, c, seed=seed * 37 + e_i * 100 + k, points=8, amp=rr * 0.2, alpha=alpha)
    # khoét lỗ sáng
    if holes:
        ctx.set_operator(cairo.OPERATOR_DEST_OUT)
        for (hx, hy, hr) in holes:
            g = cairo.RadialGradient(hx, hy, hr * 0.55, hx, hy, hr)
            g.add_color_stop_rgba(0, 1, 1, 1, 1)
            g.add_color_stop_rgba(0.6, 1, 1, 1, 0.92)
            g.add_color_stop_rgba(1, 1, 1, 1, 0.0)
            ctx.set_source(g)
            ctx.new_path(); ctx.arc(hx, hy, hr, 0, TAU); ctx.fill()
    ctx.restore()


def firelight(ctx, cx, cy, radius, t=0.0, seed=5, dark=0.82, warm=0.55, dark_col=(0.06, 0.055, 0.09)):
    """Lớp tối phủ toàn khung + khoét vòng sáng ấm quanh lửa (vẽ sau cùng trước HUD)."""
    flick = 1.0 + 0.035 * math.sin(t * 13.0 + seed) + 0.02 * math.sin(t * 27.0 + seed * 2)
    R = radius * flick
    ctx.save()
    # 1) lớp tối có lỗ khoét mềm
    ctx.push_group()
    ctx.set_source_rgba(dark_col[0], dark_col[1], dark_col[2], dark)
    ctx.paint()
    ctx.set_operator(cairo.OPERATOR_DEST_OUT)
    g = cairo.RadialGradient(cx, cy, R * 0.25, cx, cy, R)
    g.add_color_stop_rgba(0, 1, 1, 1, 1.0)
    g.add_color_stop_rgba(0.55, 1, 1, 1, 0.92)
    g.add_color_stop_rgba(0.82, 1, 1, 1, 0.45)
    g.add_color_stop_rgba(1, 1, 1, 1, 0.0)
    ctx.set_source(g); ctx.new_path(); ctx.arc(cx, cy, R, 0, TAU); ctx.fill()
    ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.pop_group_to_source()
    ctx.paint()
    # 2) ánh ấm cộng thêm trong vòng sáng
    ctx.set_operator(cairo.OPERATOR_SOFT_LIGHT)
    g2 = cairo.RadialGradient(cx, cy, R * 0.05, cx, cy, R * 0.82)
    g2.add_color_stop_rgba(0, 1.0, 0.70, 0.32, warm)
    g2.add_color_stop_rgba(0.55, 0.98, 0.55, 0.2, warm * 0.45)
    g2.add_color_stop_rgba(1, 0.9, 0.45, 0.15, 0.0)
    ctx.set_source(g2); ctx.new_path(); ctx.arc(cx, cy, R * 0.82, 0, TAU); ctx.fill()
    ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.restore()


def pink_light_ring(ctx, cx, cy, radius, t=0.0, alpha=0.5):
    """Vòng sáng đẩy lùi bóng tối (hiệu ứng sóng xung kích khi vung đuốc)."""
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_ADD)
    g = cairo.RadialGradient(cx, cy, radius * 0.72, cx, cy, radius * 1.06)
    g.add_color_stop_rgba(0, 1.0, 0.62, 0.22, 0.0)
    g.add_color_stop_rgba(0.6, 1.0, 0.66, 0.26, alpha * 0.55)
    g.add_color_stop_rgba(0.84, 1.0, 0.86, 0.5, alpha)
    g.add_color_stop_rgba(1, 1.0, 0.6, 0.2, 0.0)
    ctx.set_source(g); ctx.new_path(); ctx.arc(cx, cy, radius * 1.06, 0, TAU); ctx.fill()
    ctx.restore()


def sparkle(ctx, x, y, size=30.0, alpha=1.0, color="fire_lt", rot=0.0, seed=0):
    if alpha <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    pts = []
    for k in range(8):
        a = k / 8 * TAU
        rr = size * (1.0 if k % 2 == 0 else 0.28)
        pts.append((math.cos(a) * rr, math.sin(a) * rr))
    ctx.new_path(); K.poly_path(ctx, pts)
    ctx.set_source_rgba(*K.col(color, alpha)); ctx.fill()
    glow(ctx, 0, 0, size * 1.6, "fire_lt", 0.5 * alpha, additive=True)
    ctx.restore()


if __name__ == "__main__":
    out = os.path.dirname(os.path.abspath(__file__))
    surf, ctx = K.new_frame("paper")
    K.draw_text(ctx, "VẬT PHẨM XỨ MỰC", 540, 30, K.FONT_GOTH, 110, "ink", "ct", wght=800)
    # row 1 items at gameplay scale
    S = 4.2
    dry_grass(ctx, 130, 380, S, seed=1, t=0.3)
    dry_grass(ctx, 280, 380, S, seed=1, t=0.3, picked=True)
    twig(ctx, 440, 380, S, seed=2)
    flint(ctx, 600, 380, S, seed=3, t=0.4)
    K.draw_text(ctx, "Cỏ Khô", 130, 405, K.FONT_HAND2, 30, "ink_fade", "ct")
    K.draw_text(ctx, "đã nhặt", 280, 405, K.FONT_HAND2, 30, "ink_fade", "ct")
    K.draw_text(ctx, "Cành Khô", 440, 405, K.FONT_HAND2, 30, "ink_fade", "ct")
    K.draw_text(ctx, "Đá Lửa", 600, 405, K.FONT_HAND2, 30, "ink_fade", "ct")
    torch_icon(ctx, 790, 360, 4.0, ang=-0.3, t=0.6, lit=True)
    K.draw_text(ctx, "Bó Đuốc", 790, 405, K.FONT_HAND2, 30, "ink_fade", "ct")
    # row 2: world objects
    pinetree(ctx, 180, 980, 4.2, seed=11)
    pinetree(ctx, 390, 980, 3.2, seed=12, tone=0.4)
    dead_tree(ctx, 580, 980, 4.0, seed=21)
    bush(ctx, 760, 980, 4.0, seed=31)
    boulder(ctx, 930, 980, 4.0, seed=41)
    for i, (nm, xx) in enumerate([("Thông mực", 180), ("Thông xa", 390), ("Cây khô", 580), ("Bụi khô", 760), ("Mỏm đá", 930)]):
        K.draw_text(ctx, nm, xx, 1005, K.FONT_HAND2, 30, "ink_fade", "ct")
    # row 3: flame sizes & lit states
    flame(ctx, 160, 1260, 5.5, t=0.4, size=1.0, seed=3)
    flame(ctx, 420, 1260, 3.6, t=0.9, size=1.0, seed=4)
    flame(ctx, 650, 1260, 3.6, t=1.3, size=1.0, seed=5, lit=0.45)
    flame(ctx, 860, 1260, 3.6, t=1.3, size=1.0, seed=6, lit=0.0)
    K.draw_text(ctx, "lửa lớn", 160, 1285, K.FONT_HAND2, 30, "ink_fade", "ct")
    K.draw_text(ctx, "lửa đuốc", 420, 1285, K.FONT_HAND2, 30, "ink_fade", "ct")
    K.draw_text(ctx, "còn 45%", 650, 1285, K.FONT_HAND2, 30, "ink_fade", "ct")
    K.draw_text(ctx, "tắt", 860, 1285, K.FONT_HAND2, 30, "ink_fade", "ct")
    # row 4: ink creep demo in dark panel
    ctx.save()
    ctx.rectangle(60, 1380, 960, 480); ctx.clip()
    ctx.set_source_rgb(0.93, 0.88, 0.78); ctx.paint()
    ctx.push_group()
    draw_ink_layer(ctx, 0.34, t=0.5, seed=4, depth=520, holes=[(540, 1640, 240)])
    ctx.pop_group_to_source(); ctx.paint()
    flame(ctx, 540, 1700, 5.0, t=0.4, size=1.0, seed=8)
    ctx.restore()
    K.draw_text(ctx, "mực loang 4 mép + khoét vòng sáng lửa", 540, 1870, K.FONT_HAND2, 30, "ink_fade", "ct")
    K.apply_paper(ctx, 0.85)
    K.save_png(surf, os.path.join(out, "props_sheet.png"))
    print("ok")

# -*- coding: utf-8 -*-
"""ĐÔI MẮT LỚN TRONG MỰC — sinh vật ẩn mình (mùa 1 giai đoạn đầu chỉ lộ mắt).
Vẽ trên nền tối: quầng mực mềm (gradient) + vài vệt mực ngoằn ngoèo + đôi mắt trắng tự phát sáng."""
import math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07-render"))
import inkcore as K
from inkcore import brush, shape, blob, fill_shape
import cairo

INK = (0.06, 0.052, 0.07)
TAU = math.tau


def _halo(ctx, x, y, r, col, a, add=False):
    if a <= 0.002 or r <= 0.5:
        return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0.0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(0.45, col[0], col[1], col[2], a * 0.55)
    g.add_color_stop_rgba(0.8, col[0], col[1], col[2], a * 0.16)
    g.add_color_stop_rgba(1.0, col[0], col[1], col[2], 0.0)
    ctx.save()
    if add:
        ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.new_path(); ctx.arc(x, y, r, 0, TAU); ctx.set_source(g); ctx.fill()
    ctx.restore()


def draw(ctx, cx, cy, size=200.0, open_=1.0, look=(0.0, 0.0), alpha=1.0, slant=0.16, t=0.0, seed=77, glow=1.0, gap=1.02, tendrils=True):
    """Vẽ đôi mắt trắng lớn trong mực. size = bán kính dọc của mỗi mắt (px).
    open_: 0 (nhắm) .. 1 (mở to) .. 1.15. look: (-1..1, -1..1) hướng liếc."""
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    ro = max(0.02, min(1.15, open_))

    # ---- 1) quầng mực mềm bao quanh (không bao giờ thành mảng đa giác)
    wob = 1.0 + 0.03 * math.sin(t * 1.3 + seed)
    _halo(ctx, 0, size * 0.05, size * 2.9 * wob, INK, 0.62 * alpha * min(1.0, 0.35 + ro * 0.8))
    _halo(ctx, 0, size * 0.05, size * 1.9 * wob, INK, 0.55 * alpha * min(1.0, 0.3 + ro * 0.8))

    # ---- 2) vệt mực / xúc tu mảnh toả ra từ hai góc mắt (vẽ run tay)
    if tendrils and ro > 0.25:
        ta = alpha * min(1.0, (ro - 0.25) / 0.4)
        for side in (-1, 1):
            for k, (ox, oy, L, ang, w) in enumerate([
                (1.62, -0.62, 1.05, -0.95, 0.085),
                (1.86, -0.10, 0.90, -0.20, 0.070),
                (1.70, 0.34, 0.80, 0.42, 0.060),
                (1.15, -0.92, 0.75, -1.35, 0.055),
            ]):
                base = (side * size * ox, size * oy + (0.0 if side < 0 else size * 0.05))
                fl = 0.08 * math.sin(t * 1.6 + k * 1.3 + side + seed * 0.1)
                a = ang * (1 if side > 0 else -1) + fl + (math.pi if side > 0 else 0.0)
                # hướng bay ra ngoài: trái cho mắt trái, phải cho mắt phải
                dx_out = (1 if side > 0 else -1) * math.cos(ang * 0.75 + fl)
                dy_out = math.sin(ang * 0.75 + fl) - (0.35 if k < 2 else 0.1)
                n = math.hypot(dx_out, dy_out) or 1.0
                dx_out /= n; dy_out /= n
                mx = base[0] + dx_out * size * L * 0.5 + (dy_out) * size * 0.12 * side
                my = base[1] + dy_out * size * L * 0.5 - (dx_out) * size * 0.10
                ex = base[0] + dx_out * size * L
                ey = base[1] + dy_out * size * L
                brush(ctx, [base, (mx, my), (ex, ey)], size * w, K.mix("ink", INK, 0.6), seed=seed + 60 + side * 7 + k,
                      amp=size * 0.035, taper_start=1.0, taper_end=0.08, pass2=False, spacing=max(2.0, size * 0.06), alpha=ta * 0.95)
        # vài giọt mực nhỏ lơ lửng
        for k in range(5):
            a = k / 5 * TAU + 0.6 + 0.1 * math.sin(t * 0.9 + k)
            d = size * (2.05 + 0.35 * K.h01(seed, k, "dd")) * (0.85 + 0.15 * ro)
            blob(ctx, math.cos(a) * d, math.sin(a) * d * 0.7 + size * 0.05, size * (0.06 + 0.05 * K.h01(seed, k, "rr")), K.mix("ink", INK, 0.6),
                 seed=seed + 80 + k, points=7, amp=size * 0.012, alpha=ta * 0.75)

    rx = size * 1.02
    ry = size * 1.08
    for side in (-1, 1):
        ex = side * size * gap
        ey = 0.0 if side < 0 else size * 0.05
        ctx.save()
        ctx.translate(ex, ey)
        ctx.rotate(side * slant)
        ry2 = ry * ro
        if ry2 < 0.08 * ry:
            # nhắm: nét mi cong mờ (tro ấm, chìm dần vào mực)
            brush(ctx, [(-rx, 0.0), (0, size * 0.10), (rx, 0.0)], size * 0.05, (0.60, 0.53, 0.45), seed=seed + 20 + side, amp=size * 0.02, taper_start=0.35, taper_end=0.35, pass2=False, spacing=max(2.0, size * 0.05), alpha=alpha * 0.6)
        else:
            # hào quang trắng (tự phát sáng trong mực)
            if glow > 0:
                _halo(ctx, 0, 0, rx * 1.75, (1.0, 0.92, 0.78), 0.20 * glow * alpha, add=True)
                _halo(ctx, 0, 0, rx * 2.5, (1.0, 0.72, 0.45), 0.07 * glow * alpha, add=True)
            # tròng trắng (bầu dục hơi nhọn 2 góc)
            ctx.save()
            ctx.scale(rx, ry2)
            ctx.new_path()
            ctx.move_to(-1.0, 0.0)
            ctx.curve_to(-0.62, -0.86, 0.62, -0.86, 1.0, 0.0)
            ctx.curve_to(0.62, 0.86, -0.62, 0.86, -1.0, 0.0)
            ctx.close_path()
            ctx.restore()
            ctx.set_source_rgba(*K.col("paper_lt", alpha))
            ctx.fill()
            # viền mực quanh mắt
            ctx.save(); ctx.scale(rx, ry2)
            ctx.new_path()
            ctx.move_to(-1.0, 0.0)
            ctx.curve_to(-0.62, -0.86, 0.62, -0.86, 1.0, 0.0)
            ctx.curve_to(0.62, 0.86, -0.62, 0.86, -1.0, 0.0)
            ctx.close_path()
            ctx.restore()
            ctx.set_source_rgba(*K.col(INK, alpha)); ctx.set_line_width(size * 0.07); ctx.stroke()
            # con ngươi khe dọc, liếc theo look (hơi co lại khi sợ)
            px = look[0] * rx * 0.42
            py = look[1] * ry2 * 0.42
            narrow = 0.24 - 0.05 * max(0.0, ro - 0.9) / 0.15
            ctx.save()
            ctx.translate(px, py)
            ctx.scale(rx * narrow, ry2 * 0.62)
            ctx.new_path(); ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
            ctx.set_source_rgba(*K.col(INK, alpha)); ctx.fill()
            # glint
            blob(ctx, px - rx * 0.11, py - ry2 * 0.25, size * 0.085, "white", seed=seed + 30 + side, points=6, amp=size * 0.008, alpha=alpha)
            # mí trên (sẫm)
            ctx.save(); ctx.scale(rx, ry2)
            brush(ctx, [(-1.0, 0.0), (-0.55, -0.8), (0.0, -0.98), (0.55, -0.8), (1.0, 0.0)], 0.11, INK, seed=seed + 40 + side, amp=0.05, taper_start=0.4, taper_end=0.4, pass2=False, spacing=0.12, alpha=alpha)
            ctx.restore()
        ctx.restore()
    ctx.restore()


if __name__ == "__main__":
    out = os.path.dirname(os.path.abspath(__file__))
    # bản 1: trên nền giấy (kiểm tra hình)
    surf, ctx = K.new_frame("paper_sh")
    ctx.set_source_rgba(0.80, 0.72, 0.58, 1.0); ctx.paint()
    ctx.set_operator(cairo.OPERATOR_MULTIPLY); ctx.set_source_surface(K.paper_texture(1080, 1920, 5), 0, 0); ctx.paint_with_alpha(0.8); ctx.set_operator(cairo.OPERATOR_OVER)
    K.draw_text(ctx, "ĐÔI MẮT LỚN", 540, 44, K.FONT_GOTH, 104, "ink", "ct", wght=800)
    draw(ctx, 540, 380, size=150, open_=1.0, look=(0.3, 0.1))
    draw(ctx, 540, 830, size=110, open_=0.6, look=(0.0, 0.4))
    draw(ctx, 540, 1150, size=110, open_=0.05, look=(0, 0))
    draw(ctx, 540, 1520, size=100, open_=1.1, look=(-0.6, 0.2))
    K.draw_text(ctx, "mở to", 860, 360, K.FONT_HAND2, 32, "ink_fade", "lt")
    K.draw_text(ctx, "lim dim", 800, 810, K.FONT_HAND2, 32, "ink_fade", "lt")
    K.draw_text(ctx, "nhắm", 800, 1130, K.FONT_HAND2, 32, "ink_fade", "lt")
    K.draw_text(ctx, "liếc trái", 800, 1500, K.FONT_HAND2, 32, "ink_fade", "lt")
    K.save_png(surf, os.path.join(out, "mat_lon_sheet.png"))
    # bản 2: trong bóng tối mực (như hậu cảnh đêm)
    surf2, ctx2 = K.new_frame("paper")
    g = cairo.LinearGradient(0, 0, 0, 1920)
    g.add_color_stop_rgb(0, 0.09, 0.08, 0.11); g.add_color_stop_rgb(1, 0.05, 0.045, 0.07)
    ctx2.rectangle(0, 0, 1080, 1920); ctx2.set_source(g); ctx2.fill()
    draw(ctx2, 540, 560, size=168, open_=1.0, look=(-0.35, 0.4), glow=0.9, seed=77, t=0.3)
    draw(ctx2, 540, 1350, size=120, open_=0.02, look=(-0.3, 0.3), glow=0.5, seed=78, t=0.3)
    K.save_png(surf2, os.path.join(out, "mat_lon_sheet_dark.png"))
    print("ok")

# -*- coding: utf-8 -*-
"""THỎ MỰC — sinh vật nhỏ trong Xứ Mực: cục mực tròn tai dài, mắt trắng. Rig blob đơn giản + tai lá."""
import math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07-render"))
import inkcore as K
from inkcore import brush, fill_shape, shape, blob

TAU = math.tau
INK = (0.08, 0.07, 0.065)

def draw(ctx, x, y, s=3.0, facing=1, hop=0.0, alert=0.0, look=0.0, t=0.0, seed=700, alpha=1.0):
    """hop: 0..1 (1 = đang nhảy lên, thân giãn), alert: 0..1 (dựng tai), look: -1..1 (liếc mắt)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(facing * s, s)
    # ground shadow
    ctx.save(); ctx.new_path(); ctx.translate(0, 0); ctx.scale(1, 0.26); ctx.arc(0, 0, 7.5 * (1 - 0.35 * hop), 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.09, 0.08, 0.07, 0.20 * alpha); ctx.fill()
    lift = hop * 10.0
    sy = 1.0 + 0.16 * hop
    sx = 1.0 - 0.10 * hop
    ctx.translate(0, -lift)
    ctx.scale(sx, sy)
    if alpha < 0.999:
        ctx.push_group()
    # tail
    blob(ctx, -7.0, -6.5, 2.5, INK, seed=seed + 1, points=8, amp=0.3)
    # ears
    ear_a = -0.12 - 0.25 * alert
    for i, (bx, ang, L) in enumerate([(-1.6, -0.42 - 0.34 * alert, 12.5), (2.0, -0.18 - 0.22 * alert, 12.0)]):
        a = ang + 0.05 * math.sin(t * 3.0 + i * 2.0)
        tip = (bx + math.sin(a) * L, -8.5 - math.cos(a) * L)
        pts = [(bx - 2.1, -8.0), (tip[0] - 2.0, tip[1] + 3.5), (tip[0], tip[1]), (tip[0] + 2.3, tip[1] + 3.8), (bx + 2.3, -8.0)]
        shape(ctx, pts, INK, INK, 0.8, seed=seed + 10 + i, amp=0.35)
        # inner ear accent
        brush(ctx, [(bx, -9.5), ((bx + tip[0]) / 2, (tip[1] - 9.5) / 2)], 0.7, "ink_fade", seed=seed + 14 + i, amp=0.2, taper_start=0.6, taper_end=0.2, pass2=False, spacing=1.8)
    # body blob
    body = [(-7.2, -6.0), (-6.2, -12.0), (-2.0, -15.2), (3.2, -15.0), (7.0, -11.6), (7.8, -6.4), (5.2, -1.4), (1.0, 0.2), (-3.8, -0.6), (-6.8, -3.0)]
    shape(ctx, body, INK, INK, 0.8, seed=seed + 20, amp=0.45)
    # eyes: two white ovals with ink slit/pupil
    for i, (ex, ey, rx, ry) in enumerate([(2.4, -10.6, 2.3, 2.7), (5.8, -10.2, 1.9, 2.4)]):
        ctx.save(); ctx.translate(ex + look * 0.7, ey); ctx.scale(rx, ry)
        ctx.new_path(); ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        ctx.set_source_rgba(*K.col("paper_lt", alpha)); ctx.fill()
        blob(ctx, ex + look * 1.3, ey + 0.2, 0.95 if i == 0 else 0.85, INK, seed=seed + 30 + i, points=6, amp=0.05)
        blob(ctx, ex + look * 1.3 - 0.35, ey - 0.4, 0.32, "white", seed=seed + 33 + i, points=5, amp=0.02)
    # nose + whisker dots
    blob(ctx, 7.2, -7.2, 0.9, "red", seed=seed + 36, points=6, amp=0.08)
    for i in range(2):
        blob(ctx, 5.2 + i * 1.6, -6.2 + i * 0.5, 0.28, "paper_sh", seed=seed + 38 + i, points=5, amp=0.03, alpha=0.9)
    # belly fur line hint
    brush(ctx, [(-2.5, -3.6), (1.0, -2.6), (4.2, -4.0)], 0.75, "ink_fade", seed=seed + 40, amp=0.25, taper_start=0.3, taper_end=0.3, pass2=False, spacing=1.8)
    if alpha < 0.999:
        ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()

if __name__ == "__main__":
    out = os.path.dirname(os.path.abspath(__file__))
    surf, ctx = K.new_frame("paper")
    K.draw_text(ctx, "THỎ MỰC", 540, 60, K.FONT_GOTH, 130, "ink", "ct", wght=800)
    draw(ctx, 220, 560, 6.0, hop=0.0, alert=0.0)
    draw(ctx, 540, 560, 6.0, hop=0.9, alert=0.8)
    draw(ctx, 860, 560, 6.0, facing=-1, hop=0.3, alert=0.3, look=-0.7)
    K.draw_text(ctx, "đứng", 220, 600, K.FONT_HAND2, 34, "ink_fade", "ct")
    K.draw_text(ctx, "nhảy / giật mình", 540, 600, K.FONT_HAND2, 34, "ink_fade", "ct")
    K.draw_text(ctx, "quay trái, liếc", 860, 600, K.FONT_HAND2, 34, "ink_fade", "ct")
    # scale test (gameplay)
    for i in range(3):
        draw(ctx, 240 + i * 300, 1100, 3.0, hop=0.2 * i, alert=0.5 * i, t=i)
    K.draw_text(ctx, "cỡ trong gameplay (s=3.0)", 540, 1140, K.FONT_HAND2, 34, "ink_fade", "ct")
    K.apply_paper(ctx, 0.85)
    K.save_png(surf, os.path.join(out, "tho_muc_sheet.png"))
    print("ok")

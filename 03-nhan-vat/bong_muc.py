# -*- coding: utf-8 -*-
"""BÓNG MỰC — bóng mực đen nhỏ sinh ra từ vũng mực khi Vối mất tỉnh táo (Mất não ≥ 72%).
Thân mực đen bóng, lưng gù có gai mực, hai tay dài vuốt nhọn, hai mắt trắng phát sáng,
miệng rách hình răng cưa trắng; bò sát đất rồi lao tới cắn rút máu. Sợ lửa.

Toạ độ gốc (x, y) = điểm chạm đất giữa thân; hướng nhìn mặc định +x (facing=1).
draw(ctx, x, y, s=1.0, t=0.0, facing=1, seed=0, look=(0.55, 0.2), mouth=0.2, lunge=0.0,
     rise=1.0, eye=1.0, glow=1.0, alpha=1.0, dissolve=0.0)
Trả về dict toạ độ màn hình: head, mouth, hand.
"""
import math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07-render"))
import inkcore as K
from inkcore import brush, fill_shape, shape, blob, splatter, glow
import cairo

TAU = math.tau

def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))

INK = (0.042, 0.035, 0.052)
INK2 = (0.028, 0.024, 0.036)
RIM = (0.34, 0.27, 0.44)
WHITE = (0.985, 0.962, 0.905)
RED = (0.76, 0.21, 0.15)

BODY_PTS = [
    (-64, 2), (-54, -4), (-48, -18), (-36, -30), (-22, -42), (-6, -50), (10, -53),
    (24, -49), (36, -43), (46, -35), (54, -25), (59, -13), (57, -3), (48, 3),
    (40, 7), (31, 2), (21, 9), (10, 3), (-2, 10), (-14, 4), (-27, 10), (-39, 4), (-52, 8), (-62, 5),
]
RIM_PTS = [(-52, -6), (-36, -28), (-18, -44), (4, -51), (26, -48), (44, -36), (55, -22)]


def _arm(ctx, shoulder, hand, bend, w, col, fingers=3, fl=15.0, alpha=1.0, seed=0, spread=0.42):
    """Tay mực: cẳng tay cong + vuốt nhọn xoè ra."""
    sx, sy = shoulder
    hx, hy = hand
    mx, my = (sx + hx) / 2.0, (sy + hy) / 2.0 - bend
    arm = [(sx, sy), ((sx + mx) / 2.0 + 1.5, (sy + my) / 2.0 - bend * 0.3), (mx, my), ((mx + hx) / 2.0, (my + hy) / 2.0 + bend * 0.1), (hx, hy)]
    brush(ctx, arm, w, col, seed=seed, amp=0.7, alpha=alpha, taper_start=1.0, taper_end=0.55, pass2=False, spacing=3.0)
    blob(ctx, hx, hy, w * 0.62, col, seed=seed + 3, points=7, amp=0.5, alpha=alpha)
    for k in range(fingers):
        a = -spread + (2 * spread) * (k / max(1, fingers - 1)) + 0.10 * math.sin(seed * 1.7 + k)
        L = fl * (0.85 + 0.25 * math.cos(k - (fingers - 1) / 2.0))
        p0 = (hx, hy)
        p1 = (hx + math.cos(a) * L * 0.55, hy + math.sin(a) * L * 0.55 - 2.0)
        p2 = (hx + math.cos(a + 0.22) * L, hy + math.sin(a + 0.22) * L + 2.0)
        brush(ctx, [p0, p1, p2], w * 0.46, col, seed=seed + 10 + k, amp=0.4, alpha=alpha, taper_start=0.8, taper_end=0.05, pass2=False, spacing=3.0)


def _eye(ctx, ex, ey, rx, ry, rot, look, eye, glow_a, seed):
    ctx.save()
    ctx.translate(ex, ey)
    ctx.rotate(rot)
    eo = max(0.05, min(1.15, eye))
    if glow_a > 0.01:
        glow(ctx, 0, 0, rx * 4.6, "paper_lt", 0.22 * glow_a * min(1.0, eo + 0.2), additive=True)
    # tròng trắng hình hạnh nhân
    pts = []
    for i in range(18):
        a = i / 18.0 * TAU
        pts.append((math.cos(a) * rx, math.sin(a) * ry * eo))
    ctx.new_path()
    for i, (px, py) in enumerate(pts):
        if i == 0:
            ctx.move_to(px, py)
        else:
            ctx.line_to(px, py)
    ctx.close_path()
    ctx.set_source_rgba(*K.col(WHITE, 1.0)); ctx.fill()
    ctx.set_source_rgba(*K.col(INK, 1.0)); ctx.set_line_width(max(1.6, rx * 0.24)); ctx.stroke()
    # con ngươi khe dọc, liếc theo look
    px = look[0] * rx * 0.42
    py = look[1] * ry * 0.40 * eo
    ctx.save()
    ctx.translate(px, py)
    ctx.scale(rx * 0.30, max(1.0, ry * 0.62 * eo))
    ctx.new_path(); ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
    ctx.set_source_rgba(*K.col(INK, 1.0)); ctx.fill()
    blob(ctx, px - rx * 0.12, py - ry * eo * 0.26, max(1.0, rx * 0.13), "white", seed=seed, points=6, amp=0.2, alpha=0.95)
    ctx.restore()


def draw(ctx, x, y, s=1.0, t=0.0, facing=1, seed=0, look=(0.55, 0.2), mouth=0.2, lunge=0.0,
         rise=1.0, eye=1.0, glow=1.0, alpha=1.0, dissolve=0.0, bob=None, body_col=None, rim=True):
    d_ = max(0.0, min(1.0, dissolve))
    a_all = alpha * (1.0 - max(0.0, (d_ - 0.86) / 0.14))
    if a_all <= 0.01 or rise <= 0.01:
        return None
    bcol = body_col or INK
    ctx.save()
    # lao tới: cả thân trườn về phía trước
    ctx.translate(x + facing * 18.0 * lunge * s, y)
    ctx.scale(s * facing, s)
    ctx.push_group()
    # trồi lên khỏi mặt đất: kẹp phần dưới + trượt lên
    if rise < 0.999:
        ctx.save()
        ctx.rectangle(-280, -360, 560, 365)
        ctx.clip()
        ctx.translate(0, 52.0 * (1.0 - rise))
    bb = (0.0 if bob is None else bob) + (0.0 if bob == 0 else 0.0)
    if bob is None:
        ctx.translate(0, 1.8 * math.sin(t * 2.7 + seed * 1.3))
    else:
        ctx.translate(0, bob)
    # tan vào mực: cả thân lún dần xuống dưới mặt đất (kẹp theo đường đất + trượt xuống)
    if d_ > 0.001:
        ctx.save()
        ctx.rectangle(-280, -420, 560, 425)
        ctx.clip()
        ctx.translate(0, 58.0 * d_)
    # vệt mực loang phía sau đuôi (vũng nhỏ)
    ctx.save(); ctx.scale(1.0, 0.20)
    blob(ctx, -52, 14, 34, INK2, seed=seed + 41, points=11, amp=5.0, alpha=0.85)
    ctx.restore()
    # đuôi mực ngoằn ngoèo
    wg = 4.0 * math.sin(t * 3.1 + seed)
    brush(ctx, [(-58, -4), (-76, -10 + wg), (-94, -4 - wg * 0.7)], 9.0, bcol, seed=seed + 5, amp=1.2, alpha=1.0, taper_start=1.0, taper_end=0.15, pass2=False, spacing=4.0)
    blob(ctx, -97, -4 - wg * 0.7, 6.2, bcol, seed=seed + 6, points=7, amp=1.0)
    # tay xa (sẫm hơn, phía sau thân)
    hf = (54 + 24 * lunge, -9 - 7 * lunge)
    _arm(ctx, (40, -24), hf, bend=6.0, w=7.5, col=INK2, fingers=2, fl=12.5, seed=seed + 31, spread=0.34)
    # thân mực gù lưng
    fill_shape(ctx, BODY_PTS, bcol, seed=seed + 2, amp=1.2, alpha=1.0, smooth=True, spacing=5.0)
    # gai mực trên lưng
    for k, (gx, gy, ang, ln) in enumerate([(-24, -43, -0.55, 13), (-4, -52, -0.22, 16), (17, -52, 0.12, 15), (36, -43, 0.48, 11)]):
        fl = 0.5 * math.sin(t * 4.0 + k + seed)
        tipx = gx + math.cos(-1.35 + ang + fl) * ln
        tipy = gy + math.sin(-1.35 + ang + fl) * ln
        brush(ctx, [(gx, gy), (tipx, tipy)], 5.2, bcol, seed=seed + 50 + k, amp=0.5, alpha=1.0, taper_start=1.0, taper_end=0.05, pass2=False, spacing=2.5)
    # viền sáng tím mờ dọc sống lưng cho silhouette đọc được trên nền mực
    if rim:
        brush(ctx, RIM_PTS, 2.6, RIM, seed=seed + 8, amp=1.0, alpha=0.50, taper_start=0.15, taper_end=0.25, pass2=False, spacing=4.5)
    # giọt mực nhỏ dưới bụng
    for k, (dx, dy, rr) in enumerate([(-40, 10, 3.6), (-16, 12, 3.0), (10, 13, 4.0), (34, 10, 3.2)]):
        blob(ctx, dx, dy, rr, bcol, seed=seed + 60 + k, points=7, amp=0.6, alpha=1.0)
    # tay gần + vuốt
    hand = (48 + 34 * lunge, -11 - 11 * lunge)
    _arm(ctx, (26, -27), hand, bend=7.0 + 4.0 * lunge, w=9.0, col=bcol, fingers=3, fl=16.0 + 2.0 * lunge, seed=seed + 21 + int(lunge * 3), spread=0.46)
    # mắt (2 mắt trắng lệch nhau theo phối cảnh 3/4)
    look_x = 0.55 + 0.35 * lunge
    _eye(ctx, 34, -41, 8.0, 6.8, -0.30, (look_x, look[1]), eye, glow, seed + 71)
    _eye(ctx, 50, -33, 6.2, 5.4, -0.24, (look_x, look[1]), eye * 0.96, glow, seed + 73)
    # miệng rách hình răng cưa (trắng phát sáng)
    m = max(0.0, min(1.0, mouth))
    if m > 0.02 and eye > 0.2:
        top = [(25, -20), (36, -23), (48, -22), (58, -15)]
        bot = [(57, -12 - 7 * m), (48, -8 - 10 * m), (38, -9 - 11 * m), (29, -14 - 8 * m)]
        maw = top + bot
        fill_shape(ctx, maw, WHITE, seed=seed + 81, amp=0.7, alpha=0.97, smooth=True, spacing=4.0)
        # răng mực cưa
        th = 3.6 + 3.4 * m
        for k, (tx, ty, dirn, hh) in enumerate([(33, -21.3, 1, th), (42, -22.4, 1, th * 1.15), (51, -20.6, 1, th * 0.9),
                                                 (38, -9.6 - 9.6 * m, -1, th * 0.9), (47, -8.6 - 8.6 * m, -1, th * 1.1)]):
            ctx.new_path()
            ctx.move_to(tx - 3.4, ty - dirn * 0.8)
            ctx.line_to(tx + 0.4, ty + dirn * hh)
            ctx.line_to(tx + 3.4, ty - dirn * 0.8)
            ctx.close_path()
            ctx.set_source_rgba(*K.col(INK, 1.0)); ctx.fill()
    if d_ > 0.001:
        ctx.restore()
    if rise < 0.999:
        ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a_all)
    # khi tan vào mực: vũng mực loang ra + giọt mực bắn lên
    if d_ > 0.01:
        u = 1.0 - (1.0 - d_) ** 2
        ctx.save()
        ctx.save(); ctx.scale(1.0, 0.22)
        blob(ctx, -6, 6, 46 + 46 * u, INK, seed=seed + 131, points=13, amp=7.0, alpha=(1.0 - d_ * 0.55) * 0.95)
        blob(ctx, -34, 8, 24 + 22 * u, INK2, seed=seed + 132, points=9, amp=5.0, alpha=(1.0 - d_ * 0.55) * 0.9)
        ctx.restore()
        for k in range(9):
            ang = -2.72 + k * 0.43 + 0.12 * math.sin(seed * 1.3 + k * 2.1)
            spd = 52.0 + 18.0 * ((k * 37 + seed) % 7) / 7.0
            rr = 10.0 + spd * u
            bx = 6.0 + math.cos(ang) * rr * 1.05
            by = -18.0 + math.sin(ang) * rr * 0.82 + 16.0 * u * u
            rad = max(0.8, (7.2 - 4.6 * u) * (0.75 + 0.35 * (k % 3)))
            blob(ctx, bx, by, rad, INK if k % 3 else INK2, seed=seed + 140 + k, points=7, amp=1.0, alpha=clamp(1.15 - d_ * 1.05))
        ctx.restore()
    out = dict(head=ctx.user_to_device(40, -42),
               mouth=ctx.user_to_device(44, -18),
               hand=ctx.user_to_device(48 + 34 * lunge, -(11 + 11 * lunge)))
    ctx.restore()
    return out


def draw_bite_fx(ctx, x, y, u, s=1.0, seed=0, facing=1, alpha=1.0):
    """Vết cắn lúc trúng đòn: 3 vệt vuốt đỏ son + giọt bắn (u: 0 → 1)."""
    if u < 0.0 or u > 1.0:
        return
    env = (1.0 - u) ** 1.25
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * facing, s)
    ctx.push_group()
    # loé giấy sau vệt cắn
    if u < 0.28:
        a0 = (1.0 - u / 0.28)
        glow(ctx, 0, 0, 66, "red", 0.42 * a0 * alpha, additive=True)
        glow(ctx, 0, 0, 34, "paper_lt", 0.35 * a0 * alpha, additive=True)
    # 3 vệt vuốt chéo
    for k in range(3):
        ox = (k - 1) * 15.0
        oy = (k - 1) * -4.0
        st = 1.0 - 0.22 * u - 0.12 * abs(k - 1)
        pts = [(-30 * st + ox, 20 + oy), (-8 * st + ox, -4 + oy), (16 * st + ox, -22 + oy), (34 * st + ox, -30 + oy)]
        brush(ctx, pts, 9.0, INK, seed=seed + k, amp=1.4, alpha=0.85 * env * alpha, taper_start=0.15, taper_end=0.08, pass2=False, spacing=4.0)
        brush(ctx, pts, 5.2, RED, seed=seed + 10 + k, amp=1.2, alpha=1.0 * env * alpha, taper_start=0.18, taper_end=0.06, pass2=False, spacing=4.0)
        brush(ctx, [(pts[1][0], pts[1][1]), (pts[2][0], pts[2][1]), (pts[3][0], pts[3][1])], 1.8, "paper_lt", seed=seed + 20 + k, amp=0.6, alpha=0.85 * env * alpha, taper_start=0.3, taper_end=0.1, pass2=False, spacing=4.0)
    # giọt đỏ bắn ra
    rr = 26 + 30 * ease_out_(min(1.0, u * 1.6))
    for k in range(7):
        a = -2.65 + k * 0.44 + 0.15 * math.sin(seed + k)
        d = rr * (0.55 + 0.55 * ((k * 13 + seed) % 7) / 7.0)
        bx = math.cos(a) * d
        by = math.sin(a) * d * 0.85 + 20 * u * u
        blob(ctx, bx, by, max(0.5, (4.8 - 2.2 * u) * (0.7 + 0.35 * (k % 3))), RED, seed=seed + 30 + k, points=7, amp=0.6, alpha=env * alpha)
    ctx.pop_group_to_source(); ctx.paint()
    ctx.restore()


def ease_out_(x):
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


if __name__ == "__main__":
    out = os.path.dirname(os.path.abspath(__file__))
    surf, ctx = K.new_frame("paper")
    g = cairo.LinearGradient(0, 0, 0, 1500)
    g.add_color_stop_rgb(0, 0.10, 0.085, 0.11); g.add_color_stop_rgb(1, 0.055, 0.048, 0.066)
    ctx.rectangle(0, 0, 1080, 1500); ctx.set_source(g); ctx.fill()
    # nền sáng mô phỏng vùng lửa
    glow(ctx, 300, 900, 420, "fire", 0.30, additive=False)
    draw(ctx, 250, 520, 2.3, t=0.4, seed=1, mouth=0.12, lunge=0.0, rise=1.0)
    draw(ctx, 790, 520, 2.3, t=0.9, seed=2, facing=-1, mouth=0.9, lunge=0.85, rise=1.0, look=(0.8, 0.4))
    draw(ctx, 260, 960, 2.3, t=0.3, seed=3, mouth=0.35, lunge=0.35, rise=0.45)
    draw(ctx, 800, 960, 2.3, t=0.1, seed=4, facing=-1, mouth=0.9, lunge=0.2, eye=0.05, dissolve=0.45)
    draw(ctx, 250, 1300, 1.7, t=0.6, seed=5, mouth=0.5, lunge=0.6)
    draw_bite_fx(ctx, 760, 1250, 0.22, 2.2, seed=3)
    K.draw_text(ctx, "BÓNG MỰC — bóng mực đen nhỏ (Mất não ≥ 72%)", 540, 40, K.FONT_GOTH, 54, "paper_lt", "ct", wght=800)
    K.save_png(surf, os.path.join(out, "bong_muc_sheet.png"))
    print("ok")

# -*- coding: utf-8 -*-
"""PROPS V3 — đạo cụ & hiệu ứng mới cho kịch bản v3 Tập 01 Xứ Mực.
Toàn bộ vẽ bằng code (pycairo) cùng phong cách mực/giấy của props.py.
Gồm: hộp mực, nắp hộp, quyển sách (đóng/mở), vũng mực loang, cỏ dài, vòi mực,
cánh tay bóng tối, khói, tia xèo, sao hoa mắt…
"""
import math, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for sub in ("07-render",):
    p = os.path.join(ROOT, sub)
    if p not in sys.path:
        sys.path.insert(0, p)
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, hatch, blob, splatter, glow

TAU = math.tau
INK = K.PAL["ink"]


def _h01(*a):
    return K.h01(*a)


def _rot(x, y, a):
    c, s = math.cos(a), math.sin(a)
    return (x * c - y * s, x * s + y * c)


# ---------------------------------------------------------------- HỘP MỰC
def inkbox(ctx, x, y, s=1.0, ang=0.0, label=True, open_mouth=0.0, alpha=1.0, shadow=True):
    """Hộp mực giấy cứng màu mực, nhãn giấy 'MỰC'. Tâm hộp ở (x,y); ang = góc xoay (rad).
    open_mouth: 0..1 — miệng hộp mở tối om (khi đang đổ)."""
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    if shadow:
        ctx.save(); ctx.translate(5, 8)
        ctx.new_path(); K.poly_path(ctx, [(-62, -88), (62, -88), (64, 92), (-60, 92)])
        ctx.set_source_rgba(0.09, 0.075, 0.07, 0.20 * alpha); ctx.fill(); ctx.restore()
    body = [(-62, -88), (62, -88), (64, 88), (-60, 90)]
    shape(ctx, body, (0.145, 0.120, 0.145), "ink", 5.0, seed=811, amp=1.4, alpha=alpha)
    # cạnh hộp sáng
    edge = [(-62, -88), (-52, -76), (-50, 76), (-60, 90)]
    fill_shape(ctx, edge, (0.27, 0.22, 0.27), seed=812, amp=1.0, alpha=0.85 * alpha, smooth=False)
    inner = [(-44, -70), (50, -70), (52, 72), (-42, 74)]
    outline(ctx, inner, 2.6, (0.44, 0.36, 0.42), seed=813, amp=1.1, closed=True, alpha=0.65 * alpha, double=False)
    # vệt mực loang trên hộp
    blob(ctx, -18, -58, 15, (0.06, 0.05, 0.065), seed=818, points=9, amp=3.0, alpha=0.55 * alpha, sx=1.5, sy=0.6)
    if label:
        lab = [(-34, -44), (42, -44), (42, 36), (-34, 36)]
        shape(ctx, lab, "cream", "ink", 3.4, seed=814, amp=1.0, alpha=alpha)
        # chữ MỰC vẽ tay
        K.draw_text(ctx, "MỰC", 0, -15, K.FONT_HAND, 30, "ink", "cm", alpha=alpha, wght=800)
        # giọt mực đỏ son dưới chữ
        drop = [(4, 6), (14, 20), (11, 30), (4, 35), (-3, 30), (-6, 20)]
        shape(ctx, drop, "red_dk", "ink", 1.6, seed=815, amp=0.5, alpha=alpha)
        blob(ctx, 1, 22, 3.0, "paper_lt", seed=816, points=6, amp=0.2, alpha=0.6 * alpha)
    # miệng hộp khi đã bật nắp
    if open_mouth > 0.01:
        m = open_mouth
        mouth = [(-56, -88 + 12 * m), (56, -88 + 12 * m), (64, -88 - 30 * m), (-64, -88 - 30 * m)]
        shape(ctx, mouth, (0.035, 0.030, 0.042), "ink", 4.0, seed=817, amp=1.2, alpha=alpha)
    ctx.restore()


def inkbox_lid(ctx, x, y, s=1.0, ang=0.0, alpha=1.0):
    """Nắp hộp mực (thanh giấy cứng mỏng) — dùng cho cảnh nắp bật bay."""
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    pts = [(-68, -12), (68, -12), (68, 12), (-68, 12)]
    shape(ctx, pts, (0.20, 0.165, 0.20), "ink", 4.0, seed=821, amp=1.0, alpha=alpha, smooth=False)
    brush(ctx, [(-50, -4), (0, -5.5), (50, -4)], 2.2, (0.42, 0.34, 0.40), seed=822, amp=0.6, alpha=0.7 * alpha, pass2=False)
    K.draw_text(ctx, "MỰC", 0, 1, K.FONT_HAND, 20, "cream", "cm", alpha=0.85 * alpha, wght=800)
    ctx.restore()


# ---------------------------------------------------------------- SÁCH
def closed_book(ctx, x, y, s=1.0, ang=0.0, alpha=1.0, seed=31, glow_a=0.0, sigil=True):
    """Quyển sách cũ đóng: bìa da sẫm, góc giấy ngà, đinh ốc bốn góc, ấn triện mực."""
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    if glow_a > 0.01:
        glow(ctx, 0, 0, 120, "paper_lt", 0.35 * glow_a, additive=True)
    ctx.save(); ctx.translate(5, 7)
    ctx.new_path(); K.poly_path(ctx, [(-58, -76), (58, -76), (58, 76), (-58, 76)]); ctx.restore()
    ctx.set_source_rgba(0.08, 0.07, 0.06, 0.22 * alpha); ctx.fill()
    pages = [(48, -72), (64, -68), (64, 72), (48, 76)]
    fill_shape(ctx, pages, "paper_lt", seed=seed + 1, amp=0.7, alpha=alpha, smooth=False)
    for k in range(4):
        xx = 51 + k * 3.2
        brush(ctx, [(xx, -68 + k), (xx + 0.6, 70 - k)], 1.1, "paper_sh", seed=seed + 2 + k, amp=0.4, alpha=0.8 * alpha, pass2=False)
    cover = [(-58, -76), (50, -78), (50, 78), (-58, 76)]
    shape(ctx, cover, (0.235, 0.165, 0.165), "ink", 4.2, seed=seed + 7, amp=1.3, alpha=alpha)
    inner = [(-46, -64), (38, -66), (38, 66), (-46, 64)]
    outline(ctx, inner, 2.2, (0.46, 0.33, 0.25), seed=seed + 8, amp=1.0, closed=True, alpha=0.75 * alpha, double=False)
    spine = [(-58, -76), (-38, -73), (-38, 73), (-58, 76)]
    fill_shape(ctx, spine, (0.16, 0.115, 0.12), seed=seed + 9, amp=0.8, alpha=alpha, smooth=False)
    for k in range(3):
        yy = -44 + k * 40
        brush(ctx, [(-55, yy), (-41, yy + 2)], 3.4, (0.60, 0.45, 0.28), seed=seed + 10 + k, amp=0.5, alpha=0.75 * alpha, pass2=False)
    if sigil:
        sig = [(-4, -34), (24, -28), (28, 2), (8, 26), (-14, 10), (-18, -16)]
        shape(ctx, sig, (0.075, 0.065, 0.08), "ink", 2.0, seed=seed + 14, amp=1.4, alpha=alpha)
        glow(ctx, 4, -4, 34, "paper_lt", 0.72 * alpha, additive=True)
        ctx.save(); ctx.translate(4, -4); ctx.scale(1.0, 0.72)
        ctx.new_path(); ctx.arc(0, 0, 13, 0, TAU); ctx.restore()
        ctx.set_source_rgba(0.96, 0.93, 0.86, 0.95 * alpha); ctx.fill()
        ctx.save(); ctx.translate(4, -4); ctx.scale(4.2, 9.5)
        ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_source_rgba(0.07, 0.06, 0.075, 0.98 * alpha); ctx.fill()
    ctx.restore()


def open_book(ctx, x, y, s=1.0, ang=0.0, alpha=1.0, glow_a=0.35, flip=0.0, seed=41, shadow=True, ruled=True):
    """Sách mở (nhìn chính diện hơi nghiêng): hai trang giấy ngà, gáy giữa, bìa da sẫm phía sau.
    flip 0..1: lật một tờ từ phải sang trái. Toạ độ nội bộ: trang trái x∈[-130,-5], phải x∈[5,130], y∈[-90,96]."""
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    if glow_a > 0.01:
        glow(ctx, 0, 0, 250, "paper_lt", 0.30 * glow_a * alpha, additive=True)
        glow(ctx, 0, 0, 150, "fire_lt", 0.18 * glow_a * alpha, additive=True)
    if shadow:
        ctx.save(); ctx.translate(7, 12)
        ctx.new_path(); K.poly_path(ctx, [(-150, -106), (150, -106), (146, 116), (-146, 116)])
        ctx.set_source_rgba(0.08, 0.06, 0.05, 0.24 * alpha); ctx.fill(); ctx.restore()
    # bìa da
    cover = [(-150, -102), (150, -102), (146, 112), (-146, 112)]
    shape(ctx, cover, (0.235, 0.165, 0.165), "ink", 5.0, seed=seed, amp=1.6, alpha=alpha, smooth=False)
    inner_c = [(-139, -93), (139, -93), (135, 103), (-135, 103)]
    outline(ctx, inner_c, 2.4, (0.50, 0.36, 0.26), seed=seed + 1, amp=1.0, closed=True, alpha=0.8 * alpha, double=False)
    # mép giấy hai bên
    for sgn in (-1, 1):
        for k in range(3):
            xx = sgn * (133 + k * 2.4)
            brush(ctx, [(xx, -90 + k), (xx - sgn * 1.0, 100 - k)], 1.3, "paper_dk", seed=seed + 3 + k + (sgn + 1) * 5, amp=0.5, alpha=0.85 * alpha, pass2=False)
    # hai trang
    lp = [(-132, -90), (-4, -84), (-4, 92), (-128, 98)]
    rp = [(4, -84), (132, -90), (128, 98), (4, 92)]
    shape(ctx, lp, K.mix("paper_lt", "paper", 0.42), "ink", 2.8, seed=seed + 11, amp=1.1, alpha=alpha, smooth=False)
    shape(ctx, rp, "paper_lt", "ink", 2.8, seed=seed + 12, amp=1.1, alpha=alpha, smooth=False)
    # bóng gáy
    for sgn, sd in ((-1, seed + 13), (1, seed + 14)):
        gpts = [(sgn * 4, -84), (sgn * 22, -83), (sgn * 22, 92), (sgn * 4, 92)]
        K.fill_shape(ctx, gpts, K.mix("paper_sh", "paper", 0.35), seed=sd, amp=1.0, alpha=0.42 * alpha, spacing=4)
    brush(ctx, [(0, -88), (0.6, 0), (0, 96)], 3.2, "ink", seed=seed + 15, amp=0.6, alpha=0.85 * alpha, taper_start=0.2, taper_end=0.2, pass2=False)
    if ruled:
        for sgn in (-1, 1):
            for k in range(6):
                yy = -62 + k * 27
                x0 = sgn * 16; x1 = sgn * 116
                brush(ctx, [(x0, yy + 2), ((x0 + x1) / 2, yy), (x1, yy + 2 + sgn)], 1.2, "paper_sh", seed=seed + 20 + k + (sgn + 1) * 9, amp=0.6, alpha=0.33 * alpha, pass2=False)
    # tờ giấy đang lật
    if 0.001 < flip < 0.999:
        ang_f = math.pi * flip
        xe = 132 * math.cos(ang_f)
        lift = 30 * math.sin(ang_f)
        leaf = [(0, -86), (xe * 0.55, -92 - lift * 0.5), (xe, -86 - lift), (xe, 98 - lift), (xe * 0.55, 96 - lift * 0.4), (0, 94)]
        shape(ctx, leaf, K.mix("paper_lt", "cream", 0.4), "ink", 2.6, seed=seed + 30 + int(flip * 30), amp=1.2, alpha=alpha, smooth=False)
    ctx.restore()


def book_xy(x, y, s=1.0, ang=0.0, p=(0.0, 0.0)):
    """Đổi toạ độ trang sách (p) sang toạ độ màn hình khi sách đặt tại (x,y), scale s, góc ang."""
    dx, dy = p[0] * s, p[1] * s
    rx, ry = _rot(dx, dy, ang)
    return (x + rx, y + ry)


# ---------------------------------------------------------------- MỰC LOANG / VŨNG
def ink_spill(ctx, x, y, k=1.0, t=0.0, seed=7, alpha=0.96, rx=None, ry=None, gloss=True):
    """Vũng mực loang lớn dần theo k (0..1): bóng đen bóng với vệt sáng và bọt mực."""
    if k <= 0.005:
        return
    RX = rx if rx is not None else 46 + 190 * k
    RY = ry if ry is not None else 11 + 40 * k
    pts = []
    for i in range(16):
        a = i / 16 * TAU
        wob = 1.0 + 0.16 * math.sin(a * 3 + seed) + 0.07 * math.sin(a * 5 + t * 1.4 + seed * 2)
        pts.append((x + math.cos(a) * RX * wob, y + math.sin(a) * RY * wob))
    fill_shape(ctx, pts, (0.060, 0.052, 0.070), seed=seed, amp=max(2.0, RX * 0.035), alpha=alpha, spacing=max(7, RX * 0.12))
    # viền mực sẫm + quầng loang
    outline(ctx, pts, max(3.0, RX * 0.022), (0.028, 0.024, 0.036), seed=seed + 1, amp=max(1.5, RX * 0.02), closed=True, alpha=alpha, double=False)
    # bọt / giọt văng quanh mép
    n = int(6 + 8 * min(1.0, k))
    for i in range(n):
        a = _h01(seed, i, "a") * TAU + t * 0.05
        rr = 1.02 + 0.22 * _h01(seed, i, "r")
        px = x + math.cos(a) * RX * rr
        py = y + math.sin(a) * RY * rr * 1.15
        rad = (2.5 + 6.0 * _h01(seed, i, "q")) * (0.5 + 0.6 * k)
        blob(ctx, px, py, rad, (0.06, 0.05, 0.07), seed=seed + 40 + i, points=8, amp=rad * 0.2, alpha=alpha * 0.92, sx=1.25, sy=0.75)
    if gloss and RX > 20:
        # vệt phản chiếu cong
        for j, (ox, oy, fl) in enumerate([(-0.42, -0.30, 0.30), (-0.10, -0.52, 0.22), (0.30, -0.24, 0.16)]):
            gx = x + ox * RX; gy = y + oy * RY * 2.2
            brush(ctx, [(gx - fl * RX, gy + 2), (gx, gy - 2.2), (gx + fl * RX, gy + 2)],
                  max(2.2, RX * 0.03), (0.44, 0.40, 0.52), seed=seed + 60 + j, amp=1.2, alpha=0.42 * alpha, taper_start=0.3, taper_end=0.3, pass2=False)


def ink_splash(ctx, x, y, u=0.0, s=1.0, seed=3, alpha=1.0, n=9, col=(0.06, 0.05, 0.07)):
    """Toé mực khi vật rơi xuống vũng: u 0→1."""
    if not (0.0 <= u < 1.0):
        return
    e = 1 - (1 - u) ** 2
    # vòng gợn
    for i in range(2):
        uu = max(0.0, min(1.0, u * 1.15 - i * 0.16))
        if 0.02 < uu < 0.99:
            rx = (26 + 150 * e) * s * (1 - i * 0.28)
            ctx.save(); ctx.translate(x, y); ctx.scale(1.0, 0.30)
            ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU)
            ctx.set_source_rgba(col[0], col[1], col[2], (1 - uu) ** 1.3 * 0.85 * alpha)
            ctx.set_line_width(max(2.0, (7 - i * 2) * (1 - uu)) * s); ctx.stroke(); ctx.restore()
    # cột mực bắn lên
    for k in range(n):
        a = -math.pi * (0.16 + 0.68 * _h01(seed, k, "a"))
        sp = (240 + 250 * _h01(seed, k, "v")) * s
        vx = math.cos(a) * sp * 0.55
        vy = math.sin(a) * sp
        px = x + vx * u * 1.25
        py = y + vy * u * 1.25 + 520 * s * u * u
        r = (9 + 9 * _h01(seed, k, "r")) * s * (1 - u * 0.7) * (0.4 + 0.6 * min(1.0, u * 5))
        if u < 0.97:
            blob(ctx, px, py, r, col, seed=seed * 13 + k, points=8, amp=r * 0.25, alpha=alpha * (1 - u * 0.5))
            if u > 0.2:
                blob(ctx, px - vx * 0.05, py - vy * 0.06 - 10 * s * u, r * 0.42, col, seed=seed * 17 + k, points=7, amp=r * 0.1, alpha=alpha * 0.8)


# ---------------------------------------------------------------- CỎ DÀI
def tall_grass(ctx, x, y, h=1.0, seed=1, t=0.0, n=6, alpha=1.0, tone=0, sway=1.0, lean=0.0):
    """Bụi cỏ dài (cao 40–95px × h) — lá dài cong, đầu nhọn, đung đưa theo gió.
    Dùng để dựng 'thảm cỏ dài' phía trước nhân vật (vẽ đè lên chân)."""
    if alpha <= 0.01:
        return
    ctx.save()
    swayv = math.sin(t * 1.7 + seed * 0.7) * 4.6 * h * sway
    for i in range(n):
        q = _h01(seed, i, "q")
        bx = x + (i - (n - 1) / 2.0) * 6.4 * h + (_h01(seed, i, "x") - 0.5) * 4.0 * h
        L = (46 + 50 * q) * h
        tipx = bx + (_h01(seed, i, "l") - 0.5) * 30.0 * h + lean * L * 0.5 + swayv * (0.35 + 0.65 * q)
        tipy = y - L
        midx = bx + (tipx - bx) * 0.42 + (_h01(seed, i, "m") - 0.5) * 8.0 * h
        midy = y - L * 0.58
        cols = ["sage_dk", "umber_lt", "sage", "umber_dk"]
        col = cols[(i + tone) % 4]
        pts = [(bx, y + 2), (midx, midy), (tipx, tipy)]
        brush(ctx, pts, 6.2 * h, "ink", seed=seed * 11 + i, amp=2.2 * h, alpha=0.92 * alpha,
              taper_start=0.85, taper_end=0.10, pass2=False, spacing=max(3.0, 5.0 * h))
        brush(ctx, [(bx, y), (midx + 0.8, midy), (tipx, tipy + 2.5 * h)], 3.6 * h, col, seed=seed * 13 + i,
              amp=1.8 * h, alpha=alpha, taper_start=0.75, taper_end=0.06, pass2=False, spacing=max(3.0, 4.5 * h))
        # bông cỏ nhỏ trên vài lá
        if i % 3 == 1:
            for j in range(3):
                fx = tipx + (j - 1) * 3.6 * h
                fy = tipy + 6 + abs(j - 1) * 5 * h
                blob(ctx, fx, fy, 2.9 * h, "umber_lt", seed=seed * 17 + i * 3 + j, points=7, amp=0.6 * h, alpha=0.95 * alpha, sx=0.8, sy=1.25)
    ctx.restore()


def grass_field(ctx, y_base=0.0, t=0.0, density=9, h=1.0, alpha=1.0, seed=80, x0=0, x1=None, tone=0):
    """Thảm cỏ dài rải ngang khung (lớp tiền cảnh) — các bụi so le, có bụi cao bụi thấp."""
    if x1 is None:
        x1 = K.W
    step = (x1 - x0) / float(density)
    for i in range(density + 1):
        q = _h01(seed, i, "y")
        yy = y_base + (q - 0.5) * 46.0
        hh = h * (0.72 + 0.62 * _h01(seed, i, "h"))
        xx = x0 + i * step + (_h01(seed, i, "x") - 0.5) * step * 0.6
        tall_grass(ctx, xx, yy, h=hh, seed=seed + i * 7, t=t + i * 0.31, n=5, alpha=alpha, tone=tone + i, sway=0.8)


# ---------------------------------------------------------------- VÒI MỰC
def tendril(ctx, base, tip, side=1.0, g=1.0, seed=0, width=16.0, alpha=0.95, curl=1.0, t=0.0,
            color=(0.050, 0.044, 0.058), rim=(0.36, 0.29, 0.46)):
    """Vòi mực vươn từ base tới tip (g: 0..1 mức vươn)."""
    if g <= 0.02:
        return
    bx, by = base
    tx, ty = tip
    dx, dy = tx - bx, ty - by
    L = math.hypot(dx, dy) or 1.0
    ang = math.atan2(dy, dx)
    nx, ny = -dy / L, dx / L
    pts = []
    N = 22
    for i in range(N + 1):
        u = i / float(N)
        wav = math.sin(u * math.pi * 2.4 + t * 2.6 + seed) * 15.0 * curl * math.sin(u * math.pi)
        uu = u * g
        px = bx + dx * uu + nx * (wav + side * 18.0 * math.sin(u * math.pi))
        py = by + dy * uu + ny * (wav + side * 18.0 * math.sin(u * math.pi))
        pts.append((px, py))
    brush(ctx, pts, width, color, seed=seed, amp=width * 0.12, alpha=alpha, taper_start=1.15, taper_end=0.28, pass2=False, spacing=max(5.0, width * 0.42))
    brush(ctx, [(px + nx * width * 0.22, py + ny * width * 0.22) for (px, py) in pts], width * 0.18, rim, seed=seed + 1, amp=width * 0.06, alpha=0.35 * alpha, taper_start=0.6, taper_end=0.2, pass2=False, spacing=max(5.0, width * 0.5))


# ---------------------------------------------------------------- CÁNH TAY BÓNG TỐI
def black_arm(ctx, shoulder, hand, bend=1.0, w=20.0, seed=0, t=0.0, alpha=1.0, curl=0.35,
              spread=0.42, fingers=4, col=(0.030, 0.026, 0.040), rim=(0.37, 0.30, 0.47), smoke_=0.0):
    """Cánh tay bóng tối: từ shoulder (ngoài khung/mực) vươn tới hand, bàn tay xoè móng vuốt.
    curl 0..1: các ngón co quắp lại (khi bị bỏng rụt lại); spread: độ xoè ngón.
    Trả về danh sách toạ độ đầu ngón."""
    if alpha <= 0.01:
        return []
    sx, sy = shoulder; hx, hy = hand
    dx, dy = hx - sx, hy - sy
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    # khuỷu tay cong
    ex = (sx + hx) / 2.0 + nx * bend * 0.22 * L
    ey = (sy + hy) / 2.0 + ny * bend * 0.22 * L
    pts = []
    for i in range(19):
        u = i / 18.0
        a = (1 - u) ** 2; b = 2 * (1 - u) * u; c = u * u
        px = a * sx + b * ex + c * hx
        py = a * sy + b * ey + c * hy
        wob = math.sin(u * 7.0 + t * 2.2 + seed) * 3.2 * u
        pts.append((px + nx * wob, py + ny * wob))
    # thân tay
    brush(ctx, pts, w, col, seed=seed, amp=w * 0.10, alpha=alpha, taper_start=1.05, taper_end=0.82, pass2=False, spacing=max(5.0, w * 0.40))
    # dải mực phụ
    brush(ctx, [(px - nx * w * 0.28, py - ny * w * 0.28) for (px, py) in pts[2:]], w * 0.42, col, seed=seed + 7, amp=w * 0.08, alpha=alpha * 0.9, taper_start=0.8, taper_end=0.5, pass2=False, spacing=max(5.0, w * 0.4))
    # viền tím mờ phía trên
    brush(ctx, [(px + nx * w * 0.24, py + ny * w * 0.24) for (px, py) in pts[3:16]], max(2.0, w * 0.13), rim, seed=seed + 3, amp=w * 0.05, alpha=0.42 * alpha, taper_start=0.5, taper_end=0.3, pass2=False, spacing=max(4.0, w * 0.5))
    # lòng bàn tay
    blob(ctx, hx, hy, w * 0.52, col, seed=seed + 11, points=10, amp=w * 0.08, alpha=alpha, sx=1.08, sy=0.9)
    # ngón vuốt
    base_ang = math.atan2(dy, dx)
    tips = []
    for k in range(fingers):
        f = (k - (fingers - 1) / 2.0) / max(1.0, (fingers - 1) / 2.0)  # -1..1
        a0 = base_ang + f * spread + 0.04 * math.sin(t * 2.0 + k + seed)
        lf = w * (2.5 + 0.55 * (1 - abs(f)) + 0.25 * _h01(seed, k, "l"))
        # base ngón quanh lòng bàn tay
        bx = hx + math.cos(a0) * w * 0.30 + nx * f * w * 0.34
        by = hy + math.sin(a0) * w * 0.30 + ny * f * w * 0.34
        # co quắp: ngón cong dần về phía lòng bàn tay
        a1 = a0 - f * 0.18 + curl * 0.95 * (0.5 + 0.5 * f) * (1 if k % 2 else 0.8)
        mx = bx + math.cos(a0) * lf * 0.55
        my = by + math.sin(a0) * lf * 0.55
        tx2 = mx + math.cos(a1) * lf * 0.52
        ty2 = my + math.sin(a1) * lf * 0.52
        fpts = [(bx, by), (mx, my), (tx2, ty2)]
        brush(ctx, fpts, w * 0.30, col, seed=seed + 30 + k, amp=w * 0.05, alpha=alpha, taper_start=0.95, taper_end=0.10, pass2=False, spacing=max(4.0, w * 0.3))
        tips.append((tx2, ty2))
    # khói bốc lên khi bị bỏng
    if smoke_ > 0.01:
        smoke(ctx, hx, hy - w * 0.3, smoke_, seed=seed + 50, s=1.0, alpha=0.65 * alpha, n=5)
    return tips


def smoke(ctx, x, y, u=0.0, seed=0, s=1.0, alpha=0.6, n=5, tint="paper_sh", spread=1.0):
    """Khói / hơi bốc lên: u 0→1 (vòng đời), các cụm khói bay lên lệch phải và loãng dần."""
    if alpha <= 0.01 or u <= 0.0 or u >= 1.0:
        return
    for k in range(n):
        ph = (u + k / float(n)) % 1.0
        if ph < 0.03:
            continue
        side = (_h01(seed, k, "s") - 0.5) * 2.0
        px = x + side * (12 + 46 * ph) * s * spread + math.sin(ph * 6 + k + seed) * 5 * s
        py = y - ph * (74 + 36 * _h01(seed, k, "h")) * s
        r = (9 + 15 * _h01(seed, k, "r")) * s * (0.55 + 0.85 * ph)
        a = alpha * math.sin(min(1.0, ph * 4.0) * math.pi * 0.5) * (1 - ph) ** 1.15
        blob(ctx, px, py, r, tint, seed=seed + 70 + k, points=9, amp=r * 0.28, alpha=a * 0.82)
        if k % 2 == 0:
            blob(ctx, px - r * 0.3, py - r * 0.25, r * 0.55, "paper_lt", seed=seed + 90 + k, points=8, amp=r * 0.18, alpha=a * 0.45)


def sizzle(ctx, x, y, u=0.0, s=1.0, seed=0, alpha=1.0):
    """Tia 'XÈO!' khi mực chạm vùng sáng: u 0→1."""
    if not (0.0 <= u < 1.0) or alpha <= 0.02:
        return
    e = 1 - (1 - u) ** 2.2
    glow(ctx, x, y, (40 + 90 * e) * s, "fire_lt", 0.5 * (1 - u) * alpha, additive=True)
    for k in range(9):
        a = k / 9.0 * TAU + 0.3 + _h01(seed, k, "a") * 0.5
        r0 = (10 + 34 * e) * s; r1 = r0 + (18 + 26 * _h01(seed, k, "l")) * s * (1 - u)
        col = "fire_lt" if k % 2 else "fire"
        brush(ctx, [(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a) * r1, y + math.sin(a) * r1)],
              (5.5 - 2.5 * u) * s, col, seed=seed + 10 + k, amp=2.0, alpha=(1 - u) ** 0.8 * alpha, taper_start=0.2, taper_end=0.05, pass2=False)


def sfx_text(ctx, text, x, y, size=64, color="fire_lt", outline="ink", rot=-0.10, alpha=1.0, scale=1.0, seed=5, jitter=2.5):
    """Chữ tượng thanh vẽ tay (XÈO!, TÁCH!, BỤP!…) — luôn có viền để nổi trên mọi nền."""
    if alpha <= 0.02:
        return
    K.draw_text_outline(ctx, text, x, y, K.FONT_HAND, size * scale, color, outline, max(6.0, size * 0.14), "cm",
                        alpha=alpha, wght=900, rot=rot, jitter=jitter, seed=seed)


def dizzy_stars(ctx, x, y, t=0.0, k=1.0, rx=70.0, ry=20.0, s=1.0, n=4):
    """Vòng sao hoa mắt quay quanh đỉnh đầu (chóng mặt)."""
    if k <= 0.02:
        return
    for i in range(n):
        a = t * 4.6 + i * TAU / n
        px = x + math.cos(a) * rx * s
        py = y + math.sin(a) * ry * s
        depth = 0.62 + 0.38 * (0.5 + 0.5 * math.sin(a))     # phía trước to hơn
        sz = (16 + 7 * (i % 2)) * s * depth
        rot = a * 0.7 + i
        pts = []
        for j in range(8):
            aa = rot + j * TAU / 8
            rr = sz if j % 2 == 0 else sz * 0.36
            pts.append((px + math.cos(aa) * rr, py + math.sin(aa) * rr * 0.9))
        shape(ctx, pts, "fire_lt", "ink", 2.6 * s * depth, seed=700 + i, amp=0.8, alpha=k, smooth=False)
        blob(ctx, px - sz * 0.2, py - sz * 0.2, sz * 0.2, "cream", seed=720 + i, points=6, amp=0.3, alpha=0.8 * k)


def glow_eyes_cluster(ctx, t=0.0, k=1.0, n=26, seed=909, region=(60, 520, 1020, 1180), exclude=None, alpha=1.0):
    """Hàng chục đôi mắt trắng nhỏ mở ra trong mực (S28). region=(x0,y0,x1,y1); exclude=(cx,cy,r) vùng cấm quanh nhân vật."""
    if k <= 0.01:
        return
    x0, y0, x1, y1 = region
    for i in range(n):
        px = x0 + (x1 - x0) * _h01(seed, i, "x")
        py = y0 + (y1 - y0) * _h01(seed, i, "y")
        if exclude:
            ex, ey, er = exclude
            if math.hypot(px - ex, py - ey) < er:
                continue
        # thời điểm mở mắt so le
        t_open = 0.7 + 2.6 * _h01(seed, i, "o")
        op = max(0.0, min(1.0, (k * 3.4 - t_open) * 2.2))
        if op <= 0.02:
            continue
        blink = 0.5 + 0.5 * math.sin(t * (1.3 + _h01(seed, i, "b")) + i * 1.7)
        open_ = op * (0.72 + 0.28 * blink)
        sc = 0.55 + 0.75 * _h01(seed, i, "s")
        for sgn in (-1, 1):
            gx = px + sgn * 11.0 * sc
            # mắt hạnh nhân trắng, con ngươi khe dọc
            ctx.save()
            ctx.translate(gx, py)
            ctx.rotate(sgn * 0.22)
            ctx.scale(sc, sc)
            rx, ry = 10.5, 2.0 + 11.5 * open_
            ctx.new_path()
            for j in range(18):
                aa = j / 18.0 * TAU
                xx = math.cos(aa) * rx
                yy = math.sin(aa) * ry * (1.0 if math.sin(aa) > 0 else 0.86)
                if j == 0: ctx.move_to(xx, yy)
                else: ctx.line_to(xx, yy)
            ctx.close_path()
            ctx.set_source_rgba(0.96, 0.94, 0.87, 0.94 * alpha * min(1.0, op * 1.6))
            ctx.fill_preserve()
            ctx.set_source_rgba(0.05, 0.045, 0.06, 0.9 * alpha)
            ctx.set_line_width(2.4); ctx.stroke()
            if open_ > 0.2:
                ctx.save(); ctx.translate(0.5, -0.5); ctx.scale(2.1, max(1.2, ry * 0.72))
                ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
                ctx.set_source_rgba(0.04, 0.035, 0.05, 0.96 * alpha); ctx.fill()
            ctx.restore()


if __name__ == "__main__":
    import cairo
    surf, ctx = K.new_frame("paper")
    ctx.set_source_rgb(*K.mix("paper_lt", "paper", 0.3)); ctx.paint()
    inkbox(ctx, 180, 240, 1.1, ang=0.0, open_mouth=0.0)
    inkbox(ctx, 390, 240, 1.1, ang=-1.15, open_mouth=1.0, shadow=False)
    inkbox_lid(ctx, 560, 200, 1.0, ang=0.5)
    closed_book(ctx, 760, 250, 1.25, ang=-0.12, glow_a=0.6)
    open_book(ctx, 300, 650, 1.15, ang=-0.04, glow_a=0.5, flip=0.0)
    K.draw_text(ctx, "NHIỆM VỤ", 300 - 150, 650 - 30, K.FONT_HAND, 34, "ink", "cm", wght=800)
    open_book(ctx, 800, 650, 1.15, ang=0.05, glow_a=0.5, flip=0.45)
    ink_spill(ctx, 250, 1010, 1.0, t=0.3, seed=7)
    ink_splash(ctx, 620, 1000, u=0.35, s=1.3, seed=4)
    grass_field(ctx, y_base=1250, density=6, h=1.2, seed=80)
    tall_grass(ctx, 900, 1220, h=1.4, seed=5, t=0.4, n=7)
    black_arm(ctx, (120, 1480), (360, 1400), bend=-1.0, w=26, seed=3, curl=0.25, smoke_=0.3)
    black_arm(ctx, (560, 1500), (760, 1440), bend=1.0, w=22, seed=5, curl=0.9, smoke_=0.6)
    sizzle(ctx, 360, 1400, u=0.3, s=1.2, seed=2)
    smoke(ctx, 760, 1400, u=0.4, seed=6, s=1.3)
    sfx_text(ctx, "XÈO!", 880, 1360, 76, rot=-0.12)
    sfx_text(ctx, "TÁCH!", 240, 1650, 70, color="fire_lt", rot=0.08)
    dizzy_stars(ctx, 300, 1700, t=0.4, k=1.0, rx=90, ry=26, s=1.3)
    glow_eyes_cluster(ctx, t=0.4, k=0.6, n=14, region=(560, 1560, 1000, 1840), exclude=None)
    K.apply_paper(ctx, 0.35)
    K.save_png(surf, "/data/user/0/ai.antigem/files/usr/tmp/opencode/props_v3_sheet.png")
    print("ok")

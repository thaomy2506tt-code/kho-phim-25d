# -*- coding: utf-8 -*-
"""BỐI CẢNH Xứ Mực — Đồng cỏ (gameplay nhìn chếch từ trên xuống).
Sinh layer: far.png (trời + đồi + rừng thông xa, 1400x820) và ground.png (mặt cỏ 1400x2300).
Cache PNG trong cache/, engine blit + chồng grade (ngày / chạng vạng / đêm).
"""
import math, sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07-render"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "04-props"))
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, hatch, blob, splatter, PAL
import props as PR
import cairo
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
os.makedirs(CACHE, exist_ok=True)

FAR_W, FAR_H = 1400, 820
GND_W, GND_H = 1400, 2300
MIST = (0.955, 0.920, 0.830)


def _surface(w, h, bg=None):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_GOOD)
    if bg is not None:
        ctx.set_source_rgb(*bg); ctx.paint()
    return surf, ctx


def _sprite_from_surface(surf):
    """Copy a surface so we can stamp it cheaply."""
    return surf


# ---------------------------------------------------------------- far layer
def build_far():
    surf, ctx = _surface(FAR_W, FAR_H)
    # --- sky gradient
    g = cairo.LinearGradient(0, 0, 0, 620)
    g.add_color_stop_rgb(0.0, 0.975, 0.950, 0.880)
    g.add_color_stop_rgb(0.55, 0.955, 0.915, 0.820)
    g.add_color_stop_rgb(1.0, 0.930, 0.880, 0.770)
    ctx.rectangle(0, 0, FAR_W, FAR_H); ctx.set_source(g); ctx.fill()
    # sun doodle (mực nhạt)
    blob(ctx, 1075, 205, 92, "paper_lt", seed=71, points=16, amp=4, alpha=0.75)
    outline(ctx, [(1075 + math.cos(a) * 93, 205 + math.sin(a) * 93) for a in [i / 14 * math.tau for i in range(14)]], 3.2, "ink_fade", seed=72, amp=2.0, closed=True, alpha=0.35, double=False)
    for k in range(10):
        a = k / 10 * math.tau + 0.2
        r0, r1 = 118, 142
        brush(ctx, [(1075 + math.cos(a) * r0, 205 + math.sin(a) * r0), (1075 + math.cos(a) * r1, 205 + math.sin(a) * r1)], 3.0, "ink_fade", seed=80 + k, amp=1.2, alpha=0.28, pass2=False)
    # --- distant hills (2 bands)
    hill1 = [(-20, 520), (120, 470), (300, 495), (470, 440), (640, 488), (820, 452), (1000, 492), (1180, 458), (1340, 480), (1420, 465), (1420, 840), (-20, 840)]
    fill_shape(ctx, hill1, K.mix("paper_dk", "sage", 0.30), seed=91, amp=5, alpha=0.55, spacing=42)
    hatch(ctx, [(-20, 520), (120, 470), (300, 495), (470, 440), (640, 488), (500, 600), (100, 620)], angle=-14, spacing=24, width=2.2, color="ink_fade", seed=92, alpha=0.14, amp=2.5)
    hill2 = [(-20, 585), (140, 552), (330, 578), (520, 540), (720, 575), (930, 546), (1120, 572), (1300, 548), (1420, 566), (1420, 840), (-20, 840)]
    fill_shape(ctx, hill2, K.mix(K.mix("sage", "paper", 0.42), "paper_dk", 0.25), seed=93, amp=4, alpha=0.80, spacing=38)
    outline(ctx, hill2[:9], 2.6, "ink_fade", seed=94, amp=3, closed=False, alpha=0.35, double=False)
    # --- tiny far pine row (sprites stamped)
    rng = random.Random(5)
    font_specs = [(0.52, 0.74), (0.68, 0.66), (0.86, 0.58)]
    sprites = []
    for i, (s, tone) in enumerate(font_specs):
        sp_surf, sp_ctx = _surface(150, 170)
        sp_ctx.translate(75, 160)
        PR.pinetree(sp_ctx, 0, 0, s * 1.35, seed=200 + i, tone=tone)
        sprites.append(sp_surf)
    yline = 628
    x = -30
    while x < FAR_W + 40:
        sp = sprites[rng.randrange(len(sprites))]
        yy = yline + rng.uniform(-12, 10) + 20 * math.sin(x * 0.008)
        ctx.set_source_surface(sp, x - 72, yy - 150)
        ctx.paint_with_alpha(0.92)
        x += rng.uniform(42, 96)
    # --- forest floor band
    floor = [(-20, 650), (200, 630), (500, 655), (800, 632), (1100, 650), (1420, 628), (1420, 840), (-20, 840)]
    fill_shape(ctx, floor, K.mix(MIST, "sage", 0.18), seed=95, amp=4, alpha=0.95, spacing=40)
    # --- mid trees (bigger, standing at forest edge)
    mids = [(110, 720, 3.6, 31, 0.10), (330, 700, 2.7, 32, 0.32), (560, 728, 4.1, 33, 0.05), (760, 700, 2.9, 34, 0.28), (1010, 730, 3.9, 35, 0.08), (1210, 705, 3.1, 36, 0.22), (1345, 722, 2.5, 37, 0.30)]
    for (tx, ty, ts, sd, tone) in mids:
        PR.pinetree(ctx, tx, ty, ts, seed=sd, tone=tone, sway=0.4)
    PR.dead_tree(ctx, 226, 706, 3.1, seed=41, tone=0.25)
    PR.dead_tree(ctx, 890, 716, 2.6, seed=42, tone=0.32)
    for (bx, by, bs, sd) in [(440, 738, 3.2, 51), (700, 742, 2.6, 52), (1150, 742, 3.4, 53)]:
        PR.boulder(ctx, bx, by, bs, seed=sd, tone=0.35)
    for (bx, by, bs, sd) in [(40, 760, 3.0, 61), (650, 770, 2.6, 62), (1260, 765, 2.8, 63), (950, 768, 2.4, 64)]:
        PR.bush(ctx, bx, by, bs, seed=sd, tone=0.3)
    # --- mist at the bottom (mờ dần, KHÔNG chặn kín) rồi fade alpha về 0 để hoà vào mặt đất
    g2 = cairo.LinearGradient(0, 640, 0, FAR_H)
    g2.add_color_stop_rgba(0.0, MIST[0], MIST[1], MIST[2], 0.0)
    g2.add_color_stop_rgba(0.55, MIST[0], MIST[1], MIST[2], 0.50)
    g2.add_color_stop_rgba(1.0, MIST[0], MIST[1], MIST[2], 0.72)
    ctx.rectangle(0, 640, FAR_W, FAR_H - 640); ctx.set_source(g2); ctx.fill()
    # --- paper texture + light vignette
    ctx.save(); ctx.set_operator(cairo.OPERATOR_MULTIPLY); ctx.set_source_surface(K.paper_texture(FAR_W, FAR_H, 11), 0, 0); ctx.paint_with_alpha(0.8); ctx.restore()
    # top corners ink wash
    for (cx, cy, r) in [(0, 0, 320), (FAR_W, 0, 320)]:
        gg = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
        gg.add_color_stop_rgba(0, 0.2, 0.15, 0.12, 0.16); gg.add_color_stop_rgba(1, 0.2, 0.15, 0.12, 0.0)
        ctx.rectangle(0, 0, FAR_W, FAR_H); ctx.set_source(gg); ctx.fill()
    # fade alpha đáy layer về 0 (sau CÙNG, sau texture) để hoà vào mặt đất
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_DEST_OUT)
    g3 = cairo.LinearGradient(0, 660, 0, FAR_H)
    g3.add_color_stop_rgba(0.0, 0, 0, 0, 0.0)
    g3.add_color_stop_rgba(0.55, 0, 0, 0, 0.50)
    g3.add_color_stop_rgba(1.0, 0, 0, 0, 1.0)
    ctx.rectangle(0, 660, FAR_W, FAR_H - 660); ctx.set_source(g3); ctx.fill()
    ctx.restore()
    surf.flush()
    path = os.path.join(CACHE, "far.png")
    surf.write_to_png(path)
    return path


# ---------------------------------------------------------------- ground layer
def build_ground():
    surf, ctx = _surface(GND_W, GND_H, bg=K.mix("paper_lt", "paper", 0.35))
    W, H = GND_W, GND_H
    rnd = random.Random(77)
    # --- big organic washes
    washes = [
        (250, 520, 300, 190, "sage", 0.20), (760, 430, 360, 170, "paper_dk", 0.42), (1180, 620, 260, 210, "sage", 0.17),
        (520, 850, 330, 200, "umber_lt", 0.17), (980, 1010, 300, 210, "sage_dk", 0.10), (180, 1120, 270, 200, "paper_dk", 0.40),
        (700, 1280, 360, 220, "sage", 0.16), (1200, 1420, 280, 220, "umber_lt", 0.15), (330, 1520, 320, 210, "paper_dk", 0.36),
        (820, 1700, 380, 230, "sage", 0.19), (1250, 1900, 260, 230, "sage_dk", 0.10), (240, 1950, 300, 220, "umber_lt", 0.16),
        (640, 2110, 360, 200, "paper_dk", 0.42), (1100, 2190, 300, 170, "sage", 0.14), (120, 300, 240, 140, "umber_lt", 0.10),
        (930, 240, 260, 140, "sage", 0.13), (1310, 330, 200, 170, "paper_dk", 0.35), (480, 2380, 420, 160, "paper_dk", 0.3),
    ]
    for i, (cx, cy, rx, ry, colname, a) in enumerate(washes):
        n = 14
        pts = []
        for k in range(n):
            ang = k / n * math.tau
            rr = 1.0 + 0.22 * (K.h01(91, i, k, "w") - 0.5) * 2
            pts.append((cx + math.cos(ang) * rx * rr, cy + math.sin(ang) * ry * rr))
        fill_shape(ctx, pts, colname, seed=100 + i, amp=9, alpha=a, spacing=34)
    # --- ink wash stains (loang nhạt)
    for i in range(10):
        cx = rnd.uniform(60, W - 60); cy = rnd.uniform(260, H - 120)
        rx = rnd.uniform(90, 220); ry = rx * rnd.uniform(0.45, 0.8)
        n = 12
        pts = [(cx + math.cos(k / n * math.tau) * rx * (0.8 + 0.4 * K.h01(31, i, k, "a")), cy + math.sin(k / n * math.tau) * ry * (0.8 + 0.4 * K.h01(31, i, k, "b"))) for k in range(n)]
        fill_shape(ctx, pts, "ink_fade", seed=200 + i, amp=7, alpha=0.055, spacing=30)
    # --- worn dirt paths (3 curves)
    paths = [
        [(-60, 420), (220, 520), (470, 610), (700, 660), (960, 600), (1220, 520), (1460, 560)],
        [(300, 320), (390, 640), (330, 980), (480, 1320), (420, 1680), (560, 2040), (520, 2360)],
        [(1460, 1080), (1180, 1180), (900, 1310), (640, 1480), (350, 1520), (-60, 1640)],
    ]
    for i, pth in enumerate(paths):
        brush(ctx, pth, 96, "umber_lt", seed=300 + i, amp=4, alpha=0.22, taper_start=1.0, taper_end=1.0, pass2=False, spacing=20, var=0.25)
        brush(ctx, pth, 54, "paper_lt", seed=300 + i, amp=4, alpha=0.26, taper_start=1.0, taper_end=1.0, pass2=False, spacing=20, var=0.25)
        # pebbles & dashes along path edge
        ps = K.resample(pth, 70)
        for k in range(2, len(ps) - 1, 1):
            if rnd.random() < 0.45:
                off = rnd.uniform(-52, 52); ang = rnd.uniform(0, math.tau)
                brush(ctx, [(ps[k][0] + off, ps[k][1] + rnd.uniform(-16, 16)), (ps[k][0] + off + math.cos(ang) * 18, ps[k][1] + rnd.uniform(-16, 16) + math.sin(ang) * 8)], 2.6, "umber_dk", seed=310 + i * 40 + k, amp=1.2, alpha=0.25, pass2=False)
    # --- cracks
    for i in range(26):
        cx = rnd.uniform(40, W - 40); cy = rnd.uniform(280, H - 80)
        ang = rnd.uniform(0, math.tau); L = rnd.uniform(24, 70)
        pts = [(cx, cy)]
        for k in range(1, 4):
            ang += rnd.uniform(-0.6, 0.6)
            pts.append((pts[-1][0] + math.cos(ang) * L / 3, pts[-1][1] + math.sin(ang) * L / 3 * 0.7))
        brush(ctx, pts, 2.2, "ink_fade", seed=400 + i, amp=1.0, alpha=0.42, taper_start=0.6, taper_end=0.1, pass2=False)
    # --- scattered grass tufts (decor)
    for i in range(170):
        x = rnd.uniform(10, W - 10); y = rnd.uniform(250, H - 10)
        # avoid too dense clusters: fine
        s = rnd.uniform(2.6, 4.2)
        PR.small_tuft(ctx, x, y, s, seed=500 + i, tone=rnd.uniform(0.15, 0.6) if rnd.random() < 0.7 else rnd.uniform(0.6, 0.9), sway=rnd.uniform(-1, 1))
    # --- pebbles
    for i in range(34):
        x = rnd.uniform(20, W - 20); y = rnd.uniform(280, H - 20)
        PR.pebble(ctx, x, y, rnd.uniform(2.4, 4.6), seed=700 + i, tone=rnd.uniform(0.1, 0.5))
    # --- little flowers (cream + a few red accents)
    for i in range(26):
        x = rnd.uniform(30, W - 30); y = rnd.uniform(300, H - 30)
        red = (i % 5 == 0)
        c = "red" if red else "cream"
        for k in range(5):
            a = k / 5 * math.tau + i
            blob(ctx, x + math.cos(a) * 5.0, y + math.sin(a) * 3.4, 3.0, c, seed=800 + i * 5 + k, points=6, amp=0.3, alpha=0.92 if red else 0.85)
        blob(ctx, x, y, 2.2, "umber_dk" if not red else "fire_lt", seed=850 + i, points=6, amp=0.2)
    # --- top mist overlay blending with far layer
    g = cairo.LinearGradient(0, 0, 0, 300)
    g.add_color_stop_rgba(0.0, MIST[0], MIST[1], MIST[2], 1.0)
    g.add_color_stop_rgba(0.35, MIST[0], MIST[1], MIST[2], 0.82)
    g.add_color_stop_rgba(0.7, MIST[0], MIST[1], MIST[2], 0.32)
    g.add_color_stop_rgba(1.0, MIST[0], MIST[1], MIST[2], 0.0)
    ctx.rectangle(0, 0, W, 300); ctx.set_source(g); ctx.fill()
    # --- paper texture multiply
    ctx.save(); ctx.set_operator(cairo.OPERATOR_MULTIPLY); ctx.set_source_surface(K.paper_texture(W, H, 13), 0, 0); ctx.paint_with_alpha(0.9); ctx.restore()
    surf.flush()
    path = os.path.join(CACHE, "ground.png")
    surf.write_to_png(path)
    return path


# ---------------------------------------------------------------- runtime world
class World:
    def __init__(self):
        self._far = None; self._gnd = None

    def build(self, force=False):
        fp = os.path.join(CACHE, "far.png"); gp = os.path.join(CACHE, "ground.png")
        if force or not os.path.exists(fp):
            build_far()
        if force or not os.path.exists(gp):
            build_ground()

    def _load(self):
        if self._far is None:
            self._far = cairo.ImageSurface.create_from_png(os.path.join(CACHE, "far.png"))
            self._gnd = cairo.ImageSurface.create_from_png(os.path.join(CACHE, "ground.png"))

    def draw(self, ctx, cam=(0.0, 0.0), t=0.0):
        """Vẽ nền gameplay. cam: (cam_x 0..320, cam_y 0..160) cuộn thế giới."""
        self._load()
        cx, cy = cam
        # ground trước (opaque), rồi far chồng lên với đáy mờ dần (parallax chậm)
        gx = -cx - 48
        gy = 600 - cy
        ctx.set_source_surface(self._gnd, gx, gy)
        ctx.paint()
        fx = -cx * 0.35 - 48
        fy = -30 - cy * 0.28
        ctx.set_source_surface(self._far, fx, fy)
        ctx.paint()

    def to_view(self, wx, wy, cam):
        """Toạ độ thế giới (trong hệ ground: 0..1400, 0..2300) -> toạ độ màn hình."""
        cx, cy = cam
        return (wx - cx - 48, 600 + wy - cy)


def grade(ctx, phase="day", k=1.0, W=K.W, H=K.H):
    """Chồng màu khí quyển: phase 'dusk' hoặc 'night', k 0..1 (mức độ)."""
    if k <= 0.001 or phase == "day":
        return
    ctx.save()
    if phase == "dusk":
        # ám cam ở chân trời, tím mực ở trên
        lg = cairo.LinearGradient(0, 0, 0, H)
        lg.add_color_stop_rgba(0.0, 0.42, 0.30, 0.44, 0.50 * k)
        lg.add_color_stop_rgba(0.22, 0.86, 0.50, 0.34, 0.30 * k)
        lg.add_color_stop_rgba(0.50, 1.0, 0.62, 0.30, 0.34 * k)
        lg.add_color_stop_rgba(0.78, 0.78, 0.38, 0.26, 0.38 * k)
        lg.add_color_stop_rgba(1.0, 0.40, 0.24, 0.30, 0.52 * k)
        ctx.set_operator(cairo.OPERATOR_MULTIPLY)
        # multiply needs colors <= 1; dùng lớp tối nhân
        lg2 = cairo.LinearGradient(0, 0, 0, H)
        lg2.add_color_stop_rgba(0.0, 0.72, 0.58, 0.72, 0.85 * k)
        lg2.add_color_stop_rgba(0.3, 0.98, 0.72, 0.56, 0.80 * k)
        lg2.add_color_stop_rgba(0.6, 1.0, 0.80, 0.60, 0.78 * k)
        lg2.add_color_stop_rgba(1.0, 0.76, 0.58, 0.60, 0.90 * k)
        ctx.rectangle(0, 0, W, H); ctx.set_source(lg2); ctx.paint()
        ctx.set_operator(cairo.OPERATOR_SOFT_LIGHT)
        ctx.rectangle(0, 0, W, H); ctx.set_source(lg); ctx.paint()
    elif phase == "night":
        ctx.set_operator(cairo.OPERATOR_MULTIPLY)
        lg = cairo.LinearGradient(0, 0, 0, H)
        lg.add_color_stop_rgba(0.0, 0.30, 0.30, 0.44, 0.95 * k)
        lg.add_color_stop_rgba(0.5, 0.26, 0.26, 0.40, 0.95 * k)
        lg.add_color_stop_rgba(1.0, 0.20, 0.20, 0.34, 0.97 * k)
        ctx.rectangle(0, 0, W, H); ctx.set_source(lg); ctx.paint()
    ctx.restore()


if __name__ == "__main__":
    import time
    t0 = time.time()
    w = World(); w.build(force=True)
    print("built layers in", round(time.time() - t0, 1), "s")
    # preview day at cam (0,0) and (160,60); dusk; night+firelight
    for name, cam, phase, k, fire in [("day", (0, 0), "day", 0, None), ("dusk", (60, 40), "dusk", 0.85, None), ("night", (120, 80), "night", 1.0, (560, 1180, 430))]:
        surf, ctx = K.new_frame("paper")
        w.draw(ctx, cam)
        grade(ctx, phase, k)
        if fire:
            PR.firelight(ctx, fire[0], fire[1], fire[2], t=0.4, dark=0.80, warm=0.6)
            PR.flame(ctx, fire[0], fire[1] + 60, 4.0, t=0.4, size=1.0, seed=3)
        K.apply_paper(ctx, 0.5)
        K.save_png(surf, os.path.join(CACHE, f"preview_world_{name}.png"))
    print("done")

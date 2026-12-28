# -*- coding: utf-8 -*-
"""SCENE — dựng hình 19 shot tập 01 "Ngày 1 – Bóng Tối Đầu Tiên" (Xứ Mực).
render(ctx, t) vẽ 1 khung hình tại thời điểm t (giây) — thuần hàm của t, render song song được.
"""
import os, sys, math, cairo
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for sub in ("03-nhan-vat", "04-props", "05-bo-canh"):
    p = os.path.join(ROOT, sub)
    if p not in sys.path:
        sys.path.insert(0, p)
import inkcore as K
import props as PR
import hud as HUD
from voi import Voi, pose, rot
from bong_doi import BongDoi
from tho_muc import draw as draw_tho
from mat_lon import draw as draw_eyes
from bong_muc import draw as draw_muc, draw_bite_fx
from bo_canh import World, grade

W, H = K.W, K.H
TAU = math.tau
RIG = Voi()
BONG = BongDoi()
WORLD = World()

# ranh giới 19 shot (giây)
BOUNDS = [0.0, 2.0, 4.5, 8.0, 10.0, 11.5, 13.5, 15.0, 18.0, 20.5, 24.0, 27.0, 31.0, 34.0, 38.0, 43.0, 47.0, 51.0, 54.0, 56.0]
PAPER_ALPHA = [0.0, 0.85, 0.5, 0.48, 0.48, 0.46, 0.46, 0.46, 0.44, 0.42, 0.42, 0.40, 0.40, 0.40, 0.40, 0.40, 0.46, 0.40, 0.0, 0.0]

# ---------------------------------------------------------------- helpers
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x

def seg(t, t0, t1, a=0.0, b=1.0):
    if t1 == t0:
        return b if t >= t1 else a
    return a + (b - a) * clamp((t - t0) / (t1 - t0))

def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3

def ease_in(x):
    x = clamp(x); return x ** 3

def ease_io(x):
    x = clamp(x); return x * x * (3 - 2 * x)

def bump(t, t0, t1):
    """0→1→0 mượt trong [t0,t1]."""
    u = clamp((t - t0) / (t1 - t0))
    return math.sin(math.pi * u) ** 1.0 if 0 < u < 1 else 0.0

def pick(table, t):
    v = table[0][1]
    for tt, val in table:
        if t >= tt:
            v = val
        else:
            break
    return v

def begin_zoom(ctx, z=1.0, cx=540.0, cy=1080.0, dx=0.0, dy=0.0):
    ctx.save()
    if dx or dy:
        ctx.translate(dx, dy)
    if z != 1.0:
        ctx.translate(cx, cy); ctx.scale(z, z); ctx.translate(-cx, -cy)

def end_zoom(ctx):
    ctx.restore()

def vignette(ctx, alpha=0.22, col=(0.10, 0.08, 0.06)):
    if alpha <= 0:
        return
    g = cairo.RadialGradient(540, 980, 620, 540, 960, 1280)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], 0.0)
    g.add_color_stop_rgba(0.6, col[0], col[1], col[2], alpha * 0.45)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], alpha)
    ctx.save(); ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill(); ctx.restore()

def draw_hit_fx(ctx, t):
    """Lớp phủ toàn khung: viền đỏ loé mỗi nhịp Máu bị rút (Bóng Mực cắn) + sắc lạnh khi LẠNH."""
    for th in BITE_TIMES:
        dt = t - th
        if 0.0 <= dt < 0.50:
            u = dt / 0.50
            a = (1.0 - u) ** 1.7
            g = cairo.RadialGradient(540, 960, 500, 540, 960, 1290)
            g.add_color_stop_rgba(0.0, 0.50, 0.07, 0.05, 0.0)
            g.add_color_stop_rgba(0.55, 0.50, 0.07, 0.05, 0.10 * a)
            g.add_color_stop_rgba(1.0, 0.58, 0.08, 0.05, 0.62 * a)
            ctx.save(); ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill(); ctx.restore()
    # sắc lạnh khi Bị ướt tới giới hạn (LẠNH) ở đầu tập
    if 4.45 <= t < 8.4:
        o = clamp(stat_over(t)["uot"] * 2.4)
        if o > 0.02:
            g = cairo.RadialGradient(540, 980, 560, 540, 960, 1280)
            g.add_color_stop_rgba(0.0, 0.16, 0.27, 0.38, 0.0)
            g.add_color_stop_rgba(0.6, 0.16, 0.27, 0.38, 0.10 * o)
            g.add_color_stop_rgba(1.0, 0.12, 0.22, 0.34, 0.42 * o)
            ctx.save(); ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill(); ctx.restore()

def walk_pose(t, x, y, s, facing=1, speed=1.0, stride=5.8, lift=3.2, **kw):
    ph = t * speed
    fx = stride * math.sin(ph); fy = -max(0.0, math.cos(ph)) * lift
    bx = stride * math.sin(ph + math.pi); by = -max(0.0, math.cos(ph + math.pi)) * lift
    p = pose(x=x, y=y, s=s, facing=facing,
             foot_near=(fx + 0.6, fy), foot_far=(bx - 0.6, by),
             bob=-1.1 * abs(math.sin(ph)), lean=0.12,
             hand_near=(4.5 - 3.2 * math.sin(ph), -37.5 + 0.8 * abs(math.sin(ph))),
             hand_far=(-3.5 + 3.2 * math.sin(ph), -37.5 + 0.8 * abs(math.sin(ph))),
             cloak=-1.5 * math.sin(ph + 0.5), hair=-0.5 * math.sin(ph + 0.5))
    p.update(kw)
    return p

def idle(k, **kw):
    """Một chút nhấp nhô hô hấp cho pose đứng yên."""
    return kw

def draw_flame(ctx, anchors, s, t, lit=1.0, size=1.0, seed=5, glow_alpha=0.55):
    tip = anchors["torch_tip"]
    PR.flame(ctx, tip[0], tip[1] + 1.5 * s / 3.6, s, t=t, size=size, seed=seed, lit=lit, glow_alpha=glow_alpha)

INKC = (0.075, 0.065, 0.08)

def night_light(ctx, t, tip, holes_r=480.0, amount=1.0, depth=1500.0, warm=0.5, warm_r=None, dark=0.0, extra_holes=(), seed=3, amount_ramp=None, core=0.14):
    """Ban đêm: mực phủ kín khung, khoét vòng sáng quanh đuốc; tuỳ chọn thêm lớp tối + ánh ấm."""
    R = warm_r if warm_r is not None else holes_r
    if amount > 0.002:
        ctx.push_group()
        PR.draw_ink_layer(ctx, amount, t=t, seed=seed, depth=depth, holes=[(tip[0], tip[1], holes_r)] + list(extra_holes))
        ctx.pop_group_to_source(); ctx.paint()
    if dark > 0.002 or warm > 0.002:
        PR.firelight(ctx, tip[0], tip[1] - 6, R, t=t, dark=dark, warm=warm)
    if core > 0.002:
        K.glow(ctx, tip[0], tip[1] - 4, holes_r * 0.62, "fire", core, additive=True)

def ink_puddle(ctx, x, y, rx, ry, seed=5, alpha=0.95):
    pts = [(x + math.cos(a) * rx * (0.82 + 0.3 * K.h01(seed, k, "p")), y + math.sin(a) * ry * (0.8 + 0.3 * K.h01(seed, k, "q"))) for k, a in enumerate([i / 12 * TAU for i in range(12)])]
    K.fill_shape(ctx, pts, (0.075, 0.065, 0.085), seed=seed, amp=rx * 0.04, alpha=alpha, spacing=max(6, rx * 0.14))
    K.splatter(ctx, x, y, rx * 0.55, (0.075, 0.065, 0.085), seed=seed + 3, n=10, alpha=alpha, rmin=0.1, rmax=0.35)

def stat_over(t):
    """Mức vượt ngưỡng 0..1 của từng chỉ số (0 = chưa tới giới hạn, 1 = tới ngưỡng xấu nhất).
    Dùng để điều khiển diễn xuất. Với Máu: 0 = còn ≥35%, 1 = cạn máu (0%)."""
    d = {k: v for (_, v, k) in stats_at(t)}
    lim, mlim = HUD.STAT_LIMIT, HUD.MAU_LIMIT
    return {
        "doi": clamp((d["doi"] - lim) / (1.0 - lim)),
        "nao": clamp((d["nao"] - lim) / (1.0 - lim)),
        "uot": clamp((d["uot"] - lim) / (1.0 - lim)),
        "mau": clamp((mlim - d["mau"]) / mlim),
    }

def stat_effects(t):
    """Trạng thái 'đang tới giới hạn' của 4 chỉ số tại thời điểm t (cùng ngưỡng với HUD)."""
    o = stat_over(t)
    return {"doi": o["doi"] > 0.0, "nao": o["nao"] > 0.0, "uot": o["uot"] > 0.0, "mau": o["mau"] > 0.0}

def draw_growl(ctx, x, y, u=1.0, flip=1, t=0.0, seed=7, scale=1.0, n=3):
    """Sóng 'bụng đói' (ọc ọc) — các cung mực viền giấy phát ra từ bụng."""
    if u <= 0.02:
        return
    env = math.sin(math.pi * clamp(u)) ** 0.7
    for k in range(n):
        ph = (t * 1.9 + k * 0.34) % 1.0
        r0 = (9 + k * 11 + 7 * ph) * scale
        a = env * (0.95 - 0.55 * ph)
        if a <= 0.02:
            continue
        pts = []
        for i in range(7):
            ang = -0.80 + i * (1.60 / 6)
            pts.append((x + flip * math.cos(ang) * r0, y + math.sin(ang) * r0))
        K.brush(ctx, pts, 5.0 * scale, "ink", seed=seed + k, amp=1.5 * scale, alpha=0.80 * a, taper_start=0.35, taper_end=0.35, pass2=False, spacing=max(3, 5 * scale))
        K.brush(ctx, pts, 2.4 * scale, "paper_lt", seed=seed + 20 + k, amp=1.0 * scale, alpha=0.95 * a, taper_start=0.35, taper_end=0.35, pass2=False, spacing=max(3, 5 * scale))

def draw_growl_text(ctx, x, y, alpha=1.0, scale=1.0, rot=-0.07):
    if alpha <= 0.02:
        return
    K.draw_text_outline(ctx, "ọc ọc…", x, y, K.FONT_HAND2, 42 * scale, "paper_lt", "ink", 5.0 * scale, "cm", alpha=alpha, rot=rot)

# ---------------------------------------------------------------- BÓNG MỰC cắn — nhịp rút máu (t = giây toàn phim)
# Mỗi nhịp: Bóng Mực lao tới cắn, Máu tụt thẳng BITE_DMG%. 11 nhịp rải trong 2 cửa sổ Mất não ≥ 72%.
BITE_TIMES = [27.90, 28.80, 29.70, 30.60, 31.28, 37.42, 38.55, 39.72, 41.00, 42.10, 43.52]
BITE_DMG = 3.5                       # % Máu mất mỗi nhịp cắn

def bite_kick(t, window=0.40):
    """Cú giật mình sau mỗi nhịp bị cắn: trả (kick, env) — kick đổi dấu để giằng, env 1→0."""
    for th in BITE_TIMES:
        dt = t - th
        if 0.0 <= dt < window:
            u = dt / window
            return math.cos(u * math.pi * 2.5) * (1.0 - u) ** 1.4, (1.0 - u) ** 1.2
    return 0.0, 0.0

def bite_last(t, window=0.44):
    """u (0→1) của vết cắn gần nhất còn hiện, hoặc None."""
    best = None
    for th in BITE_TIMES:
        dt = t - th
        if 0.0 <= dt < window:
            best = dt / window
    return best

def _lunge_state(t, hits, pre=0.30, post=0.44):
    """Trạng thái một con Bóng Mực theo các nhịp cắn của nó: (lunge 0..1, mouth 0..1, recoil 0..1)."""
    lunge, mouth, recoil = 0.0, 0.16, 0.0
    for th in hits:
        dt = t - th
        if -pre <= dt < 0.0:
            u = 1.0 + dt / pre
            lunge = max(lunge, ease_io(u))
            mouth = max(mouth, 0.34 + 0.66 * clamp(u * 1.35))
        elif 0.0 <= dt < 0.16:
            lunge = 1.0
            mouth = 0.95 - 2.6 * dt
        elif 0.16 <= dt < post:
            u = (dt - 0.16) / (post - 0.16)
            lunge = max(lunge, 1.0 - ease_io(u))
            mouth = max(mouth, 0.60 - 0.44 * u)
            recoil = max(recoil, math.sin(clamp(u) * math.pi))
    return lunge, mouth, recoil

def _zoom_pt(wx, wy, z, cx, cy, dx=0.0, dy=0.0):
    """Đổi toạ độ world (trong begin_zoom) sang toạ độ màn hình."""
    return ((wx - cx) * z + 540.0 + dx, (wy - cy) * z + 960.0 + dy)

def _puddle(ctx, x, y, rx, ry, alpha=0.95, seed=5):
    ink_puddle(ctx, x, y, rx, ry, seed=seed, alpha=alpha)

# ================================================================ SHOT 1 — VỐI RƠI XUỐNG XỨ MỰC: lộn nhào trong mực, đôi mắt trắng khổng lồ mở ra bên dưới
# ---- helpers A+ (trích cache/s01_v3_preview.py, cache/a_plus_preview.py)
BOWL = (755.0, 1438.0, 41.0, 52.0)
INK = (0.052, 0.047, 0.058)
WHITE = (0.965, 0.945, 0.885)
def wp(lx, ly, vx, vy, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    return (vx + lx * ca - ly * sa, vy + lx * sa + ly * ca)
def _tendril(ctx, base, tip, side, g, seed, width=16.0, alpha=0.95, curl=1.0, t=0.0):
    if g <= 0.02:
        return
    bx, by = base
    tx, ty = tip
    mx = (bx + tx) * 0.5 + side * 44 + 9 * math.sin(t * 5.0 + seed)
    my = (by + ty) * 0.5 + 18
    pts = []
    n = 12
    for i in range(n + 1):
        s = (i / n) * g
        x = (1 - s) ** 2 * bx + 2 * (1 - s) * s * mx + s * s * tx
        y = (1 - s) ** 2 * by + 2 * (1 - s) * s * my + s * s * ty
        pts.append((x, y))
    if g > 0.82 and curl > 0:
        cg = clamp((g - 0.82) / 0.18)
        ang0 = math.atan2(ty - my, tx - mx)
        for j in range(1, 6):
            a = ang0 + side * (0.55 + j * 0.5) * cg * curl
            r = 9 + j * 3.0
            pts.append((tx + math.cos(a) * r * 1.25 + side * 5, ty + math.sin(a) * r))
    if len(pts) < 2:
        return
    K.brush(ctx, pts, width, (0.026, 0.022, 0.034), seed=seed, amp=3.0, alpha=alpha,
            taper_start=0.75, taper_end=0.05, pass2=False, spacing=8)
    rim = [(x + 4.5, y - 2.5) for (x, y) in pts]
    K.brush(ctx, rim, max(2.2, width * 0.20), (0.36, 0.29, 0.45), seed=seed + 5, amp=2.0,
            alpha=0.40 * alpha, taper_start=0.15, taper_end=0.75, pass2=False, spacing=8)
def s01_v3(ctx, lt, dur, t):
    # nền mực tối (giống v2)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.072, 0.064, 0.086); g.add_color_stop_rgb(0.5, 0.052, 0.046, 0.064); g.add_color_stop_rgb(1, 0.034, 0.030, 0.044)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    ctx.push_group()
    PR.draw_ink_layer(ctx, 0.30 + 0.26 * ease_out(lt / dur), t=t, seed=9, depth=640, color=(0.02, 0.018, 0.028), alpha=0.96, drips=True)
    ctx.pop_group_to_source(); ctx.paint()
    u = clamp(lt / dur)
    vx = 512 + 64 * math.sin(u * 2.1) + 26 * u
    vy = 100 + 820 * (u ** 1.15)
    ang = -2.35 + 2.75 * ease_io(clamp((lt - 0.02) / (dur - 0.1)))
    K.glow(ctx, vx, vy, 380, (0.42, 0.33, 0.46), 0.40, additive=False)
    for k in range(6):
        a0 = t * 1.6 + k * 1.07
        pts = []
        for j in range(14):
            ja = a0 + j * 0.33
            rr = 120 + 40 * k + 26 * j
            pts.append((vx + math.cos(ja) * rr * 0.72, vy - 60 + math.sin(ja) * rr * 0.9))
        K.brush(ctx, pts, 9.0 - 0.5 * k, (0.30, 0.24, 0.36), seed=60 + k, amp=3.0, alpha=0.30, taper_start=0.2, taper_end=0.3, pass2=False, spacing=7)
    for k in range(7):
        ox = (K.h01(31, k, "x") - 0.5) * 190
        L = 110 + 140 * K.h01(31, k, "l")
        x0 = vx + ox; y0 = vy - 150 - 40 * K.h01(31, k, "y")
        K.brush(ctx, [(x0, y0 - L), (x0 + 6 * math.sin(t * 6 + k), y0)], 5.0, (0.62, 0.55, 0.66), seed=70 + k, amp=2.0, alpha=0.34, taper_start=0.1, taper_end=0.7, pass2=False)
    for k in range(9):
        bx = K.h01(77, k, "x") * W
        uu = (t * 0.22 + K.h01(77, k, "o")) % 1.0
        by = H * (0.2 + 0.7 * K.h01(77, k, "y")) + 30 * math.sin(uu * 6 + k)
        K.blob(ctx, bx, by, 5 + 12 * K.h01(77, k, "r"), (0.05, 0.045, 0.062), seed=90 + k, points=9, amp=2.0, alpha=0.55 * (1 - abs(uu - 0.5) * 2) + 0.1)

    # đôi mắt mở SỚM hơn (lt 0.28–0.66), dõi theo Vối
    op = seg(lt, 0.28, 0.66, 0.0, 1.06)
    if lt > 0.22:
        look = (clamp((vx - 540) / 260.0, -0.6, 0.6), -0.42)
        shake = 6 * (1 - clamp((lt - 0.34) / 0.5)) if lt > 0.34 else 0
        ctx.save(); ctx.translate(shake * math.sin(lt * 90), shake * math.cos(lt * 77))
        draw_eyes(ctx, 540, 1305, size=150, open_=op, look=look, alpha=clamp((lt - 0.22) / 0.14), slant=0.17, t=t, seed=77, glow=0.95, gap=1.0)
        ctx.restore()

    # VÒI MỰC vươn lên từ mực dưới, quấn gót + vạt áo (3 vòi)
    g_t = ease_out(seg(lt, 0.10, 0.80))
    tip0 = wp(-15.0, 112.0, vx, vy, ang)   # gót gần
    tip1 = wp(20.0, 120.0, vx, vy, ang)    # bàn chân xa
    tip2 = wp(-36.0, 94.0, vx, vy, ang)    # vạt áo choàng
    tend = [((tip0[0] - 42, tip0[1] + 180), tip0, +1, 93, 15.0),
            ((tip1[0] + 58, tip1[1] + 200), tip1, -1, 94, 16.5),
            ((tip2[0] - 14, tip2[1] + 222), tip2, +1, 95, 13.0)]
    for (base, tip, side, seed, wdt) in tend:
        _tendril(ctx, base, tip, side, g_t, seed, width=wdt, curl=1.0, t=t)

    # Vối lộn nhào rơi xuyên mực (giống v2)
    s = 2.95
    pp = pose(x=0.0, y=48.0 * s, s=s, facing=1, lean=0.05,
              head_tilt=-0.12 + 0.10 * math.sin(lt * 9),
              gaze=(0.15, 0.35),
              foot_near=(5.8 + 2.2 * math.sin(lt * 10.0), -4.0 + 3.4 * math.cos(lt * 10.0)),
              foot_far=(-5.2 + 2.4 * math.sin(lt * 10.0 + 1.7), -1.0 + 3.2 * math.cos(lt * 10.0 + 1.2)),
              hand_near=(10.5 + 4.2 * math.sin(lt * 9.0), -52.0 + 3.0 * math.cos(lt * 9.0)),
              hand_far=(-9.5 + 3.6 * math.sin(lt * 8.0 + 1.2), -51.0 + 3.0 * math.cos(lt * 8.0 + 1.2)),
              cloak=1.5 * math.sin(lt * 12.0 + 0.5), hair=1.2 * math.sin(lt * 10.0 + 0.3), bob=0.6 * math.sin(lt * 12.0))
    ctx.save(); ctx.translate(vx, vy); ctx.rotate(ang)
    RIG.draw(ctx, pp, expr="scared")
    ctx.restore()

    # 1 vòi mảnh vẽ ĐÈ lên chân Vối (cảm giác đã quấn chặt)
    wrap = clamp((lt - 0.60) / 0.22)
    if wrap > 0.04:
        p0 = wp(2.0, 123.0, vx, vy, ang); p1 = wp(27.0, 114.0, vx, vy, ang)
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - 15)
        pts = [(p0[0], p0[1]), mid, (p1[0], p1[1])]
        K.brush(ctx, pts, 9.5, (0.026, 0.022, 0.034), seed=96, amp=1.2, alpha=0.95 * wrap, taper_start=0.5, taper_end=0.4, pass2=False, spacing=7)
        K.brush(ctx, [(x + 2.6, y - 1.6) for (x, y) in pts], 2.4, (0.36, 0.29, 0.45), seed=97, amp=0.8, alpha=0.38 * wrap, taper_start=0.2, taper_end=0.2, pass2=False, spacing=7)

    vignette(ctx, 0.42, col=(0.0, 0.0, 0.0))
def _lens_half(s):
    return (max(0.0, 1.0 - s * s)) ** 0.68
def _eye_open_at(lt):
    if lt < 1.24:
        return 0.0
    if lt < 1.50:
        return ease_io(seg(lt, 1.24, 1.50))
    if lt < 1.82:
        return 1.0
    if lt < 1.96:
        return 1.0 - ease_io(seg(lt, 1.82, 1.96))
    return 0.0
def _eye_ripple(ctx, lt):
    if lt < 0.98 or lt > 1.985:
        return
    cxe, cye = 540.0, 1342.0
    rx = 96.0 + 214.0 * ease_out(seg(lt, 0.98, 1.34))
    o = _eye_open_at(lt)
    fade = 1.0 - seg(lt, 1.90, 1.985)
    # nền trời tối: quầng sáng nhẹ khi mắt mở
    if o > 0.1:
        K.glow(ctx, cxe, cye, rx * 1.18, "paper_lt", 0.15 * o * fade, additive=True)
    ry_max = 92.0
    ry = max(2.0, ry_max * (0.055 + 0.945 * o))
    N = 44
    ss = [-1.0 + 2.0 * i / N for i in range(N + 1)]
    top = [(cxe + rx * s, cye - ry * _lens_half(s)) for s in ss]
    bot = [(cxe + rx * s, cye + ry * _lens_half(s)) for s in ss[::-1]]
    lens = top + bot
    # tròng trắng (hiện dần khi mí mở)
    a_fill = seg(o, 0.08, 0.42) * fade
    if a_fill > 0.01:
        ctx.new_path()
        for i, (px, py) in enumerate(lens):
            if i == 0:
                ctx.move_to(px, py)
            else:
                ctx.line_to(px, py)
        ctx.close_path()
        ctx.set_source_rgba(*K.col(WHITE, 0.97 * a_fill))
        ctx.fill()
    # con ngươi khe dọc, liếc từ trái sang phải
    if o > 0.14 and a_fill > 0.05:
        ctx.save()
        ctx.new_path()
        for i, (px, py) in enumerate(lens):
            if i == 0:
                ctx.move_to(px, py)
            else:
                ctx.line_to(px, py)
        ctx.close_path()
        ctx.clip()
        lookx = -0.34 + 0.68 * ease_io(seg(lt, 1.55, 1.80))
        pxc = cxe + lookx * rx * 0.52
        pry = ry * 0.80
        prx = 25.0 * (0.75 + 0.25 * o)
        ctx.save(); ctx.translate(pxc, cye + 3.0); ctx.scale(prx, pry)
        ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_source_rgba(*K.col(INK, 0.985 * a_fill)); ctx.fill()
        # đốm sáng
        ctx.save(); ctx.translate(pxc - prx * 0.38, cye + 3.0 - pry * 0.36); ctx.scale(7.5, 7.5)
        ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_source_rgba(*K.col(WHITE, 0.92 * a_fill)); ctx.fill()
        ctx.restore()
    # viền mực quanh mí (ẩn trên nền đen, hiện rõ khi có tròng trắng phía sau)
    if o > 0.10:
        a_rim = seg(o, 0.10, 0.40) * fade
        ctx.save()
        ctx.new_path()
        for i, (px, py) in enumerate(lens):
            if i == 0:
                ctx.move_to(px, py)
            else:
                ctx.line_to(px, py)
        ctx.close_path()
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(*K.col(INK, 0.96 * a_rim))
        ctx.set_line_width(11.0)
        ctx.stroke()
        ctx.restore()
    # vệt gợn trắng hình lá (lúc mắt còn khép / vừa khép lại)
    a_ring = (1.0 - seg(o, 0.05, 0.30)) * fade
    if a_ring > 0.02:
        ctx.save()
        ctx.new_path()
        for i, (px, py) in enumerate(lens):
            if i == 0:
                ctx.move_to(px, py)
            else:
                ctx.line_to(px, py)
        ctx.close_path()
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(*K.col(WHITE, 0.88 * a_ring))
        ctx.set_line_width(8.5)
        ctx.stroke()
        ctx.restore()
def _mini_eyes(ctx, cx, cy, open_, lookx, alpha=1.0):
    """Hai mắt nhỏ hình hạnh nhân trắng, con ngươi khe dọc — cùng 'giống' Đôi mắt lớn."""
    if alpha <= 0.01:
        return
    op = max(0.0, min(1.0, open_))
    ctx.save()
    K.glow(ctx, cx, cy, 46, "paper_lt", 0.20 * alpha * op, additive=True)
    for sgn in (-1, 1):
        ex = cx + sgn * 17.5
        ey = cy - 1.5
        ctx.save()
        ctx.translate(ex, ey)
        ctx.rotate(sgn * 0.24)
        rx, ry = 12.5, 15.5 * (0.10 + 0.90 * op)
        # tròng trắng
        ctx.new_path()
        n = 22
        for i in range(n):
            a = i / n * TAU
            px = math.cos(a) * rx
            py = math.sin(a) * ry * (1.0 if math.sin(a) > 0 else 0.86)
            if i == 0:
                ctx.move_to(px, py)
            else:
                ctx.line_to(px, py)
        ctx.close_path()
        ctx.set_source_rgba(*K.col(WHITE, alpha * (0.25 + 0.75 * min(1.0, op * 3))))
        ctx.fill_preserve()
        ctx.set_source_rgba(*K.col(INK, alpha))
        ctx.set_line_width(3.4)
        ctx.stroke()
        if op > 0.12:
            # con ngươi khe dọc
            ctx.save()
            ctx.new_path()
            for i in range(n):
                a = i / n * TAU
                px = math.cos(a) * rx
                py = math.sin(a) * ry * (1.0 if math.sin(a) > 0 else 0.86)
                if i == 0:
                    ctx.move_to(px, py)
                else:
                    ctx.line_to(px, py)
            ctx.close_path()
            ctx.clip()
            px = lookx * rx * 0.42
            py = -0.5
            prx, pry = 4.6, max(2.0, ry * 0.80)
            ctx.save(); ctx.translate(px, py); ctx.scale(prx, pry)
            ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            ctx.set_source_rgba(*K.col(INK, alpha)); ctx.fill()
            # đốm sáng nhỏ
            ctx.new_path(); ctx.arc(px - 3.2, py - pry * 0.34, 1.9, 0, TAU)
            ctx.set_source_rgba(*K.col(WHITE, alpha * 0.95)); ctx.fill()
            ctx.restore()
        ctx.restore()
    ctx.restore()
def a5_overlay(ctx, lt):
    """Vẽ đè lên shot 2 (lt tính từ đầu shot, 0..2.5)."""
    bx, by, brx, bry = BOWL
    flood = seg(lt, 2.04, 2.15) * (1.0 - seg(lt, 2.43, 2.50))
    if flood <= 0.005:
        return
    # mực tràn kín lòng chữ "Ố"
    ctx.save()
    ctx.translate(bx, by)
    ctx.scale(brx, bry)
    K.blob(ctx, 0, 0, 1.06, INK, seed=515, points=14, amp=0.045, alpha=flood * 0.97)
    ctx.restore()
    # hai mắt mở ra, liếc nhanh, chớp tắt
    op = 0.04 + 0.96 * ease_out(seg(lt, 2.09, 2.23)) * (1.0 - ease_io(seg(lt, 2.36, 2.46)))
    lookx = -0.35 + 0.75 * ease_io(seg(lt, 2.20, 2.34))
    _mini_eyes(ctx, bx, by, op, lookx, alpha=flood)
def s01(ctx, lt, dur, t):
    # nền mực tối (giống v2)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.072, 0.064, 0.086); g.add_color_stop_rgb(0.5, 0.052, 0.046, 0.064); g.add_color_stop_rgb(1, 0.034, 0.030, 0.044)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    ctx.push_group()
    PR.draw_ink_layer(ctx, 0.30 + 0.26 * ease_out(lt / dur), t=t, seed=9, depth=640, color=(0.02, 0.018, 0.028), alpha=0.96, drips=True)
    ctx.pop_group_to_source(); ctx.paint()
    u = clamp(lt / dur)
    vx = 512 + 64 * math.sin(u * 2.1) + 26 * u
    vy = 100 + 820 * (u ** 1.15)
    ang = -2.35 + 2.75 * ease_io(clamp((lt - 0.02) / (dur - 0.1)))
    K.glow(ctx, vx, vy, 380, (0.42, 0.33, 0.46), 0.40, additive=False)
    for k in range(6):
        a0 = t * 1.6 + k * 1.07
        pts = []
        for j in range(14):
            ja = a0 + j * 0.33
            rr = 120 + 40 * k + 26 * j
            pts.append((vx + math.cos(ja) * rr * 0.72, vy - 60 + math.sin(ja) * rr * 0.9))
        K.brush(ctx, pts, 9.0 - 0.5 * k, (0.30, 0.24, 0.36), seed=60 + k, amp=3.0, alpha=0.30, taper_start=0.2, taper_end=0.3, pass2=False, spacing=7)
    for k in range(7):
        ox = (K.h01(31, k, "x") - 0.5) * 190
        L = 110 + 140 * K.h01(31, k, "l")
        x0 = vx + ox; y0 = vy - 150 - 40 * K.h01(31, k, "y")
        K.brush(ctx, [(x0, y0 - L), (x0 + 6 * math.sin(t * 6 + k), y0)], 5.0, (0.62, 0.55, 0.66), seed=70 + k, amp=2.0, alpha=0.34, taper_start=0.1, taper_end=0.7, pass2=False)
    for k in range(9):
        bx = K.h01(77, k, "x") * W
        uu = (t * 0.22 + K.h01(77, k, "o")) % 1.0
        by = H * (0.2 + 0.7 * K.h01(77, k, "y")) + 30 * math.sin(uu * 6 + k)
        K.blob(ctx, bx, by, 5 + 12 * K.h01(77, k, "r"), (0.05, 0.045, 0.062), seed=90 + k, points=9, amp=2.0, alpha=0.55 * (1 - abs(uu - 0.5) * 2) + 0.1)

    # đôi mắt mở SỚM hơn (lt 0.28–0.66), dõi theo Vối
    op = seg(lt, 0.28, 0.66, 0.0, 1.06)
    if lt > 0.22:
        look = (clamp((vx - 540) / 260.0, -0.6, 0.6), -0.42)
        shake = 6 * (1 - clamp((lt - 0.34) / 0.5)) if lt > 0.34 else 0
        ctx.save(); ctx.translate(shake * math.sin(lt * 90), shake * math.cos(lt * 77))
        draw_eyes(ctx, 540, 1305, size=150, open_=op, look=look, alpha=clamp((lt - 0.22) / 0.14), slant=0.17, t=t, seed=77, glow=0.95, gap=1.0)
        ctx.restore()

    # VÒI MỰC vươn lên từ mực dưới, quấn gót + vạt áo (3 vòi)
    g_t = ease_out(seg(lt, 0.10, 0.80))
    tip0 = wp(-15.0, 112.0, vx, vy, ang)   # gót gần
    tip1 = wp(20.0, 120.0, vx, vy, ang)    # bàn chân xa
    tip2 = wp(-36.0, 94.0, vx, vy, ang)    # vạt áo choàng
    tend = [((tip0[0] - 42, tip0[1] + 180), tip0, +1, 93, 15.0),
            ((tip1[0] + 58, tip1[1] + 200), tip1, -1, 94, 16.5),
            ((tip2[0] - 14, tip2[1] + 222), tip2, +1, 95, 13.0)]
    for (base, tip, side, seed, wdt) in tend:
        _tendril(ctx, base, tip, side, g_t, seed, width=wdt, curl=1.0, t=t)

    # Vối lộn nhào rơi xuyên mực (giống v2)
    s = 2.95
    pp = pose(x=0.0, y=48.0 * s, s=s, facing=1, lean=0.05,
              head_tilt=-0.12 + 0.10 * math.sin(lt * 9),
              gaze=(0.15, 0.35),
              foot_near=(5.8 + 2.2 * math.sin(lt * 10.0), -4.0 + 3.4 * math.cos(lt * 10.0)),
              foot_far=(-5.2 + 2.4 * math.sin(lt * 10.0 + 1.7), -1.0 + 3.2 * math.cos(lt * 10.0 + 1.2)),
              hand_near=(10.5 + 4.2 * math.sin(lt * 9.0), -52.0 + 3.0 * math.cos(lt * 9.0)),
              hand_far=(-9.5 + 3.6 * math.sin(lt * 8.0 + 1.2), -51.0 + 3.0 * math.cos(lt * 8.0 + 1.2)),
              cloak=1.5 * math.sin(lt * 12.0 + 0.5), hair=1.2 * math.sin(lt * 10.0 + 0.3), bob=0.6 * math.sin(lt * 12.0))
    ctx.save(); ctx.translate(vx, vy); ctx.rotate(ang)
    RIG.draw(ctx, pp, expr="scared")
    ctx.restore()

    # 1 vòi mảnh vẽ ĐÈ lên chân Vối (cảm giác đã quấn chặt)
    wrap = clamp((lt - 0.60) / 0.22)
    if wrap > 0.04:
        p0 = wp(2.0, 123.0, vx, vy, ang); p1 = wp(27.0, 114.0, vx, vy, ang)
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - 15)
        pts = [(p0[0], p0[1]), mid, (p1[0], p1[1])]
        K.brush(ctx, pts, 9.5, (0.026, 0.022, 0.034), seed=96, amp=1.2, alpha=0.95 * wrap, taper_start=0.5, taper_end=0.4, pass2=False, spacing=7)
        K.brush(ctx, [(x + 2.6, y - 1.6) for (x, y) in pts], 2.4, (0.36, 0.29, 0.45), seed=97, amp=0.8, alpha=0.38 * wrap, taper_start=0.2, taper_end=0.2, pass2=False, spacing=7)

    vignette(ctx, 0.42, col=(0.0, 0.0, 0.0))

# ================================================================ SHOT 2 — HOOK: giấy ngà + mặt trời mực + ĐỪNG ĐỂ TRỜI TỐI
def s02(ctx, lt, dur, t):
    ctx.set_source_rgb(*K.mix("paper_lt", "paper", 0.25)); ctx.paint()
    # mặt trời mực vẽ run tay
    cx, cy, R = 540, 760, 168
    grow = ease_out(seg(lt, 0.0, 0.9))
    # đĩa sáng
    K.glow(ctx, cx, cy, 420, "fire_lt", 0.30 * grow, additive=False)
    K.blob(ctx, cx, cy, R * 0.96, "paper_lt", seed=21, points=16, amp=R * 0.03, alpha=0.95 * grow)
    # vòng tròn mực nét run (vẽ dần)
    n = 20
    ring = [(cx + math.cos(a) * R * (1 + 0.025 * math.sin(a * 5 + 1)), cy + math.sin(a) * R * (1 + 0.03 * math.cos(a * 4))) for a in [i / n * TAU for i in range(n + 1)]]
    kn = max(2, int(len(ring) * grow))
    if grow > 0.05:
        K.brush(ctx, ring[:kn], 9.0, "ink", seed=22, amp=3.0, taper_start=0.5, taper_end=0.5, pass2=False, spacing=8)
        K.brush(ctx, [ring[0], ring[-1]], 1, "ink", seed=22, amp=3.0, pass2=False)
        # tia mặt trời
        for k in range(12):
            a = k / 12 * TAU + 0.26
            ap = ease_out(seg(lt, 0.25 + k * 0.045, 0.5 + k * 0.045))
            if ap > 0.02:
                r0, r1 = R + 34, R + 34 + 70 * ap
                K.brush(ctx, [(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a + 0.06) * (r0 + r1) / 2, cy + math.sin(a + 0.06) * (r0 + r1) / 2), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)], 7.5, "ink", seed=30 + k, amp=2.5, taper_start=0.6, taper_end=0.2, pass2=False, spacing=8)
        # chi tiết trong đĩa: vòng xoáy mực + gạch bóng
        if grow > 0.75:
            K.hatch(ctx, [(cx - R * 0.9, cy - R * 0.8), (cx + R * 0.9, cy - R * 0.8), (cx + R * 0.9, cy + R * 0.9), (cx - R * 0.9, cy + R * 0.9)], angle=-28, spacing=15, width=3.0, color="umber_dk", seed=23, alpha=0.25 * seg(grow, 0.75, 1.0), amp=2.0, smooth=False)
    # gạch chéo đỏ son: ĐỪNG ĐỂ TRỜI TỐI (quét mực)
    slash_ln = (260, 1140, 200)  # bắt đầu (x,y) cuối (x,y)
    sp = ease_out(seg(lt, 1.05, 1.6))
    if sp > 0.02:
        x0, y0, x1, y1 = 250, 520, 850, 1010
        xm = x0 + (x1 - x0) * sp; ym = y0 + (y1 - y0) * sp
        K.brush(ctx, [(x0, y0), ((x0 + xm) / 2 + 14, (y0 + ym) / 2 - 14), (xm, ym)], 26.0, "red", seed=41, amp=4.0, taper_start=0.55, taper_end=0.35, pass2=False, spacing=10)
    # chữ (2 dòng cho khỏi tràn khung)
    ta = ease_out(seg(lt, 0.55, 1.05))
    if ta > 0.01:
        y1 = 1232 - 18 * (1 - ta); y2 = 1418 - 18 * (1 - ta)
        K.draw_text(ctx, "ĐỪNG ĐỂ", 540, y1, K.FONT_HAND, 174, "ink", "cm", alpha=ta, wght=900, jitter=1.8, seed=7)
        K.draw_text(ctx, "TRỜI TỐI.", 540, y2, K.FONT_HAND, 174, "ink", "cm", alpha=ta, wght=900, jitter=1.8, seed=9)
        up = ease_out(seg(lt, 1.2, 1.8))
        if up > 0.02:
            K.brush(ctx, [(300, y2 + 114), (440, y2 + 126), (640, y2 + 112), (int(300 + 480 * up), y2 + 120)], 14.0, "red", seed=43, amp=3.5, alpha=0.95, taper_start=0.4, taper_end=0.25, pass2=False, spacing=9)
    # chú thích nhỏ dưới đáy
    if lt > 1.45:
        K.draw_text(ctx, "luật số 1 của Xứ Mực", 540, 1610, K.FONT_HAND2, 42, "ink_fade", "cm", alpha=seg(lt, 1.45, 1.85))
    vignette(ctx, 0.16, col=(0.25, 0.18, 0.10))
    a5_overlay(ctx, lt)

# ================================================================ SHOT 3 — MỞ MÀN: NGÀY 1 (ướt lạnh run → nhìn tay áo)
def s03(ctx, lt, dur, t):
    begin_zoom(ctx, 1.0)
    WORLD.draw(ctx, (40 + 10 * lt, 40 + 4 * lt))
    # items & props (y-sort)
    PR.dry_grass(ctx, 250, 1042, 3.7, seed=1, t=t)
    PR.dry_grass(ctx, 828, 1096, 3.7, seed=2, t=t + 1)
    PR.boulder(ctx, 915, 1140, 4.0, seed=41)
    PR.bush(ctx, 148, 1190, 3.6, seed=31, sway=math.sin(t * 1.7) * 0.5)
    PR.pebble(ctx, 630, 1492, 3.6, seed=52)
    # --- hiệu ứng BỊ ƯỚT tới giới hạn (≥72%): Vối run lạnh, ôm mình, nước nhỏ giọt
    #     (cường độ bám theo chỉ số thật: mạnh nhất lúc mới tỉnh, dịu dần tới khi chỉ số về dưới 72%)
    cold = clamp(stat_over(t)["uot"] * 3.5)
    if cold > 0.02:
        # vũng nước mực loang dưới chân
        ctx.save(); ctx.translate(540, 1252); ctx.scale(1.0, 0.20)
        ctx.new_path(); ctx.arc(0, 0, 64 * (0.5 + 0.5 * cold), 0, TAU)
        ctx.set_source_rgba(0.36, 0.52, 0.58, 0.40 * cold); ctx.fill()
        ctx.new_path(); ctx.arc(0, 0, 64 * (0.5 + 0.5 * cold), 0, TAU)
        ctx.set_source_rgba(*K.col("ink", 0.50 * cold)); ctx.set_line_width(5.0); ctx.stroke()
        ctx.restore()
    # Vối
    look = ease_io(seg(lt, 1.0, 1.6)) * (1 - ease_io(seg(lt, 1.9, 2.3)))
    # nhìn tay áo: giơ tay trái/near lên trước ngực
    arm_up = bump(lt, 1.7, 2.9)
    hn = (5.0 + 2.0 * arm_up, -36.5 - 10.0 * arm_up)
    hf = (-3.6 - 3.0 * bump(lt, 2.6, 3.2), -37.0 - 6.0 * bump(lt, 2.6, 3.2))
    # ôm mình khi lạnh (ướt tới giới hạn → LẠNH)
    hn = (hn[0] - 6.4 * cold, hn[1] - 8.2 * cold)
    hf = (hf[0] + 6.6 * cold, hf[1] - 5.6 * cold)
    if lt < 1.25:
        expr = "worried"
    elif lt < 1.7:
        expr = "neutral"
    elif lt < 2.6:
        expr = "worried"
    else:
        expr = "deadpan"
    vx = 540 + 1.5 * math.sin(lt * 47.0) * cold
    pp = pose(x=vx, y=1250, s=3.65, facing=1,
              bob=0.45 * math.sin(t * 2.3) - 0.55 * cold + 0.28 * math.sin(lt * 19.0) * cold,
              sh=1.0 - 0.022 * cold + 0.014 * math.sin(lt * 38.0) * cold,
              crouch=2.6 * cold + 0.7 * cold * math.sin(lt * 17.0),
              lean=0.03 + 0.095 * cold,
              head_tilt=-0.14 * look + 0.10 * bump(lt, 2.2, 3.1) - 0.10 * cold,
              gaze=(0.4 - 0.9 * look + 0.2 * arm_up, 0.25 * arm_up + 0.20 * cold),
              hand_near=hn, hand_far=hf,
              blink=1.0 if 1.25 < lt < 1.37 else (0.85 if 0.55 < lt < 0.68 else 0.0))
    RIG.draw(ctx, pp, expr=expr)
    # giọt nước nhỏ từ tóc / vạt áo
    if cold > 0.03:
        for k, (dx, dy, ph0) in enumerate([(-34, 900, 0.05), (24, 906, 0.42), (-46, 1082, 0.62), (48, 1098, 0.22), (-38, 1206, 0.78), (40, 1212, 0.52)]):
            uu = (lt * 1.75 + ph0) % 1.0
            a = cold * (1 - uu) ** 0.8
            if a < 0.05:
                continue
            dxp = 540 + dx + 5 * math.sin(lt * 9 + k)
            dyp = dy + (120 + 18 * (k % 2)) * (uu ** 1.45)
            pts = [(dxp, dyp - 13), (dxp + 6.5, dyp - 3), (dxp + 5.5, dyp + 6), (dxp, dyp + 9), (dxp - 5.5, dyp + 6), (dxp - 6.5, dyp - 3)]
            K.shape(ctx, pts, (0.62, 0.80, 0.85), "ink", 2.4, seed=300 + k, amp=0.35, alpha=clamp(a * 1.25))
    # hơi thở lạnh
    for k in range(2):
        uu = (lt * 1.1 + k * 0.5) % 1.0
        a = cold * (1 - uu) * 0.38
        if a > 0.03:
            K.blob(ctx, 576 + 22 * uu, 1004 - 18 * uu - k * 9, 9 + 14 * uu, "paper_lt", seed=320 + k, points=8, amp=1.6, alpha=a, sx=1.25, sy=0.85)
    PR.twig(ctx, 742, 1398, 3.7, seed=2, t=t)
    PR.twig(ctx, 792, 1370, 3.5, seed=3, t=t)
    PR.flint(ctx, 335, 1432, 3.7, seed=3, t=t)
    end_zoom(ctx)
    # fade từ giấy trắng vào
    fa = 1 - ease_out(seg(lt, 0.0, 0.55))
    if fa > 0.01:
        ctx.set_source_rgba(*K.col("paper_lt", fa)); ctx.paint()

# ================================================================ SHOT 4 — nhặt Cỏ Khô #1
def s04(ctx, lt, dur, t):
    begin_zoom(ctx, 1.02)
    WORLD.draw(ctx, (78, 40))
    PR.boulder(ctx, 905, 1160, 4.0, seed=41)
    picked = lt > 1.18
    gx, gy = 345, 1050
    # Vối đi từ phải sang trái tới bụi cỏ
    mv = ease_out(seg(lt, 0.0, 1.05))
    vx = 680 - 225 * mv; vy = 1170 - 78 * mv
    bend = bump(lt, 0.95, 1.75)
    facing = -1
    if lt < 1.05:
        pp = walk_pose(lt, vx, vy, 3.65, facing=-1, speed=10.0, stride=6.2, lift=3.6)
        expr = "neutral"
    else:
        pp = pose(x=vx, y=vy, s=3.65, facing=-1, crouch=8.5 * bend, lean=0.36 * bend,
                  head_tilt=0.12 * bend, gaze=(0.5, 0.55 * bend),
                  hand_near=(5 + 8 * bend, -36.5 + 28.5 * bend), hand_far=(-3.6 - 2 * bend, -37 + 4 * bend),
                  bob=0.6 * math.sin(t * 2.4))
        expr = "excited" if lt > 1.25 else "neutral"
    # vẽ theo thứ tự y: cỏ (1050) → Vối (1050..1170)
    PR.dry_grass(ctx, gx, gy, 3.7, seed=1, t=t, picked=picked)
    RIG.draw(ctx, pp, expr=expr)
    # sparkle & popup
    if 1.14 < lt < 1.75:
        u = (lt - 1.14) / 0.61
        PR.sparkle(ctx, gx, gy - 48, 46 * (1 - u * 0.5) * (0.6 + 0.6 * math.sin(min(1, u * 2) * math.pi)), alpha=clamp(1.6 * (1 - u)), rot=u * 1.2)
    HUD.draw_popup(ctx, "Cỏ Khô", gx, gy - 64, life=seg(lt, 1.18, 1.95), size=62)
    end_zoom(ctx)

# ================================================================ SHOT 5 — nhặt Cỏ Khô #2
def s05(ctx, lt, dur, t):
    begin_zoom(ctx, 1.02)
    WORLD.draw(ctx, (126, 58))
    picked = lt > 0.52
    gx, gy = 500, 1062
    mv = ease_out(seg(lt, 0.0, 0.52))
    vx = 830 - 215 * mv; vy = 1152 - 54 * mv
    bend = bump(lt, 0.42, 1.1)
    if lt < 0.52:
        pp = walk_pose(lt, vx, vy, 3.65, facing=-1, speed=11.0, stride=6.2, lift=3.6)
    else:
        pp = pose(x=vx, y=vy, s=3.65, facing=-1, crouch=8.5 * bend, lean=0.36 * bend, head_tilt=0.12 * bend, gaze=(0.5, 0.55 * bend),
                  hand_near=(5 + 8 * bend, -36.5 + 28.5 * bend), hand_far=(-3.6, -37.0), bob=0.6 * math.sin(t * 2.4))
    PR.dry_grass(ctx, gx, gy, 3.7, seed=2, t=t + 1, picked=picked)
    RIG.draw(ctx, pp, expr=("happy" if lt > 0.6 else "neutral"))
    if 0.5 < lt < 1.05:
        u = (lt - 0.5) / 0.55
        PR.sparkle(ctx, gx, gy - 48, 40 * (1 - u * 0.4), alpha=clamp(1.6 * (1 - u)), rot=u)
    HUD.draw_popup(ctx, "Cỏ Khô", gx, gy - 64, life=seg(lt, 0.52, 1.2), size=62)
    end_zoom(ctx)

# ================================================================ SHOT 6 — Cành Khô ×2 + Thỏ Mực
def s06(ctx, lt, dur, t):
    begin_zoom(ctx, 1.02)
    WORLD.draw(ctx, (190, 78))
    # Thỏ Mực: thò ra từ bụi phía xa rồi nhảy đi
    r_appear = seg(lt, 0.72, 0.86)
    rx = 800 - 300 * ease_io(seg(lt, 0.86, 1.75)) + 14 * math.sin(lt * 9)
    ry = 1148 - 4 * math.sin(lt * 8)
    hop = abs(math.sin((lt - 0.72) * 8.5)) * 0.8 * seg(lt, 0.72, 0.86) if lt > 0.72 else 0.0
    if r_appear > 0.02:
        PR.dry_grass(ctx, 838, 1160, 3.5, seed=23, t=t, sway_amp=1.4)
        draw_tho(ctx, rx, ry, 3.5, facing=-1, hop=hop * r_appear, alert=0.9, look=0.5, t=t, alpha=r_appear)
    # Vối nhặt 2 cành
    t1, t2 = 0.20, 0.47
    picked1 = lt > t1; picked2 = lt > t2
    bend = max(bump(lt, 0.08, 0.36), bump(lt, 0.36, 0.64))
    startle = bump(lt, 0.78, 1.75)
    vx, vy = 835, 1212
    if lt < 0.72:
        pp = pose(x=vx, y=vy, s=3.65, facing=-1, crouch=9 * bend, lean=0.36 * bend, head_tilt=0.1 * bend, gaze=(0.5, 0.55 * bend),
                  hand_near=(5 + 8 * bend, -36.5 + 28.5 * bend), hand_far=(-3.6, -37.0))
        expr = "happy" if lt > 0.56 else "neutral"
    else:
        pp = pose(x=vx + 40 * ease_out(seg(lt, 0.78, 0.95)) * (1 - 0.3 * seg(lt, 1.2, 1.7)), y=vy, s=3.65, facing=-1,
                  lean=-0.13 * startle, crouch=3 * startle, head_tilt=-0.08 * startle, gaze=(0.5, 0.1),
                  hand_far=(-3.6 - 6 * seg(lt, 0.8, 1.0) * (1 - seg(lt, 1.3, 1.7)), -37 - 18 * seg(lt, 0.8, 1.0) * (1 - seg(lt, 1.3, 1.7))),
                  hand_near=(5.5, -38 + 4 * seg(lt, 0.8, 1.0) * (1 - seg(lt, 1.3, 1.7))), bob=0.5 * math.sin(t * 2.4))
        expr = "surprised" if lt < 1.25 else "happy"
    PR.twig(ctx, 730, 1222, 3.6, seed=2, t=t, picked=picked1)
    PR.twig(ctx, 672, 1228, 3.6, seed=3, t=t, picked=picked2)
    RIG.draw(ctx, pp, expr=expr)
    if t1 < lt < t1 + 0.55:
        u = (lt - t1) / 0.55
        PR.sparkle(ctx, 730, 1170, 38 * (1 - u * 0.4), alpha=clamp(1.6 * (1 - u)), rot=u)
    if t2 < lt < t2 + 0.55:
        u = (lt - t2) / 0.55
        PR.sparkle(ctx, 672, 1176, 38 * (1 - u * 0.4), alpha=clamp(1.6 * (1 - u)), rot=u + 0.6)
    HUD.draw_popup(ctx, "Cành Khô", 706, 1118, life=seg(lt, t1, t1 + 0.46), size=60)
    # dấu "!" khi giật mình + tên sinh vật nhỏ
    ex_a = clamp(seg(lt, 0.8, 0.9) * (1 - seg(lt, 1.25, 1.4)))
    if ex_a > 0.02:
        K.draw_text(ctx, "!", rx - 46, ry - 104, K.FONT_HAND, 120, "red", "cm", alpha=ex_a, wght=900)
    tag_a = clamp(seg(lt, 0.78, 0.92) * (1 - seg(lt, 1.52, 1.7)))
    if tag_a > 0.01:
        K.draw_text_outline(ctx, "Thỏ Mực", rx + 16, ry - 168, K.FONT_HAND2, 44, "paper_lt", "ink", 5.0, "cm", alpha=tag_a)
        K.brush(ctx, [(rx - 52, ry - 140), (rx + 16, ry - 136), (rx + 86, ry - 142)], 5.0, "red", seed=77, amp=1.5, alpha=tag_a, taper_start=0.4, taper_end=0.2, pass2=False)
    end_zoom(ctx)

# ================================================================ SHOT 7 — Đá Lửa
def s07(ctx, lt, dur, t):
    begin_zoom(ctx, 1.03)
    WORLD.draw(ctx, (250, 92))
    picked = lt > 0.42
    fx, fy = 640, 1254
    mv = ease_out(seg(lt, 0.0, 0.36))
    vx = 880 - 130 * mv; vy = 1300 - 24 * mv
    bend = bump(lt, 0.24, 0.92)
    cheer = ease_out(seg(lt, 0.78, 1.12))
    if lt < 0.42:
        pp = pose(x=vx, y=vy, s=3.7, facing=-1, crouch=10 * bend, lean=0.38 * bend, head_tilt=0.1 * bend, gaze=(0.5, 0.6 * bend),
                  hand_near=(5 + 8.5 * bend, -36.5 + 29 * bend), hand_far=(-3.6, -37.0))
        expr = "neutral"
    else:
        pp = pose(x=vx, y=vy, s=3.7, facing=-1, crouch=10 * bend, lean=0.38 * bend - 0.08 * cheer, head_tilt=0.1 * bend - 0.08 * cheer, gaze=(0.5, 0.6 * bend - 0.4 * cheer),
                  hand_near=(5 + 8.5 * bend + 2 * cheer, -36.5 + 29 * bend - 22 * cheer), hand_far=(-3.6 - 1 * cheer, -37.0 - 3 * cheer), bob=0.6 * math.sin(t * 2.4))
        expr = "excited"
    PR.pebble(ctx, 560, 1300, 3.6, seed=55)
    PR.flint(ctx, fx, fy, 3.8, seed=3, t=t, picked=picked)
    RIG.draw(ctx, pp, expr=expr)
    # tia lửa bật ra khi nhặt
    if 0.42 < lt < 0.95:
        u = (lt - 0.42) / 0.53
        for k in range(7):
            a = -2.6 + k * 0.55
            r0 = 20 + 80 * ease_out(u); r1 = r0 + 36 * (1 - u)
            PR.brush(ctx, [(fx + math.cos(a) * r0, fy - 34 + math.sin(a) * r0 * 0.8), (fx + math.cos(a) * r1, fy - 34 + math.sin(a) * r1 * 0.8)], 6.5 * (1 - u * 0.5), "fire" if k % 2 else "fire_lt", seed=70 + k, amp=1.5, alpha=clamp(1.5 * (1 - u)), taper_start=0.5, taper_end=0.1, pass2=False)
        PR.sparkle(ctx, fx, fy - 40, 52 * (1 - u * 0.5), alpha=clamp(1.5 * (1 - u)), rot=u * 1.3)
    HUD.draw_popup(ctx, "Đá Lửa", fx, fy - 66, life=seg(lt, 0.42, 1.15), size=62)
    end_zoom(ctx)

# ================================================================ SHOT 8 — Thẻ công thức BÓ ĐUỐC
def s08(ctx, lt, dur, t):
    begin_zoom(ctx, 1.02)
    WORLD.draw(ctx, (250, 92))
    # Vối đứng bên phải thẻ, khoanh tay chờ, gật gù
    t_in = ease_out(seg(lt, 0.0, 0.32))
    cheer = ease_out(seg(lt, 1.42, 1.75))
    pp = pose(x=958, y=1330, s=3.5, facing=-1, bob=0.5 * math.sin(t * 2.4), lean=0.02,
              hand_near=(6.5 + 2.5 * cheer, -44 - 9 * cheer), hand_far=(-5.5, -40 - 3 * cheer),
              head_tilt=-0.07 * cheer, gaze=(0.5, 0.1))
    PR.dry_grass(ctx, 995, 1505, 3.3, seed=6, t=t)
    RIG.draw(ctx, pp, expr=("excited" if lt > 1.45 else "hopeful"))
    end_zoom(ctx)
    # trang sổ tay (không con trỏ chuột, không nút bấm)
    if t_in > 0.01:
        press = ease_out(seg(lt, 1.2, 1.55))
        done = ease_io(seg(lt, 1.6, 2.2))
        HUD.draw_craft_card(ctx, t_in=t_in, t=t, pressed=press, done=done)
        # tên thành phẩm
        if 1.55 < lt < 2.6:
            HUD.draw_popup(ctx, "Bó Đuốc!", 540, 1385, life=seg(lt, 1.55, 2.6), color="fire_lt", size=70)
            if lt < 1.9:
                u = (lt - 1.55) / 0.35
                PR.sparkle(ctx, 540, 1330, 70 * (1 - u * 0.4), alpha=1 - u * 0.6, rot=u * 1.5)
                PR.sparkle(ctx, 430, 1310, 40 * (1 - u * 0.4), alpha=1 - u * 0.6, rot=-u)
                PR.sparkle(ctx, 660, 1306, 40 * (1 - u * 0.4), alpha=1 - u * 0.6, rot=u)

# ================================================================ SHOT 9 — Bó Đuốc bùng lửa
def s09(ctx, lt, dur, t):
    begin_zoom(ctx, 1.02)
    WORLD.draw(ctx, (220, 100))
    PR.boulder(ctx, 880, 1210, 3.8, seed=44)
    PR.dry_grass(ctx, 770, 1390, 3.7, seed=4, t=t)
    PR.bush(ctx, 130, 1390, 3.6, seed=33, sway=math.sin(t * 1.6) * 0.5)
    has = lt > 0.14
    raise_ = ease_out(seg(lt, 0.14, 0.56))
    ignite = ease_out(seg(lt, 0.30, 0.52)) if has else 0.0
    lit = ignite
    pop = bump(lt, 0.48, 0.95)
    hn = (5.0 + 9.5 * raise_, -37.0 - 15.0 * raise_ + 3.5 * pop)
    pp = pose(x=470, y=1300, s=4.0, facing=1, lean=-0.03, bob=0.5 * math.sin(t * 2.3) - 0.5 * pop,
              sh=1.0 + 0.035 * pop, hand_near=hn, head_tilt=-0.06 * raise_, gaze=(0.55, -0.1))
    expr = "excited" if lt < 0.62 else ("happy" if lt < 0.95 else "smug")
    anchors = RIG.draw(ctx, pp, expr=expr, item=("torch" if has else None))
    if has:
        draw_flame(ctx, anchors, 4.0, t, lit=lit, size=0.92 + 0.2 * pop, seed=5, glow_alpha=0.5 + 0.3 * pop)
        tip = anchors["torch_tip"]
        if ignite > 0.2:
            # vòng lửa bùng + sao lửa
            sp = ease_out(seg(lt, 0.34, 0.85))
            if sp < 0.99 and lt > 0.34:
                PR.pink_light_ring(ctx, tip[0], tip[1] - 20, 60 + 190 * sp, t=t, alpha=0.75 * (1 - sp))
            for k in range(6):
                a = -2.7 + k * 0.55 + 0.2
                ap = bump(lt, 0.34 + k * 0.02, 0.85 + k * 0.02)
                if ap > 0.02:
                    r0 = 40 + 70 * (1 - ap); r1 = r0 + 38 * ap
                    PR.brush(ctx, [(tip[0] + math.cos(a) * r0, tip[1] - 26 + math.sin(a) * r0), (tip[0] + math.cos(a) * r1, tip[1] - 26 + math.sin(a) * r1)], 7.0 * ap, "fire_lt" if k % 2 else "fire", seed=90 + k, amp=1.5, alpha=clamp(1.3 * ap), taper_start=0.5, taper_end=0.1, pass2=False)
    end_zoom(ctx)

# ================================================================ SHOT 10 — Chạng vạng 3 nhịp
def s10(ctx, lt, dur, t):
    begin_zoom(ctx, 1.04, 540, 1150)
    k_dusk = ease_io(seg(lt, 0.0, 2.5, 0.0, 0.92))
    WORLD.draw(ctx, (190, 70))
    grade(ctx, "dusk", k_dusk)
    PR.boulder(ctx, 140, 1350, 3.8, seed=44)
    PR.bush(ctx, 890, 1400, 3.5, seed=35, sway=math.sin(t * 1.6) * 0.5)
    pp = pose(x=520, y=1260, s=3.8, facing=1, bob=0.5 * math.sin(t * 2.3), lean=0.02 - 0.03 * seg(lt, 1.4, 2.4),
              hand_near=(10.0, -52.0 - 1.5 * seg(lt, 1.4, 2.4)), head_tilt=-0.16 * ease_io(seg(lt, 1.2, 2.3)), gaze=(0.5, -0.7 * ease_io(seg(lt, 1.2, 2.3))))
    expr = "neutral" if lt < 1.5 else "worried"
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    draw_flame(ctx, anchors, 3.8, t, lit=1.0, size=0.98, seed=5, glow_alpha=0.58 + 0.2 * k_dusk)
    end_zoom(ctx)
    # mực bắt đầu gợn ở mép (rất nhẹ)
    ink = seg(lt, 2.4, 3.5, 0.0, 0.12)
    tip = anchors["torch_tip"]
    if ink > 0.001:
        ctx.push_group(); PR.draw_ink_layer(ctx, ink, t=t, seed=3, depth=620, holes=[(tip[0], tip[1], 470)]); ctx.pop_group_to_source(); ctx.paint()
        PR.firelight(ctx, tip[0], tip[1] - 6, 470, t=t, dark=0.0, warm=0.30 * seg(lt, 2.4, 3.5))

# ================================================================ SHOT 11 — Mực loang, trời sập tối
def s11(ctx, lt, dur, t):
    z = 1.0 + 0.06 * ease_io(seg(lt, 0.0, 3.0, 0, 1))
    begin_zoom(ctx, z, 540, 1020)
    WORLD.draw(ctx, (190, 70))
    grade(ctx, "dusk", 0.92)
    k_night = ease_io(seg(lt, 0.3, 2.7, 0.0, 0.78))
    if k_night > 0.001:
        grade(ctx, "night", k_night)
    # items xa xa
    PR.boulder(ctx, 150, 1360, 3.8, seed=44)
    PR.dry_grass(ctx, 890, 1420, 3.6, seed=4, t=t, picked=True)
    # Vối lo lắng nhìn quanh
    lookL = bump(lt, 0.7, 1.45); lookR = bump(lt, 1.45, 2.15)
    shiver = 0.7 * math.sin(lt * 42) * seg(lt, 1.9, 2.5)
    pp = pose(x=540 + shiver, y=1260, s=3.8, facing=1, bob=0.5 * math.sin(t * 2.6), lean=0.0,
              hand_near=(9.5, -51.0), hand_far=(-4.5, -39.0),
              head_tilt=0.16 * lookL - 0.14 * lookR, gaze=(-0.7 * lookL + 0.55 * lookR, 0.05),
              crouch=1.8 * seg(lt, 1.2, 2.0))
    expr = "worried" if lt < 1.25 else "scared"
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.8, t, lit=1.0, size=0.96, seed=5, glow_alpha=0.5 + 0.15 * k_night)
    ink_amt = 0.06 + 0.42 * ease_io(seg(lt, 0.3, 2.8))
    night_light(ctx, t, tip, holes_r=450, amount=ink_amt, depth=620, dark=0.60 * ease_io(seg(lt, 0.3, 2.7)), warm=0.42, core=0.16)

# ================================================================ SHOT 12 — Bóng Đói trồi lên
def s12(ctx, lt, dur, t):
    begin_zoom(ctx, 1.03, 540, 1080)
    WORLD.draw(ctx, (150, 76))
    grade(ctx, "night", 1.0)
    # bụi cỏ & boulder
    PR.boulder(ctx, 960, 1380, 3.8, seed=47)
    PR.dry_grass(ctx, 190, 1370, 3.6, seed=8, t=t)
    # --- Bóng Đói
    rise = ease_out(seg(lt, 0.22, 1.65))
    if rise > 0.001:
        ink_puddle(ctx, 330, 1198, 70 + 20 * rise, 20 + 5 * rise, seed=5)
        c_lean = 0.05 + 0.10 * ease_io(seg(lt, 2.0, 3.3))
        c_sway = 2.6 * math.sin(lt * 2.2 + 0.4) * rise
        reach = ease_io(seg(lt, 2.1, 3.4))
        cp = dict(x=330, y=1196, s=3.55, facing=1, rise=rise, sway=c_sway, lean=c_lean,
                  head_tilt=0.05 * math.sin(lt * 1.7), mouth=0.12 + 0.22 * seg(lt, 1.3, 2.2) + 0.25 * reach,
                  arm_near=(38 + 8 * reach, -44 - 6 * reach), arm_far=(28 + 5 * reach, -66 - 4 * reach), eye=1.0, t=t, seed=500)
        BONG.draw(ctx, cp, t=t)
    # --- Vối
    brace = ease_io(seg(lt, 1.85, 2.3))
    recoil = bump(lt, 0.95, 1.9)
    kick, kenv = bite_kick(t)
    vx = 690 + 16 * recoil + 0.8 * math.sin(lt * 38) * seg(lt, 1.1, 2.0) + 7.0 * kick
    pp = pose(x=vx, y=1272, s=3.9, facing=-1, crouch=2.5 + 4.5 * brace + 1.3 * kenv, lean=0.02 - 0.12 * recoil + 0.11 * brace + 0.045 * kenv,
              bob=0.7 * math.sin(t * 5.5) - 0.4 * kenv,
              hand_near=(11.0 + 3.0 * brace, -45.0 - 3.0 * brace), hand_far=(-3.6 - 6.0 * recoil - 2 * brace, -37.0 - 10.0 * recoil - 10 * brace),
              head_tilt=0.06 * recoil - 0.03 * brace, gaze=(0.5, 0.1))
    expr = "worried" if lt < 0.95 else "scared"
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.9, t, lit=1.0, size=0.98, seed=5, glow_alpha=0.55)
    night_light(ctx, t, tip, holes_r=520, amount=1.0, depth=1500, warm=0.50, core=0.15)
    # --- BÓNG MỰC bò khỏi vũng mực, lao vào cắn (Mất não ≥72% → mỗi nhịp cắn rút 3.5% Máu)
    for (wx, wy, ms, fac, sd, r0, r1, hits) in [
        (560, 1336, 1.85, 1, 311, 0.35, 0.95, [27.90, 29.70]),
        (872, 1352, 2.0, -1, 322, 0.75, 1.35, [28.80, 30.60]),
    ]:
        rise = ease_out(seg(lt, r0, r1))
        if rise <= 0.01:
            continue
        sx, sy = _zoom_pt(wx, wy, 1.03, 540, 1080)
        lunge, mouth, rc = _lunge_state(t, hits)
        ctx.save(); ctx.translate(sx + 4, sy + 2); ctx.scale(1.0, 0.24)
        K.blob(ctx, 0, 0, 66 * ms * (0.5 + 0.5 * rise), (0.03, 0.026, 0.04), seed=sd + 9, points=11, amp=7.0, alpha=0.92)
        ctx.restore()
        info = draw_muc(ctx, sx, sy, s=ms, t=t, facing=fac, seed=sd, look=(0.55 + 0.25 * lunge, 0.2),
                        mouth=mouth, lunge=lunge, rise=rise, bob=0.9 * math.sin(lt * 4.6 + sd) - 2.0 * rc)
        if info:
            for th in hits:
                u = (t - th) / 0.44
                if 0.0 <= u < 1.0:
                    mx, my = info["mouth"]
                    draw_bite_fx(ctx, mx + fac * 12, my, u, s=1.25, seed=sd + int((th % 7) * 10), facing=fac)
    # thẻ tên sinh vật
    ta = seg(lt, 1.45, 1.75) * (1 - seg(lt, 3.5, 3.95))
    if ta > 0.01:
        HUD.draw_creature_tag(ctx, 330, 690, "Bóng Đói", alpha=ta, size=68)

# ================================================================ SHOT 13 — Vung đuốc, Bóng Đói tan
def s13(ctx, lt, dur, t):
    hit_t = 0.68
    dx = 11 * math.sin(lt * 62) * clamp(1 - (lt - hit_t) / 0.42) if lt > hit_t else 0.0
    dy = 8 * math.cos(lt * 51) * clamp(1 - (lt - hit_t) / 0.42) if lt > hit_t else 0.0
    begin_zoom(ctx, 1.03, 540, 1080, dx=dx, dy=dy)
    WORLD.draw(ctx, (150, 76))
    grade(ctx, "night", 1.0)
    PR.boulder(ctx, 960, 1380, 3.8, seed=47)
    PR.dry_grass(ctx, 190, 1370, 3.6, seed=8, t=t)
    # --- Bóng Đói lao tới rồi tan
    lunge = ease_out(seg(lt, 0.0, 0.6))
    cx = 330 + 190 * lunge - 95 * ease_out(seg(lt, hit_t, hit_t + 0.26))
    cy = 1196 - 10 * math.sin(clamp(lt / 0.6) * math.pi) + 6 * ease_out(seg(lt, hit_t, hit_t + 0.3))
    dis = clamp(seg(lt, hit_t + 0.03, hit_t + 0.68))
    if dis < 0.995:
        ink_puddle(ctx, 330, 1198, 84, 22, seed=5)
        cp = dict(x=cx, y=cy, s=3.55, facing=1, rise=1.0, sway=3.6 * math.sin(lt * 12) * (1 - dis),
                  lean=0.22 * lunge - 0.5 * (1 - lunge) * 0 + (-0.26 * seg(lt, hit_t, hit_t + 0.15)),
                  head_tilt=-0.12 * seg(lt, hit_t, hit_t + 0.15),
                  mouth=0.55 + 0.4 * lunge + 0.05 * seg(lt, hit_t, hit_t + 0.1),
                  arm_near=(40 + 26 * lunge - 14 * seg(lt, hit_t, hit_t + 0.15), -50 - 10 * lunge - 26 * seg(lt, hit_t, hit_t + 0.15)),
                  arm_far=(30 + 18 * lunge, -62 + 26 * seg(lt, hit_t, hit_t + 0.15)),
                  eye=1.0 + 0.15 * lunge, dissolve=dis, t=t, seed=500)
        BONG.draw(ctx, cp, t=t)
    # vết mực còn lại
    rem = ease_out(seg(lt, hit_t + 0.2, hit_t + 0.9))
    if rem > 0.02:
        ink_puddle(ctx, 455, 1208, 46 * rem, 12 * rem, seed=9, alpha=0.9 * rem)
    # --- Vối
    brace = ease_io(seg(lt, 1.15, 1.65))            # thả lỏng
    swing = bump(lt, 0.54, 0.94)
    shake = 0.8 * math.sin(lt * 40) * seg(lt, 0.72, 1.25)
    kick, kenv = bite_kick(t)
    vx = 690 - 8 * seg(lt, hit_t, hit_t + 0.3) + shake + 7.0 * kick
    hand_x = 13.0 + 6.5 * swing - 2.0 * brace
    hand_y = -48.0 - 1.0 * brace + 5.0 * swing
    pp = pose(x=vx, y=1272, s=3.9, facing=-1, crouch=6.5 - 3.5 * brace + 1.2 * bump(lt, 2.3, 3.0) + 1.3 * kenv, lean=0.10 + 0.10 * swing - 0.15 * brace + 0.045 * kenv,
              bob=0.8 * math.sin(t * 6.0) - 0.4 * kenv,
              hand_near=(hand_x, hand_y), hand_far=(-3.6 - 4 * (1 - brace), -37.0 - 10 * (1 - brace)),
              head_tilt=0.02 - 0.06 * brace, gaze=(0.5, 0.05), sweep=0.0)
    if lt < 0.2:
        expr = "scared"
    elif lt < 1.25:
        expr = "determined"
    elif lt < 2.25:
        expr = "scared"
    elif lt < 2.75:
        expr = "happy" if False else "hopeful"
    else:
        expr = "happy"
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    # lửa bùng khi vung
    fsize = 0.98 + 0.5 * bump(lt, 0.52, 0.98)
    draw_flame(ctx, anchors, 3.9, t, lit=1.0, size=fsize, seed=5, glow_alpha=0.55 + 0.25 * bump(lt, 0.5, 1.0))
    # vòng sáng đẩy lùi bóng tối
    rp = clamp((lt - hit_t) / 0.62)
    if 0 < rp < 1:
        rr = 90 + 660 * ease_out(rp)
        PR.pink_light_ring(ctx, tip[0], tip[1] - 6, rr, t=t, alpha=0.95 * (1 - rp) ** 0.8)
    # lớp mực + ánh sáng: vòng sáng mở rộng lúc vung
    hole_r = 500 + 110 * bump(lt, hit_t - 0.05, 1.5)
    night_light(ctx, t, tip, holes_r=hole_r, amount=1.0, depth=1500, warm=0.55 + 0.15 * bump(lt, hit_t, 1.2), core=0.15 + 0.12 * bump(lt, hit_t, 1.2))
    # --- BÓNG MỰC cuối cùng lao tới cắn (31.28s) rồi tan theo vòng lửa
    bsx, bsy = _zoom_pt(752, 1330, 1.03, 540, 1080, dx=dx, dy=dy)
    bm_dis = ease_io(seg(lt, 0.70, 1.10))
    if bm_dis < 0.995:
        lunge, mouth, rc = _lunge_state(t, [31.28], pre=0.24, post=0.36)
        info = draw_muc(ctx, bsx, bsy, s=1.9, t=t, facing=-1, seed=333, look=(0.55 + 0.25 * lunge, 0.25),
                        mouth=mouth, lunge=lunge, rise=1.0, dissolve=bm_dis, bob=0.8 * math.sin(lt * 4.8 + 3) - 2.0 * rc)
        if info:
            u = (t - 31.28) / 0.44
            if 0.0 <= u < 1.0:
                mx, my = info["mouth"]
                draw_bite_fx(ctx, mx - 12, my, u, s=1.25, seed=414, facing=-1)
    # flash ấm lúc va chạm (tỏa từ mũi đuốc, không phủ kín nền mực)
    if hit_t < lt < hit_t + 0.32:
        u = (lt - hit_t) / 0.32
        ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
        g = cairo.RadialGradient(tip[0], tip[1], 0, tip[0], tip[1], 840)
        a = 0.44 * (1 - u) ** 1.5
        g.add_color_stop_rgba(0.0, 1.0, 0.88, 0.60, a)
        g.add_color_stop_rgba(0.55, 1.0, 0.72, 0.38, a * 0.55)
        g.add_color_stop_rgba(1.0, 1.0, 0.62, 0.28, 0.0)
        ctx.set_source(g); ctx.paint(); ctx.restore()

# ================================================================ SHOT 14 — Đôi mắt lớn mở ra
def s14(ctx, lt, dur, t):
    z = 1.0 + 0.13 * ease_io(seg(lt, 0.2, 3.9, 0, 1))
    begin_zoom(ctx, z, 620, 1000)
    WORLD.draw(ctx, (200, 80))
    grade(ctx, "night", 1.0)
    PR.boulder(ctx, 200, 1380, 3.6, seed=44)
    PR.dry_grass(ctx, 900, 1410, 3.6, seed=4, t=t, picked=True)
    # Vối: thở phào, hạ đuốc → ĐÓI tới giới hạn: khuỵu xuống, mệt, bụng sôi → giật mình ngẩng lên
    eff = stat_effects(t)
    notice = ease_io(seg(lt, 2.15, 2.55))
    lower_ = ease_io(seg(lt, 0.35, 1.25)) * (1 - notice)
    raise_ = ease_io(seg(lt, 2.6, 3.05))
    tire = (seg(lt, 0.55, 1.0) * (1 - seg(lt, 1.85, 2.2))) if eff["doi"] else 0.0
    growl = (seg(lt, 0.78, 0.98) * (1 - seg(lt, 1.78, 2.05))) if eff["doi"] else 0.0
    br = 0.9 * math.sin(lt * 3.2) * (1 - seg(lt, 1.8, 2.2))
    sway = 0.045 * math.sin(lt * 4.2) * tire
    kick, kenv = bite_kick(t)
    pp = pose(x=600 + 1.5 * math.sin(lt * 37) * seg(lt, 2.5, 2.8) + 8.0 * kick, y=1280, s=3.8, facing=1,
              bob=0.5 * math.sin(t * 2.4) + br * 0.5 - 0.9 * tire - 0.5 * kenv,
              lean=0.02 - 0.07 * notice + 0.03 * raise_ + 0.10 * tire + sway + 0.05 * kenv,
              crouch=3.5 * notice + 3.2 * tire + 0.35 * math.sin(lt * 13.0) * tire + 1.3 * kenv,
              hand_near=(10.0 - 2.2 * lower_ + 1.4 * raise_, -50.0 + 10.5 * lower_ - 0.5 * raise_),
              hand_far=(-3.8, -37.5 - 4.5 * tire),
              head_tilt=-0.13 * notice + 0.04 * (1 - notice) + 0.12 * tire,
              gaze=(0.5 * (1 - notice) + 0.25 * notice - 0.08 * tire, -0.65 * notice + 0.42 * tire))
    if lt < 0.58:
        expr = "happy"
    elif lt < 2.15:
        expr = "tired"
    else:
        expr = "surprised"
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.8, t, lit=1.0, size=0.98, seed=5, glow_alpha=0.55)
    night_light(ctx, t, tip, holes_r=305, amount=1.0, depth=1500, warm=0.50, core=0.15)
    # --- bụng đói cồn cào (vẽ sau lớp mực để nổi trên nền tối)
    if growl > 0.02:
        draw_growl(ctx, 646, 1190, u=growl, flip=1, t=t, seed=61, scale=1.05)
        draw_growl_text(ctx, 730, 1152, alpha=clamp(growl * 1.2), scale=1.12)
    # --- BÓNG MỰC: một con bò vào từ đáy khung, một con chỉ hé mắt trong mực (khi Đôi mắt lớn mở ra)
    for (wx, wy, ms, fac, sd, r0, r1, hits, lookx) in [
        (484, 1350, 1.95, 1, 341, 2.35, 3.05, [37.42], 0.65),
        (902, 1388, 1.70, -1, 352, 2.75, 3.45, [], -0.55),
    ]:
        rise = ease_out(seg(lt, r0, r1))
        if rise <= 0.01:
            continue
        sx, sy = _zoom_pt(wx, wy, z, 620, 1000)
        if hits:
            lunge, mouth, rc = _lunge_state(t, hits)
        else:
            lunge, mouth, rc = 0.0, 0.2 + 0.08 * math.sin(lt * 5.0 + 2.0), 0.0
        info = draw_muc(ctx, sx, sy, s=ms, t=t, facing=fac, seed=sd, look=(lookx, 0.2), mouth=mouth, lunge=lunge, rise=rise,
                        bob=0.8 * math.sin(lt * 4.4 + sd) - 2.0 * rc)
        if info and hits:
            u = (t - 37.42) / 0.44
            if 0.0 <= u < 1.0:
                mx, my = info["mouth"]
                draw_bite_fx(ctx, mx + 12, my, u, s=1.25, seed=434, facing=1)
    # --- ĐÔI MẮT LỚN (tự phát sáng, vẽ sau lớp mực)
    op = ease_io(seg(lt, 1.65, 3.25, 0.0, 1.0))
    if lt > 1.6:
        draw_eyes(ctx, 800, 705, size=124, open_=op, look=(-0.42, 0.52), alpha=clamp((lt - 1.6) / 0.3), slant=0.2, t=t, seed=77, glow=1.0, gap=1.02)
        # gợn mực lan nhẹ quanh mắt
        if op > 0.3:
            u = clamp((lt - 2.4) / 1.5)
            PR.pink_light_ring(ctx, 800, 705, 240 + 120 * u, t=t, alpha=0.10 * (1 - u))

# ================================================================ SHOT 15 — Lùi bước, đuốc chập chờn
def s15(ctx, lt, dur, t):
    begin_zoom(ctx, 1.03, 540, 1080)
    WORLD.draw(ctx, (178, 86))
    grade(ctx, "night", 1.0)
    PR.boulder(ctx, 940, 1360, 3.8, seed=47)
    PR.pebble(ctx, 512, 1312, 3.8, seed=58)   # hòn đá vấp chân
    # --- di chuyển lùi
    back1 = ease_io(seg(lt, 0.0, 1.3)); back2 = ease_io(seg(lt, 1.9, 4.2))
    vx0 = 610 - 130 * back1 - 150 * back2
    kick, kenv = bite_kick(t)
    vx = vx0 + 6.0 * kick
    vy = 1288 + 4 * back1
    trip = bump(lt, 1.3, 1.95)
    moving = (lt < 1.3) or (lt > 1.9)
    flick = 0.78 - 0.36 * ease_io(seg(lt, 2.3, 4.1)) + 0.10 * math.sin(lt * 11.3) + 0.06 * math.sin(lt * 23.1)
    lit = clamp(flick, 0.26, 0.95)
    hx, hy = 11.5, -50.0
    if lt < 1.3 or lt > 1.95:
        ph = lt * 8.2
        fx = 4.6 * math.sin(ph); fy = -max(0.0, math.cos(ph)) * 2.6
        bx = 4.6 * math.sin(ph + math.pi); by = -max(0.0, math.cos(ph + math.pi)) * 2.6
        pp = pose(x=vx, y=vy, s=3.85, facing=1, foot_near=(fx + 0.6, fy), foot_far=(bx - 0.6, by),
                  bob=-0.9 * abs(math.sin(ph)) - 0.4 * kenv, lean=-0.09 + 0.05 * kenv,
                  hand_near=(hx + 0.9 * math.sin(ph), hy + 0.8 * abs(math.sin(ph))), hand_far=(-3.6 + 2.4 * math.sin(ph + math.pi), -37.5),
                  head_tilt=0.02, gaze=(0.5, 0.15), cloak=1.3 * math.sin(ph + 0.5), hair=0.4 * math.sin(ph + 0.5))
    else:
        pp = pose(x=vx, y=vy, s=3.85, facing=1, lean=-0.09 - 0.22 * trip + 0.05 * kenv, crouch=8.5 * trip + 1.2 * kenv,
                  foot_near=(3.2 * trip + 1.0, 0), foot_far=(-3.5, -1.5 * trip),
                  hand_near=(hx + 2.0 * trip, hy + 6.0 * trip), hand_far=(-3.6 - 5.5 * trip, -37.5 - 17.0 * trip),
                  head_tilt=-0.10 * trip, gaze=(0.45, 0.25), bob=-1.2 * trip, sh=1.0 - 0.05 * trip)
    anchors = RIG.draw(ctx, pp, expr="scared", item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.85, t, lit=lit, size=0.72 + 0.3 * lit, seed=5, glow_alpha=0.4 + 0.15 * lit)
    hole_r = 300 * (0.72 + 0.35 * lit)
    night_light(ctx, t, tip, holes_r=hole_r, amount=1.0, depth=1500, warm=0.50 + 0.08 * (1 - lit), core=0.12 + 0.06 * lit)
    # --- BÓNG MỰC đuổi theo, cắn lúc Vối lùi & vấp đá (Mất não ≥72%)
    for (dx_, wy, ms, fac, sd, hits, r0, r1) in [
        (205, 1322, 2.00, -1, 361, [38.55, 41.00], 0.0, 0.30),
        (122, 1372, 1.80, -1, 372, [39.72, 42.10], 0.30, 0.85),
    ]:
        rise = ease_out(seg(lt, r0, r1))
        if rise <= 0.01:
            continue
        sx, sy = _zoom_pt(vx0 + dx_, wy, 1.03, 540, 1080)
        lunge, mouth, rc = _lunge_state(t, hits, pre=0.26, post=0.38)
        ctx.save(); ctx.translate(sx, sy + 2); ctx.scale(1.0, 0.24)
        K.blob(ctx, 0, 0, 62 * ms, (0.03, 0.026, 0.04), seed=sd + 9, points=11, amp=7.0, alpha=0.85 * rise)
        ctx.restore()
        info = draw_muc(ctx, sx, sy, s=ms, t=t, facing=fac, seed=sd, look=(0.55 + 0.25 * lunge, 0.25), mouth=mouth, lunge=lunge, rise=rise,
                        bob=1.0 * math.sin(lt * 5.4 + sd) - 2.0 * rc)
        if info:
            for th in hits:
                u = (t - th) / 0.40
                if 0.0 <= u < 1.0:
                    mx, my = info["mouth"]
                    draw_bite_fx(ctx, mx - 12, my, u, s=1.2, seed=sd + int((th % 5) * 10), facing=fac)
    # --- đôi mắt lớn dõi theo
    look_x = clamp(-0.55 + (vx - 610) * 0.0009, -0.7, -0.25)
    op = 0.98 - 0.18 * ease_io(seg(lt, 2.6, 4.2))
    draw_eyes(ctx, 790, 700, size=130, open_=op, look=(look_x, 0.52), alpha=1.0, slant=0.2, t=t, seed=77, glow=1.0, gap=1.02)

# ================================================================ SHOT 16 — Cận cảnh: "…Chỉ cần lửa không tắt."
def s16(ctx, lt, dur, t):
    WORLD.draw(ctx, (200, 90))
    grade(ctx, "night", 1.0)
    # resolve: lt 0..4
    resolve = ease_io(seg(lt, 1.75, 2.6))
    breath = math.sin(lt * 7.2) * (1 - 0.55 * resolve)
    sway_t = seg(lt, 0.0, 1.3)          # nhìn đuốc
    look_dark = ease_io(seg(lt, 1.15, 1.65))
    lit = (0.72 + 0.08 * math.sin(lt * 13) + 0.24 * resolve)
    kick, kenv = bite_kick(t)
    pp = pose(x=362 + 7.0 * kick, y=1838, s=9.4, facing=1,
              bob=0.55 * breath + 0.45 - 0.6 * kenv, sh=1.0 + 0.014 * breath,
              lean=0.03 - 0.05 * resolve + 0.05 * kenv, crouch=5.5 * (1 - resolve) + 0.4 * breath + 1.6 * kenv,
              hand_near=(23.0 + 0.5 * resolve, -30.0 - 2.0 * resolve + 0.35 * breath),
              hand_far=(-3.6, -37.0),
              head_tilt=0.11 * (1 - look_dark) - 0.05 * look_dark,
              gaze=(0.75 * (1 - look_dark) + 0.2 * look_dark, 0.42 * (1 - look_dark) - 0.24 * look_dark),
              cloak=0.0)
    eff = stat_effects(t)
    if lt < 0.50 and eff["doi"]:
        expr = "tired"          # đói tới giới hạn: mệt
    elif lt < 1.75:
        expr = "scared"
    elif lt < 2.35:
        expr = "determined"
    else:
        expr = "hopeful"
    if 1.25 < lt < 1.45:
        pp["blink"] = 0.9
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 9.4, t, lit=lit, size=1.0 + 0.1 * resolve, seed=5, glow_alpha=0.55 + 0.1 * resolve)
    holes = [(tip[0], tip[1] - 8, 640)]
    ctx.push_group()
    PR.draw_ink_layer(ctx, 1.0, t=t, seed=3, depth=1600, holes=holes)
    ctx.pop_group_to_source(); ctx.paint()
    PR.firelight(ctx, tip[0], tip[1] - 10, 700 + 40 * resolve, t=t, dark=0.0, warm=0.55 + 0.06 * resolve)
    K.glow(ctx, tip[0], tip[1] - 8, 340, "fire", 0.15, additive=True)
    # hạt sáng bay lên quanh lửa
    for k in range(7):
        u = (t * 0.5 + k / 7.0) % 1.0
        ex = tip[0] + math.sin(u * 7 + k * 1.9 + t * 2) * (26 + 60 * u) * 0.9
        ey = tip[1] - 40 - u * 360
        K.blob(ctx, ex, ey, (5.5 - 4.2 * u) * (0.8 + 0.3 * math.sin(t * 9 + k)), "fire_lt", seed=120 + k, points=6, amp=0.5, alpha=(1 - u) * 0.85)
    # --- BÓNG MỰC lao vào cắn tay cầm đuốc (43.52s) rồi bị sức nóng ép lùi, tan vào mực
    lunge, mouth, rc = _lunge_state(t, [43.52])
    bm_dis = ease_io(seg(lt, 0.92, 1.62))
    if bm_dis < 0.995:
        bx = 806 + 26 * ease_out(seg(lt, 0.80, 1.4))
        info = draw_muc(ctx, bx, 1528, s=2.55, t=t, facing=-1, seed=381, look=(0.55 + 0.25 * lunge, 0.3), mouth=mouth, lunge=lunge, rise=1.0,
                        dissolve=bm_dis, bob=1.0 * math.sin(lt * 4.8 + 2) - 3.0 * rc)
        if info:
            u = (t - 43.52) / 0.46
            if 0.0 <= u < 1.0:
                mx, my = info["mouth"]
                draw_bite_fx(ctx, mx - 14, my, u, s=1.5, seed=484, facing=-1)
    vignette(ctx, 0.35, col=(0.0, 0.0, 0.0))

# ================================================================ SHOT 17 — Bước tới, mắt lớn khép lại
def s17(ctx, lt, dur, t):
    begin_zoom(ctx, 1.02, 540, 1080)
    WORLD.draw(ctx, (190, 88))
    grade(ctx, "night", 1.0)
    PR.boulder(ctx, 920, 1340, 3.8, seed=47)
    PR.bush(ctx, 130, 1420, 3.5, seed=37, sway=0.3 * math.sin(t * 1.6))
    raise_ = ease_out(seg(lt, 0.0, 0.5))
    step = ease_io(seg(lt, 0.55, 1.35))
    ph = (lt - 0.55) * 9.0 if 0.55 < lt < 1.35 else None
    vx = 470 + 78 * step
    if ph is not None:
        fx = 5.2 * math.sin(ph); fy = -max(0.0, math.cos(ph)) * 3.0
        bx = 5.2 * math.sin(ph + math.pi); by = -max(0.0, math.cos(ph + math.pi)) * 3.0
        pp = pose(x=vx, y=1275, s=3.8, facing=1, foot_near=(fx + 0.6, fy), foot_far=(bx - 0.6, by), bob=-1.0 * abs(math.sin(ph)),
                  lean=0.08, hand_near=(9.0, -70.0 + 1.2 * abs(math.sin(ph))), hand_far=(-3.5 + 2.2 * math.sin(ph + math.pi), -37.5),
                  head_tilt=-0.04, gaze=(0.55, -0.25), cloak=-1.0 * math.sin(ph + 0.5))
    else:
        surp = bump(lt, 2.3, 3.05)
        pp = pose(x=vx, y=1275, s=3.8, facing=1, bob=0.5 * math.sin(t * 2.4), lean=0.02,
                  hand_near=(9.0 + 0.8 * bump(lt, 0.0, 0.55), -70.0 - 2.0 * raise_ + 3.0 * (1 - raise_)),
                  hand_far=(-3.6, -37.0 - 2.0 * surp),
                  head_tilt=-0.05 * surp, gaze=(0.55, -0.25 - 0.15 * surp))
    expr = pick([(0.0, "determined"), (2.25, "surprised"), (3.0, "hopeful")], lt)
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.8, t, lit=0.97, size=1.02, seed=5, glow_alpha=0.62)
    night_light(ctx, t, tip, holes_r=470, amount=1.0, depth=1500, warm=0.58, core=0.16)
    # --- ĐÓI tới giới hạn: bụng cồn cào đúng lúc "phải kiếm gì đó ăn"
    eff = stat_effects(t)
    growl = (seg(lt, 2.30, 2.55) * (1 - seg(lt, 3.42, 3.72))) if eff["doi"] else 0.0
    if growl > 0.02:
        draw_growl(ctx, 590, 1170, u=growl, flip=1, t=t, seed=63, scale=1.0)
        draw_growl_text(ctx, 668, 1132, alpha=clamp(growl * 1.2), scale=1.05)
    # đôi mắt lớn chớp chậm rồi khép, chìm vào mực
    op = 0.97
    if lt > 1.45:
        op = 0.97 * (1 - ease_io(seg(lt, 1.5, 2.55)))
    fade = 1 - ease_io(seg(lt, 2.65, 3.55, 0.0, 0.92))
    if fade > 0.02:
        draw_eyes(ctx, 815, 660, size=132, open_=op, look=(-0.5, 0.52), alpha=fade, slant=0.2, t=t, seed=77, glow=1.0, gap=1.02)

# ================================================================ SHOT 18 — Kéo lùi + thẻ NGÀY 2 (đói mệt → phải tìm thức ăn)
def s18(ctx, lt, dur, t):
    # nền mực tối phủ kín trước (để lấp vùng ngoài world khi zoom nhỏ)
    ctx.set_source_rgb(*INKC); ctx.paint()
    z = 0.62 - 0.035 * ease_io(seg(lt, 0.0, 3.0))
    begin_zoom(ctx, z, 540, 1190)
    WORLD.draw(ctx, (160, 84))
    grade(ctx, "night", 1.0)
    PR.boulder(ctx, 880, 1320, 3.6, seed=47)
    PR.dry_grass(ctx, 260, 1290, 3.6, seed=9, t=t)
    eff = stat_effects(t)
    # đói mệt (lt 0..1.2) → gượng dậy, nâng đuốc, nhìn quanh tìm thức ăn
    up = ease_io(seg(lt, 1.15, 1.80)) if eff["doi"] else 1.0
    tire = 1.0 - up
    growl = (seg(lt, 0.22, 0.42) * (1 - seg(lt, 1.18, 1.45))) if eff["doi"] else 0.0
    lookL = bump(lt, 1.62, 2.18); lookR = bump(lt, 2.18, 2.78)
    pp = pose(x=545 + 6.0 * lookR, y=1190, s=3.8, facing=1,
              bob=0.5 * math.sin(t * 2.4) - 0.8 * tire + 0.3 * math.sin(lt * 3.1) * tire,
              lean=0.01 + 0.12 * tire,
              crouch=3.8 * tire,
              hand_near=(9.5 - 0.5 * tire, -68.0 + 7.5 * tire - 0.8 * lookR),
              hand_far=(-3.6 + 0.8 * tire, -37.0 + 3.0 * tire),
              head_tilt=-0.03 + 0.14 * tire - 0.16 * lookL + 0.17 * lookR,
              gaze=(0.5 * up + 0.15 * tire - 0.75 * lookL + 0.70 * lookR, -0.15 * up + 0.42 * tire))
    if lt < 1.3 and eff["doi"]:
        expr = "tired"
    elif lt < 2.05:
        expr = "determined"
    else:
        expr = "hopeful"
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    # bụng đói cồn cào + "ọc ọc…" (trong hệ toạ độ world, tự thu theo zoom)
    if growl > 0.02:
        gy = 1190 + (-27.0 + 3.8 * tire) * 3.8
        draw_growl(ctx, 592, gy, u=growl, flip=1, t=t, seed=67, scale=1.15)
        draw_growl_text(ctx, 690, gy - 42, alpha=clamp(growl * 1.25), scale=1.28)
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.8 * z, t, lit=0.98, size=1.05, seed=5, glow_alpha=0.62)
    night_light(ctx, t, tip, holes_r=222 - 10 * seg(lt, 0, 3), amount=1.0, depth=1600, warm=0.55, core=0.16, warm_r=222)
    # thẻ chữ mực
    ca = ease_out(seg(lt, 0.10, 0.65))
    if ca > 0.01:
        HUD.draw_next_card(ctx, ca, day=2, title="MIẾNG ĂN ĐẦU TIÊN", scale=0.90 + 0.10 * ease_out(seg(lt, 0.10, 0.8)), cy=470)
    vignette(ctx, 0.45, col=(0.0, 0.0, 0.0))

# ================================================================ SHOT 19 — GIỌT MỰC TRẮNG -> ĐEN
def s19(ctx, lt, dur, t):
    ctx.set_source_rgb(0.0, 0.0, 0.0); ctx.paint()
    t_hit = 0.56
    if lt < t_hit:
        u = seg(lt, 0.03, t_hit)
        y = -90 + (1340 + 90) * (u ** 2.2)
        x = 540
        # đuôi giọt
        trail = [(x, y - 120 - 260 * u), (x + 16, y - 40), (x - 16, y - 40)]
        ctx.set_source_rgba(0.96, 0.94, 0.88, 0.35 + 0.5 * u)
        ctx.new_path(); K.poly_path(ctx, trail); ctx.fill()
        drop = [(x, y - 46), (x + 24, y - 6), (x + 20, y + 20), (x, y + 32), (x - 20, y + 20), (x - 24, y - 6)]
        K.fill_shape(ctx, drop, "paper_lt", seed=31, amp=2.5)
        K.glow(ctx, x, y, 110, "paper_lt", 0.25, additive=True)
    else:
        v = lt - t_hit
        # vệt bắn khi chạm
        K.blob(ctx, 540, 1348, 16 * clamp(1 - v / 0.25), "paper_lt", seed=33, points=9, amp=2, alpha=clamp(1 - v / 0.3))
        for k in range(9):
            a = -math.pi / 2 + (k - 4) * 0.33 + 0.15
            sp = 160 + 90 * (k % 3)
            px = 540 + math.cos(a) * sp * v * 1.5
            py = 1348 + math.sin(a) * sp * v * 1.5 + 520 * v * v
            r = max(0.0, (9 - (k % 3) * 2.2) * (1 - v / 0.62))
            K.blob(ctx, px, py, r, "paper_lt", seed=40 + k, points=7, amp=1.0, alpha=clamp((1 - v / 0.62) * 1.4) if r > 0.3 else 0)
        # gợn sóng mực trắng (2 vòng elip)
        for i in range(2):
            u = clamp((v - i * 0.12) / 0.95)
            if 0 < u < 1:
                rx = 40 + 300 * ease_out(u); ry = rx * 0.24
                ctx.save(); ctx.translate(540, 1352); ctx.scale(1, ry / rx)
                ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU)
                ctx.set_source_rgba(0.95, 0.92, 0.85, 0.85 * (1 - u) ** 1.2 * (1 - seg(lt, 1.02, 1.22))); ctx.set_line_width(max(2.0, 12 * (1 - u))); ctx.stroke()
                ctx.restore()
    _eye_ripple(ctx, lt)

SHOTS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19]

def shot_at(t):
    for i in range(len(SHOTS)):
        if BOUNDS[i] <= t < BOUNDS[i + 1] or (i == len(SHOTS) - 1 and t >= BOUNDS[i]):
            return i, t - BOUNDS[i], BOUNDS[i + 1] - BOUNDS[i]
    return 0, 0.0, 2.0

# ================================================================ PHỤ ĐỀ (v2.1 — 21 dòng "chữ nói" nhịp liên tục, bám sát hình)
# Cửa sổ [t0,t1] = thời gian phụ đề hiển thị; audio được khớp vào đúng cửa sổ này
# (cắt khoảng lặng thừa của edge-tts, câu quá dài thì tăng rate tối đa +16%).
LINES = [
    (0.10, 2.10, "Vối bị kéo vào Xứ Mực…"),
    (2.20, 4.68, "Nơi có một luật: đừng để trời tối."),
    (4.75, 7.58, "Tỉnh dậy giữa đồng cỏ, tay áo đã có sẵn một chữ…"),
    (7.65, 8.25, "Vối…?"),
    (8.65, 11.05, "Tìm đủ thứ để nhóm lửa."),
    (11.15, 12.15, "Hai cành khô."),
    (12.22, 13.48, "Á! Thỏ Mực!"),
    (13.55, 15.12, "Rồi Vối thấy đá lửa."),
    (15.25, 17.45, "Cỏ khô, cành khô thành bó đuốc."),
    (18.05, 19.35, "Vối quẹt đá lửa."),
    (19.40, 20.30, "Cháy rồi!"),
    (20.75, 23.00, "Nhưng chạng vắng chỉ kéo dài ba nhịp."),
    (24.08, 26.75, "Đêm xuống, mực sống tràn vào từ bốn phía."),
    (26.83, 27.65, "Tối rồi…!"),
    (27.75, 30.25, "Rồi từ trong mực, Bóng Đói trồi lên."),
    (30.32, 31.80, "Bóng Mực lao tới cắn."),
    (31.86, 32.65, "Tránh ra!"),
    (36.75, 38.30, "Bóng Mực bâu lấy chân."),
    (38.85, 40.35, "Lửa ơi, đừng tắt…!"),
    (43.65, 45.15, "Chỉ cần lửa không tắt."),
    (47.65, 50.20, "Ngày mai… phải kiếm gì để ăn."),
]
# ================================================================ HUD STATE
EXPR_HUD = [
    (4.45, "neutral"), (6.3, "deadpan"), (8.0, "happy"), (11.65, "happy"), (12.1, "surprised"), (12.9, "happy"),
    (14.0, "excited"), (15.0, "hopeful"), (16.55, "excited"), (18.2, "happy"), (18.9, "smug"), (20.55, "worried"),
    (24.1, "scared"), (25.4, "worried"), (27.0, "worried"), (27.9, "scared"), (31.1, "determined"), (31.95, "scared"),
    (33.0, "happy"), (34.1, "happy"), (35.8, "surprised"), (38.0, "scared"), (43.0, "scared"), (43.5, "scared"),
    (45.3, "hopeful"), (47.2, "hopeful"), (47.9, "determined"), (49.6, "hopeful"),
]

def prog_at(t):
    table = [(4.45, 0.04), (8.0, 0.12), (15.0, 0.24), (20.5, 0.34), (24.0, 0.70), (27.0, 0.80), (34.0, 0.90), (43.0, 0.965), (51.0, 1.0)]
    return pick(table, t)

def phase_at(t):
    if t < 21.55:
        return "day"
    if t < 24.72:
        return "dusk"
    return "night"

def mission_at(t):
    if t < 5.15 or t > 17.95:
        return None
    g = 0 if t < 9.25 else 1 if t < 10.6 else 2
    tw = 0 if t < 11.72 else 1 if t < 12.0 else 2
    fl = 0 if t < 13.94 else 1
    return {"items": [("Cỏ Khô", g, 2), ("Cành Khô", tw, 2), ("Đá Lửa", fl, 1)]}

# ---- 4 chỉ số kiểu DST: Đói · Mất não · Máu (3 chỉ số sinh tồn) + Bị ướt (môi trường) — KHÔNG có Khát
# Đói / Mất não / Bị ướt: 0→1, cao = xấu, ≥72% là tới giới hạn.
# Máu: còn bao nhiêu % (1 = đầy), thấp = xấu, ≤35% là NGUY HIỂM.
# Máu tụt vì (kiểu DST: đói, ảo giác / bóng tối, lạnh):
#   • LẠNH    — Bị ướt ≥72%: mực lạnh ngấm vào người, rút máu.
#   • Đói     — Đói ≥72%: đói lâu rút cạn sức.
#   • ẢO GIÁC — Mất não ≥72%: Bóng Mực hiện ra cắn, rút máu.
STAT_KEYS = [("Đói", "doi"), ("Mất não", "nao"), ("Máu", "mau"), ("Bị ướt", "uot")]
STAT_TABLE = [
    # (t, (đói, mất não, bị ướt))
    (4.45, (0.34, 0.12, 0.84)),   # Vối tỉnh dậy, ướt đẫm
    (8.0,  (0.42, 0.10, 0.60)),
    (12.0, (0.50, 0.12, 0.44)),
    (15.0, (0.56, 0.14, 0.32)),
    (20.5, (0.62, 0.18, 0.20)),
    (24.0, (0.68, 0.46, 0.12)),
    (27.0, (0.72, 0.76, 0.08)),
    (31.0, (0.74, 0.90, 0.07)),
    (34.0, (0.76, 0.58, 0.06)),
    (38.0, (0.79, 0.86, 0.05)),
    (43.0, (0.81, 0.92, 0.04)),
    (46.4, (0.83, 0.54, 0.04)),
    (51.0, (0.87, 0.36, 0.03)),
]
# % Máu mất mỗi giây khi chỉ số tương ứng đang ở mức giới hạn (rỉ máu liên tục)
STAT_RATES = {"uot": 5.8, "doi": 0.78}
HP_T0, HP_T1, HP_DT = 4.45, 54.0, 0.01

def core_at(t):
    """Nội suy (đói, mất não, bị ướt) theo STAT_TABLE."""
    if t <= STAT_TABLE[0][0]:
        return STAT_TABLE[0][1]
    if t >= STAT_TABLE[-1][0]:
        return STAT_TABLE[-1][1]
    for k in range(len(STAT_TABLE) - 1):
        t0, v0 = STAT_TABLE[k]; t1, v1 = STAT_TABLE[k + 1]
        if t0 <= t <= t1:
            f = ease_io((t - t0) / (t1 - t0))
            return tuple(v0[i] + (v1[i] - v0[i]) * f for i in range(3))
    return STAT_TABLE[-1][1]

def _build_hp_curve():
    """Mô phỏng Máu theo thời gian (kiểu DST: mọi thứ đều trừ vào Máu):
       • LẠNH (Bị ướt ≥72%)      — rỉ máu đều 5.8%/giây
       • Đói  (Đói ≥72%)         — rỉ máu đều 0.78%/giây
       • Bóng Mực cắn (Mất não ≥72%) — mỗi nhịp trừ thẳng BITE_DMG%."""
    n = int(round((HP_T1 - HP_T0) / HP_DT)) + 1
    arr = [1.0] * n
    dmg = 0.0
    lim = HUD.STAT_LIMIT
    for i in range(1, n):
        t_lo = HP_T0 + (i - 1) * HP_DT
        tm = t_lo + 0.5 * HP_DT
        doi, nao, uot = core_at(tm)
        if uot >= lim:
            dmg += STAT_RATES["uot"] / 100.0 * HP_DT
        if doi >= lim:
            dmg += STAT_RATES["doi"] / 100.0 * HP_DT
        for th in BITE_TIMES:
            if t_lo < th <= t_lo + HP_DT:
                dmg += BITE_DMG / 100.0
        arr[i] = max(0.0, 1.0 - dmg)
    return arr

_HP_CURVE = _build_hp_curve()

def hp_at(t):
    if t <= HP_T0:
        return 1.0
    x = (min(t, HP_T1) - HP_T0) / HP_DT
    i = int(x)
    if i >= len(_HP_CURVE) - 1:
        return _HP_CURVE[-1]
    f = x - i
    return _HP_CURVE[i] * (1.0 - f) + _HP_CURVE[i + 1] * f

def stats_at(t):
    doi, nao, uot = core_at(t)
    vals = {"doi": doi, "nao": nao, "mau": hp_at(t), "uot": uot}
    return [(label, vals[key], key) for (label, key) in STAT_KEYS]

def mau_pulse(t):
    """Nhịp loé đỏ của vòng Máu: 1 ngay khi Bóng Mực cắn → tắt dần ~0.55s; gợn nhẹ khi LẠNH rỉ máu."""
    p = 0.0
    for th in BITE_TIMES:
        dt = t - th
        if 0.0 <= dt < 0.55:
            p = max(p, (1.0 - dt / 0.55) ** 1.6)
    if 4.45 <= t <= 6.4:
        d = dict((k, v) for (_, v, k) in stats_at(t))
        if d["uot"] >= HUD.STAT_LIMIT:
            p = max(p, 0.34 + 0.14 * math.sin(t * 11.0))
    return clamp(p)

def hp_delta_recent(t, span=0.35):
    """Máu đã mất trong `span` giây qua (%, xấp xỉ) — dùng để loé đỏ khi rỉ máu vì lạnh/đói."""
    return max(0.0, (hp_at(max(HP_T0, t - span)) - hp_at(t)) * 100.0)

def draw_overlays(ctx, t):
    # --- phụ đề
    for (t0, t1, text) in LINES:
        if t0 <= t <= t1:
            a = clamp((t - t0) / 0.14) * clamp((t1 - t) / 0.16)
            if t < 2.2:
                HUD.draw_subtitle(ctx, text, alpha=a, y=1640, size=44)
            elif t > 43 and t < 47:
                HUD.draw_subtitle(ctx, text, alpha=a, y=1690, size=52, color="paper_lt", outline_col="ink")
            else:
                HUD.draw_subtitle(ctx, text, alpha=a, y=1690, size=46)
    # --- HUD kể chuyện (khung NGÀY + chỉ số sinh tồn + nhiệm vụ + banner)
    if 4.45 <= t <= 54.0:
        day = 1
        phase = phase_at(t)
        prog = prog_at(t)
        expr = pick(EXPR_HUD, t)
        slide_top = 1 - ease_out(seg(t, 4.55, 5.15))
        slide_bot = 1 - ease_out(seg(t, 4.72, 5.35))
        alpha = 1.0
        if t > 51.0:
            slide_top = ease_io(seg(t, 51.0, 51.45))
            slide_bot = ease_io(seg(t, 51.0, 51.45))
            alpha = 1 - seg(t, 51.15, 51.5)
        HUD.draw_top_bar(ctx, RIG, day=day, phase=phase, prog=prog, expr=expr, t=t, alpha=alpha, slide=slide_top,
                         mission=mission_at(t), stats=stats_at(t), mau_pulse=mau_pulse(t))
        HUD.draw_bottom_banner(ctx, title="LỄ HỘI ĐÈN MỰC", sub="CÒN 6 NGÀY", t=t, alpha=alpha, slide=slide_bot)
        # vòng "tick" quanh đồng hồ ở shot 10
        for tk in (21.3, 22.0, 22.7):
            if tk <= t < tk + 0.35:
                u = (t - tk) / 0.35
                ctx.save(); ctx.new_path(); ctx.arc(912, 86, 46 + 30 * ease_out(u), 0, TAU)
                ctx.set_source_rgba(*K.col("fire", 0.85 * (1 - u))); ctx.set_line_width(6 * (1 - u) + 1.5); ctx.stroke()
                ctx.restore()
        # thanh độ bền đuốc (shot 15)
        if 38.8 <= t <= 43.0:
            a = seg(t, 38.8, 39.15) * (1 - seg(t, 42.7, 43.0))
            fr = 0.62 - 0.31 * ease_io(seg(t, 38.8, 42.6))      # 62% → 31% (điểm đã chốt)
            fr -= 0.022 * abs(math.sin(t * 27)) * seg(t, 39.4, 42.0) * (1 - seg(t, 42.0, 42.6))
            HUD.draw_durbar(ctx, 238, 1440, frac=fr, alpha=a)
        # biển tên Bó Đuốc (shot 9)
        if 18.55 <= t <= 20.45:
            ta = seg(t, 18.55, 18.8) * (1 - seg(t, 20.1, 20.4))
            HUD.draw_toast(ctx, "Bó Đuốc", alpha=ta, y=336, slide=ease_out(seg(t, 18.55, 18.85)), icon="flame", t=t)
    # --- chữ nhấp nháy shot 11 "3 nhịp" đã nằm trong top bar

def render(ctx, t, overlays=True):
    i, lt, dur = shot_at(t)
    ctx.save()
    SHOTS[i](ctx, lt, dur, t)
    ctx.restore()
    pa = PAPER_ALPHA[i]
    if pa > 0:
        K.apply_paper(ctx, pa)
    if overlays:
        # viền đỏ khi Máu bị rút + sắc lạnh khi LẠNH (dưới HUD & phụ đề)
        draw_hit_fx(ctx, t)
        # vignette nhẹ cho khung ngày
        if 4.5 <= t < 20.5:
            vignette(ctx, 0.14, col=(0.20, 0.14, 0.08))
        draw_overlays(ctx, t)

def render_frame_png(path, t):
    surf, ctx = K.new_frame("paper")
    render(ctx, t)
    K.save_png(surf, path)

if __name__ == "__main__":
    import time
    out = os.path.join(ROOT, "06-shotlist", "frames")
    os.makedirs(out, exist_ok=True)
    # thời điểm đại diện mỗi shot
    times = [1.35, 4.05, 7.3, 9.32, 10.72, 13.08, 14.35, 16.45, 19.3, 23.4, 26.4, 30.3, 31.8, 37.3, 41.9, 46.2, 50.2, 53.0, 54.66]
    t0 = time.time()
    for i, tt in enumerate(times):
        t1 = time.time()
        render_frame_png(os.path.join(out, f"shot_{i+1:02d}.png"), tt)
        print(f"shot {i+1:02d} t={tt:5.2f}  {time.time()-t1:5.2f}s")
    print("total", round(time.time() - t0, 1), "s")

# -*- coding: utf-8 -*-
"""SCENE EP02 — XỨ MỰC Tập 02 "Ngày 2–3: Bầy Ếch Trộm Đồ & Máy Khoa Học" (13 shot, 126.02s).
Nâng cấp chuẩn đồ hoạ Tập 01 (scene_v3.py):
- Bố cục nhiều lớp: trời/mây/chim → rừng xa → props trung cảnh → cỏ nền → nhân vật → công cụ + bàn tay nắm cán → VFX → cỏ tiền cảnh → overlay.
- Rìu Đá / Cuốc Chim / Xiên ếch cầm CHẶT trong tay Vối: cán đi qua lòng bàn tay, các ngón tay (skin + ink) đè lên cán, xoay theo cổ tay.
- Ba Lô Cỏ chỉ xuất hiện từ S11 (đúng mạch truyện), luôn vẽ TRƯỚC RIG.draw để nằm sau lưng, có quai chéo trước ngực.
- Timing khớp LINES (S04 gãy rìu khi cây đổ; S08 lật sách công thức → TÁCH! bùng lửa → XÈO! → ăn no; S09 nhổ nhân sâm rồi nó chạy; S10 sáng ngày 3 tìm đá vàng → chế cuốc → KENG!; S11 dựng máy → công thức → may ba lô; S12 đêm 3 + sách cảnh báo; S13 stinger 3.83s khép trọn vẹn).
- Giữ nguyên: TOTAL/NFRAMES/BOUNDS/LINES, phụ đề 3–5 chữ, HUD Đói dir="down" <30% đỏ (24%→18%→75%), Mission, Toast, Durbar, Card NGÀY 4 — NỒI CƠM ĐẦU TIÊN, CTA cuối.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for sub in ("03-nhan-vat", "04-props", "05-bo-canh"):
    p = os.path.join(ROOT, sub)
    if p not in sys.path:
        sys.path.insert(0, p)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import cairo
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, blob, glow, PAL
import bo_canh as BC
import voi as VOI
from voi import Voi, pose
import hud as HUD
import props as PR
import props_v3 as PV3
import props_ep02 as P2
import scene_v3 as V3
import timeline_ep02 as TL

W, H = 1080, 1920
TAU = math.tau
BOUNDS = list(TL.BOUNDS)
TOTAL = TL.TOTAL
NFRAMES = TL.NFRAMES
SHOT_NAMES = list(TL.SHOT_NAMES)
SHOT_DAYS = list(getattr(TL, "SHOT_DAYS", [2] * len(SHOT_NAMES)))
SHOT_PHASES = list(getattr(TL, "SHOT_PHASES", ["day"] * len(SHOT_NAMES)))
S_IDX = {n: i for i, n in enumerate(SHOT_NAMES)}
LINES = list(TL.LINES)

def _B(name):
    return BOUNDS[S_IDX[name]]

WORLD = V3.WORLD
RIG = V3.RIG
clamp = V3.clamp
seg = V3.seg
ease_out = V3.ease_out
ease_io = V3.ease_io
ease_in = V3.ease_in
bump = V3.bump
pick = V3.pick
begin_zoom = V3.begin_zoom
end_zoom = V3.end_zoom
vignette = V3.vignette
walk_pose = V3.walk_pose
draw_flame = V3.draw_flame
night_light = V3.night_light
ink_puddle = V3.ink_puddle
draw_growl = V3.draw_growl
draw_growl_text = V3.draw_growl_text
_lunge_state = V3._lunge_state
draw_eyes = V3.draw_eyes
draw_muc = V3.draw_muc
draw_bite_fx = V3.draw_bite_fx
bite_kick = V3.bite_kick
_text_wipe = V3._text_wipe
_sparks = V3._sparks
GRADE = V3.V2.grade

PAPER_ALPHA = [
    0.44, 0.42, 0.42, 0.00, 0.42, 0.00, 0.42, 0.42,
    0.00, 0.42, 0.00, 0.42, 0.42, 0.00, 0.42, 0.42,
    0.42, 0.42, 0.40, 0.42, 0.00, 0.00, 0.00,
]

# ---- mốc hành động dùng chung cho shot + overlay
S04_CHOPS = [1.15, 1.95, 2.75, 3.55]
S04_FALL0, S04_FALL1 = 3.68, 4.62
S04_BREAK = 4.22
S04_REBUILD = 9.30
S04_REPAIRED = 11.55
S06_BITES = [2.18, 3.68, 5.18]
S08_IGNITE = 8.62
S08_EAT = 14.48
S10_CRAFT = 3.32
S10_HITS = [4.05, 5.05, 6.05, 7.05]
S10_CRACK = 7.65
S11_BAG_GROUND = 18.9
S11_WEAR = 19.5
S13_HIT = 0.32
S13_EYE = 0.44
S13_SMILE0, S13_SMILE1 = 0.66, 1.40
S13_CLOSE0, S13_CLOSE1 = 2.74, 3.04
S13_FADE0, S13_FADE1 = 3.12, 3.58

# ================================================================ HELPERS CHUNG
def _lerp(a, b, u):
    return a + (b - a) * u

def _sun(ctx, x, y, r, a=0.28, col="fire_lt"):
    K.glow(ctx, x, y, r, col, a, additive=True)
    K.glow(ctx, x, y, r * 0.34, "paper_lt", a * 0.85, additive=True)

def _clouds(ctx, t, y0=260, alpha=0.28, seed=9, speed=7.0, n=4):
    for k in range(n):
        bx = (k * 331 + t * speed * (0.45 + 0.16 * k) + 210 + seed * 17) % 1480 - 200
        by = y0 + 64 * math.sin(k * 2.1 + seed * 0.3) + 9 * math.sin(t * 0.35 + k)
        for j, (dx, dy, rr, sx, sy) in enumerate([(-72, 8, 34, 1.55, 0.78), (0, -8, 46, 1.65, 0.88), (72, 6, 32, 1.45, 0.72), (122, 12, 22, 1.3, 0.68)]):
            K.blob(ctx, bx + dx, by + dy, rr, "paper_lt", seed=seed + k * 11 + j, points=11,
                   amp=rr * 0.24, alpha=alpha * (0.82 + 0.18 * (j % 2)), sx=sx, sy=sy)

def _birds(ctx, t, y=420, n=4, alpha=0.42, seed=0):
    span = 1480.0
    for k in range(n):
        bx = (k * (span / max(1, n)) + t * 21.0 * (0.65 + 0.16 * k) + seed * 97) % span - 170
        by = y + k * 34 + 16 * math.sin(t * 0.8 + k * 1.3)
        fl = 9.0 + 5.0 * math.sin(t * 6.2 + k * 1.7)
        K.brush(ctx, [(bx - 15, by - fl * 0.45), (bx - 6, by - 2), (bx, by + 1)], 2.4, "ink_fade",
                seed=seed + k * 2, amp=0.4, alpha=alpha, taper_start=0.3, taper_end=0.7, pass2=False, spacing=4)
        K.brush(ctx, [(bx + 15, by - fl * 0.45), (bx + 6, by - 2), (bx, by + 1)], 2.4, "ink_fade",
                seed=seed + k * 2 + 1, amp=0.4, alpha=alpha, taper_start=0.3, taper_end=0.7, pass2=False, spacing=4)

def _far_pines(ctx, t, y=1000, tone=0.48, specs=None, seed=300):
    """Hàng thông xa làm hậu cảnh mềm (trước khi vẽ đồng cỏ)."""
    if specs is None:
        specs = [(-14, 2.0, 11), (150, 1.55, 12), (318, 1.85, 13), (972, 1.75, 14), (1112, 2.05, 15)]
    for (px, sc, sd) in specs:
        sw = math.sin(t * 1.15 + sd * 0.7) * 0.28
        PR.pinetree(ctx, px, y + 10 * math.sin(sd * 1.3), sc, seed=seed + sd, sway=sw, tone=tone)

def _grass_back(ctx, t, y_base=1330, tone=1, seed=84, density=7, h=0.9, alpha=0.95):
    PV3.grass_field(ctx, y_base=y_base, t=t, density=density, h=h, alpha=alpha, seed=seed, x0=14, x1=1066, tone=tone)

def _front_grass(ctx, t, y_base=1505, h=1.14, seed=88, tone=2, density=8, alpha=1.0, tufts=True):
    PV3.grass_field(ctx, y_base=y_base, t=t, density=density, h=h, alpha=alpha, seed=seed, x0=0, x1=1080, tone=tone)
    if tufts:
        for (gx, sgn, sd) in [(96, 1, seed + 11), (322, -1, seed + 12), (742, 1, seed + 13), (988, -1, seed + 14)]:
            PV3.tall_grass(ctx, gx, y_base + 16, h=h * 1.06, seed=sd, t=t, n=6, alpha=alpha, tone=tone, lean=sgn * 0.22)

def _fg_branch(ctx, t, side=-1, y=520, seed=71, alpha=0.9):
    """Cành lá tiền cảnh từ mép khung (tạo chiều sâu như Tập 01)."""
    ctx.save()
    ctx.translate(0 if side < 0 else W, y)
    ctx.scale(-side if side < 0 else side, 1.0)
    # side=-1: vẽ từ mép trái toả sang phải; side=1: lật từ mép phải sang trái
    sw = math.sin(t * 1.4 + seed) * 6.0
    K.brush(ctx, [(-20, 10), (60, 6), (150, 26 + sw * 0.4), (232, 18 + sw)], 11.0, "ink", seed=seed, amp=2.2,
            alpha=0.92 * alpha, taper_start=0.9, taper_end=0.25, pass2=False, spacing=9)
    K.brush(ctx, [(-20, 8), (60, 4), (146, 22 + sw * 0.4)], 7.5, K.mix("umber_dk", "ink", 0.35), seed=seed + 1, amp=1.8,
            alpha=alpha, taper_start=0.9, taper_end=0.4, pass2=False, spacing=9)
    for i, (lx, ly, ang, ll) in enumerate([(46, -8, -1.15, 62), (96, -26, -0.75, 74), (150, -6, -1.25, 58), (196, 6, -0.25, 66), (128, 24, 0.55, 54), (64, 22, 0.42, 50)]):
        ctx.save(); ctx.translate(lx, ly + sw * (0.25 + 0.1 * i)); ctx.rotate(ang + 0.06 * math.sin(t * 2.0 + i + seed))
        leaf = [(0, 0), (ll * 0.32, -ll * 0.20), (ll * 0.72, -ll * 0.13), (ll, 0), (ll * 0.68, ll * 0.14), (ll * 0.30, ll * 0.20)]
        shape(ctx, leaf, K.mix("sage_dk", "ink", 0.30), "ink", 2.6, seed=seed + 20 + i, amp=1.2, alpha=alpha, smooth=True)
        K.brush(ctx, [(ll * 0.08, 0), (ll * 0.5, -ll * 0.03), (ll * 0.9, 0)], 2.0, "ink", seed=seed + 30 + i, amp=0.6,
                alpha=0.65 * alpha, taper_start=0.5, taper_end=0.25, pass2=False, spacing=6)
        ctx.restore()
    ctx.restore()

def _dust(ctx, x, y, u, n=6, spread=120, up=54, size=15, seed=400, color="paper_sh", alpha=0.55):
    if not (0.0 <= u < 1.0):
        return
    for k in range(n):
        a = math.pi * (0.08 + 0.84 * k / max(1, n - 1))
        dx = math.cos(a) * spread * ease_out(u) * (1 if k % 2 else -1)
        dy = -math.sin(a) * up * ease_out(u) - 12 * u
        r = size * (1.0 - 0.55 * u) * (0.7 + 0.3 * (k % 3))
        K.blob(ctx, x + dx, y + dy, max(0.6, r), color, seed=seed + k, points=8, amp=max(0.4, r * 0.22),
               alpha=alpha * ((1 - u) ** 1.15), sx=1.25, sy=0.82)

def _debris(ctx, x, y, u, n=7, seed=500, spread=150, up=100, gravity=70, cols=("sage", "sage_dk", "umber_lt"), len_s=26.0, alpha=0.95):
    """Lá kim / dăm gỗ văng tung theo quỹ đạo parabol."""
    if not (0.0 <= u < 1.0):
        return
    for k in range(n):
        q = K.h01(seed, k, "d")
        dx = (k - (n - 1) / 2.0) * (spread / max(1, n - 1)) * (0.65 + 0.6 * q) + 14 * math.sin(seed + k)
        vy = up * (0.55 + 0.6 * q)
        px = x + dx * ease_out(u)
        py = y - vy * math.sin(math.pi * min(1.0, u * 0.96)) * 0.82 + gravity * u * u * 3.2
        ang = q * 3.0 + u * (4.0 + 2.0 * (k % 3)) * (1 if k % 2 else -1)
        L = len_s * (0.6 + 0.7 * q) * (1.0 - 0.25 * u)
        ctx.save(); ctx.translate(px, py); ctx.rotate(ang)
        col = cols[k % len(cols)]
        if k % 3 == 0:
            # lá kim
            K.brush(ctx, [(-L * 0.5, 0), (0, -L * 0.16), (L * 0.5, 0)], max(2.0, L * 0.14), col, seed=seed + 10 + k, amp=0.8,
                    alpha=alpha * (1 - 0.35 * u), taper_start=0.3, taper_end=0.15, pass2=False, spacing=5)
        else:
            poly = [(-L * 0.42, -L * 0.16), (L * 0.42, -L * 0.22), (L * 0.5, L * 0.12), (-L * 0.36, L * 0.2)]
            shape(ctx, poly, col, "ink", 1.8, seed=seed + 20 + k, amp=0.7, alpha=alpha * (1 - 0.25 * u), smooth=False)
        ctx.restore()

def _speed_lines(ctx, x, y, ang, u, n=4, L=96, spread=40, width=5.0, col="ink_fade", alpha=0.45, seed=720):
    if not (0.0 <= u < 1.0):
        return
    ca, sa = math.cos(ang), math.sin(ang)
    for k in range(n):
        off = (k - (n - 1) / 2.0) * (spread / max(1, n - 1)) * 1.6 + 6 * math.sin(seed + k * 2.1)
        nx, ny = -sa * off, ca * off
        Lk = L * (0.6 + 0.5 * K.h01(seed, k, "l"))
        p0 = (x + nx - ca * Lk * 0.2, y + ny - sa * Lk * 0.2)
        p1 = (x + nx + ca * Lk * (0.4 + 0.7 * u), y + ny + sa * Lk * (0.4 + 0.7 * u))
        K.brush(ctx, [p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + 2 * math.sin(seed + k)), p1],
                width * (0.7 + 0.4 * (k % 2)), col, seed=seed + k, amp=1.4, alpha=alpha * (1 - u) ** 0.7,
                taper_start=0.15, taper_end=0.85, pass2=False, spacing=6)

def _motes(ctx, t, x0, x1, y0, y1, n=8, color="fire_lt", alpha=0.55, seed=70):
    for k in range(n):
        uu = (t * 0.22 + k / float(n)) % 1.0
        ex = x0 + (x1 - x0) * K.h01(seed, k, "x") + 20 * math.sin(t * 0.9 + k * 1.3)
        ey = y1 - uu * (y1 - y0)
        K.blob(ctx, ex, ey, 3.0 + 2.4 * (1 - uu), color, seed=seed + k, points=6, amp=0.5,
               alpha=alpha * math.sin(math.pi * uu), sx=1.1, sy=0.9)

def _sweat(ctx, x, y, t, n=2, alpha=0.8, seed=900, spread=18):
    for k in range(n):
        uu = (t * 1.25 + k * 0.53) % 1.0
        dx = k * spread + 7 * math.sin(t * 6.5 + k)
        dy = 22 * uu
        a = alpha * clamp(1.0 - uu / 0.9)
        drop = [(x + dx, y + dy - 9), (x + dx + 5, y + dy - 1), (x + dx + 4, y + dy + 6),
                (x + dx, y + dy + 8), (x + dx - 4, y + dy + 6), (x + dx - 5, y + dy - 1)]
        shape(ctx, drop, "paper_lt", "ink", 1.8, seed=seed + k, amp=0.5, alpha=a)

def _sparkle_twinkle(ctx, t, cx, cy, r=60, n=4, size=20, seed=5, alpha=0.9):
    for k in range(n):
        a = k * (TAU / max(1, n)) + 0.4 + seed * 0.3
        tw = 0.5 + 0.5 * math.sin(t * 3.4 + k * 2.1 + seed)
        px = cx + math.cos(a) * r * (0.8 + 0.2 * math.sin(k + seed))
        py = cy + math.sin(a) * r * 0.62
        PR.sparkle(ctx, px, py, size * (0.45 + 0.65 * tw), alpha=alpha * (0.35 + 0.65 * tw), rot=k * 0.5 + t * 0.4, seed=seed + k)

def _gold_nugget(ctx, x, y, s=1.0, ang=0.0, seed=0, glow_a=0.35, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    if glow_a > 0.01:
        K.glow(ctx, 0, 0, 28, "fire_lt", glow_a * alpha, additive=True)
    pts = [(-8, 2), (-5, -5), (2, -8), (8, -3), (7, 5), (-1, 7)]
    shape(ctx, pts, PAL["fire"], "ink", 2.2, seed=seed, amp=0.7, alpha=alpha, smooth=False)
    fill_shape(ctx, [(-5, -3), (1, -6), (4, -1), (-1, 1)], PAL["fire_lt"], seed=seed + 1, amp=0.3, alpha=0.92 * alpha)
    K.brush(ctx, [(-2, -1), (0.5, -3.5)], 1.5, PAL["paper_lt"], seed=seed + 2, amp=0.2, pass2=False, alpha=alpha)
    ctx.restore()

def _hit_vignette(ctx, lt, times, dur=0.5, strength=1.0):
    for th in times:
        d = lt - th
        if 0.0 <= d < dur:
            u = d / dur; a = (1.0 - u) ** 1.8 * strength
            g = cairo.RadialGradient(540, 960, 480, 540, 960, 1280)
            g.add_color_stop_rgba(0.0, 0.55, 0.08, 0.05, 0.0)
            g.add_color_stop_rgba(0.55, 0.55, 0.08, 0.05, 0.10 * a)
            g.add_color_stop_rgba(1.0, 0.62, 0.09, 0.06, 0.60 * a)
            ctx.save(); ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill(); ctx.restore()

def _fireflies(ctx, t, n=12, seed=17, y0=1120, y1=1560, alpha=0.85):
    for k in range(n):
        bx = 80 + 920 * K.h01(seed, k, "x") + 26 * math.sin(t * 0.55 + k * 1.7)
        by = y0 + (y1 - y0) * K.h01(seed, k, "y") + 18 * math.sin(t * 0.8 + k * 2.3)
        tw = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * 2.6 + k * 1.9))
        K.glow(ctx, bx, by, 16, "fire_lt", 0.30 * tw * alpha, additive=True)
        K.blob(ctx, bx, by, 2.6, "paper_lt", seed=seed + 40 + k, points=6, amp=0.3, alpha=alpha * tw)

# ---------------------------------------------------------------- NẮM CÁN (grip)
def _u_anchor(ctx, anchors, key="hand_near"):
    dx, dy = anchors[key]
    return ctx.device_to_user(dx, dy)

def _grip_fingers(ctx, hx, hy, ang, vs, seed=90):
    """Các ngón tay (skin + ink) đè lên cán công cụ tại điểm nắm — bàn tay nắm chặt như người."""
    hr = 2.9 * vs
    ctx.save()
    ctx.translate(hx, hy)
    ctx.rotate(ang + 0.10)
    rows = [(-0.56, 1.26, 0.37, -0.10), (0.0, 1.36, 0.39, -0.04), (0.56, 1.14, 0.35, 0.04)]
    for i, (oy, rw, rh, ox) in enumerate(rows):
        pts = [(ox * hr + math.cos(a) * rw * hr, oy * hr + math.sin(a) * rh * hr) for a in [j / 10.0 * TAU for j in range(10)]]
        shape(ctx, pts, "skin", "ink", max(1.8, 0.10 * hr), seed=seed + i * 3, amp=0.35, smooth=True)
        K.blob(ctx, ox * hr - rw * hr * 0.22, oy * hr - rh * hr * 0.24, rh * hr * 0.52, "skin_sh",
               seed=seed + 30 + i, points=6, amp=0.15, alpha=0.45, sx=1.15, sy=0.62)
    # ngón cái vòng ngang phía trên
    p0 = (-1.06 * hr, -0.66 * hr); p1 = (0.02 * hr, -0.99 * hr); p2 = (0.88 * hr, -0.56 * hr)
    brush(ctx, [p0, p1, p2], 0.72 * hr, "ink", seed=seed + 40, amp=0.7, taper_start=0.8, taper_end=0.55, pass2=False, spacing=hr * 0.35)
    brush(ctx, [p0, p1, p2], 0.50 * hr, "skin", seed=seed + 40, amp=0.7, taper_start=0.8, taper_end=0.55, pass2=False, spacing=hr * 0.35)
    ctx.restore()

def _tool_in_hand(ctx, anchors, kind="axe", ang=0.0, ts=2.15, broken=False, seed=14, grip=True, tone=0.0, ox=0.0, oy=0.0):
    """Vẽ Rìu Đá / Cuốc Chim trong tay Vối (anchors là toạ độ device → đổi về user-space hiện tại)."""
    vs = float(anchors.get("s", 3.9))
    hx, hy = _u_anchor(ctx, anchors, "hand_near")
    hx += ox; hy += oy
    if kind == "axe":
        P2.axe(ctx, hx, hy, s=ts, ang=ang, broken=broken, seed=seed, tone=tone)
    elif kind == "pick":
        P2.pickaxe(ctx, hx, hy, s=ts, ang=ang, seed=seed, tone=tone)
    if grip:
        _grip_fingers(ctx, hx, hy, ang, vs, seed=seed + 50)
    return hx, hy

def _grip_stick(ctx, anchors, ang=0.0, seed=921, scale=1.0):
    """Vẽ xiên que trong tay Vối + ngón tay nắm quanh que."""
    vs = float(anchors.get("s", 3.9))
    hx, hy = _u_anchor(ctx, anchors, "hand_near")
    P2.frog_leg_skewer(ctx, hx, hy, s=2.6 * scale, ang=ang, seed=seed, roasted=True)
    _grip_fingers(ctx, hx, hy, ang - 0.1, vs, seed=seed + 5)
    return hx, hy

# ---------------------------------------------------------------- BA LÔ SAU LƯNG
def _backpack_back(ctx, px, py, vs, facing=1, s=1.95, seed=30, bob=0.0):
    """Ba Lô Cỏ phía sau lưng Vối — PHẢI gọi TRƯỚC RIG.draw."""
    bx = px - 7.6 * vs * facing
    by = py - 44.6 * vs + bob
    P2.backpack(ctx, bx, by, s=s, seed=seed, worn=True)

def _backpack_strap(ctx, px, py, vs, facing=1, seed=33):
    """Quai chéo trước ngực sau khi đã vẽ thân (rất mảnh, không che mặt)."""
    pts = [(px - 2.4 * vs * facing, py - 50.5 * vs), (px + 1.6 * vs * facing, py - 43.5 * vs), (px + 6.4 * vs * facing, py - 34.5 * vs)]
    brush(ctx, pts, 0.66 * vs, "ink", seed=seed, amp=0.4, pass2=False, spacing=vs * 0.4, taper_start=0.85, taper_end=0.75)
    brush(ctx, pts, 0.38 * vs, "umber", seed=seed, amp=0.4, pass2=False, spacing=vs * 0.4, taper_start=0.85, taper_end=0.75)

def _skewers_in_hand(ctx, anchors, ang=-0.25, seed=921, scale=1.0, n=2, roasted=True):
    vs = float(anchors.get("s", 3.9))
    hx, hy = _u_anchor(ctx, anchors, "hand_near")
    for k in range(n):
        da = (k - (n - 1) / 2.0) * 0.16
        dx = (k - (n - 1) / 2.0) * 4.2
        P2.frog_leg_skewer(ctx, hx + dx, hy + 2.0 * k, s=2.55 * scale, ang=ang + da, seed=seed + k * 7, roasted=roasted)
    _grip_fingers(ctx, hx, hy, ang - 0.12, vs, seed=seed + 5)
    return hx, hy

def _frog_knocked(ctx, x, y, s, ang, seed, t):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    P2.frog(ctx, 0, 0, s=s, facing=1, hop=0.0, tongue=0.0, seed=seed)
    ctx.restore()
    PV3.dizzy_stars(ctx, x + 4, y - 62 * s * 0.42, t=t, k=0.85, rx=44, ry=12, s=0.85, n=3)

def _wave_ring(ctx, x, y, u, rx=120.0, ry=26.0, col="paper_lt", alpha=0.65, width=4.5, n=1):
    if not (0.0 <= u < 1.0):
        return
    for k in range(n):
        uu = u - k * 0.12
        if not (0.0 <= uu < 1.0):
            continue
        r = rx * (0.25 + 0.75 * ease_out(uu))
        ctx.save(); ctx.translate(x, y); ctx.scale(1.0, (ry / rx) * (0.8 + 0.3 * uu))
        ctx.new_path(); ctx.arc(0, 0, r, 0, TAU)
        ctx.set_source_rgba(*K.col(col, alpha * ((1.0 - uu) ** 1.25)))
        ctx.set_line_width(max(1.2, width * (1.0 - 0.85 * uu))); ctx.stroke(); ctx.restore()

def _water_splash(ctx, x, y, u, s=1.0, seed=700, col=(0.74, 0.84, 0.88)):
    if not (0.0 <= u < 1.0):
        return
    _wave_ring(ctx, x, y, u, rx=96 * s, ry=20 * s, col="paper_lt", alpha=0.75, width=4.6, n=2)
    for k in range(7):
        q = K.h01(seed, k, "q"); side = (k - 3) * 0.9 + (q - 0.5) * 0.5
        vx = side * 52 * s * (0.7 + 0.5 * q)
        vy = -(72 + 68 * q) * s
        px = x + vx * ease_out(u) * 1.3
        py = y + vy * math.sin(min(1.0, u * 0.95) * math.pi * 0.5) * 0.9 + 120 * s * u * u
        r = (5.5 + 4.5 * q) * s * (1.0 - 0.55 * u)
        if r > 0.7:
            pts = [(px, py - r * 1.7), (px + r * 0.8, py - r * 0.1), (px + r * 0.7, py + r), (px, py + r * 1.25),
                   (px - r * 0.7, py + r), (px - r * 0.8, py - r * 0.1)]
            shape(ctx, pts, col, "ink", 1.6, seed=seed + 30 + k, amp=0.4, alpha=clamp((1.0 - u) * 1.5))

def _moon_stars(ctx, t, alpha=0.9, cx=818.0, cy=292.0):
    if alpha <= 0.01:
        return
    K.glow(ctx, cx, cy, 150, "paper_lt", 0.22 * alpha, additive=True)
    K.blob(ctx, cx, cy, 63, "cream", seed=811, points=16, amp=3.0, alpha=0.94 * alpha)
    K.blob(ctx, cx + 26, cy - 12, 54, (0.055, 0.065, 0.115), seed=812, points=15, amp=2.6, alpha=0.96 * alpha)
    K.brush(ctx, [(cx - 42, cy + 22), (cx - 32, cy + 46), (cx - 8, cy + 58)], 2.4, "paper_sh", seed=813,
            amp=0.8, alpha=0.35 * alpha, taper_start=0.3, taper_end=0.2, pass2=False, spacing=5)
    for k in range(24):
        sx = 42 + 996 * K.h01(821, k, "x")
        sy = 96 + 500 * K.h01(821, k, "y") * (0.45 + 0.55 * K.h01(821, k, "y2"))
        if math.hypot(sx - cx, sy - cy) < 105:
            continue
        tw = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 2.2 + k * 1.7))
        rr = 2.0 + 2.6 * K.h01(821, k, "r")
        K.blob(ctx, sx, sy, rr, "paper_lt", seed=830 + k, points=5, amp=rr * 0.25, alpha=0.78 * alpha * tw)
        if k % 6 == 0:
            PR.sparkle(ctx, sx, sy, 9 * tw, alpha=0.55 * alpha * tw, rot=0.3, seed=850 + k)

def _bg_day(ctx, cam, t=0.0, dusk=0.0, night=0.0):
    WORLD.draw(ctx, cam)
    if dusk > 0.002:
        GRADE(ctx, "dusk", dusk)
    if night > 0.002:
        GRADE(ctx, "night", night)
    PR.boulder(ctx, 912, 1188, 3.9, seed=41)
    PR.bush(ctx, 122, 1282, 3.4, seed=31, sway=math.sin(t * 1.7) * 0.5)
    PR.dry_grass(ctx, 878, 1332, 3.1, seed=42, t=t, sway_amp=0.8)

def _bg_meadow(ctx, t, dusk=0.36, night=0.0, seed=32):
    WORLD.draw(ctx, (60, 40))
    if dusk > 0.002:
        GRADE(ctx, "dusk", dusk)
    if night > 0.002:
        GRADE(ctx, "night", night)
    PR.boulder(ctx, 912, 1316, 3.7, seed=44)
    PR.bush(ctx, 148, 1282, 3.5, seed=seed, sway=math.sin(t * 1.6) * 0.5)
    PR.small_tuft(ctx, 356, 1332, 3.3, seed=64, sway=0.4)
    PR.small_tuft(ctx, 836, 1358, 3.1, seed=65, sway=0.5)

def _soft_ring(ctx, x, y, u, r0=56.0, r1=220.0, alpha=0.55, col="fire_lt"):
    if not (0.0 <= u < 1.0):
        return
    r = r0 + (r1 - r0) * ease_out(u)
    K.glow(ctx, x, y, r * 0.9, col, alpha * 0.35 * ((1.0 - u) ** 1.2), additive=True)
    _wave_ring(ctx, x, y, u, rx=r, ry=r * 0.58, col="paper_lt", alpha=alpha, width=5.0, n=1)

# ---------------------------------------------------------------- HUD / STATE (giữ nguyên logic)
DOI_CFG_EP02 = dict(
    dir="down", limit=0.30,
    stages=[(0.30, "ĐÓI LẢ"), (0.60, "hơi đói"), (1.01, "no bụng")],
    crit_sub="phải kiếm ăn",
)
_ORIG_DOI = dict(HUD.STAT_CFG["doi"])

BITE_TIMES_EP02 = [_B("frogs_ambush_drop") + d for d in (2.18, 3.68, 5.18)]
BITE_DMG_EP02 = 8.0

_T_GATHER_AM = _B("gather_morning")
_T_EAT_AM = _T_GATHER_AM + 0.72 * (_B("craft_axe") - _T_GATHER_AM)
_T_EAT_AM_END = _T_GATHER_AM + 0.92 * (_B("craft_axe") - _T_GATHER_AM)
_T_MEADOW = _B("meadow_frogs")
_T_FROGS = _B("frogs_ambush_drop")
_T_CAMP = _B("campfire_roast_eat")
_T_MAND_D2 = _B("dead_mandrake")
_T_N2 = _B("night2_rest")
_T_D3 = _B("mandrake_burrow")
_T_GOLD = _B("gold_boulder_pick")
_T_SCI = _B("science_backpack")
_T_D3_PM = _B("day3_afternoon")
_T_D3_DUSK = _B("day3_dusk")
_T_D3_DUSK_EAT = _T_D3_DUSK + 0.66 * (_B("night3_peace_warn") - _T_D3_DUSK)
_T_D3_DUSK_END = _T_D3_DUSK + 0.90 * (_B("night3_peace_warn") - _T_D3_DUSK)
_T_N3 = _B("night3_peace_warn")
_T_STINGER = _B("stinger_eye_ep02")

STAT_TABLE_EP02 = [
    (0.0,            (0.24, 0.30, 1.00, 0.10)),
    (_T_EAT_AM,      (0.24, 0.31, 1.00, 0.10)),
    (_T_EAT_AM_END,  (0.34, 0.31, 1.00, 0.10)),  # ăn 2 quả mọng sáng ngày 2
    (_T_MEADOW,      (0.26, 0.36, 0.96, 0.10)),
    (_T_FROGS,       (0.22, 0.40, 0.92, 0.10)),
    (_T_CAMP,        (0.18, 0.35, 0.92, 0.10)),  # chạng vạng ngày 2: đói 18% (đỏ + !)
    (_T_CAMP + S08_EAT, (0.18, 0.35, 0.92, 0.10)),
    (_T_CAMP + S08_EAT + 1.45, (0.78, 0.34, 0.96, 0.10)),  # ăn chân ếch + dâu nướng
    (_T_N2,          (0.75, 0.36, 0.95, 0.10)),
    (_T_D3,          (0.70, 0.37, 0.94, 0.10)),
    (_T_D3 + 5.8,    (0.74, 0.37, 0.94, 0.10)),  # ăn quả dâu cuối sáng ngày 3
    (_T_GOLD,        (0.68, 0.38, 0.93, 0.10)),
    (_T_SCI,         (0.66, 0.39, 0.93, 0.10)),
    (_T_D3_PM,       (0.62, 0.40, 0.92, 0.10)),
    (_T_D3_DUSK,     (0.52, 0.41, 0.92, 0.10)),  # chạng vạng ngày 3
    (_T_D3_DUSK_EAT, (0.52, 0.41, 0.92, 0.10)),
    (_T_D3_DUSK_END, (0.72, 0.40, 0.94, 0.10)),  # ăn 2 quả mọng trước đêm 3
    (_T_N3,          (0.70, 0.42, 0.92, 0.10)),
    (TOTAL,          (0.68, 0.44, 0.90, 0.10)),
]
STAT_RATES_EP02 = {"uot": 5.8, "doi": 0.0}
HP_T0, HP_T1, HP_DT = 0.0, TOTAL, 0.01

def core_at_ep02(t):
    tt = STAT_TABLE_EP02
    if t <= tt[0][0]: return tt[0][1]
    if t >= tt[-1][0]: return tt[-1][1]
    for k in range(len(tt) - 1):
        t0, v0 = tt[k]; t1, v1 = tt[k + 1]
        if t0 <= t <= t1:
            f = ease_io((t - t0) / (t1 - t0))
            return tuple(v0[i] + (v1[i] - v0[i]) * f for i in range(4))
    return tt[-1][1]

def _build_hp_curve_ep02():
    n = int(round((HP_T1 - HP_T0) / HP_DT)) + 1
    arr = [1.0] * n
    dmg = 0.0
    for i in range(1, n):
        tm = HP_T0 + (i - 1) * HP_DT + 0.5 * HP_DT
        for th in BITE_TIMES_EP02:
            if tm - HP_DT < th <= tm:
                dmg += BITE_DMG_EP02 / 100.0
        arr[i] = max(0.0, 1.0 - dmg)
    return arr

_HP_CURVE_EP02 = _build_hp_curve_ep02()

def hp_at_ep02(t):
    if t <= HP_T0: return 1.0
    x = (min(t, HP_T1) - HP_T0) / HP_DT
    i = int(x)
    if i >= len(_HP_CURVE_EP02) - 1: return _HP_CURVE_EP02[-1]
    f = x - i
    return _HP_CURVE_EP02[i] * (1 - f) + _HP_CURVE_EP02[i + 1] * f

def stats_at_ep02(t):
    doi, nao, elec, uot = core_at_ep02(t)
    return [("Đói", doi, "doi"), ("Mất não", nao, "nao"), ("Máu", hp_at_ep02(t), "mau"), ("Bị ướt", uot, "uot")]

def stat_over_ep02(t):
    d = {k: v for (_, v, k) in stats_at_ep02(t)}
    lim, mlim = HUD.STAT_LIMIT, HUD.MAU_LIMIT
    return {"doi": clamp((d["doi"] - lim) / (1.0 - lim)),
            "nao": clamp((d["nao"] - lim) / (1.0 - lim)),
            "uot": clamp((d["uot"] - lim) / (1.0 - lim)),
            "mau": clamp((mlim - d["mau"]) / mlim)}

def mau_pulse_ep02(t):
    p = 0.0
    for th in BITE_TIMES_EP02:
        dt = t - th
        if 0.0 <= dt < 0.55:
            p = max(p, (1.0 - dt / 0.55) ** 1.6)
    return clamp(p)

EXPR_HUD_EP02 = [
    (0.0,                        "worried"),
    (_B("book_mission_axe"),     "tense"),
    (_B("gather_morning"),       "hopeful"),
    (_B("craft_axe") + 0.3,      "happy"),
    (_B("chop_two_trees") + 0.3, "determined"),
    (_B("chop_axe_breaks") + 4.1,"shock"),
    (_B("chop_axe_breaks") + 7.5,"worried"),
    (_B("gather_fullbag") + 0.2, "hopeful"),
    (_B("meadow_frogs") + 0.2,   "happy"),
    (_B("frogs_ambush_drop") + 1.0, "scared"),
    (_B("dodge_collect_legs") + 0.4, "relieved"),
    (_B("campfire_roast_eat"),   "worried"),
    (_B("campfire_roast_eat") + 8.6, "happy"),
    (_B("campfire_roast_eat") + 14.4, "smug"),
    (_B("dead_mandrake") + 0.2,  "hopeful"),
    (_B("mandrake_chase") + 1.5, "shock"),
    (_B("night2_rest") + 0.5,    "tired"),
    (_B("mandrake_burrow") + 0.2,"surprised"),
    (_B("gold_boulder_pick") + 2.0, "excited"),
    (_B("sci_unlock_shortage") + 2.0, "surprised"),
    (_B("gather_for_bag") + 0.5, "hopeful"),
    (_B("science_backpack") + 0.2, "excited"),
    (_B("day3_afternoon") + 0.3, "happy"),
    (_B("day3_dusk") + 0.3,      "hopeful"),
    (_B("night3_peace_warn") + 0.2, "tired"),
]

def phase_at_ep02(t):
    idx = shot_at(t)[0]
    return SHOT_PHASES[idx]

def mission_at_ep02(t):
    if _B("book_mission_axe") <= t < _B("chop_two_trees"):
        return {"items": [("Rìu Đá", 1 if t >= _B("craft_axe") + 1.42 else 0, 1)]}
    if _B("chop_two_trees") <= t < _B("gather_fullbag"):
        done_t = 1 if t >= _B("chop_axe_breaks") + S04_FALL1 else 0
        return {"items": [("Chặt Thông (3)", 3 if done_t else (2 if t >= _B("chop_axe_breaks") else 1), 3)]}
    if _B("gather_fullbag") <= t < _B("meadow_frogs"):
        return {"items": [("Gom Cỏ & Cành", 1 if t >= _B("meadow_frogs") - 2.0 else 0, 1)]}
    if _B("campfire_roast_eat") <= t < _B("dead_mandrake"):
        return {"items": [("Bãi Lửa Nhỏ", 1 if t >= _B("campfire_roast_eat") + S08_IGNITE else 0, 1)]}
    if _B("gold_boulder_pick") <= t < _B("sci_unlock_shortage"):
        return {"items": [("Cuốc Chim", 1 if t >= _B("gold_boulder_pick") + S10_CRAFT else 0, 1),
                          ("Vàng", 1 if t >= _B("gold_boulder_pick") + S10_CRACK else 0, 1)]}
    if _B("sci_unlock_shortage") <= t < _B("gather_for_bag"):
        return {"items": [("Cành Khô", 3, 4), ("Cỏ Khô", 4, 4)]}
    if _B("gather_for_bag") <= t < _B("science_backpack"):
        done = 1 if t >= _B("science_backpack") - 1.5 else 0
        return {"items": [("Cành Khô", 4 if done else 3, 4), ("Cỏ Khô", 4, 4)]}
    if _B("science_backpack") <= t < _B("day3_afternoon"):
        return {"items": [("Máy Khoa Học", 1, 1),
                          ("Ba Lô Cỏ", 1 if t >= _B("science_backpack") + S11_BAG_GROUND - 4.4 else 0, 1)]}
    return None

def prog_at_ep02(t):
    # Thanh đồng hồ đi mượt qua Sáng -> Trưa -> Chiều -> Chạng Vạng -> Đêm của MỖI ngày (Day 2 & Day 3)
    d3_t = _B("mandrake_burrow")
    st_t = _B("stinger_eye_ep02")
    if t < d3_t:
        return pick([
            (0.0, 0.04),
            (_B("gather_morning"), 0.16),
            (_B("chop_two_trees"), 0.30),
            (_B("gather_fullbag"), 0.44),
            (_B("meadow_frogs"), 0.52),
            (_B("campfire_roast_eat"), 0.62),
            (_B("dead_mandrake"), 0.72),
            (_B("night2_rest"), 0.78),
            (d3_t - 0.01, 0.99),
        ], t)
    return pick([
        (d3_t, 0.04),
        (_B("gold_boulder_pick"), 0.18),
        (_B("sci_unlock_shortage"), 0.30),
        (_B("gather_for_bag"), 0.40),
        (_B("science_backpack"), 0.48),
        (_B("day3_afternoon"), 0.58),
        (_B("day3_dusk"), 0.66),
        (_B("night3_peace_warn"), 0.76),
        (st_t, 0.99),
    ], t)

# ================================================================ S01 — ĐÓI BÁO ĐỎ (0.00–6.93)
# L0: sáng ngày 2, bụng Vối cạn sạch, tụt dưới 30%. L1: "Đói quá... chân tay bủn rủn hết rồi!"
def s01_day2_hungry(ctx, lt, dur, t):
    pan = ease_io(seg(lt, 0.0, dur))
    WORLD.draw(ctx, (40 + 18 * pan, 40 + 4 * pan))
    GRADE(ctx, "dusk", 0.10)
    _sun(ctx, 878, 352, 470, 0.25 + 0.04 * math.sin(t * 1.2))
    _clouds(ctx, t, 256, 0.30, 9, 8.0, 4)
    _birds(ctx, t, 430, 4, 0.42, 2)
    _far_pines(ctx, t, 996, 0.50)
    PR.boulder(ctx, 902, 1214, 3.8, seed=43)
    PR.bush(ctx, 132, 1266, 3.5, seed=31, sway=math.sin(t * 1.6) * 0.5)
    PR.small_tuft(ctx, 332, 1312, 3.2, seed=62, sway=0.5)
    _grass_back(ctx, t, 1332, 1, 84, 7, 0.9)

    vx, vy, vs = 540.0, 1300.0, 3.95
    weak = ease_io(seg(lt, 4.55, 5.15))
    shiver = math.sin(t * 21.0) * 1.6 * (0.35 + 0.65 * weak) + math.sin(t * 2.6) * 2.2
    pp = pose(x=vx + shiver, y=vy, s=vs, facing=1,
              crouch=10.2 + 2.4 * weak, lean=0.15 + 0.07 * weak + 0.025 * math.sin(t * 2.2),
              bob=0.5 * math.sin(t * 2.6) - 0.6 * weak,
              head_tilt=-0.10 - 0.08 * weak + 0.03 * math.sin(t * 3.4),
              gaze=(0.34 - 0.16 * weak, 0.42),
              foot_near=(5.2, -0.6), foot_far=(-5.6, -0.2),
              hand_near=(4.8 + 2.8 * weak, -32.0 + 4.6 * weak),
              hand_far=(-2.8 - 1.4 * weak, -33.0 + 4.0 * weak),
              cloak=-0.5 + 0.35 * math.sin(t * 2.1), hair=-0.3)
    expr = "worried" if lt < 4.55 else "tired"
    RIG.draw(ctx, pp, expr=expr)

    # sóng bụng đói "ọc ọc" theo từng nhịp
    for k, (g0, g1) in enumerate([(0.55, 2.05), (2.60, 3.85), (4.95, 6.55)]):
        g = bump(lt, g0, g1)
        if g > 0.03:
            u = clamp(g * 1.35)
            draw_growl(ctx, vx - 30, vy - 150, u=u, flip=1, t=t, seed=65 + k, scale=1.08 + 0.06 * k, n=3)
            draw_growl_text(ctx, vx + 84, vy - 200, alpha=u, scale=1.05)
    # mồ hôi trên trán
    _sweat(ctx, vx - 44, vy - 250, t, n=2, alpha=0.72 + 0.2 * weak, seed=901, spread=16)
    # bụng sôi nhẹ: bong bóng mực nhỏ trên bụng
    K.blob(ctx, vx - 13 + 3 * math.sin(t * 5.0), vy - 148, 6.0 + 1.5 * math.sin(t * 7.0), "paper_sh",
           seed=918, points=7, amp=1.0, alpha=0.35 + 0.2 * bump(lt, 0.5, 2.0))

    _front_grass(ctx, t, 1505, 1.12, 88, 2, 8)
    _fg_branch(ctx, t, -1, 560, 41, 0.88)
    vignette(ctx, 0.16, col=(0.22, 0.14, 0.08))


# ================================================================ S02 — SỔ TAY: NHIỆM VỤ TẠO RÌU (6.93–11.63)
# L2: sách cũ tự lật trang hiện dòng chữ mới: Tạo Rìu Đá và đi tìm thức ăn.
def s02_book_mission_axe(ctx, lt, dur, t):
    WORLD.draw(ctx, (184 + 18 * ease_io(seg(lt, 0.0, dur)), 80))
    GRADE(ctx, "dusk", 0.26)
    _sun(ctx, 196, 372, 420, 0.20)
    _clouds(ctx, t, 242, 0.26, 12, 6.0, 3)
    _birds(ctx, t, 424, 3, 0.36, 5)
    _far_pines(ctx, t, 992, 0.50, seed=310)
    PR.boulder(ctx, 932, 1202, 3.6, seed=44)
    PR.bush(ctx, 108, 1262, 3.5, seed=32, sway=math.sin(t * 1.6) * 0.5)
    PR.small_tuft(ctx, 300, 1312, 3.2, seed=63, sway=0.5)
    _grass_back(ctx, t, 1332, 1, 85, 7, 0.9)

    bx, by, sc, ang = 688.0, 1012.0, 2.24, -0.015
    fl = seg(lt, 0.10, 0.88)
    if fl >= 0.995:
        fl = 0.0
    gl = 0.50 + 0.28 * ease_out(seg(lt, 0.75, 1.6)) + 0.07 * math.sin(t * 3.1)
    K.glow(ctx, bx - 40, by - 6, 410, "paper_lt", 0.20 + 0.05 * math.sin(t * 2.4), additive=True)
    PV3.open_book(ctx, bx, by, sc, ang=ang, glow_a=gl, flip=fl)

    def B(px, py):
        return PV3.book_xy(bx, by, sc, ang, (px, py))

    # --- trang trái: NHIỆM VỤ
    hx, hy = B(-64, -62)
    _text_wipe(ctx, "NHIỆM VỤ", hx, hy, K.FONT_GOTH, 42, "ink", seg(lt, 0.72, 1.10), "cm", wght=800)
    ul = ease_out(seg(lt, 0.96, 1.42))
    if ul > 0.02:
        a0 = B(-106, -38); a1 = B(-106 + 84 * ul, -38)
        K.brush(ctx, [a0, ((a0[0] + a1[0]) / 2, a0[1] + 4), a1], 5.5, "red", seed=603, amp=1.6, alpha=0.9,
                taper_start=0.4, taper_end=0.2, pass2=False)
    t1x, t1y = B(-64, -10)
    _text_wipe(ctx, "Tạo Rìu Đá", t1x, t1y, K.FONT_HAND, 50, "ink", seg(lt, 0.95, 1.45), "cm", wght=800)
    t2x, t2y = B(-64, 26)
    _text_wipe(ctx, "1 Cành · 1 Đá Lửa", t2x, t2y, K.FONT_HAND2, 25, "ink_fade", seg(lt, 1.40, 1.82), "cm")
    t3x, t3y = B(-64, 62)
    _text_wipe(ctx, "Tìm thức ăn", t3x, t3y, K.FONT_HAND, 44, "red_dk", seg(lt, 2.00, 2.55), "cm", wght=800)

    # --- trang phải: minh hoạ Rìu Đá
    ap = ease_out(seg(lt, 1.0, 1.55))
    ax, ay = B(68, -2)
    if ap > 0.02:
        K.glow(ctx, ax, ay, 110, "fire_lt", 0.18 * ap, additive=True)
        P2.axe(ctx, ax, ay, s=1.42 * (0.72 + 0.28 * ap), ang=-0.48, seed=19)
        lab = B(68, 66)
        _text_wipe(ctx, "RÌU ĐÁ", lab[0], lab[1], K.FONT_HAND2, 30, "red_dk", seg(lt, 1.35, 1.75), "cm")
    # lấp lánh quanh trang sách
    if lt > 1.35:
        _sparkle_twinkle(ctx, t, bx + 22, by - 26, 150, 5, 22, 11, alpha=0.85 * clamp((lt - 1.35) * 2.0))

    # --- Vối đứng bên trái, sững sờ rồi phấn khích
    vx, vy, vs = 164.0, 1288.0, 3.72
    point = ease_io(seg(lt, 1.3, 1.9))
    pump = bump(lt, 2.15, 2.95) + bump(lt, 3.75, 4.55)
    step = ease_io(seg(lt, 3.5, dur))
    reach = max(point * 0.75, pump)
    pp = pose(x=vx + 10 * step, y=vy, s=vs, facing=1,
              crouch=0.9 - 0.9 * pump, lean=0.10 + 0.05 * step,
              bob=0.5 * math.sin(lt * 2.7) - 2.6 * pump,
              head_tilt=-0.05 - 0.03 * point, gaze=(0.74, -0.12),
              hand_near=(9.0 + 6.5 * reach, -41.0 - 9.0 * reach),
              hand_far=(-3.4 - 1.6 * pump, -38.0 - 5.0 * pump),
              foot_near=(2.8, 0), foot_far=(-2.8, 0),
              cloak=-0.7 * math.sin(lt * 2.2), hair=-0.25)
    expr = "surprised" if lt < 1.25 else ("hopeful" if lt < 2.4 else "excited")
    RIG.draw(ctx, pp, expr=expr)

    # giấy bụi sáng lơ lửng
    _motes(ctx, t, 350, 1000, 700, 1240, 9, "fire_lt", 0.5, 71)
    _front_grass(ctx, t, 1508, 1.10, 89, 2, 8)
    _fg_branch(ctx, t, 1, 566, 43, 0.86)
    vignette(ctx, 0.18, col=(0.22, 0.14, 0.08))


# ================================================================ S03 — CHẾ RÌU ĐÁ (11.63–17.96)
# L3: "Cốp! Cây rìu đá đầu tiên đã nằm gọn trong tay." L4: "Làm được rồi! Giờ đi chặt cây thôi!"
def s03_craft_axe(ctx, lt, dur, t):
    begin_zoom(ctx, 1.03, 540, 1080)
    WORLD.draw(ctx, (226 + 16 * ease_io(seg(lt, 0.0, dur)), 92))
    GRADE(ctx, "dusk", 0.30)
    _sun(ctx, 842, 346, 430, 0.24)
    _clouds(ctx, t, 250, 0.27, 15, 6.5, 3)
    _birds(ctx, t, 430, 3, 0.36, 7)
    _far_pines(ctx, t, 996, 0.50, seed=330)
    PR.boulder(ctx, 928, 1208, 3.6, seed=45)
    PR.bush(ctx, 118, 1262, 3.5, seed=33, sway=math.sin(t * 1.6) * 0.5)
    PR.dry_grass(ctx, 900, 1332, 3.1, seed=42, t=t, sway_amp=0.8)
    _grass_back(ctx, t, 1334, 1, 86, 7, 0.9)

    # bệ đá nhỏ trên cỏ (chỗ đặt nguyên liệu)
    shape(ctx, [(566, 1338), (602, 1322), (654, 1324), (690, 1340), (652, 1356), (598, 1354)],
          K.mix("paper_sh", "ink", 0.28), "ink", 3.0, seed=48, amp=0.8)
    fill_shape(ctx, [(584, 1336), (610, 1328), (650, 1330), (668, 1340), (640, 1346), (600, 1344)],
               K.mix("paper_lt", "paper_sh", 0.4), seed=49, amp=0.5, alpha=0.5)

    lift = ease_io(seg(lt, 0.50, 1.20))
    crafted = lt >= 1.42
    flash_u = (lt - 1.42) / 0.62
    stand = ease_out(seg(lt, 1.42, 2.02))
    admire = ease_io(seg(lt, 1.52, 2.15)) * (1.0 - ease_io(seg(lt, 3.42, 3.95)))
    ready = ease_io(seg(lt, 3.42, 4.05))
    walk = ease_io(seg(lt, 4.28, dur))
    ph = lt * 9.6
    vx = 520.0 + 60.0 * walk
    vy, vs = 1286.0, 3.9
    crouch = (5.6 + 0.9 * (1.0 - lift)) * (1.0 - stand) + 0.2
    bob = 0.5 * math.sin(t * 2.8) - 2.2 * bump(lt, 1.42, 1.92) - 0.9 * abs(math.sin(ph)) * walk
    hn_y = _lerp(-30.0, -52.0, lift)
    hn_y = _lerp(hn_y, -43.5, ready) + 1.5 * math.sin(ph * 2) * walk
    hn_x = 10.0 + 1.0 * ready
    pp = pose(x=vx, y=vy, s=vs, facing=1, crouch=crouch, lean=0.12 * (1 - stand) + 0.05 * stand + 0.08 * walk,
              bob=bob, head_tilt=-0.03 - 0.05 * admire + 0.03 * ready,
              gaze=(0.55 + 0.18 * ready, -0.22 * admire + 0.08 * ready),
              foot_near=(2.8 + 4.6 * math.sin(ph) * walk, -max(0.0, math.cos(ph)) * 2.6 * walk),
              foot_far=(-2.8 - 4.6 * math.sin(ph) * walk, -max(0.0, -math.cos(ph)) * 2.6 * walk),
              hand_near=(hn_x, hn_y), hand_far=(-3.8 - 2.4 * lift + 2.2 * math.sin(ph) * walk, -37.5 + 2.0 * lift),
              cloak=-0.6 * math.sin(lt * 2.2) - 1.3 * math.sin(ph + 0.5) * walk,
              hair=-0.5 * math.sin(ph + 0.4) * walk)
    if lt < 1.42:
        expr = "tense" if lt < 0.8 else "determined"
    elif lt < 3.4:
        expr = "excited" if lt < 2.9 else "happy"
    else:
        expr = "determined"
    anchors = RIG.draw(ctx, pp, expr=expr)

    # ----- nguyên liệu trước khi ghép: cành khô + đá lửa bay vào nhau
    meet_x = vx + 10.0 * vs + 2.0
    meet_y = vy - 51.0 * vs + 10.0
    if not crafted:
        # cành gỗ
        g0x, g0y = 636.0, 1318.0
        sx = _lerp(g0x, meet_x - 16, ease_io(seg(lt, 0.18, 1.18)))
        sy = _lerp(g0y, meet_y + 18, ease_io(seg(lt, 0.18, 1.18))) - 26 * math.sin(math.pi * clamp(seg(lt, 0.18, 1.18)))
        a_st = _lerp(1.25, -0.55, ease_io(seg(lt, 0.18, 1.18)))
        ctx.save(); ctx.translate(sx, sy); ctx.rotate(a_st)
        brush(ctx, [(0, -26), (1.5, 0), (0, 26)], 10.0, "ink", seed=611, amp=0.8, pass2=False, spacing=4)
        brush(ctx, [(0, -25), (1.5, 0), (0, 25)], 5.6, K.mix("umber", "umber_dk", 0.3), seed=611, amp=0.8, pass2=False, spacing=4)
        ctx.restore()
        # đá lửa
        fx = _lerp(596.0, meet_x + 12, ease_io(seg(lt, 0.22, 1.2)))
        fy = _lerp(1328.0, meet_y + 14, ease_io(seg(lt, 0.22, 1.2))) - 30 * math.sin(math.pi * clamp(seg(lt, 0.22, 1.2)))
        shape(ctx, [(fx - 15, fy - 4), (fx - 5, fy - 15), (fx + 12, fy - 11), (fx + 17, fy + 4), (fx + 4, fy + 14), (fx - 11, fy + 10)],
              PAL["ink_fade"], "ink", 2.8, seed=612, amp=0.7)
        fill_shape(ctx, [(fx - 6, fy - 9), (fx + 8, fy - 7), (fx + 6, fy + 2), (fx - 5, fy + 1)], PAL["paper_lt"], seed=613, amp=0.4, alpha=0.35)
        # dây buộc chữ X hiện dần khi ghép
        lash = seg(lt, 1.10, 1.42)
        if lash > 0.05:
            for kk, (ax0, ay0, ax1, ay1) in enumerate([(-16, -11, 16, 11), (-16, 11, 16, -11)]):
                uu = ease_out(lash)
                brush(ctx, [(meet_x + ax0, meet_y + ay0), (meet_x + ax0 + (ax1 - ax0) * uu, meet_y + ay0 + (ay1 - ay0) * uu)],
                      5.0, "ink", seed=616 + kk, amp=0.6, pass2=False, taper_start=0.8, taper_end=0.8)
                brush(ctx, [(meet_x + ax0, meet_y + ay0), (meet_x + ax0 + (ax1 - ax0) * uu, meet_y + ay0 + (ay1 - ay0) * uu)],
                      2.8, PAL["umber_lt"], seed=616 + kk, amp=0.6, pass2=False, taper_start=0.8, taper_end=0.8)
    else:
        # RÌU ĐÁ hoàn chỉnh nằm chắc trong tay (ngón tay đè lên cán)
        ang_axe = -0.26 + 0.16 * math.sin(lt * 2.3) * admire - 0.28 * ready + 0.05 * math.sin(ph * 2) * walk
        ax, ay = _tool_in_hand(ctx, anchors, "axe", ang=ang_axe, ts=2.18, seed=14)
        if admire > 0.05:
            _sparkle_twinkle(ctx, t, ax + 34, ay - 44, 58, 4, 23, 7, alpha=0.9 * admire)
        if 0.0 <= flash_u < 1.0:
            for k in range(2):
                uu = clamp(flash_u * 1.15 - k * 0.12)
                if 0.02 < uu < 1.0:
                    PR.pink_light_ring(ctx, ax, ay - 6, 52 + 190 * ease_out(uu), t=t, alpha=0.55 * (1 - uu) ** 1.1)
            _sparks(ctx, ax + 26, ay - 30, clamp(flash_u * 1.25), seed=640, n=7, scale=1.05, cols=("fire_lt", "paper_lt"))
            PV3.sfx_text(ctx, "CỐP!", ax + 96, ay - 132, 98, "paper_lt", "ink", rot=0.12,
                         alpha=clamp(2.5 * (1 - flash_u)), scale=1.16 - 0.32 * min(1.0, flash_u * 3.0), seed=15)
    # bụi khi đặt xuống bệ
    _dust(ctx, 628, 1336, u=seg(lt, 0.05, 0.6), n=5, spread=60, up=26, size=10, seed=430, alpha=0.45)
    # popup tên món đồ ngay khi hoàn thành
    HUD.draw_popup(ctx, "RÌU ĐÁ", 610, 1008, life=seg(lt, 1.62, 2.62), color="fire_lt", size=64)
    _front_grass(ctx, t, 1506, 1.12, 90, 2, 8)
    _fg_branch(ctx, t, -1, 580, 47, 0.86)
    vignette(ctx, 0.16, col=(0.22, 0.14, 0.08))
    end_zoom(ctx)

# ================================================================ S04 — CHẶT THÔNG & RÌU GÃY (17.96–31.25)
# L6: chặt vài nhát → rìu nứt toác "RẮC!" gãy đôi. L7: Vối sốc. L8: Xứ Mực món nào cũng có độ bền → ghép rìu mới.
def _hit_windows(lt, hits, pre=0.36, post=0.24):
    wind = 0.0; strike = 0.0; idx = -1
    for k, th in enumerate(hits):
        if th - pre <= lt < th:
            u = (lt - (th - pre)) / pre
            wind = ease_io(u); idx = k
        elif th <= lt <= th + post:
            u = (lt - th) / post
            strike = 1.0 - u; idx = k
    return wind, strike, idx

def s04_chop_axe_breaks(ctx, lt, dur, t):
    pan = ease_io(seg(lt, 0.0, dur))
    # --- rung màn hình theo nhát chặt / cây đổ / rìu gãy
    sh_env = (sum(bump(lt, th, th + 0.22) for th in S04_CHOPS) * 2.6
              + bump(lt, S04_FALL1 - 0.06, S04_FALL1 + 0.42) * 8.0
              + bump(lt, S04_BREAK, S04_BREAK + 0.34) * 7.5)
    shx = math.sin(t * 63.0) * sh_env
    shy = math.cos(t * 58.0) * sh_env * 0.62
    zoom_z = 1.015 + 0.022 * pan
    begin_zoom(ctx, zoom_z, 545, 1120, dx=shx, dy=shy)

    # --- nền trời/rừng nhiều lớp
    _bg_day(ctx, (186 + 18 * pan, 78), t, dusk=0.40)
    _sun(ctx, 856, 356, 440, 0.22 + 0.03 * math.sin(t * 1.1))
    _clouds(ctx, t, 246, 0.28, 15, 7.0, 4)
    _birds(ctx, t, 418, 4, 0.40, 4)
    _far_pines(ctx, t, 1004, 0.50, specs=[(-18, 2.0, 21), (140, 1.6, 22), (300, 1.9, 23), (980, 1.8, 24), (1130, 2.1, 25)], seed=340)
    _grass_back(ctx, t, 1334, 1, 85, 7, 0.9)

    tree_x, tree_y, tree_s = 704.0, 1272.0, 3.05
    tree_land = lt >= S04_FALL1
    fall_u = seg(lt, S04_FALL0, S04_FALL1)
    fall_ang = 1.14 * (fall_u ** 1.85)
    chop_env = sum(bump(lt, th - 0.05, th + 0.38) for th in S04_CHOPS)
    wob = math.sin(t * 27.0) * 0.014 * chop_env * (1.0 - 0.65 * fall_u) + 0.008 * math.sin(t * 1.5) * (1 - fall_u)
    if lt < S04_BREAK and lt > S04_CHOPS[-1]:
        wob += 0.03 * math.sin((lt - S04_CHOPS[-1]) * 42.0) * (1 - seg(lt, S04_FALL0, S04_FALL0 + 0.25))
    tree_ang = fall_ang + wob

    # --- bóng cây + cỏ nền
    PR.dry_grass(ctx, 630, 1342, 3.2, seed=2, t=t, sway_amp=0.9)
    PR.dry_grass(ctx, 902, 1362, 3.0, seed=3, t=t, sway_amp=0.8)
    PR.small_tuft(ctx, 392, 1338, 3.2, seed=66, sway=0.45)

    # --- cây thông (vẽ trước Vối)
    ctx.save()
    ctx.translate(tree_x, tree_y); ctx.rotate(tree_ang)
    P2.pine_tree(ctx, 0, 0, tree_s, seed=101, sway=-0.25 * chop_env - 0.5 * fall_u)
    ctx.restore()
    if tree_land:
        # gốc cọc trơ lại sau khi cây đổ + khúc gỗ & hạt thông văng ra
        P2.pine_tree(ctx, tree_x, tree_y, tree_s, seed=101, stump=True)
        drop_u = ease_out(seg(lt, S04_FALL1 - 0.02, S04_FALL1 + 0.5))
        log_y = _lerp(tree_y - 130, 1332.0, drop_u)
        P2.pine_log(ctx, 918, log_y, 2.55, ang=0.36, seed=11)
        for k, (px, py, ang) in enumerate([(1008, 1322, -0.4), (1042, 1350, 0.5), (962, 1362, -0.15), (876, 1352, 0.35)]):
            P2.pine_cone(ctx, px + 6 * math.sin(k), py, 1.9, seed=31 + k)
        # bụi khi cây đập đất
        bu = (lt - S04_FALL1 + 0.08) / 1.05
        if 0.0 <= bu < 1.0:
            for k in range(5):
                _dust(ctx, 820 + k * 62, 1322 + 6 * (k % 2), u=clamp(bu * (0.9 + 0.06 * k)), n=3, spread=70, up=44,
                      size=17, seed=430 + k * 7, alpha=0.52)
        # lá kim & dăm gỗ bắn tung khi cây đổ
        du = (lt - S04_FALL1 + 0.12) / 0.95
        if 0.0 <= du < 1.0:
            _debris(ctx, 880, 1230, du, n=12, seed=521, spread=360, up=170, gravity=95,
                    cols=("sage", "sage_dk", "umber_lt", "paper_sh"), len_s=30)
    # vết đốn trên thân (khi còn đứng)
    if not tree_land and lt < S04_FALL0:
        cutn = sum(1 for th in S04_CHOPS if lt >= th)
        if cutn > 0:
            cy = _lerp(1140, 1092, cutn / 4.0)
            w = 6 + 5.5 * cutn
            shape(ctx, [(tree_x - 14, cy - 16), (tree_x - 14 - w, cy), (tree_x - 14, cy + 18)], K.mix("paper_dk", "umber_lt", 0.4),
                  "ink", 2.2, seed=470 + cutn, amp=0.4, smooth=False)
            for k in range(cutn):
                K.brush(ctx, [(tree_x - 12, 1126 + k * 9), (tree_x - 26 - k * 4, 1122 + k * 9)], 2.0, PAL["umber_lt"],
                        seed=474 + k, amp=0.4, pass2=False, spacing=3)

    # --- trạng thái & pose Vối
    wind, strike, hit_idx = _hit_windows(lt, S04_CHOPS)
    pre_break = lt < S04_BREAK
    broken_phase = S04_BREAK <= lt < S04_REBUILD
    rebuild_phase = S04_REBUILD <= lt < S04_REPAIRED
    repaired = lt >= S04_REPAIRED
    knock = ease_out(seg(lt, S04_BREAK, S04_BREAK + 0.34))
    reel = bump(lt, S04_BREAK, S04_BREAK + 0.6)
    inspect = bump(lt, S04_BREAK + 0.75, S04_REBUILD - 0.15)
    rebuild_k = ease_io(seg(lt, S04_REBUILD, S04_REBUILD + 0.55))
    stand_up = ease_io(seg(lt, S04_REPAIRED, S04_REPAIRED + 0.45))
    rebound = bump(lt, S04_REPAIRED, S04_REPAIRED + 0.5)
    walk_away = ease_io(seg(lt, S04_REPAIRED + 0.75, dur))
    ph = lt * 10.0

    vx = 562.0 - 24.0 * knock + 22.0 * walk_away + 1.2 * math.sin(t * 38.0) * reel
    vy, vs = 1274.0, 3.82

    # toạ độ tay mục tiêu theo pha
    hand_rest = (7.6, -42.0); hand_wind = (-2.0, -55.5); hand_hit = (18.6, -46.0)
    if wind > 0:
        hx_t = _lerp(hand_rest[0], hand_wind[0], wind); hy_t = _lerp(hand_rest[1], hand_wind[1], wind)
        axe_ang = _lerp(-0.28, -1.42, wind)
    elif strike > 0:
        k = ease_io(1.0 - strike)
        hx_t = _lerp(hand_hit[0], hand_rest[0], k); hy_t = _lerp(hand_hit[1], hand_rest[1], k)
        axe_ang = _lerp(0.82, -0.28, k)
    else:
        hx_t, hy_t = hand_rest; axe_ang = -0.28
    # khi bị gãy: giật lùi, hai tay đưa lên nhìn mảnh rìu
    if not pre_break:
        if broken_phase:
            insp = ease_io(seg(lt, S04_BREAK + 0.35, S04_REBUILD - 0.45))
            hx_t = _lerp(11.0, 10.5, insp) + 2.6 * math.sin(lt * 2.6) * inspect
            hy_t = _lerp(-50.0, -41.0, insp)
            axe_ang = _lerp(0.35, 0.95, insp) + 0.22 * math.sin(lt * 3.4) * inspect
        elif rebuild_phase:
            rw = ease_out(seg(lt, S04_REBUILD, S04_REBUILD + 0.5))
            hx_t = 7.5 + 2.2 * math.sin(lt * 9.0); hy_t = -35.0 + 2.0 * math.cos(lt * 8.0)
            hand_far_rebuild = True
        else:
            hx_t = 11.5 + 1.2 * math.sin(lt * 3.0) + 1.5 * rebound
            hy_t = -47.0 - 5.0 * stand_up - 3.0 * rebound + 1.5 * math.sin(ph * 2) * walk_away
            axe_ang = -0.48 + 0.08 * math.sin(lt * 3.2) - 0.10 * walk_away
    # tay xa
    hand_far_x, hand_far_y = -3.8, -38.0
    if broken_phase:
        hand_far_x, hand_far_y = -4.5 + 2.0 * math.sin(lt * 2.2), -40.0 - 3.0 * inspect
    elif rebuild_phase:
        hand_far_x = 1.5 - 2.0 * math.sin(lt * 9.0); hand_far_y = -35.5 - 2.0 * math.cos(lt * 8.0)

    crouch = (0.9 + 2.2 * (wind + strike) + 4.4 * rebuild_k * (1 - stand_up) + 2.0 * reel + 0.7 * abs(math.sin(ph)) * walk_away)
    lean = 0.06 + 0.06 * wind - 0.22 * strike + 0.10 * rebuild_k * (1 - stand_up) - 0.16 * reel + 0.03 * walk_away
    bob = 0.45 * math.sin(t * 2.8) - 1.8 * rebound - 0.8 * abs(math.sin(ph)) * walk_away
    foot_near = (2.8 + 1.8 * (wind + strike) + 4.0 * math.sin(ph) * walk_away, -2.4 * max(0.0, math.cos(ph)) * walk_away)
    foot_far = (-2.8 - 1.5 * (wind + strike) - 4.0 * math.sin(ph) * walk_away, -2.4 * max(0.0, -math.cos(ph)) * walk_away)

    if pre_break:
        expr = "determined" if lt > 0.5 else "worried"
    elif lt < S04_REBUILD:
        expr = "surprised" if lt < S04_BREAK + 0.8 else ("worried" if lt < S04_BREAK + 2.0 else "tired")
    elif lt < S04_REPAIRED:
        expr = "determined"
    else:
        expr = "excited" if lt < S04_REPAIRED + 1.0 else "happy"

    pp = pose(x=vx, y=vy, s=vs, facing=1, crouch=crouch, lean=lean, bob=bob,
              head_tilt=(0.06 * wind - 0.10 * strike) + (0.10 * inspect if broken_phase else 0.0) + (0.08 * rebuild_k if rebuild_phase else 0.0) - 0.10 * stand_up,
              gaze=(0.62 - 0.12 * strike, 0.18 + 0.25 * inspect + 0.20 * rebuild_k),
              foot_near=foot_near, foot_far=foot_far,
              hand_near=(hx_t, hy_t), hand_far=(hand_far_x, hand_far_y),
              cloak=(-0.5 * math.sin(lt * 2.1) + 1.2 * reel * math.sin(lt * 26.0) - 1.1 * math.sin(ph + 0.5) * walk_away),
              hair=(-0.25 * math.sin(lt * 2.4) + 0.9 * reel - 0.5 * math.sin(ph + 0.4) * walk_away))
    anchors = RIG.draw(ctx, pp, expr=expr)

    # --- công cụ trong tay + ngón tay nắm chặt
    if pre_break:
        _tool_in_hand(ctx, anchors, "axe", ang=axe_ang, ts=2.08, broken=False, seed=14)
    elif broken_phase and lt < S04_REBUILD - 0.55:
        # cầm mảnh rìu gãy (cán + lưỡi lệch) xem xét
        _tool_in_hand(ctx, anchors, "axe", ang=axe_ang, ts=2.08, broken=True, seed=14)
    elif rebuild_phase:
        # đang ghép cán mới + lưỡi đá + buộc dây (vẽ giữa hai bàn tay)
        hn = _u_anchor(ctx, anchors, "hand_near"); hf = _u_anchor(ctx, anchors, "hand_far")
        mk = ease_out(seg(lt, S04_REBUILD + 0.25, S04_REPAIRED - 0.25))
        mx, my = (hn[0] + hf[0]) * 0.5, (hn[1] + hf[1]) * 0.5 - 6
        ctx.save(); ctx.translate(mx, my); ctx.rotate(-0.42 + 0.10 * math.sin(lt * 7.0))
        # cán gỗ mới
        brush(ctx, [(0, 44), (1.5, 0), (0, -44)], 12.0, "ink", seed=611, amp=0.7, pass2=False, spacing=4)
        brush(ctx, [(0, 43), (1.5, 0), (0, -43)], 7.2, K.mix("umber", "umber_dk", 0.22), seed=611, amp=0.7, pass2=False, spacing=4)
        K.hatch(ctx, [(-3, 38), (3, 38), (3, -36), (-3, -36)], angle=0, spacing=9, width=1.2, color="ink", seed=612, alpha=0.55, amp=0.4)
        # lưỡi đá trượt vào
        if mk > 0.08:
            bxx = (1 - ease_out(mk)) * 54.0
            ctx.save(); ctx.translate(bxx, 0); ctx.rotate(0.24)
            shape(ctx, [(0, -42), (26, -52), (31, -28), (2, -22)], PAL["ink_fade"], "ink", 2.8, seed=614, amp=0.5)
            brush(ctx, [(23, -48), (29, -30)], 2.8, PAL["paper_lt"], seed=615, amp=0.3, pass2=False, spacing=2.6)
            ctx.restore()
        # dây buộc chữ X hiện dần
        lash = seg(lt, S04_REBUILD + 0.95, S04_REPAIRED - 0.15)
        if lash > 0.04:
            for kk, (a0, b0, a1, b1) in enumerate([(-13, -34, 15, -22), (-13, -22, 15, -34)]):
                uu = ease_out(lash)
                p0 = (a0, b0); p1 = (a0 + (a1 - a0) * uu, b0 + (b1 - b0) * uu)
                brush(ctx, [p0, p1], 5.2, "ink", seed=616 + kk, amp=0.5, pass2=False, taper_start=0.8, taper_end=0.8)
                brush(ctx, [p0, p1], 2.9, PAL["umber_lt"], seed=616 + kk, amp=0.5, pass2=False, taper_start=0.8, taper_end=0.8)
        ctx.restore()
        if lt > S04_REBUILD + 0.7:
            _sparks(ctx, mx + 10 * math.sin(lt * 9.0), my - 16, clamp(seg(lt, S04_REBUILD + 0.7, S04_REBUILD + 1.4)), seed=660, n=5, scale=0.8, cols=("fire_lt", "paper_lt"))
        if lt > S04_REBUILD + 1.55:
            _sparkle_twinkle(ctx, t, mx, my - 16, 62, 4, 20, 17, alpha=0.85 * seg(lt, S04_REBUILD + 1.55, S04_REPAIRED))
    elif repaired:
        _tool_in_hand(ctx, anchors, "axe", ang=axe_ang, ts=2.12, broken=False, seed=14)
        hn = _u_anchor(ctx, anchors, "hand_near")
        _sparkle_twinkle(ctx, t, hn[0] + 44, hn[1] - 46, 56, 4, 22, 7, alpha=0.9 * clamp(1.0 - seg(lt, S04_REPAIRED + 1.2, S04_REPAIRED + 2.4)))
        fu = (lt - S04_REPAIRED) / 0.72
        if 0.0 <= fu < 1.0:
            _soft_ring(ctx, hn[0] + 20, hn[1] - 24, fu, 46, 230, alpha=0.65)
            for k in range(2):
                uu = clamp(fu * 1.15 - k * 0.12)
                if 0.02 < uu < 1.0:
                    PR.pink_light_ring(ctx, hn[0] + 20, hn[1] - 24, 52 + 180 * ease_out(uu), t=t, alpha=0.5 * (1 - uu) ** 1.1)
            _sparks(ctx, hn[0] + 26, hn[1] - 26, clamp(fu * 1.25), seed=640, n=8, scale=1.05, cols=("fire_lt", "paper_lt"))
            PV3.sfx_text(ctx, "CỐP!", hn[0] + 72, hn[1] - 128, 92, "paper_lt", "ink", rot=0.11,
                         alpha=clamp(2.6 * (1 - fu)), scale=1.16 - 0.34 * min(1.0, fu * 3.0), seed=16)

    # --- rìu gãy rơi trên nền đất sau khi Vối bỏ xuống
    if lt >= S04_REBUILD - 0.58:
        lay = ease_out(seg(lt, S04_REBUILD - 0.58, S04_REBUILD - 0.15))
        P2.axe(ctx, 404, _lerp(1200, 1348, lay), s=1.95, ang=1.18, broken=True, seed=14)
    # --- mảnh dằm gỗ khi rìu gãy
    bu2 = (lt - S04_BREAK) / 0.82
    if 0.0 <= bu2 < 1.0:
        hn = _u_anchor(ctx, anchors, "hand_near")
        if lt < S04_REBUILD:
            _debris(ctx, hn[0] + 14, hn[1] - 16, bu2, n=9, seed=640, spread=190, up=130, gravity=90,
                    cols=("umber_lt", "paper_sh", "umber", "sage"), len_s=26)

    # --- hiệu ứng từng nhát chặt: dăm gỗ, lá kim, CỐP!, vòng sáng
    for k, th in enumerate(S04_CHOPS):
        u = (lt - th) / 0.52
        if 0.0 <= u < 1.0:
            # điểm chạm trên thân cây
            ca, sa = math.cos(fall_ang), math.sin(fall_ang)
            lx0, ly0 = -6.5, -40.0 - k * 8.5
            tx = tree_x + (lx0 * ca - ly0 * sa) * tree_s
            ty = tree_y + (lx0 * sa + ly0 * ca) * tree_s
            _soft_ring(ctx, tx + 4, ty, u, 44, 180, alpha=0.62)
            _sparks(ctx, tx, ty, clamp(u * 1.35), seed=500 + k, n=7, scale=0.95, cols=("umber_lt", "paper_sh", "fire_lt"))
            _debris(ctx, tx - 4, ty, u, n=6, seed=530 + k * 11, spread=150, up=96, gravity=58,
                    cols=("umber_lt", "paper_sh", "sage_dk", "sage"), len_s=24)
            PV3.sfx_text(ctx, "CỐP!", tx + 20, ty - 126 - k * 6, 86, "paper_lt", "ink", rot=0.09 * (1 if k % 2 else -1),
                         alpha=clamp(2.5 * (1 - u)), scale=1.08 - 0.28 * u, seed=200 + k)
            # bụi giấy bay ra
            _dust(ctx, tx, ty + 22, u, n=3, spread=54, up=24, size=9, seed=520 + k, alpha=0.45)

    # --- RẮC! khi rìu gãy
    bu = (lt - S04_BREAK) / 0.78
    if 0.0 <= bu < 1.0:
        hn = _u_anchor(ctx, anchors, "hand_near")
        PV3.sfx_text(ctx, "RẮC!", hn[0] + 14, hn[1] - 148, 112, "fire_lt", "ink", rot=-0.13,
                     alpha=clamp(2.7 * (1 - bu)), scale=1.28 - 0.34 * ease_out(min(1.0, bu * 3.0)), seed=300)
        for k in range(2):
            uu = clamp(bu * 1.15 - k * 0.12)
            if 0.02 < uu < 1.0:
                PR.pink_light_ring(ctx, hn[0] + 12, hn[1] - 22, 70 + 240 * ease_out(uu), t=t, alpha=0.58 * (1 - uu) ** 1.1)
        _sparks(ctx, hn[0] + 8, hn[1] - 18, clamp(bu * 1.4), seed=630, n=9, scale=1.1, cols=("fire_lt", "paper_lt", "umber_lt"))

    # --- lớp cỏ tiền cảnh + cành lá + vignette
    _front_grass(ctx, t, 1510, 1.15, 93, 2, 8)
    _fg_branch(ctx, t, -1, 556, 49, 0.84)
    vignette(ctx, 0.17, col=(0.22, 0.14, 0.08))
    end_zoom(ctx)

# ================================================================ S05 — ĐỒNG CỎ & HỐ NƯỚC ĐÀN ẾCH (31.25–37.42)
def _flowers(ctx, t, specs, alpha=0.95):
    for (x, y, s, col, seed) in specs:
        sw = math.sin(t * 1.8 + seed * 0.7) * 3.0 * s * 0.25
        K.brush(ctx, [(x, y), (x + sw * 0.4, y - 15 * s), (x + sw, y - 28 * s)], 2.4 * s * 0.55, "sage_dk",
                seed=seed, amp=0.5, alpha=alpha, taper_start=0.85, taper_end=0.4, pass2=False, spacing=4)
        fx, fy = x + sw, y - 28 * s
        for k in range(5):
            a = k * TAU / 5 + seed * 0.3
            K.blob(ctx, fx + math.cos(a) * 5.2 * s * 0.5, fy + math.sin(a) * 5.2 * s * 0.5, 3.6 * s * 0.5,
                   col, seed=seed + 10 + k, points=6, amp=0.6, alpha=alpha)
        K.blob(ctx, fx, fy, 2.5 * s * 0.5, "fire_lt", seed=seed + 20, points=6, amp=0.3, alpha=alpha)

def _butterflies(ctx, t, specs):
    for (bx, by, col, seed, amp) in specs:
        px = bx + amp * math.sin(t * 0.9 + seed * 1.3)
        py = by + amp * 0.42 * math.sin(t * 1.7 + seed * 0.8) - 10 * math.cos(t * 0.7 + seed)
        fl = abs(math.sin(t * 9.5 + seed * 2.1))
        for sgn in (-1, 1):
            K.blob(ctx, px + sgn * (7.0 * fl + 2.0), py - 3.0, 8.0 + 3.5 * fl, col, seed=seed + (sgn + 2) * 3,
                   points=7, amp=1.4, alpha=0.92, sx=0.95, sy=0.72)
            K.blob(ctx, px + sgn * (5.0 * fl + 1.5), py + 4.5, 5.5 + 2.0 * fl, "paper_lt", seed=seed + 30 + sgn,
                   points=6, amp=0.8, alpha=0.55, sx=0.9, sy=0.65)
        K.brush(ctx, [(px, py - 7), (px, py + 7)], 2.2, "ink", seed=seed + 40, amp=0.3, pass2=False, spacing=4)

def _draw_drop_item(ctx, kind, x, y, ang, scale=1.0, seed=0, t=0.0):
    if kind == "axe":
        P2.axe(ctx, x, y, s=1.95 * scale, ang=ang, seed=14)
    elif kind == "grass":
        ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(scale, scale)
        for i in range(5):
            bx = (i - 2) * 4.0
            K.brush(ctx, [(bx, 22), (bx * 1.2, 0), (bx * 1.5 + 4 * math.sin(i), -22)], 6.2, "ink", seed=700 + i,
                    amp=0.5, taper_start=0.8, taper_end=0.2, pass2=False, spacing=4)
            K.brush(ctx, [(bx, 21), (bx * 1.2, 0), (bx * 1.5 + 4 * math.sin(i), -21)], 3.4,
                    ("sage", "umber_lt", "sage_dk")[i % 3], seed=700 + i, amp=0.4, taper_start=0.8, taper_end=0.15,
                    pass2=False, spacing=4)
        K.brush(ctx, [(-11, 2), (0, 5), (11, 1)], 5.0, "ink", seed=712, amp=0.4, pass2=False, spacing=4)
        K.brush(ctx, [(-11, 2), (0, 5), (11, 1)], 2.8, PAL["umber"], seed=712, amp=0.4, pass2=False, spacing=4)
        ctx.restore()
    elif kind == "flint":
        PR.flint(ctx, x, y + 4, 3.1 * scale, seed=3, t=t, spark=True)
    elif kind == "twig":
        PR.twig(ctx, x, y + 3, 3.2 * scale, seed=5, t=t)
    elif kind == "cone":
        P2.pine_cone(ctx, x, y, 2.2 * scale, seed=31 + seed)
    else:
        PR.pebble(ctx, x, y, 3.2 * scale, seed=50 + seed)

def s05_meadow_frogs(ctx, lt, dur, t):
    pan = ease_io(seg(lt, 0.0, dur))
    begin_zoom(ctx, 1.02 + 0.018 * pan, 555, 1110)
    _bg_meadow(ctx, t, dusk=0.14, seed=33)
    _sun(ctx, 862, 338, 450, 0.24 + 0.03 * math.sin(t * 1.1))
    _clouds(ctx, t, 242, 0.28, 18, 7.0, 4)
    _birds(ctx, t, 410, 4, 0.40, 8)
    _far_pines(ctx, t, 996, 0.52, specs=[(-12, 1.9, 31), (146, 1.55, 32), (936, 1.8, 33), (1090, 2.0, 34)], seed=350)
    # đàn bò xa trên đồi
    for k, (cx, cy, sc) in enumerate([(228, 1066, 2.1), (344, 1044, 1.85), (468, 1072, 2.0), (586, 1052, 1.75)]):
        P2.cow_distant(ctx, cx + 5 * math.sin(t * 0.3 + k), cy, s=sc, seed=110 + k * 5, tone=0.32, grazing=True)
    _grass_back(ctx, t, 1336, 1, 86, 8, 0.9)
    # hố nước lớn giữa đồng
    P2.pond_edge(ctx, 744, 1300, s=3.45, t=t, ripple=0.8, seed=90)
    for (gx, gy, sd, sgn) in [(560, 1338, 301, -1), (944, 1342, 302, 1), (650, 1352, 303, 1)]:
        PV3.tall_grass(ctx, gx, gy, h=0.86, seed=sd, t=t, n=5, alpha=0.95, tone=1, lean=sgn * 0.22)
    _flowers(ctx, t, [(588, 1260, 1.35, "fire_lt", 51), (640, 1246, 1.2, "paper_lt", 52), (922, 1384, 1.5, "fire_lt", 53),
                      (272, 1352, 1.4, "paper_lt", 54), (824, 1412, 1.35, "red", 55)], alpha=0.92)
    # 3 chú ếch béo ngồi quanh hố + 1 con nhảy ùm xuống nước
    frog_specs = [(660, 1298, 2.75, 71), (748, 1282, 2.95, 73), (834, 1300, 2.8, 75)]
    for k, (fx, fy, fs, sd) in enumerate(frog_specs):
        hop = 0.10 + 0.16 * abs(math.sin(t * 2.0 + k * 1.3))
        P2.frog(ctx, fx + 3 * math.sin(t * 1.3 + k), fy, s=fs, facing=-1 if k != 1 else 1,
                hop=hop, tongue=0.0, seed=sd)
    # con thứ tư nhảy ùm vào hố ở rel 3.62
    jump_u = seg(lt, 3.45, 4.02)
    if jump_u < 1.0:
        jx = _lerp(892.0, 944.0, ease_io(jump_u))
        jy = _lerp(1318.0, 1304.0, jump_u) - 86.0 * math.sin(math.pi * jump_u)
        ctx.save(); ctx.translate(jx, jy); ctx.rotate(-0.35 * math.sin(math.pi * jump_u))
        P2.frog(ctx, 0, 0, s=2.5, facing=-1, hop=0.0, tongue=0.0, seed=77)
        ctx.restore()
    elif jump_u < 1.36:
        _water_splash(ctx, 944, 1306, clamp((lt - 4.02) / 0.9), s=1.25, seed=720 + 0)
    else:
        # ếch nổi lên trong hố
        P2.frog(ctx, 934, 1310, s=2.35, facing=-1, hop=0.14 * abs(math.sin(t * 2.4)), tongue=0.0, seed=77)

    # --- Vối đi vào từ trái, phát hiện đàn ếch rồi phấn khích
    walk = ease_out(seg(lt, 0.0, 2.0))
    arrive = ease_io(seg(lt, 2.0, 2.35))
    point = ease_io(seg(lt, 2.35, 2.85))
    excited = ease_io(seg(lt, 4.52, 4.95))
    jump = bump(lt, 4.62, 5.12) + 0.7 * bump(lt, 5.42, 5.86)
    ph = lt * 9.8 * (1.0 - 0.3 * arrive)
    vx = 92.0 + 262.0 * walk + 6.0 * math.sin(t * 2.2) * arrive
    vy, vs = 1278.0, 3.82
    stride = max(0.0, 1.0 - ease_io(seg(lt, 1.85, 2.25)))
    hn_x = 5.0 + 4.0 * point + 2.0 * excited + 0.6 * math.sin(t * 2.4) * arrive
    hn_y = _lerp(-38.0, -51.0, point) - 4.0 * excited + 1.2 * math.sin(ph * 2) * stride
    hf_x = -3.5 - 2.6 * excited - 2.0 * jump
    hf_y = _lerp(-38.0, -42.0, excited) - 8.0 * excited - 5.0 * jump
    pp = pose(x=vx, y=vy, s=vs, facing=1,
              crouch=0.9 + 1.6 * jump + 0.5 * point,
              lean=0.07 + 0.08 * walk * stride + 0.03 * excited - 0.02 * jump,
              bob=0.5 * math.sin(t * 2.6) - 1.8 * jump + 0.9 * abs(math.sin(ph)) * stride,
              head_tilt=-0.05 * point + 0.05 * excited - 0.04 * jump,
              gaze=(0.42 + 0.30 * point + 0.08 * excited, 0.12 - 0.10 * excited),
              foot_near=(2.8 + 4.4 * math.sin(ph) * stride, -2.8 * max(0.0, math.cos(ph)) * stride),
              foot_far=(-2.8 - 4.4 * math.sin(ph) * stride, -2.8 * max(0.0, -math.cos(ph)) * stride),
              hand_near=(hn_x, hn_y), hand_far=(hf_x, hf_y),
              cloak=-0.7 * math.sin(lt * 2.2) - 1.2 * math.sin(ph + 0.5) * stride,
              hair=-0.5 * math.sin(ph + 0.4) * stride)
    expr = "hopeful" if lt < 2.25 else ("surprised" if lt < 3.1 else ("happy" if lt < 4.55 else "excited"))
    RIG.draw(ctx, pp, expr=expr)
    if excited > 0.1:
        _sparkle_twinkle(ctx, t, vx + 12, vy - 250, 86, 4, 20, 9, alpha=0.8 * excited)
    if 4.55 <= lt < 6.2:
        # bụi giấy nhỏ khi Vối nhún nhảy vì đói
        _dust(ctx, vx, vy + 4, seg(lt, 4.62, 5.12), n=4, spread=46, up=18, size=9, seed=470, alpha=0.42)
        _dust(ctx, vx, vy + 4, seg(lt, 5.42, 5.9), n=3, spread=38, up=15, size=8, seed=474, alpha=0.36)

    _butterflies(ctx, t, [(370, 1080, "fire_lt", 3, 40), (900, 960, "paper_lt", 8, 34), (250, 900, "fire", 12, 30)])
    _motes(ctx, t, 150, 1000, 640, 1300, 8, "fire_lt", 0.45, 74)
    _front_grass(ctx, t, 1510, 1.14, 96, 2, 8)
    _flowers(ctx, t, [(112, 1528, 1.9, "fire_lt", 56), (470, 1540, 1.75, "paper_lt", 57), (1004, 1534, 1.85, "red", 58)], alpha=0.96)
    _fg_branch(ctx, t, 1, 552, 45, 0.84)
    vignette(ctx, 0.15, col=(0.24, 0.16, 0.10))
    end_zoom(ctx)


# ================================================================ S06 — BẦY ẾCH PHỤC KÍCH & RÚNG ĐỒ (37.42–48.5)
# L11: vừa chạm con ếch → cả bầy nhảy xổ ra. L12: lưỡi quật văng đồ. L13: Vối đau đớn, mất hết đồ.
def s06_frogs_ambush_drop(ctx, lt, dur, t):
    sh_env = sum(bump(lt, b - 0.03, b + 0.34) for b in S06_BITES) + 0.6 * bump(lt, 1.55, 1.92)
    shx = math.sin(t * 68.0) * 7.0 * sh_env
    shy = math.cos(t * 61.0) * 4.2 * sh_env
    begin_zoom(ctx, 1.025 + 0.012 * ease_io(seg(lt, 2.0, dur)), 540, 1120, dx=shx, dy=shy)
    _bg_meadow(ctx, t, dusk=0.20, seed=34)
    _sun(ctx, 812, 356, 430, 0.20 + 0.03 * math.sin(t * 1.2))
    _clouds(ctx, t, 246, 0.25, 19, 6.5, 3)
    _birds(ctx, t, 412, 3, 0.38, 10)
    _far_pines(ctx, t, 1002, 0.52, specs=[(-10, 1.9, 41), (140, 1.55, 42), (988, 1.8, 43), (1128, 2.05, 44)], seed=360)
    _grass_back(ctx, t, 1336, 1, 87, 8, 0.9)
    P2.pond_edge(ctx, 842, 1304, s=3.05, t=t, ripple=0.65, seed=90)
    for (gx, gy, sd, sgn) in [(660, 1340, 311, -1), (998, 1344, 312, 1)]:
        PV3.tall_grass(ctx, gx, gy, h=0.86, seed=sd, t=t, n=5, alpha=0.95, tone=1, lean=sgn * 0.22)
    _flowers(ctx, t, [(240, 1338, 1.4, "fire_lt", 61), (932, 1372, 1.45, "paper_lt", 62), (620, 1352, 1.25, "fire_lt", 63)], alpha=0.9)

    # --- Vối: với tay chạm ếch → bị quật lưỡi liên tiếp → lục túi trống rỗng
    reach_in = ease_io(seg(lt, 0.0, 0.45))
    guard = ease_io(seg(lt, 1.12, 1.62))
    reach = reach_in * (1.0 - guard)
    flinch = sum(bump(lt, b - 0.04, b + 0.44) for b in S06_BITES)
    knock = sum(bump(lt, b, b + 0.40) for b in S06_BITES)
    panic = ease_io(seg(lt, 6.35, 7.35))
    tremble = math.sin(t * 34.0) * flinch
    vx = 430.0 - 17.0 * knock + 0.8 * tremble
    vy, vs = 1276.0, 3.9

    hnx = _lerp(_lerp(8.5, 21.5, reach), 7.6 + 2.4 * math.sin(t * 27.0) * flinch, guard)
    hny = _lerp(_lerp(-42.0, -40.5, reach), -50.0 - 4.0 * flinch, guard)
    hfx = _lerp(-3.6, -2.2, guard)
    hfy = _lerp(-38.0, -48.0 - 3.0 * flinch, guard)
    if panic > 0.01:
        pat_nx = 2.4 + 2.4 * math.sin(t * 9.2); pat_ny = -34.0 + 2.2 * math.cos(t * 8.1)
        pat_fx = -7.2 + 2.2 * math.sin(t * 8.6 + 1.0); pat_fy = -34.5 + 2.0 * math.cos(t * 7.7)
        hnx = _lerp(hnx, pat_nx, panic); hny = _lerp(hny, pat_ny, panic)
        hfx = _lerp(hfx, pat_fx, panic); hfy = _lerp(hfy, pat_fy, panic)

    crouch = 2.2 + 2.0 * reach + 0.8 * guard + 4.2 * flinch + 1.2 * panic + 0.6 * abs(math.sin(t * 6.0)) * panic
    lean = 0.15 * reach + 0.04 * guard - 0.25 * flinch + 0.05 * math.sin(t * 7.0) * panic
    bob = 0.5 * math.sin(t * 2.8) - 2.3 * flinch + 0.8 * abs(math.sin(t * 8.0)) * panic
    pp = pose(x=vx, y=vy, s=vs, facing=1, crouch=crouch, lean=lean, bob=bob,
              head_tilt=(-0.05 * reach - 0.16 * flinch + 0.06 * math.sin(t * 9.0) * panic),
              gaze=(0.70 * reach + 0.10 * guard - 0.10 * flinch, 0.05 - 0.16 * flinch + 0.42 * panic),
              foot_near=(2.8 + 1.4 * flinch + 1.0 * reach, 0), foot_far=(-2.8 - 1.2 * flinch, 0),
              hand_near=(hnx, hny), hand_far=(hfx, hfy),
              cloak=-0.6 * math.sin(lt * 2.2) + 1.4 * flinch * math.sin(lt * 30.0),
              hair=-0.3 * math.sin(lt * 2.4) + 0.9 * flinch)
    if lt < 1.05:
        expr = "hopeful"
    elif lt < 7.25:
        expr = "scared"
    else:
        expr = "worried"
    anchors = RIG.draw(ctx, pp, expr=expr)

    # --- cây rìu mới trong tay tới khi bị quật văng ở cú đầu
    if lt < S06_BITES[0] - 0.02:
        ax_ang = 0.58 + 0.08 * math.sin(t * 2.6) + 0.10 * reach
        _tool_in_hand(ctx, anchors, "axe", ang=ax_ang, ts=2.05, broken=False, seed=14)

    # --- con ếch mồi bị chạm → nhảy vọt đi
    bait_u = seg(lt, 1.02, 1.50)
    if lt < 1.50:
        if bait_u <= 0.0:
            bx, by, brot = 568.0, 1302.0, 0.0
        else:
            bx = _lerp(568.0, 772.0, bait_u)
            by = 1302.0 - 96.0 * math.sin(math.pi * bait_u)
            brot = -0.38 * math.sin(math.pi * bait_u)
        ctx.save(); ctx.translate(bx, by); ctx.rotate(brot)
        P2.frog(ctx, 0, 0, s=2.65, facing=-1, hop=0.15 * abs(math.sin(t * 3.2)) * (1 - bait_u), tongue=0.0, seed=79)
        ctx.restore()

    # --- bầy ếch phục kích: nhảy xổ ra từ hố nước, rướn người quật lưỡi đúng nhịp BITE_TIMES
    attack = [(612.0, 1308.0, 3.05, 81), (668.0, 1328.0, 3.16, 83), (724.0, 1306.0, 3.10, 85)]
    for k, (fx, fy, fs, sd) in enumerate(attack):
        bt = S06_BITES[k]
        tu = (lt - (bt - 0.42)) / 0.84
        tongue = math.sin(math.pi * tu) ** 0.78 if 0.0 < tu < 1.0 else 0.0
        ent = ease_out(seg(lt, 0.98 + k * 0.07, 1.64 + k * 0.07))
        if ent <= 0.0:
            continue
        if ent < 1.0:
            sx0, sy0 = 846.0 + k * 28.0, 1318.0 + k * 3.0
            x = _lerp(sx0, fx, ent); y = _lerp(sy0, fy, ent) - 112.0 * math.sin(math.pi * ent)
            ctx.save(); ctx.translate(x, y); ctx.rotate(-0.25 * math.sin(math.pi * ent))
            P2.frog(ctx, 0, 0, s=fs * 0.92, facing=-1, hop=0.0, tongue=0.0, seed=sd)
            ctx.restore()
        else:
            land_u = (lt - (1.64 + k * 0.07)) / 0.46
            if 0.0 <= land_u < 1.0:
                _dust(ctx, fx - 16, fy + 2, land_u, n=3, spread=46, up=20, size=9, seed=470 + k, alpha=0.45)
            rear = 0.47 * tongue
            bounce = 0.11 + 0.10 * abs(math.sin(t * 3.0 + k * 1.4)) * (1.0 - tongue)
            # hơi nhích tới trước khi quật lưỡi
            lunge = -22.0 * tongue
            ctx.save(); ctx.translate(fx + lunge, fy); ctx.rotate(rear)
            P2.frog(ctx, 0, 0, s=fs, facing=-1, hop=bounce, tongue=tongue, seed=sd)
            ctx.restore()
            if tongue > 0.22:
                # vệt tốc độ theo lưỡi
                for j in range(2):
                    aa = 0.50 + 0.10 * j
                    tx0 = fx + lunge - math.cos(aa) * (60 + 40 * j)
                    ty0 = fy - 6 - math.sin(aa) * (60 + 40 * j)
                    K.brush(ctx, [(tx0, ty0), (tx0 + 28 * math.cos(aa), ty0 + 28 * math.sin(aa))], 3.0, "paper_lt",
                            seed=480 + k * 3 + j, amp=1.2, alpha=0.35 * tongue, taper_start=0.2, taper_end=0.6, pass2=False, spacing=5)

    # --- đồ đạc bị quật văng lả tả
    scatter = [
        ("axe",   S06_BITES[0], (414.0 + 11 * vs, 1276.0 - 46 * vs), (250.0, 1354.0), 0.86, 1.22, 1.00, 0),
        ("grass", S06_BITES[1], (430.0 + 3 * vs,  1276.0 - 36 * vs), (322.0, 1364.0), 0.78, -0.35, 1.04, 1),
        ("flint", S06_BITES[1], (430.0 + 2 * vs,  1276.0 - 34 * vs), (408.0, 1378.0), 0.84, 0.25, 1.00, 2),
        ("twig",  S06_BITES[2], (430.0 - 3 * vs,  1276.0 - 38 * vs), (184.0, 1374.0), 0.92, -0.55, 1.08, 3),
        ("cone",  S06_BITES[2], (430.0 + 1 * vs,  1276.0 - 36 * vs), (474.0, 1382.0), 0.82, 0.65, 1.08, 4),
    ]
    for (kind, th, p0, p1, fl_dur, ang_land, sc, sd) in scatter:
        fu = (lt - th) / fl_dur
        if fu < 0.0:
            continue
        if fu < 1.0:
            u = ease_out(fu)
            x = _lerp(p0[0], p1[0], u)
            y = _lerp(p0[1], p1[1], u) - 195.0 * math.sin(math.pi * fu) * (0.65 + 0.35 * (1 - fu))
            ang = ang_land + (1.0 - fu) * 6.8 * (1 if sd % 2 else -1)
            _draw_drop_item(ctx, kind, x, y, ang, sc, sd, t)
        else:
            _draw_drop_item(ctx, kind, p1[0], p1[1], ang_land, sc, sd, t)
            lu = (lt - (th + fl_dur)) / 0.42
            if 0.0 <= lu < 1.0:
                _dust(ctx, p1[0], p1[1] + 1, lu, n=3, spread=30, up=14, size=7, seed=520 + sd * 7, alpha=0.42)

    # --- BỐP! + vòng va chạm + red hit flash theo từng cú lưỡi
    for k, bt in enumerate(S06_BITES):
        u = (lt - bt) / 0.52
        if 0.0 <= u < 1.0:
            ix, iy = vx + 12.0, vy - 170.0
            _soft_ring(ctx, ix, iy, u, 54, 210, alpha=0.64)
            for j in range(2):
                uu = clamp(u * 1.15 - j * 0.12)
                if 0.02 < uu < 1.0:
                    PR.pink_light_ring(ctx, ix, iy, 58 + 200 * ease_out(uu), t=t, alpha=0.52 * (1 - uu) ** 1.1)
            _sparks(ctx, ix + 10, iy, clamp(u * 1.35), seed=560 + k * 5, n=8, scale=1.0, cols=("fire_lt", "paper_lt"))
            PV3.sfx_text(ctx, "BỐP!", vx + 78, 944 - k * 14, 104, "fire_lt", "ink", rot=-0.11 + 0.12 * k,
                         alpha=clamp(2.6 * (1 - u)), scale=1.24 - 0.36 * ease_out(min(1.0, u * 3.0)), seed=400 + k)
            # giật mình: lá cây/bụi bay lên
            _debris(ctx, vx - 30, vy - 6, u, n=5, seed=580 + k * 9, spread=110, up=70, gravity=50,
                    cols=("sage", "sage_dk", "umber_lt"), len_s=20)

    # --- mồ hôi, sao xẹt & biểu cảm sau đòn
    if lt > 1.4:
        _sweat(ctx, vx - 34, vy - 236, t, n=2, alpha=0.55 + 0.35 * flinch, seed=906, spread=16)
    if lt > 7.2:
        st = seg(lt, 7.25, 7.65)
        if 0.02 < st < 1.0:
            PV3.dizzy_stars(ctx, vx - 6, vy - 258, t=t, k=st * 0.75, rx=74, ry=19, s=1.05, n=3)
    _hit_vignette(ctx, lt, [b - 0.03 for b in S06_BITES], dur=0.46, strength=0.85)
    _front_grass(ctx, t, 1510, 1.15, 97, 2, 8)
    _fg_branch(ctx, t, -1, 548, 51, 0.82)
    vignette(ctx, 0.18, col=(0.24, 0.15, 0.10))
    end_zoom(ctx)

# ================================================================ S07 — NÉ ĐÒN & THU CHÂN ẾCH (48.5–53.99)
# L14: Vối né cú thè lưỡi, vung tay hạ gọn hai con rồi gom chiến lợi phẩm. (Không đeo ba lô.)
def s07_dodge_collect_legs(ctx, lt, dur, t):
    S07_HITS = [1.86, 2.78]
    sh_env = bump(lt, S07_HITS[0] - 0.02, S07_HITS[0] + 0.26) + bump(lt, S07_HITS[1] - 0.02, S07_HITS[1] + 0.26)
    shx = math.sin(t * 64.0) * 5.0 * sh_env
    shy = math.cos(t * 57.0) * 3.0 * sh_env
    pan = ease_io(seg(lt, 0.0, dur))
    begin_zoom(ctx, 1.03 + 0.02 * pan, 548, 1108, dx=shx, dy=shy)
    _bg_meadow(ctx, t, dusk=0.28, seed=35)
    _sun(ctx, 838, 352, 420, 0.20 + 0.03 * math.sin(t * 1.1))
    _clouds(ctx, t, 244, 0.26, 17, 7.0, 4)
    _birds(ctx, t, 414, 3, 0.38, 12)
    _far_pines(ctx, t, 998, 0.52, specs=[(-12, 1.9, 51), (140, 1.55, 52), (326, 1.8, 53), (978, 1.85, 54), (1120, 2.05, 55)], seed=370)
    _grass_back(ctx, t, 1336, 1, 88, 8, 0.9)
    P2.pond_edge(ctx, 874, 1312, s=2.7, t=t, ripple=0.55, seed=90)
    for (gx, gy, sd, sgn) in [(690, 1344, 321, -1), (1008, 1350, 322, 1)]:
        PV3.tall_grass(ctx, gx, gy, h=0.86, seed=sd, t=t, n=5, alpha=0.95, tone=1, lean=sgn * 0.22)
    _flowers(ctx, t, [(212, 1340, 1.35, "fire_lt", 66), (930, 1382, 1.45, "paper_lt", 67), (562, 1352, 1.2, "red", 68)], alpha=0.9)

    # ---- trạng thái & pose Vối
    duck = ease_io(seg(lt, 0.62, 0.84)) * (1.0 - ease_io(seg(lt, 1.20, 1.48)))
    wind, strike, hit_idx = _hit_windows(lt, S07_HITS, pre=0.34, post=0.22)
    reach_ground = ease_io(seg(lt, 3.82, 4.22))
    rise_loot = ease_io(seg(lt, 4.26, 4.70))
    show = ease_io(seg(lt, 4.78, 5.14))
    cheer = ease_out(seg(lt, 5.02, 5.48))
    walk_ph = lt * 9.6 * (1.0 - ease_io(seg(lt, 0.42, 0.72))) * (1.0 - ease_io(seg(lt, 4.72, 5.0)))
    vx = 350.0 + 44.0 * ease_out(seg(lt, 0.0, 0.55)) - 26.0 * ease_io(seg(lt, 3.55, 4.32)) + 20.0 * ease_io(seg(lt, 4.92, dur))
    vy, vs = 1278.0, 3.86
    if wind > 0:
        hnx = _lerp(9.0, 1.2, wind); hny = _lerp(-44.0, -55.0, wind); tool_ang = _lerp(-0.30, -1.40, wind)
    elif strike > 0:
        k = ease_io(1.0 - strike)
        hnx = _lerp(19.4, 9.0, k); hny = _lerp(-42.5, -44.0, k); tool_ang = _lerp(0.80, -0.30, k)
    else:
        hnx, hny = 9.0, -44.0; tool_ang = -0.30 + 0.05 * math.sin(t * 2.4)
    hnx = _lerp(hnx, 11.4, duck); hny = _lerp(hny, -36.5, duck); tool_ang = _lerp(tool_ang, 0.70, duck)
    if reach_ground > 0:
        hnx = _lerp(hnx, 12.2, reach_ground); hny = _lerp(hny, -25.5, reach_ground); tool_ang = _lerp(tool_ang, 0.20, reach_ground)
    if rise_loot > 0:
        hnx = _lerp(hnx, 9.4, rise_loot); hny = _lerp(hny, -45.0, rise_loot)
    if show > 0:
        hnx = _lerp(hnx, 10.6 + 1.2 * cheer, show)
        hny = _lerp(hny, -52.5 - 3.0 * cheer + 1.0 * math.sin(t * 3.0) * show, show)
        tool_ang = _lerp(tool_ang, -0.44 + 0.07 * math.sin(t * 2.8), show)
    hfx, hfy = -3.6, -38.0
    if duck > 0.05:
        hfx, hfy = _lerp(hfx, -2.6, duck), _lerp(hfy, -43.0, duck)
    if reach_ground > 0:
        hfx, hfy = _lerp(hfx, -6.4, reach_ground), _lerp(hfy, -27.0, reach_ground)
    if show > 0:
        hfx = _lerp(hfx, -5.6 - 1.6 * cheer, show)
        hfy = _lerp(hfy, -46.0 - 4.0 * cheer + 1.2 * math.sin(t * 3.2 + 1.0) * show, show)
    crouch = (1.2 + 7.4 * duck + 1.3 * (wind + strike) + 5.6 * reach_ground * (1.0 - rise_loot)
              - 1.3 * cheer + 0.6 * abs(math.sin(walk_ph)) * (1.0 - show))
    lean = (0.04 - 0.24 * duck + 0.12 * wind - 0.20 * strike + 0.16 * reach_ground * (1.0 - rise_loot)
            - 0.04 * show + 0.02 * math.sin(t * 2.6))
    bob = (0.5 * math.sin(t * 2.7) - 2.4 * bump(lt, 5.02, 5.42) + 0.9 * abs(math.sin(walk_ph)) * (1.0 - show)
           + 0.8 * abs(math.sin(t * 6.0)) * cheer)
    if lt < 1.56:
        expr = "scared" if duck > 0.35 else "determined"
    elif lt < 3.6:
        expr = "determined"
    elif lt < 4.82:
        expr = "worried" if reach_ground < 0.6 else "hopeful"
    elif lt < 5.66:
        expr = "excited"
    else:
        expr = "happy"
    gx = 0.60 + 0.12 * show - 0.08 * reach_ground * (1.0 - rise_loot)
    gy = 0.04 + 0.34 * reach_ground * (1.0 - rise_loot) - 0.10 * show
    pp = pose(x=vx, y=vy, s=vs, facing=1, crouch=crouch, lean=lean, bob=bob,
              head_tilt=(-0.10 * duck + 0.04 * wind - 0.06 * strike + 0.12 * reach_ground * (1.0 - rise_loot)
                         - 0.05 * show + 0.03 * math.sin(t * 2.2)),
              gaze=(gx, gy),
              foot_near=(2.8 + 1.6 * duck + 1.2 * (wind + strike) + 3.6 * math.sin(walk_ph) * (1 - show),
                         -2.4 * max(0.0, math.cos(walk_ph)) * (1 - show)),
              foot_far=(-2.8 - 1.4 * duck - 1.0 * (wind + strike) - 3.6 * math.sin(walk_ph) * (1 - show),
                        -2.4 * max(0.0, -math.cos(walk_ph)) * (1 - show)),
              hand_near=(hnx, hny), hand_far=(hfx, hfy),
              cloak=-0.6 * math.sin(lt * 2.2) - 1.2 * math.sin(walk_ph + 0.5) * (1 - show) + 1.0 * duck * math.sin(lt * 20.0),
              hair=-0.5 * math.sin(walk_ph + 0.4) * (1 - show) - 0.4 * duck)

    # ---- 2 chú ếch: thè lưỡi trượt, bị vụt bay lên bờ
    def _frog_atk(fx, fy, fs, sd, ts, te):
        tu = (lt - ts) / max(0.01, te - ts)
        tongue = math.sin(math.pi * tu) ** 0.78 if 0.0 < tu < 1.0 else 0.0
        rear = 0.44 * tongue
        bounce = 0.10 + 0.10 * abs(math.sin(t * 3.0 + sd)) * (1.0 - tongue)
        lunge = -20.0 * tongue
        ctx.save(); ctx.translate(fx + lunge, fy); ctx.rotate(rear)
        P2.frog(ctx, 0, 0, s=fs, facing=-1, hop=bounce, tongue=tongue, seed=sd)
        ctx.restore()

    fa = (726.0, 1316.0, 3.0, 91); A_TAIL = (900.0, 1348.0, 2.65, 2.5)
    if lt < S07_HITS[0]:
        _frog_atk(fa[0], fa[1], fa[2], fa[3], 0.70, 1.32)
    else:
        fu = (lt - S07_HITS[0]) / 0.72
        if fu < 1.0:
            u = ease_out(fu)
            x = _lerp(fa[0], A_TAIL[0], u); y = _lerp(fa[1], A_TAIL[1], u) - 136.0 * math.sin(math.pi * fu)
            ang = A_TAIL[3] * ease_out(min(1.0, fu * 1.25))
            _frog_knocked(ctx, x, y - 40.0 * fu, fa[2] * 0.94, ang, fa[3], t)
        else:
            _frog_knocked(ctx, A_TAIL[0], A_TAIL[1] - 40.0, fa[2] * 0.94, A_TAIL[3] + 0.05 * math.sin(t * 7.0), fa[3], t)
            lu = (lt - (S07_HITS[0] + 0.72)) / 0.42
            if 0.0 <= lu < 1.0:
                _dust(ctx, A_TAIL[0], A_TAIL[1] + 2, lu, n=4, spread=46, up=22, size=9, seed=472, alpha=0.5)
    fb = (700.0, 1324.0, 2.9, 93); B_TAIL = (954.0, 1364.0, 2.55, -2.45)
    if lt < S07_HITS[1]:
        if 1.42 <= lt < 2.14:
            hin = ease_io(seg(lt, 1.42, 2.12))
            x = _lerp(916.0, fb[0], hin); y = _lerp(1332.0, fb[1], hin) - 86.0 * math.sin(math.pi * hin)
            ctx.save(); ctx.translate(x, y); ctx.rotate(-0.22 * math.sin(math.pi * hin))
            P2.frog(ctx, 0, 0, s=fb[2], facing=-1, hop=0.0, tongue=0.0, seed=fb[3])
            ctx.restore()
        elif lt >= 2.14:
            _frog_atk(fb[0], fb[1], fb[2], fb[3], 2.10, 2.62)
    else:
        fu = (lt - S07_HITS[1]) / 0.70
        if fu < 1.0:
            u = ease_out(fu)
            x = _lerp(fb[0], B_TAIL[0], u); y = _lerp(fb[1], B_TAIL[1], u) - 128.0 * math.sin(math.pi * fu)
            ang = B_TAIL[3] * ease_out(min(1.0, fu * 1.25))
            _frog_knocked(ctx, x, y - 40.0 * fu, fb[2] * 0.94, ang, fb[3], t)
        else:
            _frog_knocked(ctx, B_TAIL[0], B_TAIL[1] - 40.0, fb[2] * 0.94, B_TAIL[3] + 0.05 * math.sin(t * 7.0 + 1.3), fb[3], t)
            lu = (lt - (S07_HITS[1] + 0.70)) / 0.42
            if 0.0 <= lu < 1.0:
                _dust(ctx, B_TAIL[0], B_TAIL[1] + 2, lu, n=4, spread=46, up=22, size=9, seed=476, alpha=0.5)

    # ---- chiến lợi phẩm văng về chân Vối (2 xiên chân ếch + búi cỏ), gom lúc 4.56
    loot = [("skewer", 2.92, 0.62, (A_TAIL[0], A_TAIL[1] - 60.0), (336.0, 1352.0), -0.25, 121),
            ("skewer", 3.02, 0.60, (B_TAIL[0], B_TAIL[1] - 60.0), (402.0, 1366.0), 0.18, 122),
            ("grass",  3.04, 0.64, (626.0, 1338.0), (474.0, 1364.0), 0.42, 131)]
    taken = lt >= 4.56
    if not taken:
        for (kind, t0, dd, p0, p1, ang_l, sd) in loot:
            fu = (lt - t0) / dd
            if fu < 0.0:
                continue
            if fu < 1.0:
                u = ease_out(fu)
                x = _lerp(p0[0], p1[0], u); y = _lerp(p0[1], p1[1], u) - 118.0 * math.sin(math.pi * fu)
                ang = ang_l + (1.0 - u) * 5.2
                if kind == "skewer":
                    P2.frog_leg_skewer(ctx, x, y, s=2.12, ang=ang, seed=sd, roasted=True)
                else:
                    _draw_drop_item(ctx, "grass", x, y, ang, 0.92, 1, t)
            else:
                if kind == "skewer":
                    P2.frog_leg_skewer(ctx, p1[0], p1[1], s=2.12, ang=ang_l, seed=sd, roasted=True)
                else:
                    _draw_drop_item(ctx, "grass", p1[0], p1[1], ang_l, 0.92, 1, t)
                lu = (lt - (t0 + dd)) / 0.36
                if 0.0 <= lu < 1.0:
                    _dust(ctx, p1[0], p1[1] + 2, lu, n=3, spread=26, up=12, size=7, seed=540 + sd % 17, alpha=0.42)

    # ---- nhân vật + công cụ cầm chặt (rìu → xiên chân ếch)
    anchors = RIG.draw(ctx, pp, expr=expr)
    if lt < 4.62:
        _tool_in_hand(ctx, anchors, "axe", ang=tool_ang, ts=2.06, seed=14)
    if lt >= 4.76:
        ks = 0.72 + 0.28 * show
        _skewers_in_hand(ctx, anchors, ang=tool_ang, seed=921, scale=ks, n=2, roasted=True)

    # ---- VFX: BỐP! mỗi cú vụt + tốc lực + bụi chân
    for k, th in enumerate(S07_HITS):
        u = (lt - th) / 0.46
        if 0.0 <= u < 1.0:
            ix = (628.0, 664.0)[k]; iy = 1216.0 + k * 10.0
            _soft_ring(ctx, ix, iy, u, 46, 190, alpha=0.62)
            _sparks(ctx, ix + 6, iy, clamp(u * 1.35), seed=560 + k * 7, n=7, scale=0.95, cols=("fire_lt", "paper_lt"))
            _debris(ctx, ix - 16, iy + 10, u, n=5, seed=572 + k * 5, spread=110, up=72, gravity=52,
                    cols=("sage", "sage_dk", "umber_lt"), len_s=20)
            PV3.sfx_text(ctx, "BỐP!", ix - 92, iy - 196, 96, "fire_lt", "ink", rot=-0.12 + 0.16 * k,
                         alpha=clamp(2.6 * (1 - u)), scale=1.22 - 0.36 * ease_out(min(1.0, u * 3.0)), seed=410 + k)
        uw = (lt - (th - 0.30)) / 0.32
        if 0.0 <= uw < 1.0:
            _speed_lines(ctx, vx + 74 + 26 * uw, 1130 - 30 * uw, -0.72 + 0.2 * uw, uw, n=3, L=82, spread=30,
                         width=4.6, col="ink_fade", alpha=0.42, seed=730 + k * 5)
    if grab_u := seg(lt, 4.18, 4.62):
        if 0.0 < grab_u < 1.0:
            _dust(ctx, vx + 26, 1348, grab_u, n=4, spread=36, up=18, size=8, seed=482, alpha=0.45)
    if show > 0.1:
        hn = _u_anchor(ctx, anchors, "hand_near")
        _sparkle_twinkle(ctx, t, hn[0] + 6, hn[1] - 26, 56, 3, 18, 5, alpha=0.8 * show)
    _front_grass(ctx, t, 1508, 1.14, 95, 2, 8)
    _flowers(ctx, t, [(116, 1528, 1.85, "fire_lt", 69), (486, 1542, 1.7, "paper_lt", 64), (1002, 1536, 1.82, "red", 65)], alpha=0.96)
    _fg_branch(ctx, t, -1, 552, 45, 0.84)
    vignette(ctx, 0.17, col=(0.24, 0.16, 0.10))
    end_zoom(ctx)


# ================================================================ S08 — BÃI LỬA NHỎ & NƯỚNG CHÂN ẾCH (53.99–71.49)
# L15: chạng vạng, đói 18% sắp ngất → L16: sách mở công thức (3 cỏ khô + 2 khúc gỗ) → L17: TÁCH! lửa bùng, XÈO! nướng xiên → L18: ăn no 75%.
def s08_campfire_roast_eat(ctx, lt, dur, t):
    pan = ease_io(seg(lt, 0.0, dur))
    begin_zoom(ctx, 1.022 + 0.022 * pan, 540 + 24 * pan, 1110)
    dk = ease_io(seg(lt, 0.0, 3.6))
    nk = ease_io(seg(lt, 2.4, dur))
    lit = lt >= S08_IGNITE
    lit_k = ease_out(seg(lt, S08_IGNITE, S08_IGNITE + 0.42))
    FX, FY, FS = 644.0, 1320.0, 2.55
    _bg_day(ctx, (186 + 28 * pan, 80), t, dusk=0.34 + 0.32 * dk, night=0.08 + 0.34 * nk)
    _sun(ctx, 846 - 56 * dk, 380 + 52 * dk, 410, 0.22 - 0.09 * dk)
    _clouds(ctx, t, 244, 0.24 - 0.10 * dk, 14, 6.0, 4)
    _birds(ctx, t, 416, 3, 0.34 * (1.0 - 0.5 * dk), 14)
    _far_pines(ctx, t, 1002, 0.50, specs=[(-14, 2.0, 61), (138, 1.55, 62), (318, 1.8, 63), (978, 1.85, 64), (1116, 2.05, 65)], seed=380)
    _grass_back(ctx, t, 1336, 1, 89, 8, 0.9)
    _flowers(ctx, t, [(922, 1376, 1.4, "fire_lt", 71), (300, 1372, 1.25, "paper_lt", 72)], alpha=0.72)
    # nguyên liệu đặt cạnh bãi lửa trước khi bùng cháy
    if not lit:
        PR.dry_grass(ctx, 706, 1344, 3.1, seed=44, t=t, sway_amp=0.7)
        PR.dry_grass(ctx, 730, 1360, 2.9, seed=45, t=t, sway_amp=0.7)
        PR.dry_grass(ctx, 754, 1348, 3.0, seed=46, t=t, sway_amp=0.7)
        P2.pine_log(ctx, 746, 1352, 1.06, ang=0.22, seed=12)
        P2.pine_log(ctx, 780, 1362, 0.96, ang=-0.28, seed=13)
    if not lit:
        P2.campfire(ctx, FX, FY, s=FS, t=t, lit=False, seed=61, size_mult=1.06)
    else:
        P2.campfire(ctx, FX, FY, s=FS, t=t, lit=True, seed=61, size_mult=1.08 + 0.10 * lit_k)

    # ---- trạng thái & pose Vối
    vx = 352.0 + 112.0 * ease_io(seg(lt, 7.30, 8.55)) - 22.0 * ease_io(seg(lt, 15.86, 16.5))
    vy, vs = 1284.0, 3.86
    weak = 1.0 - ease_io(seg(lt, 3.75, 4.45))
    point = ease_io(seg(lt, 4.25, 4.75)) * (1.0 - ease_io(seg(lt, 7.05, 7.55)))
    startle = bump(lt, S08_IGNITE - 0.02, S08_IGNITE + 0.46)
    u_hold = ease_io(seg(lt, 7.40, 8.10))
    eat_w0, eat_w1 = S08_EAT, S08_EAT + 1.10
    m1 = bump(lt, eat_w0, eat_w0 + 0.42)
    m2 = bump(lt, eat_w0 + 0.62, eat_w0 + 1.04)
    munch = m1 + m2
    u_eat = ease_io(seg(lt, eat_w0 - 0.10, eat_w0 + 0.14)) * (1.0 - ease_io(seg(lt, eat_w1, eat_w1 + 0.32)))
    joy = ease_io(seg(lt, eat_w0 + 1.24, eat_w0 + 1.92))
    u_full = ease_io(seg(lt, eat_w0 + 1.12, eat_w0 + 1.70))
    walk_ph = lt * 9.8 * (1.0 - ease_io(seg(lt, 7.15, 7.44))) * (1.0 - ease_io(seg(lt, 8.4, 8.9)))
    # tay
    hnx = 7.6 + 7.4 * point + 0.9 * weak * math.sin(t * 2.2)
    hny = -38.5 - 12.5 * point + 1.6 * weak * math.sin(t * 2.6)
    hfx = _lerp(0.6, -3.4, point) + 1.0 * weak * math.sin(t * 2.0)
    hfy = _lerp(-31.5, -38.0, point) + 1.0 * weak * math.sin(t * 2.4)
    hnx = _lerp(hnx, 15.6 + 1.2 * math.sin(t * 1.9 + 0.4), u_hold)
    hny = _lerp(hny, -33.5 + 1.0 * math.sin(t * 2.3), u_hold)
    hfx = _lerp(hfx, -4.8, u_hold); hfy = _lerp(hfy, -40.5, u_hold)
    hnx = _lerp(hnx, 8.2 + 0.6 * math.sin(t * 9.0), u_eat)
    hny = _lerp(hny, -48.2 + 0.8 * math.sin(t * 9.0 + 0.6), u_eat)
    hfx = _lerp(hfx, -1.8, u_eat); hfy = _lerp(hfy, -39.6, u_eat)
    hnx = _lerp(hnx, 10.2 + 1.3 * joy * math.sin(t * 4.4), u_full)
    hny = _lerp(hny, -47.5 - 3.6 * joy + 1.2 * joy * math.sin(t * 4.4 + 0.8), u_full)
    hfx = _lerp(hfx, 0.8 + 1.5 * math.sin(t * 6.2) * joy, u_full)
    hfy = _lerp(hfy, -32.2 + 0.9 * math.cos(t * 6.2) * joy, u_full)
    # xiên trong tay (xoay hướng về lửa khi nướng, đưa lên miệng khi ăn)
    roast_ang = 1.28 + 0.10 * math.sin(t * 2.2)
    if lt < 7.4:
        sk_ang = 0.24 + 0.06 * math.sin(t * 2.3) + 0.42 * point
    else:
        sk_ang = _lerp(0.24, roast_ang, u_hold)
    sk_ang = _lerp(sk_ang, -0.66 + 0.08 * math.sin(t * 9.0), u_eat)
    sk_ang = _lerp(sk_ang, 0.30 + 0.06 * math.sin(t * 4.4), u_full)
    n_sk = 2 if lt < eat_w0 + 0.38 else (1 if lt < eat_w0 + 0.98 else 0)
    crouch = (1.5 + 2.6 * weak * (0.72 + 0.28 * math.sin(t * 2.6)) + 1.1 * startle + 1.0 * munch
              - 1.0 * joy + 1.0 * bump(lt, eat_w0 + 1.44, eat_w0 + 1.96))
    lean = (0.04 * point + 0.06 * weak * math.sin(t * 1.9) - 0.18 * startle + 0.09 * u_hold * (1.0 - u_full)
            - 0.03 * joy - 0.05 * math.sin(t * 6.2) * joy * 0.4)
    bob = (0.5 * math.sin(t * 2.7) + 0.9 * abs(math.sin(walk_ph)) * (1.0 - u_hold) - 2.3 * bump(lt, eat_w0 + 1.46, eat_w0 + 1.98)
           + 1.0 * munch * math.sin(t * 9.0) + 0.8 * joy * abs(math.sin(t * 3.6)))
    if lt < 3.95:
        expr = "worried"
    elif lt < 4.5:
        expr = "surprised"
    elif lt < 7.5:
        expr = "hopeful"
    elif lt < S08_IGNITE:
        expr = "determined"
    elif lt < S08_IGNITE + 0.5:
        expr = "surprised"
    elif lt < eat_w0:
        expr = "happy"
    elif lt < eat_w0 + 1.12:
        expr = "happy"
    else:
        expr = "happy" if lt < eat_w0 + 1.75 else ("excited" if lt < eat_w0 + 2.45 else "happy")
    if weak > 0.25:
        ggx, ggy = 0.30, 0.30
    elif u_hold < 0.4:
        ggx, ggy = 0.72, -0.16
    elif u_full > 0.4:
        ggx, ggy = 0.42, -0.04
    elif u_eat > 0.3:
        ggx, ggy = 0.26, 0.06
    else:
        ggx, ggy = 0.64, 0.12
    htilt = (-0.10 * weak + 0.04 * weak * math.sin(t * 1.9) - 0.05 * point - 0.12 * startle
             - 0.10 * munch + 0.05 * joy * math.sin(t * 2.4) + 0.03 * math.sin(t * 2.2))
    pp = pose(x=vx, y=vy, s=vs, facing=1, crouch=crouch, lean=lean, bob=bob,
              head_tilt=htilt, gaze=(ggx, ggy),
              foot_near=(2.8 + 1.2 * weak + 1.0 * startle + 3.4 * math.sin(walk_ph) * (1.0 - u_hold),
                         -2.4 * max(0.0, math.cos(walk_ph)) * (1.0 - u_hold)),
              foot_far=(-2.8 - 1.0 * weak - 0.9 * startle - 3.4 * math.sin(walk_ph) * (1.0 - u_hold),
                        -2.4 * max(0.0, -math.cos(walk_ph)) * (1.0 - u_hold)),
              hand_near=(hnx, hny), hand_far=(hfx, hfy),
              cloak=-0.6 * math.sin(lt * 2.2) - 1.2 * math.sin(walk_ph + 0.5) * (1.0 - u_hold) + 1.0 * startle * math.sin(lt * 24.0),
              hair=-0.5 * math.sin(walk_ph + 0.4) * (1.0 - u_hold) + 0.8 * startle - 0.4 * weak)
    anchors = RIG.draw(ctx, pp, expr=expr)
    # xiên chân ếch nắm chặt trong tay
    if n_sk > 0:
        _skewers_in_hand(ctx, anchors, ang=sk_ang, seed=921, scale=1.0, n=n_sk, roasted=True)

    # cỏ tiền cảnh (nằm dưới lớp tối ban đêm)
    _front_grass(ctx, t, 1508, 1.14, 94, 2, 8)
    _flowers(ctx, t, [(112, 1528, 1.85, "fire_lt", 73), (486, 1540, 1.7, "paper_lt", 74), (1004, 1534, 1.82, "red", 75)], alpha=0.92)

    # ---- lớp tối chạng vạng → đêm, khoét sáng quanh lửa & Vối (SAU khi vẽ người)
    dark_amt = 0.80 * ease_io(seg(lt, 2.2, dur))
    if dark_amt > 0.004:
        night_light(ctx, t, (FX - 12.0, FY - 74.0), holes_r=118.0 + 388.0 * lit_k, amount=dark_amt,
                    depth=1500, warm=0.62 * lit_k, warm_r=470.0 * (0.55 + 0.45 * lit_k),
                    extra_holes=[(vx + 10.0, vy - 150.0, 336.0 + 24.0 * joy)], seed=812, core=0.05 + 0.09 * lit_k)

    # ---- VFX sau lớp tối: lửa, khói, tia lửa, TÁCH!, XÈO!, sách
    if lit:
        fl = 1.0 + 0.10 * math.sin(t * 11.0) + 0.06 * math.sin(t * 17.0 + 1.0)
        K.glow(ctx, FX, FY - 58.0, (250.0 + 44.0 * lit_k) * fl, "fire_lt", 0.26 * lit_k, additive=True)
        for k in range(3):
            uu = (t * 0.33 + k * 0.34) % 1.0
            PV3.smoke(ctx, FX + 6.0, FY - 122.0, u=uu, seed=620 + k * 7, s=1.28, alpha=0.44, n=4)
        _motes(ctx, t, FX - 96, FX + 96, 900, 1260, 7, "fire_lt", 0.72, 73)
        # giọt mỡ xèo xèo khi nướng
        if 8.66 <= lt < eat_w0 + 0.5:
            sz_a = seg(lt, 8.66, 9.0) * (1.0 - seg(lt, eat_w0, eat_w0 + 0.5))
            for k in range(2):
                uu = ((lt - 8.66) * 0.95 + k * 0.5) % 1.0
                PV3.sizzle(ctx, FX - 40.0 + k * 10.0, FY - 108.0, uu, s=0.92, seed=510 + k * 5, alpha=sz_a)
            hn = _u_anchor(ctx, anchors, "hand_near")
            for k in range(3):
                ph2 = (t * 1.6 + k * 0.37) % 1.0
                K.blob(ctx, hn[0] + 24 + 18 * ph2 + k * 5, hn[1] - 20 - 26 * ph2, 4.2 * (1 - 0.4 * ph2), "fire_lt",
                       seed=640 + k, points=6, amp=0.5, alpha=0.6 * sz_a * (1 - ph2))
            LIT_GLINT = 0.7 * sz_a
            _sparkle_twinkle(ctx, t, FX - 34, FY - 112, 44, 3, 15, 23, alpha=LIT_GLINT)
        # TÁCH! khi lửa bùng
        iu = (lt - S08_IGNITE) / 0.92
        if 0.0 <= iu < 1.0:
            _soft_ring(ctx, FX, FY - 18, iu, 60, 250, alpha=0.7)
            _sparks(ctx, FX, FY - 106, clamp(iu * 1.3), seed=660, n=14, scale=1.35, cols=("fire_lt", "fire", "paper_lt"))
            K.glow(ctx, FX, FY - 70, 360 + 220 * ease_out(iu), "fire_lt", 0.5 * ((1 - iu) ** 1.4), additive=True)
            _debris(ctx, FX, FY - 8, iu, n=7, seed=668, spread=150, up=120, gravity=60, cols=("umber_lt", "fire_lt", "sage"), len_s=22)
            PV3.sfx_text(ctx, "TÁCH!", FX - 108, FY - 252, 102, "fire_lt", "ink", rot=-0.10,
                         alpha=clamp(2.7 * (1 - iu)), scale=1.24 - 0.34 * ease_out(min(1.0, iu * 3.0)), seed=50)
        # XÈO! khi bắt đầu nướng
        xu = (lt - (S08_IGNITE + 0.06)) / 1.55
        if 0.0 <= xu < 1.0:
            PV3.sfx_text(ctx, "XÈO!", FX - 208, FY - 236, 96, "fire_lt", "ink", rot=0.11,
                         alpha=clamp(2.6 * (1 - xu)), scale=1.18 - 0.34 * ease_out(min(1.0, xu * 3.0)), seed=60)
        # khi ăn: vụn thức ăn + lấp lánh no bụng
        if munch > 0.15:
            hn = _u_anchor(ctx, anchors, "hand_near")
            _debris(ctx, hn[0] - 14, hn[1] - 10, clamp(munch * 0.8), n=4, seed=690 + int(m1 > m2) * 7, spread=54, up=36,
                    gravity=40, cols=("fire_lt", "fire", "umber_lt"), len_s=13)
        if joy > 0.05:
            _sparkle_twinkle(ctx, t, vx + 10, vy - 260, 92, 4, 21, 9, alpha=0.85 * joy)
            _sparkle_twinkle(ctx, t, vx - 54, vy - 200, 56, 3, 15, 19, alpha=0.65 * joy)
    # gợi ý trước khi bùng cháy
    if 8.05 <= lt < S08_IGNITE:
        _sparkle_twinkle(ctx, t, FX, FY - 34, 46, 3, 14, 21, alpha=0.75 * seg(lt, 8.05, S08_IGNITE))
        uu = seg(lt, 8.05, S08_IGNITE)
        if 0.05 < uu < 1.0:
            PV3.smoke(ctx, FX, FY - 26, u=uu, seed=77, s=0.7, alpha=0.32, n=3)

    # ---- Sổ Tay: công thức BÃI LỬA NHỎ (mở ra trên không, nổi bật trong đêm)
    bk_in = ease_out(seg(lt, 3.78, 4.16))
    bk_out = ease_io(seg(lt, 7.55, 8.06))
    ba = bk_in * (1.0 - bk_out)
    if ba > 0.012:
        bx = 632.0
        by = 884.0 + 52.0 * bk_out + 6.0 * math.sin(t * 1.7)
        bs = 1.52
        bang = -0.018 + 0.012 * math.sin(t * 1.8)
        fl = seg(lt, 3.92, 4.66)
        if fl >= 0.995:
            fl = 0.0
        gl = 0.55 + 0.22 * ease_out(seg(lt, 4.1, 5.0)) + 0.07 * math.sin(t * 3.1)
        PV3.open_book(ctx, bx, by, bs, ang=bang, alpha=ba, glow_a=gl, flip=fl)

        def B(px, py):
            return PV3.book_xy(bx, by, bs, bang, (px, py))

        hx, hy = B(-64, -58)
        _text_wipe(ctx, "CÔNG THỨC", hx, hy, K.FONT_GOTH, 30, "red", seg(lt, 4.52, 4.94), "cm", alpha=ba, wght=800)
        ul = ease_out(seg(lt, 4.86, 5.26))
        if ul > 0.02:
            a0 = B(-108, -38); a1 = B(-108 + 88 * ul, -38)
            K.brush(ctx, [a0, ((a0[0] + a1[0]) / 2, a0[1] + 3.0), a1], 5.0, "red", seed=633, amp=1.4, alpha=0.88 * ba,
                    taper_start=0.4, taper_end=0.2, pass2=False)
        t1x, t1y = B(-64, -20)
        _text_wipe(ctx, "BÃI LỬA NHỎ", t1x, t1y, K.FONT_HAND, 35, "ink", seg(lt, 4.84, 5.30), "cm", alpha=ba, wght=800)
        rx, ry = B(-104, 22)
        ck = seg(lt, 5.30, 5.44)
        if ck > 0.05:
            K.brush(ctx, [(rx, ry), (rx + 6, ry + 7), (rx + 18 * ease_out(ck), ry - 10)], 4.0, "red", seed=634, amp=0.6,
                    alpha=ba, taper_start=0.4, taper_end=0.2, pass2=False)
        _text_wipe(ctx, "3 Cỏ Khô", B(-64, 20)[0], B(-64, 20)[1], K.FONT_HAND2, 28, "ink", seg(lt, 5.32, 5.64), "cm", alpha=ba)
        rx, ry = B(-104, 52)
        ck = seg(lt, 5.68, 5.82)
        if ck > 0.05:
            K.brush(ctx, [(rx, ry), (rx + 6, ry + 7), (rx + 18 * ease_out(ck), ry - 10)], 4.0, "red", seed=636, amp=0.6,
                    alpha=ba, taper_start=0.4, taper_end=0.2, pass2=False)
        _text_wipe(ctx, "2 Khúc Gỗ", B(-64, 50)[0], B(-64, 50)[1], K.FONT_HAND2, 28, "ink", seg(lt, 5.70, 6.02), "cm", alpha=ba)

        # trang phải: minh hoạ bãi lửa nhỏ
        il = ease_out(seg(lt, 5.50, 6.02))
        if il > 0.04:
            fx, fy = B(66, 20)
            for kk, (x0, y0, x1, y1) in enumerate([(-26, 16, 26, 2), (-24, 0, 28, 18)]):
                p0 = B(66 + x0, 20 + y0); p1 = B(66 + x1, 20 + y1)
                K.brush(ctx, [p0, p1], 7.0, "ink", seed=640 + kk, amp=0.8, alpha=ba * il, pass2=False, taper_start=0.8, taper_end=0.7)
                K.brush(ctx, [p0, p1], 4.2, PAL["umber"], seed=640 + kk, amp=0.8, alpha=ba * il, pass2=False, taper_start=0.8, taper_end=0.7)
            hh = 50.0 * min(1.0, il * 1.15) * (0.92 + 0.08 * math.sin(t * 9.0))
            fy2 = fy - 8.0
            ox, oy = B(66, 22)
            shape(ctx, [(ox - 28, oy + 2), (ox - 17, oy - hh * 0.42), (ox - 2, oy - hh), (ox + 17, oy - hh * 0.46), (ox + 28, oy + 2)],
                  PAL["fire_dk"], "ink", 2.2, seed=642, amp=1.2, alpha=0.95 * ba * il, smooth=True)
            shape(ctx, [(ox - 16, oy + 2), (ox - 9, oy - hh * 0.34), (ox + 1, oy - hh * 0.70), (ox + 11, oy - hh * 0.36), (ox + 16, oy + 2)],
                  PAL["fire"], None, 0, seed=643, amp=0.9, alpha=0.95 * ba * il, smooth=True)
            shape(ctx, [(ox - 7, oy + 2), (ox - 3, oy - hh * 0.24), (ox + 1, oy - hh * 0.44), (ox + 5, oy - hh * 0.22), (ox + 8, oy + 2)],
                  PAL["fire_lt"], None, 0, seed=644, amp=0.7, alpha=0.95 * ba * il, smooth=True)
            for kk in range(4):
                sx0 = ox + (-18 + kk * 12); sy0 = oy - hh * (0.62 + 0.34 * math.sin(kk * 1.7 + 0.4))
                PR.sparkle(ctx, sx0 + 3 * math.sin(t * 2.6 + kk), sy0, 7.5 * il, alpha=0.85 * ba * il, rot=kk * 0.5, seed=646 + kk)
        lab = B(66, 74)
        _text_wipe(ctx, "BÃI LỬA", lab[0], lab[1], K.FONT_HAND2, 26, "red_dk", seg(lt, 6.02, 6.38), "cm", alpha=ba)
        _sparkle_twinkle(ctx, t, bx + 16, by - 8, 166, 5, 22, 13, alpha=0.8 * ba * seg(lt, 4.2, 4.9))

    _fg_branch(ctx, t, -1, 548, 49, 0.86)
    _fireflies(ctx, t, n=8, seed=87, y0=1020, y1=1480, alpha=0.62 * ease_io(seg(lt, 4.5, 7.0)))
    vignette(ctx, 0.20, col=(0.14, 0.09, 0.10))
    end_zoom(ctx)

# ================================================================ S09 — NHÂN SÂM BIẾT CHẠY (71.49–79.11)
# L19: thấy củ nhân sâm lạ, nhổ lên định cất... nó bật dậy chạy trêu ngươi. L20: "Ơ kìa! Củ sâm này biết chạy à?!"
def s09_mandrake_chase(ctx, lt, dur, t):
    pan = ease_io(seg(lt, 0.0, dur))
    begin_zoom(ctx, 1.024 + 0.026 * pan, 540 + 20 * pan, 1112)
    _bg_meadow(ctx, t, dusk=0.58, seed=36)
    _sun(ctx, 838, 448, 450, 0.27, col="fire")
    _clouds(ctx, t, 250, 0.19, 21, 6.0, 4)
    _birds(ctx, t, 420, 3, 0.30, 16)
    _far_pines(ctx, t, 1002, 0.50, specs=[(-12, 2.0, 71), (146, 1.6, 72), (322, 1.85, 73), (974, 1.8, 74), (1118, 2.05, 75)], seed=390)
    _grass_back(ctx, t, 1338, 1, 90, 8, 0.9)
    PV3.tall_grass(ctx, 944, 1352, h=0.9, seed=331, t=t, n=5, alpha=0.92, tone=1, lean=-0.2)
    PV3.tall_grass(ctx, 258, 1350, h=0.86, seed=332, t=t, n=5, alpha=0.92, tone=1, lean=0.2)
    _flowers(ctx, t, [(206, 1346, 1.3, "fire_lt", 81), (934, 1376, 1.45, "paper_lt", 82), (568, 1352, 1.2, "fire", 83)], alpha=0.85)

    MX, MY = 624.0, 1322.0
    esc0 = 3.02
    # ---- mô đất & củ nhân sâm
    K.blob(ctx, MX + 2, MY + 4, 34, K.mix("umber_dk", "ink", 0.18), seed=310, points=10, amp=4.0, alpha=0.62, sx=1.45, sy=0.42)
    if lt < 1.34:
        mx, my, mang, pulled = MX, MY, 0.0, False
    elif lt < 2.04:
        pu = ease_io(seg(lt, 1.34, 1.98))
        mx = MX - 10.0 * pu; my = MY - 118.0 * pu
        mang = -0.10 * pu + 0.05 * math.sin(t * 26.0) * pu; pulled = True
    elif lt < esc0:
        strug = ease_io(seg(lt, 2.66, esc0))
        mx = 494.0 + 4.0 * math.sin(t * 23.0) * strug
        my = 1196.0 - 10.0 * bump(lt, 2.02, 2.32)
        mang = 0.16 * math.sin(t * 15.0) * (0.35 + 0.65 * strug); pulled = True
    elif lt < 3.68:
        eu = (lt - esc0) / 0.66
        u = ease_io(eu)
        mx = _lerp(494.0, 806.0, eu); my = _lerp(1196.0, 1320.0, eu) - 132.0 * math.sin(math.pi * eu)
        mang = 0.55 * math.sin(math.pi * eu) + 0.35 * math.sin(t * 20.0) * math.sin(math.pi * eu); pulled = True
    else:
        yes = lt - 3.68
        run_x = 806.0 + 56.0 * ease_out(seg(lt, 3.68, 4.62)) + 80.0 * ease_io(seg(lt, 6.25, dur))
        run_x += 20.0 * math.sin(yes * 5.6)
        mx = run_x; my = 1322.0 - 14.0 * abs(math.sin(yes * 8.5))
        mang = 0.10 * math.sin(t * 11.0); pulled = True
    if pulled and not (1.34 <= lt < esc0):
        # vệt bụi bay khi chạy
        for k in range(3):
            ph = (lt * 1.55 + k * 0.34) % 1.0
            if lt > 3.68:
                K.blob(ctx, mx - 26.0 - 44.0 * ph, 1324.0 - 10.0 * ph, 8.5 * (1.0 - 0.55 * ph), "paper_sh",
                       seed=320 + k, points=8, amp=1.8, alpha=0.46 * (1.0 - ph), sx=1.25, sy=0.82)
    P2.mandrake(ctx, mx, my, s=2.35, t=t, pulled=pulled, seed=105)

    # ---- Vối: tò mò → nhổ → cầm ngắm → sốc → đuổi theo
    walk_ph = lt * 8.8 * (1.0 - ease_io(seg(lt, 0.92, 1.16)))
    pull_env = ease_io(seg(lt, 1.22, 1.38)) * (1.0 - ease_io(seg(lt, 2.00, 2.16)))
    trem = math.sin(t * 33.0) * pull_env
    reel = bump(lt, 1.98, 2.34)
    startle = bump(lt, 2.98, 3.46)
    chase = ease_io(seg(lt, 3.68, 4.42))
    run_ph = (lt - 3.62) * 11.2
    run_amp = ease_io(seg(lt, 3.58, 3.86))
    noti = ease_io(seg(lt, 0.26, 0.92))
    vx = (352.0 + 62.0 * ease_io(seg(lt, 0.0, 1.15)) + 26.0 * ease_io(seg(lt, 1.28, 2.02))
          - 16.0 * ease_out(seg(lt, 2.06, 2.42)) + 86.0 * chase)
    vy, vs = 1284.0, 3.86
    # tay
    hnx = 8.6 + 7.2 * noti; hny = -41.0 - 2.0 * noti
    hfx, hfy = -3.6, -38.0
    if pull_env > 0.01:
        hnx = _lerp(hnx, 13.4 + 0.8 * trem, pull_env); hny = _lerp(hny, -40.0 + 1.2 * math.sin(t * 30.0) * pull_env, pull_env)
        hfx = _lerp(hfx, -7.8, pull_env); hfy = _lerp(hfy, -45.5, pull_env)
    if 2.06 <= lt < esc0 + 0.05:
        u = ease_io(seg(lt, 2.06, 2.36))
        hnx = _lerp(hnx, 13.2 + 0.5 * math.sin(t * 8.0), u); hny = _lerp(hny, -43.5 - 1.5 * math.sin(t * 7.0), u)
        hfx = _lerp(hfx, -3.8, u); hfy = _lerp(hfy, -40.0, u)
    if lt >= esc0 - 0.02:
        u = clamp(startle)
        hnx = _lerp(hnx, 16.2, u); hny = _lerp(hny, -52.5, u)
        hfx = _lerp(hfx, -7.6, u); hfy = _lerp(hfy, -48.0, u)
    if lt >= 3.62:
        u = run_amp
        rn_x = 15.2 + 2.8 * math.sin(run_ph); rn_y = -44.0 + 2.2 * math.sin(run_ph * 2.0)
        rf_x = -7.0 + 2.8 * math.sin(run_ph + math.pi); rf_y = -40.5 + 2.0 * math.sin(run_ph * 2.0 + 1.2)
        hnx, hny = _lerp(hnx, rn_x, u), _lerp(hny, rn_y, u)
        hfx, hfy = _lerp(hfx, rf_x, u), _lerp(hfy, rf_y, u)
    crouch = (1.2 + 2.2 * noti + 8.2 * pull_env + 1.6 * reel + 2.0 * startle + 1.0 * chase
              + 0.7 * abs(math.sin(run_ph)) * run_amp)
    lean = (0.05 + 0.11 * noti - 0.20 * pull_env + 0.12 * reel - 0.13 * startle + 0.15 * run_amp * chase
            + 0.03 * math.sin(t * 2.2))
    bob = (0.5 * math.sin(t * 2.8) + 0.9 * abs(math.sin(walk_ph)) + 1.0 * abs(math.sin(run_ph)) * run_amp * chase
           - 2.0 * reel)
    fx_n = 2.8 + 3.8 * math.sin(run_ph) * run_amp * chase + 3.0 * math.sin(walk_ph)
    fy_n = -2.7 * max(0.0, math.cos(run_ph)) * run_amp * chase - 2.4 * max(0.0, math.cos(walk_ph))
    fx_f = -2.8 - 3.8 * math.sin(run_ph) * run_amp * chase - 3.0 * math.sin(walk_ph)
    fy_f = -2.7 * max(0.0, -math.cos(run_ph)) * run_amp * chase - 2.4 * max(0.0, -math.cos(walk_ph))
    if lt < 1.25:
        expr = "hopeful" if lt < 0.7 else "surprised"
    elif lt < 2.04:
        expr = "determined"
    elif lt < 2.80:
        expr = "excited"
    elif lt < 3.60:
        expr = "surprised"
    elif lt < 4.66:
        expr = "surprised"
    elif lt < 6.45:
        expr = "excited"
    else:
        expr = "happy"
    gaze = (0.66 + 0.08 * chase, 0.10 + 0.14 * pull_env - 0.12 * (1.6 < lt < 2.9) + 0.12 * run_amp * chase * 0.4)
    pp = pose(x=vx, y=vy, s=vs, facing=1, crouch=crouch, lean=lean, bob=bob,
              head_tilt=(-0.06 * noti + 0.05 * pull_env - 0.10 * reel + 0.06 * startle - 0.06 * chase
                         + 0.03 * math.sin(t * 2.3)),
              gaze=gaze, foot_near=(fx_n, fy_n), foot_far=(fx_f, fy_f),
              hand_near=(hnx, hny), hand_far=(hfx, hfy),
              cloak=-0.6 * math.sin(lt * 2.2) - 1.2 * math.sin(walk_ph + 0.5) - 1.7 * math.sin(run_ph + 0.5) * run_amp * chase
                    + 1.0 * trem * 0.5,
              hair=-0.5 * math.sin(walk_ph + 0.4) - 0.9 * math.sin(run_ph + 0.4) * run_amp * chase - 0.4 * startle)
    RIG.draw(ctx, pp, expr=expr)

    # ---- VFX: bật củ, văng đất, bụi chạy, Ơ KÌA!
    for k, th in enumerate([2.02, 3.04]):
        u = (lt - th) / 0.62
        if 0.0 <= u < 1.0:
            px = MX if k == 0 else 494.0
            py = MY - 60.0 if k == 0 else 1210.0
            _soft_ring(ctx, px, py, u, 40, 170, alpha=0.55, col="paper_lt")
            _debris(ctx, px, py + 16, u, n=7, seed=540 + k * 9, spread=110, up=80, gravity=85,
                    cols=("umber_dk", "umber_lt", "paper_sh", "sage"), len_s=16)
            _dust(ctx, px, py + 40, u, n=4, spread=62, up=26, size=10, seed=548 + k, alpha=0.5)
    # vòng bụi khi nhân sâm đáp xuống
    lu = (lt - 3.68) / 0.46
    if 0.0 <= lu < 1.0:
        _dust(ctx, 806.0, 1322.0, lu, n=5, spread=64, up=24, size=10, seed=556, alpha=0.52)
        _soft_ring(ctx, 806.0, 1322.0, lu, 34, 130, alpha=0.45, col="paper_lt")
    # đất văng khi nhổ
    if 1.40 <= lt < 2.06:
        u = seg(lt, 1.40, 2.06)
        if 0.05 < u < 1.0:
            _dust(ctx, MX, MY + 6, u, n=4, spread=54, up=34, size=10, seed=560, alpha=0.5)
    # bụi sau gót Vối khi đuổi
    if chase > 0.05:
        for k in range(2):
            ph = ((lt - 3.6) * 1.7 + k * 0.5) % 1.0
            if lt > 3.7 and ph < 0.75:
                K.blob(ctx, vx - 30.0 - 34.0 * ph, 1328.0 - 8.0 * ph, 8.0 * (1.0 - 0.5 * ph), "paper_sh",
                       seed=570 + k, points=8, amp=1.8, alpha=0.42 * (1.0 - ph / 0.75), sx=1.25, sy=0.82)
    # lấp lánh quanh củ sâm (mồi nhử + lúc chạy)
    if lt < 1.3:
        _sparkle_twinkle(ctx, t, MX, MY - 62, 44, 3, 15, 27, alpha=0.75)
    elif 2.1 <= lt < 3.0:
        _sparkle_twinkle(ctx, t, 494, 1150, 64, 3, 15, 29, alpha=0.6)
    elif lt > 3.7:
        _sparkle_twinkle(ctx, t, mx, my - 84, 40, 2, 12, 33, alpha=0.55)
    # chữ Ơ KÌA! (L20)
    ou = (lt - 5.08) / 1.22
    if 0.0 <= ou < 1.0:
        PV3.sfx_text(ctx, "Ơ KÌA!", 440, 806, 106, "fire_lt", "ink", rot=-0.09,
                     alpha=clamp(2.7 * (1 - ou)), scale=1.26 - 0.36 * ease_out(min(1.0, ou * 3.0)), seed=310)
        for k in range(2):
            uu = clamp(ou * 1.1 - k * 0.1)
            if 0.02 < uu < 1.0:
                PR.pink_light_ring(ctx, 448, 820, 60 + 190 * ease_out(uu), t=t, alpha=0.42 * (1 - uu) ** 1.1)
    _motes(ctx, t, 180, 760, 980, 1300, 7, "fire_lt", 0.42, 79)
    _fireflies(ctx, t, n=10, seed=97, y0=1000, y1=1450, alpha=0.72)
    _front_grass(ctx, t, 1508, 1.14, 96, 2, 8)
    _flowers(ctx, t, [(120, 1530, 1.85, "fire_lt", 84), (472, 1540, 1.7, "paper_lt", 85), (998, 1536, 1.8, "red", 86)], alpha=0.94)
    _fg_branch(ctx, t, 1, 548, 47, 0.86)
    vignette(ctx, 0.21, col=(0.14, 0.09, 0.12))
    end_zoom(ctx)


# ================================================================ S10 — TẢNG ĐÁ VÂN VÀNG & CUỐC CHIM (79.11–88.43)
# L21: sáng ngày 3, tìm thấy tảng đá vân vàng lấp lánh. L22: chế cuốc chim, gõ KENG! KENG! → vàng rơi đầy đất.
def s10_gold_boulder_pick(ctx, lt, dur, t):
    sh_env = (sum(bump(lt, h - 0.02, h + 0.26) for h in S10_HITS) + bump(lt, S10_CRACK - 0.02, S10_CRACK + 0.42) * 1.8)
    shx = math.sin(t * 66.0) * 5.0 * sh_env
    shy = math.cos(t * 59.0) * 3.2 * sh_env
    pan = ease_io(seg(lt, 0.0, dur))
    begin_zoom(ctx, 1.024 + 0.024 * pan, 540, 1110, dx=shx, dy=shy)
    _bg_day(ctx, (204 + 20 * pan, 86), t, dusk=0.06)
    _sun(ctx, 842, 348, 452, 0.26 + 0.03 * math.sin(t * 1.1))
    _clouds(ctx, t, 240, 0.27, 23, 7.0, 4)
    _birds(ctx, t, 412, 4, 0.38, 18)
    _far_pines(ctx, t, 1002, 0.50, specs=[(-14, 2.0, 81), (138, 1.6, 82), (316, 1.85, 83), (980, 1.85, 84), (1122, 2.05, 85)], seed=400)
    _grass_back(ctx, t, 1338, 1, 91, 8, 0.9)
    # 2 tảng đá vân vàng nhỏ phía sau (cùng bãi đá)
    P2.gold_boulder(ctx, 128, 1300, s=1.12, crack=0.0, seed=43)
    P2.gold_boulder(ctx, 958, 1330, s=1.02, crack=0.0, seed=44)
    _flowers(ctx, t, [(262, 1348, 1.3, "fire_lt", 91), (876, 1376, 1.35, "paper_lt", 92)], alpha=0.9)

    GX, GY, GS = 716.0, 1286.0, 2.62
    hit_sum = sum(bump(lt, h, h + 0.26) for h in S10_HITS)
    crack = clamp(0.78 * ease_io(seg(lt, S10_CRAFT, S10_CRACK))
                  + 0.22 * ease_out(seg(lt, S10_CRACK - 0.04, S10_CRACK + 0.24))
                  + 0.05 * hit_sum)
    P2.gold_boulder(ctx, GX, GY, s=GS, crack=crack, seed=41, nuggets=0)
    _sparkle_twinkle(ctx, t, GX - 8, GY - 62, 104, 5, 19, 31,
                     alpha=0.72 + 0.20 * seg(lt, S10_CRACK, S10_CRACK + 0.3))
    _sparkle_twinkle(ctx, t, 128, 1268, 50, 3, 12, 35, alpha=0.6)
    _sparkle_twinkle(ctx, t, 958, 1298, 46, 3, 12, 37, alpha=0.6)

    # ---- trạng thái & pose Vối
    crafted = lt >= S10_CRAFT
    wind, strike, hit_idx = _hit_windows(lt, S10_HITS, pre=0.34, post=0.24)
    noti = ease_io(seg(lt, 0.82, 1.45)) * (1.0 - ease_io(seg(lt, 2.55, 2.95)))
    cr_k = ease_io(seg(lt, 2.72, S10_CRAFT))
    step_cr = bump(lt, S10_CRAFT, S10_CRAFT + 0.42)
    crack_j = bump(lt, S10_CRACK, S10_CRACK + 0.52)
    joy = ease_io(seg(lt, S10_CRACK + 0.36, S10_CRACK + 0.98))
    walk_ph = lt * 9.2 * (1.0 - ease_io(seg(lt, 1.34, 1.62))) * (1.0 - ease_io(seg(lt, 2.58, 2.82)))
    vx = 298.0 + 128.0 * ease_out(seg(lt, 0.0, 1.45)) + 64.0 * ease_io(seg(lt, 1.55, 2.75)) + 8.0 * ease_out(seg(lt, 2.75, 3.12))
    vy, vs = 1282.0, 3.88
    if lt < S10_CRAFT:
        hnx = 8.6 + 7.4 * noti - 2.0 * cr_k; hny = -40.5 - 11.5 * noti + 8.0 * cr_k
        hfx = -3.6 + 4.8 * cr_k; hfy = -38.0 + 2.0 * cr_k
        pick_ang = -0.25
    else:
        if wind > 0:
            hnx = _lerp(8.8, 1.0, wind); hny = _lerp(-42.0, -56.0, wind); pick_ang = _lerp(-0.32, -1.42, wind)
        elif strike > 0:
            k = ease_io(1.0 - strike)
            hnx = _lerp(18.8, 8.8, k); hny = _lerp(-33.5, -42.0, k); pick_ang = _lerp(0.95, -0.32, k)
        else:
            hnx, hny = 8.8, -42.0; pick_ang = -0.32 + 0.05 * math.sin(t * 2.5)
        # sau khi nứt đá: nâng cuốc lên phấn khích rồi hạ xuống
        pick_ang = _lerp(pick_ang, -0.62 + 0.10 * math.sin(t * 5.2), joy)
        hnx = _lerp(hnx, 10.2 + 1.0 * math.sin(t * 5.2), joy); hny = _lerp(hny, -47.0 - 2.5 * math.sin(t * 5.2 + 0.6), joy)
        hfx, hfy = -3.6, -38.0
        if joy > 0.05:
            hfx = _lerp(hfx, -6.4 - 1.2 * math.sin(t * 5.2), joy); hfy = _lerp(hfy, -44.0 - 2.5 * math.sin(t * 5.2 + 0.8), joy)
    if not crafted:
        crouch = 1.3 + 1.8 * noti + 5.2 * cr_k + 0.6 * abs(math.sin(walk_ph))
        lean = 0.05 + 0.08 * noti + 0.14 * cr_k + 0.02 * math.sin(t * 2.5)
    else:
        crouch = 1.3 + 1.2 * (wind + strike) - 1.6 * crack_j + 0.5 * joy + 0.6 * abs(math.sin(t * 6.4)) * joy
        lean = 0.05 + 0.10 * wind - 0.20 * strike - 0.10 * crack_j + 0.02 * math.sin(t * 2.5)
    bob = (0.5 * math.sin(t * 2.8) + 0.9 * abs(math.sin(walk_ph)) - 2.6 * step_cr - 2.9 * crack_j
           + 1.1 * joy * abs(math.sin(t * 6.2)))
    if lt < 0.8:
        expr = "hopeful"
    elif lt < 2.7:
        expr = "surprised" if lt < 1.5 else "hopeful"
    elif lt < S10_CRAFT:
        expr = "determined"
    elif lt < S10_CRAFT + 0.55:
        expr = "excited"
    elif lt < S10_HITS[0] + 0.2:
        expr = "determined"
    elif lt < S10_CRACK:
        expr = "determined"
    elif lt < S10_CRACK + 1.15:
        expr = "excited"
    else:
        expr = "happy"
    gx = 0.62 + 0.10 * noti + 0.04 * joy
    gy = 0.02 - 0.14 * noti + 0.22 * crack_j
    pp = pose(x=vx, y=vy, s=vs, facing=1, crouch=crouch, lean=lean, bob=bob,
              head_tilt=(-0.04 * noti + 0.05 * wind - 0.06 * strike + 0.06 * cr_k * (0.0 if crafted else 1.0)
                         - 0.10 * crack_j + 0.04 * math.sin(t * 2.4)),
              gaze=(gx, gy),
              foot_near=(2.8 + 1.4 * (wind + strike) + 3.5 * math.sin(walk_ph), -2.5 * max(0.0, math.cos(walk_ph))),
              foot_far=(-2.8 - 1.1 * (wind + strike) - 3.5 * math.sin(walk_ph), -2.5 * max(0.0, -math.cos(walk_ph))),
              hand_near=(hnx, hny), hand_far=(hfx, hfy),
              cloak=-0.6 * math.sin(lt * 2.2) - 1.2 * math.sin(walk_ph + 0.5) - 1.0 * crack_j * math.sin(lt * 22.0),
              hair=-0.5 * math.sin(walk_ph + 0.4) - 0.6 * crack_j)
    anchors = RIG.draw(ctx, pp, expr=expr)

    # ---- chế cuốc: nguyên liệu ghép giữa hai bàn tay
    if 2.72 <= lt < S10_CRAFT:
        hn = _u_anchor(ctx, anchors, "hand_near"); hf = _u_anchor(ctx, anchors, "hand_far")
        mk = ease_out(seg(lt, 2.74, S10_CRAFT + 0.02))
        mx, my = (hn[0] + hf[0]) * 0.5, (hn[1] + hf[1]) * 0.5 - 8.0
        ctx.save(); ctx.translate(mx, my); ctx.rotate(-0.42 + 0.08 * math.sin(lt * 10.0))
        brush(ctx, [(0, 46), (1.5, 0), (0, -46)], 12.5, "ink", seed=621, amp=0.7, pass2=False, spacing=4)
        brush(ctx, [(0, 45), (1.5, 0), (0, -45)], 7.4, K.mix("umber", "umber_dk", 0.22), seed=621, amp=0.7, pass2=False, spacing=4)
        K.hatch(ctx, [(-3, 40), (3, 40), (3, -38), (-3, -38)], angle=0, spacing=9, width=1.2, color="ink", seed=622, alpha=0.55, amp=0.4)
        if mk > 0.06:
            off = (1 - ease_out(mk)) * 56.0
            ctx.save(); ctx.translate(0, -off); ctx.rotate(-0.24)
            pts = [(-30, -40), (-15, -55), (0, -60), (15, -55), (30, -40), (17, -46), (0, -47), (-17, -46)]
            shape(ctx, pts, PAL["ink_fade"], "ink", 3.0, seed=624, amp=0.5)
            brush(ctx, [(-25, -42), (-14, -52)], 2.6, PAL["paper_lt"], seed=625, amp=0.3, pass2=False, spacing=3)
            brush(ctx, [(25, -42), (14, -52)], 2.6, PAL["paper_lt"], seed=626, amp=0.3, pass2=False, spacing=3)
            ctx.restore()
        lash = seg(lt, S10_CRAFT - 0.36, S10_CRAFT - 0.04)
        if lash > 0.04:
            uu = ease_out(lash)
            for kk, (a0, b0, a1, b1) in enumerate([(-14, -34, 14, -22), (-14, -22, 14, -34)]):
                p0 = (a0, b0); p1 = (a0 + (a1 - a0) * uu, b0 + (b1 - b0) * uu)
                brush(ctx, [p0, p1], 5.0, "ink", seed=628 + kk, amp=0.5, pass2=False, taper_start=0.8, taper_end=0.8)
                brush(ctx, [p0, p1], 2.8, PAL["umber_lt"], seed=628 + kk, amp=0.5, pass2=False, taper_start=0.8, taper_end=0.8)
        ctx.restore()
    elif crafted:
        hnx2, hny2 = _tool_in_hand(ctx, anchors, "pick", ang=pick_ang, ts=2.12, seed=20)
    # bụi khi quỳ chế cuốc
    if 2.72 <= lt < S10_CRAFT + 0.3:
        _dust(ctx, vx + 34, 1316, seg(lt, 2.72, S10_CRAFT + 0.24), n=4, spread=46, up=18, size=9, seed=470, alpha=0.42)

    # ---- hiệu ứng hoàn thành cuốc
    fu = (lt - S10_CRAFT) / 0.66
    if 0.0 <= fu < 1.0:
        hn = _u_anchor(ctx, anchors, "hand_near")
        _soft_ring(ctx, hn[0], hn[1] - 14, fu, 44, 190, alpha=0.62)
        for k in range(2):
            uu = clamp(fu * 1.15 - k * 0.12)
            if 0.02 < uu < 1.0:
                PR.pink_light_ring(ctx, hn[0], hn[1] - 14, 50 + 180 * ease_out(uu), t=t, alpha=0.5 * (1 - uu) ** 1.1)
        _sparks(ctx, hn[0] + 4, hn[1] - 20, clamp(fu * 1.3), seed=650, n=8, scale=1.0, cols=("fire_lt", "paper_lt"))
        PV3.sfx_text(ctx, "CỐP!", hn[0] + 74, hn[1] - 132, 94, "paper_lt", "ink", rot=0.11,
                     alpha=clamp(2.5 * (1 - fu)), scale=1.14 - 0.32 * min(1.0, fu * 3.0), seed=18)
    HUD.draw_popup(ctx, "CUỐC CHIM", 566, 962, life=seg(lt, S10_CRAFT + 0.16, S10_CRAFT + 1.20), color="paper_lt", size=58)

    # ---- KENG! từng cú gõ + mảnh đá văng + vòng va chạm
    for k, th in enumerate(S10_HITS):
        u = (lt - th) / 0.48
        if 0.0 <= u < 1.0:
            ix = 624.0 + (k % 2) * 8.0; iy = 1204.0 + (k % 2) * 16.0
            _soft_ring(ctx, ix, iy, u, 46, 190, alpha=0.66)
            _sparks(ctx, ix + 2, iy + 4, clamp(u * 1.35), seed=600 + k * 7, n=8, scale=1.08,
                    cols=("paper_lt", "fire_lt", "fire"))
            _debris(ctx, ix - 4, iy + 6, u, n=6, seed=610 + k * 11, spread=120, up=86, gravity=70,
                    cols=("paper_sh", "ink_fade", "fire", "fire_lt"), len_s=17)
            PV3.sfx_text(ctx, "KENG!", 590 + 14 * (k % 2), 846 - (k % 2) * 12, 104, "fire_lt", "ink",
                         rot=0.10 * (1 if k % 2 else -1), alpha=clamp(2.6 * (1 - u)),
                         scale=1.22 - 0.36 * ease_out(min(1.0, u * 3.0)), seed=700 + k)
            _dust(ctx, ix - 6, iy + 66, u, n=3, spread=48, up=22, size=9, seed=620 + k, alpha=0.4)

    # ---- nứt đá + vàng rơi đầy đất
    ru = (lt - S10_CRACK) / 0.85
    if 0.0 <= ru < 1.0:
        _soft_ring(ctx, GX - 28, GY - 10, ru, 66, 290, alpha=0.68, col="fire_lt")
        _sparks(ctx, GX - 46, GY - 28, clamp(ru * 1.3), seed=670, n=13, scale=1.3, cols=("fire_lt", "fire", "paper_lt"))
        _debris(ctx, GX - 20, GY + 8, ru, n=10, seed=674, spread=190, up=120, gravity=85,
                cols=("paper_sh", "ink_fade", "fire", "umber_lt"), len_s=20)
        for k in range(4):
            _dust(ctx, GX - 70 + k * 46, GY + 30, clamp(ru * (0.95 + 0.05 * k)), n=3, spread=64, up=32, size=13,
                  seed=680 + k * 7, alpha=0.5)
    nug_specs = [(548, 1350, 2.6, 0.42), (610, 1374, 2.2, -0.22), (686, 1368, 3.0, 0.70), (760, 1380, 2.3, 0.10),
                 (836, 1362, 2.7, -0.50), (886, 1384, 2.2, 0.60), (566, 1396, 2.0, -0.68), (792, 1400, 2.15, 0.30)]
    for k, (lx, ly, ns, ang0) in enumerate(nug_specs):
        fu2 = (lt - (S10_CRACK + 0.04 + k * 0.045)) / 0.66
        if fu2 < 0.0:
            continue
        if fu2 < 1.0:
            ox = 668.0 + 22.0 * math.sin(k * 2.1); oy = 1248.0 - 16.0 * (k % 3)
            x = _lerp(ox, lx, fu2); y = _lerp(oy, ly, fu2) - 116.0 * math.sin(math.pi * fu2)
            _gold_nugget(ctx, x, y, s=ns, ang=ang0 + 7.5 * (1.0 - fu2) * (1 if k % 2 else -1), seed=150 + k, glow_a=0.42)
        else:
            _gold_nugget(ctx, lx, ly, s=ns, ang=ang0, seed=150 + k, glow_a=0.36 + 0.10 * math.sin(t * 4.0 + k))
            tw = 0.5 + 0.5 * math.sin(t * 3.2 + k * 1.7)
            if tw > 0.55:
                PR.sparkle(ctx, lx + 4, ly - 8, 11.0 * (tw - 0.35), alpha=0.75 * tw, rot=k * 0.6, seed=180 + k)
            if fu2 < 1.22:
                _dust(ctx, lx, ly + 2, (fu2 - 1.0) / 0.22, n=3, spread=24, up=12, size=7, seed=690 + k, alpha=0.42)
    if lt > S10_CRACK + 0.5:
        _sparkle_twinkle(ctx, t, 704, 1336, 236, 6, 16, 41, alpha=0.72 * seg(lt, S10_CRACK + 0.5, S10_CRACK + 1.1))
    _motes(ctx, t, 420, 960, 980, 1300, 7, "fire_lt", 0.45, 83)
    _front_grass(ctx, t, 1508, 1.14, 97, 2, 8)
    _flowers(ctx, t, [(118, 1528, 1.85, "fire_lt", 93), (300, 1542, 1.7, "paper_lt", 94), (1000, 1536, 1.82, "red", 95)], alpha=0.95)
    _fg_branch(ctx, t, -1, 552, 51, 0.84)
    vignette(ctx, 0.17, col=(0.24, 0.16, 0.09))
    end_zoom(ctx)

# ================================================================ S11 — MÁY KHOA HỌC & BA LÔ CỎ (88.43–114.43)
# L23: dựng cỗ Máy Khoa Học, bánh răng xoay rì rầm. L24: máy mở màn hình công thức (Dây Thừng, Mũ Rơm, Bẫy Thú, Ba Lô Cỏ) → Vối chọn Ba Lô Cỏ.
# L25: bỏ 3 Cỏ Khô + 1 Dây Leo vào phễu nạp liệu; bánh răng quay tít, đèn sáng rực. L26: BỤP! Ba Lô Cỏ ra lò. L27: vui vì không sợ đầy túi.
# Mốc (lt, dur=26.00): dựng máy 0.35–2.15 → KENG! 2.15 → bật màn hình 2.55–4.15; lia thẻ 5.0/6.1/7.3; ngắm BA LÔ CỎ 8.8; chọn 9.4;
#   nạp liệu 11.3/12.2/13.1/14.0; máy chạy 14.6–17.6; màn hình mờ 17.6–18.4; ba lô phóng ra 17.9–18.9; nằm đất 18.9; khoác lưng 19.5; reo vui tới hết shot.

# ---- 4 công thức hiện trên màn hình máy (tên, nguyên liệu, icon)
S11_RECIPES = [
    ("DÂY THỪNG", ("3 Cỏ Khô",), "rope"),
    ("MŨ RƠM", ("4 Cỏ Khô",), "hat"),
    ("BẪY THÚ", ("2 Cành Khô", "3 Cỏ Khô"), "trap"),
    ("BA LÔ CỎ", ("4 Cỏ Khô", "4 Cành Khô"), "backpack"),
]
# cửa sổ màn hình công thức (toạ độ khung gỗ)
S11_PX0, S11_PY0, S11_PX1, S11_PY1 = 132.0, 436.0, 948.0, 922.0
# miệng phễu nạp liệu (trái máy) & cửa thoát (phải máy), chỗ ba lô nằm trên đất
S11_HX, S11_HY = 580.0, 1127.0
S11_TX, S11_TY = 832.0, 1137.0
S11_GROUND = (550.0, 1332.0)
# nhịp lia thẻ trên màn hình (DÂY THỪNG, MŨ RƠM, BẪY THÚ), lúc ngắm & chọn BA LÔ CỎ
S11_HOVER = [(5.0, 5.9), (6.1, 7.1), (7.3, 8.7)]
S11_PRE = 8.8
S11_SEL = 9.4
# nguyên liệu ném vào phễu (giây lt, loại) & lúc ba lô phóng ra khỏi cửa
S11_FEED = [(11.3, "grass"), (12.2, "grass"), (13.1, "twig"), (14.0, "twig")]
S11_OUT = 17.9
S11_RUN0, S11_RUN1 = 14.6, 17.6
S11_HOPS = [(20.02, 20.44), (21.96, 22.40), (22.86, 23.30), (23.76, 24.20)]


def _s11_key(keys, lt, blend=0.32):
    """Nội suy mượt nhiều mốc (t, (gx, gy)) — mỗi mốc tới đích đúng lúc t (bắt đầu lia trước blend)."""
    cur = keys[0][1]
    for i in range(1, len(keys)):
        ti, val = keys[i]
        k = ease_io(seg(lt, ti - blend, ti))
        cur = tuple(a + (b - a) * k for a, b in zip(cur, val))
    return cur


def _s11_run_phase(lt):
    """Pha quay cộng thêm của bánh răng: tăng tốc mượt 14.45–14.80, chạy nhanh tới 17.55 rồi giảm dần tới 17.90."""
    a, b, c, d, v = 14.45, 14.80, 17.55, 17.90, 7.4
    if lt <= a:
        return 0.0
    if lt < b:
        return v * 0.5 * (lt - a) ** 2 / (b - a)
    full = 0.5 * (b - a)
    if lt <= c:
        return v * (full + (lt - b))
    if lt < d:
        x = lt - c
        return v * (full + (c - b) + x - 0.5 * x * x / (d - c))
    return v * (full + (c - b) + 0.5 * (d - c))


# ---------------------------------------------------------------- icon công thức (vẽ tay bằng path + K.*)
def _s11_icon_rope(ctx, x, y, s=1.0, seed=561):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    col_r = K.mix("umber_lt", "fire", 0.25)
    for k in range(2):
        rr = 22.0 - k * 6.5
        pts = [(rr * math.cos(a), rr * 0.90 * math.sin(a)) for a in [i / 16.0 * TAU for i in range(16)]]
        K.brush(ctx, pts, 10.5, "ink", seed=seed + k, amp=0.9, closed=True, pass2=False, spacing=3.4)
        K.brush(ctx, pts, 6.4, col_r, seed=seed + k, amp=0.9, closed=True, pass2=False, spacing=3.4)
        # gân xoắn trên dây
        for j in range(8):
            a = j * TAU / 8.0 + k * 0.45
            r0, r1 = rr - 2.9, rr + 2.9
            p0 = (r0 * math.cos(a), rr * 0.90 * math.sin(a) - 0.2)
            p1 = (r1 * math.cos(a + 0.14), rr * 0.90 * math.sin(a + 0.14) + 0.2)
            K.brush(ctx, [p0, p1], 1.9, "umber_dk", seed=seed + 20 + k * 9 + j, amp=0.3, pass2=False, spacing=1.8)
    # đuôi dây thòng ra ngoài
    tail = [(19, 15), (27, 24), (35, 21), (41, 27)]
    K.brush(ctx, tail, 5.2, "ink", seed=seed + 40, amp=0.8, pass2=False, spacing=2.6)
    K.brush(ctx, tail, 2.9, col_r, seed=seed + 40, amp=0.8, pass2=False, spacing=2.6)
    ctx.restore()


def _s11_icon_hat(ctx, x, y, s=1.0, seed=571):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    straw = K.mix("paper_dk", "fire_lt", 0.32)
    straw_dk = K.mix("umber_lt", "paper_dk", 0.40)
    brim = [(30.0 * math.cos(a), 5.0 + 9.5 * math.sin(a)) for a in [i / 14.0 * TAU for i in range(14)]]
    shape(ctx, brim, straw_dk, "ink", 2.8, seed=seed, amp=0.8)
    cone = [(-15, 2), (-9, -14), (-1, -29), (1, -29), (10, -14), (16, 2), (0, 7)]
    shape(ctx, cone, straw, "ink", 2.8, seed=seed + 10, amp=0.8, smooth=False)
    K.hatch(ctx, [(-13, 0), (-7, -13), (0, -27), (9, -13), (14, 0)], angle=80, spacing=4.6, width=1.1,
            color="umber", seed=seed + 15, alpha=0.55, amp=0.4, smooth=False)
    band = [(-12, -3), (13, -3), (12, 2), (-11, 2)]
    shape(ctx, band, K.mix("red", "red_dk", 0.25), "ink", 1.8, seed=seed + 20, amp=0.4, smooth=False)
    ctx.restore()


def _s11_icon_trap(ctx, x, y, s=1.0, seed=581):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    iron = K.mix("ink_fade", "ink", 0.40)
    iron_lt = K.mix("paper_sh", "ink_fade", 0.30)
    # mâm kẹp gỗ có bản lề
    base = [(-27, 12), (27, 12), (22, 24), (-22, 24)]
    shape(ctx, base, K.mix("umber", "umber_dk", 0.35), "ink", 2.6, seed=seed, amp=0.6, smooth=False)
    K.brush(ctx, [(-12, 18), (12, 18)], 2.4, "paper_sh", seed=seed + 2, amp=0.4, pass2=False, spacing=2.2)
    # hai hàm răng cưa chĩa lên như lưỡi liềm
    for sgn in (-1, 1):
        jaw = [(0.0, 10.0), (sgn * 11.0, -1.0), (sgn * 21.0, -8.0), (sgn * 31.0, -22.0),
               (sgn * 22.0, -22.0), (sgn * 12.0, -14.0), (sgn * 4.0, -7.0)]
        shape(ctx, jaw, iron, "ink", 2.4, seed=seed + 10 + sgn, amp=0.5, smooth=False)
        for j in range(3):
            bx = sgn * (9.0 + j * 6.2); by = -5.0 - j * 3.6
            shape(ctx, [(bx - 3.4 * sgn, by + 2.0), (bx + 0.6 * sgn, by - 4.4), (bx + 3.4 * sgn, by + 2.4)],
                  iron_lt, "ink", 1.4, seed=seed + 20 + j + (3 if sgn > 0 else 0), amp=0.3, smooth=False)
    ctx.restore()


def _s11_icon_vine(ctx, x, y, s=1.0, seed=577):
    """Dây leo cuộn tròn kèm hai chiếc lá — nguyên liệu & icon phụ."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    col_v = K.mix("sage", "sage_dk", 0.35)
    for k in range(2):
        rr = 19.0 - k * 5.2
        pts = [(rr * math.cos(a), rr * 0.92 * math.sin(a)) for a in [i / 14.0 * TAU for i in range(14)]]
        K.brush(ctx, pts, 6.4, "ink", seed=seed + k, amp=0.7, closed=True, pass2=False, spacing=2.8)
        K.brush(ctx, pts, 3.6, col_v, seed=seed + k, amp=0.7, closed=True, pass2=False, spacing=2.8)
    shape(ctx, [(-2, -18), (-12, -29), (-20, -23), (-13, -12)], K.mix("sage", "sage_dk", 0.18), "ink", 2.2,
          seed=seed + 5, amp=0.6)
    shape(ctx, [(2, -18), (11, -30), (20, -25), (13, -13)], K.mix("sage_dk", "sage", 0.25), "ink", 2.2,
          seed=seed + 6, amp=0.6)
    K.brush(ctx, [(17, 3), (25, -5), (31, 2), (26, 9)], 2.8, "ink", seed=seed + 7, amp=0.5, pass2=False, spacing=2.4)
    K.brush(ctx, [(17, 3), (25, -5), (31, 2), (26, 9)], 1.4, col_v, seed=seed + 7, amp=0.5, pass2=False, spacing=2.4)
    ctx.restore()


def _s11_recipe_icon(ctx, kind, x, y, s=1.0, t=0.0, seed=570):
    if kind == "rope":
        _s11_icon_rope(ctx, x, y, s=s, seed=seed)
    elif kind == "hat":
        _s11_icon_hat(ctx, x, y, s=s, seed=seed + 10)
    elif kind == "trap":
        _s11_icon_trap(ctx, x, y, s=s, seed=seed + 20)
    elif kind == "backpack":
        P2.backpack(ctx, x, y, s=s, seed=30, worn=False)


def _s11_check_icon(ctx, cx, cy, on, seed=590):
    """Chấm tròn đánh dấu nguyên liệu đã nạp (rỗng → tích khi xong)."""
    pts = [(cx + 9.0 * math.cos(a), cy + 9.0 * math.sin(a)) for a in [i / 10.0 * TAU for i in range(10)]]
    if on:
        K.shape(ctx, pts, "fire_lt", "ink", 2.0, seed=seed, amp=0.5)
        K.brush(ctx, [(cx - 4.6, cy + 0.6), (cx - 1.2, cy + 4.2), (cx + 5.2, cy - 4.2)], 3.2, "ink",
                seed=seed + 1, amp=0.4, pass2=False, spacing=2.0, taper_start=0.75, taper_end=0.6)
    else:
        K.shape(ctx, pts, "paper_lt", "ink_fade", 1.7, seed=seed, amp=0.5)


# ---------------------------------------------------------------- màn hình công thức của máy
def _s11_hover_idx(lt):
    for i, (h0, h1) in enumerate(S11_HOVER):
        if h0 <= lt < h1:
            return i
    return None


def _s11_screen(ctx, lt, t):
    """Màn hình công thức của Máy Khoa Học: bật 2.55–4.15; lia 3 thẻ 5.0–8.7;
    ngắm rồi chọn BA LÔ CỎ (8.8 / 9.4) → checklist nguyên liệu + thanh tiến độ tới 17.6; mờ dần 17.6–18.4."""
    a = ease_out(seg(lt, 2.55, 4.15)) * (1.0 - ease_io(seg(lt, 17.6, 18.4)))
    if a <= 0.01:
        return
    pin = ease_out(seg(lt, 2.55, 4.15))
    px0, py0, px1, py1 = S11_PX0, S11_PY0, S11_PX1, S11_PY1
    hover = _s11_hover_idx(lt)
    sel_on = lt >= S11_SEL
    fed_g = sum(2 for (ft, kd) in S11_FEED if kd == "grass" and lt >= ft + 0.5)
    fed_v = sum(2 for (ft, kd) in S11_FEED if kd == "twig" and lt >= ft + 0.5)
    run_p = clamp((lt - S11_RUN0) / (S11_RUN1 - S11_RUN0))
    run_f = ease_io(seg(lt, S11_RUN0, S11_RUN0 + 0.5)) * (1.0 - ease_io(seg(lt, S11_RUN1 - 0.1, S11_RUN1 + 0.3)))

    ctx.save()
    # trồi lên + phóng nhẹ khi bật; lơ lửng nhè nhẹ
    bob = 2.6 * math.sin(t * 1.5) * pin
    ctx.translate(540.0, py0 + 30.0)
    ctx.scale(0.90 + 0.10 * pin, 0.90 + 0.10 * pin)
    ctx.translate(-540.0, -(py0 + 30.0) + (1.0 - pin) * 54.0 + bob)
    ctx.push_group()

    # ---- khung gỗ + tờ giấy màn hình
    cp = HUD.torn_rect_pts(px0, py0, px1, py1, seed=562, step=38, amp=3.4)
    K.fill_shape(ctx, [(qx + 8.0, qy + 12.0) for qx, qy in cp], "ink", seed=562, amp=1.4, alpha=0.28)
    K.shape(ctx, cp, K.mix("umber", "umber_dk", 0.42), "ink", 4.2, seed=562, amp=1.3)
    cp1 = HUD.torn_rect_pts(px0 + 9, py0 + 9, px1 - 9, py1 - 9, seed=565, step=42, amp=2.0)
    K.outline(ctx, cp1, 2.6, K.mix("fire", "umber_lt", 0.45), seed=565, amp=0.9, closed=True, double=False)
    cp2 = HUD.torn_rect_pts(px0 + 18, py0 + 18, px1 - 18, py1 - 18, seed=563, step=44, amp=2.2)
    K.shape(ctx, cp2, "paper_lt", "ink", 2.4, seed=563, amp=1.0)
    # lưới giấy kẻ mờ
    K.hatch(ctx, [(px0 + 26, py0 + 104), (px1 - 26, py0 + 104), (px1 - 26, py1 - 24), (px0 + 26, py1 - 24)],
            angle=0, spacing=27, width=1.0, color="ink", seed=567, alpha=0.05, amp=0.6, smooth=False)

    # ---- thanh tiêu đề mực: bánh răng + tên máy + nhãn màn hình
    HUD.ink_plaque(ctx, px0 + 32, py0 + 30, px1 - 32, py0 + 96, seed=568, fill="ink", amp=3.2)
    P2._gear(ctx, px0 + 68, py0 + 63, 17.0, 9, t * 1.6, 569, spokes=4)
    K.draw_text(ctx, "MÁY KHOA HỌC", px0 + 98, py0 + 62, K.FONT_GOTH, 36, "fire_lt", "lm", wght=800)
    tw_lab = K.draw_text(ctx, "MÀN HÌNH CÔNG THỨC", px1 - 64, py0 + 63, K.FONT_SANS, 21, "paper_lt", "rm")
    # đèn báo nhỏ chớp khi máy chạy
    lx, ly = px1 - 64 - tw_lab - 22, py0 + 63
    K.blob(ctx, lx, ly, 6.5, K.mix("red", "red_dk", 0.25), seed=571, points=8, amp=0.3)
    if run_f > 0.02:
        K.glow(ctx, lx, ly, 26.0, "fire_lt", 0.7 * run_f * (0.65 + 0.35 * math.sin(t * 13.0)), additive=True)

    # ---- 4 thẻ công thức (lưới 2 cột x 2 hàng)
    gx0, gy0 = px0 + 34.0, py0 + 108.0
    cw, ch = 368.0, 168.0
    for ci, (name, ings, icon) in enumerate(S11_RECIPES):
        x = gx0 if ci % 2 == 0 else gx0 + 380.0
        y = gy0 if ci < 2 else gy0 + 180.0
        is_hov = (hover == ci)
        is_sel = (ci == 3 and sel_on)
        pre_sel = (ci == 3 and lt >= S11_PRE and not sel_on)
        active = is_hov or is_sel or pre_sel
        # thẻ giấy + bóng đổ
        cp = HUD.torn_rect_pts(x, y, x + cw, y + ch, seed=574 + ci, step=28, amp=2.0)
        K.fill_shape(ctx, [(qx + 3.5, qy + 5.0) for qx, qy in cp], "ink", seed=574 + ci, amp=1.0, alpha=0.18)
        fill = K.mix("paper_lt", "paper", 0.55)
        if is_sel:
            fill = K.mix("paper_lt", "fire_lt", 0.22)
        elif active:
            fill = K.mix("paper", "fire_lt", 0.13)
        K.shape(ctx, cp, fill, "ink", 2.6, seed=574 + ci, amp=0.9)
        # viền trong thẻ
        K.outline(ctx, [(x + 6, y + 6), (x + cw - 6, y + 6), (x + cw - 6, y + ch - 6), (x + 6, y + ch - 6)],
                  1.3, "ink_fade", seed=574 + ci + 40, amp=0.7, closed=True, double=False, smooth=False, alpha=0.42)

        if not is_sel:
            # --- thẻ thường: huy hiệu tròn + icon + tên + nguyên liệu
            bcx, bcy = x + 60.0, y + 84.0
            badge = [(bcx + 43.0 * math.cos(aa), bcy + 43.0 * math.sin(aa)) for aa in [i / 12.0 * TAU for i in range(12)]]
            K.shape(ctx, badge, K.mix("paper_dk", "paper", 0.45), "ink_fade", 2.0, seed=578 + ci, amp=1.4)
            sc_ic = {"rope": 1.05, "hat": 1.30, "trap": 1.30, "backpack": 1.55}.get(icon, 1.2)
            _s11_recipe_icon(ctx, icon, bcx, bcy, s=sc_ic, t=t, seed=570 + ci * 10)
            K.draw_text(ctx, "CÔNG THỨC", x + 116.0, y + 42.0, K.FONT_SANS, 14, "ink_fade", "lm", spacing=3)
            K.draw_text(ctx, name, x + 116.0, y + 76.0, K.FONT_HAND, 36, "ink", "lm", wght=800)
            K.draw_text(ctx, " + ".join(ings), x + 116.0, y + 116.0, K.FONT_HAND2, 21, "ink_soft", "lm")
        else:
            # --- thẻ BA LÔ CỎ (đã chọn): chi tiết món + checklist nguyên liệu + tiến độ máy
            det = ease_out(seg(lt, S11_SEL, S11_SEL + 0.4))
            K.glow(ctx, x + 56.0, y + 50.0, 84.0, "fire_lt", 0.34 * det, additive=True)
            bcx, bcy = x + 56.0, y + 50.0
            badge = [(bcx + 34.0 * math.cos(aa), bcy + 34.0 * math.sin(aa)) for aa in [i / 12.0 * TAU for i in range(12)]]
            K.shape(ctx, badge, K.mix("fire_lt", "paper_lt", 0.50), "ink", 2.2, seed=578, amp=1.2)
            P2.backpack(ctx, bcx, bcy + 1.0, s=1.36 * (0.80 + 0.20 * det), seed=30, worn=False)
            K.draw_text(ctx, "BA LÔ CỎ", x + 102.0, y + 34.0, K.FONT_HAND, 34, "red_dk", "lm", wght=800,
                        scale=0.88 + 0.12 * det)
            # checklist: 4 Cỏ Khô + 4 Cành Khô (đúng crafting_recipes.json!)
            K.draw_text(ctx, "4 Cỏ Khô", x + 102.0, y + 66.0, K.FONT_HAND2, 21, "ink", "lm")
            for k in range(4):
                _s11_check_icon(ctx, x + 224.0 + k * 25.0, y + 66.0, fed_g > k, seed=592 + k * 3)
            K.draw_text(ctx, "4 Cành Khô", x + 102.0, y + 94.0, K.FONT_HAND2, 21, "ink", "lm")
            for k in range(4):
                _s11_check_icon(ctx, x + 240.0 + k * 24.0, y + 94.0, fed_v > k, seed=602 + k * 2)
            # nhãn trạng thái + thanh tiến độ
            if lt < S11_RUN0:
                stat_txt, frac, stat_col = "ĐANG NẠP NGUYÊN LIỆU...", 0.0, "ink_fade"
            elif lt < S11_RUN1:
                stat_txt, frac, stat_col = "ĐANG CHẾ TẠO...", run_p, "ink_fade"
            else:
                stat_txt, frac, stat_col = "HOÀN TẤT!", 1.0, "red_dk"
            K.draw_text(ctx, stat_txt, x + 20.0, y + 119.0, K.FONT_SANS, 16, stat_col, "lm", spacing=1)
            K.draw_text(ctx, f"{int(round(frac * 100))}%", x + 348.0, y + 119.0, K.FONT_SANS, 16, stat_col, "rm")
            bx0, bx1, by0, by1 = x + 20.0, x + 348.0, y + 140.0, y + 152.0
            K.fill_shape(ctx, [(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)], "ink", seed=605, amp=0.8, alpha=0.16)
            if frac > 0.004:
                fx1 = bx0 + (bx1 - bx0) * frac
                K.fill_shape(ctx, [(bx0 + 2, by0 + 2), (fx1, by0 + 2), (fx1, by1 - 2), (bx0 + 2, by1 - 2)],
                             "fire", seed=606, amp=0.7, alpha=0.95)
                K.brush(ctx, [(bx0 + 6, by0 + 4.6), (max(bx0 + 8, fx1 - 6), by0 + 4.6)], 1.8, "fire_lt", seed=607,
                        amp=0.4, alpha=0.85, pass2=False, spacing=3.0)
                if S11_RUN0 <= lt < S11_RUN1:
                    K.glow(ctx, fx1, by0 + 7.0, 36.0, "fire_lt", 0.5 * (0.6 + 0.4 * math.sin(t * 12.0)), additive=True)
            K.outline(ctx, [(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)], 2.0, "ink", seed=608, amp=0.6,
                      closed=True, double=False, smooth=False)
            if lt >= S11_RUN1:
                pu = clamp((lt - S11_RUN1) / 0.42)
                K.glow(ctx, x + cw * 0.5, y + ch * 0.5, 150.0, "fire_lt", 0.30 * (1.0 - pu), additive=True)

        # viền đỏ: thẻ đang lia (hoặc vừa ngắm) / thẻ đã chọn
        if is_sel:
            pr = 1.0 + 0.06 * bump(lt, S11_SEL, S11_SEL + 0.34)
            hr = HUD.torn_rect_pts(x - 7.0, y - 7.0, x + cw + 7.0, y + ch + 7.0, seed=580 + ci, step=22, amp=1.8)
            K.outline(ctx, hr, 5.2 * pr, "red", seed=580 + ci, amp=1.5, closed=True, double=True)
        elif is_hov or pre_sel:
            hk = 1.0 if is_hov else ease_out(seg(lt, S11_PRE, S11_PRE + 0.28))
            hr = HUD.torn_rect_pts(x - 6.0, y - 6.0, x + cw + 6.0, y + ch + 6.0, seed=580 + ci, step=22, amp=1.8)
            K.outline(ctx, hr, 4.6, "red", seed=580 + ci, amp=1.5, closed=True, double=True, alpha=hk)
            if is_hov:
                # dấu chỉ tam giác nhỏ góc trên-phải thẻ đang lia
                K.fill_shape(ctx, [(x + cw - 36, y + 16), (x + cw - 20, y + 25), (x + cw - 36, y + 34)],
                             "red", seed=582 + ci, amp=0.6)

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()


# ---------------------------------------------------------------- phễu nạp liệu + cửa thoát gắn vào máy
def _s11_machine_extras(ctx, MX, MY, MS, lt, t, run_k):
    """Phễu nạp liệu (trái máy), cửa thoát có nắp (phải máy), đèn báo sáng rực khi chạy (14.6–17.6)."""
    brass = K.mix("umber_lt", "fire", 0.42)
    brass_lt = K.mix("paper_dk", "fire_lt", 0.52)
    brass_dk = K.mix("umber", "fire_dk", 0.30)
    hx, hy = S11_HX, S11_HY
    tx, ty = S11_TX, S11_TY
    # ---- ống nối ngắn từ phễu vào thùng máy
    tube = [(hx + 14, hy + 42), (MX - 29.0 * MS, hy + 38), (MX - 29.0 * MS, hy + 56), (hx + 16, hy + 60)]
    shape(ctx, tube, brass, "ink", 3.0, seed=511, amp=0.7, smooth=False)
    K.brush(ctx, [(hx + 22, hy + 46), (MX - 31.0 * MS, hy + 43)], 1.8, brass_lt, seed=5111, amp=0.4, alpha=0.8, pass2=False, spacing=2.6)
    # ---- thân phễu (chóp cụt ngược) + vân gỗ/đồng
    hop = [(hx - 46, hy), (hx + 46, hy), (hx + 24, hy + 46), (hx - 22, hy + 46)]
    shape(ctx, hop, brass, "ink", 3.4, seed=512, amp=0.9, smooth=False)
    K.hatch(ctx, [(hx - 40, hy + 8), (hx + 40, hy + 8), (hx + 22, hy + 43), (hx - 20, hy + 43)],
            angle=62, spacing=7.0, width=1.4, color="ink", seed=513, alpha=0.30, amp=0.5, smooth=False)
    K.brush(ctx, [(hx + 32, hy + 9), (hx + 19, hy + 40)], 2.4, brass_lt, seed=514, amp=0.4, alpha=0.85,
            pass2=False, spacing=3.0)
    # miệng phễu: lòng tối + vành đồng dày
    rim = [(hx + 48.0 * math.cos(a), hy + 13.0 * math.sin(a)) for a in [i / 16.0 * TAU for i in range(16)]]
    hole = [(hx + 37.0 * math.cos(a), hy + 8.0 * math.sin(a)) for a in [i / 14.0 * TAU for i in range(14)]]
    K.fill_shape(ctx, hole, K.mix("ink", "umber_dk", 0.25), seed=515, amp=0.6)
    K.outline(ctx, rim, 5.6, "ink", seed=516, amp=0.8, closed=True, double=False)
    K.outline(ctx, rim, 3.0, brass_lt, seed=517, amp=0.8, closed=True, double=False)
    # đinh tán mặt phễu
    for k, (qx, qy) in enumerate([(hx - 34, hy + 18), (hx + 34, hy + 18), (hx - 8, hy + 37)]):
        K.blob(ctx, qx, qy, 2.6, brass_lt, seed=518 + k, points=6, amp=0.2)
        K.blob(ctx, qx + 0.6, qy + 0.7, 1.1, "ink", seed=522 + k, points=5, amp=0.1, alpha=0.8)

    # ---- cửa thoát bên phải (vòi đồng ngắn) + nắp lật
    spout = [(MX + 27.5 * MS, ty - 23), (tx - 2, ty - 14), (tx + 2, ty + 9), (MX + 27.0 * MS, ty + 13)]
    shape(ctx, spout, brass, "ink", 3.2, seed=530, amp=0.8, smooth=False)
    K.brush(ctx, [(MX + 30.0 * MS, ty - 17), (tx - 6, ty - 9)], 1.8, brass_lt, seed=5301, amp=0.4, alpha=0.8,
            pass2=False, spacing=2.6)
    mouth = [(tx + 1.0 + 7.0 * math.cos(a), ty - 2.0 + 11.5 * math.sin(a)) for a in [i / 12.0 * TAU for i in range(12)]]
    K.fill_shape(ctx, mouth, K.mix("ink", "umber_dk", 0.2), seed=531, amp=0.5)
    K.outline(ctx, mouth, 3.8, "ink", seed=532, amp=0.6, closed=True, double=False)
    K.outline(ctx, mouth, 1.8, brass_lt, seed=533, amp=0.6, closed=True, double=False)
    # nắp che: mở bật lên lúc xuất hàng (17.55–18.9) rồi đậy lại
    lid_k = ease_out(seg(lt, 17.55, 17.95)) * (1.0 - ease_io(seg(lt, 18.85, 19.3)))
    ctx.save()
    ctx.translate(MX + 28.5 * MS, ty - 23.0)
    ctx.rotate(-0.10 - 0.85 * lid_k)
    flap = [(0, -3.5), (46, -6.0), (48, 3.0), (0, 4.0)]
    shape(ctx, flap, brass_dk, "ink", 2.6, seed=534, amp=0.6, smooth=False)
    K.blob(ctx, 42.0, -1.5, 2.2, brass_lt, seed=535, points=6, amp=0.2)
    ctx.restore()

    # ---- đèn báo trên ống xả + hơi sáng rực khi máy chạy
    if run_k > 0.02:
        pulse = 0.72 + 0.28 * math.sin(t * 11.0)
        lamp_x, lamp_y = MX + 42.5 * MS, MY - 101.0 * MS
        K.glow(ctx, lamp_x, lamp_y, 110.0, "fire_lt", 0.62 * run_k * pulse, additive=True)
        K.blob(ctx, lamp_x, lamp_y, 11.6, "fire_lt", seed=540, points=9, amp=0.4, alpha=0.92 * run_k)
        K.blob(ctx, lamp_x - 2.0, lamp_y - 2.0, 4.6, "paper_lt", seed=541, points=7, amp=0.2, alpha=0.85 * run_k)
        K.glow(ctx, MX, MY - 128.0, 265.0, "fire_lt", 0.20 * run_k * pulse, additive=True)
        K.glow(ctx, S11_HX + 4.0, S11_HY, 92.0, "fire_lt", 0.28 * run_k * pulse, additive=True)


# ---------------------------------------------------------------- nguyên liệu bay vào phễu
def _s11_feed_items(ctx, lt, vx):
    """Vối ném 4 Cỏ Khô (11.3 / 12.2, mỗi đợt 2 bó) rồi 4 Cành Khô (13.1 / 14.0, mỗi đợt 2 cành) vào phễu."""
    for i, (ft, kind) in enumerate(S11_FEED):
        u = (lt - ft) / 0.55
        if 0.0 <= u <= 1.0:
            uu = ease_out(clamp(u))
            x0, y0 = vx + 46.0, 1232.0
            ax = x0 + (S11_HX - x0) * uu
            ay = y0 + (S11_HY - y0) * uu - 40.0 * math.sin(math.pi * uu)
            for dup in (-1, 1):
                dx, dy = dup * 13.0, dup * 5.0
                if kind == "grass":
                    PR.dry_grass(ctx, ax + dx, ay + dy, s=2.6 * (1.0 - 0.54 * uu), seed=31 + i * 2 + (dup > 0), t=lt, sway_amp=0.5)
                else:
                    PR.twig(ctx, ax + dx, ay + dy, s=2.5 * (1.0 - 0.50 * uu), seed=41 + i * 2 + (dup > 0), t=lt)
        # bụi + vòng sóng nhỏ khi món rơi vào phễu
        du = (lt - (ft + 0.46)) / 0.50
        if 0.0 <= du < 1.0:
            _wave_ring(ctx, S11_HX, S11_HY, du, rx=38.0, ry=12.0, col="paper_lt", alpha=0.55, width=3.2)
            _dust(ctx, S11_HX, S11_HY - 2.0, du, n=3, spread=40.0, up=26.0, size=10.0, seed=735 + i * 4, alpha=0.5)


# ---------------------------------------------------------------- ba lô cỏ phóng ra khỏi cửa
def _s11_output_bag(ctx, lt):
    """Ba Lô Cỏ ra khỏi cửa thoát (17.9–18.9): bật khỏi vòi rồi bay vòng về chỗ đất (550, 1332)."""
    u = (lt - S11_OUT) / 1.0
    if not (0.0 <= u < 1.0):
        return
    uu = ease_out(clamp(u))
    ax = S11_TX + (S11_GROUND[0] - S11_TX) * uu
    ay = S11_TY + (S11_GROUND[1] - S11_TY) * uu - 86.0 * math.sin(math.pi * uu)
    sc = 0.72 + 0.68 * ease_out(clamp(u * 1.15))
    rot = 0.16 * math.sin(TAU * u) * (1.0 - 0.45 * u)
    ctx.save()
    ctx.translate(ax, ay)
    ctx.rotate(rot)
    P2.backpack(ctx, 0.0, 0.0, s=sc, seed=30, worn=False)
    ctx.restore()
    if u < 0.5:
        lu = u / 0.5
        K.glow(ctx, S11_TX, S11_TY, 76.0, "fire_lt", 0.5 * (1.0 - lu), additive=True)
        _wave_ring(ctx, S11_TX + 6.0, S11_TY, u / 0.6, rx=42.0, ry=28.0, col="fire_lt", alpha=0.62, width=4.0)
        _dust(ctx, S11_TX + 6.0, S11_TY, lu, n=4, spread=36.0, up=22.0, size=12.0, seed=745, alpha=0.55)
    if u > 0.55:
        _dust(ctx, S11_GROUND[0], S11_GROUND[1] + 4.0, (u - 0.55) / 0.45, n=3, spread=44.0, up=18.0, size=10.0,
              seed=749, alpha=0.34)


def s11_science_backpack(ctx, lt, dur, t):
    # Máy Khoa Học đã dựng sẵn ở S17: bù +4.4s để khớp đúng nhịp nạp 4+4 -> BỤP! Ba Lô Cỏ ra lò với lời dẫn S19
    lt = min(dur + 4.4, lt + 4.4)
    pan = ease_io(seg(lt, 0.0, dur))
    begin_zoom(ctx, 1.028 + 0.022 * pan, 540 + 16 * pan, 1108, dx=math.sin(t * 61.0) * 4.0 * bump(lt, 2.15, 2.5))
    _bg_day(ctx, (206 + 22 * pan, 88), t, dusk=0.07)
    _sun(ctx, 838, 350, 450, 0.25 + 0.03 * math.sin(t * 1.1))
    _clouds(ctx, t, 240, 0.27, 25, 7.0, 4)
    _birds(ctx, t, 412, 4, 0.38, 20)
    _far_pines(ctx, t, 1002, 0.50, specs=[(-14, 2.0, 91), (138, 1.6, 92), (318, 1.85, 93), (982, 1.85, 94), (1122, 2.05, 95)], seed=410)
    _grass_back(ctx, t, 1338, 1, 92, 8, 0.9)
    _flowers(ctx, t, [(228, 1348, 1.3, "fire_lt", 96), (912, 1378, 1.4, "paper_lt", 97), (560, 1356, 1.2, "fire", 98)], alpha=0.9)

    MX, MY, MS = 706.0, 1277.0, 2.42
    PIPEX, PIPEY = MX + 45.0 * MS, MY - 121.0 * MS
    as_k = ease_out(seg(lt, 0.35, 2.15))
    built = lt >= 2.15
    run_k = ease_out(seg(lt, 14.58, 15.02)) * (1.0 - ease_io(seg(lt, 17.5, 17.92)))
    mt = lt * 0.6 + _s11_run_phase(lt)
    shake = math.sin(t * 43.0) * 1.8 * run_k

    def _machine_into(ctx):
        P2.science_machine(ctx, MX, MY, s=MS, t=mt, seed=50)
        _s11_machine_extras(ctx, MX, MY, MS, lt, t, run_k)

    # ---- Máy Khoa Học: lắp dựng trồi lên từ đất (clip) → hoàn chỉnh, bánh răng quay; lúc chạy thì rung nhè nhẹ
    if built:
        ctx.save(); ctx.translate(shake, 0.0)
        _machine_into(ctx)
        ctx.restore()
    else:
        ctx.save(); ctx.rectangle(0, 0, W, MY + 14); ctx.clip()
        sc = 0.80 + 0.20 * as_k
        ctx.save(); ctx.translate(MX + shake, MY + (1.0 - as_k) * 310.0); ctx.scale(sc, sc); ctx.translate(-MX, -MY)
        _machine_into(ctx)
        ctx.restore(); ctx.restore()
        if lt > 0.35:
            _dust(ctx, MX - 62, MY + 10, clamp((lt - 0.35) / 1.8), n=6, spread=118, up=40, size=14, seed=480, alpha=0.5)
            _dust(ctx, MX + 64, MY + 12, clamp((lt - 0.35) / 1.85 * 0.94), n=6, spread=110, up=34, size=13, seed=486, alpha=0.46)
            # đinh tán/tia lắp ráp
            for k in range(3):
                uu = ((lt - 0.35) * 1.15 + k * 0.33) % 1.0
                K.glow(ctx, MX - 70 + 140 * K.h01(487, k + int((lt - 0.35) * 1.15), "x"), MY - 40 - 190 * uu, 26,
                       "fire_lt", 0.4 * (1.0 - uu), additive=True)
    if built:
        # khói hơi từ ống xả + ống bên (nhẹ lúc chờ, phà ra mạnh khi máy chạy)
        for k in range(3):
            uu = (t * 0.36 + k * 0.34) % 1.0
            PV3.smoke(ctx, PIPEX, PIPEY, u=uu, seed=740 + k * 7, s=1.15, alpha=0.44, n=4)
        for k in range(2):
            uu = (t * 0.58 + k * 0.5) % 1.0
            PV3.smoke(ctx, MX - 46.0 * MS * 0.92, MY - 104.0 * MS, u=uu, seed=760 + k * 5, s=0.72, alpha=0.30, n=3)
        if run_k > 0.05:
            for k in range(3):
                uu = (t * 0.95 + k / 3.0) % 1.0
                PV3.smoke(ctx, PIPEX, PIPEY, u=uu, seed=750 + k * 7, s=1.40, alpha=0.50 * run_k, n=4)
            for k in range(2):
                uu = (t * 1.15 + k * 0.5) % 1.0
                PV3.smoke(ctx, S11_HX, S11_HY - 8.0, u=uu, seed=770 + k * 5, s=0.64, alpha=0.34 * run_k, n=3)
        _sparkle_twinkle(ctx, t, MX - 10, MY - 140, 42, 2, 14, 51, alpha=0.72)
        _sparkle_twinkle(ctx, t, MX + 16, MY - 226, 30, 2, 11, 55, alpha=0.6)
        if run_k > 0.05:
            _sparkle_twinkle(ctx, t, MX - 4, MY - 168, 128, 4, 17, 53, alpha=0.72 * run_k)

    # ---- màn hình công thức (bật 2.55, mờ 17.6–18.4)
    scr_a = ease_out(seg(lt, 2.55, 3.1)) * (1.0 - ease_io(seg(lt, 17.6, 18.2)))
    if scr_a > 0.02:
        K.glow(ctx, 540.0, 680.0, 436.0, "fire_lt", 0.15 * scr_a, additive=True)
        K.glow(ctx, 540.0, 680.0, 270.0, "paper_lt", 0.10 * scr_a, additive=True)
    _s11_screen(ctx, lt, t)

    # ---- Vối: đứng cạnh máy, lia mắt theo thẻ công thức → ném nguyên liệu → hồi hộp → khoác ba lô reo vui
    worn = lt >= S11_WEAR
    w0 = 1.0 - ease_io(seg(lt, 0.70, 0.98))
    w1 = ease_io(seg(lt, 2.0, 2.12)) * (1.0 - ease_io(seg(lt, 2.46, 2.60)))
    w2 = ease_io(seg(lt, 8.72, 8.86)) * (1.0 - ease_io(seg(lt, 9.18, 9.34)))
    w3 = ease_io(seg(lt, 18.10, 18.24)) * (1.0 - ease_io(seg(lt, 18.60, 18.76)))
    walk_amt = clamp(w0 + w1 + w2 + w3)
    walk_ph = lt * 9.0
    vx = (332.0 + 46.0 * ease_out(seg(lt, 0.0, 0.9)) + 16.0 * ease_io(seg(lt, 2.0, 2.6))
          + 18.0 * ease_io(seg(lt, 8.72, 9.32)) + 22.0 * ease_io(seg(lt, 18.10, 18.75))
          + 8.0 * ease_io(seg(lt, 21.6, 22.4)))
    vy, vs = 1282.0, 3.86
    point_k = ease_io(seg(lt, 0.55, 1.05)) * (1.0 - ease_io(seg(lt, 2.1, 2.55)))
    point2 = bump(lt, 2.78, 3.62)
    sel_k = bump(lt, 9.36, 10.10)
    toss = clamp(sum(bump(lt, ft - 0.16, ft + 0.34) for (ft, _) in S11_FEED))
    wait_k = ease_io(seg(lt, 14.7, 15.15)) * (1.0 - ease_io(seg(lt, 17.45, 17.85)))
    reach_bag = ease_io(seg(lt, 18.40, 18.80)) * (1.0 - ease_io(seg(lt, 19.05, 19.35)))
    wear_f = bump(lt, S11_WEAR, S11_WEAR + 0.48)
    cheer = ease_io(seg(lt, S11_WEAR + 0.34, S11_WEAR + 0.78))
    hop = sum(bump(lt, h0, h1) for (h0, h1) in S11_HOPS)
    ph_j = lt * 6.4 * cheer
    hnx = (8.6 + 6.2 * point_k + 4.0 * point2 + 5.6 * sel_k + 4.2 * toss + 2.2 * reach_bag
           + 1.3 * wait_k * math.sin(lt * 6.5))
    hny = (-42.0 - 9.0 * point_k - 5.0 * point2 - 8.0 * sel_k - 9.5 * toss + 3.0 * reach_bag
           - 1.8 * wait_k - 1.0 * wait_k * math.sin(lt * 6.5 + 0.8))
    hfx, hfy = -3.6, -38.5
    if wear_f > 0.01:
        hnx = _lerp(hnx, 2.6, wear_f); hny = _lerp(hny, -42.5, wear_f)
        hfx = _lerp(hfx, -1.0, wear_f); hfy = _lerp(hfy, -42.5, wear_f)
    if cheer > 0.01:
        hnx = _lerp(hnx, 9.4 + 1.0 * math.sin(t * 4.8) + 0.6 * math.sin(ph_j), cheer)
        hny = _lerp(hny, -43.0 - 5.2 * hop + 1.2 * math.sin(t * 2.7), cheer)
        hfx = _lerp(hfx, -6.4 - 1.3 * math.sin(t * 4.8) - 0.6 * math.sin(ph_j), cheer)
        hfy = _lerp(hfy, -43.0 - 4.6 * hop + 1.2 * math.sin(t * 2.6 + 1.0), cheer)
    crouch = (1.2 + 1.6 * point_k + 0.8 * point2 + 1.0 * sel_k + 1.1 * toss + 1.2 * reach_bag + 1.8 * wear_f - 1.5 * hop
              + 0.6 * abs(math.sin(walk_ph)) * walk_amt + 0.5 * abs(math.sin(ph_j)) * cheer * (1.0 - hop)
              + 0.7 * wait_k * abs(math.sin(lt * 3.4)))
    lean = (0.05 + 0.04 * point_k + 0.06 * point2 + 0.05 * sel_k + 0.06 * toss + 0.06 * reach_bag - 0.07 * wear_f - 0.03 * hop
            + 0.02 * math.sin(t * 2.5) + 0.02 * abs(math.sin(ph_j)) * cheer + 0.02 * toss * math.sin(lt * 5.0))
    bob = (0.5 * math.sin(t * 2.8) + 0.9 * abs(math.sin(walk_ph)) * walk_amt - 2.2 * hop
           + 0.9 * abs(math.sin(ph_j)) * cheer * 0.5 - 1.8 * bump(lt, 2.15, 2.55) - 1.0 * bump(lt, S11_SEL, S11_SEL + 0.32)
           + 0.8 * wait_k * abs(math.sin(lt * 6.8)))
    # ánh mắt lia theo thẻ trên màn hình → phễu → cửa thoát → ba lô rơi xuống đất
    GZ = [
        (0.0, (0.62, 0.02)), (0.55, (0.72, -0.14)), (2.10, (0.68, -0.10)), (2.62, (0.46, -0.44)),
        (5.0, (0.22, -0.46)), (6.1, (0.64, -0.46)), (7.3, (0.18, -0.26)), (8.8, (0.66, -0.20)),
        (11.3, (0.48, -0.30)), (14.6, (0.62, -0.16)), (17.7, (0.76, -0.02)), (18.3, (0.86, 0.20)),
        (19.5, (0.42, -0.02)), (21.7, (0.34, -0.05)),
    ]
    gx, gy = _s11_key(GZ, lt, 0.32)
    if lt < 0.5:
        expr = "hopeful"
    elif lt < 2.14:
        expr = "surprised"
    elif lt < 2.62:
        expr = "excited"
    elif lt < 3.25:
        expr = "surprised"
    elif lt < 4.3:
        expr = "excited"
    elif lt < 9.34:
        expr = "hopeful"
    elif lt < 11.25:
        expr = "excited"
    elif lt < 14.6:
        expr = "excited" if toss > 0.12 else "happy"
    elif lt < 17.9:
        expr = "hopeful" if lt < 17.2 else "excited"
    elif lt < 18.9:
        expr = "surprised"
    elif lt < S11_WEAR:
        expr = "excited"
    elif lt < S11_WEAR + 0.42:
        expr = "happy"          # lim dim rạng rỡ khi ba lô khoác lên lưng
    elif lt < 21.75:
        expr = "excited"
    elif lt < 24.6:
        expr = "excited" if hop > 0.12 else "happy"
    else:
        expr = "happy"
    step = math.sin(walk_ph) * walk_amt
    lift_n = max(0.0, math.cos(walk_ph)) * walk_amt
    lift_f = max(0.0, -math.cos(walk_ph)) * walk_amt
    pp = pose(x=vx, y=vy, s=vs, facing=1, crouch=crouch, lean=lean, bob=bob,
              head_tilt=(-0.03 * point_k - 0.05 * point2 - 0.03 * sel_k + 0.04 * toss + 0.06 * reach_bag + 0.04 * wear_f
                         - 0.02 * math.sin(t * 2.3) + 0.04 * math.sin(t * 4.8) * cheer * 0.5
                         + 0.03 * wait_k * math.sin(lt * 3.1)),
              gaze=(gx, gy),
              foot_near=(2.8 + 3.2 * step + 1.2 * hop, -2.4 * lift_n - 2.0 * hop),
              foot_far=(-2.8 - 3.2 * step - 1.2 * hop, -2.4 * lift_f - 2.0 * hop),
              hand_near=(hnx, hny), hand_far=(hfx, hfy),
              cloak=-0.6 * math.sin(lt * 2.2) - 1.1 * math.sin(walk_ph + 0.5) * walk_amt
                    - 1.5 * hop * math.sin(ph_j + 0.5) + 0.6 * wear_f - 0.5 * toss,
              hair=-0.4 * math.sin(walk_ph + 0.4) * walk_amt - 0.8 * hop * math.sin(ph_j + 0.4) + 0.4 * wear_f
                   + 0.35 * toss * math.sin(lt * 5.0))

    # ba lô trên lưng: vẽ TRƯỚC RIG.draw
    if worn:
        _backpack_back(ctx, vx, vy, vs, facing=1, s=1.88, seed=30, bob=bob * vs * 0.5)
    anchors = RIG.draw(ctx, pp, expr=expr)
    if worn:
        _backpack_strap(ctx, vx, vy, vs, facing=1, seed=33)

    # ---- nguyên liệu bay vào phễu (11.3–14.6) + ba lô phóng ra khỏi cửa (17.9–18.9)
    _s11_feed_items(ctx, lt, vx)
    _s11_output_bag(ctx, lt)

    # ---- ba lô cỏ trên đất chờ khoác lên lưng (18.9–19.5)
    if (not worn) and lt >= S11_BAG_GROUND:
        pop_k = ease_out(seg(lt, S11_BAG_GROUND, S11_BAG_GROUND + 0.32))
        bags = 1.72 * (0.82 + 0.18 * pop_k)
        P2.backpack(ctx, 550.0, 1332.0 - 8.0 * bounce(lt, S11_BAG_GROUND, S11_BAG_GROUND + 0.5), s=bags, seed=30, worn=False)
        pu = (lt - S11_BAG_GROUND) / 0.58
        if 0.0 <= pu < 1.0:
            _soft_ring(ctx, 550.0, 1312.0, pu, 40, 190, alpha=0.62)
            _sparks(ctx, 550.0, 1304.0, clamp(pu * 1.3), seed=670, n=8, scale=1.0, cols=("fire_lt", "paper_lt", "sage"))
            _dust(ctx, 550.0, 1344.0, pu, n=4, spread=62, up=24, size=11, seed=676, alpha=0.48)
            PV3.sfx_text(ctx, "BỤP!", 642.0, 1206.0, 88, "paper_lt", "ink", rot=0.10,
                         alpha=clamp(2.4 * (1 - pu)), scale=1.12 - 0.3 * min(1.0, pu * 3.0), seed=21)
        _sparkle_twinkle(ctx, t, 550.0, 1290.0, 66, 4, 17, 61, alpha=0.85 * pop_k)

    # ---- VFX lắp máy xong (2.15) + khoác ba lô (19.5) + reo vui
    fu = (lt - 2.15) / 0.7
    if 0.0 <= fu < 1.0:
        _soft_ring(ctx, MX, MY - 20, fu, 90, 340, alpha=0.64, col="fire_lt")
        _sparks(ctx, MX, MY - 190, clamp(fu * 1.3), seed=650, n=11, scale=1.25, cols=("fire_lt", "paper_lt", "paper_sh"))
        _dust(ctx, MX - 70, MY + 6, clamp(fu), n=5, spread=96, up=34, size=13, seed=655, alpha=0.5)
        _dust(ctx, MX + 70, MY + 6, clamp(fu * 0.95), n=5, spread=90, up=30, size=12, seed=659, alpha=0.48)
        PV3.sfx_text(ctx, "KENG!", MX - 118, 930.0, 96, "fire_lt", "ink", rot=-0.10,
                     alpha=clamp(2.5 * (1 - fu)), scale=1.16 - 0.32 * min(1.0, fu * 3.0), seed=22)
    HUD.draw_popup(ctx, "MÁY KHOA HỌC", 700.0, 852.0, life=seg(lt, 2.22, 3.28), color="paper_lt", size=54)
    wu = (lt - S11_WEAR) / 0.62
    if 0.0 <= wu < 1.0:
        bx0 = vx - 7.6 * vs
        for k in range(2):
            uu = clamp(wu * 1.15 - k * 0.12)
            if 0.02 < uu < 1.0:
                PR.pink_light_ring(ctx, bx0, vy - 172.0, 56 + 190 * ease_out(uu), t=t, alpha=0.55 * (1 - uu) ** 1.1)
        _sparks(ctx, bx0, vy - 172.0, clamp(wu * 1.3), seed=680, n=8, scale=1.05, cols=("fire_lt", "paper_lt", "sage"))
    if cheer > 0.05:
        _sparkle_twinkle(ctx, t, vx + 4, vy - 252 - 12 * hop, 92, 4, 20, 9, alpha=0.82 * cheer)
    _motes(ctx, t, 360, 960, 900, 1260, 8, "fire_lt", 0.5, 89)

    _front_grass(ctx, t, 1508, 1.14, 98, 2, 8)
    _flowers(ctx, t, [(116, 1528, 1.85, "fire_lt", 99), (474, 1542, 1.7, "paper_lt", 100), (1002, 1536, 1.82, "red", 101)], alpha=0.95)
    _fg_branch(ctx, t, -1, 550, 53, 0.84)
    vignette(ctx, 0.17, col=(0.24, 0.16, 0.09))
    end_zoom(ctx)


def bounce(t, t0, t1):
    """Nhún 0→1→0 nhanh kiểu bật nảy."""
    u = clamp((t - t0) / max(0.001, t1 - t0))
    return math.sin(math.pi * u) ** 0.8 if 0.0 < u < 1.0 else 0.0


# ================================================================ S12 — ĐÊM 3 BÌNH YÊN + SỔ TAY CẢNH BÁO NGÀY 4 (101.63–109.39)
# L26: đêm 3 bình yên bên lửa & cỗ máy. L27: sách lật trang mới: mai phải dựng Nồi Nấu Ăn trước khi quá muộn.
def s12_night3_peace_warn(ctx, lt, dur, t):
    pan = ease_io(seg(lt, 0.0, dur))
    begin_zoom(ctx, 1.028 + 0.020 * pan, 540, 1108)
    dawn = ease_io(seg(lt, dur - 4.5, dur))
    night_k = 0.84 * (1.0 - 0.45 * dawn)
    _bg_day(ctx, (190 + 16 * pan, 72), t, night=night_k)
    _moon_stars(ctx, t, alpha=0.95 * (1.0 - 0.7 * dawn), cx=826.0, cy=298.0)
    _far_pines(ctx, t, 1006, 0.56, specs=[(-14, 2.0, 101), (140, 1.6, 102), (322, 1.85, 103), (982, 1.85, 104), (1124, 2.05, 105)], seed=420)
    _grass_back(ctx, t, 1338, 1, 93, 8, 0.86)
    _flowers(ctx, t, [(252, 1352, 1.25, "paper_lt", 106), (916, 1372, 1.35, "fire_lt", 107)], alpha=0.62)

    MX, MY, MS = 750.0, 1277.0, 2.18
    FX, FY, FS = 548.0, 1334.0, 2.30
    PIPEX, PIPEY = MX + 45.0 * MS, MY - 121.0 * MS
    P2.science_machine(ctx, MX, MY, s=MS, t=t, seed=50)
    P2.campfire(ctx, FX, FY, s=FS, t=t, lit=True, seed=61, size_mult=1.08)

    # ---- Vối ngồi bên lửa (đã đeo ba lô), vui → căng thẳng khi sách cảnh báo
    tense = ease_io(seg(lt, 3.20, 3.62))
    shiver = math.sin(t * 30.0) * 0.5 * tense * seg(lt, 3.5, 4.2)
    vx, vy, vs = 352.0 + shiver, 1284.0, 3.82
    warm_k = 1.0 - tense
    bob = 0.5 * math.sin(t * 2.6) + 0.7 * math.sin(t * 2.2) * warm_k - 1.2 * tense * bump(lt, 3.22, 3.56)
    hnx = _lerp(15.2 + 0.8 * math.sin(t * 1.8), 8.6, tense)
    hny = _lerp(-38.5 + 0.8 * math.sin(t * 2.1), -40.5, tense)
    hfx = _lerp(-4.2 + 0.6 * math.sin(t * 1.9 + 0.6), -3.4, tense)
    hfy = _lerp(-38.5 + 0.6 * math.sin(t * 2.2 + 0.8), -37.5, tense)
    pp = pose(x=vx, y=vy, s=vs, facing=1,
              crouch=2.9 - 0.9 * tense - 1.2 * bump(lt, 3.22, 3.56),
              lean=0.03 - 0.06 * tense + 0.015 * math.sin(t * 2.0),
              bob=bob,
              head_tilt=-0.035 * warm_k + 0.06 * tense + 0.02 * math.sin(t * 1.6) * warm_k,
              gaze=(_lerp(0.60, 0.78, tense), _lerp(0.08, -0.10, tense)),
              foot_near=(3.4, 0.0), foot_far=(-2.8, 0.0),
              hand_near=(hnx, hny), hand_far=(hfx, hfy),
              cloak=-0.5 * math.sin(lt * 2.1) * (0.7 + 0.3 * tense),
              hair=-0.25 * math.sin(lt * 2.2) - 0.3 * tense)
    expr = "happy" if tense < 0.3 else ("surprised" if lt < 4.15 else "worried")
    _backpack_back(ctx, vx, vy, vs, facing=1, s=1.84, seed=30, bob=bob * vs * 0.5)
    anchors = RIG.draw(ctx, pp, expr=expr)
    _backpack_strap(ctx, vx, vy, vs, facing=1, seed=33)

    _front_grass(ctx, t, 1508, 1.14, 99, 2, 8)

    # ---- lớp đêm: khoét sáng quanh lửa, Vối, cỗ máy (SAU khi vẽ người/máy)
    night_light(ctx, t, (FX, FY - 72.0), holes_r=352.0 + 700.0 * dawn, amount=0.84 * (1.0 - 0.72 * dawn), depth=1500, warm=0.60, warm_r=400.0 + 480.0 * dawn, dark=0.20,
                extra_holes=[(MX, MY - 140.0, 268.0)], seed=815, core=0.10)
    if dawn > 0.01:
        _sun(ctx, 860, 560 - 60 * dawn, 480, 0.24 * dawn)
        GRADE(ctx, "dusk", 0.28 * dawn)
    K.glow(ctx, FX, FY - 58.0, 250.0 + 22.0 * math.sin(t * 10.0), "fire_lt", 0.24, additive=True)
    # khói lửa + khói máy + tàn lửa bay
    for k in range(2):
        uu = (t * 0.31 + k * 0.5) % 1.0
        PV3.smoke(ctx, FX + 4.0, FY - 100.0, u=uu, seed=820 + k * 7, s=1.15, alpha=0.34, n=4)
    for k in range(3):
        uu = (t * 0.34 + k * 0.34) % 1.0
        PV3.smoke(ctx, PIPEX, PIPEY, u=uu, seed=840 + k * 7, s=1.02, alpha=0.34, n=4)
    _motes(ctx, t, FX - 92, FX + 92, 960, 1280, 8, "fire_lt", 0.72, 91)
    _motes(ctx, t, MX - 70, MX + 80, 860, 1220, 5, "paper_lt", 0.45, 93)
    _sparkle_twinkle(ctx, t, MX - 10, MY - 128, 40, 2, 13, 57, alpha=0.66)
    if tense > 0.25:
        _sweat(ctx, vx + 42.0, vy - 236.0, t, n=1, alpha=0.75 * tense, seed=907)

    # ---- Sổ Tay lật trang cảnh báo (3.36+), mờ gọn trước thẻ NGÀY 4 (dur - 4.0)
    ba = ease_out(seg(lt, 3.36, 3.70)) * (1.0 - ease_io(seg(lt, dur - 4.45, dur - 4.05)))
    if ba > 0.012:
        bx, by, bs, bang = 590.0, 796.0 + 5.0 * math.sin(t * 1.7), 1.36, 0.014 * math.sin(t * 1.6) - 0.008
        fl = seg(lt, 3.42, 4.06)
        if fl >= 0.995:
            fl = 0.0
        K.glow(ctx, bx, by, 360.0, "red", 0.15 * ba, additive=True)
        PV3.open_book(ctx, bx, by, bs, ang=bang, alpha=ba, glow_a=0.42 + 0.08 * math.sin(t * 3.4), flip=fl)

        def B(px, py):
            return PV3.book_xy(bx, by, bs, bang, (px, py))

        _text_wipe(ctx, "CẢNH BÁO", B(-64, -58)[0], B(-64, -58)[1], K.FONT_GOTH, 31, "red", seg(lt, 3.74, 4.08), "cm", alpha=ba, wght=800)
        ul = ease_out(seg(lt, 4.0, 4.34))
        if ul > 0.02:
            a0 = B(-106, -40); a1 = B(-106 + 84 * ul, -40)
            K.brush(ctx, [a0, ((a0[0] + a1[0]) / 2, a0[1] + 3.0), a1], 4.8, "red", seed=645, amp=1.3, alpha=0.9 * ba,
                    taper_start=0.4, taper_end=0.2, pass2=False)
        _text_wipe(ctx, "Ngày 4:", B(-70, -14)[0], B(-70, -14)[1], K.FONT_HAND2, 28, "ink", seg(lt, 4.00, 4.28), "cm", alpha=ba)
        _text_wipe(ctx, "NỒI NẤU ĂN", B(-68, 20)[0], B(-68, 20)[1], K.FONT_HAND, 27, "red_dk", seg(lt, 4.18, 4.60), "cm", alpha=ba, wght=800)
        _text_wipe(ctx, "trước khi quá muộn!", B(-68, 54)[0], B(-68, 54)[1], K.FONT_HAND2, 19, "ink_fade", seg(lt, 4.50, 4.86), "cm", alpha=ba)

        il = ease_out(seg(lt, 4.02, 4.48))
        if il > 0.04:
            px, py = B(66, 0)
            K.glow(ctx, px, py + 6.0, 86.0, "red", 0.22 * il * ba, additive=True)
            # lửa nhỏ dưới nồi
            for kk in range(2):
                K.brush(ctx, [(px - 28, py + 47 + kk * 3), (px + 26, py + 44 - kk * 5)], 7.0, "ink", seed=650 + kk, amp=0.8,
                        alpha=ba * il, pass2=False, taper_start=0.8, taper_end=0.7)
                K.brush(ctx, [(px - 28, py + 47 + kk * 3), (px + 26, py + 44 - kk * 5)], 4.0, PAL["umber"], seed=650 + kk, amp=0.8,
                        alpha=ba * il, pass2=False, taper_start=0.8, taper_end=0.7)
            hh = 26.0 * min(1.0, il * 1.15) * (0.92 + 0.08 * math.sin(t * 9.0))
            shape(ctx, [(px - 25, py + 42), (px - 13, py + 42 - hh * 0.55), (px, py + 42 - hh), (px + 14, py + 42 - hh * 0.5), (px + 25, py + 42)],
                  PAL["fire_dk"], "ink", 1.8, seed=652, amp=0.9, alpha=0.92 * ba * il, smooth=True)
            shape(ctx, [(px - 12, py + 42), (px - 5, py + 42 - hh * 0.42), (px + 1, py + 42 - hh * 0.68), (px + 8, py + 42 - hh * 0.38), (px + 12, py + 42)],
                  PAL["fire_lt"], None, 0, seed=653, amp=0.6, alpha=0.9 * ba * il, smooth=True)
            # thân nồi gang + quai + nắp + núm
            pot = [(px - 34, py - 2), (px + 34, py - 2), (px + 29, py + 24), (px + 12, py + 34), (px - 12, py + 34), (px - 29, py + 24)]
            shape(ctx, pot, K.mix("ink_fade", "ink", 0.45), "ink", 2.6, seed=654, amp=0.7, alpha=il * ba, smooth=False)
            K.brush(ctx, [(px - 22, py + 6), (px - 18, py + 24)], 3.0, PAL["paper_sh"], seed=655, amp=0.4, alpha=0.5 * il * ba,
                    pass2=False, taper_start=0.6, taper_end=0.2)
            for sgn in (-1, 1):
                ctx.new_path()
                if sgn < 0:
                    ctx.arc_negative(px + sgn * 36, py + 10, 8.0, math.pi / 2, -math.pi / 2)
                else:
                    ctx.arc(px + sgn * 36, py + 10, 8.0, -math.pi / 2, math.pi / 2)
                ctx.set_source_rgba(*PAL["ink"], 0.92 * il * ba); ctx.set_line_width(4.2); ctx.stroke()
            lid = [(px - 35, py - 2), (px - 24, py - 15), (px, py - 20), (px + 24, py - 15), (px + 35, py - 2)]
            shape(ctx, lid, K.mix("ink_fade", "paper_sh", 0.35), "ink", 2.4, seed=656, amp=0.6, alpha=il * ba, smooth=True)
            K.blob(ctx, px, py - 24, 5.2, PAL["umber"], seed=657, points=7, amp=0.5, alpha=il * ba)
            # hơi nóng
            for kk in range(3):
                sx0 = px + (kk - 1) * 13
                K.brush(ctx, [(sx0, py - 30), (sx0 + 6 * math.sin(t * 3.0 + kk), py - 46), (sx0 - 4, py - 62)],
                        3.0, "paper_sh", seed=658 + kk, amp=1.2, alpha=0.62 * il * ba * (0.65 + 0.35 * math.sin(t * 2.6 + kk)),
                        taper_start=0.3, taper_end=0.15, pass2=False, spacing=4)
        ex = seg(lt, 4.46, 4.62)
        if ex > 0.02:
            _text_wipe(ctx, "!", B(108, -56)[0], B(108, -56)[1], K.FONT_BLACK, 62, "red", ease_out(ex), "cm", alpha=ba)
        _sparkle_twinkle(ctx, t, bx - 10, by - 10, 158, 4, 18, 69, alpha=0.6 * ba * seg(lt, 3.7, 4.3))

    _fireflies(ctx, t, n=12, seed=107, y0=1000, y1=1480, alpha=0.78)
    _fg_branch(ctx, t, 1, 552, 57, 0.82)
    vignette(ctx, 0.24, col=(0.08, 0.07, 0.12))
    end_zoom(ctx)


# ================================================================ S13 — GIỌT MỰC → CON MẮT + NỤ CƯỜI QUỶ MỊ (109.39–113.22)
# L28 (110.99–112.52 → rel 1.60–3.13): "Theo dõi để xem tập tiếp nhé." (vẽ ở draw_overlays). Nén nhịp 3.83s.
def s13_stinger_eye_ep02(ctx, lt, dur, t):
    ctx.set_source_rgb(0.0, 0.0, 0.0); ctx.paint()
    HIT = S13_HIT
    EYE_T = S13_EYE
    OPEN0, OPEN1 = S13_EYE, S13_EYE + 0.34
    SMILE0, SMILE1 = S13_SMILE0, S13_SMILE1
    CLOSE0, CLOSE1 = S13_CLOSE0, S13_CLOSE1
    FADE0, FADE1 = S13_FADE0, S13_FADE1
    # ---- giọt mực giấy rơi xuống
    if lt < HIT:
        u = clamp(lt / HIT)
        y = -90.0 + (1340.0 + 90.0) * (u ** 2.15)
        x = 540.0
        trail = [(x, y - 132.0 - 270.0 * u), (x + 16.0, y - 42.0), (x - 16.0, y - 42.0)]
        ctx.set_source_rgba(0.96, 0.94, 0.88, 0.35 + 0.5 * u)
        ctx.new_path(); K.poly_path(ctx, trail); ctx.fill()
        drop = [(x, y - 48.0), (x + 24.0, y - 6.0), (x + 20.0, y + 20.0),
                (x, y + 32.0), (x - 20.0, y + 20.0), (x - 24.0, y - 6.0)]
        K.fill_shape(ctx, drop, PAL["paper_lt"], seed=31, amp=2.5)
        K.glow(ctx, x, y, 110.0, PAL["paper_lt"], 0.25, additive=True)
    else:
        v = lt - HIT
        K.blob(ctx, 540, 1348, 16 * clamp(1 - v / 0.22), PAL["paper_lt"], seed=33, points=9, amp=2,
               alpha=clamp(1 - v / 0.26))
        for k in range(9):
            a = -math.pi / 2 + (k - 4) * 0.33 + 0.15
            sp = 160 + 90 * (k % 3)
            px = 540 + math.cos(a) * sp * v * 1.6
            py = 1348 + math.sin(a) * sp * v * 1.6 + 520 * v * v
            r = max(0.0, (9 - (k % 3) * 2.2) * (1 - v / 0.56))
            K.blob(ctx, px, py, r, PAL["paper_lt"], seed=40 + k, points=7, amp=1.0,
                   alpha=clamp((1 - v / 0.56) * 1.4) if r > 0.3 else 0)
        for i in range(2):
            u = clamp((v - i * 0.10) / 0.74)
            if 0 < u < 1:
                rx = 40 + 300 * ease_out(u); ry = rx * 0.24
                ctx.save(); ctx.translate(540, 1352); ctx.scale(1, ry / rx)
                ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU)
                ctx.set_source_rgba(0.95, 0.92, 0.85, 0.85 * ((1 - u) ** 1.2) * (1 - seg(lt, 0.66, 0.86)))
                ctx.set_line_width(max(2.0, 12 * (1 - u))); ctx.stroke()
                ctx.restore()
    # gợn sóng nhẹ sau mắt
    hold = seg(lt, 0.50, 1.00) * (1.0 - ease_io(seg(lt, 3.00, 3.58)))
    if hold > 0.01:
        for k in range(2):
            ph = ((lt - 0.50) / 1.18 + 0.5 * k) % 1.0
            rx = 180.0 + 470.0 * ph; ry = rx * 0.26
            ctx.save(); ctx.translate(540.0, 1346.0); ctx.scale(1.0, ry / rx)
            ctx.new_path(); ctx.arc(0.0, 0.0, rx, 0.0, TAU)
            ctx.set_source_rgba(*PAL["paper_lt"], 0.16 * ((1.0 - ph) ** 1.6) * hold)
            ctx.set_line_width(max(1.5, 5.0 * (1.0 - ph))); ctx.stroke()
            ctx.restore()
    # ---- nụ cười quỷ mị (răng nanh, lưỡi, khóe miệng cong)
    u = ease_out(seg(lt, SMILE0, SMILE1))
    fade = 1.0 - ease_io(seg(lt, FADE0, FADE1))
    if u > 0.01 and fade > 0.01:
        cx, cy = 540.0, 1524.0
        half = 96.0 + 170.0 * u
        pulse = 1.0 + 0.035 * math.sin(lt * 5.3 - 0.6)
        depth = (22.0 + 54.0 * u) * pulse
        tilt = -0.058 * u
        K.glow(ctx, cx, cy + depth * 0.46, half * 1.14, PAL["paper_lt"], 0.10 * u * fade * pulse, additive=True)
        K.glow(ctx, cx + 18.0, cy + depth * 0.36, half * 0.72, PAL["fire_lt"], 0.050 * u * fade, additive=True)
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(tilt)

        def mouth_path():
            ctx.new_path()
            ctx.move_to(-half, -8.0)
            ctx.curve_to(-half * 0.64, depth * 0.66, -half * 0.30, depth * 1.00, 0.0, depth * 1.04)
            ctx.curve_to(half * 0.30, depth * 1.00, half * 0.68, depth * 0.64, half, -16.0)
            ctx.curve_to(half * 0.62, depth * 0.22, half * 0.30, depth * 0.05, 0.0, depth * 0.05)
            ctx.curve_to(-half * 0.30, depth * 0.05, -half * 0.64, depth * 0.22, -half, -8.0)
            ctx.close_path()
        mouth_path()
        ctx.set_source_rgba(*PAL["paper_lt"], 0.94 * fade)
        ctx.fill()
        ctx.save(); mouth_path(); ctx.clip()
        g = cairo.LinearGradient(0.0, -18.0, 0.0, depth * 0.64)
        g.add_color_stop_rgba(0, 0.045, 0.038, 0.052, 0.72 * fade)
        g.add_color_stop_rgba(0.55, 0.045, 0.038, 0.052, 0.20 * fade)
        g.add_color_stop_rgba(1, 0.045, 0.038, 0.052, 0.0)
        ctx.rectangle(-half - 8.0, -56.0, 2.0 * half + 16.0, depth + 120.0)
        ctx.set_source(g); ctx.fill()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for kk, frac in enumerate((-0.80, -0.62, -0.44, -0.26, -0.08, 0.10, 0.28, 0.46, 0.64, 0.81)):
            x0 = frac * half + (K.h01(kk, 351, "x") - 0.5) * 5.0
            sway = (K.h01(kk, 352, "s") - 0.5) * 8.0 * u
            ctx.new_path()
            ctx.move_to(x0 * 0.96, -46.0)
            ctx.curve_to(x0 + sway * 0.4, depth * 0.30, x0 + sway, depth * 0.72, x0, depth * 1.18 + 12.0)
            ctx.set_source_rgba(0.055, 0.047, 0.060, 0.90 * fade)
            ctx.set_line_width(6.0 + 2.0 * K.h01(kk, 353, "w"))
            ctx.stroke()
        # răng nanh nhỏ hai bên khóe miệng
        for sgn, fx, fy, fl in ((-1, -0.74, -0.02, 0.24), (1, 0.76, -0.10, 0.24)):
            tx0 = sgn * half * 0.86
            ty0 = depth * fy
            tri = [(tx0 - 9, ty0 - 2), (tx0 + 9, ty0 - 2), (tx0 + sgn * 3.0, ty0 + depth * fl + 16.0 * u)]
            ctx.new_path(); K.poly_path(ctx, tri); ctx.close_path()
            ctx.set_source_rgba(*PAL["paper_lt"], 0.95 * fade); ctx.fill_preserve()
            ctx.set_source_rgba(*PAL["paper_sh"], 0.55 * fade); ctx.set_line_width(1.6); ctx.stroke()
        # lưỡi cong trong miệng
        if u > 0.35:
            tu = ease_out(seg(lt, SMILE0 + 0.45, SMILE1 + 0.35))
            lx, ly = 6.0 + 10.0 * tu, depth * 0.62
            tongue = [(lx - 26 * tu, ly - 2), (lx - 10 * tu, ly + 12 * tu + 6), (lx + 16 * tu, ly + 18 * tu + 4),
                      (lx + 34 * tu, ly + 8 * tu), (lx + 12 * tu, ly + 3), (lx - 8 * tu, ly - 4)]
            ctx.new_path(); K.poly_path(ctx, [(lx - 22 * tu, ly), (lx - 6 * tu, ly + 12 * tu + 4), (lx + 14 * tu, ly + 15 * tu),
                                              (lx + 22 * tu, ly + 6 * tu), (lx + 6 * tu, ly + 4), (lx - 10 * tu, ly)])
            ctx.set_source_rgba(0.62 * (1 - 0.0), 0.20, 0.24, 0.78 * fade * tu); ctx.fill_preserve()
            ctx.set_source_rgba(0.045, 0.035, 0.05, 0.8 * fade * tu); ctx.set_line_width(2.2); ctx.stroke()
        ctx.restore()
        mouth_path()
        ctx.set_source_rgba(*PAL["paper_lt"], 0.52 * fade)
        ctx.set_line_width(2.4); ctx.stroke()
        # khóe miệng kéo dài quỷ mị
        for sgn in (-1, 1):
            x0 = sgn * half
            y0 = -16.0 if sgn > 0 else -8.0
            pts = [(x0 - sgn * 4.0, y0), (x0 + sgn * 26.0 * u, y0 - 12.0 * u), (x0 + sgn * 48.0 * u, y0 - 34.0 * u)]
            brush(ctx, pts, 5.0, PAL["paper_lt"], seed=350 + sgn, amp=1.0 * u,
                  alpha=0.34 * fade * u, taper_start=0.25, taper_end=0.15, pass2=False, spacing=4.0)
        ctx.restore()

    # ---- con mắt: mở từ màn đêm, liếc quét rồi khoá người xem
    def _eye_open(lt2):
        if lt2 < OPEN0:
            return 0.0
        if lt2 < OPEN1:
            return ease_io(seg(lt2, OPEN0, OPEN1))
        if lt2 < CLOSE0:
            return 1.0 + 0.026 * math.sin((lt2 - OPEN1) * 2.8)
        if lt2 < CLOSE1:
            return 1.0 - ease_io(seg(lt2, CLOSE0, CLOSE1))
        return 0.0
    o = _eye_open(lt)
    fade_e = 1.0 - ease_io(seg(lt, FADE0, FADE1))
    if lt >= EYE_T and fade_e > 0.001:
        cxe, cye = 540.0, 1342.0
        rx = 96.0 + 214.0 * ease_out(seg(lt, EYE_T, EYE_T + 0.46))
        pulse = 1.0 + 0.12 * math.sin(lt * 5.3 - 0.6) * u
        if o > 0.04:
            K.glow(ctx, cxe, cye, rx * 1.20, PAL["paper_lt"], 0.15 * o * fade_e * pulse, additive=True)
            K.glow(ctx, cxe, cye, rx * 1.55, PAL["fire_lt"], 0.055 * o * fade_e * (0.75 + 0.25 * pulse), additive=True)
        ry_max = 96.0
        ry = max(2.0, ry_max * (0.055 + 0.945 * max(0.0, o)) * (1.0 - 0.045 * u))
        N = 44
        ss = [-1.0 + 2.0 * i / N for i in range(N + 1)]
        top = [(cxe + rx * s, cye - ry * (max(0.0, 1.0 - s * s)) ** 0.68) for s in ss]
        bot = [(cxe + rx * s, cye + ry * (max(0.0, 1.0 - s * s)) ** 0.68) for s in ss[::-1]]
        lens = top + bot

        def lens_path():
            ctx.new_path()
            for j, (px, py) in enumerate(lens):
                if j == 0: ctx.move_to(px, py)
                else: ctx.line_to(px, py)
            ctx.close_path()
        a_ring = seg(lt, EYE_T, EYE_T + 0.14) * (1.0 - seg(o, 0.05, 0.30)) * fade_e
        if a_ring > 0.02:
            lens_path(); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.set_source_rgba(*PAL["white"], 0.88 * a_ring)
            ctx.set_line_width(8.5); ctx.stroke()
        a_fill = seg(o, 0.08, 0.42) * fade_e
        if a_fill > 0.01:
            lens_path()
            ctx.set_source_rgba(*PAL["white"], 0.97 * a_fill)
            ctx.fill()
            if o > 0.12:
                ctx.save(); lens_path(); ctx.clip()
                scan1 = ease_io(seg(lt, 0.84, 1.14))
                scan2 = ease_io(seg(lt, 1.24, 1.60))
                micro = seg(lt, 1.85, 2.45) * 0.03 * math.sin((lt - 1.6) * 1.6)
                lookx = -0.34 + 0.58 * scan1 - 0.24 * scan2 + micro
                looky = seg(lt, 2.05, 2.60) * 0.035 * math.sin(lt * 1.8 + 0.4)
                pxc = cxe + lookx * rx * 0.52
                pyc = cye + 3.0 + looky * ry * 0.35
                pry = ry * 0.82
                prx = max(8.0, 26.0 * (0.75 + 0.25 * max(0.0, o)) * (1.0 - 0.16 * u))
                ctx.save(); ctx.translate(pxc, pyc); ctx.scale(prx, pry)
                ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
                ctx.set_source_rgba(*PAL["ink"], 0.985 * a_fill); ctx.fill()
                ctx.save(); ctx.translate(pxc - prx * 0.36, pyc - pry * 0.36); ctx.scale(7.5, 7.5)
                ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
                ctx.set_source_rgba(*PAL["white"], 0.92 * a_fill); ctx.fill()
                ctx.save(); ctx.translate(pxc + prx * 0.34, pyc + pry * 0.40); ctx.scale(3.2, 3.2)
                ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
                ctx.set_source_rgba(*PAL["white"], 0.55 * a_fill); ctx.fill()
                ctx.restore()
        if o > 0.10:
            a_rim = seg(o, 0.10, 0.40) * fade_e
            lens_path(); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.set_source_rgba(*PAL["ink"], 0.96 * a_rim)
            ctx.set_line_width(11.0); ctx.stroke()
    # ---- tan vào đen ở cuối
    fo = ease_io(seg(lt, FADE0, FADE1))
    if fo > 0.001:
        ctx.set_source_rgba(0.0, 0.0, 0.0, fo); ctx.paint()


# ================================================================ S10 — ĐÊM THỨ 2 (79.11–100.00)
# L21 (79.40–84.20): Vối ôm củ sâm chạy tọt về bãi lửa, Đêm 2 phủ xuống
# L22 (84.50–89.60): Bóng đen thò tay thử rồi rụt lại, đồng hồ trôi qua đêm
# L23 (89.90–93.10): Có lửa là yên rồi, ngủ một chút
# L24 (93.40–98.20): Lửa liu riu đến gần sáng, trời hửng dần
def s10_night2_rest(ctx, lt, dur, t):
    pan = ease_io(seg(lt, 0.0, dur))
    begin_zoom(ctx, 1.022 + 0.018 * pan, 540, 1110)
    FX, FY, FS = 644.0, 1320.0, 2.55
    # Nền đêm 2: tối dần rồi hửng sáng cuối shot
    nk = ease_io(seg(lt, 0.0, 3.0)) * (1.0 - 0.55 * ease_io(seg(lt, dur - 4.0, dur)))
    dawn = ease_io(seg(lt, dur - 3.2, dur))
    _bg_day(ctx, (190 + 20 * pan, 74), t, dusk=0.25 * (1.0 - nk), night=0.78 * nk)
    _moon_stars(ctx, t, alpha=0.92 * nk * (1.0 - 0.6 * dawn), cx=826.0, cy=298.0)
    _far_pines(ctx, t, 1004, 0.54, specs=[(-12, 2.0, 91), (144, 1.6, 92), (320, 1.85, 93), (980, 1.85, 94), (1120, 2.05, 95)], seed=410)
    _grass_back(ctx, t, 1338, 1, 91, 8, 0.86)
    _flowers(ctx, t, [(260, 1352, 1.2, "paper_lt", 96), (920, 1374, 1.35, "fire_lt", 97)], alpha=0.58)
    P2.campfire(ctx, FX, FY, s=FS, t=t, lit=True, seed=61, size_mult=1.08)

    # Vối ngồi ngủ gục bên lửa, ôm củ sâm
    sleep_k = ease_io(seg(lt, 2.5, 5.0))
    vx, vy, vs = 372.0, 1288.0, 3.84
    bob = 0.4 * math.sin(t * 2.0) * (1.0 - 0.7 * sleep_k) - 1.5 * sleep_k * (0.7 + 0.3 * math.sin(t * 1.2))
    pp = pose(x=vx, y=vy, s=vs, facing=1,
              crouch=3.2 + 1.2 * sleep_k,
              lean=0.02 - 0.08 * sleep_k,
              bob=bob,
              head_tilt=-0.04 - 0.10 * sleep_k + 0.01 * math.sin(t * 1.1),
              gaze=(0.55, 0.18 + 0.25 * sleep_k),
              foot_near=(4.0, 0.0), foot_far=(-3.2, 0.0),
              hand_near=(12.0, -30.0 - 4.0 * sleep_k), hand_far=(-2.0, -34.0),
              cloak=-0.3 * math.sin(lt * 1.8), hair=-0.2 * math.sin(lt * 1.9))
    expr = "tired" if sleep_k < 0.45 else "relaxed"
    RIG.draw(ctx, pp, expr=expr)
    # củ sâm nằm cạnh (tỉnh ngủ nhưng ngoan)
    P2.mandrake(ctx, 520.0, 1332.0, s=2.0, t=t, pulled=True, seed=105)

    _front_grass(ctx, t, 1508, 1.12, 98, 2, 8)
    # lớp đêm + khoét lửa (vẽ SAU người)
    night_light(ctx, t, (FX - 12.0, FY - 74.0), holes_r=340.0 + 720.0 * dawn, amount=0.82 * (1.0 - 0.75 * dawn), depth=1500,
                warm=0.62, warm_r=390.0 + 500.0 * dawn, dark=0.18, extra_holes=[(vx + 20, vy - 180, 170.0)], seed=816, core=0.10)
    K.glow(ctx, FX, FY - 58.0, 240.0 + 18.0 * math.sin(t * 9.0), "fire_lt", 0.22, additive=True)
    # khói + tàn lửa
    for k in range(2):
        uu = (t * 0.28 + k * 0.5) % 1.0
        PV3.smoke(ctx, FX + 4.0, FY - 96.0, u=uu, seed=821 + k * 7, s=1.1, alpha=0.30, n=4)
    _motes(ctx, t, FX - 86, FX + 86, 960, 1280, 7, "fire_lt", 0.66, 92)
    # bóng đen thò tay rồi rụt (ngoài vòng sáng) - minh họa luật lửa
    shadow_peek = ease_io(seg(lt, 6.0, 7.2)) * (1.0 - ease_io(seg(lt, 8.5, 9.8)))
    if shadow_peek > 0.01:
        sx0 = 1020.0 - 120.0 * shadow_peek
        sy0 = 1180.0
        K.glow(ctx, sx0 + 30, sy0 + 10, 90.0, "ink", 0.18 * shadow_peek, additive=False)
        for k in range(3):
            ang = -0.35 + k * 0.22
            tipx = sx0 - (50 + k * 10) * shadow_peek
            tipy = sy0 - 30 + k * 28
            K.brush(ctx, [(sx0 + 40, sy0 + k * 18), ((sx0 + tipx) / 2, (sy0 + tipy) / 2 - 8), (tipx, tipy)],
                    10.0 - k * 1.5, "ink", seed=930 + k, amp=1.5, alpha=0.55 * shadow_peek, pass2=False)
    # trời hửng sáng cuối shot
    if dawn > 0.01:
        _sun(ctx, 860, 520 - 40 * dawn, 500, 0.26 * dawn)
        GRADE(ctx, "dusk", 0.30 * dawn)
    _fireflies(ctx, t, n=10, seed=108, y0=1020, y1=1480, alpha=0.55 * nk)
    _fg_branch(ctx, t, 1, 552, 57, 0.72)
    vignette(ctx, 0.24, col=(0.08, 0.07, 0.12))
    end_zoom(ctx)


if __name__ == "__main__":
    import time
    out = os.path.join(ROOT, "06-shotlist", "frames")
    os.makedirs(out, exist_ok=True)
    times = [1.3, 8.0, 14.0, 24.0, 34.0, 42.0, 50.0, 62.0, 75.0, 89.0, 105.0, 122.0, 146.0, 159.0]
    t0 = time.time()
    for i, tt in enumerate(times):
        t1 = time.time()
        render_frame_png(os.path.join(out, f"ep02_shot_{i+1:02d}.png"), tt)
        print(f"ep02 shot {i+1:02d} t={tt:5.2f}  {time.time()-t1:5.2f}s")
    print("total", round(time.time() - t0, 1), "s")

import ep02_v2_shots as E2V2

def _wrap_v2(fn):
    def _shot(ctx, lt, dur, t):
        return fn(sys.modules[__name__], ctx, lt, dur, t)
    return _shot

_SHOT_MAP = {
    "day2_hungry": s01_day2_hungry,
    "book_mission_axe": s02_book_mission_axe,
    "gather_morning": _wrap_v2(E2V2.gather_morning),
    "craft_axe": s03_craft_axe,
    "chop_two_trees": _wrap_v2(E2V2.chop_two_trees),
    "chop_axe_breaks": s04_chop_axe_breaks,
    "gather_fullbag": _wrap_v2(E2V2.gather_fullbag),
    "meadow_frogs": s05_meadow_frogs,
    "frogs_ambush_drop": s06_frogs_ambush_drop,
    "dodge_collect_legs": s07_dodge_collect_legs,
    "campfire_roast_eat": s08_campfire_roast_eat,
    "dead_mandrake": _wrap_v2(E2V2.dead_mandrake),
    "mandrake_chase": s09_mandrake_chase,
    "night2_rest": s10_night2_rest,
    "mandrake_burrow": _wrap_v2(E2V2.mandrake_burrow),
    "gold_boulder_pick": s10_gold_boulder_pick,
    "sci_unlock_shortage": _wrap_v2(E2V2.sci_unlock_shortage),
    "gather_for_bag": _wrap_v2(E2V2.gather_for_bag),
    "science_backpack": s11_science_backpack,
    "day3_afternoon": _wrap_v2(E2V2.day3_afternoon),
    "day3_dusk": _wrap_v2(E2V2.day3_dusk),
    "night3_peace_warn": s12_night3_peace_warn,
    "stinger_eye_ep02": s13_stinger_eye_ep02,
}
SHOTS = [_SHOT_MAP[n] for n in SHOT_NAMES]

def shot_at(t):
    for i in range(len(SHOTS)):
        if BOUNDS[i] <= t < BOUNDS[i + 1] or (i == len(SHOTS) - 1 and t >= BOUNDS[i]):
            return i, t - BOUNDS[i], BOUNDS[i + 1] - BOUNDS[i]
    return 0, 0.0, 1.0

# ---------------------------------------------------------------- OVERLAYS (phụ đề, HUD, durbar, toast, card)
def _sub_chunk(text, t, t0, t1):
    return V3._sub_chunk(text, t, t0, t1)

def draw_overlays(ctx, t):
    st_t = _B("stinger_eye_ep02")
    # --- phụ đề 3–5 chữ/lần (CTA cuối nằm dưới nụ cười)
    for (t0, t1, text) in LINES:
        if t0 <= t <= t1:
            sub_txt, ct0, ct1 = _sub_chunk(text, t, t0, t1)
            a = clamp((t - ct0) / 0.08) * clamp((ct1 - t) / 0.08)
            if t >= st_t:
                HUD.draw_subtitle(ctx, sub_txt, alpha=a, y=1690, size=52, color="paper_lt", outline_col="ink")
            else:
                HUD.draw_subtitle(ctx, sub_txt, alpha=a, y=1688, size=50, color="paper_lt", outline_col="ink")
    # --- HUD trên/dưới (tắt từ stinger; HUD trên trượt ra trước khi thẻ NGÀY 4 vào!)
    c0 = st_t - 4.0
    if t < st_t:
        HUD.STAT_CFG["doi"] = DOI_CFG_EP02
        try:
            idx = shot_at(t)[0]
            day = SHOT_DAYS[idx]
            phase = phase_at_ep02(t)
            prog = prog_at_ep02(t)
            expr = pick(EXPR_HUD_EP02, t)
            slide_top = max(1 - ease_out(seg(t, 0.0, 0.6)), ease_io(seg(t, c0 - 0.35, c0)))
            slide_bot = 1 - ease_out(seg(t, 0.1, 0.7))
            alpha = 1.0
            stats = stats_at_ep02(t)
            if slide_top < 0.995:
                HUD.draw_top_bar(ctx, RIG, day=day, phase=phase, prog=prog, expr=expr, t=t, alpha=alpha,
                                 slide=slide_top, mission=mission_at_ep02(t), stats=stats,
                                 mau_pulse=mau_pulse_ep02(t))
            HUD.draw_bottom_banner(ctx, title="LỄ HỘI ĐÈN MỰC", sub=f"CÒN {7 - day} NGÀY", t=t, alpha=alpha, slide=slide_bot)
        finally:
            HUD.STAT_CFG["doi"] = _ORIG_DOI
    # --- thanh độ bền Rìu Đá: mòn dần ở chop_two_trees (100% => 25%) rồi gãy & chế lại ở chop_axe_breaks (25% => 0% => 100%)
    if _B("chop_two_trees") <= t < _B("chop_axe_breaks"):
        d_c2 = max(0.01, _B("chop_axe_breaks") - _B("chop_two_trees"))
        u = clamp((t - _B("chop_two_trees")) / d_c2)
        hits = [0.10, 0.22, 0.34, 0.58, 0.70, 0.82]
        fr = 1.0 - 0.125 * sum(1 for h in hits if u >= h)
        HUD.draw_durbar(ctx, 540, 1368, frac=max(0.0, min(1.0, fr)), alpha=0.9, label="Rìu Đá")
    if _B("chop_axe_breaks") <= t <= _B("gather_fullbag"):
        el = t - _B("chop_axe_breaks")
        fr = 0.25 - 0.062 * sum(1 for th in S04_CHOPS if el >= th)
        if el >= S04_BREAK:
            fr = 0.0
        if el >= S04_REBUILD:
            fr = ease_io(clamp((el - S04_REBUILD) / max(0.01, S04_REPAIRED - S04_REBUILD)))
        HUD.draw_durbar(ctx, 540, 1368, frac=max(0.0, min(1.0, fr)), alpha=0.9, label="Rìu Đá #2" if el >= S04_REBUILD else "Rìu Đá")
    # --- toast nhận món mới
    toasts = [
        (_B("craft_axe") + 1.42, "RÌU ĐÁ"),
        (_B("chop_axe_breaks") + S04_REPAIRED, "RÌU ĐÁ #2"),
        (_B("campfire_roast_eat") + S08_IGNITE, "BÃI LỬA NHỎ"),
        (_B("gold_boulder_pick") + S10_CRAFT, "CUỐC CHIM"),
        (_B("sci_unlock_shortage") + 0.60, "MÁY KHOA HỌC"),
        (_B("science_backpack") + 13.55, "BA LÔ CỎ (+8)"),
    ]
    for t_toast, lbl in toasts:
        if t_toast <= t <= t_toast + 2.0:
            ta = ease_out(seg(t, t_toast, t_toast + 0.3)) * (1.0 - ease_io(seg(t, t_toast + 1.6, t_toast + 2.0)))
            HUD.draw_toast(ctx, lbl, alpha=ta, y=388, slide=ease_out(seg(t, t_toast, t_toast + 0.3)), t=t)
    # --- thẻ chuyển NGÀY 4 — NỒI CƠM ĐẦU TIÊN (chỉ hiện 4s cuối sau khi Sổ Tay & HUD trượt ra)
    if c0 <= t <= st_t:
        ca = ease_out(seg(t, c0, c0 + 0.45)) * (1.0 - ease_io(seg(t, st_t - 0.3, st_t)))
        sc = 0.90 + 0.10 * ease_out(seg(t, c0, c0 + 0.7))
        HUD.draw_next_card(ctx, alpha=ca, day=4, title="NỒI CƠM ĐẦU TIÊN", scale=sc, cy=480)

def render(ctx, t, overlays=True):
    ctx.save()
    i, lt, dur = shot_at(t)
    SHOTS[i](ctx, lt, dur, t)
    ctx.restore()
    pa = PAPER_ALPHA[i]
    if pa > 0:
        K.apply_paper(ctx, pa)
    if overlays:
        draw_overlays(ctx, t)

def render_frame_png(path, t):
    surf, ctx = K.new_frame("paper")
    render(ctx, t)
    K.save_png(surf, path)



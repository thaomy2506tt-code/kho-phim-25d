# -*- coding: utf-8 -*-
"""SCENE V3 — XỨ MỰC Tập 01 "Ngày 1 — Bóng Tối Đầu Tiên" (kịch bản v3, 35 shot, 143.20s).
render(ctx, t) vẽ 1 khung hình tại thời điểm t (giây) — thuần hàm của t.
Tái dùng bộ helper/art của scene.py (v2) + props_v3.py (đạo cụ mới).
"""
import os, sys, math, cairo
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for sub in ("03-nhan-vat", "04-props", "05-bo-canh", "07-render"):
    p = os.path.join(ROOT, sub)
    if p not in sys.path:
        sys.path.insert(0, p)

import inkcore as K
import props as PR
import props_v3 as PV3
import hud as HUD
import scene as V2
from scene import (W, H, TAU, RIG, BONG, WORLD, INKC, INK, WHITE, BOWL,
                   clamp, seg, ease_out, ease_in, ease_io, bump, pick,
                   begin_zoom, end_zoom, vignette, walk_pose, draw_flame,
                   night_light, ink_puddle, draw_growl, draw_growl_text,
                   _tendril, _lunge_state, _zoom_pt, bite_last, wp, a5_overlay,
                   s01_v3, s19 as s19_v2, pose, draw_eyes, draw_tho, draw_muc,
                   draw_bite_fx, bite_kick)
import timeline_v3 as TL

BOUNDS = list(TL.BOUNDS)
TOTAL = TL.TOTAL
NFRAMES = TL.NFRAMES
SHOT_NAMES = list(TL.SHOT_NAMES)
LINES = list(TL.LINES)
BITE_TIMES = list(TL.BITE_TIMES)
BITE_DMG = 4.3
# đồng bộ BITE_TIMES sang module scene.py (để _lunge_state/bite_kick/draw_hit_fx dùng đúng mốc v3)
V2.BITE_TIMES = BITE_TIMES
V2.BITE_DMG = BITE_DMG

# mức giấy (multiply texture) theo từng shot — 35 shot
PAPER_ALPHA = [
    0.42, 0.40, 0.00, 0.44, 0.44, 0.00, 0.40, 0.00, 0.38,
    0.42, 0.42, 0.42, 0.42, 0.42, 0.42, 0.40, 0.38, 0.36,
    0.38, 0.38, 0.40, 0.00, 0.38, 0.40, 0.40, 0.00, 0.38,
    0.00, 0.00, 0.38, 0.00, 0.38, 0.36, 0.36, 0.00,
]

# ================================================================ HELPERS
def _lerp(a, b, u):
    return a + (b - a) * u

def _lerp2(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


def _text_wipe(ctx, text, x, y, font, size, color, reveal, anchor="cm", alpha=1.0, wght=None, seed=0, jitter=0.0):
    """Chữ hiện dần từ trái sang phải (như đang viết)."""
    if reveal <= 0.0 or alpha <= 0.01:
        return
    tw = K.text_width(text, font, size, wght)
    if anchor[0] == "c":
        x0 = x - tw / 2.0
    elif anchor[0] == "r":
        x0 = x - tw
    else:
        x0 = x
    if reveal >= 0.999:
        K.draw_text(ctx, text, x, y, font, size, color, anchor, alpha=alpha, wght=wght, seed=seed, jitter=jitter)
        return
    ctx.save()
    ctx.rectangle(x0 - 12, y - size * 1.05, (tw + 24) * clamp(reveal), size * 1.9)
    ctx.clip()
    K.draw_text(ctx, text, x, y, font, size, color, anchor, alpha=alpha, wght=wght, seed=seed, jitter=jitter)
    ctx.restore()


def _world_night(ctx, cam, t=0.0, dusk=0.0, night=0.0):
    WORLD.draw(ctx, cam)
    if dusk > 0.002:
        V2.grade(ctx, "dusk", dusk)
    if night > 0.002:
        V2.grade(ctx, "night", night)


def _ink_glint(ctx, x, y, op=1.0, alpha=1.0, look=0.0, t=0.0, sc=1.0):
    """Cặp mắt mực nhỏ loé lên trong vũng (khi mực 'sống dậy')."""
    if op <= 0.03 or alpha <= 0.02:
        return
    for sgn in (-1, 1):
        gx = x + sgn * 13.0 * sc
        ctx.save()
        ctx.translate(gx, y)
        ctx.rotate(sgn * 0.20)
        ctx.scale(sc, sc)
        rx, ry = 10.5, 1.8 + 8.5 * op
        ctx.new_path()
        for j in range(16):
            aa = j / 16.0 * TAU
            xx = math.cos(aa) * rx; yy = math.sin(aa) * ry * (1.0 if math.sin(aa) > 0 else 0.86)
            if j == 0: ctx.move_to(xx, yy)
            else: ctx.line_to(xx, yy)
        ctx.close_path()
        ctx.set_source_rgba(0.96, 0.94, 0.87, 0.92 * alpha * op)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.05, 0.045, 0.06, 0.85 * alpha)
        ctx.set_line_width(2.2); ctx.stroke()
        if op > 0.25:
            ctx.save(); ctx.translate(look * 5.0, 0); ctx.scale(2.0, max(1.1, ry * 0.7))
            ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            ctx.set_source_rgba(0.03, 0.028, 0.04, 0.96 * alpha); ctx.fill()
        ctx.restore()


def _sparks(ctx, x, y, u, seed=70, n=7, scale=1.0, cols=("fire", "fire_lt")):
    """Tia lửa toé hình quạt khi quẹt đá lửa. u 0→1."""
    if not (0.0 <= u < 1.0):
        return
    for k in range(n):
        a = -2.75 + k * (1.45 / max(1, n - 1)) + 0.12 * math.sin(seed + k)
        r0 = (18 + 86 * ease_out(u)) * scale; r1 = r0 + 38 * (1 - u) * scale
        ctx_col = cols[k % 2]
        PR.brush(ctx, [(x + math.cos(a) * r0, y + math.sin(a) * r0 * 0.85),
                       (x + math.cos(a) * r1, y + math.sin(a) * r1 * 0.85)],
                 max(2.0, 6.5 * (1 - u * 0.55) * scale), ctx_col, seed=seed + k, amp=1.5,
                 alpha=clamp(1.5 * (1 - u)), taper_start=0.5, taper_end=0.1, pass2=False)
    PR.sparkle(ctx, x, y, 46 * scale * (1 - u * 0.5), alpha=clamp(1.5 * (1 - u)), rot=u * 1.3, seed=seed)


def _ink_dark_bg(ctx, c=(0.045, 0.040, 0.056)):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, c[0] * 1.35, c[1] * 1.35, c[2] * 1.35)
    g.add_color_stop_rgb(0.55, c[0], c[1], c[2])
    g.add_color_stop_rgb(1, c[0] * 0.72, c[1] * 0.72, c[2] * 0.78)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()


def _dusk_world_and_props(ctx, cam, t, dusk=0.66):
    WORLD.draw(ctx, cam)
    V2.grade(ctx, "dusk", dusk)
    PR.boulder(ctx, 905, 1160, 4.0, seed=41)
    PR.bush(ctx, 150, 1230, 3.6, seed=31, sway=math.sin(t * 1.7) * 0.5)


# ================================================================ S01 — HỘP MỰC ĐỔ (0.00–5.25)
# L1: "Chuyện bắt đầu vào một buổi chiều rất bình thường: Vối vô tình làm đổ hộp mực. Nhưng thứ mực ấy… không hề bình thường."
def s01_inkbox_drop(ctx, lt, dur, t):
    cam = (40 + 8 * ease_io(lt / dur), 44)
    _dusk_world_and_props(ctx, cam, t, dusk=0.14)
    K.glow(ctx, 860, 500, 320, "fire_lt", 0.22, additive=True)
    PR.pebble(ctx, 618, 1288, 3.8, seed=51)
    PR.small_tuft(ctx, 330, 1318, 3.6, seed=61, sway=math.sin(t * 1.6) * 0.5)
    PR.small_tuft(ctx, 760, 1330, 3.4, seed=63, sway=math.sin(t * 1.5 + 1) * 0.5)

    # --- Vối: đi vào (mang hộp mực) → vấp → đứng nhìn
    BOX_LAND = 1.80
    if lt < 1.12:
        vx = 808 - 158 * seg(lt, 0.0, 1.12)
        pp = walk_pose(lt, vx, 1275, 3.7, facing=-1, speed=9.4, stride=5.8, lift=3.2)
        pp["head_tilt"] = 0.06
        anchors = RIG.draw(ctx, pp, expr="neutral")
        # hộp mực ôm trước ngực
        bx, by = anchors["hand_near"][0] - 8, anchors["hand_near"][1] + 10
        PV3.inkbox(ctx, bx, by, 0.60, ang=-0.10, open_mouth=0.0)
        return_bob = 0.0
    elif lt < 1.56:
        # vấp: lao người về trước, tay khua
        u = seg(lt, 1.12, 1.40); rec = seg(lt, 1.40, 1.56)
        b = math.sin(math.pi * clamp(u)) if u < 1.0 else 0.0
        pp = V2.pose(x=650, y=1275, s=3.7, facing=-1, lean=0.28 * b, crouch=5.5 * b + 3.0 * seg(lt, 1.42, 1.56),
                     bob=1.2 * b, foot_near=(4.0 * b + 1.5, 0), foot_far=(-3.5 * b - 1.5, -1.0 * b),
                     hand_near=(13.0 * b + 6.0, -43.0 * b - 36.0), hand_far=(-11.0 * b - 4.0, -45.0 * b - 37.0),
                     head_tilt=0.10 * b, gaze=(0.55, 0.25))
        RIG.draw(ctx, pp, expr="surprised")
    else:
        step = ease_io(seg(lt, 3.3, 4.4))
        crouch = 5.5 * ease_io(seg(lt, 3.9, 4.8))
        vx = 650 - 44 * step
        worry = seg(lt, 1.9, 2.4)
        pp = V2.pose(x=vx, y=1275, s=3.7, facing=-1, bob=0.45 * math.sin(t * 2.4),
                     lean=0.05 + 0.08 * step + 0.06 * crouch / 5.5,
                     crouch=1.2 + crouch, head_tilt=0.15 + 0.05 * seg(lt, 4.2, 5.0),
                     gaze=(0.58, 0.40 + 0.16 * seg(lt, 4.0, 4.8)),
                     hand_near=(6.0 + 1.5 * step, -35.0 + 4.0 * (crouch / 5.5)),
                     hand_far=(-4.0, -37.0 - 2.0 * seg(lt, 3.6, 4.2)),
                     foot_near=(2.6 + 1.2 * step, 0), foot_far=(-2.8, 0))
        RIG.draw(ctx, pp, expr=("surprised" if lt < 2.0 else ("worried" if worry > 0.5 else "neutral")))

    # --- hộp mực bay & rơi (1.18–1.80), rồi nằm đổ ở (488, 1194)
    if 1.18 <= lt < BOX_LAND:
        u = seg(lt, 1.18, BOX_LAND)
        bx = _lerp(600, 488, u)
        by = _lerp(1146, 1190, u) - 74 * 4 * u * (1 - u)
        ang = -0.10 - 1.45 * ease_io(u)
        PV3.inkbox(ctx, bx, by, 0.72, ang=ang, open_mouth=seg(lt, 1.34, 1.5))
    # --- vũng mực + hộp đổ + nắp
    if lt >= BOX_LAND:
        k = ease_out(seg(lt, BOX_LAND + 0.02, 3.15))
        kk = 0.20 + 0.80 * k
        PV3.ink_spill(ctx, 386 + 6 * k, 1232, k=kk, t=t, seed=7)
        PV3.inkbox(ctx, 488, 1192, 0.74, ang=-1.55, open_mouth=1.0)
        # nắp bay ra
        if lt < 2.25:
            u = ease_out(seg(lt, BOX_LAND, 2.25))
            lx = _lerp(530, 330, u); ly = _lerp(1130, 1262, u) - 70 * 4 * u * (1 - u)
            PV3.inkbox_lid(ctx, lx, ly, 0.78, ang=0.4 + 1.4 * u)
        else:
            PV3.inkbox_lid(ctx, 330, 1262, 0.78, ang=0.55)
        # bọt mực sủi lên (4.9–5.25: mực bắt đầu 'động đậy')
        bub = seg(lt, 4.55, 4.95)
        if bub > 0.02:
            K.blob(ctx, 452, 1222, 10 + 5 * bub + 1.5 * math.sin(t * 9), (0.055, 0.048, 0.066), seed=705, points=9, amp=1.2, alpha=0.95, sx=1.3, sy=0.6)
            K.brush(ctx, [(438, 1212), (452, 1206), (468, 1212)], 3.0, (0.40, 0.34, 0.50), seed=706, amp=0.8, alpha=0.45 * bub, pass2=False)
        # mắt mực loé trong vũng
        go = seg(lt, 4.10, 4.42) * (1.0 - seg(lt, 5.15, 5.25))
        if go > 0.02:
            _ink_glint(ctx, 360, 1226, op=go * (0.9 + 0.1 * math.sin(t * 7)), alpha=1.0, look=0.8 * ease_io(seg(lt, 4.5, 5.2)))
        # vòi mực nhú ra phía Vối (gợi mở cho S02)
        tip_e = ease_io(seg(lt, 4.72, 5.25))
        if tip_e > 0.02:
            PV3.tendril(ctx, (500, 1234), (505 + 72 * tip_e, 1236 + 22 * tip_e), side=-1.0, g=1.0, seed=93, width=12.0, curl=0.8, t=t)
    vignette(ctx, 0.16, col=(0.22, 0.14, 0.08))


# ================================================================ S02 — VÒI MỰC QUẤN CỔ CHÂN, KÉO VÀO DÒNG XOÁY (5.25–9.42)
# L2: "Nó trườn tới, quấn chặt lấy cổ chân, rồi kéo cậu ngã nhào vào một dòng xoáy đen kịt."
def _vortex_swirl(ctx, cx, cy, rx, ry, t, k=1.0, seed=50, n=4, alpha=1.0):
    """Các vòng xoáy mực elip quay quanh (cx,cy)."""
    if k <= 0.02:
        return
    for i in range(n):
        rr = 1.0 - i * 0.20
        a0 = t * (2.6 + i * 0.7) + i * 1.9
        pts = []
        for j in range(26):
            a = a0 + j / 26.0 * TAU * 0.86
            e = 1.0 - 0.10 * j / 26.0
            pts.append((cx + math.cos(a) * rx * rr * e * k, cy + math.sin(a) * ry * rr * e * k))
        K.brush(ctx, pts, 15.0 - i * 2.2, (0.036, 0.031, 0.044), seed=seed + i, amp=3.5, alpha=0.95 * alpha,
                taper_start=0.55, taper_end=0.12, pass2=False, spacing=8)
        K.brush(ctx, [(x + 3.0, y - 2.2) for (x, y) in pts], 3.4 - i * 0.4, (0.36, 0.29, 0.46), seed=seed + 20 + i, amp=2.0,
                alpha=0.34 * alpha, taper_start=0.2, taper_end=0.6, pass2=False, spacing=9)


def s02_tendril_vortex(ctx, lt, dur, t):
    push = ease_io(seg(lt, 0.0, 2.2))
    WORLD.draw(ctx, (48 + 12 * push, 44 + 6 * push))
    V2.grade(ctx, "dusk", 0.16 + 0.14 * seg(lt, 0.0, 3.0))
    PR.boulder(ctx, 905, 1160, 4.0, seed=41)
    PR.bush(ctx, 150, 1230, 3.6, seed=31, sway=math.sin(t * 1.7) * 0.5)
    PR.pebble(ctx, 618, 1288, 3.8, seed=51)
    PR.small_tuft(ctx, 300, 1320, 3.6, seed=61, sway=0.6)

    VX, VY = 610.0, 1275.0
    CX, CY = 388.0, 1228.0
    # --- trạng thái Vối
    pull0, pull1 = 1.55, 2.30
    if lt < pull0:
        look_dn = ease_io(seg(lt, 0.45, 0.80))
        shock = ease_io(seg(lt, 0.95, 1.15))
        strain = seg(lt, 1.15, 1.55)
        pp = V2.pose(x=VX + 3.0 * math.sin(lt * 43) * shock, y=VY, s=3.7, facing=-1,
                     bob=0.45 * math.sin(t * 2.4) - 0.4 * shock,
                     lean=0.05 * look_dn - 0.10 * shock - 0.14 * strain,
                     crouch=1.2 + 1.4 * shock + 2.2 * strain,
                     head_tilt=0.22 * look_dn - 0.05 * shock, gaze=(0.35 * look_dn, 0.62 * look_dn),
                     hand_near=(6.0 + 3.0 * shock, -35.0 - 5.0 * shock),
                     hand_far=(-4.0 - 5.0 * shock, -37.0 - 9.0 * shock),
                     foot_near=(2.6 + 3.0 * strain, -1.0 * strain), foot_far=(-3.4, 0.0))
        expr = "neutral" if lt < 0.9 else ("surprised" if lt < 1.22 else "scared")
        # nền: nắp, hộp, vũng
        PV3.inkbox_lid(ctx, 330, 1262, 0.78, ang=0.55)
        PV3.ink_spill(ctx, CX, CY + 4, k=0.86 + 0.06 * seg(lt, 0.0, 1.5), t=t, seed=7)
        PV3.inkbox(ctx, 488, 1192, 0.74, ang=-1.55, open_mouth=1.0)
        # vòi mực trườn tới cổ chân
        g1 = ease_out(seg(lt, 0.10, 0.92))
        if g1 > 0.02:
            PV3.tendril(ctx, (512, 1236), (598, 1252), side=-1.0, g=g1, seed=93, width=15.0, curl=0.9, t=t)
        g2 = ease_out(seg(lt, 0.35, 1.15))
        if g2 > 0.02:
            PV3.tendril(ctx, (478, 1242), (566, 1280), side=1.0, g=g2, seed=94, width=11.0, curl=1.1, t=t)
        RIG.draw(ctx, pp, expr=expr)
        # vòng quấn cổ chân (vẽ đè)
        wr = ease_out(seg(lt, 0.92, 1.35))
        if wr > 0.03:
            for k in range(3):
                yy = 1258 - k * 10.0
                rxw = (20.0 - k * 2.0) * (0.5 + 0.5 * wr)
                ctx.save(); ctx.translate(VX + 16, yy)
                pts = [(math.cos(a) * rxw, math.sin(a) * rxw * 0.42 + 6 * math.sin(a + k)) for a in [i / 12.0 * TAU for i in range(13)]]
                K.brush(ctx, pts, 9.5, (0.040, 0.034, 0.048), seed=930 + k, amp=0.9, alpha=0.96 * wr, taper_start=0.3, taper_end=0.3, pass2=False, spacing=5)
                K.brush(ctx, [(x, y - 2.2) for (x, y) in pts], 2.4, (0.36, 0.29, 0.46), seed=940 + k, amp=0.6, alpha=0.42 * wr, pass2=False, spacing=5)
                ctx.restore()
    elif lt < 3.30:
        # bị kéo ngã nhào vào dòng xoáy
        if lt < pull1:
            u = ease_io(seg(lt, pull0, pull1))
            vx = VX - 160 * u; ang = -1.18 * u
            cy_off = -14 * math.sin(math.pi * u)
        else:
            u2 = seg(lt, pull1, 2.85)
            e2 = ease_io(u2)
            vx = _lerp(VX - 160, CX + 6, e2) + 20 * math.sin(u2 * math.pi * 2) * (1 - e2)
            ang = -1.18 - 1.25 * e2 - 5.8 * e2
            cy_off = _lerp(-4, CY - VY + 8, e2)
        ctx.save()
        ctx.translate(vx, VY + (cy_off if lt >= pull1 else (cy_off if lt < pull1 else 0)))
        ctx.rotate(ang)
        # độ phóng to thu nhỏ khi bị hút vào tâm xoáy
        sc_v = 1.0 if lt < pull1 else (1.0 - 0.45 * ease_io(seg(lt, pull1, 2.95)))
        ctx.scale(sc_v, sc_v)
        pp = V2.pose(x=0.0, y=0.0, s=3.7, facing=-1, lean=0.18 + 0.25 * seg(lt, pull0, pull1), crouch=4.0,
                     foot_near=(6.0, -3.0), foot_far=(-6.0, -1.0),
                     hand_near=(14.0, -46.0 + 3 * math.sin(lt * 18)), hand_far=(-11.0, -47.0 + 3 * math.cos(lt * 16)),
                     head_tilt=-0.08, gaze=(0.3, 0.2))
        if lt >= pull1:
            ctx.push_group()
            RIG.draw(ctx, pp, expr="scared")
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(1.0 - seg(lt, 3.02, 3.30))
        else:
            RIG.draw(ctx, pp, expr="scared")
        ctx.restore()
        # vũng mực mở rộng + xoáy
        kv = 0.9 + 0.42 * ease_io(seg(lt, 1.0, 2.6))
        PV3.ink_spill(ctx, CX, CY + 4, k=kv, t=t, seed=7, gloss=False)
        # hố đen ở tâm xoáy
        K.glow(ctx, CX, CY, 150 + 60 * ease_io(seg(lt, 1.4, 2.8)), (0.02, 0.018, 0.03), 0.55, additive=False)
        _vortex_swirl(ctx, CX, CY + 4, 250 * ease_out(seg(lt, 1.2, 2.6)), 78 * ease_out(seg(lt, 1.2, 2.6)), t, k=1.0, seed=50, n=4)
        if lt >= 2.6:
            _vortex_swirl(ctx, CX, CY + 4, 260, 84, t * 1.5, k=1.0, seed=70, n=3, alpha=seg(lt, 2.6, 3.1))
        # hộp mực cũng bị hút trôi vào tâm
        if lt > 2.0:
            ub = ease_io(seg(lt, 2.0, 3.1))
            PV3.inkbox(ctx, _lerp(488, CX + 30, ub), _lerp(1192, CY + 2, ub), 0.74 * (1 - 0.5 * ub), ang=-1.55 - 2.6 * ub, open_mouth=1.0, shadow=False)
    else:
        # chỉ còn xoáy mực cuộn
        kv = 1.32 + 0.10 * seg(lt, 3.3, 4.17)
        PV3.ink_spill(ctx, CX + 20, CY + 6, k=kv, t=t, seed=7, gloss=False, alpha=0.97)
        K.glow(ctx, CX + 20, CY + 6, 220, (0.02, 0.018, 0.03), 0.6, additive=False)
        _vortex_swirl(ctx, CX + 20, CY + 6, 280, 96, t * 1.8, k=1.0, seed=70, n=4)
    # --- mực dâng từ tâm xoáy nuốt kín khung (chuyển vào S03)
    if lt > 3.42:
        e = ease_in(seg(lt, 3.42, 4.06))
        R0 = 130 + 1500 * e
        pts = []
        for i in range(26):
            a = i / 26.0 * TAU
            wob = 1.0 + 0.10 * math.sin(a * 3 + t * 3.0) + 0.05 * math.sin(a * 7 - t * 2.2)
            pts.append((CX + 20 + math.cos(a) * R0 * wob * 1.05, CY + 6 + math.sin(a) * R0 * wob * 0.98))
        K.fill_shape(ctx, pts, (0.032, 0.028, 0.040), seed=9, amp=14.0, alpha=0.99, spacing=22)
        K.outline(ctx, pts, 10.0, (0.32, 0.26, 0.42), seed=12, amp=6.0, closed=True, alpha=0.35 * (1 - e), double=False)
        fa = ease_in(seg(lt, 3.82, 4.15))
        if fa > 0.01:
            ctx.set_source_rgba(0.045, 0.040, 0.055, fa); ctx.paint()
    vignette(ctx, 0.22, col=(0.10, 0.06, 0.10))


# ================================================================ S03 — RƠI XUYÊN BÓNG TỐI (9.42–11.82)
def s03_tunnel_fall(ctx, lt, dur, t):
    s01_v3(ctx, lt, dur, t)


# ================================================================ S04 — THẢ RƠI "BỤP!" XUỐNG THẢM CỎ DÀI, HOA MẮT, TRỜI NGẢ CHIỀU (11.82–15.09)
# L3 (tiếp): "…rồi thả rơi cái bụp xuống một thảm cỏ dài. Hoa mắt, chóng mặt, trời đã ngả về chiều."
def s04_grass_landing(ctx, lt, dur, t):
    LAND = 0.66
    dusk = 0.30 + 0.34 * ease_io(seg(lt, 1.9, 3.2))
    WORLD.draw(ctx, (62, 50))
    V2.grade(ctx, "dusk", dusk)
    # mặt trời chiều thấp bên phải
    sun_a = 0.20 + 0.20 * ease_io(seg(lt, 1.6, 3.2))
    K.glow(ctx, 820, 640 - 40 * seg(lt, 1.5, 3.2), 430, "fire_lt", sun_a, additive=True)
    PR.boulder(ctx, 905, 1180, 3.8, seed=43)
    PR.bush(ctx, 130, 1260, 3.5, seed=33, sway=math.sin(t * 1.6) * 0.5)
    # hàng cỏ dài phía sau
    PV3.grass_field(ctx, y_base=1350, t=t, density=7, h=0.95, alpha=0.95, seed=84, x0=20, x1=1060, tone=1)
    vx, vy = 560.0, 1410.0
    # --- Vối rơi xuống
    if lt < LAND:
        u = clamp(lt / LAND)
        y = -190 + (vy + 190) * (u ** 1.75)
        ang = -0.42 * (1 - u) + 0.10 * math.sin(u * 9)
        ctx.save(); ctx.translate(vx, y); ctx.rotate(ang)
        pp = V2.pose(x=0, y=0, s=3.9, facing=1, lean=-0.10, crouch=2.0,
                     foot_near=(7.0, -7.0), foot_far=(-2.0, -2.0),
                     hand_near=(14.0, -54.0 + 3 * math.sin(lt * 20)), hand_far=(-12.0, -53.0 + 3 * math.cos(lt * 17)),
                     cloak=3.0, hair=-2.0, head_tilt=0.1)
        RIG.draw(ctx, pp, expr="scared")
        ctx.restore()
        # gió rơi
        for k in range(5):
            sx = 300 + k * 120 + 12 * math.sin(t * 9 + k)
            yy = y - 120 - k * 46
            if yy > 80:
                K.brush(ctx, [(sx, yy), (sx + 6, yy + 90)], 4.5, (0.62, 0.55, 0.48), seed=410 + k, amp=1.5, alpha=0.30, taper_start=0.2, taper_end=0.6, pass2=False)
    else:
        # --- tiếp đất "BỤP!"
        sq = bump(lt, LAND, LAND + 0.45)
        rec = ease_out(seg(lt, LAND + 0.30, LAND + 0.85))
        sit = ease_io(seg(lt, LAND + 0.35, LAND + 1.05))
        rub = bump(lt, 1.25, 2.35)
        look_sky = ease_io(seg(lt, 2.15, 2.7))
        # bụi giấy + cỏ bật lên khi tiếp đất
        if lt < LAND + 0.75:
            u = (lt - LAND) / 0.75
            for k in range(7):
                a = math.pi * (0.05 + 0.9 * k / 6.0)
                dx = math.cos(a) * 130 * ease_out(u) * (1 if k % 2 else -1)
                dy = -math.sin(a) * 46 * ease_out(u) - 26 * u
                K.blob(ctx, vx + dx, vy + 26 + dy, (14 - 7 * u) * (0.7 + 0.3 * (k % 3)), "paper_sh", seed=420 + k, points=8, amp=2.5, alpha=0.5 * (1 - u) ** 1.1, sx=1.25, sy=0.8)
        pp = V2.pose(x=vx, y=vy, s=3.9, facing=1,
                     bob=0.5 * math.sin(t * 2.4) - 1.4 * sq + 3.0 * rec * 0.2,
                     lean=0.05 + 0.26 * sq + 0.16 * sit,
                     crouch=3.0 + 6.5 * sq + 5.5 * sit,
                     head_tilt=0.15 * sq + 0.12 * math.sin(lt * 3.1) * (1 - look_sky) - 0.18 * look_sky,
                     gaze=(0.25 + 0.45 * look_sky, 0.38 * (1 - look_sky) - 0.45 * look_sky),
                     foot_near=(3.0 + 3.0 * sit, 0), foot_far=(-3.0 - 1.5 * sit, -1.0 * sit),
                     hand_near=(6.5 + 7.0 * rub - 2.0 * look_sky, -35.0 - 13.5 * rub - 2.0 * sit),
                     hand_far=(-4.0 - 4.0 * sit, -36.0 + 3.0 * sit),
                     sh=1.0 - 0.06 * sq, sw=1.0 + 0.05 * sq)
        expr = "surprised" if lt < 1.05 else ("tired" if lt < 2.15 else "worried")
        RIG.draw(ctx, pp, expr=expr)
        # sao hoa mắt
        st = seg(lt, 0.95, 1.25) * (1 - seg(lt, 2.2, 2.6))
        if st > 0.02:
            PV3.dizzy_stars(ctx, vx - 6, vy - 262 + 8 * math.sin(lt * 5), t=t, k=st, rx=92, ry=24, s=1.25, n=4)
            for k in range(2):
                aa = t * 2.6 + k * math.pi
                K.brush(ctx, [(vx - 6 + math.cos(aa) * 60, vy - 190 + math.sin(aa) * 16), (vx - 6 + math.cos(aa + 0.7) * 96, vy - 190 + math.sin(aa + 0.7) * 24)], 5.0, "ink_fade", seed=440 + k, amp=1.5, alpha=0.4 * st, taper_start=0.4, taper_end=0.2, pass2=False)
        # chữ BỤP!
        if LAND - 0.02 < lt < LAND + 0.62:
            u = (lt - LAND) / 0.62
            sc = 1.35 - 0.35 * ease_out(min(1.0, u * 3.2))
            PV3.sfx_text(ctx, "BỤP!", 760, 1010, 106, "paper_lt", "ink", rot=0.10, alpha=clamp(2.4 * (1 - u)), scale=sc, seed=5)
            if u < 0.5:
                PR.pink_light_ring(ctx, vx, vy + 10, 80 + 320 * ease_out(u * 2), t=t, alpha=0.5 * (1 - u * 2))
    # hàng cỏ dài phía trước (che chân, rẽ lối khi tiếp đất)
    imp = bump(lt, LAND, LAND + 0.55) if lt >= LAND else 0.0
    PV3.grass_field(ctx, y_base=1520, t=t, density=8, h=1.18, alpha=1.0, seed=88, x0=0, x1=1080, tone=2)
    for (gx, sgn, sd) in [(430, -1, 501), (700, 1, 502), (560, -1, 503), (860, 1, 504)]:
        PV3.tall_grass(ctx, gx, 1500, h=1.25 + 0.15 * (sd % 2), seed=sd, t=t, n=6, lean=sgn * 0.55 * imp)
    vignette(ctx, 0.18, col=(0.26, 0.16, 0.10))


# ================================================================ S05 — XOA XOA QUANH NGƯỜI, CHẠM QUYỂN SÁCH CŨ, MỞ RA (15.09–20.18)
# L4: "Vối xoa xoa xung quanh, tay chạm phải một quyển sách cũ. Vừa mở ra, những dòng chữ tự hiện lên:"
def s05_groping_book(ctx, lt, dur, t):
    cam = (150 + 10 * ease_io(seg(lt, 0, 2.5)), 68)
    WORLD.draw(ctx, cam)
    V2.grade(ctx, "dusk", 0.68 + 0.06 * seg(lt, 0, dur))
    K.glow(ctx, 840, 650, 400, "fire_lt", 0.20, additive=True)
    PR.boulder(ctx, 905, 1175, 3.8, seed=43)
    PR.bush(ctx, 130, 1262, 3.5, seed=33, sway=math.sin(t * 1.6) * 0.5)
    PV3.grass_field(ctx, y_base=1340, t=t, density=7, h=0.90, alpha=0.95, seed=85, x0=20, x1=1060, tone=1)

    VX, VY = 420.0, 1405.0
    BX, BY = 664.0, 1462.0          # sách nằm trong cỏ
    touch = ease_out(seg(lt, 1.62, 1.98))
    lift = ease_io(seg(lt, 1.98, 2.56))     # nhấc sách lên
    open_ = ease_io(seg(lt, 2.52, 3.12))    # sách mở & bay lên trước mặt
    phase_c = seg(lt, 2.55, 3.20)           # 0..1

    # --- sách đóng trên cỏ (trước khi mở)
    if lt < 2.80:
        bg_a = 1 - seg(lt, 2.56, 2.78)
        if lift <= 0.001:
            PV3.closed_book(ctx, BX, BY, 0.66, ang=0.22, glow_a=0.25 + 0.75 * touch + 0.12 * math.sin(t * 6.0), alpha=bg_a)
        else:
            gx, gy = _lerp(BX, 640, lift), _lerp(BY, 1330, lift)
            PV3.closed_book(ctx, gx, gy, _lerp(0.66, 0.92, lift), ang=_lerp(0.22, -0.10, lift), glow_a=0.55 + 0.35 * lift + 0.10 * math.sin(t * 6.0), alpha=bg_a)

    # --- Vối
    pat = (lt < 1.72)
    lookL = bump(lt, 0.15, 0.80); lookR = bump(lt, 0.78, 1.45)
    up_b = ease_io(seg(lt, 2.50, 3.05))
    if pat:
        bend = 1.0
        pp = pose(x=VX - 22 * seg(lt, 0.9, 1.6), y=VY, s=3.9, facing=1,
                  bob=0.45 * math.sin(t * 2.4), lean=0.30, crouch=7.6,
                  head_tilt=0.16 * lookL - 0.12 * lookR - 0.10 * touch,
                  gaze=(-0.55 * lookL + 0.65 * lookR + 0.45 * touch, 0.42 - 0.25 * touch),
                  hand_near=(9.0 + 5.8 * math.sin(lt * 5.4) + 3.0 * touch, -20.0 + 4.0 * math.cos(lt * 4.3) - 3.0 * touch),
                  hand_far=(-3.6 - 4.0 * bump(lt, 0.4, 1.0), -28.0 + 2.0 * math.sin(lt * 3.7)),
                  foot_near=(3.0, 0), foot_far=(-3.0, 0))
        expr = "tired" if lt > 0.55 else "worried"
    else:
        ob = ease_io(seg(lt, 2.58, 3.14))
        pp = pose(x=VX - 22, y=VY, s=3.9, facing=1,
                  bob=0.45 * math.sin(t * 2.4), lean=_lerp(0.30, 0.07, lift + open_) - 0.05 * up_b,
                  crouch=_lerp(7.6, 2.8, lift),
                  head_tilt=_lerp(0.06, -0.12, up_b), gaze=(_lerp(0.45, 0.42, up_b), _lerp(0.15, -0.50, up_b)),
                  hand_near=(_lerp(_lerp(12.0, 12.5, lift), 16.5, ob) + 0.5 * math.sin(lt * 8) * (1 - lift) * (1 - ob),
                             _lerp(_lerp(-22.0, -40.0, lift), -81.0, ob) - 1.0 * up_b),
                  hand_far=(-3.6 + 4.0 * lift, _lerp(-28.0, -35.0, lift)),
                  foot_near=(3.0, 0), foot_far=(-3.0, 0))
        expr = "surprised" if lt < 2.35 else ("hopeful" if lt < 3.35 else "worried")
    RIG.draw(ctx, pp, expr=expr)
    # bụi giấy khi xoa tay quanh cỏ
    if pat:
        for k in range(3):
            uu = (lt * 1.7 + k * 0.37) % 1.0
            px = 600 + 30 * k + 16 * math.sin(lt * 5 + k)
            K.blob(ctx, px, VY + 20 - 16 * uu, 7 + 4 * uu, "paper_sh", seed=510 + k, points=8, amp=1.8, alpha=0.42 * (1 - uu), sx=1.2, sy=0.8)
    # chớp sáng khi chạm sách
    if 1.86 < lt < 2.45:
        u = (lt - 1.86) / 0.59
        PR.sparkle(ctx, BX + 4, BY - 28, 52 * (1 - u * 0.4), alpha=clamp(1.5 * (1 - u)), rot=u * 1.2, seed=51)
        PR.pink_light_ring(ctx, BX, BY - 4, 40 + 130 * ease_out(u), t=t, alpha=0.42 * (1 - u))

    # --- sách mở bay lên trước mặt
    if lt >= 2.58:
        bx = 652.0
        by = _lerp(1330, 930, ease_io(seg(lt, 2.60, 3.20)))
        sc = _lerp(0.92, 1.68, ease_io(seg(lt, 2.60, 3.20)))
        a = seg(lt, 2.58, 2.80)
        fl = seg(lt, 2.86, 3.34)
        if fl >= 0.995:
            fl = 0.0
        gl = 0.55 + 0.35 * seg(lt, 3.3, 4.2) + 0.08 * math.sin(t * 4.0)
        PV3.open_book(ctx, bx, by, sc, ang=-0.015, alpha=a, glow_a=gl, flip=fl)
        # chữ viết trên trang phải
        if lt > 3.45:
            s_book = sc
            p1 = PV3.book_xy(bx, by, s_book, -0.015, (67, -24))
            p2 = PV3.book_xy(bx, by, s_book, -0.015, (65, 14))
            rv1 = seg(lt, 3.50, 3.98)
            rv2 = seg(lt, 4.02, 4.52)
            K.glow(ctx, p1[0], p1[1] + 10, 190, "paper_lt", 0.20, additive=True)
            _text_wipe(ctx, "Trước khi", p1[0], p1[1], K.FONT_HAND, 52, "ink", rv1, "cm", wght=800)
            _text_wipe(ctx, "trời tối,", p2[0], p2[1], K.FONT_HAND, 58, "ink", rv2, "cm", wght=800)
            ul = ease_out(seg(lt, 4.50, 4.85))
            if ul > 0.02:
                q0 = PV3.book_xy(bx, by, s_book, -0.015, (20, 46)); q1 = PV3.book_xy(bx, by, s_book, -0.015, (20 + 92 * ul, 46))
                K.brush(ctx, [q0, ((q0[0] + q1[0]) / 2, q0[1] + 3), q1], 6.5, "red", seed=57, amp=2.0, alpha=0.9 * ul, taper_start=0.4, taper_end=0.2, pass2=False)
    # cỏ tiền cảnh
    PV3.grass_field(ctx, y_base=1520, t=t, density=8, h=1.16, alpha=1.0, seed=86, x0=0, x1=1080, tone=2)
    PV3.tall_grass(ctx, 250, 1500, h=1.3, seed=517, t=t, n=6)
    PV3.tall_grass(ctx, 880, 1505, h=1.2, seed=518, t=t, n=6)
    vignette(ctx, 0.20, col=(0.24, 0.14, 0.10))


# ================================================================ S06 — CẬN CẢNH SÁCH HIỆN NHIỆM VỤ (20.18–24.35)
# L5: "Trước khi trời tối, hãy tìm đủ hai Cỏ Khô, hai Cành Khô và một Đá Lửa quanh bản đồ."
def _mini_map(ctx, x, y, a=1.0, t=0.0, sc=1.0):
    """Mẩu bản đồ nguệch ngoạc: đường nét đứt + dấu X đỏ + mũi tên."""
    if a <= 0.02:
        return
    ctx.save()
    ctx.translate(x, y); ctx.scale(sc, sc); ctx.translate(-x, -y)
    pts = [(x - 86, y - 46), (x - 20, y - 54), (x + 46, y - 48), (x + 92, y - 34), (x + 84, y + 34), (x + 20, y + 46), (x - 44, y + 42), (x - 90, y + 28)]
    K.shape(ctx, pts, K.mix("paper", "cream", 0.5), "ink", 3.0, seed=611, amp=1.6, alpha=0.96 * a)
    # nét đứt đường đi
    trail = [(x - 62, y + 18), (x - 30, y + 2), (x + 2, y + 12), (x + 30, y - 14), (x + 54, y - 20)]
    for k in range(len(trail) - 1):
        for j in range(3):
            u0 = j / 3.0 + 0.04; u1 = u0 + 0.22
            ax = _lerp(trail[k][0], trail[k + 1][0], u0); ay = _lerp(trail[k][1], trail[k + 1][1], u0)
            bx = _lerp(trail[k][0], trail[k + 1][0], u1); by = _lerp(trail[k][1], trail[k + 1][1], u1)
            K.brush(ctx, [(ax, ay), (bx, by)], 3.2, "umber_dk", seed=620 + k * 3 + j, amp=0.6, alpha=0.85 * a, pass2=False)
    # dấu X đỏ
    K.brush(ctx, [(x + 44, y - 32), (x + 64, y - 8)], 5.5, "red", seed=631, amp=1.2, alpha=a, pass2=False)
    K.brush(ctx, [(x + 64, y - 32), (x + 44, y - 8)], 5.5, "red", seed=632, amp=1.2, alpha=a, pass2=False)
    # bụi cỏ & cây tí hon
    for k, (dx, dy) in enumerate([(-58, -20), (-18, 26), (22, -30), (-36, -32)]):
        K.brush(ctx, [(x + dx, y + dy), (x + dx + 3, y + dy - 12)], 2.6, "sage_dk", seed=640 + k, amp=0.5, alpha=0.85 * a, pass2=False)
        K.brush(ctx, [(x + dx + 5, y + dy), (x + dx + 6, y + dy - 9)], 2.2, "umber_lt", seed=650 + k, amp=0.5, alpha=0.8 * a, pass2=False)
    ctx.restore()


def s06_book_mission(ctx, lt, dur, t):
    WORLD.draw(ctx, (196, 82))
    V2.grade(ctx, "dusk", 0.86)
    ctx.set_source_rgba(0.10, 0.06, 0.10, 0.34); ctx.paint()
    K.glow(ctx, 540, 860, 640, "fire_lt", 0.16 + 0.04 * math.sin(t * 2.6), additive=True)
    bx, by, sc, ang = 540.0, 884.0, 3.24, -0.012
    PV3.open_book(ctx, bx, by, sc, ang=ang, glow_a=0.80 + 0.10 * math.sin(t * 3.0))
    def B(px, py):
        return PV3.book_xy(bx, by, sc, ang, (px, py))
    # ---------------- TRANG TRÁI
    hx, hy = B(-64, -68)
    hv = ease_out(seg(lt, 0.04, 0.46))
    if hv > 0.02:
        K.draw_text(ctx, "NHIỆM VỤ", hx, hy - 10 * (1 - hv), K.FONT_GOTH, 52, "ink", "cm", alpha=min(1.0, hv * 1.5), wght=800, spacing=2)
        ul = ease_out(seg(lt, 0.30, 0.70))
        if ul > 0.02:
            a0 = B(-110, -48); a1 = B(-110 + 92 * ul, -48)
            K.brush(ctx, [a0, ((a0[0] + a1[0]) / 2, a0[1] + 4), a1], 6.0, "red", seed=603, amp=1.8, alpha=0.9, taper_start=0.4, taper_end=0.2, pass2=False)
    t1x, t1y = B(-64, -26); t2x, t2y = B(-66, 3)
    _text_wipe(ctx, "Trước khi", t1x, t1y, K.FONT_HAND, 56, "ink", seg(lt, 0.06, 0.40), "cm", wght=800)
    _text_wipe(ctx, "trời tối,", t2x, t2y, K.FONT_HAND, 62, "ink", seg(lt, 0.34, 0.74), "cm", wght=800)
    h2x, h2y = B(-64, 32)
    _text_wipe(ctx, "hãy tìm đủ:", h2x, h2y, K.FONT_HAND2, 34, "ink_fade", seg(lt, 0.72, 1.02), "cm")
    # bản đồ nhỏ + chú thích (gọn trong trang trái)
    lx, ly = B(-64, 50)
    _text_wipe(ctx, "quanh bản đồ", lx, ly, K.FONT_HAND2, 33, "ink_fade", seg(lt, 3.45, 3.90), "cm")
    ma = seg(lt, 3.20, 3.56)
    if ma > 0.02:
        mx, my = B(-62, 79)
        _mini_map(ctx, mx, my, a=ma * 0.97, t=t, sc=0.74 * (0.7 + 0.3 * ease_out(seg(lt, 3.20, 3.62))))
    # ---------------- TRANG PHẢI: 3 nguyên liệu (icon bên trái, chữ bên phải)
    rows = [
        (0.90, 1.32, "Cỏ Khô", "×2 Cỏ Khô", -60),
        (2.02, 2.46, "Cành", "×2 Cành Khô", 4),
        (2.86, 3.28, "Đá", "×1 Đá Lửa", 68),
    ]
    for ri, (t0, t1, kind, label, py) in enumerate(rows):
        if lt < t0:
            continue
        ap = ease_out(seg(lt, t0, t1))
        pop = 1.0 + 0.18 * bump(lt, t0, t0 + 0.34)
        icol = B(24, py - 4)
        lx, ly = B(82, py)
        if kind == "Cỏ Khô":
            PR.dry_grass(ctx, icol[0], icol[1] + 28, 2.45 * pop, seed=1 + ri, t=0.3 + 0.2 * ri, sway_amp=0.6)
        elif kind == "Cành":
            PR.twig(ctx, icol[0], icol[1] + 22, 2.55 * pop, seed=2 + ri, t=0.3)
        else:
            PR.flint(ctx, icol[0], icol[1] + 22, 2.65 * pop, seed=3 + ri, t=0.3, spark=(lt < t1 + 0.25))
        _text_wipe(ctx, label, lx, ly, K.FONT_HAND2, 40, "ink", seg(lt, t0 + 0.05, t1 + 0.12), "cm")
        # gạch chân đỏ + sao nhỏ
        ul = ease_out(seg(lt, t0 + 0.26, t0 + 0.56))
        if ul > 0.02:
            K.brush(ctx, [(lx - 92, ly + 28), (lx - 92 + 92 * ul, ly + 31), (lx - 92 + 184 * ul, ly + 27)], 5.0, "red", seed=660 + ri, amp=1.5, alpha=0.82 * (0.6 + 0.4 * ul), taper_start=0.4, taper_end=0.25, pass2=False)
        if lt < t0 + 0.50:
            u = (lt - t0) / 0.50
            PR.sparkle(ctx, lx + 78, ly - 36, 34 * (1 - u * 0.4), alpha=clamp(1.4 * (1 - u)), rot=u * 1.3, seed=60 + ri)
    # bụi sáng bay lơ lửng
    for k in range(8):
        uu = (t * 0.22 + k / 8.0) % 1.0
        ex = 180 + 720 * K.h01(71, k, "x") + 22 * math.sin(t * 0.9 + k)
        ey = 1320 - uu * 360
        K.blob(ctx, ex, ey, 3.5 + 2.5 * (1 - uu), "fire_lt", seed=670 + k, points=6, amp=0.5, alpha=0.5 * math.sin(math.pi * uu))
    vignette(ctx, 0.30, col=(0.06, 0.04, 0.08))


# ================================================================ S07 — VỐI ƯỚT LẠNH, BỤNG CỒN CÀO (24.35–29.62)
# L6 V: "Ôi, sao người mình ướt quá vậy nè… lạnh quá!" · L7: "Cậu ướt sũng, lạnh cóng, bụng cồn cào."
def s07_voi_wet_cold(ctx, lt, dur, t):
    WORLD.draw(ctx, (58 + 6 * seg(lt, 0, dur), 48))
    V2.grade(ctx, "dusk", 0.80 + 0.06 * seg(lt, 0, dur))
    K.glow(ctx, 840, 660, 380, "fire_lt", 0.16, additive=True)
    PR.boulder(ctx, 905, 1178, 3.8, seed=43)
    PR.bush(ctx, 125, 1265, 3.5, seed=33, sway=math.sin(t * 1.6) * 0.5)
    PV3.grass_field(ctx, y_base=1340, t=t, density=7, h=0.90, alpha=0.95, seed=85, x0=20, x1=1060, tone=1)
    # sách mở nằm trên cỏ bên phải, phát sáng nhẹ
    bk_glow = 0.42 + 0.16 * seg(lt, 4.3, 4.9) + 0.10 * math.sin(t * 3.1)
    PV3.open_book(ctx, 748, 1462, 0.62, ang=0.14, glow_a=bk_glow, flip=0.0)

    VX, VY = 470.0, 1405.0
    d = dict((k, v) for (_, v, k) in stats_at(t))
    cold = clamp((d["uot"] - 0.52) / 0.30)
    shiver = math.sin(lt * 40.0) * cold
    look_book = ease_io(seg(lt, 4.30, 4.85))
    growl = seg(lt, 3.30, 3.55) * (1 - seg(lt, 4.45, 4.72))
    speaking = 0.05 < lt < 2.10
    # vũng nước mực dưới chân
    ctx.save(); ctx.translate(VX, VY + 16); ctx.scale(1.0, 0.22)
    rr = 72 * (0.55 + 0.45 * cold)
    ctx.new_path(); ctx.arc(0, 0, rr, 0, TAU); ctx.set_source_rgba(0.36, 0.52, 0.58, 0.40 * cold); ctx.fill()
    ctx.new_path(); ctx.arc(0, 0, rr, 0, TAU); ctx.set_source_rgba(*K.col("ink", 0.50 * cold)); ctx.set_line_width(5.0); ctx.stroke()
    ctx.restore()
    pp = pose(x=VX + 2.4 * shiver, y=VY, s=3.95, facing=1,
              bob=0.45 * math.sin(t * 2.4) - 0.55 * cold + 0.30 * math.sin(lt * 19.0) * cold,
              sh=1.0 - 0.022 * cold + 0.014 * math.sin(lt * 36.0) * cold,
              crouch=2.4 + 2.9 * cold + 0.7 * cold * math.sin(lt * 17.0),
              lean=0.06 + 0.10 * cold - 0.05 * look_book,
              head_tilt=0.10 * cold + 0.05 * math.sin(lt * 15.0) * cold - 0.10 * look_book,
              gaze=(0.18 + 0.42 * look_book, 0.30 * look_book + 0.12 * cold),
              hand_near=(5.0 - 6.2 * cold, -36.5 - 8.0 * cold),
              hand_far=(-3.6 + 6.4 * cold, -37.0 - 5.5 * cold),
              mouth_open=(0.22 + 0.42 * abs(math.sin(lt * 9.6)) * (0.6 + 0.4 * math.sin(lt * 2.7) ** 2)) if speaking else None)
    expr = "worried" if (lt < 2.2 or lt > 4.3) else "tired"
    RIG.draw(ctx, pp, expr=expr)
    # giọt nước nhỏ từ tóc / vạt áo
    if cold > 0.03:
        for k, (dx, dy0, ph0) in enumerate([(-34, 0, 0.05), (24, 4, 0.42), (-46, 178, 0.62), (48, 190, 0.22), (-40, 300, 0.78), (42, 306, 0.52)]):
            uu = (lt * 1.65 + ph0) % 1.0
            a = cold * (1 - uu) ** 0.8
            if a < 0.05:
                continue
            dxp = VX + dx + 5 * math.sin(lt * 9 + k); dyp = (VY - 350) + dy0 + 126 * (uu ** 1.45)
            pts = [(dxp, dyp - 13), (dxp + 6.5, dyp - 3), (dxp + 5.5, dyp + 6), (dxp, dyp + 9), (dxp - 5.5, dyp + 6), (dxp - 6.5, dyp - 3)]
            K.shape(ctx, pts, (0.62, 0.80, 0.85), "ink", 2.4, seed=300 + k, amp=0.35, alpha=clamp(a * 1.25))
    # hơi thở lạnh
    for k in range(2):
        uu = (lt * 1.05 + k * 0.5) % 1.0
        a = cold * (1 - uu) * 0.38
        if a > 0.03:
            K.blob(ctx, VX + 38 + 22 * uu, VY - 250 - 18 * uu - k * 9, 9 + 14 * uu, "paper_lt", seed=320 + k, points=8, amp=1.6, alpha=a, sx=1.25, sy=0.85)
    # bụng cồn cào
    if growl > 0.02:
        draw_growl(ctx, VX + 34, VY - 104, u=growl, flip=1, t=t, seed=61, scale=1.05)
        draw_growl_text(ctx, VX + 112, VY - 140, alpha=clamp(growl * 1.25), scale=1.1)
    # cỏ tiền cảnh
    PV3.grass_field(ctx, y_base=1522, t=t, density=8, h=1.16, alpha=1.0, seed=86, x0=0, x1=1080, tone=2)
    PV3.tall_grass(ctx, 240, 1502, h=1.25, seed=717, t=t, n=6)
    PV3.tall_grass(ctx, 890, 1506, h=1.2, seed=718, t=t, n=6)
    vignette(ctx, 0.22, col=(0.16, 0.12, 0.16))


# ================================================================ S08 — TRANG LUẬT: "ĐỪNG ĐỂ TRỜI TỐI." (29.62–33.41)
# L7 (tiếp): "Quyển sách chỉ giục một việc: gom đủ nguyên liệu, làm thành bó đuốc, trước khi mặt trời tắt hẳn."
def s08_rule_card(ctx, lt, dur, t):
    ctx.set_source_rgb(*K.mix("paper_lt", "paper", 0.25)); ctx.paint()
    cx, cy, R = 540, 760, 168
    grow = ease_out(seg(lt, 0.0, 0.72))
    K.glow(ctx, cx, cy, 420, "fire_lt", 0.30 * grow, additive=False)
    K.blob(ctx, cx, cy, R * 0.96, "paper_lt", seed=21, points=16, amp=R * 0.03, alpha=0.95 * grow)
    n = 20
    ring = [(cx + math.cos(a) * R * (1 + 0.025 * math.sin(a * 5 + 1)), cy + math.sin(a) * R * (1 + 0.03 * math.cos(a * 4))) for a in [i / n * TAU for i in range(n + 1)]]
    kn = max(2, int(len(ring) * grow))
    if grow > 0.05:
        K.brush(ctx, ring[:kn], 9.0, "ink", seed=22, amp=3.0, taper_start=0.5, taper_end=0.5, pass2=False, spacing=8)
        for k in range(12):
            a = k / 12 * TAU + 0.26
            ap = ease_out(seg(lt, 0.14 + k * 0.038, 0.38 + k * 0.038))
            if ap > 0.02:
                r0, r1 = R + 34, R + 34 + 70 * ap
                K.brush(ctx, [(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a + 0.06) * (r0 + r1) / 2, cy + math.sin(a + 0.06) * (r0 + r1) / 2), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)], 7.5, "ink", seed=30 + k, amp=2.5, taper_start=0.6, taper_end=0.2, pass2=False, spacing=8)
        if grow > 0.75:
            K.hatch(ctx, [(cx - R * 0.9, cy - R * 0.8), (cx + R * 0.9, cy - R * 0.8), (cx + R * 0.9, cy + R * 0.9), (cx - R * 0.9, cy + R * 0.9)], angle=-28, spacing=15, width=3.0, color="umber_dk", seed=23, alpha=0.25 * seg(grow, 0.75, 1.0), amp=2.0, smooth=False)
    # gạch chéo đỏ son
    sp = ease_out(seg(lt, 0.26, 0.82))
    if sp > 0.02:
        x0, y0, x1, y1 = 250, 500, 850, 1010
        xm = x0 + (x1 - x0) * sp; ym = y0 + (y1 - y0) * sp
        K.brush(ctx, [(x0, y0), ((x0 + xm) / 2 + 14, (y0 + ym) / 2 - 14), (xm, ym)], 26.0, "red", seed=41, amp=4.0, taper_start=0.55, taper_end=0.35, pass2=False, spacing=10)
    # chữ
    ta = ease_out(seg(lt, 0.10, 0.66))
    if ta > 0.01:
        y1 = 1232 - 18 * (1 - ta); y2 = 1418 - 18 * (1 - ta)
        K.draw_text(ctx, "ĐỪNG ĐỂ", 540, y1, K.FONT_HAND, 174, "ink", "cm", alpha=ta, wght=900, jitter=1.8, seed=7)
        K.draw_text(ctx, "TRỜI TỐI.", 540, y2, K.FONT_HAND, 174, "ink", "cm", alpha=ta, wght=900, jitter=1.8, seed=9)
        up = ease_out(seg(lt, 0.78, 1.28))
        if up > 0.02:
            K.brush(ctx, [(300, y2 + 114), (440, y2 + 126), (640, y2 + 112), (int(300 + 480 * up), y2 + 120)], 14.0, "red", seed=43, amp=3.5, alpha=0.95, taper_start=0.4, taper_end=0.25, pass2=False, spacing=9)
    if lt > 0.95:
        K.draw_text(ctx, "luật số 1 của Xứ Mực", 540, 1610, K.FONT_HAND2, 42, "ink_fade", "cm", alpha=seg(lt, 0.95, 1.35))
    # mực tràn vào lòng chữ "Ố" + hai mắt mở ra (khi "mặt trời tắt hẳn")
    bx, by, brx, bry = BOWL
    flood = ease_out(seg(lt, 2.50, 2.78)) * (1.0 - seg(lt, 3.52, 3.72))
    if flood > 0.005:
        ctx.save(); ctx.translate(bx, by); ctx.scale(brx, bry)
        K.blob(ctx, 0, 0, 1.06, INK, seed=515, points=14, amp=0.045, alpha=flood * 0.97)
        ctx.restore()
        op = 0.04 + 0.96 * ease_out(seg(lt, 2.60, 2.86)) * (1.0 - ease_io(seg(lt, 3.36, 3.54)))
        lookx = -0.38 + 0.78 * ease_io(seg(lt, 2.92, 3.26))
        V2._mini_eyes(ctx, bx, by, op, lookx, alpha=clamp(flood * 1.4))
    vignette(ctx, 0.16, col=(0.25, 0.18, 0.10))


# ================================================================ S09 — SÁU NGÀY TỚI LỄ HỘI ĐÈN MỰC (33.41–38.28)
# L8: "Còn sáu ngày nữa là Lễ hội Đèn Mực. Nhưng muốn tới được đó, trước tiên cậu phải sống sót qua đêm nay."
def _lantern(ctx, x, y, s=1.0, a=1.0, t=0.0, seed=0):
    if a <= 0.02:
        return
    sway = 4.0 * math.sin(t * 1.3 + seed * 1.1)
    x = x + sway * s
    K.glow(ctx, x, y, 92 * s, "fire_lt", 0.42 * a, additive=True)
    K.glow(ctx, x, y, 46 * s, "fire", 0.50 * a, additive=True)
    body = [(x - 17 * s, y - 22 * s), (x + 17 * s, y - 22 * s), (x + 21 * s, y), (x + 16 * s, y + 24 * s), (x - 16 * s, y + 24 * s), (x - 21 * s, y)]
    K.shape(ctx, body, K.mix("fire_lt", "cream", 0.25), "ink", 2.4 * s, seed=900 + seed, amp=0.9 * s, alpha=a)
    for k in range(2):
        K.brush(ctx, [(x - 14 * s + k * 5 * s, y - 20 * s), (x - 17 * s + k * 5 * s, y + 22 * s)], 1.6 * s, "umber_dk", seed=910 + seed * 3 + k, amp=0.4, alpha=0.55 * a, pass2=False)
    K.shape(ctx, [(x - 11 * s, y - 27 * s), (x + 11 * s, y - 27 * s), (x + 9 * s, y - 21 * s), (x - 9 * s, y - 21 * s)], "ink", "ink", 1.0, seed=920 + seed, amp=0.4, alpha=a, smooth=False)
    K.brush(ctx, [(x, y + 24 * s), (x + 2 * s, y + 36 * s)], 2.6 * s, "red", seed=930 + seed, amp=0.6, alpha=0.9 * a, pass2=False)
    # đốm lửa bên trong
    K.blob(ctx, x, y + 2 * s, 6.5 * s * (0.9 + 0.12 * math.sin(t * 9 + seed)), "cream", seed=940 + seed, points=8, amp=0.6 * s, alpha=0.85 * a)


def s09_festival_book(ctx, lt, dur, t):
    late = ease_io(seg(lt, 2.35, 4.9))
    WORLD.draw(ctx, (190 + 6 * ease_io(seg(lt, 0, 4.5)), 72))
    V2.grade(ctx, "dusk", 0.80 + 0.14 * late)
    K.glow(ctx, 830, 690, 340, "fire_lt", 0.26 - 0.08 * late, additive=True)
    PR.boulder(ctx, 140, 1350, 3.8, seed=44)
    PR.bush(ctx, 890, 1405, 3.5, seed=35, sway=math.sin(t * 1.6) * 0.5)
    PR.small_tuft(ctx, 300, 1320, 3.4, seed=65, sway=0.4)
    PR.small_tuft(ctx, 640, 1360, 3.4, seed=67, sway=0.5)
    # --- 6 chiếc đèn lồng Lễ hội (thắp lần lượt)
    for i in range(6):
        ca = ease_out(seg(lt, 0.30 + i * 0.24, 0.62 + i * 0.24))
        a = ca * (1.0 - 0.38 * bump(lt, 2.35, 3.35))
        lx = 636 + i * 62; ly = 520 - 16 * math.sin(i * 1.3) - 10 * ca
        if ca > 0.02:
            _lantern(ctx, lx, ly, 0.72 * (0.7 + 0.3 * ca), a=a, t=t, seed=i)
    la = seg(lt, 0.35, 0.85)
    if la > 0.02:
        K.draw_text_outline(ctx, "LỄ HỘI ĐÈN MỰC", 800, 446, K.FONT_HAND, 54, "ink", "paper_lt", 5.0, "cm", alpha=la, wght=800, rot=-0.02, seed=11)
        K.draw_text_outline(ctx, "còn 6 ngày", 802, 598, K.FONT_HAND2, 34, "ink", "paper_lt", 3.0, "cm", alpha=la * 0.92)
    # --- Vối
    look_up = ease_io(seg(lt, 0.55, 1.0))
    tense = ease_io(seg(lt, 3.25, 3.75))
    low = ease_io(seg(lt, 2.45, 2.95))
    pp = pose(x=430, y=1305, s=3.85, facing=1,
              bob=0.45 * math.sin(t * 2.4), lean=0.02 - 0.03 * tense,
              crouch=1.2 + 1.8 * low * (1 - tense) + 0.8 * bump(lt, 2.6, 3.3),
              head_tilt=-0.10 * look_up * (1 - 0.5 * low) - 0.06 * tense,
              gaze=(0.55 * (1 - 0.25 * low), -0.30 * look_up * (1 - 0.6 * low) + 0.12 * low),
              hand_near=(10.2 - 2.4 * low, -42.5 + 6.0 * low),
              hand_far=(-3.6 - 2.6 * tense, -37.0 - 8.0 * tense))
    expr = "hopeful" if lt < 2.4 else ("worried" if lt < 3.25 else "determined")
    anchors = RIG.draw(ctx, pp, expr=expr)
    # quyển sách mở trên tay (hạ xuống khi lo lắng)
    ba = 1.0 - seg(lt, 2.55, 2.95)
    if ba > 0.02:
        hx, hy = anchors["hand_near"]
        PV3.open_book(ctx, hx + 46, hy - 14 + 46 * low, 0.60, ang=-0.10 + 0.16 * low, alpha=ba, glow_a=0.62 * (1 - 0.55 * low), flip=(0.0 if lt < 0.2 or lt > 0.72 else seg(lt, 0.2, 0.72)))
    # đường chân trời phía xa (không khí lễ hội)
    if late > 0.4:
        for k in range(4):
            uu = (t * 0.42 + k * 0.26) % 1.0
            K.blob(ctx, 700 + k * 80 + 14 * math.sin(t * 0.8 + k), 860 - uu * 150, 4.5 * (1 - uu * 0.5), "fire_lt", seed=950 + k, points=6, amp=0.5, alpha=0.5 * math.sin(math.pi * uu) * seg(late, 0.4, 1.0))
    vignette(ctx, 0.24, col=(0.22, 0.10, 0.10))


# ================================================================ S10 — LAO ĐI TÌM NGUYÊN LIỆU: NHẶT CỎ KHÔ #1 (38.28–40.73)
# L9: "Không chần chừ, cậu lao đi tìm nguyên liệu. Hai bụi Cỏ Khô nằm ngay ven lối mòn, nhặt một hồi là đủ."
def s10_pick_grass1(ctx, lt, dur, t):
    cam_x = 70 + 26 * ease_io(seg(lt, 1.3, dur))
    begin_zoom(ctx, 1.02, 540, 1080)
    WORLD.draw(ctx, (cam_x, 42))
    V2.grade(ctx, "dusk", 0.80)
    K.glow(ctx, 860, 560, 380, "fire_lt", 0.16, additive=True)
    PR.boulder(ctx, 968, 1188, 4.0, seed=41)
    PR.bush(ctx, 120, 1250, 3.6, seed=31, sway=math.sin(t * 1.7) * 0.5)
    PR.pebble(ctx, 470, 1300, 3.4, seed=52)
    PR.small_tuft(ctx, 250, 1310, 3.4, seed=62, sway=0.5)
    gx, gy = 628, 1090
    PICK = 1.16
    picked = lt > PICK
    vy = 1178.0
    if lt < 0.98:
        # lao vào từ bên trái
        vx = 70 + 560 * ease_out(seg(lt, 0.0, 0.98))
        pp = walk_pose(lt, vx, vy, 3.65, facing=1, speed=13.5, stride=6.6, lift=3.9)
        expr = "determined"
    elif lt < 1.42:
        # cúi nhặt
        vx = 630
        bend = bump(lt, 0.96, 1.42)
        pp = pose(x=vx, y=vy, s=3.65, facing=1, crouch=8.8 * bend, lean=0.36 * bend,
                  head_tilt=0.12 * bend, gaze=(0.52, 0.56 * bend),
                  hand_near=(5 + 8.5 * bend, -36.5 + 29.0 * bend), hand_far=(-3.6 - 2.0 * bend, -37.0 + 4.0 * bend),
                  bob=0.5 * math.sin(t * 2.4))
        expr = "excited" if lt > PICK else "determined"
    else:
        # vọt tiếp sang phải tới bụi cỏ thứ hai
        u = ease_in(seg(lt, 1.42, dur))
        vx = 654 + 300 * u
        y2 = _lerp(vy, 1140, seg(lt, 1.42, dur))
        pp = walk_pose(lt, vx, y2, 3.65 - 0.06 * u, facing=1, speed=15.0, stride=7.2, lift=4.2)
        pp["lean"] = 0.18
        pp["hand_near"] = (8.0, -40.0)
        expr = "excited"
    PR.dry_grass(ctx, gx, gy, 3.7, seed=2, t=t, picked=picked)
    RIG.draw(ctx, pp, expr=expr)
    if PICK < lt < PICK + 0.58:
        u = (lt - PICK) / 0.58
        PR.sparkle(ctx, gx, gy - 48, 44 * (1 - u * 0.4) * (0.6 + 0.4 * math.sin(min(1, u * 2) * math.pi)), alpha=clamp(1.6 * (1 - u)), rot=u * 1.2)
        PR.pink_light_ring(ctx, gx, gy - 8, 40 + 110 * ease_out(u), t=t, alpha=0.45 * (1 - u))
    HUD.draw_popup(ctx, "Cỏ Khô", gx, gy - 78, life=seg(lt, PICK, min(dur - 0.05, PICK + 0.82)), size=60)
    end_zoom(ctx)


# ================================================================ S11 — BỤI CỎ KHÔ #2: NHẶT MỘT HỒI LÀ ĐỦ (40.73–43.27)
def s11_pick_grass2(ctx, lt, dur, t):
    begin_zoom(ctx, 1.02, 540, 1080)
    WORLD.draw(ctx, (118, 46))
    V2.grade(ctx, "dusk", 0.81)
    K.glow(ctx, 860, 570, 380, "fire_lt", 0.15, additive=True)
    PR.boulder(ctx, 900, 1320, 3.7, seed=44)
    PR.bush(ctx, 160, 1270, 3.5, seed=32, sway=math.sin(t * 1.6) * 0.5)
    PR.small_tuft(ctx, 380, 1330, 3.4, seed=64, sway=0.4)
    gx, gy = 640, 1102
    PICK = 0.86
    picked = lt > PICK
    vy = 1188.0
    if lt < 0.60:
        vx = 80 + 545 * ease_out(seg(lt, 0.0, 0.60))
        pp = walk_pose(lt, vx, vy, 3.65, facing=1, speed=13.5, stride=6.6, lift=3.8)
        expr = "determined"
    elif lt < 1.24:
        vx = 628
        bend = bump(lt, 0.58, 1.24)
        look_up = ease_io(seg(lt, 1.02, 1.26))
        pp = pose(x=vx, y=vy, s=3.65, facing=1, crouch=8.8 * bend * (1 - 0.35 * look_up), lean=0.36 * bend - 0.22 * look_up,
                  head_tilt=0.12 * bend - 0.24 * look_up, gaze=(0.52, 0.56 * bend - 0.45 * look_up),
                  hand_near=(5 + 8.5 * bend, -36.5 + 29.0 * bend - 16.0 * look_up), hand_far=(-3.6, -37.0),
                  bob=0.5 * math.sin(t * 2.4))
        expr = "happy" if lt > PICK + 0.08 else "determined"
    else:
        # đứng lên, giơ nắm cỏ mừng rỡ rồi nhìn về phía trước
        up = ease_io(seg(lt, 1.24, 1.62))
        cheer = bump(lt, 1.30, 1.98)
        ahead = ease_io(seg(lt, 1.95, 2.30))
        hop = abs(math.sin(seg(lt, 1.30, 1.98) * math.pi * 2.0)) * clamp(seg(lt, 1.30, 1.98) * (1 - seg(lt, 1.82, 1.98)))
        pp = pose(x=628 + 4 * ahead, y=vy - 14 * hop, s=3.65, facing=1, bob=0.5 * math.sin(t * 2.4) - 0.4 * hop,
                  lean=0.04 - 0.06 * cheer + 0.08 * ahead, crouch=1.2 + 1.5 * ahead,
                  head_tilt=-0.10 * cheer - 0.05 * ahead, gaze=(0.50 + 0.08 * ahead, -0.30 * cheer + 0.08 * ahead),
                  hand_near=(9.0 + 4.0 * cheer + 1.5 * ahead, -46.0 - 14.5 * cheer + 4.0 * ahead),
                  hand_far=(-3.6 - 2.0 * cheer, -37.0 - 4.0 * cheer), foot_near=(2.6, -1.6 * hop), foot_far=(-2.8, -1.0 * hop))
        expr = "happy" if lt < 1.98 else ("determined" if lt < 2.32 else "happy")
    PR.dry_grass(ctx, gx, gy, 3.7, seed=3, t=t, picked=picked)
    RIG.draw(ctx, pp, expr=expr)
    if PICK < lt < PICK + 0.58:
        u = (lt - PICK) / 0.58
        PR.sparkle(ctx, gx, gy - 48, 44 * (1 - u * 0.4) * (0.6 + 0.4 * math.sin(min(1, u * 2) * math.pi)), alpha=clamp(1.6 * (1 - u)), rot=u * 1.2)
        PR.pink_light_ring(ctx, gx, gy - 8, 40 + 110 * ease_out(u), t=t, alpha=0.45 * (1 - u))
    HUD.draw_popup(ctx, "Cỏ Khô", gx, gy - 78, life=seg(lt, PICK, min(dur - 0.05, PICK + 0.78)), size=60)
    # bụi cỏ lau theo cú nhảy mừng
    if 1.30 < lt < 1.98:
        for k in range(4):
            uu = (lt - 1.30 + k * 0.07) / 0.6
            if 0.0 < uu < 1.0:
                K.blob(ctx, 628 + (-40 + 26 * k) * ease_out(uu), vy + 16 - 16 * uu, 9 * (1 - 0.6 * uu), "paper_sh", seed=120 + k, points=7, amp=1.5, alpha=0.38 * (1 - uu))
    end_zoom(ctx)


# ================================================================ S12 — CHẠM VÀO CÀNH KHÔ THỨ HAI… (43.27–44.86)
# L10: "Vừa chạm vào Cành Khô thứ hai…"
def s12_twigs_reach(ctx, lt, dur, t):
    begin_zoom(ctx, 1.03, 540, 1100)
    WORLD.draw(ctx, (196, 78))
    V2.grade(ctx, "dusk", 0.82)
    t1, t2 = 0.56, 1.16
    picked1 = lt > t1; picked2 = lt > t2
    bend1 = bump(lt, 0.24, 0.72); bend2 = ease_io(seg(lt, 0.84, 1.14))
    freeze = ease_io(seg(lt, 1.20, 1.50))
    vx = 905 - 70 * ease_out(seg(lt, 0.0, 0.34))
    vy = 1212.0
    if lt < 0.30:
        pp = walk_pose(lt, vx, vy, 3.65, facing=-1, speed=10.5, stride=5.8, lift=3.2)
        expr = "neutral"
    else:
        bend = max(bend1, bend2 * (1 - 0.12 * freeze))
        look_side = ease_io(seg(lt, 1.24, 1.52))
        pp = pose(x=vx, y=vy, s=3.65, facing=-1, crouch=9 * bend + 2.0 * freeze, lean=0.36 * bend - 0.06 * freeze,
                  head_tilt=0.10 * bend - 0.14 * freeze, gaze=(0.50 + 0.02 * freeze, 0.55 * bend * (1 - 0.72 * freeze) - 0.06 * freeze),
                  hand_near=(5 + 8 * max(bend1, bend2), -36.5 + 28.5 * bend), hand_far=(-3.6 - 2.0 * freeze, -37.0 + 4.0 * freeze),
                  bob=0.5 * math.sin(t * 2.4) * (1 - 0.6 * freeze))
        if t1 + 0.06 < lt < 0.84:
            expr = "happy"
        elif lt < t2 + 0.06:
            expr = "neutral"
        else:
            expr = "surprised"
    PR.twig(ctx, 730, 1222, 3.6, seed=2, t=t, picked=picked1)
    PR.twig(ctx, 672, 1228, 3.6, seed=3, t=t, picked=picked2)
    RIG.draw(ctx, pp, expr=expr)
    if t1 < lt < t1 + 0.50:
        u = (lt - t1) / 0.50
        PR.sparkle(ctx, 730, 1170, 38 * (1 - u * 0.4), alpha=clamp(1.6 * (1 - u)), rot=u)
    if t2 < lt < t2 + 0.50:
        u = (lt - t2) / 0.50
        PR.sparkle(ctx, 672, 1176, 40 * (1 - u * 0.4), alpha=clamp(1.6 * (1 - u)), rot=u + 0.6)
        PR.pink_light_ring(ctx, 672, 1224, 36 + 80 * ease_out(u), t=t, alpha=0.34 * (1 - u))
    HUD.draw_popup(ctx, "Cành Khô", 706, 1118, life=seg(lt, t1, t1 + 0.40), size=56)
    HUD.draw_popup(ctx, "Cành Khô", 668, 1108, life=seg(lt, t2, min(dur - 0.06, t2 + 0.36)), size=54)
    # hiệu ứng "khựng" khi vừa chạm: vệt giật mình
    if 1.20 < lt < 1.48:
        u = (lt - 1.20) / 0.28
        K.brush(ctx, [(604, 1140), (588, 1118), (600, 1096)], 5.0, "ink_fade", seed=131, amp=1.2, alpha=0.7 * (1 - u * 0.5), taper_start=0.3, taper_end=0.3, pass2=False)
    end_zoom(ctx)


# ================================================================ S13 — THỎ MỰC NHẢY VỌT RA (44.86–49.32)
# L11 V: "Á! Thỏ Mực!" · L12: "…thì một con Thỏ Mực nhảy vọt ra. Ở Xứ Mực, đến thỏ cũng biết hù người."
def s13_tho_muc(ctx, lt, dur, t):
    begin_zoom(ctx, 1.03, 540, 1100)
    WORLD.draw(ctx, (196, 78))
    V2.grade(ctx, "dusk", 0.82)
    PR.bush(ctx, 752, 1222, 3.3, seed=39, sway=0.5 * math.sin(t * 1.6))
    PR.dry_grass(ctx, 790, 1228, 3.4, seed=23, t=t, sway_amp=1.3)
    PR.dry_grass(ctx, 300, 1330, 3.3, seed=24, t=t, sway_amp=0.8)

    # ---- Thỏ Mực
    appear = seg(lt, 0.08, 0.20)
    rx, ry, hop, ralert, rlook = 800.0, 1218.0, 0.0, 0.9, 0.5
    if lt >= 0.08:
        if lt < 0.66:
            u = ease_out(seg(lt, 0.10, 0.66))
            rx = _lerp(806, 632, u); ry = _lerp(1222, 1218, u) - 104 * math.sin(math.pi * u)
            hop = 0.95 * math.sin(math.pi * u)
            rlook = -0.5
        elif lt < 3.45:
            rx = 632.0; ry = 1218.0
            settle = ease_out(seg(lt, 0.66, 0.94))
            hop = 0.10 * abs(math.sin((lt - 0.66) * 6.4)) * (1 - settle) + 0.035 * abs(math.sin((lt - 0.66) * 3.1))
            rlook = 0.45 * (1 - ease_io(seg(lt, 2.9, 3.3)))
            ralert = 0.95 - 0.35 * ease_io(seg(lt, 2.8, 3.3))
        else:
            u = seg(lt, 3.45, 4.30)
            rx = 632 - 360 * (u ** 1.15); ry = 1218 - 16 * math.sin(math.pi * u)
            hop = abs(math.sin((lt - 3.45) * 10.0)) * 0.85 * (1 - 0.3 * u)
            rlook = -0.6
    if appear > 0.02:
        draw_tho(ctx, rx, ry, 3.75, facing=-1, hop=hop, alert=ralert, look=rlook, t=t, alpha=appear)
        # vệt bụi khi nhảy vọt ra
        if 0.10 < lt < 0.62:
            u = (lt - 0.10) / 0.52
            for k in range(4):
                K.blob(ctx, rx + 34 + 22 * k * u, ry - 8 - 55 * k * u * (1 - u) * 2.2, 10 * (1 - 0.5 * u), "paper_sh", seed=133 + k, points=7, amp=1.4, alpha=0.5 * (1 - u), sx=1.2, sy=0.8)

    # ---- Vối: khựng người → giật bắn lùi lại → trố mắt → deadpan → nhìn thỏ nhảy đi
    vx = 835.0
    if lt < 0.16:
        pp = pose(x=vx, y=1212, s=3.65, facing=-1, crouch=5.6, lean=0.21, head_tilt=0.06, gaze=(0.52, 0.2),
                  hand_near=(9.4, -25.0), hand_far=(-3.8, -36.0), bob=0.0)
        expr = "neutral"
    else:
        st = ease_out(seg(lt, 0.16, 0.44))            # bật dậy
        back = ease_io(seg(lt, 0.20, 0.62))           # lùi lại
        settle = ease_io(seg(lt, 0.78, 1.15))         # trấn tĩnh
        dead = ease_io(seg(lt, 2.40, 2.80))           # hết hồn → deadpan
        relief = ease_io(seg(lt, 3.80, 4.20))
        shake = math.sin(lt * 46) * (1 - settle) * 0.9
        vx = 835 + 62 * back + shake
        crouch = _lerp(5.6, 0.8, st) + 1.2 * settle * (1 - dead) + 0.4 * dead
        lean = _lerp(0.21, -0.16, st) + 0.20 * settle - 0.10 * dead - 0.03 * relief
        hn = (_lerp(9.4, 11.5, st) + 2.0 * settle * (1 - dead) - 2.5 * dead, _lerp(-25.0, -53.0, st) + 11.0 * settle - 3.2 * dead + 2.0 * relief)
        hf = (_lerp(-3.8, -11.0, st) + 5.5 * settle, _lerp(-36.0, -50.0, st) + 11.0 * settle - 2.0 * dead)
        follow = seg(lt, 3.50, 4.20)
        pp = pose(x=vx, y=1212, s=3.65, facing=-1, crouch=crouch, lean=lean,
                  bob=0.5 * math.sin(t * 2.4) * settle,
                  head_tilt=_lerp(0.06, -0.12, st) + 0.12 * settle - 0.04 * dead - 0.04 * follow,
                  gaze=(0.54 - 0.30 * follow, _lerp(0.2, -0.10, st) + 0.16 * settle + 0.10 * dead + 0.08 * follow),
                  hand_near=hn, hand_far=hf, foot_near=(2.6 + 1.2 * back, -1.2 * bump(lt, 0.18, 0.52)),
                  foot_far=(-2.9 - 1.0 * back, 0.0))
        if lt < 1.55:
            expr = "scared"
        elif lt < 2.42:
            expr = "worried"
        elif lt < 4.02:
            expr = "deadpan"
        else:
            expr = "smug"
        if 1.95 < lt < 2.08 or 2.62 < lt < 2.76 or 3.15 < lt < 3.28:
            pp["blink"] = 0.9
    anchors = RIG.draw(ctx, pp, expr=expr)
    # "!" giật mình + thẻ tên Thỏ Mực
    ex_a = clamp(seg(lt, 0.16, 0.24) * (1 - seg(lt, 0.72, 0.92)))
    if ex_a > 0.02:
        K.draw_text_outline(ctx, "!", vx + 62, 878 + 14 * (1 - ease_out(seg(lt, 0.16, 0.34))), K.FONT_HAND, 136, "red", "paper_lt", 5.0, "cm", alpha=ex_a, wght=900)
    tag_a = clamp(seg(lt, 0.28, 0.46) * (1 - seg(lt, 1.62, 1.90)))
    if tag_a > 0.01:
        HUD.draw_creature_tag(ctx, 650, 962, "Thỏ Mực", alpha=tag_a, size=58)
    end_zoom(ctx)


# ================================================================ S14 — LỤC MỎM ĐÁ, NHẶT ĐÁ LỬA, "TÁCH!" (49.32–54.53)
# L13: "Còn thiếu mỗi Đá Lửa. Vối lục quanh mỏm đá, nhặt được viên đá xám — tách! Tia lửa bật ra trong tay."
def s14_flint_pick(ctx, lt, dur, t):
    begin_zoom(ctx, 1.03, 540, 1080)
    WORLD.draw(ctx, (250 + 8 * ease_io(seg(lt, 1.0, 3.2)), 92))
    V2.grade(ctx, "dusk", 0.84)
    K.glow(ctx, 850, 560, 380, "fire_lt", 0.14, additive=True)
    PR.boulder(ctx, 548, 1294, 4.5, seed=45)          # mỏm đá
    PR.boulder(ctx, 948, 1372, 3.2, seed=48)
    PR.pebble(ctx, 742, 1340, 3.3, seed=57)
    PR.small_tuft(ctx, 300, 1348, 3.4, seed=66, sway=0.4)
    PR.small_tuft(ctx, 884, 1354, 3.4, seed=68, sway=0.45)

    fx, fy = 668, 1272
    PICK = 2.80
    ST = 3.68
    picked = lt > PICK
    vy = 1296.0
    reach = ease_io(seg(lt, 2.52, 2.82)) * (1 - ease_io(seg(lt, 3.02, 3.40)))
    if lt < 1.25:
        lookA = bump(lt, 0.12, 0.66); lookB = bump(lt, 0.62, 1.16)
        pp = pose(x=806.0, y=vy, s=3.7, facing=-1, crouch=1.2, lean=0.05, bob=0.5 * math.sin(t * 2.4),
                  head_tilt=-0.14 * lookA + 0.15 * lookB, gaze=(-0.68 * lookA + 0.70 * lookB, 0.04 + 0.10 * (lookA + lookB)),
                  hand_near=(6.0, -38.0), hand_far=(-3.6, -37.0))
        expr = "neutral" if lt < 0.92 else "worried"
        anchors = RIG.draw(ctx, pp, expr=expr)
    elif lt < 3.05:
        rum = ease_io(seg(lt, 1.25, 1.62))
        poke = math.sin(lt * 9.5) * clamp(seg(lt, 1.38, 1.58) * (1 - seg(lt, 2.28, 2.50)))
        rw = rum * (1 - reach)
        vx = 806 - 46 * rum
        pp = pose(x=vx, y=vy, s=3.7, facing=-1,
                  crouch=1.2 + 8.4 * rw + 8.6 * reach + 0.45 * poke * (1 - reach), lean=0.05 + 0.31 * rw + 0.33 * reach,
                  head_tilt=-0.10 * rw + 0.06 * reach, gaze=(-0.35 * rw + 0.52 * reach, 0.08 + 0.45 * reach),
                  hand_near=(6.0 + 7.0 * rw + 7.5 * reach + 4.5 * poke * (1 - reach), -38.0 + 28.5 * rw + 30.0 * reach - 4.0 * poke * (1 - reach)),
                  hand_far=(-3.6 - 1.8 * rw, -37.0 + 5.0 * rw), bob=0.5 * math.sin(t * 2.4) * (1 - 0.5 * rw))
        expr = "excited" if lt > PICK else "worried"
        anchors = RIG.draw(ctx, pp, expr=expr)
    else:
        hold = 1 - reach
        strike = bump(lt, 3.58, 4.00)
        cheer = ease_out(seg(lt, 4.02, 4.42))
        pp = pose(x=760.0, y=vy, s=3.7, facing=-1,
                  crouch=1.2 + 8.4 * reach + 1.0 * strike, lean=0.05 + 0.31 * reach + 0.04 * strike - 0.05 * cheer,
                  head_tilt=0.02 + 0.09 * strike - 0.04 * cheer,
                  gaze=(0.52 - 0.10 * cheer, 0.06 - 0.05 * strike - 0.05 * cheer),
                  hand_near=(13.5 - 2.0 * hold + 0.7 * strike + 1.2 * cheer, -8.0 - 41.0 * hold - 1.5 * strike - 2.5 * cheer),
                  hand_far=(-3.6 + 8.5 * strike, -37.0 - 9.5 * strike),
                  bob=0.5 * math.sin(t * 2.4) - 0.5 * strike)
        expr = "surprised" if lt < 3.98 else "happy"
        anchors = RIG.draw(ctx, pp, expr=expr)

    PR.flint(ctx, fx, fy, 3.7, seed=3, t=t, picked=picked)
    if picked and lt >= 3.05:
        hx, hy = anchors["hand_near"]
        PR.flint(ctx, hx, hy - 2, 1.35, seed=3, t=t, spark=False)
    # lấp lánh khi nhặt
    if PICK < lt < PICK + 0.54:
        u = (lt - PICK) / 0.54
        PR.sparkle(ctx, fx, fy - 40, 44 * (1 - u * 0.4), alpha=clamp(1.6 * (1 - u)), rot=u * 1.2)
        PR.pink_light_ring(ctx, fx, fy - 4, 40 + 100 * ease_out(u), t=t, alpha=0.42 * (1 - u))
    HUD.draw_popup(ctx, "Đá Lửa", fx, fy - 86, life=seg(lt, PICK, min(dur - 0.05, PICK + 0.72)), size=60)
    # "TÁCH!" + tia lửa bật ra trong tay
    if ST <= lt < ST + 0.62:
        u = (lt - ST) / 0.62
        ax, ay = anchors["hand_near"]; bx, by = anchors["hand_far"]
        sxp = (ax + bx) * 0.5; syp = min(ay, by) - 6
        sc = 1.28 - 0.28 * ease_out(min(1.0, u * 3.2))
        PV3.sfx_text(ctx, "TÁCH!", 588, 988, 100, "fire_lt", "ink", rot=-0.11, alpha=clamp(2.5 * (1 - u)), scale=sc, seed=13)
        _sparks(ctx, sxp + 6, syp - 6, min(1.0, u * 1.35), seed=73, n=7, scale=0.95)
        if u < 0.4:
            K.glow(ctx, sxp, syp, 120, "fire_lt", 0.55 * (1 - u * 2.4), additive=True)
    # tia lửa lách tách còn nảy trong tay
    for k, (t0, sc_) in enumerate([(4.10, 0.55), (4.46, 0.48), (4.80, 0.42)]):
        if t0 <= lt < t0 + 0.42 and lt >= 3.05:
            ax, ay = anchors["hand_near"]
            _sparks(ctx, ax + 2, ay - 10, (lt - t0) / 0.42, seed=80 + k * 7, n=5, scale=sc_)
    end_zoom(ctx)


# ================================================================ S15 — SÁCH LẬT TRANG: CHẾ TẠO BÓ ĐUỐC (54.53–59.10)
# L14: "Quyển sách lật trang: Cỏ Khô, Cành Khô xếp thành Bó Đuốc. Cộp! Trên tay Vối đã có một bó đuốc."
def s15_craft_card(ctx, lt, dur, t):
    begin_zoom(ctx, 1.02, 540, 1080)
    WORLD.draw(ctx, (250, 92))
    V2.grade(ctx, "dusk", 0.86)
    K.glow(ctx, 860, 560, 380, "fire_lt", 0.14, additive=True)
    PR.boulder(ctx, 110, 1372, 3.4, seed=46)
    PR.dry_grass(ctx, 1020, 1476, 3.1, seed=6, t=t)
    PR.small_tuft(ctx, 300, 1404, 3.3, seed=70, sway=0.4)

    has = lt > 2.92
    raise_ = ease_out(seg(lt, 2.92, 3.28))
    cheer0 = ease_out(seg(lt, 0.9, 1.25))
    stamp_p = bump(lt, 2.62, 3.00)
    pp = pose(x=962, y=1332, s=3.6, facing=-1, bob=0.5 * math.sin(t * 2.4) - 0.5 * stamp_p,
              lean=0.03 + 0.05 * cheer0 * (1 - raise_) - 0.05 * raise_,
              crouch=1.0 + 1.3 * bump(lt, 0.92, 1.6) * (1 - raise_),
              hand_near=(6.5 + 6.0 * raise_ + 2.0 * cheer0 * (1 - raise_), -44.0 - 10.0 * raise_ - 4.0 * cheer0 * (1 - raise_)),
              hand_far=(-3.6 - 3.0 * cheer0 * (1 - raise_), -37.0 - 3.0 * cheer0 * (1 - raise_)),
              head_tilt=-0.06 * cheer0 - 0.05 * raise_, gaze=(0.55 - 0.10 * raise_, 0.10 - 0.28 * raise_))
    if lt < 0.95:
        expr = "hopeful"
    elif lt < 2.55:
        expr = "excited"
    elif lt < 3.20:
        expr = "happy"
    else:
        expr = "smug"
    anchors = RIG.draw(ctx, pp, expr=expr, item=("torch_unlit" if has else None))
    # sách lật trang rồi mờ dần nhường chỗ cho trang sổ tay
    ba = 1.0 - ease_io(seg(lt, 0.58, 0.92))
    if ba > 0.02:
        fl = ease_io(seg(lt, 0.06, 0.66))
        if fl >= 0.995 or fl < 0.01:
            fl = 0.0
        PV3.open_book(ctx, 540, 926, 2.36, ang=-0.012, alpha=ba, glow_a=0.72 * ba + 0.08 * math.sin(t * 3), flip=fl)
    t_in = ease_out(seg(lt, 0.56, 0.92))
    done = ease_io(seg(lt, 3.36, 3.88))
    pressed = ease_out(seg(lt, 2.52, 2.84))
    if t_in > 0.01 and done < 0.995:
        HUD.draw_craft_card(ctx, t_in=t_in, t=t, pressed=pressed, done=done)
    ST = 2.66
    if ST <= lt < ST + 0.55:
        u = (lt - ST) / 0.55
        sc = 1.30 - 0.30 * ease_out(min(1.0, u * 3.4))
        PV3.sfx_text(ctx, "CỘP!", 812, 606, 102, "paper_lt", "ink", rot=0.14, alpha=clamp(2.4 * (1 - u)), scale=sc, seed=15)
        if u < 0.45:
            PR.pink_light_ring(ctx, 540, 1174, 70 + 150 * ease_out(u * 2.2), t=t, alpha=0.5 * (1 - u * 2.2))
    if 2.78 < lt < 3.92:
        HUD.draw_popup(ctx, "Bó Đuốc!", 540, 1392, life=seg(lt, 2.78, 3.92), color="fire_lt", size=70)
        if lt < 3.26:
            u = (lt - 2.78) / 0.48
            PR.sparkle(ctx, 540, 1330, 72 * (1 - u * 0.4), alpha=1 - u * 0.7, rot=u * 1.5)
            PR.sparkle(ctx, 420, 1300, 40 * (1 - u * 0.4), alpha=1 - u * 0.7, rot=-u)
            PR.sparkle(ctx, 664, 1304, 40 * (1 - u * 0.4), alpha=1 - u * 0.7, rot=u)
    if has and lt < 3.62:
        tip = anchors["torch_tip"]
        u = clamp((lt - 2.92) / 0.62)
        PR.sparkle(ctx, tip[0], tip[1] + 6, 58 * (1 - 0.4 * u), alpha=1 - 0.85 * u, rot=u * 1.8, seed=31)
    end_zoom(ctx)


# ================================================================ S16 — QUẸT ĐÁ LỬA: "TÁCH! TÁCH!" — LỬA BÙNG LÊN (59.10–63.88)
# L15: "Cậu quẹt đá lửa. Tách! Tách! Ngọn lửa cam bùng lên, thắp sáng cả vùng đồng cỏ." · L16 V: "Cháy rồi!"
def s16_ignite(ctx, lt, dur, t):
    begin_zoom(ctx, 1.02, 540, 1080)
    WORLD.draw(ctx, (220, 100))
    V2.grade(ctx, "dusk", 0.87)
    K.glow(ctx, 850, 560, 400, "fire_lt", 0.14, additive=True)
    PR.boulder(ctx, 884, 1212, 3.8, seed=44)
    PR.dry_grass(ctx, 768, 1392, 3.7, seed=4, t=t)
    PR.bush(ctx, 128, 1392, 3.6, seed=33, sway=math.sin(t * 1.6) * 0.5)
    PR.small_tuft(ctx, 318, 1424, 3.4, seed=69, sway=0.4)

    S1, S2 = 1.12, 1.32
    LIT0, LIT1 = 1.58, 2.08
    lit = ease_io(seg(lt, LIT0, LIT1))
    if 1.56 <= lt < LIT1 and math.sin((lt - 1.56) * 46) < -0.15:
        lit *= 0.72                      # lửa bén chập chờn vài nhịp đầu
    pop = bump(lt, 1.56, 2.34)
    spread = ease_io(seg(lt, 2.25, 3.70))
    hand_up = ease_io(seg(lt, 0.76, 1.02)) * (1 - ease_io(seg(lt, 1.44, 1.74)))
    jabs = bump(lt, S1 - 0.06, S1 + 0.07) + bump(lt, S2 - 0.06, S2 + 0.07)
    raise_ = ease_out(seg(lt, 1.90, 2.40))
    cheer = ease_out(seg(lt, 4.12, 4.42))
    look_gr = bump(lt, 2.78, 3.55)
    speaking = 4.18 < lt < 4.66
    pp = pose(x=470, y=1300, s=4.0, facing=1, lean=-0.03 - 0.03 * raise_ - 0.04 * cheer,
              bob=0.5 * math.sin(t * 2.3) - 0.5 * pop - 0.4 * cheer,
              sh=1.0 + 0.035 * pop + 0.02 * cheer,
              hand_near=(10.0 + 5.5 * raise_ + 2.5 * cheer, -46.0 - 7.5 * raise_ - 4.0 * cheer + 1.5 * jabs),
              hand_far=(-3.6 + 11.0 * hand_up, -37.0 - 12.5 * hand_up - 3.2 * jabs),
              head_tilt=-0.05 * raise_ + 0.10 * look_gr - 0.06 * cheer,
              gaze=(0.55 * (1 - 0.6 * look_gr) + 0.2 * look_gr, -0.10 * raise_ + 0.34 * look_gr - 0.20 * cheer),
              foot_near=(2.6 + 1.0 * cheer, 0.0), foot_far=(-2.8 - 0.8 * cheer, 0.0))
    if speaking:
        pp["mouth_open"] = 0.30 + 0.36 * abs(math.sin(lt * 21.0))
    if lt < 1.05:
        expr = "determined"
    elif lt < 1.55:
        expr = "surprised" if jabs > 0.2 else "determined"
    elif lt < 2.35:
        expr = "hopeful"
    elif lt < 4.10:
        expr = "happy" if look_gr > 0.35 else "hopeful"
    else:
        expr = "excited"
    anchors = RIG.draw(ctx, pp, expr=expr, item=("torch" if lit > 0.04 else "torch_unlit"))
    tip = anchors["torch_tip"]
    # hai nhịp "Tách!"
    for k, (st_, sd_) in enumerate([(S1, 71), (S2, 79)]):
        if st_ - 0.02 <= lt < st_ + 0.46:
            u = (lt - st_) / 0.46
            _sparks(ctx, tip[0] + 4, tip[1] + 12, min(1.0, u * 1.3), seed=sd_, n=7, scale=0.9 if k == 0 else 1.15)
            if 0 <= u < 0.36:
                K.glow(ctx, tip[0], tip[1] + 6, 110, "fire_lt", 0.5 * (1 - u / 0.36), additive=True)
            sc = 1.18 - 0.18 * ease_out(min(1.0, max(0.0, u) * 3.4))
            PV3.sfx_text(ctx, "TÁCH!", 742, 968 - k * 44, 86 if k == 0 else 94, "fire_lt", "ink", rot=-0.08 + 0.12 * k, alpha=clamp(2.3 * (1 - max(0.0, u))), scale=sc, seed=21 + k)
    # lửa cam bùng lên
    if lit > 0.02 or pop > 0.02:
        draw_flame(ctx, anchors, 4.0, t, lit=clamp(lit + 0.25 * pop), size=0.92 + 0.26 * pop, seed=5, glow_alpha=0.50 * lit + 0.30 * pop)
    # vòng lửa bùng + sao lửa
    sp = seg(lt, LIT0, LIT1 + 0.28)
    if 0.0 < sp < 1.0:
        PR.pink_light_ring(ctx, tip[0], tip[1] - 20, 60 + 250 * ease_out(sp), t=t, alpha=0.78 * (1 - sp))
        for k in range(6):
            a = -2.7 + k * 0.55 + 0.2
            ap = bump(lt, LIT0 + k * 0.03, LIT0 + 0.55 + k * 0.03)
            if ap > 0.02:
                r0 = 44 + 74 * (1 - ap); r1 = r0 + 40 * ap
                PR.brush(ctx, [(tip[0] + math.cos(a) * r0, tip[1] - 26 + math.sin(a) * r0), (tip[0] + math.cos(a) * r1, tip[1] - 26 + math.sin(a) * r1)],
                         7.0 * ap, "fire_lt" if k % 2 else "fire", seed=90 + k, amp=1.5, alpha=clamp(1.3 * ap), taper_start=0.5, taper_end=0.1, pass2=False)
    # ánh lửa lan toả thắp sáng cả vùng đồng cỏ
    if lit > 0.02:
        K.glow(ctx, tip[0], tip[1] - 6, 250 + 330 * spread + 110 * pop, "fire_lt", (0.22 + 0.16 * spread) * lit, additive=True)
        K.glow(ctx, 520, 1440, 560 + 160 * spread, "fire_lt", 0.20 * spread * ease_io(seg(lt, 2.3, 3.5)), additive=True)
        # hạt lửa/đom đóm ấm bay lên
        for k in range(8):
            u = (lt * 0.42 + k / 8.0) % 1.0
            ex = 200 + 760 * ((k * 0.381 + 0.13) % 1.0) + 26 * math.sin(lt * 1.4 + k * 1.7)
            ey = 1500 - u * 520 - 60 * (k % 3)
            a = math.sin(math.pi * u) * seg(lt, 2.3, 3.1) * 0.9
            if a > 0.03 and ex > 40 and ex < 1040:
                K.blob(ctx, ex, ey, 4.2 + 1.6 * math.sin(t * 7 + k), "fire_lt", seed=230 + k, points=6, amp=0.5, alpha=a)
                K.glow(ctx, ex, ey, 22, "fire", 0.30 * a, additive=True)
    end_zoom(ctx)


# ================================================================ S17 — CHẠNG VẠNG CHỈ KÉO DÀI ĐÚNG BA NHỊP (63.88–68.11)
# L17: "Nhưng niềm vui chẳng kéo dài được bao lâu, vì ở Xứ Mực, chạng vạng chỉ kéo dài đúng ba nhịp."
def s17_dusk3(ctx, lt, dur, t):
    T1, T2, T3 = 2.72, 3.32, 3.92
    tick = seg(lt, T1, T1 + 0.10) + seg(lt, T2, T2 + 0.10) + seg(lt, T3, T3 + 0.10)
    begin_zoom(ctx, 1.04, 540, 1150)
    k_dusk = 0.87 + 0.045 * tick
    WORLD.draw(ctx, (190, 70))
    V2.grade(ctx, "dusk", k_dusk)
    PR.boulder(ctx, 140, 1350, 3.8, seed=44)
    PR.bush(ctx, 892, 1404, 3.5, seed=35, sway=math.sin(t * 1.6) * 0.5)
    PR.dry_grass(ctx, 764, 1392, 3.4, seed=4, t=t)

    joy = 1 - ease_io(seg(lt, 0.95, 1.75))       # niềm vui tắt dần
    look_sky = ease_io(seg(lt, 1.25, 1.95))
    lookL = bump(lt, 2.25, 2.85); lookR = bump(lt, 3.0, 3.6)
    flinch = sum(bump(lt, tk - 0.02, tk + 0.16) for tk in (T1, T2, T3))
    shiver = 0.6 * math.sin(lt * 40) * ease_io(seg(lt, 2.3, 2.9))
    pp = pose(x=522 + shiver, y=1260, s=3.8, facing=1, bob=0.5 * math.sin(t * 2.3) - 0.7 * flinch,
              lean=0.02 - 0.05 * flinch - 0.03 * (1 - joy),
              crouch=0.8 + 1.4 * ease_io(seg(lt, 2.0, 3.0)) + 1.1 * flinch,
              hand_near=(10.0 + 1.2 * joy, -52.0 - 3.0 * joy + 2.2 * flinch),
              hand_far=(-3.6 - 3.0 * (1 - joy), -37.0 - 5.0 * (1 - joy) - 2.0 * flinch),
              head_tilt=-0.16 * look_sky + 0.14 * lookL - 0.13 * lookR + 0.06 * flinch,
              gaze=(0.42 * look_sky - 0.68 * lookL + 0.62 * lookR, -0.52 * look_sky + 0.10 * (lookL + lookR)))
    if lt < 1.0:
        expr = "happy"
    elif lt < 2.1:
        expr = "worried"
    else:
        expr = "scared"
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.8, t, lit=1.0 - 0.12 * tick, size=0.98 - 0.06 * tick, seed=5, glow_alpha=0.58 + 0.10 * tick)
    ink = 0.07 * seg(lt, T1, T1 + 0.1) + 0.06 * seg(lt, T2, T2 + 0.1) + 0.06 * seg(lt, T3, T3 + 0.1)
    if ink > 0.002:
        night_light(ctx, t, tip, holes_r=520, amount=ink, depth=900, warm=0.30 * tick, core=0.12)


# ================================================================ S18 — MẶT TRỜI TẮT HẲN, MÀN ĐÊM ẬP XUỐNG NHƯ MỰC ĐỔ (68.11–72.40)
# L18: "Một… hai… ba. Hết nhịp thứ ba, mặt trời tắt hẳn, màn đêm ập xuống như mực đổ."
def s18_night_falls(ctx, lt, dur, t):
    T1, T2, T3 = 0.24, 0.84, 1.44
    tick = seg(lt, T1, T1 + 0.10) + seg(lt, T2, T2 + 0.10) + seg(lt, T3, T3 + 0.10)
    begin_zoom(ctx, 1.05 + 0.025 * seg(lt, 2.7, 4.2), 540, 1110)
    WORLD.draw(ctx, (190, 70))
    V2.grade(ctx, "dusk", 0.98 - 0.10 * ease_io(seg(lt, 2.5, 3.4)))
    k_night = ease_io(seg(lt, 2.75, 3.50))
    if k_night > 0.002:
        V2.grade(ctx, "night", k_night)
    # --- mặt trời mực lặn dần rồi tắt hẳn
    sx, sy = 946.0, 134.0
    alive = (1.0 - 0.10 * tick) * (1.0 - ease_in(seg(lt, 2.86, 3.30)))
    if alive > 0.01:
        shrink = 0.72 + 0.28 * alive
        K.glow(ctx, sx, sy, 250 * alive, "fire", 0.50 * alive, additive=True)
        K.blob(ctx, sx, sy, 83 * shrink, "fire_lt", seed=411, points=18, amp=3.5, alpha=0.92 * alive)
        K.blob(ctx, sx - 12 * shrink, sy - 8 * shrink, 44 * shrink, "cream", seed=412, points=12, amp=2.0, alpha=0.55 * alive)
    # vệt khói mực khi mặt trời tắt
    if 2.92 < lt < 3.9:
        u = (lt - 2.92) / 0.98
        K.blob(ctx, sx + 30 * u, sy - 24 * u, 46 * (1 - u * 0.6), "ink_fade", seed=413, points=12, amp=5.0, alpha=0.55 * (1 - u))
    # --- cảnh vật
    PR.boulder(ctx, 150, 1360, 3.8, seed=44)
    PR.bush(ctx, 900, 1402, 3.5, seed=36, sway=math.sin(t * 1.5) * 0.4)
    PR.dry_grass(ctx, 792, 1408, 3.4, seed=5, t=t)
    # --- Vối
    look_sun = 1 - ease_io(seg(lt, 1.52, 1.95))
    lookL = bump(lt, 1.55, 2.30); lookR = bump(lt, 2.20, 2.95)
    brace = ease_io(seg(lt, 2.78, 3.35))
    flinch = sum(bump(lt, tk - 0.02, tk + 0.16) for tk in (T1, T2, T3))
    shiver = 0.8 * math.sin(lt * 44) * ease_io(seg(lt, 2.9, 3.4))
    vx = 544 - 16 * brace + shiver
    pp = pose(x=vx, y=1262, s=3.8, facing=1, bob=0.5 * math.sin(t * 2.5) - 0.7 * flinch - 0.4 * brace,
              lean=0.02 - 0.05 * brace, crouch=1.0 + 1.2 * ease_io(seg(lt, 1.6, 2.3)) + 2.8 * brace + 0.9 * flinch,
              hand_near=(10.0 + 2.0 * brace, -52.0 - 3.0 * brace + 2.0 * flinch),
              hand_far=(-3.6 - 5.5 * brace, -37.0 - 12.0 * brace - 2.0 * flinch),
              head_tilt=-0.17 * look_sun + 0.14 * lookL - 0.13 * lookR + 0.05 * brace,
              gaze=(0.44 * look_sun - 0.66 * lookL + 0.60 * lookR, -0.54 * look_sun + 0.08 * (lookL + lookR) + 0.10 * brace))
    expr = "worried" if lt < 1.55 else ("scared" if lt < 2.72 else "scared")
    if 2.55 < lt < 2.68:
        pp["blink"] = 0.9
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    fl = 1.0 - 0.10 * tick
    draw_flame(ctx, anchors, 3.8, t, lit=fl, size=0.98 - 0.05 * tick + 0.06 * brace, seed=5, glow_alpha=0.5 + 0.15 * k_night)
    # --- màn đêm ập xuống như mực đổ
    rush = ease_io(seg(lt, 3.02, 4.22))
    ink = 0.24 + 0.10 * tick * 0.6 + 0.76 * rush
    ink = clamp(ink)
    if ink > 0.002:
        night_light(ctx, t, tip, holes_r=500 - 60 * rush, amount=ink, depth=1500,
                    dark=0.55 * rush, warm=0.48, core=0.15)
    # giọt mực rơi lộp độp khi đêm ập xuống
    if 3.1 < lt < 4.25:
        for k in range(7):
            t0 = 3.08 + k * 0.13
            u = (lt - t0) / 0.62
            if 0.0 < u < 1.0:
                dx = 130 + k * 137
                if abs(dx - tip[0]) > 330:
                    yy = -40 + 1900 * (u ** 2.1)
                    drop = [(dx, yy - 30), (dx + 12, yy - 4), (dx + 9, yy + 12), (dx, yy + 17), (dx - 9, yy + 12), (dx - 12, yy - 4)]
                    K.fill_shape(ctx, drop, (0.045, 0.040, 0.055), seed=440 + k, amp=1.4, alpha=0.92, spacing=5)


# ================================================================ S19 — BÓNG ĐÓI TRỒI LÊN TỪ VŨNG MỰC, HAI TAY DÀI NHƯ NÉT BÚT LÔNG (72.40–76.25)
# L19: "Và mực thì sống dậy. Bóng Đói trồi lên từ vũng mực, cao gầy, hai tay dài như nét bút lông."
def s19_bong_doi_rises(ctx, lt, dur, t):
    begin_zoom(ctx, 1.03, 540, 1080)
    WORLD.draw(ctx, (150, 76))
    V2.grade(ctx, "night", 1.0)
    PR.boulder(ctx, 962, 1380, 3.8, seed=47)
    PR.dry_grass(ctx, 190, 1372, 3.5, seed=8, t=t)

    # --- vũng mực gợn sóng, Bóng Đói trồi lên
    rouse = ease_io(seg(lt, 0.02, 0.62))
    ink_puddle(ctx, 348, 1200, 64 + 26 * rouse + 6 * math.sin(lt * 3.1), 19 + 6 * rouse, seed=5)
    if rouse > 0.02:
        for k in range(3):
            u = (lt * 0.8 + k * 0.33) % 1.0
            rx = 30 + 70 * u
            ctx.save(); ctx.translate(348, 1200); ctx.scale(1.0, 0.30)
            ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU)
            ctx.set_source_rgba(*K.col("paper_sh", 0.30 * (1 - u) * rouse)); ctx.set_line_width(4.0 * (1 - u) + 1.0); ctx.stroke()
            ctx.restore()
    rise = ease_out(seg(lt, 0.30, 1.62))
    if rise > 0.001:
        reach = ease_io(seg(lt, 1.65, 3.80))
        c_lean = 0.05 + 0.10 * ease_io(seg(lt, 2.0, 3.3))
        c_sway = 2.6 * math.sin(lt * 2.2 + 0.4) * rise
        cp = dict(x=348, y=1196, s=3.55, facing=1, rise=rise, sway=c_sway, lean=c_lean,
                  head_tilt=0.05 * math.sin(lt * 1.7), mouth=0.12 + 0.22 * seg(lt, 1.3, 2.2) + 0.26 * reach,
                  arm_near=(38 + 11 * reach, -44 - 8 * reach), arm_far=(28 + 8 * reach, -66 - 6 * reach), eye=1.0, t=t, seed=500)
        BONG.draw(ctx, cp, t=t)
    # --- Vối
    brace = ease_io(seg(lt, 1.85, 2.3))
    recoil = bump(lt, 0.95, 1.95)
    vx = 700 + 16 * recoil + 0.8 * math.sin(lt * 38) * seg(lt, 1.1, 2.0)
    pp = pose(x=vx, y=1272, s=3.9, facing=-1, crouch=2.5 + 4.5 * brace, lean=0.02 - 0.12 * recoil + 0.11 * brace,
              bob=0.7 * math.sin(t * 5.5),
              hand_near=(11.0 + 3.0 * brace, -45.0 - 3.0 * brace), hand_far=(-3.6 - 6.0 * recoil - 2 * brace, -37.0 - 10.0 * recoil - 10 * brace),
              head_tilt=0.06 * recoil - 0.03 * brace, gaze=(0.5, 0.1))
    expr = "worried" if lt < 0.95 else "scared"
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.9, t, lit=1.0, size=0.98, seed=5, glow_alpha=0.55)
    night_light(ctx, t, tip, holes_r=520, amount=1.0, depth=1500, warm=0.50, core=0.15)
    # thẻ tên Bóng Đói
    ta = seg(lt, 1.35, 1.65) * (1 - seg(lt, dur - 0.42, dur - 0.08))
    if ta > 0.01:
        HUD.draw_creature_tag(ctx, 344, 664, "Bóng Đói", alpha=ta, size=68)


# ================================================================ HELPERS NỀN ĐÊM S20–S27
_MUC_CRAWLERS = [
    (196, 1168, 1.72, 1, 311, 0.15, 0.95, 96, 0.62, False),
    (318, 1412, 1.95, 1, 322, 0.42, 1.22, 150, 0.66, True),
    (566, 1470, 1.82, 1, 333, 0.62, 1.42, 620, 0.30, True),
    (902, 1440, 2.00, -1, 344, 0.32, 1.10, 1008, 0.62, True),
    (1012, 1202, 1.68, -1, 355, 0.78, 1.58, 1078, 0.66, False),
]


def _muc_crawler(ctx, c, lt, t):
    (xt, yt, ms, fac, sd, t0, t1, x0, lk, _) = c
    g = ease_out(seg(lt, t0, t1))
    if g <= 0.01:
        return None
    x = _lerp(x0, xt, g)
    probe = 0.5 + 0.5 * math.sin(lt * 2.6 + sd)
    # dò tới rìa sáng rồi khựng lại (lunge rất nhỏ, không có nhịp cắn)
    ln = 0.10 * probe * g
    mouth = 0.16 + 0.10 * math.sin(lt * 3.0 + sd) + 0.10 * probe
    return draw_muc(ctx, x, yt, s=ms, t=t, facing=fac, seed=sd, look=(lk, 0.28), mouth=mouth, lunge=ln,
                    rise=clamp(0.35 + 0.65 * g), bob=0.8 * math.sin(lt * 4.4 + sd))


def _muc_gather_bg(ctx, lt, t, crawlers="pre"):
    """Nền đêm S20–S27: begin_zoom + WORLD + grade night + đá/cỏ + vũng mực & Bóng Đói + các con Bóng Mực.
    KHÔNG vẽ Vối/đuốc/lửa/night_light — từng shot tự vẽ (tránh trùng nhân vật/đuốc).
    crawlers: "pre" (chỉ con vẽ trước Vối, dùng cho S20) | "all" (tất cả, cho S21–S27)."""
    begin_zoom(ctx, 1.03, 540, 1080)
    WORLD.draw(ctx, (150, 76))
    V2.grade(ctx, "night", 1.0)
    PR.boulder(ctx, 962, 1380, 3.8, seed=47)
    PR.dry_grass(ctx, 190, 1372, 3.5, seed=8, t=t)
    ink_puddle(ctx, 348, 1200, 86 + 5 * math.sin(lt * 3.1), 23, seed=5)
    cp = dict(x=348, y=1196, s=3.55, facing=1, rise=1.0,
              sway=2.4 * math.sin(lt * 2.0 + 0.4),
              lean=0.15 + 0.03 * math.sin(lt * 1.4),
              head_tilt=0.06 * math.sin(lt * 1.7),
              mouth=0.36 + 0.08 * math.sin(lt * 2.6),
              arm_near=(50 + 2.5 * math.sin(lt * 2.2), -52 - 2.0 * math.sin(lt * 1.9)),
              arm_far=(37 + 2.0 * math.sin(lt * 2.0 + 1.0), -72 - 2.0 * math.sin(lt * 2.3)),
              eye=1.0, t=t, seed=500)
    BONG.draw(ctx, cp, t=t)
    if crawlers in ("pre", "all"):
        for c in _MUC_CRAWLERS:
            if not c[9]:
                _muc_crawler(ctx, c, lt, t)
    if crawlers == "all":
        for c in _MUC_CRAWLERS:
            if c[9]:
                _muc_crawler(ctx, c, lt, t)


def _torch_sprite(ctx, x, y, ang, lit=1.0, t=0.0, s=1.0):
    """Bó đuốc rời tay (bay/lún trong vũng mực): cán gỗ + búi vải quấn + lửa nhỏ ở đầu (lit>0)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    K.brush(ctx, [(-1.0, 36.0), (0.8, 8.0), (1.2, -16.0)], 7.4, "umber", seed=701, amp=0.9,
            taper_start=0.85, taper_end=0.8, spacing=3.2)
    K.brush(ctx, [(0.2, 24.0), (0.9, -4.0)], 1.6, "umber_dk", seed=702, amp=0.4, pass2=False, spacing=3)
    head = [(-8.0, -14.0), (8.6, -15.0), (11.0, -26.0), (8.8, -38.0), (0.6, -41.0), (-9.4, -37.6), (-11.2, -26.6)]
    K.fill_shape(ctx, head, "umber_lt" if lit > 0.05 else "ink_soft", seed=703, amp=1.1, smooth=True)
    K.outline(ctx, head, 2.4, "ink", seed=704, amp=0.5)
    for i in range(3):
        yy = -19.0 - i * 6.4
        K.brush(ctx, [(-10.2, yy), (0.4, yy - 1.6), (10.4, yy - 0.6)], 2.0, "umber_dk",
                seed=710 + i, amp=0.5, taper_start=0.5, taper_end=0.5, pass2=False, spacing=2.6)
    K.brush(ctx, [(-9.0, -12.6), (9.2, -13.4)], 2.4, "ink", seed=720, amp=0.4, pass2=False, spacing=2.2)
    ctx.restore()
    if lit > 0.05:
        hx = x + math.sin(ang) * 38.0 * s
        hy = y - math.cos(ang) * 38.0 * s
        K.glow(ctx, hx, hy, 62 * s, "fire_lt", 0.42 * lit, additive=True)
        PR.flame(ctx, hx, hy + 4, 2.2 * s, t=t, seed=15, size=0.78 * s, lit=lit, glow_alpha=0.32 * lit, embers=False)


# ================================================================ S20 — LŨ BÓNG MỰC BÒ TỚI, TỤ QUANH RÌA VÒNG SÁNG (76.25–79.57)
def s20_bong_muc_gather(ctx, lt, dur, t):
    _muc_gather_bg(ctx, lt, t, crawlers="pre")

    # --- Vối: sợ hãi, xoay đuốc nhìn quanh
    lookL = bump(lt, 0.55, 1.65); lookR = bump(lt, 1.65, 2.75)
    shiver = 0.7 * math.sin(lt * 42) * ease_io(seg(lt, 0.4, 1.0))
    vx = 700 + 8 * ease_io(seg(lt, 0.3, 2.4)) + shiver
    pp = pose(x=vx, y=1272, s=3.9, facing=-1, crouch=6.4 + 0.8 * math.sin(lt * 3.3),
              lean=0.09 - 0.02 * lookL + 0.03 * lookR, bob=0.6 * math.sin(t * 6.0),
              hand_near=(13.0 - 2.0 * lookL + 1.0 * lookR, -46.5), hand_far=(-9.0 + 2.0 * lookL - 2.0 * lookR, -46.0 + 3.0 * lookL),
              head_tilt=0.12 * lookL - 0.12 * lookR, gaze=(-0.65 * lookL + 0.62 * lookR + 0.30 * (1 - lookL - lookR), 0.16))
    anchors = RIG.draw(ctx, pp, expr="scared", item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    # lửa chập chờn nhẹ khi bóng tụ quanh
    draw_flame(ctx, anchors, 3.9, t, lit=0.95 + 0.05 * math.sin(lt * 9.0), size=0.98, seed=5, glow_alpha=0.56)
    for c in _MUC_CRAWLERS:
        if c[9]:
            _muc_crawler(ctx, c, lt, t)
    night_light(ctx, t, tip, holes_r=520, amount=1.0, depth=1500, warm=0.50, core=0.15)


# ================================================================ S21 — BÀN TAY ĐEN THÒ VÀO VÙNG SÁNG: XÈO! (79.57–85.68)
# L20: "Nhưng kìa! Một bàn tay đen thò vào vùng sáng. Xèo! Nó giật bắn trở ra, bốc khói. Thì ra ánh lửa làm chúng bỏng."
def s21_hand_burn(ctx, lt, dur, t):
    _muc_gather_bg(ctx, min(lt, 3.32), t, crawlers="all")
    # --- bàn tay bóng tối: từ ngoài tối thò vào vùng sáng rồi giật bắn trở ra
    arm_out = (1250.0, 1000.0); arm_in = (180.0, 1000.0); sh = (1260.0, 850.0)
    if lt < 1.95:
        h = arm_out
    elif lt < 2.55:
        h = _lerp2(arm_out, arm_in, ease_io(seg(lt, 1.95, 2.55)))
    else:
        h = _lerp2(arm_in, arm_out, ease_io(seg(lt, 2.55, 3.2)))
    burn = max(0.0, seg(lt, 2.1, 2.6))
    PV3.black_arm(ctx, sh, h, bend=0.3, w=18, seed=500, t=t, alpha=1.0, curl=0.35 + 0.6 * burn, smoke_=0.0)
    if 2.1 <= lt < 2.5:
        u = (lt - 2.1) / 0.4
        PV3.sizzle(ctx, 700, 1000, u, s=1.0, seed=510)
        sc = 1.15 - 0.15 * ease_out(min(1.0, u * 3.4))
        PV3.sfx_text(ctx, "XÈO!", 540, 1062, 96, "fire_lt", "ink", rot=0.10, alpha=clamp(2.2 * (1 - u)), scale=sc, seed=60)
    if 3.35 <= lt < 4.55:
        u = (lt - 3.35) / 1.2
        PV3.smoke(ctx, h[0], h[1] - 20, min(1.0, u / 0.9), seed=501, s=1.0, alpha=0.6, n=5)
    # --- Vối: giật lùi khi bàn tay đen chạm sáng
    recoil = bump(lt, 1.85, 2.55) + bump(lt, 2.95, 3.5)
    vx = 700 + 16 * recoil + 0.8 * math.sin(lt * 38) * seg(lt, 1.1, 2.0)
    pp = pose(x=vx, y=1272, s=3.9, facing=-1, crouch=2.5 + 4.5 * seg(lt, 2.7, 3.2) + 1.3 * bump(lt, 1.85, 2.55) * 0.5,
              lean=0.02 - 0.12 * bump(lt, 1.85, 2.55) - 0.12 * bump(lt, 2.95, 3.5) + 0.11 * seg(lt, 1.85, 2.3),
              bob=0.7 * math.sin(t * 5.5) - 0.4 * recoil,
              hand_near=(11.0 + 3.0 * seg(lt, 1.85, 2.3), -45.0 - 2.0 * seg(lt, 2.7, 3.2)),
              hand_far=(-3.6 - 6.0 * bump(lt, 1.85, 2.55) - 2.0 * bump(lt, 2.95, 3.5), -37.0 - 8.0 * seg(lt, 2.7, 3.2)),
              head_tilt=0.06 * bump(lt, 1.85, 2.55) - 0.03 * seg(lt, 1.85, 2.3) - 0.04 * bump(lt, 2.95, 3.5),
              gaze=(0.5, 0.1 + 0.15 * recoil))
    expr = "worried" if lt < 2.6 else "scared"
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.9, t, lit=0.96, size=0.98, seed=5, glow_alpha=0.56)
    night_light(ctx, t, tip, holes_r=520, amount=1.0, depth=1500, warm=0.50, core=0.15)


# ================================================================ S22 — CHUNG KHÔNG DÁM VÀO? (85.68–86.73)
def s22_chung_ko_dam_vao(ctx, lt, dur, t):
    _muc_gather_bg(ctx, min(lt, 3.32), t, crawlers="all")
    lookL = bump(lt, 0.0, 0.60); lookR = bump(lt, 0.55, 1.05)
    vx = 700 - 14 * lookL + 10 * lookR
    pp = pose(x=vx, y=1272, s=3.9, facing=-1, bob=0.6 * math.sin(t * 5.5) - 0.6 * bump(lt, 0.0, 0.4),
              head_tilt=0.14 * lookL - 0.13 * lookR, gaze=(-0.62 * lookL + 0.60 * lookR, 0.12 + 0.1 * (lookL + lookR)),
              hand_near=(13.0 - 2.0 * lookL + 1.0 * lookR, -46.5 - 0.4 * bump(lt, 0.2, 0.5)),
              hand_far=(-9.0 + 2.0 * lookL - 2.0 * lookR, -46.0))
    expr = "worried" if lookL > 0.3 else "surprised"
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.9, t, lit=0.97, size=0.98, seed=5, glow_alpha=0.56)
    night_light(ctx, t, tip, holes_r=520, amount=1.0, depth=1500, warm=0.50, core=0.15)


# ================================================================ S23 — LUẬT SỐ 1: LỬA CÒN, BÓNG TỐI CHỈ DÁM THÒ TAY VÀO THĂM DÒ (86.73–92.20)
# L22: "Đúng vậy. Lửa còn, bóng tối chỉ dám thò tay vào thăm dò rồi rụt lại. Chỉ khi lửa tắt, chúng mới dám lao vào."
def s23_rule_probe(ctx, lt, dur, t):
    _muc_gather_bg(ctx, min(lt, 3.32), t, crawlers="all")
    arm_out = (1250.0, 1000.0); arm_in = (180.0, 1000.0); sh = (1260.0, 850.0)
    # 2 chu kỳ: ra ngoài tối -> thò vào sáng -> giật bắn trở ra
    for c in range(2):
        t0 = 0.45 + 1.45 * c
        if t0 - 0.02 <= lt < t0 + 1.15:
            if lt < t0 + 0.55:
                h = _lerp2(arm_out, arm_in, ease_io(seg(lt, t0, t0 + 0.55)))
            else:
                h = _lerp2(arm_in, arm_out, ease_io(seg(lt, t0 + 0.55, t0 + 1.15)))
            PV3.black_arm(ctx, sh, h, bend=0.3, w=18, seed=600 + c, t=t, alpha=1.0, curl=0.35, smoke_=0.0)
            # XÈO nhỏ khi chạm rìa sáng
            if lt > t0 + 0.2 and lt < t0 + 0.6:
                u = (lt - (t0 + 0.2)) / 0.4
                PV3.sizzle(ctx, 700, 1000, u, s=1.0, seed=610 + c)
    # bóng tối áp sát rìa sáng rồi khựng (chỉ dò, không lao vào)
    edge = (186.0, 1000.0)   # điểm ngoài rìa sáng (vùng tối gần rìa)
    probe = ease_io(seg(lt, 2.6, 4.6))
    draw_muc(ctx, edge[0], edge[1], s=1.55, t=t, facing=1, seed=330,
             look=(0.45, 0.25), mouth=0.20 + 0.05 * math.sin(lt * 2.0),
             lunge=0.10 * probe, rise=0.6 + 0.4 * probe, bob=0.3 * math.sin(lt * 3.0))
    # lửa chập chờn co nhẹ, rồi ổn lại
    lit = 0.55 + 0.25 * math.sin(lt * 9.0) + 0.2 * seg(lt, 0.0, 0.3)
    # Vối xoay về phía bóng tối gần rìa sáng
    lookL = bump(lt, 2.2, 3.4); lookR = bump(lt, 3.2, 4.2)
    pp = pose(x=700, y=1272, s=3.9, facing=-1, bob=0.5 * math.sin(t * 6.0),
              head_tilt=0.10 * lookL - 0.10 * lookR, gaze=(-0.62 * lookL + 0.60 * lookR, 0.15),
              hand_near=(13.0 - 2.0 * lookL + 1.0 * lookR, -46.5), hand_far=(-9.0 + 2.0 * lookL - 2.0 * lookR, -46.0))
    expr = "worried" if lt < 4.2 else "determined"
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.9, t, lit=lit, size=0.98, seed=5, glow_alpha=0.5 + 0.15 * lit)
    night_light(ctx, t, tip, holes_r=520, amount=1.0, depth=1500, warm=0.50, core=0.15)


# ================================================================ S24 — VÙNG SÁNG BÙNG ĐẢY LÙI (92.20–92.75)
def s24_tranh_ra(ctx, lt, dur, t):
    _muc_gather_bg(ctx, min(lt, 3.32), t, crawlers="all")
    tip = (648.13, 1030.2)
    r = 60 + 430 * ease_out(seg(lt, 0.0, 0.55))
    PR.pink_light_ring(ctx, tip[0], tip[1] - 8, r, t=t, alpha=0.95 * (1 - seg(lt, 0.3, 0.55)))
    recoil = bump(lt, 0.0, 0.3)
    pp = pose(x=700 + 18 * recoil, y=1272, s=3.9, facing=-1, bob=0.5 * math.sin(t * 5.5) - 0.5 * recoil,
              hand_near=(11.0 + 6.0 * recoil, -45.0 - 8.0 * recoil), head_tilt=-0.12 * recoil, gaze=(0.35, 0.2))
    anchors = RIG.draw(ctx, pp, expr="scared", item="torch")
    end_zoom(ctx)
    t2 = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.9, t, lit=0.97, size=0.98, seed=5, glow_alpha=0.56)
    night_light(ctx, t, t2, holes_r=520, amount=1.0, depth=1500, warm=0.50, core=0.15)


# ================================================================ S25 — THANH ĐUỐC TỤT 62% → 31% (92.75–100.18)
# L24: "Nhưng bó đuốc cháy mãi cũng cạn. Thanh lửa tụt từ sáu mươi hai phần trăm xuống còn ba mươi mốt. Vòng sáng co lại, bàn tay đen thò vào ngày một sâu hơn."
def s25_torch_drains(ctx, lt, dur, t):
    _muc_gather_bg(ctx, min(lt, 3.32), t, crawlers="all")
    PR.pebble(ctx, 580, 1312, 3.8, seed=58)   # hòn đá vấp chân (S27)
    back1 = ease_io(seg(lt, 0.0, 1.3)); back2 = ease_io(seg(lt, 1.9, 4.2))
    vx0 = 610 - 90 * back1 - 70 * back2
    vy = 1288 + 4 * back1
    kick, kenv = bite_kick(t)
    vx = vx0 + 6.0 * kick
    trip = bump(lt, 1.3, 1.95)
    moving = (lt < 1.3) or (lt > 1.95)
    flick = 0.78 - 0.36 * ease_io(seg(lt, 2.3, 4.1)) + 0.10 * math.sin(lt * 11.3) + 0.06 * math.sin(lt * 23.1)
    lit = clamp(flick, 0.26, 0.95)
    if lt < 1.3 or lt > 1.95:
        ph = lt * 8.2
        fx = 4.6 * math.sin(ph); fy = -max(0.0, math.cos(ph)) * 2.6
        bx = 4.6 * math.sin(ph + math.pi); by = -max(0.0, math.cos(ph + math.pi)) * 2.6
        pp = pose(x=vx, y=vy, s=3.85, facing=1, foot_near=(fx + 0.6, fy), foot_far=(bx - 0.6, by),
                  bob=-0.9 * abs(math.sin(ph)) - 0.4 * kenv, lean=-0.09 + 0.05 * kenv,
                  hand_near=(11.5 + 0.9 * math.sin(ph), -50.0 + 0.8 * abs(math.sin(ph))), hand_far=(-3.6 + 2.4 * math.sin(ph + math.pi), -37.5),
                  head_tilt=0.02, gaze=(0.5, 0.15), cloak=1.3 * math.sin(ph + 0.5), hair=0.4 * math.sin(ph + 0.5))
    else:
        pp = pose(x=vx, y=vy, s=3.85, facing=1, lean=-0.09 - 0.22 * trip + 0.05 * kenv, crouch=8.5 * trip + 1.2 * kenv,
                  foot_near=(3.2 * trip + 1.0, 0), foot_far=(-3.5, -1.5 * trip),
                  hand_near=(11.5 + 2.0 * trip, -50.0 + 6.0 * trip), hand_far=(-3.6 - 5.5 * trip, -37.5 - 17.0 * trip),
                  head_tilt=-0.10 * trip, gaze=(0.45, 0.25), bob=-1.2 * trip, sh=1.0 - 0.05 * trip)
    expr = "scared" if trip > 0.2 else "worried"
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.85, t, lit=lit, size=0.72 + 0.3 * lit, seed=5, glow_alpha=0.4 + 0.15 * lit)
    hole_r = 300 * (0.72 + 0.35 * lit)
    night_light(ctx, t, tip, holes_r=hole_r, amount=1.0, depth=1500, warm=0.50 + 0.08 * (1 - lit), core=0.12 + 0.06 * lit)
    # (thanh Bó Đuốc 62% → 31% do lớp overlay vẽ tại abs 94.45–97.25)
    # bóng mực đuổi theo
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
    # đôi mắt lớn dõi theo
    look_x = clamp(-0.55 + (vx - 610) * 0.0009, -0.7, -0.25)
    op = 0.98 - 0.18 * ease_io(seg(lt, 2.6, 4.2))
    draw_eyes(ctx, 790, 700, size=130, open_=op, look=(look_x, 0.52), alpha=1.0, slant=0.2, t=t, seed=77, glow=1.0, gap=1.02)


# ================================================================ S26 — "LỬA ƠI, ĐỪNG TẮT…!" (100.18–101.27)
def s26_lua_oi_dung_tat(ctx, lt, dur, t):
    _muc_gather_bg(ctx, min(lt, 3.32), t, crawlers="all")
    # Vối cầm đuốc lửa yếu, mắt long lanh (blink loop + gaze nhún nhàng)
    blink_on = (lt % 0.55) < 0.42
    pp = pose(x=700, y=1272, s=3.9, facing=-1, bob=0.3 * math.sin(t * 2.4),
              hand_near=(11.5, -46.5), hand_far=(-3.6, -37.0),
              head_tilt=0.02 + 0.01 * math.sin(lt * 6.0),
              gaze=(0.52 - 0.15 * (lt % 0.3), 0.14 + 0.08 * math.sin(lt * 5.0)))
    if blink_on:
        pp["blink"] = 0.9
    anchors = RIG.draw(ctx, pp, expr="worried", item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.9, t, lit=0.22, size=0.86, seed=5, glow_alpha=0.30)
    night_light(ctx, t, tip, holes_r=286, amount=1.0, depth=1500, warm=0.52, core=0.12)


# ================================================================ S27 — VẤP HÒN ĐÁ, ĐUỐC TUỘT KHỎI TAY RƠI TÕM VÀO VŨNG MỰC, TẮT NGẤM (101.27–106.32)
# L26: "Vối lùi bước, vấp phải hòn đá, bó đuốc tuột khỏi tay rơi tõm vào vũng mực. Xèo! Ngọn lửa tắt ngấm."
def s27_trip_torch_drops(ctx, lt, dur, t):
    _muc_gather_bg(ctx, min(lt, 3.32), t, crawlers="all")
    SX, SY = 580.0, 1312.0            # hòn đá vấp
    PX, PY = 532.0, 1322.0            # vũng mực
    PR.pebble(ctx, SX, SY, 3.8, seed=58)
    ink_puddle(ctx, PX, PY, 94, 25, seed=527, alpha=0.95)
    trip = bump(lt, 0.78, 1.22)
    sl = ease_io(seg(lt, 0.70, 1.15))   # 0→1: đuốc tuột khỏi tay
    vy = 1272.0
    # --- Vối quay mặt về phía tối (facing=1), LÙI bước sang trái 700→598 rồi vấp đá
    if lt < 0.72:
        ph = lt * 7.8
        vx = 700.0 - 102.0 * ease_out(seg(lt, 0.0, 0.72))
        pp = pose(x=vx, y=vy, s=3.9, facing=1, bob=-0.8 * abs(math.sin(ph)) + 0.4 * math.sin(t * 5.5),
                  lean=-0.07 + 0.02 * math.sin(ph), crouch=1.2,
                  foot_near=(3.8 * math.sin(ph) + 0.8, -max(0.0, math.cos(ph)) * 2.4),
                  foot_far=(3.8 * math.sin(ph + math.pi) - 0.8, -max(0.0, math.cos(ph + math.pi)) * 2.4),
                  hand_near=(13.0, -46.5), hand_far=(-3.6 + 2.2 * math.sin(ph + 1.0), -37.0),
                  head_tilt=0.0, gaze=(0.5, 0.14))
    elif lt < 1.9:
        pp = pose(x=598.0, y=vy, s=3.9, facing=1, crouch=8.2 * trip + 1.2,
                  lean=-0.10 - 0.26 * trip + 0.06 * sl,
                  bob=-1.2 * trip + 0.4 * math.sin(t * 5.5),
                  hand_near=(13.0 + 2.0 * trip + 2.5 * sl, -46.5 + 6.0 * trip - 8.0 * sl),
                  hand_far=(-3.6 - 5.0 * trip, -37.0 - 14.0 * trip),
                  head_tilt=-0.10 * trip + 0.04 * sl, gaze=(0.46, 0.25 - 0.1 * sl))
    else:
        pp = pose(x=598.0, y=vy, s=3.9, facing=1, crouch=1.4,
                  lean=-0.02, bob=0.4 * math.sin(t * 5.5) - 0.4 * bump(lt, 1.9, 2.4),
                  hand_near=(3.0, -39.0), hand_far=(-3.6, -37.0),
                  head_tilt=0.0, gaze=(0.46, 0.22))
    expr = "scared" if (trip > 0.25 or lt > 2.6) else "worried"
    anchors = RIG.draw(ctx, pp, expr=expr, item=("torch" if lt < 1.42 else None))
    end_zoom(ctx)

    if lt < 1.42:
        # --- còn cầm đuốc: lửa đuối dần, vòng sáng co
        tip = anchors["torch_tip"]
        lit = clamp(0.60 - 0.12 * lt + 0.07 * math.sin(lt * 15.0), 0.30, 0.70)
        draw_flame(ctx, anchors, 3.9, t, lit=lit, size=0.84, seed=5, glow_alpha=0.40 + 0.10 * lit)
        hole_r = 300.0 * (0.72 + 0.35 * lit)
        night_light(ctx, t, tip, holes_r=hole_r, amount=1.0, depth=1500, warm=0.52, core=0.12 + 0.06 * lit)
    else:
        # --- đuốc tuột khỏi tay, xoay rơi xuống vũng mực (1.42–2.42)
        x0, y0 = 638.0, 1082.0
        x1, y1 = PX + 10.0, PY - 14.0
        if lt < 2.42:
            u = ease_in(seg(lt, 1.42, 2.42))
            fx = _lerp(x0, x1, u)
            fy = _lerp(y0, y1, u) - 52.0 * math.sin(math.pi * u)
            ang = -0.22 + 2.55 * u * u
            sx_, sy_ = _zoom_pt(fx, fy, 1.03, 540, 1080)
            hr = _lerp(252.0, 44.0, u)
            night_light(ctx, t, (sx_, sy_ - 10), holes_r=hr, amount=1.0, depth=1500,
                        warm=0.50 * (1 - 0.7 * u), core=0.13 * (1 - 0.75 * u))
            lit_fall = clamp(0.54 - 0.95 * u, 0.0, 0.54)
            _torch_sprite(ctx, sx_, sy_, ang, lit=lit_fall, t=t, s=0.92)
        else:
            # --- đã chìm vào vũng mực: đuốc lún xuống, lửa tắt ngấm, màn đêm phủ kín
            sx_, sy_ = _zoom_pt(PX + 6.0, PY + 2.0, 1.03, 540, 1080)
            sink = ease_out(seg(lt, 2.42, 3.25))
            hr2 = _lerp(44.0, 7.0, sink)
            night_light(ctx, t, (sx_, sy_ - 8), holes_r=hr2, amount=1.0, depth=1500,
                        warm=0.16 * (1 - sink), core=0.02)
            if lt < 2.98:
                _torch_sprite(ctx, sx_, sy_ + 14.0 * seg(lt, 2.42, 2.72), 2.15, lit=0.0, t=t, s=0.92)
                # mặt vũng mực khẽ ánh lên quanh chỗ đuốc lún
                ink_puddle(ctx, sx_, sy_ + 6, 86, 20, seed=527, alpha=0.55)
            # bắn mực khi đuốc chạm vũng (2.38–3.02)
            if 2.36 <= lt < 3.02:
                u2 = (lt - 2.36) / 0.66
                PV3.ink_splash(ctx, sx_, sy_ - 6, u=u2, s=1.05, seed=52, alpha=0.92, n=10)
            # XÈO! + khói khi lửa tắt hẳn (3.30–3.90) — vẽ TRÊN lớp tối
            if 3.30 <= lt < 3.90:
                u3 = (lt - 3.30) / 0.60
                PV3.sizzle(ctx, sx_, sy_ - 10, u3, s=1.0, seed=520)
                sc = 1.22 - 0.22 * ease_out(min(1.0, u3 * 3.2))
                PV3.sfx_text(ctx, "XÈO!", sx_ - 30, sy_ - 250, 104, "fire_lt", "ink", rot=0.08,
                             alpha=clamp(2.3 * (1 - u3)), scale=sc, seed=61)
            if 3.45 <= lt < 4.75:
                u4 = (lt - 3.45) / 1.30
                PV3.smoke(ctx, sx_, sy_ - 16, min(1.0, u4 / 0.9), seed=521, s=1.05, alpha=0.62, n=5)
    # (thanh Bó Đuốc 31% → 0% do lớp overlay vẽ tại abs 101.5–104.7)


# ================================================================ S28 — ĐÊM TỐI: BÓNG MỰC CẮN XÉ TỨ PHÍA (106.32–114.13)
# L27: "Không còn ánh sáng, chúng lao vào như điên. Bóng Mực cắn xé tứ phía, Máu Vối tụt không phanh, Mất não vọt lên đỏ rực — hàng trăm con mắt trắng mở ra trong mực."
def s28_darkness_bites(ctx, lt, dur, t):
    _ink_dark_bg(ctx)
    begin_zoom(ctx, 1.03, 540, 1080)
    # mặt đất mực đen dưới chân Vối
    ctx.save(); ctx.translate(700, 1320); ctx.scale(1.0, 0.22)
    K.blob(ctx, 0, 0, 250, (0.031, 0.027, 0.038), seed=471, points=20, amp=10.0, alpha=0.95)
    ctx.restore()
    # hàng trăm con mắt trắng mở dần trong mực
    k_eyes = ease_io(seg(lt, 0.7, 5.4))
    if k_eyes > 0.01:
        PV3.glow_eyes_cluster(ctx, t=t, k=k_eyes, n=150, seed=909, region=(36, 430, 1044, 1510),
                              exclude=(700.0, 1230.0, 205.0))
    # đôi mắt lớn của Xứ Mực trong màn đêm
    draw_eyes(ctx, 790, 700, size=130, open_=0.95, look=(-0.46, 0.60),
              alpha=0.78 * ease_io(seg(lt, 0.0, 1.1)), slant=0.2, t=t, seed=77, glow=0.85, gap=1.02)

    # --- Vối: đứng sững giữa mực, run rẩy chịu từng nhịp cắn, cuối shot quờ trúng đá lửa
    FLX, FLY = 652.0, 1256.0
    grab = ease_io(seg(lt, 6.55, 7.35))
    kick, kenv = bite_kick(t)
    shiver = 0.85 * math.sin(lt * 43.0) * (0.55 + 0.45 * seg(lt, 0.1, 0.8)) * (1.0 - 0.5 * kenv)
    vx = 700.0 + 10.0 * kick + shiver
    crouch = 1.6 + 2.4 * ease_io(seg(lt, 0.3, 1.6)) + 1.4 * kenv + 8.2 * grab
    lean = 0.02 + 0.05 * kenv + 0.30 * grab
    pp = pose(x=vx, y=1272, s=3.9, facing=-1, crouch=crouch, lean=lean,
              bob=0.5 * math.sin(t * 6.5) - 0.6 * kenv,
              hand_near=(9.0 + 2.0 * kenv + 4.5 * grab, -39.0 - 8.0 * kenv + 28.0 * grab),
              hand_far=(-4.5 - 5.0 * kenv + 2.5 * grab, -37.0 - 12.0 * kenv + 10.0 * grab),
              head_tilt=0.05 * math.sin(lt * 3.4) * (1 - grab) - 0.10 * grab,
              gaze=(0.50 - 0.34 * grab, 0.22 + 0.34 * grab))
    if any(0.0 <= t - th < 0.55 for th in BITE_TIMES):
        expr = "scared"
    elif lt < 6.4:
        expr = "scared" if lt < 4.6 else "worried"
    else:
        expr = "determined"
    anchors = RIG.draw(ctx, pp, expr=expr, item=None)

    # --- 4 Bóng Mực lao vào cắn từ bốn phía
    lunge, mouth, rc = _lunge_state(t, BITE_TIMES)
    ents = [(336, 1288, 1, 11, 2.38), (1010, 1318, -1, 22, 2.22),
            (488, 1000, 1, 33, 2.05), (892, 1470, -1, 44, 2.15)]
    for (sx, sy, fac, sd, ms) in ents:
        info = draw_muc(ctx, sx, sy, s=ms, t=t, facing=fac, seed=sd,
                        look=(0.55 + 0.25 * lunge, 0.25), mouth=mouth, lunge=lunge, rise=1.0,
                        bob=0.35 * math.sin(t * 2.7 + sd))
        if info and lunge > 0.4:
            for th in BITE_TIMES:
                u = (t - th) / 0.40
                if 0.0 <= u < 1.0:
                    mx, my = info["mouth"]
                    draw_bite_fx(ctx, mx, my, u, s=1.2, seed=sd + int((th * 10) % 10), facing=fac)

    # --- cuối shot: viên đá lửa lấp lánh ngay tầm tay
    if lt > 6.45:
        ga = ease_out(seg(lt, 6.45, 6.95))
        PR.boulder(ctx, 540, 1358, 3.9, seed=45)
        PR.flint(ctx, FLX, FLY, 3.7, seed=3, t=t)
        if ga > 0.05:
            K.glow(ctx, FLX, FLY - 10, 36 + 8 * math.sin(lt * 11.0), "fire_lt",
                   0.36 * ga + 0.10 * math.sin(lt * 9.0), additive=True)
            PR.sparkle(ctx, FLX - 4, FLY - 26, 30 * (0.7 + 0.3 * math.sin(lt * 8.0)),
                       alpha=0.85 * ga, rot=lt * 1.4, seed=17)
    end_zoom(ctx)
    vignette(ctx, 0.42, col=(0.0, 0.0, 0.0))


# ================================================================ S29 — QUỜ TRÚNG ĐÁ LỬA, QUẸT MẠNH: "TÁCH!" (114.13–118.26)
# L28: "Trong cơn hỗn loạn, tay Vối quờ trúng viên đá lửa. Cậu nghiến răng, quẹt mạnh — tách!"
def s29_flint_strike2(ctx, lt, dur, t):
    _ink_dark_bg(ctx)
    begin_zoom(ctx, 1.03, 540, 1080)
    FLX, FLY = 652.0, 1256.0
    ST = 1.20
    # hàng trăm mắt trắng vẫn rình trong mực, mờ dần khi lửa sắp bén
    k_eyes = 1.0
    ea = 0.75 - 0.35 * seg(lt, ST, ST + 1.4)
    PV3.glow_eyes_cluster(ctx, t=t, k=k_eyes, n=150, seed=909, region=(36, 430, 1044, 1510),
                          exclude=(700.0, 1230.0, 215.0), alpha=ea)
    draw_eyes(ctx, 790, 700, size=130, open_=0.86, look=(-0.46, 0.62), alpha=0.62,
              slant=0.2, t=t, seed=77, glow=0.8, gap=1.02)

    # --- Vối quỳ quờ đá lửa
    gropA = bump(lt, 0.02, 0.55); gropB = bump(lt, 0.50, 1.00)
    hit = bump(lt, ST - 0.06, ST + 0.13)
    rise = ease_io(seg(lt, 1.75, 2.45))
    ember = seg(lt, 1.85, 2.5)
    kick, kenv = bite_kick(t)
    shiver = 0.7 * math.sin(lt * 41.0) * (1 - rise)
    vx = 700.0 + shiver - 8.0 * rise
    crouch = 9.4 - 8.0 * rise + 0.7 * hit
    lean = 0.36 - 0.33 * rise - 0.07 * hit
    hand_n = (5.0 + 8.2 * (gropA + gropB) + 3.6 * hit + 3.0 * rise, -36.5 + 28.0 * (gropA + gropB) + 3.0 * hit - 10.5 * rise)
    hand_f = (-3.6 - 1.5 * rise, -37.0 + 4.0 * (1 - rise))
    pp = pose(x=vx, y=1272, s=3.9, facing=-1, crouch=crouch, lean=lean,
              bob=0.4 * math.sin(t * 6.0) * (1 - rise) + 0.35 * math.sin(t * 2.4) * rise,
              hand_near=hand_n, hand_far=hand_f,
              head_tilt=0.10 * (1 - rise) - 0.06 * hit - 0.02 * rise,
              gaze=(0.50 - 0.10 * hit, 0.50 * (1 - rise) - 0.42 * rise))
    if lt < ST - 0.3:
        expr = "worried"
    elif lt < 1.85:
        expr = "determined"
    elif lt < 2.5:
        expr = "surprised"
    else:
        expr = "hopeful"
    if 0.60 < lt < 0.72:
        pp["blink"] = 0.9
    anchors = RIG.draw(ctx, pp, expr=expr, item=("torch_unlit" if rise > 0.02 else None))

    # --- hòn đá + viên đá lửa trên mặt đất
    PR.pebble(ctx, 520, 1338, 3.7, seed=58)
    PR.flint(ctx, FLX, FLY, 3.7, seed=3, t=t, picked=(lt > ST + 0.55))
    if lt <= ST + 0.55:
        gl = 0.55 + 0.45 * math.sin(lt * 7.5)
        K.glow(ctx, FLX, FLY - 10, 34 + 10 * gl, "fire_lt", (0.30 + 0.14 * gl) * (1 - 0.45 * rise), additive=True)
        PR.sparkle(ctx, FLX - 4, FLY - 26, 26 * (0.7 + 0.3 * math.sin(lt * 8.2)), alpha=0.8 * (1 - 0.5 * rise), rot=lt * 1.3, seed=17)

    # --- cú quẹt: "TÁCH!" + tia lửa + sizzle
    if ST - 0.06 <= lt < ST + 0.70:
        u = clamp((lt - ST) / 0.64)
        if u >= 0.0:
            sc = 1.28 - 0.28 * ease_out(min(1.0, u * 3.4))
            PV3.sfx_text(ctx, "TÁCH!", 566, 962, 104, "fire_lt", "ink", rot=-0.10,
                         alpha=clamp(2.6 * (1 - u)), scale=sc, seed=14)
            _sparks(ctx, FLX, FLY - 26, min(1.0, u * 1.35), seed=74, n=8, scale=1.0)
            PV3.sizzle(ctx, FLX, FLY, min(1.0, u * 1.5), s=1.0, seed=54)
            if u < 0.35:
                K.glow(ctx, FLX, FLY - 22, 130, "fire_lt", 0.55 * (1 - u / 0.35), additive=True)

    # --- lửa bén trên đuốc (đầu shot sau sẽ bùng to)
    if rise > 0.02:
        tip = anchors["torch_tip"]
        tip_s = _zoom_pt(tip[0], tip[1], 1.03, 540, 1080) if False else tip
        fl = 0.30 * ember + 0.08 * math.sin(lt * 18.0) * ember
        K.glow(ctx, tip_s[0], tip_s[1], 70 + 40 * ember, "fire_lt", 0.30 * ember, additive=True)
        PR.flame(ctx, tip_s[0], tip_s[1] + 6, 1.5 + 0.9 * ember, t=t, seed=15, size=0.5 + 0.25 * ember,
                 lit=clamp(0.45 + 0.25 * math.sin(lt * 19.0)) * ember, glow_alpha=0.25 * ember, embers=False)
        for k in range(3):
            if 2.05 + k * 0.42 <= lt < 2.45 + k * 0.42:
                _sparks(ctx, tip_s[0], tip_s[1], (lt - (2.05 + k * 0.42)) / 0.4, seed=76 + k * 3, n=4, scale=0.45)
    end_zoom(ctx)
    vignette(ctx, 0.42, col=(0.0, 0.0, 0.0))


# ================================================================ S30 — NGỌN LỬA BÙNG LÊN, VÒNG SÁNG NỔ TUNG (118.26–123.25)
# L29: "Ngọn lửa bùng lên, vòng sáng nổ tung. Lũ bóng đen rú lên, rụt tay lại, tan thành mực loãng."
def s30_relight_burst(ctx, lt, dur, t):
    begin_zoom(ctx, 1.03, 540, 1080)
    WORLD.draw(ctx, (150, 76))
    V2.grade(ctx, "night", 1.0)
    PR.boulder(ctx, 962, 1380, 3.8, seed=47)
    PR.dry_grass(ctx, 190, 1372, 3.5, seed=8, t=t)

    B0 = 0.08
    pop = bump(lt, B0, B0 + 0.9)
    up = ease_out(seg(lt, 0.0, 0.58))
    lookL = bump(lt, 2.7, 3.4); lookR = bump(lt, 3.4, 4.1)
    shake = 0.8 * math.sin(lt * 56.0) * (1 - up) * (lt > B0)
    pp = pose(x=700 + shake, y=1272, s=3.9, facing=-1,
              crouch=6.8 * (1 - up) + 1.3, lean=0.24 * (1 - up) - 0.02 - 0.03 * pop,
              bob=0.5 * math.sin(t * 5.5) - 0.6 * pop,
              hand_near=(11.5 + 2.5 * pop, -45.0 - 8.0 * pop - 3.0 * up),
              hand_far=(-4.5 - 3.0 * pop, -37.0 - 7.0 * pop - 2.0 * (1 - up)),
              head_tilt=-0.03 - 0.07 * pop + 0.12 * lookL - 0.12 * lookR,
              gaze=(0.50 - 0.55 * lookL + 0.50 * lookR, 0.12 - 0.18 * pop))
    if lt < B0 + 0.5:
        expr = "determined"
    elif lt < 2.2:
        expr = "surprised"
    elif lt < 3.5:
        expr = "hopeful"
    else:
        expr = "happy"
    if 3.0 < lt < 3.12:
        pp["blink"] = 0.9
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]

    # --- lửa bùng + hai vòng sáng nổ
    draw_flame(ctx, anchors, 3.9, t, lit=1.0, size=0.98 + 0.42 * pop, seed=5, glow_alpha=0.50 + 0.22 * pop)
    for (t0, rmax, a0, dur_) in [(B0, 760, 0.95, 1.0), (B0 + 0.72, 900, 0.62, 1.1)]:
        u = seg(lt, t0, t0 + dur_)
        if 0.0 < u < 1.0:
            rr = 70 + rmax * ease_out(u)
            PR.pink_light_ring(ctx, tip[0], tip[1] - 8, rr, t=t, alpha=a0 * (1 - u) ** 0.75)
    # flash ấm lúc bùng (không phủ kín nền mực)
    if B0 < lt < B0 + 0.42:
        u = (lt - B0) / 0.42
        ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
        g = cairo.RadialGradient(tip[0], tip[1], 0, tip[0], tip[1], 860)
        a = 0.42 * (1 - u) ** 1.5
        g.add_color_stop_rgba(0.0, 1.0, 0.88, 0.60, a)
        g.add_color_stop_rgba(0.55, 1.0, 0.72, 0.38, a * 0.55)
        g.add_color_stop_rgba(1.0, 1.0, 0.62, 0.28, 0.0)
        ctx.set_source(g); ctx.paint(); ctx.restore()

    # --- vòng sáng mở rộng, đẩy lùi bóng tối
    hole_r = 300 + 235 * ease_out(seg(lt, B0, B0 + 1.15))
    night_light(ctx, t, tip, holes_r=hole_r, amount=1.0, depth=1500,
                warm=0.52 + 0.10 * pop + 0.05 * seg(lt, 3.0, 4.2), core=0.15 + 0.10 * pop)

    # --- đôi mắt lớn của Xứ Mực nhắm tịt, mờ dần
    op_e = 0.92 * (1 - ease_io(seg(lt, 0.9, 2.2)))
    a_e = 0.80 * (1 - ease_io(seg(lt, 1.4, 2.9)))
    if a_e > 0.02:
        draw_eyes(ctx, 790, 700, size=130, open_=max(0.06, op_e), look=(-0.42, 0.55),
                  alpha=a_e, slant=0.2, t=t, seed=77, glow=0.8, gap=1.02)

    # --- Bóng Đói + 5 Bóng Mực rú lên, rụt lại rồi tan thành mực loãng (vẽ trên lớp mực)
    rec = ease_io(seg(lt, 0.26, 1.45))
    shriek = seg(lt, 1.15, 1.7) * (1 - seg(lt, 2.35, 3.0))
    # Bóng Đói
    bx, by = _zoom_pt(348, 1196, 1.03, 540, 1080)
    dis_b = ease_io(seg(lt, 2.15, 4.35))
    if dis_b < 0.995:
        cx = bx - 74 * rec
        cy = by + 8 * rec
        arm_near = (_lerp(50.0, 19.0, rec) + 5.0 * shriek * math.sin(lt * 19.0),
                    _lerp(-52.0, -30.0, rec) - 7.0 * shriek)
        arm_far = (_lerp(37.0, 13.0, rec) + 4.0 * shriek * math.sin(lt * 17.0 + 1.0),
                   _lerp(-72.0, -42.0, rec) - 6.0 * shriek)
        cp = dict(x=cx, y=cy, s=3.66, facing=1, rise=1.0,
                  sway=(2.2 * (1 - 0.6 * rec)) * math.sin(lt * 5.0) + 2.6 * shriek * math.sin(lt * 22.0),
                  lean=0.14 - 0.42 * rec,
                  head_tilt=-0.20 * rec + 0.09 * shriek * math.sin(lt * 17.0),
                  mouth=0.34 + 0.52 * shriek + 0.08 * rec,
                  arm_near=arm_near, arm_far=arm_far, eye=1.0, dissolve=dis_b, t=t, seed=500)
        BONG.draw(ctx, cp, t=t)
    # 5 Bóng Mực
    crawlers = [(196, 1168, 1.72, 1, 311, 2.30, 4.15), (318, 1412, 1.95, 1, 322, 2.50, 4.35),
                (566, 1470, 1.82, 1, 333, 2.60, 4.50), (902, 1440, 2.00, -1, 344, 2.20, 4.05),
                (1012, 1202, 1.68, -1, 355, 2.70, 4.60)]
    for (wx, wy, ms, fac, sd, d0, d1) in crawlers:
        sx, sy = _zoom_pt(wx, wy, 1.03, 540, 1080)
        dis = ease_io(seg(lt, d0, d1))
        if dis >= 0.995:
            continue
        sh_c = seg(lt, 1.05, 1.6) * (1 - seg(lt, d0 - 0.15, d0 + 0.45))
        x = sx - fac * 36 * rec
        y = sy + 6 * rec
        draw_muc(ctx, x, y, s=ms * 1.03, t=t, facing=fac, seed=sd,
                 look=(-0.50 * rec + 0.30 * (1 - rec), 0.28 - 0.1 * rec),
                 mouth=0.20 + 0.56 * sh_c + 0.24 * rec, lunge=0.0, rise=1.0, dissolve=dis,
                 bob=0.4 * math.sin(lt * 7.0 + sd) + 1.0 * sh_c * math.sin(lt * 23.0 + sd))

    # --- vũng mực loãng còn lại
    rem_b = ease_out(seg(lt, 2.7, 4.3))
    if rem_b > 0.02:
        ink_puddle(ctx, bx - 60, by + 4, 150 * rem_b, 24 * rem_b, seed=9, alpha=0.88 * rem_b)
    for (wx, wy, ms, fac, sd, d0, d1) in crawlers:
        sx, sy = _zoom_pt(wx, wy, 1.03, 540, 1080)
        rem = ease_out(seg(lt, (d0 + d1) * 0.5, d1 + 0.25))
        if rem > 0.02:
            ink_puddle(ctx, sx - fac * 26, sy + 4, 40 * ms * rem, 9 * ms * rem, seed=sd + 5, alpha=0.85 * rem)


# ================================================================ S31 — "LẦN NÀY… LỬA SẼ KHÔNG TẮT!" (123.25–124.66)
def s31_lan_nay(ctx, lt, dur, t):
    z = 1.10 + 0.035 * ease_out(seg(lt, 0.0, dur))
    begin_zoom(ctx, z, 610, 1010)
    WORLD.draw(ctx, (150, 76))
    V2.grade(ctx, "night", 1.0)
    PR.boulder(ctx, 962, 1380, 3.8, seed=47)
    PR.dry_grass(ctx, 210, 1372, 3.5, seed=8, t=t)

    pulse = math.sin(lt * 7.4)
    pp = pose(x=700, y=1272, s=3.9, facing=-1,
              bob=0.4 * math.sin(t * 5.5) - 0.5 * bump(lt, 0.0, 0.4),
              crouch=1.4, lean=-0.02 - 0.03 * bump(lt, 0.3, 1.1),
              hand_near=(11.5, -50.0 - 1.5 * pulse),
              hand_far=(-4.0, -39.0 + 1.0 * pulse),
              head_tilt=-0.03 + 0.015 * pulse, gaze=(0.52, -0.06))
    if 0.05 < lt < 1.25:
        pp["mouth_open"] = 0.22 + 0.30 * abs(math.sin(lt * 17.5))
    if 0.55 < lt < 0.67:
        pp["blink"] = 0.9
    expr = "determined" if lt < 0.85 else "smug"
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.9 * z, t, lit=1.0, size=0.98 + 0.03 * pulse, seed=5, glow_alpha=0.58)
    night_light(ctx, t, tip, holes_r=560, amount=1.0, depth=1500, warm=0.50, core=0.16)


# ================================================================ S32 — ĐÊM ĐẦU TIÊN: LỬA CÒN, NGƯỜI CÒN → TRỜI HỬNG (124.66–131.33)
# L31: "Đêm đầu tiên ở Xứ Mực, Vối học được luật số một: lửa còn, người còn. Cậu ôm chặt đuốc, đứng giữa vòng sáng cho tới khi trời hửng."
def s32_till_dawn(ctx, lt, dur, t):
    begin_zoom(ctx, 1.03, 540, 1080)
    WORLD.draw(ctx, (150, 76))
    dk = ease_io(seg(lt, 4.25, 5.75))         # 0 = đêm, 1 = hửng sáng
    nk = 1.0 - dk
    V2.grade(ctx, "night", nk)
    if dk > 0.02:
        V2.grade(ctx, "dusk", 0.42 * dk)
        sy = 830 - 350 * dk
        K.glow(ctx, 850, sy, 430, "fire_lt", 0.30 * dk, additive=True)
        K.glow(ctx, 850, sy, 140, "fire", 0.40 * dk, additive=True)
        ctx.new_path(); ctx.arc(850, sy, 62, 0, TAU)
        ctx.set_source_rgba(*K.col("fire_lt", 0.90 * dk)); ctx.fill()
        ctx.new_path(); ctx.arc(850, sy, 62, 0, TAU)
        ctx.set_source_rgba(*K.col("fire", 0.34 * dk)); ctx.set_line_width(5.0); ctx.stroke()
    PR.boulder(ctx, 962, 1380, 3.8, seed=47)
    PR.dry_grass(ctx, 190, 1372, 3.5, seed=8, t=t)
    PR.bush(ctx, 128, 1392, 3.6, seed=33, sway=math.sin(t * 1.6) * 0.5)

    # --- Vối ôm chặt đuốc, đứng giữa vòng sáng
    hug = ease_io(seg(lt, 0.15, 0.95))
    look_sky = ease_io(seg(lt, 3.95, 4.75))
    lookL = bump(lt, 1.1, 1.8); lookR = bump(lt, 1.9, 2.6)
    shiver = 0.55 * math.sin(lt * 39.0) * seg(lt, 0.25, 0.65) * (1 - hug)
    pp = pose(x=700 + shiver, y=1272, s=3.9, facing=-1, bob=0.5 * math.sin(t * 2.2),
              crouch=1.5 + 1.0 * hug,
              lean=0.02 + 0.05 * hug - 0.04 * look_sky,
              hand_near=(9.0 + 2.5 * hug, -44.0 - 2.0 * hug),
              hand_far=(-3.6 + 6.5 * hug, -37.0 - 8.0 * hug),
              head_tilt=0.06 * hug - 0.17 * look_sky + 0.11 * lookL - 0.11 * lookR,
              gaze=(0.42 * (1 - look_sky) - 0.62 * lookL + 0.58 * lookR + 0.15 * look_sky,
                    0.12 * (1 - look_sky) - 0.46 * look_sky))
    if lt < 0.85:
        expr = "determined"
    elif lt < 4.15:
        expr = "determined" if 2.5 < lt < 3.8 else "worried"
    elif lt < 5.3:
        expr = "hopeful"
    else:
        expr = "happy"
    if 2.9 < lt < 3.0 or 6.2 < lt < 6.32:
        pp["blink"] = 0.9
    anchors = RIG.draw(ctx, pp, expr=expr, item="torch")
    end_zoom(ctx)
    tip = anchors["torch_tip"]
    draw_flame(ctx, anchors, 3.9, t, lit=0.94 - 0.10 * dk, size=0.96 + 0.06 * bump(lt, 0.15, 1.0), seed=5,
               glow_alpha=0.52 - 0.18 * dk)
    if nk > 0.002:
        hole_r = 520.0 + 860.0 * ease_out(seg(lt, 4.20, 5.85))
        night_light(ctx, t, tip, holes_r=hole_r, amount=nk, depth=1500, warm=0.52 * nk, core=0.15 * nk)
    # vài đôi mắt trắng còn rình ngoài rìa sáng, tan khi trời hửng
    ea = 0.34 * nk
    if ea > 0.015:
        PV3.glow_eyes_cluster(ctx, t=t, k=1.0, n=40, seed=911, region=(36, 420, 1044, 1180),
                              exclude=(700.0, 1240.0, 235.0), alpha=ea)
    if dk > 0.02:
        vignette(ctx, 0.30 * nk, col=(0.0, 0.0, 0.0))


# ================================================================ S33 — BÌNH MINH: "NGÀY MAI… PHẢI KIẾM GÌ ĐỂ ĂN." (131.33–132.94)
# L32 V: "Ngày mai… phải kiếm gì để ăn."
def s33_immediate_eat(ctx, lt, dur, t):
    begin_zoom(ctx, 1.02, 540, 1080)
    WORLD.draw(ctx, (190, 84))
    V2.grade(ctx, "dusk", 0.42)
    K.glow(ctx, 820, 430, 430, "fire_lt", 0.16, additive=True)
    PR.boulder(ctx, 948, 1352, 3.7, seed=47)
    PR.bush(ctx, 136, 1338, 3.5, seed=36, sway=math.sin(t * 1.5) * 0.4)
    PR.dry_grass(ctx, 272, 1346, 3.4, seed=9, t=t)

    # --- Vối ngồi bệt, tay ôm bụng, bụng cồn cào
    up = ease_out(seg(lt, 1.02, 1.40))
    u = seg(lt, 0.34, 0.62) * (1 - seg(lt, 1.25, 1.58))
    shiver = 0.3 * math.sin(t * 2.6)
    pp = pose(x=700 + shiver, y=1262, s=3.9, facing=-1, bob=0.4 * math.sin(t * 2.2),
              crouch=20.5 - 3.2 * up, lean=0.20 - 0.10 * up,
              hand_near=(6.0 - 1.5 * up, -30.0 - 3.0 * up),
              hand_far=(-2.5 + 1.5 * up, -31.0 - 4.0 * up),
              foot_near=(9.5, 0.0), foot_far=(5.5, 0.0),
              head_tilt=0.10 - 0.12 * up, gaze=(0.45, 0.24 - 0.16 * up))
    if 0.02 < lt < 1.46:
        pp["mouth_open"] = 0.20 + 0.30 * abs(math.sin(lt * 16.0)) * seg(lt, 0.0, 0.08) * (1 - seg(lt, 1.34, 1.46))
    expr = "tired" if lt < 0.95 else "worried"
    RIG.draw(ctx, pp, expr=expr, item=None)
    if u > 0.02:
        draw_growl(ctx, 648, 1178, u=clamp(u * 1.25), flip=1, t=t, seed=63, scale=1.05)
        draw_growl_text(ctx, 730, 1138, alpha=clamp(u * 1.3), scale=1.1)
    end_zoom(ctx)


# ================================================================ S34 — NGÀY 2: BỤNG ĐÓI BÁO ĐỎ — "MIẾNG ĂN ĐẦU TIÊN" (132.94–137.20)
# L33: "Bụng cậu đã đói đến mức báo đỏ. Ngày hai — Miếng ăn đầu tiên — bắt đầu."
def s34_day2_card(ctx, lt, dur, t):
    begin_zoom(ctx, 1.02 + 0.035 * ease_io(seg(lt, 0.0, dur)), 540, 1080)
    WORLD.draw(ctx, (190, 84))
    V2.grade(ctx, "dusk", 0.40)
    K.glow(ctx, 820, 430, 430, "fire_lt", 0.17, additive=True)
    PR.boulder(ctx, 948, 1352, 3.7, seed=47)
    PR.bush(ctx, 136, 1338, 3.5, seed=36, sway=math.sin(t * 1.5) * 0.4)
    PR.dry_grass(ctx, 272, 1346, 3.4, seed=9, t=t)

    # --- Vối gượng đứng dậy, nhìn quanh tìm thức ăn, bước tới
    up = ease_io(seg(lt, 0.08, 0.88))
    lookL = bump(lt, 0.85, 1.5); lookR = bump(lt, 1.45, 2.1)
    step = ease_io(seg(lt, 2.25, 3.55))
    walk_ph = (lt - 2.25) * 8.6 if 2.25 < lt < 3.55 else None
    g = seg(lt, 0.02, 0.16) * (1 - seg(lt, 0.95, 1.30))
    if walk_ph is not None:
        fx = 4.8 * math.sin(walk_ph); fy = -max(0.0, math.cos(walk_ph)) * 2.8
        bx_ = 4.8 * math.sin(walk_ph + math.pi); by_ = -max(0.0, math.cos(walk_ph + math.pi)) * 2.8
        pp = pose(x=700 - 44 * step, y=1262, s=3.9, facing=-1,
                  foot_near=(fx + 0.6, fy), foot_far=(bx_ - 0.6, by_),
                  bob=-0.9 * abs(math.sin(walk_ph)) + 0.3 * math.sin(t * 2.4),
                  crouch=1.4, lean=0.06,
                  hand_near=(8.0 + 1.2 * math.sin(walk_ph), -40.0), hand_far=(-3.8 + 2.0 * math.sin(walk_ph + math.pi), -37.5),
                  head_tilt=-0.02, gaze=(0.50, 0.10))
    else:
        pp = pose(x=700 - 44 * step, y=1262, s=3.9, facing=-1,
                  crouch=20.5 * (1 - up) + 1.4,
                  lean=0.20 * (1 - up) + 0.02,
                  bob=0.4 * math.sin(t * 2.4),
                  hand_near=(6.0 - 3.5 * up, -30.0 - 10.0 * up),
                  hand_far=(-2.5 + 0.5 * up, -31.0 - 6.0 * up),
                  foot_near=(9.5 * (1 - up) + 2.4 * up, 0.0),
                  foot_far=(5.5 * (1 - up) - 2.4 * up, 0.0),
                  head_tilt=0.10 * (1 - up) + 0.12 * lookL - 0.12 * lookR,
                  gaze=(0.45 - 0.58 * lookL + 0.55 * lookR, 0.20 - 0.10 * up))
    if lt < 0.95:
        expr = "tired"
    elif lt < 1.75:
        expr = "worried"
    else:
        expr = "determined"
    RIG.draw(ctx, pp, expr=expr, item=None)
    if g > 0.02:
        gy = 1216 - 34 * up
        draw_growl(ctx, 640, gy, u=clamp(g * 1.25), flip=1, t=t, seed=64, scale=1.05)
        draw_growl_text(ctx, 724, gy - 40, alpha=clamp(g * 1.3), scale=1.1)
    end_zoom(ctx)


# ================================================================ S35 — GIỌT MỰC → MẮT + NỤ CƯỜI QUỶ MỊ (137.20–143.20)
# L35 (CTA): "Theo dõi để xem tập tiếp nhé"
# Giữ nhịp gốc s19: giọt mực trắng rơi → chạm đáy → gợn sóng → con mắt mở ra.
# Mới: mắt giữ mở lâu hơn; nụ cười quỷ mị (nhếch mép lệch, hàm răng sáng) mở ra
# đồng bộ với mắt trong bóng tối, giãn nhẹ theo nhịp thở; khép mắt + tan vào đen ở cuối.
S35_HIT = 0.56
S35_EYE_T = 0.90
S35_OPEN0, S35_OPEN1 = 1.20, 1.50
S35_CLOSE0, S35_CLOSE1 = 5.25, 5.62
S35_SMILE0, S35_SMILE1 = 1.26, 2.12
S35_FADE0, S35_FADE1 = 5.44, 5.98


def _s35_lens_half(s):
    return (max(0.0, 1.0 - s * s)) ** 0.68


def _s35_smile_u(lt):
    return ease_out(seg(lt, S35_SMILE0, S35_SMILE1))


def _s35_eye_open(lt):
    if lt < S35_OPEN0:
        return 0.0
    if lt < S35_OPEN1:
        return ease_io(seg(lt, S35_OPEN0, S35_OPEN1))
    if lt < S35_CLOSE0:
        # mở to, thở nhẹ; khép dần trước khi fade
        return 1.0 + 0.026 * math.sin((lt - S35_OPEN1) * 2.6) * (1.0 - seg(lt, 4.95, S35_CLOSE0))
    if lt < S35_CLOSE1:
        return 1.0 - ease_io(seg(lt, S35_CLOSE0, S35_CLOSE1))
    return 0.0


def _s35_ripple_rings(ctx, lt):
    """Gợn sóng mực loang chậm phía sau mắt + nụ cười (giữ nhịp thở của bóng tối)."""
    hold = seg(lt, 1.05, 1.65) * (1.0 - ease_io(seg(lt, 5.15, 5.85)))
    if hold <= 0.01:
        return
    for k in range(2):
        ph = ((lt - 1.05) / 1.45 + 0.5 * k) % 1.0
        rx = 180.0 + 470.0 * ph
        ry = rx * 0.26
        ctx.save()
        ctx.translate(540.0, 1346.0)
        ctx.scale(1.0, ry / rx)
        ctx.new_path()
        ctx.arc(0.0, 0.0, rx, 0.0, TAU)
        ctx.set_source_rgba(*K.col("paper_lt", 0.16 * ((1.0 - ph) ** 1.6) * hold))
        ctx.set_line_width(max(1.5, 5.0 * (1.0 - ph)))
        ctx.stroke()
        ctx.restore()


def _s35_smile(ctx, lt, t):
    """Nụ cười quỷ mị: lưỡi liềm răng sáng, nhếch lệch lên phải, rung nhẹ theo nhịp."""
    u = _s35_smile_u(lt)
    fade = 1.0 - ease_io(seg(lt, 5.34, 5.92))
    if u <= 0.01 or fade <= 0.01:
        return
    cx, cy = 540.0, 1524.0
    half = 96.0 + 170.0 * u
    pulse = 1.0 + 0.035 * math.sin(lt * 5.3 - 0.6)
    depth = (22.0 + 54.0 * u) * pulse
    tilt = -0.058 * u

    # quầng sáng lạnh + ánh lửa nhẹ phía sau nụ cười
    K.glow(ctx, cx, cy + depth * 0.46, half * 1.14, "paper_lt", 0.10 * u * fade * pulse, additive=True)
    K.glow(ctx, cx + 18.0, cy + depth * 0.36, half * 0.72, "fire_lt", 0.050 * u * fade, additive=True)

    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(tilt)

    def _mouth_path():
        ctx.new_path()
        ctx.move_to(-half, -8.0)
        ctx.curve_to(-half * 0.64, depth * 0.66, -half * 0.30, depth * 1.00, 0.0, depth * 1.04)
        ctx.curve_to(half * 0.30, depth * 1.00, half * 0.68, depth * 0.64, half, -16.0)
        ctx.curve_to(half * 0.62, depth * 0.22, half * 0.30, depth * 0.05, 0.0, depth * 0.05)
        ctx.curve_to(-half * 0.30, depth * 0.05, -half * 0.64, depth * 0.22, -half, -8.0)
        ctx.close_path()

    # lưỡi liềm sáng (hàm răng)
    _mouth_path()
    ctx.set_source_rgba(*K.col("paper_lt", 0.94 * fade))
    ctx.fill()

    # bóng tối phủ mép trên + các kẽ răng
    ctx.save()
    _mouth_path()
    ctx.clip()
    g = cairo.LinearGradient(0.0, -18.0, 0.0, depth * 0.64)
    g.add_color_stop_rgba(0.0, 0.045, 0.038, 0.052, 0.72 * fade)
    g.add_color_stop_rgba(0.55, 0.045, 0.038, 0.052, 0.20 * fade)
    g.add_color_stop_rgba(1.0, 0.045, 0.038, 0.052, 0.0)
    ctx.rectangle(-half - 8.0, -56.0, 2.0 * half + 16.0, depth + 120.0)
    ctx.set_source(g)
    ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, frac in enumerate((-0.80, -0.62, -0.44, -0.26, -0.08, 0.10, 0.28, 0.46, 0.64, 0.81)):
        x0 = frac * half + (K.h01(k, 351, "x") - 0.5) * 5.0
        sway = (K.h01(k, 352, "s") - 0.5) * 8.0 * u
        ctx.new_path()
        ctx.move_to(x0 * 0.96, -46.0)
        ctx.curve_to(x0 + sway * 0.4, depth * 0.30, x0 + sway, depth * 0.72, x0, depth * 1.18 + 12.0)
        ctx.set_source_rgba(0.055, 0.047, 0.060, 0.90 * fade)
        ctx.set_line_width(6.0 + 2.0 * K.h01(k, 353, "w"))
        ctx.stroke()
    ctx.restore()

    # viền môi mỏng + vệt nhếch mép ở hai góc
    _mouth_path()
    ctx.set_source_rgba(*K.col("paper_lt", 0.52 * fade))
    ctx.set_line_width(2.4)
    ctx.stroke()
    for sgn in (-1, 1):
        x0 = sgn * half
        y0 = -16.0 if sgn > 0 else -8.0
        pts = [(x0 - sgn * 4.0, y0),
               (x0 + sgn * 26.0 * u, y0 - 12.0 * u),
               (x0 + sgn * 48.0 * u, y0 - 34.0 * u)]
        K.brush(ctx, pts, 5.0, "paper_lt", seed=350 + sgn, amp=1.0 * u,
                alpha=0.34 * fade * u, taper_start=0.25, taper_end=0.15, pass2=False, spacing=4.0)
    ctx.restore()


def _s35_eye(ctx, lt, t):
    """Con mắt mở lâu, liếc quét rồi khoá thẳng vào người xem; đồng bộ nụ cười."""
    fade = 1.0 - ease_io(seg(lt, S35_FADE0, S35_FADE1))
    if lt < S35_EYE_T or fade <= 0.001:
        return
    cxe, cye = 540.0, 1342.0
    rx = 96.0 + 214.0 * ease_out(seg(lt, S35_EYE_T, 1.42))
    o = _s35_eye_open(lt)
    u = _s35_smile_u(lt)
    pulse = 1.0 + 0.12 * math.sin(lt * 5.3 - 0.6) * u

    if o > 0.04:
        K.glow(ctx, cxe, cye, rx * 1.20, "paper_lt", 0.15 * o * fade * pulse, additive=True)
        K.glow(ctx, cxe, cye, rx * 1.55, "fire_lt", 0.055 * o * fade * (0.75 + 0.25 * pulse), additive=True)

    ry_max = 96.0
    ry = max(2.0, ry_max * (0.055 + 0.945 * max(0.0, o)) * (1.0 - 0.045 * u))
    N = 44
    ss = [-1.0 + 2.0 * i / N for i in range(N + 1)]
    top = [(cxe + rx * s, cye - ry * _s35_lens_half(s)) for s in ss]
    bot = [(cxe + rx * s, cye + ry * _s35_lens_half(s)) for s in ss[::-1]]
    lens = top + bot

    def _lens_path():
        ctx.new_path()
        for j, (px, py) in enumerate(lens):
            if j == 0:
                ctx.move_to(px, py)
            else:
                ctx.line_to(px, py)
        ctx.close_path()

    # vệt gợn trắng hình lá lúc mí còn khép / vừa khép lại
    a_ring = seg(lt, S35_EYE_T, 1.02) * (1.0 - seg(o, 0.05, 0.30)) * fade
    if a_ring > 0.02:
        _lens_path()
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(*K.col(WHITE, 0.88 * a_ring))
        ctx.set_line_width(8.5)
        ctx.stroke()

    a_fill = seg(o, 0.08, 0.42) * fade
    if a_fill > 0.01:
        _lens_path()
        ctx.set_source_rgba(*K.col(WHITE, 0.97 * a_fill))
        ctx.fill()
        if o > 0.12:
            ctx.save()
            _lens_path()
            ctx.clip()
            # liếc quét trái → phải khi mở mắt, rồi khoá thẳng vào người xem khi nụ cười nở
            scan1 = ease_io(seg(lt, 1.46, 1.86))
            scan2 = ease_io(seg(lt, 1.98, 2.40))
            micro = seg(lt, 2.75, 3.20) * 0.03 * math.sin((lt - 2.4) * 1.35)
            lookx = -0.34 + 0.58 * scan1 - 0.24 * scan2 + micro
            looky = seg(lt, 2.90, 3.40) * 0.035 * math.sin(lt * 1.6 + 0.4)
            pxc = cxe + lookx * rx * 0.52
            pyc = cye + 3.0 + looky * ry * 0.35
            pry = ry * 0.82
            prx = max(8.0, 26.0 * (0.75 + 0.25 * max(0.0, o)) * (1.0 - 0.16 * u))
            ctx.save()
            ctx.translate(pxc, pyc)
            ctx.scale(prx, pry)
            ctx.new_path()
            ctx.arc(0.0, 0.0, 1.0, 0.0, TAU)
            ctx.restore()
            ctx.set_source_rgba(*K.col(INK, 0.985 * a_fill))
            ctx.fill()
            # đốm sáng chính + đốm phụ
            ctx.save()
            ctx.translate(pxc - prx * 0.36, pyc - pry * 0.36)
            ctx.scale(7.5, 7.5)
            ctx.new_path()
            ctx.arc(0.0, 0.0, 1.0, 0.0, TAU)
            ctx.restore()
            ctx.set_source_rgba(*K.col(WHITE, 0.92 * a_fill))
            ctx.fill()
            ctx.save()
            ctx.translate(pxc + prx * 0.34, pyc + pry * 0.40)
            ctx.scale(3.2, 3.2)
            ctx.new_path()
            ctx.arc(0.0, 0.0, 1.0, 0.0, TAU)
            ctx.restore()
            ctx.set_source_rgba(*K.col(WHITE, 0.55 * a_fill))
            ctx.fill()
            ctx.restore()

    if o > 0.10:
        a_rim = seg(o, 0.10, 0.40) * fade
        _lens_path()
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_source_rgba(*K.col(INK, 0.96 * a_rim))
        ctx.set_line_width(11.0)
        ctx.stroke()


def s35_s19_end(ctx, lt, dur, t):
    ctx.set_source_rgb(0.0, 0.0, 0.0)
    ctx.paint()
    if lt < S35_HIT:
        # ---- GIỌT MỰC TRẮNG RƠI (giữ nguyên tạo hình s19)
        u = seg(lt, 0.03, S35_HIT)
        y = -90.0 + (1340.0 + 90.0) * (u ** 2.2)
        x = 540.0
        trail = [(x, y - 120.0 - 260.0 * u), (x + 16.0, y - 40.0), (x - 16.0, y - 40.0)]
        ctx.set_source_rgba(0.96, 0.94, 0.88, 0.35 + 0.5 * u)
        ctx.new_path()
        K.poly_path(ctx, trail)
        ctx.fill()
        drop = [(x, y - 46.0), (x + 24.0, y - 6.0), (x + 20.0, y + 20.0),
                (x, y + 32.0), (x - 20.0, y + 20.0), (x - 24.0, y - 6.0)]
        K.fill_shape(ctx, drop, "paper_lt", seed=31, amp=2.5)
        K.glow(ctx, x, y, 110.0, "paper_lt", 0.25, additive=True)
    else:
        # ---- CHẠM ĐÁY: vệt bắn + 2 vòng gợn sóng mực trắng (giữ nguyên s19)
        v = lt - S35_HIT
        K.blob(ctx, 540, 1348, 16 * clamp(1 - v / 0.25), "paper_lt", seed=33, points=9, amp=2,
               alpha=clamp(1 - v / 0.3))
        for k in range(9):
            a = -math.pi / 2 + (k - 4) * 0.33 + 0.15
            sp = 160 + 90 * (k % 3)
            px = 540 + math.cos(a) * sp * v * 1.5
            py = 1348 + math.sin(a) * sp * v * 1.5 + 520 * v * v
            r = max(0.0, (9 - (k % 3) * 2.2) * (1 - v / 0.62))
            K.blob(ctx, px, py, r, "paper_lt", seed=40 + k, points=7, amp=1.0,
                   alpha=clamp((1 - v / 0.62) * 1.4) if r > 0.3 else 0)
        for i in range(2):
            u = clamp((v - i * 0.12) / 0.95)
            if 0 < u < 1:
                rx = 40 + 300 * ease_out(u)
                ry = rx * 0.24
                ctx.save()
                ctx.translate(540, 1352)
                ctx.scale(1, ry / rx)
                ctx.new_path()
                ctx.arc(0, 0, rx, 0, TAU)
                ctx.set_source_rgba(0.95, 0.92, 0.85, 0.85 * ((1 - u) ** 1.2) * (1 - seg(lt, 1.02, 1.22)))
                ctx.set_line_width(max(2.0, 12 * (1 - u)))
                ctx.stroke()
                ctx.restore()

    _s35_ripple_rings(ctx, lt)
    _s35_smile(ctx, lt, t)
    _s35_eye(ctx, lt, t)

    # tan hẳn vào bóng tối ở cuối S35
    fo = ease_io(seg(lt, 5.55, 5.98))
    if fo > 0.001:
        ctx.set_source_rgba(0.0, 0.0, 0.0, fo)
        ctx.paint()


# ================================================================ DISPATCH shot
SHOTS = [s01_inkbox_drop, s02_tendril_vortex, s03_tunnel_fall, s04_grass_landing,
         s05_groping_book, s06_book_mission, s07_voi_wet_cold, s08_rule_card,
         s09_festival_book, s10_pick_grass1, s11_pick_grass2, s12_twigs_reach,
         s13_tho_muc, s14_flint_pick, s15_craft_card, s16_ignite, s17_dusk3,
         s18_night_falls, s19_bong_doi_rises, s20_bong_muc_gather, s21_hand_burn,
         s22_chung_ko_dam_vao, s23_rule_probe, s24_tranh_ra, s25_torch_drains,
         s26_lua_oi_dung_tat, s27_trip_torch_drops, s28_darkness_bites,
         s29_flint_strike2, s30_relight_burst, s31_lan_nay, s32_till_dawn,
         s33_immediate_eat, s34_day2_card, s35_s19_end]

def shot_at(t):
    for i in range(len(SHOTS)):
        if BOUNDS[i] <= t < BOUNDS[i + 1] or (i == len(SHOTS) - 1 and t >= BOUNDS[i]):
            return i, t - BOUNDS[i], BOUNDS[i + 1] - BOUNDS[i]
    return 0, 0.0, 2.0


# ================================================================ HUD STATE (v3)
# Ngưỡng: Đói/Mất não/Bị ướt crit >= 72% (đỏ+!); Máu crit <= 35% NGUY HIỂM, yếu <= 60%.
EXPR_HUD = [
    (24.35, "worried"), (33.4, "hopeful"), (38.3, "determined"), (40.6, "excited"),
    (42.6, "happy"), (43.6, "neutral"), (44.9, "surprised"), (46.0, "deadpan"),
    (48.0, "happy"), (49.5, "determined"), (52.2, "excited"), (54.6, "hopeful"),
    (57.6, "happy"), (59.2, "determined"), (61.3, "excited"), (63.3, "happy"),
    (63.9, "worried"), (68.2, "scared"), (72.4, "scared"), (79.6, "scared"),
    (80.0, "surprised"), (85.5, "surprised"), (85.7, "worried"), (87.5, "hopeful"),
    (92.2, "determined"), (93.0, "worried"), (100.0, "worried"), (101.3, "scared"),
    (114.0, "scared"), (115.5, "determined"), (120.5, "happy"), (123.3, "determined"),
    (126.0, "hopeful"), (129.5, "happy"), (131.4, "tired"), (134.0, "tired"),
]

def prog_at(t):
    table = [(24.35, 0.56), (33.41, 0.68), (43.27, 0.80), (59.1, 0.86),
             (63.88, 0.90), (68.11, 0.96), (71.2, 1.0)]
    return pick(table, t)

def phase_at(t):
    if t < 64.4:
        return "day"
    if t < 71.0:
        return "dusk"
    return "night"

def mission_at(t):
    if t < 24.35 or t > 54.3:
        return None
    if t < 39.43:
        g = 0
    elif t < 41.57:
        g = 1
    else:
        g = 2
    if t < 43.85:
        tw = 0
    elif t < 44.45:
        tw = 1
    else:
        tw = 2
    fl = 0 if t < 52.1 else 1
    return {"items": [("Cỏ Khô", g, 2), ("Cành Khô", tw, 2), ("Đá Lửa", fl, 1)]}


# ---- 4 chỉ số kiểu DST: Đói · Mất não · Máu · Bị ướt
STAT_KEYS = [("Đói", "doi"), ("Mất não", "nao"), ("Máu", "mau"), ("Bị ướt", "uot")]
STAT_TABLE = [
    (24.35, (0.35, 0.14, 0.84)),
    (27.00, (0.50, 0.32, 0.72)),
    (29.62, (0.46, 0.34, 0.62)),
    (38.28, (0.46, 0.42, 0.60)),
    (54.53, (0.56, 0.50, 0.55)),
    (59.10, (0.62, 0.55, 0.50)),
    (63.88, (0.62, 0.58, 0.48)),
    (72.40, (0.66, 0.40, 0.46)),
    (76.25, (0.66, 0.52, 0.45)),
    (79.57, (0.66, 0.55, 0.44)),
    (86.73, (0.70, 0.53, 0.42)),
    (92.75, (0.70, 0.58, 0.40)),
    (100.18, (0.70, 0.61, 0.38)),
    (101.27, (0.70, 0.65, 0.36)),
    (106.32, (0.70, 0.65, 0.34)),
    (108.50, (0.70, 0.70, 0.32)),
    (110.50, (0.70, 0.80, 0.30)),
    (113.40, (0.70, 0.94, 0.28)),
    (118.26, (0.70, 0.86, 0.26)),
    (120.50, (0.70, 0.58, 0.24)),
    (124.66, (0.70, 0.52, 0.22)),
    (131.33, (0.70, 0.36, 0.20)),
    (132.00, (0.72, 0.36, 0.20)),
    (133.10, (0.79, 0.36, 0.19)),
    (134.50, (0.82, 0.36, 0.18)),
]
STAT_RATES = {"uot": 5.8, "doi": 0.78}
HP_T0, HP_T1, HP_DT = 24.35, 134.5, 0.01


def core_at(t):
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


def stat_over(t):
    d = {k: v for (_, v, k) in stats_at(t)}
    lim, mlim = HUD.STAT_LIMIT, HUD.MAU_LIMIT
    return {
        "doi": clamp((d["doi"] - lim) / (1.0 - lim)),
        "nao": clamp((d["nao"] - lim) / (1.0 - lim)),
        "uot": clamp((d["uot"] - lim) / (1.0 - lim)),
        "mau": clamp((mlim - d["mau"]) / mlim),
    }


def stat_effects(t):
    o = stat_over(t)
    return {"doi": o["doi"] > 0.0, "nao": o["nao"] > 0.0, "uot": o["uot"] > 0.0, "mau": o["mau"] > 0.0}


def mau_pulse(t):
    p = 0.0
    for th in BITE_TIMES:
        dt = t - th
        if 0.0 <= dt < 0.55:
            p = max(p, (1.0 - dt / 0.55) ** 1.6)
    if 24.35 <= t <= 28.6:
        d = {k: v for (_, v, k) in stats_at(t)}
        if d["uot"] >= HUD.STAT_LIMIT:
            p = max(p, 0.34 + 0.14 * math.sin(t * 11.0))
    return clamp(p)


def hp_delta_recent(t, span=0.35):
    return max(0.0, (hp_at(max(HP_T0, t - span)) - hp_at(t)) * 100.0)


# ================================================================ draw_hit_fx (v3)
# Lớp phủ toàn khung: viền đỏ loé mỗi nhịp Máu bị rút (Bóng Mực cắn) + sắc lạnh khi LẠNH (Bị ướt >= 72%) trong [24.35, 28.6).
def draw_hit_fx(ctx, t):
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
    if 24.35 <= t < 28.6:
        o = stat_over(t)["uot"]
        if o > 0.02:
            g = cairo.RadialGradient(540, 980, 560, 540, 960, 1280)
            g.add_color_stop_rgba(0.0, 0.16, 0.27, 0.38, 0.0)
            g.add_color_stop_rgba(0.6, 0.16, 0.27, 0.38, 0.10 * o)
            g.add_color_stop_rgba(1.0, 0.12, 0.22, 0.34, 0.42 * o)
            ctx.save(); ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill(); ctx.restore()


# ================================================================ draw_overlays (v3)
def _sub_chunk(text, t, t0, t1):
    """Chia phụ đề thành từng cụm 3–5 chữ khớp theo tỉ lệ thời gian [t0, t1]."""
    words = text.split()
    n = len(words)
    if n <= 5:
        return text, t0, t1
    k = max(2, math.ceil(n / 5.0))
    # Chia đều để mỗi cụm luôn nằm trong khoảng 3–5 chữ (tránh lẻ 1–2 chữ cuối)
    base, rem = divmod(n, k)
    chunks = []
    idx = 0
    for j in range(k):
        sz = base + (1 if j < rem else 0)
        chunks.append(" ".join(words[idx:idx + sz]))
        idx += sz
    weights = [max(1, len(c)) for c in chunks]
    tot_w = sum(weights)
    dur = max(0.05, t1 - t0)
    cur = t0
    for j, (c, w) in enumerate(zip(chunks, weights)):
        nxt = t1 if j == k - 1 else cur + dur * (w / tot_w)
        if cur <= t <= nxt:
            return c, cur, nxt
        cur = nxt
    return chunks[-1], t0, t1


def draw_overlays(ctx, t):
    # --- phụ đề (dòng "chữ nói" của kịch bản v3, chia từng cụm 3–5 chữ trong [t0,t1])
    for (t0, t1, text) in LINES:
        if t0 <= t <= t1:
            sub_txt, ct0, ct1 = _sub_chunk(text, t, t0, t1)
            a = clamp((t - ct0) / 0.08) * clamp((ct1 - t) / 0.08)
            if t < 2.2:
                HUD.draw_subtitle(ctx, sub_txt, alpha=a, y=1640, size=48)
            elif t > 43 and t < 47:
                HUD.draw_subtitle(ctx, sub_txt, alpha=a, y=1690, size=54, color="paper_lt", outline_col="ink")
            elif t > 138.9:
                # CTA cuối phim (S35): "Theo dõi để xem tập tiếp nhé"
                HUD.draw_subtitle(ctx, sub_txt, alpha=a, y=1686, size=52, color="paper_lt", outline_col="ink")
            else:
                HUD.draw_subtitle(ctx, sub_txt, alpha=a, y=1690, size=50)
    # --- HUD kể chuyện: top bar + bottom banner (bật 24.35 → 134.45)
    if 24.35 <= t <= 134.45:
        day = 1
        phase = phase_at(t)
        prog = prog_at(t)
        expr = pick(EXPR_HUD, t)
        slide_top = 1 - ease_out(seg(t, 24.35, 24.95))
        slide_bot = 1 - ease_out(seg(t, 24.5, 25.1))
        alpha = 1.0
        if t > 134.0:
            slide_top = ease_io(seg(t, 134.0, 134.45))
            slide_bot = ease_io(seg(t, 134.0, 134.45))
        if t > 134.45:
            alpha = 0.0
        HUD.draw_top_bar(ctx, RIG, day=day, phase=phase, prog=prog, expr=expr, t=t, alpha=alpha, slide=slide_top,
                         mission=mission_at(t), stats=stats_at(t), mau_pulse=mau_pulse(t))
        HUD.draw_bottom_banner(ctx, title="LỄ HỘI ĐÈN MỰC", sub="CÒN 6 NGÀY", t=t, alpha=alpha, slide=slide_bot)
    # --- thẻ NGÀY 2 (S34, trước khi HUD thoát)
    if 134.22 <= t <= 137.20:
        ca = ease_out(seg(t, 134.22, 134.90)) * (1.0 - ease_io(seg(t, 136.84, 137.18)))
        sc = 0.90 + 0.10 * ease_out(seg(t, 134.22, 135.15))
        HUD.draw_next_card(ctx, alpha=ca, day=2, title="MIẾNG ĂN ĐẦU TIÊN", scale=sc, cy=520)
    # --- thanh độ bền đuốc (S25: 62% → 31% tại abs 94.45–97.25; S27: 31% → 0% tại abs 101.5–104.7)
    if 94.45 <= t <= 97.25:
        fr = 0.62 - 0.31 * ease_io(seg(t, 94.45, 97.25))
        HUD.draw_durbar(ctx, 540, 1350, frac=fr, alpha=0.9, label="Bó Đuốc")
    if 101.5 <= t <= 104.7:
        fr = 0.31 - 0.31 * ease_io(seg(t, 101.5, 104.7))
        HUD.draw_durbar(ctx, 540, 1350, frac=fr, alpha=0.9, label="Bó Đuốc")
    # --- toast "Bó Đuốc" (S15)
    if 56.0 <= t <= 58.0:
        ta = seg(t, 56.0, 56.3) * (1 - seg(t, 57.4, 58.0))
        HUD.draw_toast(ctx, "Bó Đuốc", alpha=ta, y=336, slide=ease_out(seg(t, 56.0, 56.3)), icon="flame", t=t)


# ================================================================ render (v3)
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
        if 24.35 <= t < 64.4:
            vignette(ctx, 0.14, col=(0.20, 0.14, 0.08))
        draw_overlays(ctx, t)


def render_frame_png(path, t):
    surf, ctx = K.new_frame("paper")
    render(ctx, t)
    K.save_png(surf, path)

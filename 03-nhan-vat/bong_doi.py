# -*- coding: utf-8 -*-
"""BÓNG ĐÓI — sinh vật mực của Xứ Mực. Cao gầy, mắt trắng, tay dài như nét bút lông.
Rig xương: root → thân (spine cong) → đầu ; 2 tay IK 2 khớp với ngón cọ vẽ.
Pose: x, y, s, facing, rise (0..1 trồi lên), sway, lean, head_tilt, arm_near, arm_far,
      mouth (0..1), eye (độ mở mắt), dissolve (0..1 tan thành giọt mực), t (thời gian cho ngón tay run).
"""
import math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07-render"))
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, blob, splatter
from voi import ik2, rot, rot_pt, lerp, lerp2

TAU = math.tau
INK = (0.075, 0.065, 0.06)
INK2 = (0.16, 0.135, 0.12)

DEFAULT = dict(
    x=540.0, y=960.0, s=3.4, facing=1, rise=1.0, sway=0.0, lean=0.05, head_tilt=0.0,
    arm_near=(38.0, -34.0), arm_far=(30.0, -46.0), mouth=0.0, eye=1.0, dissolve=0.0,
    t=0.0, glow=1.0, seed=500,
)

class BongDoi:
    def __init__(self, seed=500):
        self.seed = seed

    def draw(self, ctx, p, t=0.0):
        P = dict(DEFAULT); P.update(p or {})
        S = P["seed"] + self.seed
        s = P["s"]; fac = P["facing"]
        tt = P["t"] if P["t"] else t
        dis = max(0.0, min(1.0, P["dissolve"]))
        alpha = 1.0 - dis
        if alpha <= 0.01:
            return {}
        ctx.save()
        ctx.translate(P["x"], P["y"])
        ctx.scale(fac * s, s)
        ctx.set_line_cap(1); ctx.set_line_join(1)
        # rise: emerge from below
        rise = max(0.0, min(1.0, P["rise"]))
        yoff = (1.0 - rise) * 95.0
        ctx.translate(0, yoff)
        if alpha < 0.999:
            ctx.push_group()

        sway = P["sway"]
        lean = P["lean"]
        # ---------------- skeleton
        base = (0.0, -4.0)
        hip = (sway * 2.0 + 0.0, -14.0)
        spine1 = (hip[0] - 4.5 + sway * 3.0, -42.0)       # waist
        chest = (spine1[0] - 1.5 + lean * 6.0, -66.0)     # chest
        neck = (chest[0] + 4.5 + lean * 14.0, -80.0)
        head_tilt = P["head_tilt"] + lean * 0.4
        hc = (neck[0] + rot(7.0, -7.0, head_tilt)[0], neck[1] + rot(7.0, -7.0, head_tilt)[1])
        sh_f = (chest[0] - 7.5, chest[1] + 1.0)
        sh_n = (chest[0] + 5.5, chest[1] + 1.5)
        # arms IK (targets relative to ground-root, convert to shoulder-local)
        tgt_n = (P["arm_near"][0], P["arm_near"][1] + yoff * 0)  # targets in root space (already includes y offset visually via translate)
        elb_f, hand_f = ik2(sh_f, (P["arm_far"][0], P["arm_far"][1]), 30.0, 29.0, bend=-1)
        elb_n, hand_n = ik2(sh_n, (P["arm_near"][0], P["arm_near"][1]), 31.0, 30.0, bend=1)

        # ---------------- base ink pool + tendrils
        pool_r = 22 + 6 * math.sin(tt * 1.7 + S)
        blob(ctx, 0, 1.0, pool_r, INK, seed=S + 1, points=11, amp=2.2, sx=1.35, sy=0.22, alpha=0.95)
        for i in range(5):
            a = (i - 2) * 0.5 + 0.2 * math.sin(tt * 1.3 + i * 2.1 + S)
            L = 26 + 10 * K.h01(S, i, "tl") + 4 * math.sin(tt * 2.2 + i)
            x1, y1 = math.cos(a) * L, 2 + math.sin(a) * 4
            mx, my = x1 * 0.5 + 6 * math.sin(tt * 1.8 + i * 1.3), 5 + 2 * math.sin(tt * 2 + i)
            brush(ctx, [(0, 0), (mx, my), (x1, y1)], 5.5 - i * 0.5, INK, seed=S + 10 + i, amp=1.2,
                  taper_start=1.0, taper_end=0.15, pass2=False, spacing=3.0)

        # ---------------- far arm (behind)
        self._arm(ctx, sh_f, elb_f, hand_f, S + 40, tt, far=True)
        # ---------------- tail/tatters connecting base to hip
        for i in range(4):
            x0 = -8 + i * 5.2
            tx = x0 + sway * 5 + 3 * math.sin(tt * 2.0 + i * 1.4)
            top = lerp2(hip, spine1, 0.35 + 0.1 * i)
            brush(ctx, [(x0, 2), (x0 * 0.7 + sway * 2, top[1] * 0.5), (top[0] + (i - 1.5) * 3.2, top[1])], 6.5 - abs(i - 1.5) * 1.4, INK,
                  seed=S + 20 + i, amp=1.0, taper_start=0.55, taper_end=1.0, pass2=False, spacing=3.2)

        # ---------------- torso (curved brush-stroke body)
        spine = [base, hip, spine1, chest, neck]
        widths = [15.0, 19.0, 13.5, 21.0, 13.0]
        self._ribbon(ctx, spine, widths, S + 30, tt, sway)
        # rib/dry-brush highlights
        for i in range(4):
            a = lerp2(hip, chest, 0.12 + i * 0.22)
            b = lerp2(spine1, neck, 0.25 + i * 0.2)
            brush(ctx, [(a[0] + 3.5 - i * 0.5, a[1]), (b[0] + 1.5, b[1])], 1.1, INK2, seed=S + 35 + i, amp=0.8, taper_start=0.3, taper_end=0.3, pass2=False, spacing=4.0)
        # back bristles (crest along spine)
        for i in range(6):
            u = 0.18 + i * 0.14
            pt = _along(spine, u)
            ang = -2.3 + 0.16 * i + 0.12 * math.sin(tt * 2.4 + i)
            L = 16 + 7 * K.h01(S, i, "bl") + 2 * math.sin(tt * 3.1 + i)
            tip = (pt[0] + math.cos(ang) * L, pt[1] + math.sin(ang) * L)
            brush(ctx, [(pt[0], pt[1]), tip], 5.0 - i * 0.45, INK, seed=S + 50 + i, amp=1.0, taper_start=1.0, taper_end=0.05, pass2=False, spacing=3.0)

        # ---------------- head
        self._head(ctx, hc, neck, head_tilt, P, S, tt, alpha)

        # ---------------- near arm (front)
        self._arm(ctx, sh_n, elb_n, hand_n, S + 70, tt, far=False)

        # ---------------- dissolve droplets
        if dis > 0.01:
            n = int(26 * dis) + 6
            for i in range(n):
                ax = K.h01(S, i, "dx") * 80 - 22
                ay = -K.h01(S, i, "dy") * 108 + 6 - dis * 20
                rr = 1.2 + K.h01(S, i, "dr") * 3.6
                wob = math.sin(tt * 3.0 + i * 1.7) * 3
                blob(ctx, ax + wob, ay, rr, INK, seed=S + 90 + i, points=7, amp=rr * 0.25)
            splatter(ctx, 8, -60, 46, INK, seed=S + 95, n=int(8 + 8 * dis), alpha=0.95)

        if alpha < 0.999:
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(alpha)
        ctx.restore()
        return dict(head=ctx.user_to_device(hc[0], hc[1]), hand_near=ctx.user_to_device(*hand_n), hand_far=ctx.user_to_device(*hand_f))

    def _ribbon(self, ctx, spine, widths, seed, tt, sway):
        # resample spine smoothly to build variable-width silhouette
        pts = []
        for i in range(4):
            a, b = spine[i], spine[i + 1]
            c = (a[0] + (b[0] - a[0]) * 0.5 + math.sin(tt * 1.6 + i) * 0.8, a[1] + (b[1] - a[1]) * 0.5)
            for k in range(6):
                t = k / 6
                p = ((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1])
                pts.append((p, widths[i] * (1 - t) + widths[i + 1] * t))
        pts.append((spine[-1], widths[-1]))
        left, right = [], []
        n = len(pts)
        for i, (p, w) in enumerate(pts):
            a = pts[max(0, i - 1)][0]; b = pts[min(n - 1, i + 1)][0]
            dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L, dx / L
            jag_l = 1.0 + 0.10 * math.sin(i * 2.3 + tt * 2.0)
            jag_r = 1.0 + 0.10 * math.sin(i * 1.9 + 1.3 + tt * 2.0)
            left.append((p[0] + nx * w * 0.5 * jag_l, p[1] + ny * w * 0.5 * jag_l))
            right.append((p[0] - nx * w * 0.5 * jag_r, p[1] - ny * w * 0.5 * jag_r))
        poly = left + right[::-1]
        fill_shape(ctx, poly, INK, seed=seed, amp=0.9, spacing=4.0, smooth=True)

    def _arm(self, ctx, sh, elb, hand, seed, tt, far=False):
        # upper arm: thick tapering stroke with tatters
        brush(ctx, [sh, elb], 8.2, INK, seed=seed, amp=0.8, taper_start=1.1, taper_end=0.75, pass2=False, spacing=3.2)
        # forearm tapers toward wrist
        brush(ctx, [elb, hand], 5.6, INK, seed=seed + 1, amp=0.8, taper_start=0.95, taper_end=0.55, pass2=False, spacing=3.2)
        # tatters hanging from arm
        for i in range(3):
            u = 0.25 + i * 0.25
            pt = lerp2(elb, hand, u)
            L = 6 + 4 * K.h01(seed, i, "tf") + 1.5 * math.sin(tt * 3 + i)
            tip = (pt[0] - 1.0, pt[1] + L)
            brush(ctx, [pt, tip], 3.2, INK, seed=seed + 3 + i, amp=0.5, taper_start=1.0, taper_end=0.1, pass2=False, spacing=2.4)
        # hand: 3 long brush-bristle fingers
        d = (hand[0] - elb[0], hand[1] - elb[1]); L = math.hypot(*d) or 1
        base_ang = math.atan2(d[1], d[0])
        for i in range(3):
            ang = base_ang + (i - 1) * 0.50 + 0.16 * math.sin(tt * 4.2 + i * 1.9 + seed)
            curl = 0.35 * math.sin(tt * 3.3 + i * 2.2 + seed * 0.1)
            Lf = 14.5 - abs(i - 1) * 2.2
            p1 = (hand[0] + math.cos(ang) * Lf * 0.55, hand[1] + math.sin(ang) * Lf * 0.55)
            p2 = (p1[0] + math.cos(ang + curl) * Lf * 0.6, p1[1] + math.sin(ang + curl) * Lf * 0.6)
            brush(ctx, [hand, p1, p2], 3.6, INK, seed=seed + 10 + i, amp=0.5, taper_start=1.0, taper_end=0.04, pass2=False, spacing=2.2)
        blob(ctx, hand[0], hand[1], 3.4, INK, seed=seed + 15, points=8, amp=0.4)

    def _head(self, ctx, hc, neck, ang, P, S, tt, alpha):
        ctx.save()
        ctx.translate(hc[0], hc[1])
        ctx.rotate(ang)
        # skull blob (elongated forward like a wolf/brush tip)
        skull = [(-11.5, 1.5), (-10.5, -6.0), (-4.5, -10.5), (3.5, -10.8), (10.5, -7.2), (15.2, -1.0), (14.4, 4.6), (8.5, 8.2), (1.5, 9.6), (-5.5, 8.0), (-10.0, 5.4)]
        shape(ctx, skull, INK, INK, 1.0, seed=S + 101, amp=0.6)
        # crest spikes on top of head
        for i in range(4):
            bx = -8.5 + i * 4.4
            ang2 = -1.95 + i * 0.22 + 0.1 * math.sin(tt * 2.6 + i)
            L = 11 + 4 * K.h01(S, i, "hc") + 1.5 * math.sin(tt * 3.4 + i * 1.1)
            tip = (bx + math.cos(ang2) * L, -9.5 + math.sin(ang2) * L)
            brush(ctx, [(bx, -8.5), tip], 3.8, INK, seed=S + 105 + i, amp=0.6, taper_start=1.0, taper_end=0.05, pass2=False, spacing=2.4)
        # jaw (lower jaw drops with mouth)
        m = max(0.0, min(1.0, P["mouth"]))
        if m > 0.03:
            jaw_ang = 0.55 * m
            ctx.save()
            ctx.translate(6.0, 6.2)
            ctx.rotate(jaw_ang)
            jaw = [(-8.0, -1.8), (10.5, -3.4), (12.5, 1.2), (7.8, 5.2), (-1.5, 5.8), (-7.5, 2.6)]
            shape(ctx, jaw, INK, INK, 1.0, seed=S + 112, amp=0.45)
            # lower teeth (jagged paper-white)
            teeth = []
            for k in range(5):
                x = -2.2 + k * 2.5
                teeth += [(x, -1.6), (x + 1.25, -4.4 - (0.9 if k % 2 == 0 else 0.2)), (x + 2.5, -1.6)]
            shape(ctx, teeth, "paper_lt", INK, 0.5, seed=S + 113, amp=0.2, smooth=False)
            ctx.restore()
            # upper teeth along snout
            uteeth = []
            for k in range(5):
                x = 1.2 + k * 2.3
                uteeth += [(x, 4.4), (x + 1.1, 7.2 + (0.8 if k % 2 else 0.2)), (x + 2.3, 4.6)]
            shape(ctx, uteeth, "paper_lt", INK, 0.5, seed=S + 114, amp=0.2, smooth=False)
            # mouth cavity (dark red glow inside)
            cav = [(0.5, 4.2), (12.4, 3.6), (11.5, 6.2), (4.0, 6.6)]
            shape(ctx, cav, "red_dk", None, 0, seed=S + 115, amp=0.3)
        else:
            # closed mouth: jagged ink seam
            brush(ctx, [(1.0, 5.2), (5.0, 6.0), (9.0, 5.2), (13.0, 4.0)], 1.3, INK, seed=S + 116, amp=0.5, pass2=False, spacing=2.4)
            brush(ctx, [(3.5, 6.0), (4.4, 8.2), (5.4, 6.2)], 0.9, INK, seed=S + 117, amp=0.2, taper_start=0.9, taper_end=0.1, pass2=False, spacing=1.8)
        # ---------------- eyes: glowing white ovals with slit pupils
        eo = max(0.0, min(1.2, P["eye"]))
        for i, (ex, ey, rx, ry) in enumerate([(1.6, -2.2, 4.2, 4.9), (9.6, -2.6, 3.9, 4.6)]):
            ctx.save()
            ctx.translate(ex, ey)
            ctx.rotate(0.10 if i == 0 else 0.02)
            ry2 = ry * eo
            if ry2 < 0.5:
                brush(ctx, [(-rx, 0.2), (rx, 0.1)], 1.0, "paper_lt", seed=S + 120 + i, amp=0.3, pass2=False, spacing=2.0)
            else:
                # soft white glow halo
                K.glow(ctx, 0, 0, rx * 2.4, "paper_lt", 0.34 * P.get("glow", 1.0), additive=False)
                ctx.save(); ctx.scale(rx, ry2)
                ctx.new_path(); ctx.arc(0, 0, 1.0, 0, TAU)
                ctx.restore()
                ctx.set_source_rgba(*K.col("paper_lt"))
                ctx.fill()
                # slit pupil
                ctx.save(); ctx.scale(rx, ry2)
                ctx.new_path(); ctx.arc(0, 0, 0.42, 0, TAU)
                ctx.restore()
                ctx.set_source_rgba(*K.col(INK))
                ctx.fill()
                # tiny glint
                blob(ctx, -rx * 0.34, -ry2 * 0.36, rx * 0.20, "white", seed=S + 124 + i, points=6, amp=0.02)
            ctx.restore()
        ctx.restore()


def _along(spine, u):
    # u in 0..1 along polyline
    segs = [math.hypot(spine[i + 1][0] - spine[i][0], spine[i + 1][1] - spine[i][1]) for i in range(len(spine) - 1)]
    total = sum(segs); d = u * total
    for i, L in enumerate(segs):
        if d <= L:
            t = d / (L or 1)
            return lerp2(spine[i], spine[i + 1], t)
        d -= L
    return spine[-1]


if __name__ == "__main__":
    out = os.path.dirname(os.path.abspath(__file__))
    rig = BongDoi()
    surf, ctx = K.new_frame("paper_sh")
    # darker backdrop to show white eyes
    ctx.set_source_rgba(0.82, 0.74, 0.60, 1.0); ctx.paint()
    K.draw_text(ctx, "BÓNG ĐÓI", 540, 40, K.FONT_GOTH, 130, "ink", "ct", wght=800)
    K.draw_text(ctx, "sinh vật mực — rig xương + IK tay bút lông", 540, 185, K.FONT_HAND2, 36, "ink_fade", "ct")
    rig.draw(ctx, dict(x=250, y=760, s=3.0, mouth=0.0, arm_near=(30, -40), arm_far=(24, -70)), t=0.4)
    rig.draw(ctx, dict(x=620, y=760, s=3.0, mouth=0.85, lean=0.12, arm_near=(52, -62), arm_far=(40, -20), eye=1.15), t=1.2)
    rig.draw(ctx, dict(x=930, y=760, s=3.0, mouth=0.15, eye=0.75, head_tilt=0.2, arm_near=(18, -82), arm_far=(42, -44), lean=-0.06), t=2.1)
    K.draw_text(ctx, "thường", 250, 790, K.FONT_HAND2, 32, "ink_fade", "ct")
    K.draw_text(ctx, "gào / vồ", 620, 790, K.FONT_HAND2, 32, "ink_fade", "ct")
    K.draw_text(ctx, "nhìn nghiêng", 930, 790, K.FONT_HAND2, 32, "ink_fade", "ct")
    # rise stages
    for i, r in enumerate([0.15, 0.4, 0.7, 1.0]):
        rig.draw(ctx, dict(x=170 + i * 245, y=1400, s=2.6, rise=r, mouth=0.3 if r > 0.5 else 0.0), t=0.6)
    K.draw_text(ctx, "rise: trồi lên từ mực (0.15 → 0.4 → 0.7 → 1.0)", 540, 1430, K.FONT_HAND2, 32, "ink_fade", "ct")
    # dissolve stages
    for i, d in enumerate([0.2, 0.5, 0.8, 1.0]):
        rig.draw(ctx, dict(x=170 + i * 245, y=1830, s=2.0, dissolve=d, mouth=0.7, lean=0.2), t=1.0)
    K.apply_paper(ctx, 0.85)
    K.save_png(surf, os.path.join(out, "bong_doi_sheet.png"))
    print("ok")

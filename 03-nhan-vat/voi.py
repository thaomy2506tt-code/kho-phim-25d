# -*- coding: utf-8 -*-
"""VỐI — nhân vật chính Xứ Mực. Rig 2.5D skeleton vẽ hoàn toàn bằng code (pycairo).
Đơn vị nội bộ: cao ~100 unit (chân chạm đất y=0, đỉnh đầu ~-95, tóc ~-101).
Hướng nhìn: 3/4 sang phải (+x). facing=-1 lật gương; chữ "Vối" trên tay áo tự bù gương.
Bones: root → pelvis → torso(lean) → neck/head(tilt) ; 2 tay IK 2 khớp ; 2 chân IK 2 khớp.
"""
import math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07-render"))
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, hatch, blob, PAL

TAU = math.tau

def rot(x, y, a):
    c, s = math.cos(a), math.sin(a)
    return (x * c - y * s, x * s + y * c)

def rot_pt(p, a, o=(0, 0)):
    r = rot(p[0] - o[0], p[1] - o[1], a)
    return (o[0] + r[0], o[1] + r[1])

def lerp(a, b, t):
    return a + (b - a) * t

def lerp2(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

def ik2(a, b, l1, l2, bend=1):
    dx, dy = b[0] - a[0], b[1] - a[1]
    raw = math.hypot(dx, dy) or 1e-5
    d = max(abs(l1 - l2) + 1e-3, min(raw, l1 + l2 - 1e-3))
    base = math.atan2(dy, dx)
    cosa = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    a1 = math.acos(max(-1.0, min(1.0, cosa)))
    ang = base + bend * a1
    joint = (a[0] + math.cos(ang) * l1, a[1] + math.sin(ang) * l1)
    end = (a[0] + dx / raw * d, a[1] + dy / raw * d) if raw > d else (b[0], b[1])
    return joint, end

# ------------------------------------------------------------------ expressions
EXPR = {
    #          eyes: (style, sx, sy)  brow: (tilt_in, y, curve)  mouth: (style, w, h)  extras
    "neutral":   dict(eyes=("round", 1.0, 1.0), brow=(0.05, 0.0), mouth=("flat", 0.75, 0.0)),
    "deadpan":   dict(eyes=("half", 1.0, 0.85), brow=(0.0, 0.6), mouth=("flat", 0.8, 0.0)),
    "happy":     dict(eyes=("happy", 1.0, 1.0), brow=(-0.18, -0.5), mouth=("smile", 1.05, 0.9), blush=0.5),
    "excited":   dict(eyes=("wide", 1.08, 1.08), brow=(-0.25, -1.0), mouth=("open_smile", 1.0, 1.1), blush=0.6),
    "smug":      dict(eyes=("half", 1.0, 0.8), brow=(0.22, -0.3), mouth=("smirk", 1.0, 0.6)),
    "surprised": dict(eyes=("wide", 1.16, 1.2), brow=(-0.25, -1.3), mouth=("o", 0.55, 0.8)),
    "scared":    dict(eyes=("scared", 1.18, 1.22), brow=(-0.5, -0.7), mouth=("wavy", 1.0, 0.5), sweat=0.8, pale=0.45),
    "worried":   dict(eyes=("round", 1.04, 1.04), brow=(-0.42, -0.3), mouth=("frown", 0.85, 0.5), sweat=0.35),
    "determined": dict(eyes=("round", 1.02, 0.94), brow=(0.42, 0.5), mouth=("grit", 0.85, 0.0), blush=0.15),
    "hopeful":   dict(eyes=("round", 1.05, 1.0), brow=(0.18, 0.0), mouth=("smirk", 0.95, 0.55), shimmer=True),
    "tired":     dict(eyes=("half", 1.0, 0.7), brow=(-0.12, 0.4), mouth=("flat", 0.7, 0.0)),
    "closed":    dict(eyes=("closed", 1.0, 1.0), brow=(-0.1, 0.2), mouth=("flat", 0.7, 0.0)),
}

DEFAULT_POSE = dict(
    x=540.0, y=960.0, s=3.6, facing=1,
    bob=0.0, lean=0.04, head_tilt=0.0, crouch=0.0, sw=1.0, sh=1.0,
    foot_near=(2.4, 0.0), foot_far=(-2.4, 0.0),
    hand_near=(5.0, -36.5), hand_far=(-3.6, -37.0),
    hand_near_bend=1, hand_far_bend=1,
    cloak=0.0, blink=0.0, gaze=(0.35, 0.0), hair=0.0, mouth_open=None, seed=0,
)

def pose(**kw):
    p = dict(DEFAULT_POSE)
    p.update(kw)
    return p

class Voi:
    HIP_Y = -35.0
    # Tổng đùi + cẳng chân phải >= khoảng cách hip→ground (~35) để bàn chân
    # chạm đất thật; nếu ngắn hơn, IK kẹt giữa chừng và boot bị xoay ngược lên.
    THIGH = 18.5
    SHIN = 18.0
    UARM = 11.6
    FARM = 11.2
    SPINE = 27.0

    def __init__(self, seed=100):
        self.seed = seed

    # ------------------------------------------------------------ main draw
    def draw(self, ctx, p, expr="neutral", item=None, t=0.0):
        P = dict(DEFAULT_POSE); P.update(p or {})
        E = dict(EXPR.get(expr, EXPR["neutral"]))
        s = P["s"]; fac = P["facing"]
        S = self.seed

        ctx.save()
        ctx.translate(P["x"], P["y"])
        # squash & stretch around ground
        ctx.scale(fac * s * P["sw"], s * P["sh"])
        ctx.set_line_cap(1); ctx.set_line_join(1)

        # ---- skeleton solve in unit space
        pel = (0.0, self.HIP_Y + P["bob"] + P["crouch"])
        lean = P["lean"]
        spine_v = rot(0.0, -self.SPINE, lean)
        neck = (pel[0] + spine_v[0], pel[1] + spine_v[1])
        chest = lerp2(pel, neck, 0.72)
        sh_n = (pel[0] + rot(3.3, -23.5, lean)[0], pel[1] + rot(3.3, -23.5, lean)[1])
        sh_f = (pel[0] + rot(-3.4, -23.0, lean)[0], pel[1] + rot(-3.4, -23.0, lean)[1])
        head_ang = P["head_tilt"] + lean * 0.35
        hc = (neck[0] + rot(1.5, -11.6, head_ang)[0], neck[1] + rot(1.5, -11.6, head_ang)[1])

        hip_n = (pel[0] + 1.9, pel[1] + 0.8)
        hip_f = (pel[0] - 1.6, pel[1] + 0.6)
        knee_n, ank_n = ik2(hip_n, P["foot_near"], self.THIGH, self.SHIN, bend=-1)
        knee_f, ank_f = ik2(hip_f, P["foot_far"], self.THIGH, self.SHIN, bend=-1)
        elb_n, hand_n = ik2(sh_n, P["hand_near"], self.UARM, self.FARM, bend=P["hand_near_bend"])
        elb_f, hand_f = ik2(sh_f, P["hand_far"], self.UARM, self.FARM, bend=P["hand_far_bend"])

        # ground shadow (soft ink ellipse)
        ctx.save()
        ctx.new_path(); ctx.save(); ctx.translate(0, 0.2); ctx.scale(1, 0.22)
        ctx.arc(0, 0, 11.5, 0, TAU); ctx.restore()
        ctx.set_source_rgba(0.09, 0.08, 0.07, 0.20); ctx.fill(); ctx.restore()

        # ---- draw order
        self._cloak_back(ctx, pel, neck, lean, P, S)
        self._arm(ctx, sh_f, elb_f, hand_f, far=True, P=P, S=S)
        self._leg(ctx, hip_f, knee_f, ank_f, far=True, S=S)
        self._leg(ctx, hip_n, knee_n, ank_n, far=False, S=S)
        self._torso(ctx, pel, chest, neck, sh_n, sh_f, lean, P, S)
        self._head(ctx, hc, head_ang, E, P, S, t)
        # near arm + item
        self._arm(ctx, sh_n, elb_n, hand_n, far=False, P=P, S=S)
        anchors = {}
        if item == "torch" or item == "torch_unlit":
            tip_local = self._torch(ctx, hand_n, elb_n, lit=(item == "torch"), P=P, S=S)
            ctx.save(); ctx.translate(tip_local[0], tip_local[1])
            ctx.restore()
        self._hand(ctx, hand_n, elb_n, S=S, far=False, grip=bool(item))
        # world anchors (with current transform)
        def W(pt):
            return ctx.user_to_device(pt[0], pt[1])
        anchors["hand_near"] = W(hand_n)
        anchors["hand_far"] = W(hand_f)
        anchors["head"] = W(hc)
        anchors["chest"] = W(chest)
        anchors["ground"] = W((0, 0))
        anchors["facing"] = fac
        anchors["s"] = s
        if item in ("torch", "torch_unlit"):
            anchors["torch_tip"] = W((hand_n[0] + 1.8, hand_n[1] - 15.5))
        ctx.restore()
        return anchors

    # ------------------------------------------------------------ pieces
    def _limb(self, ctx, a, b, w, fill, seed, outline_w=1.0, taper=0.86):
        # inked capsule: dark stroke then colored inner stroke
        brush(ctx, [a, b], w + outline_w * 2.0, "ink", seed=seed, amp=0.35, taper_start=taper, taper_end=taper, pass2=False, spacing=2.4)
        brush(ctx, [a, b], w, fill, seed=seed, amp=0.25, taper_start=taper, taper_end=taper, pass2=False, spacing=2.4)

    def _leg(self, ctx, hip, knee, ank, far, S):
        seed = S + (40 if far else 50)
        trouser = K.mix("umber_dk", "ink", 0.45) if not far else K.mix("umber_dk", "ink", 0.7)
        wrap_c = "umber_lt" if not far else "umber"
        boot_c = "ink" if not far else K.mix("ink", "umber_dk", 0.35)
        # thigh (trousers)
        self._limb(ctx, hip, knee, 5.4, trouser, seed, outline_w=0.9, taper=0.9)
        # shin (bandage wrap) slightly thinner
        shin_c = "cream" if not far else "paper_dk"
        self._limb(ctx, knee, ank, 4.1, shin_c, seed + 1, outline_w=0.85, taper=0.8)
        # bandage lines
        for i in range(3):
            tt = 0.25 + i * 0.22
            m = lerp2(knee, ank, tt)
            d = (ank[0] - knee[0], ank[1] - knee[1])
            L = math.hypot(*d) or 1
            nx, ny = -d[1] / L, d[0] / L
            p1 = (m[0] + nx * 1.7 + d[0] / L * 0.8, m[1] + ny * 1.7 + d[1] / L * 0.8)
            p2 = (m[0] - nx * 1.7 - d[0] / L * 0.8, m[1] - ny * 1.7 - d[1] / L * 0.8)
            brush(ctx, [p1, p2], 0.72, "ink_fade", seed=seed + 10 + i, amp=0.2, taper_start=0.5, taper_end=0.5, pass2=False, spacing=2)
        # boot
        ax, ay = ank
        # Bàn chân nhấc khỏi đất chỉ chúc mũi nhẹ xuống (tối đa ~21°),
        # tuyệt đối không xoay ngược mũi chân lên dọc cẳng chân.
        lift = max(0.0, -ank[1])
        tilt = 0.09 * min(lift, 4.0)
        ctx.save()
        ctx.translate(ax, ay)
        ctx.rotate(tilt)
        pts = [(-3.6, -2.8), (0.5, -3.6), (3.0, -2.0), (7.2, -1.3), (7.8, 0.2), (6.5, 0.9), (-3.4, 0.9), (-4.4, -0.6)]
        pts = [(x + 0.6, y - 0.2) for x, y in pts]
        shape(ctx, pts, boot_c, "ink", 0.9, seed=seed + 20, amp=0.35)
        # sole highlight
        brush(ctx, [(-3.0, 0.2), (5.6, 0.2)], 0.6, "umber_lt" if not far else "umber", seed=seed + 21, amp=0.15, taper_start=0.3, taper_end=0.3, pass2=False, spacing=2)
        ctx.restore()

    def _arm(self, ctx, sh, elb, hand, far, P, S):
        seed = S + (60 if far else 70)
        poncho = "umber" if not far else K.mix("umber", "umber_dk", 0.55)
        poncho_lt = K.mix(poncho, "cream", 0.12) if not far else poncho
        # wide poncho sleeve: shoulder -> elbow (flared, ragged)
        d = (elb[0] - sh[0], elb[1] - sh[1]); L = math.hypot(*d) or 1
        ux, uy = d[0] / L, d[1] / L
        nx, ny = -uy, ux
        if ny < 0: nx, ny = -nx, -ny  # normal pointing "down"
        w0, w1 = 4.8, 6.4
        pts = [
            (sh[0] - nx * w0 + ux * 1.5, sh[1] - ny * w0 + uy * 1.5),
            (sh[0] + nx * w0 + ux * 1.5, sh[1] + ny * w0 + uy * 1.5),
            (elb[0] + nx * (w1 * 0.55), elb[1] + ny * (w1 * 0.55)),
            (elb[0] + nx * w1 + ux * 1.2, elb[1] + ny * w1 + uy * 1.2),
            (elb[0] + nx * (w1 * 0.35) + ux * 2.2, elb[1] + ny * (w1 * 0.35) + uy * 2.2),
            (elb[0] - nx * (w1 * 0.55) + ux * 1.4, elb[1] - ny * (w1 * 0.55) + uy * 1.4),
            (elb[0] - nx * w1 + ux * 0.4, elb[1] - ny * w1 + uy * 0.4),
            (elb[0] - nx * (w1 * 0.7) - ux * 0.5, elb[1] - ny * (w1 * 0.7) - uy * 0.5),
            (sh[0] - nx * w0 - ux * 0.8, sh[1] - ny * w0 - uy * 0.8),
        ]
        shape(ctx, pts, poncho, "ink", 1.0, seed=seed, amp=0.45)
        # sleeve fold lines
        m1 = lerp2(sh, elb, 0.55)
        brush(ctx, [(m1[0] - nx * 2.2, m1[1] - ny * 2.2), (m1[0] + nx * 1.4 + ux * 1.2, m1[1] + ny * 1.4 + uy * 1.2)], 0.75, "umber_dk", seed=seed + 3, amp=0.25, pass2=False, spacing=2)
        # forearm (cream undersleeve / wrapped)
        fore_c = "cream" if not far else "paper_dk"
        self._limb(ctx, elb, hand, 2.9, fore_c, seed + 5, outline_w=0.85, taper=0.82)
        if not far:
            # "VỐI" tag patch on forearm
            self._tag(ctx, elb, hand, P.get("facing", 1))
        else:
            pass
        # hand drawn separately after item

    def _tag(self, ctx, elb, hand, facing):
        d = (hand[0] - elb[0], hand[1] - elb[1]); L = math.hypot(*d) or 1
        ang = math.atan2(d[1], d[0])
        m = lerp2(elb, hand, 0.42)
        ctx.save()
        ctx.translate(m[0], m[1])
        ctx.rotate(ang)
        # patch band (unmirror text later)
        pts = [(-3.6, -2.1), (3.6, -2.1), (3.9, 2.1), (-3.9, 2.1)]
        shape(ctx, pts, "paper_lt", "ink", 0.6, seed=333, amp=0.25)
        # text: undo mirror so it reads correctly regardless of facing
        ctx.scale(facing, 1.0)
        K.draw_text(ctx, "Vối", 0, 0.1, K.FONT_HAND2, 4.4, "ink", "cm")
        ctx.restore()

    def _hand(self, ctx, hand, elb, S, far=False, grip=False):
        seed = S + (80 if far else 90)
        d = (hand[0] - elb[0], hand[1] - elb[1]); L = math.hypot(*d) or 1
        ux, uy = d[0] / L, d[1] / L
        cx, cy = hand[0] + ux * 1.6, hand[1] + uy * 1.6
        skin = "skin" if not far else "skin_sh"
        blob(ctx, cx, cy, 2.9, skin, seed=seed, points=9, amp=0.3)
        outline(ctx, [(cx + math.cos(a) * 2.75, cy + math.sin(a) * 2.75 * 0.95) for a in [i / 8 * TAU for i in range(8)]], 0.85, "ink", seed=seed + 1, amp=0.35, closed=True, smooth=True)
        # thumb
        tx, ty = cx - uy * 2.1 * (1 if not far else -1), cy + ux * 2.1 * (1 if not far else -1)
        # simple finger crease
        brush(ctx, [(cx + ux * 0.2 + (-uy) * 1.3, cy + uy * 0.2 + ux * 1.3), (cx + ux * 1.4 - (-uy) * 0.6, cy + uy * 1.4 - ux * 0.6)], 0.7, "ink", seed=seed + 2, amp=0.15, pass2=False, spacing=1.6)

    def _torch(self, ctx, hand, elb, lit, P, S):
        # held in fist, slightly tilted forward. Tip local offset returned.
        ang = -0.22  # stick tilt (radians; negative = leaning forward/up)
        ctx.save()
        ctx.translate(hand[0] + 1.0, hand[1] - 0.2)
        ctx.rotate(ang)
        # stick
        stick = [(-1.0, 6.5), (1.0, 6.5), (1.35, -13.0), (-1.35, -13.0)]
        shape(ctx, stick, "umber", "ink", 0.95, seed=S + 201, amp=0.35, smooth=False)
        # grain lines
        brush(ctx, [(0.1, 5.0), (-0.2, -6.0)], 0.5, "umber_dk", seed=S + 202, amp=0.2, pass2=False, spacing=3)
        # cloth wrap head
        wrap = [(-2.3, -7.8), (2.3, -7.8), (3.1, -10.5), (2.6, -13.2), (0.2, -14.2), (-2.5, -13.0), (-3.0, -10.2)]
        shape(ctx, wrap, "umber_lt" if not lit else "umber", "ink", 0.95, seed=S + 203, amp=0.35)
        for i in range(3):
            brush(ctx, [(-2.4, -8.9 - i * 1.5), (2.4, -9.4 - i * 1.5)], 0.6, "umber_dk", seed=S + 210 + i, amp=0.25, taper_start=0.4, taper_end=0.4, pass2=False, spacing=2)
        # tie string
        brush(ctx, [(-2.1, -6.6), (2.2, -6.9)], 0.8, "ink", seed=S + 220, amp=0.2, pass2=False, spacing=1.6)
        ctx.restore()
        return (hand[0] + 1.8, hand[1] - 15.5)

    def _cloak_back(self, ctx, pel, neck, lean, P, S):
        # hood bunched behind neck + back cape edge
        cx, cy = neck[0] - 6.6, neck[1] + 3.6
        hood = [(cx - 5.5, cy + 5.5), (cx - 6.4, cy - 1.0), (cx - 3.6, cy - 5.2), (cx + 1.6, cy - 5.8), (cx + 5.6, cy - 2.6), (cx + 6.6, cy + 3.2), (cx + 1.0, cy + 6.2)]
        shape(ctx, hood, K.mix("umber", "umber_dk", 0.6), "ink", 1.0, seed=S + 11, amp=0.5)
        brush(ctx, [(cx - 3.8, cy - 1.5), (cx - 0.5, cy + 0.8), (cx + 3.2, cy - 0.6)], 0.7, "ink", seed=S + 12, amp=0.3, pass2=False, spacing=2)

    def _torso(self, ctx, pel, chest, neck, sh_n, sh_f, lean, P, S):
        sway = P["cloak"]
        ctx.save()
        ctx.translate(pel[0], pel[1])
        ctx.rotate(lean)
        # --- tunic underlayer (cream, below poncho hem)
        tunic = [(-7.0, -2.0), (6.6, -2.0), (7.4, 5.5), (0.0, 6.6), (-7.6, 5.5)]
        shape(ctx, tunic, "cream", "ink", 1.0, seed=S + 31, amp=0.4)
        # belt hint
        brush(ctx, [(-6.4, 3.2), (6.8, 3.0)], 1.1, "umber_dk", seed=S + 32, amp=0.3, pass2=False, spacing=2.4)
        # --- poncho body (draped, ragged hem)
        hem = 9.5
        pts = [
            (-6.0, -28.6), (-1.0, -29.8), (5.2, -29.2), (8.6, -27.0),   # shoulders/neckline
            (10.6, -17.0), (11.0, -6.0),
            (9.8 + sway, hem - 1.2), (7.0 + sway * 1.2, hem + 2.2), (4.6 + sway * 0.9, hem - 0.2), (1.8 + sway * 1.3, hem + 2.8),
            (-1.2 + sway * 1.0, hem - 0.4), (-4.2 + sway * 1.25, hem + 2.6), (-7.0 + sway * 0.8, hem - 0.6), (-9.0 + sway * 0.7, hem - 2.4),
            (-10.6, -6.0), (-10.2, -17.5),
        ]
        shape(ctx, pts, "umber", "ink", 1.05, seed=S + 33, amp=0.5)
        # shading hatch on back side (left)
        hatch(ctx, [(-9.6, -24.0), (-5.8, -25.5), (-6.8, hem - 1.0), (-9.4, hem - 2.6), (-10.2, -10.0)], angle=-62, spacing=1.6, width=0.55, color="umber_dk", seed=S + 34, alpha=0.6, amp=0.35)
        # fold lines
        brush(ctx, [(-3.4, -22.0), (-2.2, -10.0), (-2.8 + sway * 0.6, hem - 0.6)], 0.75, "umber_dk", seed=S + 35, amp=0.35, pass2=False, spacing=2.4)
        brush(ctx, [(4.2, -20.0), (5.0, -8.0), (4.4 + sway * 0.7, hem + 0.4)], 0.75, "umber_dk", seed=S + 36, amp=0.35, pass2=False, spacing=2.4)
        brush(ctx, [(8.4, -18.0), (8.8, -8.0)], 0.65, "umber_dk", seed=S + 37, amp=0.3, pass2=False, spacing=2.4)
        # ragged hem stitches (dashed)
        for i in range(9):
            x = -8.2 + i * 2.05
            y = hem + 0.4 + (0.0 if i % 2 else 1.2) + sway * (0.9 + 0.1 * i)
            brush(ctx, [(x, y - 0.9), (x + 0.3, y + 0.5)], 0.6, "umber_dk", seed=S + 40 + i, amp=0.2, pass2=False, spacing=1.6)
        # patch (square cloth sewn on lower-left of poncho)
        patch = [(-7.2, -7.0), (-2.2, -8.0), (-1.6, -2.6), (-6.6, -1.8)]
        shape(ctx, patch, "umber_lt", "ink", 0.75, seed=S + 45, amp=0.3, smooth=False)
        for i in range(4):
            # cross stitches
            px = -6.4 + i * 1.25; py = -6.6
            brush(ctx, [(px, py), (px + 0.55, py - 0.55)], 0.5, "ink", seed=S + 46 + i, amp=0.1, pass2=False, spacing=1.4)
            brush(ctx, [(px + 2.2, py - 1.0 - i * 0.1), (px + 2.2, py + 0.9 - i * 0.1)], 0.45, "ink", seed=S + 50 + i, amp=0.1, pass2=False, spacing=1.4)
        # satchel strap: far shoulder -> near hip
        brush(ctx, [(-4.6, -27.2), (0.8, -16.0), (6.4, -3.0)], 1.9, "ink_soft", seed=S + 55, amp=0.3, taper_start=0.9, taper_end=0.9, pass2=False, spacing=2.4)
        for i in range(7):
            tt = 0.12 + i * 0.12
            mx = lerp(-4.6, 6.4, tt); my = lerp(-27.2, -3.0, tt) + math.sin(tt * math.pi) * (-2.0)
            brush(ctx, [(mx - 0.7, my - 0.4), (mx + 0.7, my + 0.4)], 0.55, "umber_lt", seed=S + 56 + i, amp=0.1, pass2=False, spacing=1.4)
        # satchel pouch at near hip
        pouch = [(3.4, -4.2), (9.6, -4.8), (10.4, 2.6), (8.6, 4.2), (4.2, 4.0), (3.0, 2.4)]
        shape(ctx, pouch, "umber_dk", "ink", 0.95, seed=S + 66, amp=0.35)
        flap = [(3.2, -4.2), (9.7, -4.8), (9.9, -0.6), (6.6, 0.6), (3.4, -0.4)]
        shape(ctx, flap, "umber", "ink", 0.85, seed=S + 67, amp=0.3)
        blob(ctx, 6.7, -0.2, 0.75, "paper_lt", seed=S + 68, points=7, amp=0.12)
        # neckline collar tuft / scarf
        collar = [(-6.2, -28.2), (-2.0, -30.2), (4.0, -29.4), (7.4, -27.2), (4.6, -24.6), (0.0, -26.2), (-4.4, -24.8)]
        shape(ctx, collar, "umber_lt", "ink", 0.95, seed=S + 70, amp=0.4)
        ctx.restore()

    def _head(self, ctx, hc, ang, E, P, S, t):
        ctx.save()
        ctx.translate(hc[0], hc[1])
        ctx.rotate(ang)
        # --- back hair mass (ink mop, spiky nape/back tufts)
        hair_sway = P["hair"]
        back = [(-13.2, 3.2), (-14.2, -2.2), (-15.8, -6.4), (-11.8, -11.6), (-6.0, -15.0), (1.6, -15.6), (8.6, -14.2), (13.6, -9.8),
                (15.2, -5.2), (11.0, -5.8), (6.0, -7.0), (-1.0, -6.4), (-5.0, -3.0), (-6.6, 2.4), (-8.6, 6.2), (-11.2, 5.6)]
        shape(ctx, back, "ink", "ink", 1.0, seed=S + 101, amp=0.6)
        # spiky tufts (behind)
        tufts = [
            [(-12.0, -8.0), (-18.6 + hair_sway * 0.5, -10.8), (-12.6, -4.6)],
            [(-9.6, -12.6), (-14.6 + hair_sway * 0.6, -17.6), (-6.6, -13.6)],
            [(-3.6, -14.4), (-4.2 + hair_sway * 0.4, -20.6), (0.6, -14.8)],
            [(2.0, -14.8), (4.4 + hair_sway * 0.5, -19.8), (6.8, -13.6)],
            [(-14.0, -2.0), (-18.2 + hair_sway * 0.4, 0.6), (-13.6, 2.4)],
        ]
        for i, tf in enumerate(tufts):
            shape(ctx, tf, "ink", "ink", 0.8, seed=S + 110 + i, amp=0.45)
        # --- ear
        ear = [(-3.4, -1.6), (-5.4, -0.6), (-5.6, 2.2), (-4.0, 4.0), (-2.4, 2.8)]
        shape(ctx, ear, "skin", "ink", 0.95, seed=S + 120, amp=0.25)
        brush(ctx, [(-4.4, 0.2), (-3.8, 1.8)], 0.55, "skin_sh", seed=S + 121, amp=0.15, pass2=False, spacing=1.4)
        # --- face (egg shape, slightly wider at cheeks)
        face = [(11.2, 5.6), (12.4, 1.0), (12.6, -3.8), (10.2, -8.6), (5.0, -11.4), (-1.2, -11.6), (-6.8, -8.6), (-9.0, -2.6), (-8.6, 3.8),
                (-5.6, 8.6), (-0.6, 11.4), (5.0, 11.2), (9.4, 9.0)]
        shape(ctx, face, "skin", "ink", 1.05, seed=S + 125, amp=0.55, smooth=True)
        # pale overlay for scared
        if E.get("pale"):
            ctx.save(); ctx.set_source_rgba(0.97, 0.95, 0.92, E["pale"] * 0.55)
            ctx.new_path(); K.catmull_path(ctx, K.wobbly(face, 0.5, S + 125, 6, closed=True), closed=True); ctx.fill(); ctx.restore()
        # cheek shading hatch
        hatch(ctx, [(-7.8, 2.0), (-4.4, 3.6), (-5.0, 8.2), (-8.0, 6.4)], angle=55, spacing=1.3, width=0.45, color="skin_sh", seed=S + 127, alpha=0.75, amp=0.2)
        # cheek blush
        bl = E.get("blush", 0.25)
        if bl:
            ctx.save(); ctx.translate(5.4, 5.2); ctx.scale(1.0, 0.55)
            g = K.cairo.RadialGradient(0, 0, 0, 0, 0, 3.4); g.add_color_stop_rgba(0, 0.86, 0.38, 0.24, 0.34 * bl + 0.08); g.add_color_stop_rgba(1, 0.86, 0.38, 0.24, 0)
            ctx.set_source(g); ctx.arc(0, 0, 3.4, 0, TAU); ctx.fill(); ctx.restore()
        # --- hair fringe (covers forehead)
        fringe = [(-10.6, -3.2), (-11.6, -8.4), (-8.0, -12.8), (-1.6, -15.4), (5.6, -15.0), (11.8, -11.8), (14.4, -7.2),
                  (10.6, -6.4), (8.4, -3.4), (6.8, -6.8), (4.0, -3.4), (2.2, -7.6), (-1.2, -4.2), (-3.0, -8.4), (-6.8, -5.2)]
        shape(ctx, fringe, "ink", "ink", 0.9, seed=S + 130, amp=0.5)
        # messy ahoge / stray strands
        strands = [
            [(-0.8, -14.8), (1.2 + hair_sway * 0.6, -20.8), (3.6 + hair_sway * 0.8, -17.2), (3.0, -14.6)],
            [(7.8, -13.6), (10.8 + hair_sway * 0.5, -17.4), (11.6 + hair_sway * 0.4, -12.6)],
            [(-9.2, -6.4), (-11.8, -2.2), (-9.2, -1.2), (-7.6, -4.6)],
        ]
        for i, st in enumerate(strands):
            shape(ctx, st, "ink", "ink", 0.6, seed=S + 140 + i, amp=0.35)
        # --- eyes / brows / nose / mouth
        self._face(ctx, E, P, S)
        # sweat drop
        sw = E.get("sweat", 0.0)
        if sw > 0.05 and P.get("sweat", True):
            ctx.save(); ctx.translate(-9.6, -5.5)
            drop = [(0, -3.6), (1.5, -0.4), (1.2, 1.6), (0, 2.4), (-1.2, 1.6), (-1.5, -0.4)]
            shape(ctx, drop, "paper_lt", "ink", 0.65, seed=S + 150, amp=0.2)
            blob(ctx, -0.4, 0.5, 0.5, "paper_sh", seed=S + 151, points=6, amp=0.05, alpha=0.8)
            ctx.restore()
        ctx.restore()

    def _face(self, ctx, E, P, S):
        gaze = P.get("gaze", (0.3, 0.0))
        blink = max(0.0, min(1.0, P.get("blink", 0.0)))
        style, esx, esy = E["eyes"]
        btilt, by = E["brow"]
        mstyle, mw, mh = E["mouth"]
        if P.get("mouth_open") is not None:
            mh = max(mh, P["mouth_open"])
        eye_c = [(1.9, -0.6), (8.4, -0.8)]     # near, far (in head-local units)
        eye_r = (2.55, 3.35)
        # brows first (under hair fringe? above eyes, may be covered slightly)
        for i, (ex, ey) in enumerate(eye_c):
            bx = ex + 0.2; byy = ey - 5.6 + by
            tilt = btilt * (1 if i == 0 else 1.05)
            L = 2.9 if i == 0 else 2.6
            p1 = (bx - L * 0.55, byy + tilt * L * 0.55)
            p2 = (bx + L * 0.55, byy - tilt * L * 0.5)
            brush(ctx, [p1, p2], 1.25, "ink", seed=S + 160 + i, amp=0.25, taper_start=0.5, taper_end=0.5, pass2=False, spacing=1.8)
        for i, (ex, ey) in enumerate(eye_c):
            rx = eye_r[0] * esx * (1.0 if i == 0 else 0.94)
            ry = eye_r[1] * esy
            if style == "closed" or blink > 0.85:
                # closed arc (down curve = calm)
                brush(ctx, [(ex - rx * 0.9, ey + 0.3), (ex, ey + 1.3), (ex + rx * 0.9, ey + 0.3)], 1.25, "ink", seed=S + 170 + i, amp=0.2, taper_start=0.4, taper_end=0.4, pass2=False, spacing=1.8)
                continue
            if style == "happy":
                # ^ ^ arcs
                brush(ctx, [(ex - rx * 0.95, ey + 1.0), (ex - rx * 0.25, ey - 1.0), (ex + rx * 0.3, ey - 1.2), (ex + rx * 0.95, ey + 0.9)], 1.35, "ink", seed=S + 172 + i, amp=0.2, taper_start=0.45, taper_end=0.45, pass2=False, spacing=1.8)
                continue
            # open ink oval (squash for blink / half-lid)
            k = (1.0 - blink) if blink > 0 else 1.0
            ry_draw = ry * (0.22 + 0.78 * k)
            if style == "half":
                ry_draw *= 0.72
            # oval
            ctx.save()
            ctx.translate(ex + gaze[0] * 0.9, ey + gaze[1] * 0.9 + (ry - ry_draw))
            ctx.scale(rx, ry_draw)
            ctx.new_path(); ctx.arc(0, 0, 1.0, 0, TAU)
            ctx.restore()
            ctx.set_source_rgba(*K.col("ink"))
            ctx.fill()
            # half-lid cover
            if style == "half":
                ctx.save()
                ctx.rectangle(ex - rx - 1, ey - ry - 1.5, rx * 2 + 2, ry * 1.18)
                ctx.clip()
                ctx.new_path(); ctx.arc(ex + gaze[0] * 0.9, ey + gaze[1] * 0.9, 1, 0, TAU)
                ctx.restore()
                # eyelid line
                brush(ctx, [(ex - rx - 0.3, ey - ry * 0.36), (ex, ey - ry * 0.30), (ex + rx + 0.3, ey - ry * 0.36)], 0.9, "ink", seed=S + 175 + i, amp=0.2, taper_start=0.5, taper_end=0.5, pass2=False, spacing=1.8)
            # white glint
            gr = 0.95 if i == 0 else 0.85
            blob(ctx, ex + gaze[0] * 0.9 - rx * 0.30, ey + gaze[1] * 0.9 - ry_draw * 0.36, gr * (rx / 2.55), "white", seed=S + 180 + i, points=7, amp=0.1, alpha=0.96)
            if style == "wide" or style == "scared":
                blob(ctx, ex + gaze[0] * 0.9 + rx * 0.32, ey + gaze[1] * 0.9 + ry_draw * 0.34, 0.42, "white", seed=S + 185 + i, points=6, amp=0.05, alpha=0.85)
            if E.get("shimmer"):
                ctx.save()
                ctx.translate(ex + rx * 0.35, ey - ry * 0.45)
                star = []
                for k2 in range(8):
                    a = k2 / 8 * TAU; rr = 1.5 if k2 % 2 == 0 else 0.5
                    star.append((math.cos(a) * rr, math.sin(a) * rr))
                ctx.new_path(); K.poly_path(ctx, star); ctx.set_source_rgba(1, 0.86, 0.5, 0.95); ctx.fill()
                ctx.restore()
        # --- nose (small wedge pointing right)
        nose = [(11.4, -1.2), (13.6, 1.8), (11.6, 2.8), (10.6, 1.6)]
        shape(ctx, nose, "skin_sh", "ink", 0.8, seed=S + 190, amp=0.2, smooth=True)
        # --- mouth
        mx, my = 6.4, 6.6
        if mstyle == "flat":
            brush(ctx, [(mx - 1.1 * mw, my), (mx + 1.1 * mw, my - 0.1)], 1.0, "ink", seed=S + 195, amp=0.25, taper_start=0.55, taper_end=0.55, pass2=False, spacing=1.8)
        elif mstyle == "smile":
            brush(ctx, [(mx - 1.5 * mw, my - 0.5), (mx, my + 1.1 * mh), (mx + 1.5 * mw, my - 0.7)], 1.05, "ink", seed=S + 196, amp=0.25, taper_start=0.5, taper_end=0.5, pass2=False, spacing=1.8)
        elif mstyle == "open_smile":
            pts = [(mx - 1.6 * mw, my - 0.8), (mx - 0.4, my - 0.2), (mx + 0.6, my - 0.3), (mx + 1.7 * mw, my - 1.0), (mx + 1.0 * mw, my + 1.6 * mh), (mx - 0.2, my + 2.0 * mh), (mx - 1.2 * mw, my + 1.2 * mh)]
            shape(ctx, pts, "red_dk", "ink", 1.0, seed=S + 197, amp=0.25)
            # tongue
            blob(ctx, mx, my + 1.5 * mh, 0.9, "red", seed=S + 198, points=7, amp=0.1, sx=1.3, sy=0.6, alpha=0.9)
        elif mstyle == "smirk":
            brush(ctx, [(mx - 1.2 * mw, my + 0.1), (mx + 0.3, my + 0.75 * mh), (mx + 1.6 * mw, my - 0.9 * mh)], 1.1, "ink", seed=S + 199, amp=0.25, taper_start=0.5, taper_end=0.55, pass2=False, spacing=1.8)
            # corner dimple
            brush(ctx, [(mx + 1.55 * mw, my - 1.3 * mh), (mx + 1.9 * mw, my - 0.3 * mh)], 0.75, "ink", seed=S + 200, amp=0.1, pass2=False, spacing=1.6)
        elif mstyle == "o":
            ctx.save(); ctx.translate(mx + 0.4, my + 0.6); ctx.scale(1.15 * mw, 1.45 * mh)
            ctx.new_path(); ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
            ctx.set_source_rgba(*K.col("ink")); ctx.fill()
            ctx.save(); ctx.translate(mx + 0.4, my + 0.6); ctx.scale(0.62 * mw, 0.8 * mh)
            ctx.new_path(); ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
            ctx.set_source_rgba(*K.col("red_dk")); ctx.fill()
        elif mstyle == "frown":
            brush(ctx, [(mx - 1.35 * mw, my + 0.8 * mh), (mx, my - 0.4 * mh), (mx + 1.35 * mw, my + 0.7 * mh)], 1.05, "ink", seed=S + 201, amp=0.25, taper_start=0.5, taper_end=0.5, pass2=False, spacing=1.8)
        elif mstyle == "wavy":
            pts = [(mx - 1.6 * mw + i * 0.4 * mw, my + math.sin(i * 1.9) * 0.55 * mh) for i in range(9)]
            brush(ctx, pts, 1.05, "ink", seed=S + 202, amp=0.2, taper_start=0.5, taper_end=0.5, pass2=False, spacing=1.8)
        elif mstyle == "grit":
            pts = [(mx - 1.3 * mw, my + 0.2), (mx - 0.5, my - 0.35), (mx + 0.5, my - 0.3), (mx + 1.4 * mw, my - 0.2), (mx + 0.9 * mw, my + 0.9), (mx - 0.2, my + 1.0), (mx - 1.2 * mw, my + 0.8)]
            shape(ctx, pts, "cream", "ink", 1.0, seed=S + 203, amp=0.2)
            for kx in (-0.55, 0.1, 0.75):
                brush(ctx, [(mx + kx * mw, my - 0.15), (mx + kx * mw, my + 0.85)], 0.6, "ink", seed=S + 204 + int(kx * 10), amp=0.1, pass2=False, spacing=1.6)
            brush(ctx, [(mx - 1.2 * mw, my + 0.4), (mx + 1.3 * mw, my + 0.42)], 0.55, "ink", seed=S + 209, amp=0.1, pass2=False, spacing=1.6)

# ------------------------------------------------------------------ preview / test helpers
if __name__ == "__main__":
    out = os.path.dirname(os.path.abspath(__file__))
    rig = Voi()
    # Sheet 1: 8 expressions + key poses
    surf, ctx = K.new_frame("paper")
    K.draw_text(ctx, "VỐI", 540, 34, K.FONT_GOTH, 120, "ink", "ct", wght=800)
    K.draw_text(ctx, "bảng biểu cảm & dáng — rig 2.5D xương + IK", 540, 170, K.FONT_HAND2, 38, "ink_fade", "ct")
    row1 = ["neutral", "deadpan", "happy", "excited"]
    row2 = ["smug", "surprised", "scared", "determined"]
    for i, ex in enumerate(row1):
        pp = dict(x=150 + i * 260, y=560, s=3.2)
        rig.draw(ctx, pose(**pp), expr=ex)
        K.draw_text(ctx, ex, pp["x"], pp["y"] + 16, K.FONT_HAND2, 30, "ink_fade", "ct")
    for i, ex in enumerate(row2):
        pp = dict(x=150 + i * 260, y=960, s=3.2)
        rig.draw(ctx, pose(**pp), expr=ex)
        K.draw_text(ctx, ex, pp["x"], pp["y"] + 16, K.FONT_HAND2, 30, "ink_fade", "ct")
    # row 3: action poses
    acts = [
        ("worried", dict(x=170, y=1400, s=3.3, lean=0.10, crouch=3, foot_near=(5, 0), foot_far=(-5, 0), hand_near=(9, -46), hand_far=(-3, -48), cloak=-1.2)),
        ("hopeful", dict(x=540, y=1400, s=3.3, facing=-1, hand_near=(9, -52), hand_far=(-5, -40), head_tilt=-0.06)),
        ("tired", dict(x=900, y=1400, s=3.3, lean=0.08, hand_near=(6, -38), hand_far=(-3, -38))),
    ]
    for ex, pp in acts:
        rig.draw(ctx, pose(**pp), expr=ex)
        K.draw_text(ctx, ex, pp["x"], pp["y"] + 16, K.FONT_HAND2, 30, "ink_fade", "ct")
    # walk cycle strip
    for i in range(6):
        ph = i / 6 * math.tau
        fx = 5.5 * math.sin(ph); fy = -max(0.0, math.cos(ph)) * 3.0
        bx = 5.5 * math.sin(ph + math.pi); by = -max(0.0, math.cos(ph + math.pi)) * 3.0
        pp = dict(x=120 + i * 168, y=1800, s=2.4, foot_near=(fx + 0.5, fy), foot_far=(bx - 0.5, by),
                  bob=-0.9 * abs(math.sin(ph)), lean=0.12, hand_near=(4.5 - 3.0 * math.sin(ph), -37.5 + 0.8 * abs(math.sin(ph))),
                  hand_far=(-3.5 + 3.0 * math.sin(ph), -37.5), cloak=-1.4 * math.sin(ph), hair=-0.5 * math.sin(ph))
        rig.draw(ctx, pose(**pp), expr="neutral")
    K.apply_paper(ctx, 0.85)
    K.save_png(surf, os.path.join(out, "voi_sheet_01.png"))
    print("saved sheet 1")

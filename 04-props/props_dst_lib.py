# -*- coding: utf-8 -*-
"""props_dst_lib — Thư viện 16 đạo cụ, công trình, món ăn & sinh vật dùng chung cho Tập 03 → Tập 50.

Thiết kế theo đúng bản vẽ kỹ thuật 01-y-tuong/dst-kb/09-so-do-ve-pycairo-tu-frame-that.md:
  - 100% nguyên bản Xứ Mực (nét mực run tay, gạch bóng hatch, bóng tiếp đất mềm).
  - Chỉ dùng khóa màu hợp lệ trong inkcore.PAL + mix().
  - Có sẵn animation theo `t` (khói, nắp nảy, lửa, đá nhiệt đổi màu, bò đít đỏ, sét, v.v.).

Chạy trực tiếp file để xuất 2 bảng QA vào $TMPDIR/kb_qa/props_dst_lib_qa{1,2}.png.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07-render"))
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, hatch, blob, glow, PAL
import props as PR
import cairo

TAU = math.tau


def _shadow(ctx, x, y, rx, ry, a=0.22):
    """Bóng tiếp đất mềm RadialGradient chuẩn Tập 01 & 02."""
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, ry / max(1e-3, rx))
    g = cairo.RadialGradient(0, 0, 0, 0, 0, rx)
    g.add_color_stop_rgba(0, 0.09, 0.08, 0.07, a)
    g.add_color_stop_rgba(0.68, 0.09, 0.08, 0.07, a * 0.52)
    g.add_color_stop_rgba(1, 0.09, 0.08, 0.07, 0.0)
    ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU); ctx.set_source(g); ctx.fill(); ctx.restore()


# ---------------------------------------------------------------- 1. LỬA TRẠI ĐÁ & LÒ LỬA LẠNH
def fire_pit(ctx, x, y, s=1.0, t=0.0, lit=True, fuel=1.0, cold=False, seed=10):
    """Vòng đá xám quanh đống củi; cold=True vẽ Lò Lửa Lạnh (lửa bạc xám mùa Hè)."""
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 14, 78, 24, 0.26)
    ash_c = K.mix("ink_mist", "paper_sh", 0.42) if not cold else K.mix("dusk", "paper_sh", 0.35)
    fill_shape(ctx, [(-58, 6), (-40, -8), (0, -12), (42, -8), (58, 6), (42, 20), (0, 24), (-42, 20)], ash_c, seed=seed + 1, amp=0.9, alpha=0.95)
    hatch(ctx, [(-50, 8), (48, 8), (30, 20), (-32, 20)], angle=6, spacing=5.0, width=1.0, color="ink", seed=seed + 2, alpha=0.46, amp=0.4)
    wood_c = K.mix("umber_dk", "ink", 0.28)
    wood_lt = K.mix("umber", "umber_dk", 0.30)
    for ang, ox, oy, ln in ((-0.36, -10, 2, 30), (0.38, 10, 3, 29), (0.04, 0, -6, 32)):
        ctx.save(); ctx.translate(ox, oy); ctx.rotate(ang)
        log = [(-ln, -6), (ln, -7), (ln + 2, 5), (-ln + 2, 6)]
        shape(ctx, log, wood_c, "ink", 2.4, seed=seed + 10 + int(ang * 20), amp=0.7, smooth=False)
        hatch(ctx, [(-ln + 4, 0), (ln - 2, -2), (ln - 2, 5), (-ln + 4, 6)], angle=12, spacing=4.0, width=0.9, color="ink", seed=seed + 30 + int(ang * 20), alpha=0.55, amp=0.4)
        brush(ctx, [(-ln + 6, -3), (ln - 8, -4)], 1.2, wood_lt, seed=seed + 40 + int(ang * 20), alpha=0.72, pass2=False)
        blob(ctx, ln - 2, 0, 3.2, K.mix("umber_lt", "paper_dk", 0.3), seed=seed + 50 + int(ang * 20), sx=0.65, alpha=0.9)
        ctx.restore()
    stones = [(-58, 0, 15, 11), (-42, -16, 14, 10), (-20, -23, 15, 10), (4, -25, 16, 11),
              (27, -20, 14, 10), (49, -9, 15, 11), (57, 9, 16, 12), (32, 18, 18, 12),
              (4, 22, 19, 12), (-25, 19, 17, 12), (-46, 12, 15, 11)]
    base_c = K.mix("paper_sh", "dusk", 0.34) if cold else K.mix("paper_sh", "ink_mist", 0.18)
    side_c = K.mix("dusk", "ink_fade", 0.35) if cold else K.mix("ink_mist", "ink_fade", 0.35)
    for i, (sx, sy, rx, ry) in enumerate(stones):
        pts = [(sx + math.cos(k / 9 * TAU + i * 0.4) * rx * (1 + 0.06 * math.sin(k * 2 + i)),
                sy + math.sin(k / 9 * TAU + i * 0.4) * ry) for k in range(9)]
        sd = seed + 20 + i * 7
        shape(ctx, pts, base_c, "ink", 2.6, seed=sd, amp=0.9)
        fill_shape(ctx, [(sx - rx * 0.86, sy + ry * 0.1), (sx - rx * 0.1, sy + ry * 0.96), (sx + rx * 0.7, sy + ry * 0.72), (sx - rx * 0.2, sy + ry * 0.2)], side_c, seed=sd + 1, amp=0.5, alpha=0.46)
        hatch(ctx, [(sx - rx * 0.86, sy), (sx + rx * 0.2, sy + ry * 0.92), (sx - rx * 0.52, sy + ry * 0.9)], angle=36, spacing=4.2, width=1.0, color="ink", seed=sd + 2, alpha=0.54, amp=0.4)
        brush(ctx, [(sx + rx * 0.05, sy - ry * 0.72), (sx + rx * 0.62, sy - ry * 0.25)], 1.2, "paper_lt", seed=sd + 3, alpha=0.68, pass2=False)
        blob(ctx, sx + rx * 0.28, sy - ry * 0.28, max(1.6, rx * 0.13), "paper_lt", seed=sd + 4, alpha=0.5, points=6)
        if i % 3 == 0:
            brush(ctx, [(sx - rx * 0.2, sy - ry * 0.35), (sx + rx * 0.12, sy + ry * 0.28)], 1.1, "ink", seed=sd + 5, alpha=0.55, pass2=False)
    if lit and fuel > 0.02:
        sz = 0.55 + 0.55 * max(0.0, min(1.0, fuel))
        sw = math.sin(t * 10.5 + seed) * 5.5 * sz
        if cold:
            glow(ctx, 0, -26 * sz, 54 * sz, K.mix("white", "dusk", 0.55), 0.26 + 0.05 * math.sin(t * 7), additive=True)
            o_c, m_c, i_c = K.mix("dusk", "ink_fade", 0.30), K.mix("white", "dusk", 0.52), "white"
        else:
            glow(ctx, 0, -26 * sz, 48 * sz, "fire_dk", 0.26 + 0.05 * math.sin(t * 9), additive=True)
            o_c, m_c, i_c = "fire_dk", "fire", "fire_lt"
        pts_o = [(-21 * sz, 2), (-18 * sz, -22 * sz), (-8 * sz + sw * 0.35, -42 * sz), (sw, -68 * sz),
                 (10 * sz + sw * 0.5, -34 * sz), (19 * sz, -16 * sz), (21 * sz, 2)]
        shape(ctx, pts_o, o_c, "ink", 2.2, seed=seed + 80, amp=1.0, smooth=True)
        pts_m = [(-12 * sz, 2), (-10 * sz, -16 * sz), (-2 * sz + sw * 0.4, -32 * sz), (sw * 0.7 + 2, -48 * sz),
                 (7 * sz + sw * 0.3, -26 * sz), (12 * sz, 2)]
        fill_shape(ctx, pts_m, m_c, seed=seed + 81, amp=0.8, alpha=0.96)
        pts_i = [(-6 * sz, 2), (-4 * sz, -10 * sz), (sw * 0.4, -28 * sz), (4 * sz, -8 * sz), (6 * sz, 2)]
        fill_shape(ctx, pts_i, i_c, seed=seed + 82, amp=0.6, alpha=0.95)
        for k in range(4):
            u = ((t * 0.9 + k * 0.27) % 1.0)
            ex = (k - 1.5) * 13 * sz + math.sin(t * 5 + k) * 7
            ey = -30 * sz - u * 42 * sz
            blob(ctx, ex, ey, (2.6 - u * 1.2) * sz + 0.8, i_c if not cold else "white", seed=seed + 90 + k, alpha=(1 - u) * 0.75)
        for k in range(2):
            u = ((t * 0.55 + k * 0.5) % 1.0)
            blob(ctx, math.sin(t * 2 + k * 2) * 12, -56 * sz - u * 44, 8 + u * 11,
                 "paper_sh" if not cold else K.mix("dusk", "paper_sh", 0.4), seed=seed + 100 + k, points=8, amp=2.0, alpha=(1 - u) * 0.36, sx=1.3, sy=0.85)
    ctx.restore()


# ---------------------------------------------------------------- 2. NỒI NẤU ĂN (CROCK POT)
def crock_pot(ctx, x, y, s=1.0, t=0.0, state="idle", seed=20):
    """Nồi bầu tròn 3 chân trên bếp than. state: idle | cooking | done | burnt."""
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 14, 62, 20, 0.24)
    # đế than đá
    base = [(-38, 8), (38, 8), (30, -8), (-30, -8)]
    shape(ctx, base, "paper_sh" if state != "burnt" else "ink_soft", "ink", 2.8, seed=seed, amp=1.1)
    if state in ("cooking", "done"):
        glow(ctx, 0, -2, 34, "fire_dk", 0.55 + 0.15 * math.sin(t * 10), additive=True)
        blob(ctx, -8, 1, 8, "fire", seed=seed + 1, alpha=0.85, sx=1.5, sy=0.6)
        blob(ctx, 10, 2, 7, "fire_lt", seed=seed + 2, alpha=0.8, sx=1.3, sy=0.55)
    # 3 chân sắt cong dày + viền bầu nồi mịn (20 điểm!)
    for lx, side in ((-34, -1), (0, 0), (34, 1)):
        brush(ctx, [(lx * 0.65, -48), (lx * 1.12, -18), (lx * 0.88, 12)], 7.5, "ink", seed=seed + 10 + side, amp=0.6, pass2=False)
    # thân nồi bầu tròn mịn
    body_c = K.mix("ink_fade", "ink", 0.55) if state == "burnt" else K.mix("red_dk", "paper_sh", 0.45)
    pot = [(54 * math.cos(a), -76 + 36 * math.sin(a)) for a in [k / 20 * TAU for k in range(20)]]
    shape(ctx, pot, body_c, "ink", 3.4, seed=seed + 20, amp=0.75)
    # đai gang ngang + đinh tán sáng/tối + gạch bóng woodcut dày
    brush(ctx, [(-52, -72), (0, -64), (52, -72)], 6.5, K.mix("ink_fade", "ink", 0.42), seed=seed + 23, amp=0.4, pass2=False)
    for rx in (-36, -12, 12, 36):
        yy = -68 + abs(rx) * -0.05
        blob(ctx, rx, yy, 2.5, K.mix("paper_sh", "ink_fade", 0.3), seed=seed + 24 + int(rx), alpha=0.85)
        blob(ctx, rx + 0.5, yy + 0.5, 1.1, "ink", seed=seed + 28 + int(rx), alpha=0.8)
    hatch(ctx, [(-52, -78), (-10, -42), (-44, -46)], angle=36, spacing=4.4, width=1.0, color="ink", seed=seed + 21, alpha=0.58, amp=0.35)
    brush(ctx, [(-38, -94), (-14, -104), (18, -106)], 1.6, "paper_lt", seed=seed + 22, alpha=0.55, pass2=False)
    # miệng nồi sẫm + nắp bầu tròn mịn (nảy nhẹ khi đang nấu!)
    bounce = abs(math.sin(t * 14)) * -8.0 if state == "cooking" else (-5.0 if state == "done" else 0.0)
    tilt = math.sin(t * 14) * 0.09 if state == "cooking" else (0.14 if state == "done" else 0.0)
    ctx.save(); ctx.translate(0, -104 + bounce); ctx.rotate(tilt)
    lid = [(-44 * math.cos(i / 14 * math.pi), -26 * math.sin(i / 14 * math.pi)) for i in range(15)]
    lid += [(44, 4), (0, 8), (-44, 4)]
    shape(ctx, lid, "ink_soft" if state == "burnt" else "cream", "ink", 3.2, seed=seed + 30, amp=0.7)
    blob(ctx, 0, -32, 10.5, "ink", seed=seed + 31, points=10, amp=0.4)
    blob(ctx, -3, -35, 3.5, "paper_lt", seed=seed + 32, alpha=0.45)
    ctx.restore()
    # hơi khói / vết cháy
    if state in ("cooking", "done"):
        for k in range(3):
            u = ((t * 0.7 + k * 0.33) % 1.0)
            blob(ctx, math.sin(t * 3 + k) * 14, -142 - u * 55, 8 + u * 10, "paper_lt", seed=seed + 40 + k, alpha=(1 - u) * 0.55)
    elif state == "burnt":
        for k in range(2):
            u = ((t * 0.4 + k * 0.5) % 1.0)
            blob(ctx, (k - 0.5) * 18, -135 - u * 42, 9 + u * 9, "ink_mist", seed=seed + 50 + k, alpha=(1 - u) * 0.45)
    ctx.restore()


# ---------------------------------------------------------------- 3. TỦ LẠNH (ICE BOX)
def ice_box(ctx, x, y, s=1.0, t=0.0, open_=0.0, seed=30):
    """Tủ lạnh cổ điển màu xanh xám lạnh + tay nắm + hơi sương."""
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 10, 56, 16, 0.24)
    body_c = K.mix("sage_dk", "dusk_dk", 0.35)
    box = [(-44, 6), (-48, -94), (-38, -110), (38, -110), (48, -94), (44, 6)]
    shape(ctx, box, body_c, "ink", 3.2, seed=seed, amp=0.9)
    # cạnh hông sẫm gạch bóng woodcut + mặt trên sáng
    top = [(-48, -94), (-38, -110), (38, -110), (48, -94), (24, -92), (-40, -92)]
    fill_shape(ctx, top, K.mix("paper_sh", "sage", 0.45), seed=seed + 8, alpha=0.55)
    side = [(24, 5), (44, 6), (48, -94), (26, -92)]
    fill_shape(ctx, side, "ink", seed=seed + 1, amp=0.6, alpha=0.22)
    hatch(ctx, side, angle=46, spacing=4.2, width=1.0, color="ink", seed=seed + 2, alpha=0.58)
    # viền cửa + đinh tán góc + tay nắm
    door = [(-38, -6), (-40, -90), (20, -90), (20, -6)]
    outline(ctx, door, 2.2, "ink", seed=seed + 3, amp=0.6, closed=True, double=False)
    hatch(ctx, [(-38, -28), (18, -8), (-36, -8)], angle=28, spacing=4.6, width=1.0, color="ink", seed=seed + 9, alpha=0.48)
    for rx, ry in ((-33, -84), (13, -84), (-33, -12), (13, -12)):
        blob(ctx, rx, ry, 2.0, "paper_sh", seed=seed + 20 + rx + ry)
    brush(ctx, [(10, -56), (10, -32)], 5.6, "ink", seed=seed + 4, amp=0.3, pass2=False)
    brush(ctx, [(10, -56), (10, -32)], 2.6, "cream", seed=seed + 5, amp=0.3, pass2=False)
    # hơi lạnh khi mở cửa
    if open_ > 0.05:
        for k in range(3):
            u = ((t * 0.8 + k * 0.33) % 1.0)
            blob(ctx, -12 + math.sin(t * 2 + k) * 18, -50 + u * 40, 10 + u * 12, "white", seed=seed + 10 + k, alpha=(1 - u) * 0.45 * open_)
    ctx.restore()


# ---------------------------------------------------------------- 4. GIÁ PHƠI THỊT (DRYING RACK)
def drying_rack(ctx, x, y, s=1.0, t=0.0, meat="normal", seed=40):
    """Khung gỗ chữ A cao treo thịt lủng lẳng. meat: normal | monster | jerky | none."""
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 8, 52, 14, 0.20)
    # 3 chân gỗ chéo trầm + vân thớ gỗ woodcut
    wood_dk = K.mix("umber_dk", "ink", 0.30)
    wood_md = K.mix("umber", "umber_dk", 0.32)
    brush(ctx, [(-40, 6), (-18, -76), (0, -148)], 9.5, "ink", seed=seed, amp=1.0, pass2=False)
    brush(ctx, [(-40, 6), (-18, -76), (0, -148)], 6.0, wood_dk, seed=seed, amp=0.9, pass2=False)
    brush(ctx, [(40, 6), (18, -76), (0, -148)], 9.5, "ink", seed=seed + 1, amp=1.0, pass2=False)
    brush(ctx, [(40, 6), (18, -76), (0, -148)], 6.0, wood_dk, seed=seed + 1, amp=0.9, pass2=False)
    brush(ctx, [(0, 4), (0, -148)], 7.0, wood_md, seed=seed + 2, amp=0.8, alpha=0.92, pass2=False)
    brush(ctx, [(-38, -126), (38, -126)], 8.8, "ink", seed=seed + 3, amp=0.7, pass2=False)
    brush(ctx, [(-38, -126), (38, -126)], 5.6, wood_md, seed=seed + 3, amp=0.7, pass2=False)
    brush(ctx, [(-36, -128), (36, -128)], 1.2, "paper_lt", seed=seed + 13, alpha=0.42, pass2=False)
    for dy in (-144, -140, -136):
        brush(ctx, [(-10, dy), (10, dy + 4)], 2.2, "paper_dk", seed=seed + 4 + abs(dy), amp=0.4, pass2=False)
    if meat != "none":
        sway = math.sin(t * 2.2 + seed) * 0.11
        ctx.save(); ctx.translate(0, -124); ctx.rotate(sway)
        brush(ctx, [(0, 0), (0, 26)], 2.6, "ink", seed=seed + 5, amp=0.4, pass2=False)
        mc = {"normal": K.mix("red", "ink", 0.24), "monster": K.mix("dusk_dk", "ink", 0.28), "jerky": K.mix("red_dk", "ink", 0.28)}.get(meat, K.mix("red", "ink", 0.24))
        mp = [(-13, 24), (13, 24), (16, 48), (6, 74), (-4, 72), (-15, 50)]
        shape(ctx, mp, mc, "ink", 2.8, seed=seed + 6, amp=1.0)
        hatch(ctx, [(2, 26), (14, 48), (6, 72), (-2, 70)], angle=36, spacing=4.2, width=0.9, color="ink", seed=seed + 16, alpha=0.52)
        brush(ctx, [(-10, 28), (-11, 48)], 1.3, "paper_lt", seed=seed + 17, alpha=0.48, pass2=False)
        blob(ctx, -3, 38, 4.5, "cream", seed=seed + 7, alpha=0.65 if meat == "normal" else 0.22)
        ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- 5. LỒNG CHIM (BIRDCAGE)
def birdcage(ctx, x, y, s=1.0, t=0.0, bird="red", seed=50):
    """Lồng nan vòm trên chân đế; bird: red | black | None."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 8, 40, 12, 0.22)
    base_pts = [(-24, 6), (24, 6), (10, -12), (-10, -12)]
    shape(ctx, base_pts, K.mix("umber_dk", "ink", 0.28), "ink", 2.6, seed=seed, amp=0.8)
    hatch(ctx, [(0, -11), (20, 5), (0, 5)], angle=48, spacing=4.2, width=1.0, color="ink", seed=seed + 11, alpha=0.56)
    brush(ctx, [(-17, -10), (-2, -10)], 1.2, "paper_lt", seed=seed + 12, alpha=0.62, pass2=False)
    brush(ctx, [(0, -10), (0, -76)], 7.4, "ink", seed=seed + 1, amp=0.6, pass2=False)
    brush(ctx, [(0, -10), (0, -76)], 4.2, K.mix("ink_fade", "ink", 0.30), seed=seed + 1, amp=0.5, pass2=False)
    brush(ctx, [(-1.4, -14), (-1.4, -72)], 1.1, "paper_sh", seed=seed + 13, alpha=0.58, pass2=False)
    for ry in (-36, -62):
        shape(ctx, [(-5.5, ry), (5.5, ry), (5.5, ry - 5), (-5.5, ry - 5)], K.mix("umber_lt", "fire", 0.36), "ink", 1.6, seed=seed + 14 + abs(ry), smooth=False)
    tray = [(-36, -76), (36, -76), (30, -68), (-30, -68)]
    shape(ctx, tray, K.mix("umber", "umber_dk", 0.30), "ink", 2.8, seed=seed + 2, amp=0.8, smooth=False)
    hatch(ctx, [(-27, -75), (27, -75), (25, -69), (-25, -69)], angle=0, spacing=3.8, width=0.9, color="ink", seed=seed + 15, alpha=0.46)
    brush(ctx, [(-28, -74.5), (-6, -74.5)], 1.1, "paper_lt", seed=seed + 16, alpha=0.6, pass2=False)
    for rx in (-23, 0, 23):
        blob(ctx, rx, -72, 1.7, "paper_sh", seed=seed + 17 + rx, alpha=0.9)
        blob(ctx, rx + 0.3, -71.7, 0.8, "ink", seed=seed + 21 + rx, alpha=0.8)
    if bird:
        bob = math.sin(t * 4.5 + seed) * 1.8
        bc = K.mix("red", "ink", 0.18) if bird == "red" else "ink_soft"
        brush(ctx, [(-24, -102), (24, -102)], 3.2, "umber_dk", seed=seed + 3, amp=0.4, pass2=False)
        blob(ctx, 0, -116 + bob, 11.5, bc, seed=seed + 4, sx=1.12, sy=0.95)
        outline(ctx, [(11.8 * math.cos(a), -116 + bob + 11.2 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]], 2.0, "ink", seed=seed + 5, closed=True, double=False)
        fill_shape(ctx, [(-7, -120 + bob), (4, -123 + bob), (8, -114 + bob), (-4, -110 + bob)], K.mix("red_dk", "ink", 0.22) if bird == "red" else "ink_fade", seed=seed + 6, amp=0.4, alpha=0.7)
        hatch(ctx, [(-9, -114 + bob), (4, -106 + bob), (-8, -106 + bob)], angle=42, spacing=3.8, width=0.9, color="ink", seed=seed + 15, alpha=0.46)
        brush(ctx, [(10, -115 + bob), (20, -110 + bob)], 3.0, bc, seed=seed + 7, taper_end=0.3, pass2=False)
        blob(ctx, 10, -119 + bob, 4.2, "fire_lt", seed=seed + 8, points=5)
        if (t * 0.7 + seed) % 3.2 > 0.14:
            blob(ctx, 4, -120 + bob, 2.0, "white", seed=seed + 9, points=6)
    for ox in (-30, -18, -6, 6, 18, 30):
        pts = [(ox, -76), (ox * 1.03, -116), (ox * 0.60, -144), (ox * 0.16, -158)]
        brush(ctx, pts, 2.6, "ink_soft", seed=seed + 20 + int(ox), amp=0.5, pass2=False)
        brush(ctx, pts, 1.0, K.mix("paper_sh", "ink_mist", 0.3), seed=seed + 20 + int(ox), amp=0.4, alpha=0.55, pass2=False)
    for ry, hw in ((-118, 34), (-144, 19)):
        brush(ctx, [(-hw, ry), (0, ry - 5), (hw, ry)], 2.2, K.mix("ink_fade", "ink", 0.25), seed=seed + 40 + abs(ry), alpha=0.78, pass2=False)
    outline(ctx, [(-36, -76), (-37, -118), (-22, -148), (0, -160), (22, -148), (37, -118), (36, -76)], 3.2, "ink", seed=seed + 30, amp=0.9, closed=False, double=False)
    outline(ctx, [(8 * math.cos(a), -169 + 8 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 2.8, "ink", seed=seed + 31, amp=0.6, closed=True, double=False)
    brush(ctx, [(-6, -175), (0, -182), (6, -175)], 2.2, "ink_soft", seed=seed + 32, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 6. LỀU VẢI (TENT)
def tent(ctx, x, y, s=1.0, t=0.0, glow_in=0.0, seed=60):
    """Lều chóp teepee vải xám kem, cửa tam giác tối, dây neo & miếng vá."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 14, 102, 28, 0.26)
    for fx, fy, tx in ((-94, 12, -62), (94, 12, 62)):
        brush(ctx, [(-tx * 0.72, -106), (tx * 0.96, 6), (tx, 12)], 1.7, "ink", seed=seed + int(tx), alpha=0.72, pass2=False)
        brush(ctx, [(tx, 4), (tx + 3 * (1 if tx > 0 else -1), 17)], 3.6, K.mix("umber_dk", "ink", 0.3), seed=seed + 20 + int(tx), pass2=False)
    for dx in (-27, 0, 27):
        brush(ctx, [(0, -158), (dx, -198)], 5.5, "ink", seed=seed + dx, amp=0.8, pass2=False)
        brush(ctx, [(0, -158), (dx, -198)], 3.0, K.mix("umber_dk", "umber", 0.4), seed=seed + dx, amp=0.7, pass2=False)
    for dy in (-168, -172):
        brush(ctx, [(-11, dy), (11, dy + 1)], 2.0, K.mix("umber_lt", "fire_dk", 0.3), seed=seed + 5 + dy, alpha=0.8, pass2=False)
    body_c = K.mix("paper_sh", "sage", 0.30)
    body = [(-88, 6), (-30, -112), (-14, -152), (0, -166), (14, -152), (30, -112), (88, 6), (30, 14), (-30, 14)]
    shape(ctx, body, body_c, "ink", 3.6, seed=seed + 10, amp=1.3)
    fill_shape(ctx, [(4, -150), (30, -112), (86, 4), (36, 12), (16, -70)], K.mix("ink_mist", "paper_sh", 0.45), seed=seed + 11, amp=0.9, alpha=0.42)
    hatch(ctx, [(12, -146), (82, 4), (24, 12), (2, -78)], angle=58, spacing=4.8, width=1.1, color="ink", seed=seed + 12, alpha=0.56)
    hatch(ctx, [(-78, 2), (-56, -44), (-22, 4)], angle=58, spacing=4.8, width=1.1, color="ink", seed=seed + 13, alpha=0.44)
    for ox in (-48, -28, 34, 56):
        brush(ctx, [(0, -154), (ox, 8)], 1.3, "ink_fade", seed=seed + 20 + ox, alpha=0.52, pass2=False)
    patch = [(-56, -44), (-36, -50), (-28, -28), (-50, -22)]
    shape(ctx, patch, K.mix("umber_lt", "paper_sh", 0.3), "ink", 1.8, seed=seed + 25, amp=0.6, smooth=False)
    for k in range(4):
        brush(ctx, [(-52 + k * 6, -46 + k * 1.5), (-49 + k * 6, -38 + k * 1.5)], 1.0, "ink", seed=seed + 26 + k, alpha=0.6, pass2=False)
    brush(ctx, [(-80, 0), (-16, -146)], 1.8, "paper_lt", seed=seed + 14, alpha=0.72, pass2=False)
    brush(ctx, [(-48, -64), (-22, -116)], 1.3, "paper_lt", seed=seed + 15, alpha=0.5, pass2=False)
    brush(ctx, [(-12, -158), (12, -158)], 2.8, "umber_dk", seed=seed + 16, pass2=False)
    door = [(-28, 12), (-17, -54), (0, -84), (17, -54), (28, 12)]
    fill_shape(ctx, door, "night", seed=seed + 17, amp=0.9)
    if glow_in > 0.02:
        glow(ctx, 0, -26, 46, "fire_lt", 0.42 * glow_in, additive=True)
        blob(ctx, 0, -4, 12 * glow_in + 3, "fire_dk", seed=seed + 18, sx=1.2, sy=0.55, alpha=0.75)
        blob(ctx, -1, -8, 6 * glow_in + 2, "fire_lt", seed=seed + 19, sx=1.0, sy=0.6, alpha=0.8)
    outline(ctx, door, 2.8, "ink", seed=seed + 21, amp=0.8, closed=False, double=False)
    flap = [(-28, 12), (-17, -54), (-4, -74), (-8, -30), (-12, 12)]
    shape(ctx, flap, K.mix("sage_dk", "paper_sh", 0.4), "ink", 2.0, seed=seed + 22, amp=0.7)
    ctx.restore()


# ---------------------------------------------------------------- 7. NHÀ LỢN (PIG HOUSE)
def pig_house(ctx, x, y, s=1.0, t=0.0, lit=False, seed=70):
    """Nhà gỗ ván dọc cao vút, mái dốc nhọn, cửa chữ nhật tối."""
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 12, 68, 22, 0.26)
    # ống khói
    shape(ctx, [(24, -110), (42, -110), (44, -164), (26, -164)], "paper_sh", "ink", 2.8, seed=seed, amp=0.9)
    # tường gỗ dọc màu trầm chuẩn Tập 01–02 + rãnh ván + gạch bóng
    wall = [(-50, 8), (-48, -112), (48, -112), (50, 8)]
    shape(ctx, wall, K.mix("umber", "umber_dk", 0.30), "ink", 3.0, seed=seed + 1, amp=0.9)
    hatch(ctx, [(-48, -108), (-12, 6), (-48, 6)], angle=84, spacing=4.8, width=1.0, color="ink", seed=seed + 6, alpha=0.48)
    for vx in (-32, -16, 0, 16, 32):
        brush(ctx, [(vx, -108), (vx, 6)], 1.6, "ink", seed=seed + 10 + vx, amp=0.5, alpha=0.68, pass2=False)
    # cửa
    dc = "fire_lt" if lit else "night"
    door = [(-20, 8), (-20, -64), (20, -64), (20, 8)]
    shape(ctx, door, dc, "ink", 3.0, seed=seed + 20, amp=0.6, smooth=False)
    if lit:
        glow(ctx, 0, -28, 66, "fire", 0.42, additive=True)
    # mái nhọn cao gạch bóng chéo
    roof = [(-66, -102), (0, -206), (66, -102), (0, -114)]
    shape(ctx, roof, K.mix("paper_sh", "umber_dk", 0.25), "ink", 3.2, seed=seed + 30, amp=1.1)
    hatch(ctx, [(0, -202), (62, -104), (0, -112)], angle=-42, spacing=4.4, width=1.1, color="ink", seed=seed + 31, alpha=0.52)
    brush(ctx, [(-60, -105), (-2, -200)], 1.5, "paper_lt", seed=seed + 32, alpha=0.65, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 8. TỔ ONG (BEEHIVE)
def beehive(ctx, x, y, s=1.0, t=0.0, seed=80):
    """Ụ tổ ong rơm vàng trầm nhiều tầng, dây buộc, vân lục giác & lỗ mật tối."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 12, 58, 18, 0.24)
    # gốc gỗ cũ dưới tổ
    stump = [(-40, 10), (-34, -4), (34, -4), (40, 10), (16, 16), (-16, 16)]
    shape(ctx, stump, K.mix("umber_dk", "ink", 0.28), "ink", 2.8, seed=seed + 70, amp=0.8)
    hatch(ctx, [(4, 8), (36, 9), (16, 14), (-2, 12)], angle=30, spacing=4.2, width=0.9, color="ink", seed=seed + 71, alpha=0.5)
    brush(ctx, [(-30, 2), (-8, 0), (14, 1)], 1.2, "paper_sh", seed=seed + 72, alpha=0.55, pass2=False)
    # thân tổ rơm 3 tầng phình
    hc = K.mix("umber_lt", "fire_lt", 0.22)
    hc_sh = K.mix("umber", "umber_dk", 0.35)
    mound = [(-50, 2), (-54, -26), (-46, -54), (-28, -78), (-6, -92), (18, -90), (38, -74), (52, -50), (56, -22), (50, 4), (24, 12), (-20, 12)]
    shape(ctx, mound, hc, "ink", 3.4, seed=seed, amp=1.2)
    # bóng sườn phải + gạch bóng woodcut
    fill_shape(ctx, [(8, -88), (38, -74), (52, -50), (56, -22), (50, 4), (22, 10), (30, -26), (22, -62)], hc_sh, seed=seed + 1, amp=0.8, alpha=0.62)
    hatch(ctx, [(14, -86), (52, -48), (52, 2), (18, 8), (30, -30), (22, -64)], angle=44, spacing=4.4, width=1.0, color="ink", seed=seed + 2, alpha=0.52)
    hatch(ctx, [(-48, -8), (-22, 10), (-44, 8)], angle=36, spacing=4.2, width=0.9, color="ink", seed=seed + 3, alpha=0.46)
    # từng vành rơm quấn ngang + sợi rơm lòi ra
    for k, ry in enumerate((-78, -62, -46, -30, -14, 0)):
        w_ = (24, 38, 46, 50, 52, 46)[k]
        curve = [(-w_, ry + 2), (-w_ * 0.5, ry + 7), (0, ry + 9), (w_ * 0.5, ry + 7), (w_, ry + 2)]
        brush(ctx, curve, 1.8, K.mix("umber_dk", "ink", 0.25), seed=seed + 10 + k, amp=0.8, alpha=0.7, pass2=False)
        brush(ctx, [(x_ * 0.94, y_ - 3) for x_, y_ in curve], 1.1, K.mix("fire_lt", "paper_lt", 0.45), seed=seed + 20 + k, amp=0.6, alpha=0.5, pass2=False)
    for k, (fx, fy, ex, ey) in enumerate(((-50, -36, -64, -40), (-44, -66, -54, -78), (54, -44, 66, -48), (50, -18, 62, -12), (22, -88, 26, -102), (-14, -90, -20, -102))):
        brush(ctx, [(fx, fy), ((fx + ex) / 2, (fy + ey) / 2 + 3), (ex, ey)], 2.0, K.mix("umber", "umber_dk", 0.3), seed=seed + 30 + k, amp=0.5, taper_end=0.25, pass2=False)
    # 2 đai dây thừng quanh tổ
    for ry, hw in ((-58, 37), (-26, 51)):
        brush(ctx, [(-hw, ry), (-hw * 0.4, ry + 8), (hw * 0.4, ry + 8), (hw, ry)], 4.6, "ink", seed=seed + 40 + abs(ry), amp=0.6, pass2=False)
        brush(ctx, [(-hw, ry), (-hw * 0.4, ry + 8), (hw * 0.4, ry + 8), (hw, ry)], 2.4, K.mix("umber_lt", "umber", 0.4), seed=seed + 40 + abs(ry), amp=0.5, pass2=False)
        for j in range(-3, 4):
            jx = j * hw * 0.26
            jy = ry + 7 - abs(j) * 0.6
            brush(ctx, [(jx - 2, jy - 3), (jx + 2, jy + 3)], 1.1, "ink", seed=seed + 44 + j + abs(ry), alpha=0.7, pass2=False)
    # lỗ vào hình vòm tối + viền vàng mật ong nhỏ giọt
    arch = [(-14, 10), (-16, -6), (-8, -18), (8, -18), (16, -6), (14, 10)]
    shape(ctx, arch, "night", "ink", 3.0, seed=seed + 50, amp=0.7)
    hatch(ctx, [(-10, 6), (10, -4), (8, 8)], angle=60, spacing=4.0, width=0.9, color="ink_fade", seed=seed + 51, alpha=0.5)
    for j, (hx, hy) in enumerate(((-18, -10), (0, -22), (18, -10), (-20, 4), (20, 4))):
        blob(ctx, hx, hy, 3.4, K.mix("fire_lt", "umber_lt", 0.3), seed=seed + 52 + j, points=6, alpha=0.9)
        blob(ctx, hx - 0.8, hy - 0.8, 1.1, "cream", seed=seed + 58 + j, points=5, alpha=0.7)
    drip = [(4, 8), (8, 8), (9, 18), (6, 24), (3, 18)]
    shape(ctx, drip, K.mix("fire", "umber_lt", 0.35), "ink", 1.8, seed=seed + 64, amp=0.4)
    blob(ctx, 5.2, 19, 1.4, "paper_lt", seed=seed + 65, alpha=0.7)
    # highlight mái trên-trái + chấm sáng
    brush(ctx, [(-44, -30), (-36, -62), (-18, -80), (2, -86)], 1.7, "paper_lt", seed=seed + 66, amp=0.8, alpha=0.72, pass2=False)
    blob(ctx, -22, -70, 9.5, "white", seed=seed + 67, alpha=0.18, sx=1.35, sy=0.65)
    # 3 ong vo ve bay vòng ngoài tổ
    for k in range(3):
        ang = t * 3.4 + k * TAU / 3 + 0.8
        bx = math.cos(ang) * (72 + k * 6); by = -64 + math.sin(ang * 1.7 + k) * 22
        blob(ctx, bx - 2, by - 6, 4.2, "paper_lt", seed=seed + 74 + k, alpha=0.65, sx=0.75, sy=1.25)
        blob(ctx, bx + 2, by - 6, 3.8, "paper_lt", seed=seed + 77 + k, alpha=0.55, sx=0.75, sy=1.2)
        blob(ctx, bx, by, 5.2, "fire_lt", seed=seed + 80 + k, sx=1.3, sy=0.9)
        brush(ctx, [(bx - 3, by - 1), (bx - 3, by + 2)], 1.6, "ink", seed=seed + 83 + k, alpha=0.8, pass2=False)
        brush(ctx, [(bx + 1, by - 1), (bx + 1, by + 2)], 1.6, "ink", seed=seed + 86 + k, alpha=0.8, pass2=False)
        blob(ctx, bx + 4.4, by - 0.5, 2.2, "ink", seed=seed + 89 + k)
    ctx.restore()


# ---------------------------------------------------------------- 9. ĐÁ NHIỆT (THERMAL STONE)
def thermal_stone(ctx, x, y, s=1.0, t=0.0, temp=0.0, seed=90):
    """temp: -1.0 lạnh bạc xám, 0.0 xám nguội, +0.6 cam đỏ nóng, +1.0 trắng rực."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 8, 34, 11, 0.24)
    if temp < -0.25:
        a = min(1.0, abs(temp))
        c = K.mix("paper_sh", "dusk", 0.32 + 0.34 * a)
        glow(ctx, 0, -15, 40, K.mix("white", "dusk", 0.5), 0.30 * a, additive=True)
    elif temp > 0.25:
        if temp > 0.55:
            c = K.mix("fire", "white", max(0.0, (temp - 0.55) / 0.45))
        else:
            c = K.mix("paper_sh", "fire", temp / 0.55)
        glow(ctx, 0, -14, 46, "fire_lt" if temp > 0.75 else "fire", (0.26 + 0.22 * temp) * (0.9 + 0.1 * math.sin(t * 7)), additive=True)
    else:
        c = K.mix("paper_sh", "dusk", 0.16)
    blob(ctx, -24, 4, 6.5, K.mix("paper_sh", "ink_mist", 0.3), seed=seed + 1, sx=1.25, sy=0.72)
    blob(ctx, 23, 5, 5.2, K.mix("paper_sh", "ink_mist", 0.35), seed=seed + 2, sx=1.2, sy=0.7)
    stone = [(28 * math.cos(k / 16 * TAU) * (1 + 0.05 * math.sin(k * 3 + seed)),
              -15 + 22 * math.sin(k / 16 * TAU) * (0.96 if k % 2 else 1.0)) for k in range(16)]
    shape(ctx, stone, c, "ink", 3.2, seed=seed, amp=0.8)
    fill_shape(ctx, [(-27, -12), (-18, 3), (2, 7), (17, 2), (-4, 3), (-16, -10)], K.mix(c, "ink", 0.34), seed=seed + 3, amp=0.5, alpha=0.46)
    hatch(ctx, [(2, -16), (26, -12), (16, 4), (-14, 4)], angle=42, spacing=4.2, width=1.0, color="ink", seed=seed + 6, alpha=0.52)
    brush(ctx, [(-19, -25), (-8, -34), (4, -35), (16, -29)], 1.4, "paper_lt", seed=seed + 7, alpha=0.76, pass2=False)
    blob(ctx, -8, -22, 8.5, "white", seed=seed + 8, alpha=0.24, sx=1.25, sy=0.65)
    outline(ctx, [(-11 * math.cos(a), -15 + 11 * math.sin(a)) for a in [k / 14 * TAU for k in range(14)]], 2.1, "ink", seed=seed + 9, amp=0.4, closed=True, double=False)
    outline(ctx, [(5 * math.cos(a), -15 + 5 * math.sin(a)) for a in [k / 10 * TAU for k in range(10)]], 1.7, "ink", seed=seed + 10, amp=0.3, closed=False, double=False)
    brush(ctx, [(-5, -15), (0, -11), (4, -15)], 1.5, "ink", seed=seed + 11, alpha=0.7, pass2=False)
    brush(ctx, [(-20, -22), (-11, -17)], 1.3, "ink", seed=seed + 12, alpha=0.55, pass2=False)
    brush(ctx, [(15, -7), (22, -3)], 1.3, "ink", seed=seed + 13, alpha=0.55, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 10. ĐĨA MÓN ĂN (CROCK POT DISHES)
def dish_icon(ctx, x, y, s=1.0, dish="meatballs", seed=100):
    """Vẽ món ăn nổi bật cho toast & cảnh ăn: meatballs | pierogi | dragonpie | taffy | meaty_stew."""
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    if dish == "taffy":
        # kẹo cứng hồng tím bẫy trừ máu (woodcut shading)
        shape(ctx, [(-24, -14), (24, -14), (20, 14), (-20, 14)], K.mix("red", "dusk", 0.42), "ink", 2.8, seed=seed)
        hatch(ctx, [(-20, -2), (20, 12), (-18, 12)], angle=36, spacing=4.2, width=0.9, color="ink", seed=seed + 5, alpha=0.42)
        shape(ctx, [(-24, 0), (-42, -16), (-42, 16)], K.mix("red", "paper_sh", 0.36), "ink", 2.4, seed=seed + 1)
        shape(ctx, [(24, 0), (42, -16), (42, 16)], K.mix("red", "paper_sh", 0.36), "ink", 2.4, seed=seed + 2)
    elif dish == "pierogi":
        # há cảo vàng trăng khuyết
        d = [(-36, 10), (-26, -16), (0, -24), (26, -16), (36, 10), (18, 16), (-18, 16)]
        shape(ctx, d, K.mix("cream", "umber_lt", 0.28), "ink", 3.0, seed=seed)
        hatch(ctx, [(-30, 8), (30, 8), (16, 15), (-16, 15)], angle=28, spacing=4.4, width=0.9, color="ink", seed=seed + 6, alpha=0.48)
        for ox in (-18, -6, 6, 18):
            brush(ctx, [(ox, -16), (ox * 0.85, -4)], 2.0, "umber_dk", seed=seed + ox, amp=0.5, pass2=False)
    elif dish == "dragonpie":
        shape(ctx, [(-38, 10), (-32, -10), (32, -10), (38, 10), (0, 18)], K.mix("umber_lt", "umber_dk", 0.28), "ink", 3.0, seed=seed)
        hatch(ctx, [(-30, -8), (34, 8), (0, 16)], angle=34, spacing=4.2, width=0.9, color="ink", seed=seed + 7, alpha=0.45)
        shape(ctx, [(-30, -8), (0, -26), (30, -8)], K.mix("red", "ink", 0.16), "ink", 2.8, seed=seed + 1)
        blob(ctx, -6, -12, 4, "paper_lt", seed=seed + 2, alpha=0.8)
        blob(ctx, 8, -10, 4, "paper_lt", seed=seed + 3, alpha=0.8)
    else:
        # bát sứ cho meatballs & meaty_stew + hatch đáy bát
        bowl = [(-38, -6), (38, -6), (30, 16), (0, 22), (-30, 16)]
        shape(ctx, bowl, "cream", "ink", 3.0, seed=seed)
        hatch(ctx, [(0, -4), (36, -4), (28, 15), (0, 20)], angle=42, spacing=4.0, width=0.9, color="ink", seed=seed + 12, alpha=0.42)
        brush(ctx, [(-33, -3), (-24, 14)], 1.3, "paper_lt", seed=seed + 13, alpha=0.6, pass2=False)
        if dish == "meaty_stew":
            blob(ctx, 0, -6, 22, "umber_dk", seed=seed + 1, sx=1.55, sy=0.45)
            for ox, oy in ((-14, -8), (12, -5), (0, -10)):
                blob(ctx, ox, oy, 7, "red_dk", seed=seed + ox, points=7)
        else:
            for ox, oy in ((-14, -12), (14, -10), (0, -20), (-2, -8)):
                blob(ctx, ox, oy, 11.5, "red_dk", seed=seed + ox, points=9)
                blob(ctx, ox - 3, oy - 3, 3.2, "paper_lt", seed=seed + ox + 9, alpha=0.35)
    ctx.restore()


# ---------------------------------------------------------------- 11. TRANG BỊ (GIÁP, MŨ, Ô MẮT, SÁO NGỦ)
def log_suit(ctx, x, y, s=1.0, seed=110):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # thân giáp ván gỗ bo vai woodcut + gạch bóng + đinh tán dây thừng
    body = [(-28, -36), (-12, -40), (0, -28), (12, -40), (28, -36), (34, 0), (30, 28), (0, 32), (-30, 28), (-34, 0)]
    shape(ctx, body, K.mix("umber", "umber_dk", 0.30), "ink", 3.2, seed=seed, amp=0.9)
    hatch(ctx, [(-32, -32), (-2, -26), (-2, 30), (-28, 26)], angle=84, spacing=4.6, width=0.9, color="ink", seed=seed + 2, alpha=0.50)
    for lx in (-20, -7, 7, 20):
        brush(ctx, [(lx, -34 if abs(lx) > 10 else -26), (lx, 26)], 1.6, "ink", seed=seed + lx, amp=0.5, alpha=0.72, pass2=False)
    brush(ctx, [(-32, -2), (32, -2)], 5.8, "ink", seed=seed + 4, amp=0.4, pass2=False)
    brush(ctx, [(-32, -2), (32, -2)], 3.8, "paper_dk", seed=seed + 5, amp=0.4, pass2=False)
    blob(ctx, 0, -2, 6.0, "paper_lt", seed=seed + 6, alpha=0.9)
    outline(ctx, [(-4, -2), (4, -2)], 2.4, "ink", seed=seed + 7, closed=False, double=False)
    ctx.restore()


def football_helmet(ctx, x, y, s=1.0, seed=120):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # mũ da bầu tròn mịn pha trầm kiểu bóng bầu dục cổ điển
    dome = [(32 * math.cos(a), -8 + 28 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, dome, K.mix("skin_sh", "red_dk", 0.38), "ink", 3.4, seed=seed, amp=0.7)
    hatch(ctx, [(-30, -10), (4, 18), (-24, 14)], angle=40, spacing=4.4, width=0.9, color="ink", seed=seed + 6, alpha=0.50)
    # đường khâu sống mũ + highlight bóng + lỗ tai + đinh tán khung sắt
    brush(ctx, [(-4, -36), (2, -16), (0, 14)], 3.0, "paper_lt", seed=seed + 1, amp=0.4, pass2=False)
    blob(ctx, -12, -20, 10, "white", seed=seed + 2, alpha=0.22, sx=1.3, sy=0.7)
    blob(ctx, -4, -4, 4.2, "ink", seed=seed + 3, alpha=0.78)
    brush(ctx, [(12, -10), (36, -6), (34, 8), (10, 10)], 3.4, "ink", seed=seed + 4, amp=0.4, pass2=False)
    brush(ctx, [(14, 0), (35, 1)], 2.8, "ink", seed=seed + 5, amp=0.3, pass2=False)
    for ry in (-10, 10):
        blob(ctx, 13, ry, 2.0, "paper_sh", seed=seed + 20 + abs(ry))
    ctx.restore()


def eyebrella(ctx, x, y, s=1.0, t=0.0, seed=130):
    """Mũ Ô Mắt che mưa 100% — mái vòm cong mịn + múi dù woodcut + mắt tròn lồi."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # tay cầm gỗ ở dưới
    brush(ctx, [(0, 4), (0, 32)], 5.2, "umber_dk", seed=seed + 9, amp=0.4, pass2=False)
    brush(ctx, [(-18, 4), (-12, 24), (12, 24), (18, 4)], 2.4, "ink", seed=seed + 4, amp=0.4, pass2=False)
    # vòm ô cong mượt 16 điểm + mép vỏ sò + hatch múi phải
    canopy = [(-74 * math.cos(i / 16 * math.pi), 6 - 52 * math.sin(i / 16 * math.pi)) for i in range(17)]
    canopy += [(52, -2), (28, 7), (0, -2), (-28, 7), (-52, -2)]
    shape(ctx, canopy, K.mix("cream", "paper_sh", 0.25), "ink", 3.4, seed=seed, amp=0.8)
    hatch(ctx, [(12, -46), (68, 2), (22, 4)], angle=46, spacing=4.6, width=0.9, color="ink", seed=seed + 10, alpha=0.42)
    brush(ctx, [(-64, 0), (-36, -34), (-6, -44)], 1.4, "paper_lt", seed=seed + 11, alpha=0.58, pass2=False)
    for tx in (-48, -22, 22, 48):
        brush(ctx, [(0, -45), (tx * 0.85, -18), (tx, 4)], 1.8, "ink_soft", seed=seed + 20 + tx, amp=0.4, alpha=0.62, pass2=False)
    # con mắt tròn lồi có mí
    look_x = math.sin(t * 1.5) * 4.5
    blob(ctx, 0, -20, 17, "white", seed=seed + 1, sx=1.28, sy=0.86)
    outline(ctx, [(22 * math.cos(a), -20 + 14 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]], 2.8, "ink", seed=seed + 5, closed=True, double=False)
    blob(ctx, look_x, -20, 8.8, K.mix("red", "ink", 0.14), seed=seed + 2)
    blob(ctx, look_x, -20, 4.4, "ink", seed=seed + 3)
    blob(ctx, look_x - 3, -23, 2.5, "white", seed=seed + 6, alpha=0.9)
    ctx.restore()


def pan_flute(ctx, x, y, s=1.0, t=0.0, seed=140):
    """Sáo Ngủ 5 ống tre bậc thang."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    bc = K.mix("sage", "umber_dk", 0.34)
    for i in range(5):
        px = -20 + i * 10
        h = 56 - i * 8
        tube = [(px - 4, -h / 2), (px + 4, -h / 2), (px + 4, h / 2), (px - 4, h / 2)]
        shape(ctx, tube, bc, "ink", 2.2, seed=seed + i, smooth=False)
        hatch(ctx, [(px, -h / 2 + 2), (px + 4, h / 2 - 2), (px, h / 2 - 2)], angle=86, spacing=3.8, width=0.9, color="ink", seed=seed + 20 + i, alpha=0.5)
        brush(ctx, [(px - 2, -h / 2 + 4), (px - 2, h / 2 - 4)], 1.0, "paper_lt", seed=seed + 30 + i, alpha=0.45, pass2=False)
    brush(ctx, [(-28, -4), (28, -6)], 5.0, "umber_dk", seed=seed + 10, amp=0.5, pass2=False)
    brush(ctx, [(-28, 8), (28, 6)], 4.0, "umber_dk", seed=seed + 11, amp=0.5, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 12. CỘT THU LÔI & Ô ĐẤT
def lightning_rod(ctx, x, y, s=1.0, t=0.0, charged=0.0, seed=150):
    """Cột thu lôi sắt đen quấn dây đồng, sứ cách điện, chóp 3 mấu & quả cầu sét."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 8, 30, 10, 0.24)
    stone = K.mix("paper_sh", "ink_mist", 0.32)
    base = [(-22, 6), (22, 6), (18, -10), (-18, -10)]
    shape(ctx, base, stone, "ink", 2.6, seed=seed, amp=0.8, smooth=False)
    hatch(ctx, [(0, -9), (17, 5), (0, 5)], angle=45, spacing=4.2, width=1.0, color="ink", seed=seed + 2, alpha=0.54)
    brush(ctx, [(-16, -8), (-2, -9)], 1.2, "paper_lt", seed=seed + 3, alpha=0.66, pass2=False)
    top = [(-14, -10), (14, -10), (11, -24), (-11, -24)]
    shape(ctx, top, K.mix("paper_sh", "ink_fade", 0.34), "ink", 2.4, seed=seed + 4, amp=0.7, smooth=False)
    hatch(ctx, [(0, -23), (11, -11), (0, -11)], angle=48, spacing=4.0, width=0.9, color="ink", seed=seed + 5, alpha=0.52)
    iron = K.mix("ink_fade", "ink", 0.30)
    brush(ctx, [(-1, -24), (-2, -112), (0, -170)], 8.0, "ink", seed=seed + 6, amp=0.6, pass2=False)
    brush(ctx, [(-1, -24), (-2, -112), (0, -170)], 4.6, iron, seed=seed + 6, amp=0.5, pass2=False)
    brush(ctx, [(1.4, -28), (0.6, -112), (1.4, -166)], 1.2, "paper_sh", seed=seed + 7, alpha=0.62, pass2=False)
    for k in range(9):
        yy = -34 - k * 12
        brush(ctx, [(-4, yy), (4, yy - 4)], 1.5, K.mix("umber_lt", "fire", 0.34), seed=seed + 10 + k, alpha=0.8, pass2=False)
    for yy in (-96, -116):
        ins = [(-9, yy), (9, yy), (7, yy - 7), (-7, yy - 7)]
        shape(ctx, ins, K.mix("paper_lt", "paper_sh", 0.25), "ink", 2.0, seed=seed + 20 + yy, amp=0.4, smooth=False)
        hatch(ctx, [(0, yy - 6), (7, yy - 1), (0, yy - 1)], angle=50, spacing=4.0, width=0.9, color="ink", seed=seed + 22 + yy, alpha=0.46)
    copper = K.mix("umber_lt", "fire", 0.38)
    for dx, ty in ((-16, -158), (16, -158), (0, -180)):
        brush(ctx, [(0, -150), (dx * 0.55, -168), (dx, ty)], 4.2, "ink", seed=seed + 30 + dx, amp=0.4, taper_end=0.35, pass2=False)
        brush(ctx, [(0, -150), (dx * 0.55, -168), (dx, ty)], 2.2, copper, seed=seed + 30 + dx, amp=0.3, taper_end=0.35, pass2=False)
    orb_c = "white" if charged > 0.2 else K.mix("paper_sh", "paper_lt", 0.4)
    blob(ctx, 0, -180, 9.2, orb_c, seed=seed + 40)
    outline(ctx, [(9.2 * math.cos(a), -180 + 9.2 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 1.9, "ink", seed=seed + 41, closed=True, double=False)
    blob(ctx, -3, -183, 3.0, "white", seed=seed + 42, alpha=0.62)
    if charged > 0.05:
        c_glow = K.mix("fire_lt", "white", 0.45)
        glow(ctx, 0, -180, 46, c_glow, 0.48 * charged * (0.8 + 0.2 * math.sin(t * 22)), additive=True)
        for k in range(2):
            pts = [(0, -188), (-9 + k * 16, -200), (-3 + k * 5, -210), (7 - k * 12, -224)]
            brush(ctx, pts, 1.8, c_glow, seed=seed + 50 + k, amp=1.2, alpha=0.75 * min(1.0, charged), pass2=False)
    ctx.restore()


def farm_plot(ctx, x, y, s=1.0, t=0.0, stage="giant_potato", seed=160):
    """Ô đất vuông phối cảnh xiên. stage: empty | sprout | giant_potato."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 10, 104, 28, 0.24)
    side_c = K.mix("umber_dk", "ink", 0.28)
    tile = [(-94, 2), (-58, -42), (58, -42), (94, 2), (0, 38)]
    shape(ctx, tile, side_c, "ink", 3.2, seed=seed, amp=1.1)
    top = [(-78, -2), (-50, -34), (50, -34), (78, -2), (0, 26)]
    shape(ctx, top, K.mix("umber", "umber_dk", 0.38), "ink", 2.0, seed=seed + 1, amp=0.8)
    hatch(ctx, top, angle=14, spacing=5.6, width=1.0, color="ink", seed=seed + 2, alpha=0.46, amp=0.5)
    for k, yy in enumerate((-22, -9, 4, 17)):
        w = 52 - abs(k - 1.5) * 7
        brush(ctx, [(-w, yy - 2), (0, yy + 10), (w, yy - 2)], 2.0, "ink", seed=seed + 10 + k, alpha=0.56, pass2=False)
        brush(ctx, [(-w + 7, yy - 4), (0, yy + 7.2), (w - 7, yy - 4)], 1.3, K.mix("umber_lt", "umber", 0.4), seed=seed + 20 + k, alpha=0.55, pass2=False)
    for k, (dx, dy, rr) in enumerate(((-56, 8, 3.2), (44, 11, 3.0), (-24, 22, 2.6), (64, -4, 2.4), (-66, -10, 2.2), (12, -30, 2.4))):
        blob(ctx, dx, dy, rr, K.mix("umber_dk", "ink", 0.25), seed=seed + 30 + k, alpha=0.8, points=6)
    if stage == "sprout":
        for i, (hx, hy) in enumerate(((-34, -16), (-10, -22), (16, -17), (34, -9), (-20, 2), (8, 3), (28, 8))):
            sd = seed + 40 + i
            brush(ctx, [(hx, hy), (hx - 2, hy - 15)], 2.4, "ink", seed=sd, amp=0.4, pass2=False)
            brush(ctx, [(hx, hy), (hx - 2, hy - 15)], 1.3, "sage_dk", seed=sd, amp=0.3, pass2=False)
            lf1 = [(hx - 2, hy - 14), (hx - 13, hy - 20), (hx - 11, hy - 10)]
            lf2 = [(hx - 2, hy - 14), (hx + 10, hy - 22), (hx + 8, hy - 11)]
            shape(ctx, lf1, K.mix("sage", "ink", 0.25), "ink", 1.6, seed=sd + 1, amp=0.5, smooth=False)
            shape(ctx, lf2, K.mix("sage", "sage_dk", 0.35), "ink", 1.6, seed=sd + 2, amp=0.5, smooth=False)
            brush(ctx, [lf1[0], ((lf1[1][0] + lf1[0][0]) / 2, (lf1[1][1] + lf1[0][1]) / 2)], 0.9, "paper_lt", seed=sd + 3, alpha=0.55, pass2=False)
    elif stage == "giant_potato":
        for k, (bx, by, cx, cy) in enumerate(((-10, -70, -40, -96), (6, -74, 34, -104), (0, -84, 2, -116))):
            sd = seed + 60 + k
            brush(ctx, [(bx, by), ((bx + cx) / 2, by - 16), (cx, cy)], 3.6, "ink", seed=sd, amp=0.7, pass2=False)
            brush(ctx, [(bx, by), ((bx + cx) / 2, by - 16), (cx, cy)], 2.0, "sage_dk", seed=sd, amp=0.6, pass2=False)
            leaf = [(cx, cy), (cx - 16, cy - 4), (cx - 12, cy + 12), (cx + 2, cy + 6)]
            shape(ctx, leaf, K.mix("sage", "sage_dk", 0.35), "ink", 2.0, seed=sd + 1, amp=0.7)
            hatch(ctx, [(cx - 12, cy + 2), (cx, cy + 6), (cx - 8, cy + 10)], angle=40, spacing=4.2, width=0.9, color="ink", seed=sd + 2, alpha=0.48)
            brush(ctx, [(cx, cy), (cx - 10, cy + 2)], 1.0, "paper_lt", seed=sd + 3, alpha=0.55, pass2=False)
        g = [(-46, -4), (-55, -46), (-34, -86), (4, -98), (38, -78), (52, -42), (44, -2), (12, 14), (-20, 12)]
        shape(ctx, g, K.mix("paper_dk", "umber_lt", 0.26), "ink", 3.4, seed=seed + 80, amp=1.2)
        fill_shape(ctx, [(-44, -6), (-49, -44), (-30, -78), (-12, -60), (-29, -30), (-11, 8), (-30, 10)], K.mix("umber", "umber_dk", 0.42), seed=seed + 81, amp=0.7, alpha=0.55)
        hatch(ctx, [(8, -92), (42, -72), (48, -40), (36, -4), (8, 10), (22, -36)], angle=38, spacing=4.6, width=1.0, color="ink", seed=seed + 82, alpha=0.55)
        for k, (ox, oy, rr) in enumerate(((-18, -55, 4.2), (15, -40, 3.6), (-3, -23, 3.8), (28, -63, 2.8))):
            blob(ctx, ox, oy, rr, "ink", seed=seed + 84 + k, alpha=0.72)
            brush(ctx, [(ox - rr, oy - rr * 0.7), (ox + rr * 0.8, oy - rr * 0.9)], 1.0, "umber_dk", seed=seed + 88 + k, alpha=0.6, pass2=False)
        brush(ctx, [(-42, -42), (-26, -78), (2, -92)], 1.4, "paper_lt", seed=seed + 92, alpha=0.68, pass2=False)
        blob(ctx, -22, -68, 12, "white", seed=seed + 93, alpha=0.22, sx=1.4, sy=0.7)
    ctx.restore()


# ---------------------------------------------------------------- 13. HÒM SỐNG 9 Ô (CHESTER)
def chester(ctx, x, y, s=1.0, t=0.0, open_=0.0, seed=170):
    hop = abs(math.sin(t * 4.5 + seed)) * -10.0
    ctx.save(); ctx.translate(x, y + hop); ctx.scale(s, s)
    _shadow(ctx, 0, 10 - hop, 42, 13, 0.22)
    fur = K.mix("fire_dk", "umber_dk", 0.56)
    # chân mẩu bo tròn
    for lx in (-22, -7, 9, 23):
        blob(ctx, lx, 6, 7.2, "umber_dk", seed=seed + lx, sx=0.9, sy=1.15)
        outline(ctx, [(lx + 6.5 * math.cos(a), 6 + 8 * math.sin(a)) for a in [i / 10 * TAU for i in range(10)]], 2.2, "ink", seed=seed + lx + 50, closed=True, double=False)
    # thân lông bầu tròn xù woodcut
    body = [(42 * math.cos(a) * (1.0 + 0.06 * math.sin(a * 7)), -28 + 30 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, body, fur, "ink", 3.4, seed=seed + 10, amp=1.0)
    hatch(ctx, [(-40, -28), (-2, 2), (-34, 0)], angle=44, spacing=4.6, width=1.0, color="ink", seed=seed + 11, alpha=0.54)
    # miệng mở có răng trắng + lưỡi hồng thò ra!
    if open_ > 0.05:
        mh = 26 * open_
        mouth = [(-30, -34), (30, -34), (24, -34 + mh), (-24, -34 + mh)]
        shape(ctx, mouth, "red_dk", "ink", 2.6, seed=seed + 12)
        for tx in (-18, -6, 6, 18):
            shape(ctx, [(tx - 4, -34), (tx, -34 + 8 * open_), (tx + 4, -34)], "white", "ink", 1.4, seed=seed + 14 + tx, smooth=False)
        blob(ctx, 2, -32 + mh * 0.72, 13, K.mix("red", "paper_lt", 0.35), seed=seed + 16, sx=1.2, sy=0.55)
    # nắp vòm lông + 2 sừng cụt cong (gắn bản lề sát lưng trái)
    ctx.save(); ctx.translate(-34, -36); ctx.rotate(-open_ * 0.44); ctx.translate(34, 36)
    lid = [(-38 * math.cos(i / 14 * math.pi), -38 - 25 * math.sin(i / 14 * math.pi)) for i in range(15)]
    lid += [(38, -34), (0, -30), (-38, -34)]
    shape(ctx, lid, fur, "ink", 3.2, seed=seed + 20, amp=1.0)
    hatch(ctx, [(-34, -36), (-6, -60), (-6, -33)], angle=50, spacing=4.6, width=0.9, color="ink", seed=seed + 22, alpha=0.45)
    brush(ctx, [(-22, -52), (0, -60), (24, -54)], 1.4, "paper_lt", seed=seed + 23, alpha=0.42, pass2=False)
    for sx, tilt in ((-20, -0.35), (20, 0.35)):
        ctx.save(); ctx.translate(sx, -58); ctx.rotate(tilt)
        shape(ctx, [(-7, 2), (0, -24), (7, 2)], "cream", "ink", 2.6, seed=seed + 30 + sx)
        ctx.restore()
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- 14. BÒ LÔNG RẬM & ĐÍT ĐỎ (BEEFALO)
def beefalo(ctx, x, y, s=1.0, t=0.0, facing=1, in_heat=False, sleeping=False, shaved=False, seed=180):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 14, 80, 22, 0.24)
    # 4 chân chắc + móng guốc tối
    for lx in (-44, -22, 22, 44):
        shape(ctx, [(lx - 8, -32), (lx + 8, -32), (lx + 6, 10), (lx - 6, 10)], "ink_soft", "ink", 2.6, seed=seed + lx, amp=0.7)
        blob(ctx, lx, 10, 6.5, "ink", seed=seed + lx + 30, sx=1.15, sy=0.6)
    # đuôi nhỏ
    brush(ctx, [(-64, -56), (-80, -38), (-78, -22)], 5.5, "umber_dk", seed=seed + 2, amp=0.8, pass2=False)
    # mông đít đỏ (mùa động dục!)
    if in_heat:
        pulse = 0.78 + 0.22 * math.sin(t * 9)
        glow(ctx, -60, -48, 48, "red", 0.38 * pulse, additive=True)
        blob(ctx, -60, -48, 19, "red", seed=seed + 5, alpha=0.95)
    # thân lông xù tròn gù (24 điểm gợn lông!) woodcut
    body_c = "skin_sh" if shaved else K.mix("umber_dk", "ink", 0.22)
    body = []
    for i in range(24):
        a = i / 24.0 * TAU
        tuft = (1.0 + 0.11 * math.sin(i * 2.6)) if not shaved else 1.0
        ry = 48 + (10 if math.sin(a) < 0 else 0)  # gù lưng cao hơn
        body.append((66 * math.cos(a) * tuft, -58 + ry * math.sin(a) * tuft))
    shape(ctx, body, body_c, "ink", 3.6, seed=seed + 10, amp=1.4 if not shaved else 0.7)
    if not shaved:
        hatch(ctx, [(-64, -64), (18, -12), (-54, -14)], angle=50, spacing=4.8, width=1.1, color="ink", seed=seed + 11, alpha=0.58)
        for fx, fy in ((-30, -86), (-6, -92), (18, -88), (-34, -52), (-8, -56), (18, -52)):
            brush(ctx, [(fx, fy), (fx - 8, fy + 14)], 2.0, "ink", seed=seed + fx + fy, alpha=0.52, pass2=False)
        brush(ctx, [(-28, -98), (10, -108), (44, -96)], 1.7, "umber_lt", seed=seed + 12, alpha=0.7, pass2=False)
        blob(ctx, -6, -86, 13, "white", seed=seed + 13, alpha=0.14, sx=1.6, sy=0.55)
    # đầu rủ lông che mắt + mõm tròn + 2 sừng dày cong có viền mực
    dy = 16 if sleeping else 0
    head = [(72 + 28 * math.cos(a), -64 + dy + 32 * math.sin(a) * (1.12 if a < math.pi else 0.95)) for a in [i / 18 * TAU for i in range(18)]]
    shape(ctx, head, K.mix("umber_dk", "ink", 0.24), "ink", 3.4, seed=seed + 20, amp=1.2)
    bangs = [(46, -86 + dy), (62, -98 + dy), (88, -90 + dy), (92, -64 + dy), (76, -54 + dy), (62, -62 + dy), (48, -58 + dy)]
    shape(ctx, bangs, "ink_soft", "ink", 2.8, seed=seed + 23, amp=1.0)
    hatch(ctx, [(48, -82 + dy), (72, -60 + dy), (48, -60 + dy)], angle=56, spacing=4.4, width=0.9, color="ink", seed=seed + 27, alpha=0.50)
    blob(ctx, 84, -44 + dy, 12, "skin_sh", seed=seed + 24, sx=1.1, sy=0.85)
    blob(ctx, 89, -46 + dy, 2.4, "ink", seed=seed + 25)
    brush(ctx, [(54, -92 + dy), (32, -118 + dy), (46, -142 + dy)], 13.5, "ink", seed=seed + 21, amp=0.9, taper_start=1.0, taper_end=0.22, pass2=False)
    brush(ctx, [(54, -92 + dy), (32, -118 + dy), (46, -142 + dy)], 8.5, "paper_sh", seed=seed + 21, amp=0.8, taper_start=1.0, taper_end=0.22, pass2=False)
    brush(ctx, [(74, -90 + dy), (96, -116 + dy), (82, -140 + dy)], 13.5, "ink", seed=seed + 22, amp=0.9, taper_start=1.0, taper_end=0.22, pass2=False)
    brush(ctx, [(74, -90 + dy), (96, -116 + dy), (82, -140 + dy)], 8.5, "paper_sh", seed=seed + 22, amp=0.8, taper_start=1.0, taper_end=0.22, pass2=False)
    if sleeping:
        brush(ctx, [(62, -60 + dy), (78, -58 + dy)], 3.2, "cream", seed=seed + 26, amp=0.3, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 15. CHÓ SĂN / BĂNG / LỬA (HOUND)
def hound(ctx, x, y, s=1.0, t=0.0, facing=1, variant="normal", lunge=0.0, seed=190):
    """Chó săn lưng gai, nước dãi, mắt rực; variant: normal | ice | fire."""
    ctx.save(); ctx.translate(x + lunge * 16 * facing, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 12, 60, 15, 0.26)
    c_map = {"normal": K.mix("ink_soft", "umber_dk", 0.32), "ice": K.mix("dusk", "white", 0.42), "fire": K.mix("red_dk", "ink", 0.22)}
    c = c_map.get(variant, K.mix("ink_soft", "umber_dk", 0.32))
    c_dk = K.mix(c, "ink", 0.42)
    c_lt = K.mix(c, "paper_sh", 0.42)
    if variant == "fire":
        glow(ctx, 0, -40, 78, "fire", 0.34 + 0.1 * math.sin(t * 14), additive=True)
    elif variant == "ice":
        glow(ctx, 0, -40, 74, K.mix("white", "dusk", 0.5), 0.30 + 0.07 * math.sin(t * 10), additive=True)
    # 4 chân có khớp đùi/cẳng, viền mực ngoài dày
    stride = math.sin(t * 12 + seed) * 12
    for lx, ph in ((-36, stride), (-20, -stride), (18, -stride), (36, stride)):
        leg = [(lx, -30), (lx - 6 + ph * 0.25, -10), (lx + ph * 0.5, 8)]
        brush(ctx, leg, 8.6, "ink", seed=seed + lx, amp=0.5, taper_start=1.05, taper_end=0.62, pass2=False)
        brush(ctx, leg, 5.4, c, seed=seed + lx, amp=0.4, taper_start=1.0, taper_end=0.55, pass2=False)
        for j, dx in enumerate((-4, 0, 4)):
            brush(ctx, [(lx + ph * 0.5 + dx * 0.6, 9), (lx + ph * 0.5 + dx, 15)], 2.0, "ink", seed=seed + lx + 60 + j, alpha=0.85, pass2=False)
    # đuôi xù vểnh có chóp sáng
    tail = [(-44, -40), (-62, -54), (-72, -76)]
    brush(ctx, tail, 8.0, "ink", seed=seed + 12, amp=0.8, taper_start=1.0, taper_end=0.2, pass2=False)
    brush(ctx, tail, 5.0, c, seed=seed + 12, amp=0.7, taper_start=1.0, taper_end=0.2, pass2=False)
    # thân hóp bụng + gai lưng
    body = [(-48, -38), (-36, -54), (-14, -56), (0, -68), (10, -56), (24, -68), (38, -56), (50, -52),
            (48, -28), (24, -20), (0, -28), (-26, -20), (-46, -26)]
    shape(ctx, body, c, "ink", 3.2, seed=seed + 10, amp=0.8)
    # bóng bụng + gạch bóng + lông lưng sáng
    fill_shape(ctx, [(-40, -30), (0, -26), (44, -32), (42, -24), (22, -18), (0, -25), (-26, -18), (-42, -24)], c_dk, seed=seed + 11, amp=0.7, alpha=0.55)
    hatch(ctx, [(-42, -38), (40, -28), (20, -23), (-28, -24)], angle=42, spacing=4.4, width=1.0, color="ink", seed=seed + 15, alpha=0.52)
    for j, (rx, ry) in enumerate(((-32, -50), (-20, -54), (-8, -58), (4, -64), (16, -62), (28, -58))):
        brush(ctx, [(rx, ry), (rx + 6, ry - 8)], 2.2, "ink", seed=seed + 30 + j, taper_end=0.2, pass2=False)
        brush(ctx, [(rx + 0.8, ry - 1), (rx + 5, ry - 7)], 1.2, c_lt, seed=seed + 36 + j, alpha=0.75, pass2=False)
    brush(ctx, [(-34, -48), (-10, -54), (16, -58), (38, -52)], 1.4, c_lt, seed=seed + 42, alpha=0.65, pass2=False)
    # sườn show xương từng khúc
    for j, rx in enumerate((-22, -10, 2, 14)):
        brush(ctx, [(rx, -44), (rx - 3, -32)], 1.3, K.mix("paper_sh", "umber_lt", 0.3), seed=seed + 44 + j, alpha=0.55, pass2=False)
    # vòng cổ gai
    collar = [(26, -62), (36, -44)]
    brush(ctx, collar, 4.2, "ink", seed=seed + 48, amp=0.3, pass2=False)
    brush(ctx, collar, 2.0, K.mix("umber_lt", "fire", 0.3), seed=seed + 48, amp=0.3, pass2=False)
    for j, (sx, sy) in enumerate(((26, -60), (32, -52), (38, -44))):
        shape(ctx, [(sx - 3, sy), (sx + 5, sy - 2), (sx + 1, sy + 7)], "paper_lt", "ink", 1.4, seed=seed + 50 + j, smooth=False)
    # đầu nhọn + tai + mõm há nanh + lưỡi
    ear = [(34, -58), (24, -82), (44, -66)]
    shape(ctx, ear, c, "ink", 2.8, seed=seed + 18, smooth=False)
    shape(ctx, [(33, -64), (29, -76), (38, -68)], K.mix("red_dk", "ink", 0.3), "ink", 1.2, seed=seed + 19, smooth=False)
    jaw_open = 4 + 2.5 * math.sin(t * 9 + seed)
    upper = [(34, -56), (54, -66), (76, -58), (92, -46), (74, -44), (54, -44)]
    lower = [(44, -36), (64, -34 + jaw_open), (80, -30 + jaw_open), (68, -42)]
    shape(ctx, lower, K.mix(c, "red_dk", 0.25), "ink", 2.6, seed=seed + 21, amp=0.5, smooth=False)
    shape(ctx, upper, c, "ink", 3.0, seed=seed + 20, amp=0.7, smooth=False)
    hatch(ctx, [(44, -58), (86, -48), (58, -45)], angle=40, spacing=4.2, width=0.9, color="ink", seed=seed + 22, alpha=0.46)
    for j, (tx, ty) in enumerate(((56, -45), (64, -44), (72, -44))):
        shape(ctx, [(tx - 3.5, ty), (tx, ty + 8), (tx + 3.5, ty)], "white", "ink", 1.3, seed=seed + 23 + j, smooth=False)
    shape(ctx, [(74, -36 + jaw_open), (74, -28 + jaw_open), (80, -35 + jaw_open)], "white", "ink", 1.2, seed=seed + 27, smooth=False)
    blob(ctx, 64, -36, 6.5, K.mix("red_dk", "red", 0.4), seed=seed + 28, sx=1.5, sy=0.55, alpha=0.9)
    # mắt rực + đồng tử + lông mày dữ
    eye_c = "fire_lt" if variant == "fire" else ("white" if variant == "ice" else "fire")
    blob(ctx, 52, -55, 4.8, eye_c, seed=seed + 25)
    blob(ctx, 53.4, -55, 2.0, "ink", seed=seed + 26)
    brush(ctx, [(44, -61), (55, -59), (60, -54)], 2.4, "ink", seed=seed + 29, alpha=0.85, pass2=False)
    blob(ctx, 82, -52, 3.4, "ink", seed=seed + 31)
    blob(ctx, 81, -53, 1.1, "paper_lt", seed=seed + 32, alpha=0.65)
    # nước dãi nhỏ giọt animation
    for j in range(2):
        u = (t * 0.8 + j * 0.5) % 1.0
        blob(ctx, 62 + j * 12, -38 + u * 16, 1.8 * (1 - u * 0.5), "paper_lt", seed=seed + 33 + j, alpha=(1 - u) * 0.7, sy=1.5)
    ctx.restore()


# ---------------------------------------------------------------- QA contact sheets
if __name__ == "__main__":
    import tempfile
    out_dir = os.path.join(tempfile.gettempdir(), "kb_qa")
    os.makedirs(out_dir, exist_ok=True)
    # Sheet 1: base structures & tools
    s1, c1 = K.new_frame("paper")
    cells1 = [
        ("fire_pit (warm)", lambda c, x, y: fire_pit(c, x, y, 1.35, 0.4, True, 0.9, False)),
        ("fire_pit (cold)", lambda c, x, y: fire_pit(c, x, y, 1.35, 0.4, True, 0.9, True)),
        ("crock_pot (cooking)", lambda c, x, y: crock_pot(c, x, y, 1.35, 0.3, "cooking")),
        ("crock_pot (burnt)", lambda c, x, y: crock_pot(c, x, y, 1.35, 0.3, "burnt")),
        ("ice_box (open)", lambda c, x, y: ice_box(c, x, y, 1.5, 0.4, 1.0)),
        ("drying_rack (meat)", lambda c, x, y: drying_rack(c, x, y, 1.35, 0.5, "normal")),
        ("birdcage (red)", lambda c, x, y: birdcage(c, x, y, 1.4, 0.4, "red")),
        ("tent (lit)", lambda c, x, y: tent(c, x, y, 1.15, 0.4, 0.9)),
        ("pig_house (lit)", lambda c, x, y: pig_house(c, x, y, 1.1, 0.4, True)),
    ]
    for i, (lbl, fn) in enumerate(cells1):
        cx = 180 + (i % 3) * 360; cy = 440 + (i // 3) * 580
        fn(c1, cx, cy)
        K.draw_text(c1, lbl, cx, cy + 70, K.FONT_SANS, 26, "ink", "cm")
    K.apply_paper(c1, 0.35)
    K.save_png(s1, os.path.join(out_dir, "props_dst_lib_qa1.png"))

    # Sheet 2: creatures, gear, dishes, farm & lightning
    s2, c2 = K.new_frame("paper")
    cells2 = [
        ("beehive", lambda c, x, y: beehive(c, x, y, 1.4, 0.4)),
        ("thermal (-1/0/+1)", lambda c, x, y: (thermal_stone(c, x - 90, y, 1.15, 0.4, -1.0), thermal_stone(c, x, y, 1.15, 0.4, 0.0), thermal_stone(c, x + 90, y, 1.15, 0.4, 1.0))),
        ("dishes", lambda c, x, y: (dish_icon(c, x - 95, y - 35, 1.0, "meatballs"), dish_icon(c, x + 5, y - 35, 1.0, "pierogi"), dish_icon(c, x + 100, y - 35, 1.0, "dragonpie"), dish_icon(c, x - 50, y + 45, 1.0, "taffy"), dish_icon(c, x + 55, y + 45, 1.0, "meaty_stew"))),
        ("gear (suit/helm/flute)", lambda c, x, y: (log_suit(c, x - 90, y - 20, 1.25), football_helmet(c, x + 5, y - 20, 1.25), pan_flute(c, x + 95, y - 20, 1.35))),
        ("eyebrella", lambda c, x, y: eyebrella(c, x, y - 20, 1.55, 0.5)),
        ("lightning_rod + farm", lambda c, x, y: (lightning_rod(c, x - 90, y + 10, 1.0, 0.4, 0.9), farm_plot(c, x + 55, y + 10, 1.0, 0.4, "giant_potato"))),
        ("chester (open)", lambda c, x, y: chester(c, x, y, 1.7, 0.3, 0.85)),
        ("beefalo (in_heat!)", lambda c, x, y: beefalo(c, x, y, 1.35, 0.4, 1, True, False, False)),
        ("hounds (n/ice/fire)", lambda c, x, y: (hound(c, x - 80, y - 60, 0.95, 0.3, 1, "normal"), hound(c, x + 55, y - 20, 0.95, 0.5, -1, "ice"), hound(c, x - 10, y + 40, 1.05, 0.7, 1, "fire"))),
    ]
    for i, (lbl, fn) in enumerate(cells2):
        cx = 180 + (i % 3) * 360; cy = 440 + (i // 3) * 580
        fn(c2, cx, cy)
        K.draw_text(c2, lbl, cx, cy + 120, K.FONT_SANS, 26, "ink", "cm")
    K.apply_paper(c2, 0.35)
    K.save_png(s2, os.path.join(out_dir, "props_dst_lib_qa2.png"))
    print("Saved QA sheets to", out_dir)

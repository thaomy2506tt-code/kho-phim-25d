# -*- coding: utf-8 -*-
"""props_dst_bosses — Thư viện 12 Boss, Sinh vật lớn & Công trình nâng cao (Tập 06 → Tập 50).

Bám đúng bản vẽ đã kiểm chứng từ 75 frame YouTube thật (01-y-tuong/dst-kb/09-so-do-ve-pycairo-tu-frame-that.md):
  - 100% nguyên bản Xứ Mực (nét mực run tay, hatch, glow, bóng tiếp đất).
  - Chỉ dùng khóa màu hợp lệ trong inkcore.PAL + mix().

Chạy trực tiếp file để xuất bảng QA vào $TMPDIR/kb_qa/props_dst_bosses_qa.png.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07-render"))
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, hatch, blob, glow, PAL
import cairo

TAU = math.tau


def _shadow(ctx, x, y, rx, ry, a=0.24):
    """Bóng tiếp đất mềm RadialGradient chuẩn Tập 01 & 02."""
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, ry / max(1e-3, rx))
    g = cairo.RadialGradient(0, 0, 0, 0, 0, rx)
    g.add_color_stop_rgba(0, 0.09, 0.08, 0.07, a)
    g.add_color_stop_rgba(0.68, 0.09, 0.08, 0.07, a * 0.52)
    g.add_color_stop_rgba(1, 0.09, 0.08, 0.07, 0.0)
    ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU); ctx.set_source(g); ctx.fill(); ctx.restore()


# ---------------------------------------------------------------- 1. HEO SÓI (WEREPIG)
def werepig(ctx, x, y, s=1.0, t=0.0, facing=1, lunge=0.0, seed=210):
    """Heo sói lưng gù lông rậm, nanh trắng, mắt trăng bạc sáng."""
    ctx.save(); ctx.translate(x + lunge * 16 * facing, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 10, 56, 17, 0.27)
    bob = math.sin(t * 8 + seed) * 1.6
    c = K.mix("dusk_dk", "ink_soft", 0.52)
    c_dk = K.mix(c, "ink", 0.42)
    c_lt = K.mix(c, "paper_sh", 0.34)
    # 2 chân sau vững có guốc
    for lx, ph in ((-22, 0.0), (16, 1.2)):
        sw = math.sin(t * 10 + ph) * 6
        leg = [(lx, -26), (lx + 3 + sw * 0.4, -8), (lx + sw, 8)]
        brush(ctx, leg, 13.0, "ink", seed=seed + lx, amp=0.7, pass2=False)
        brush(ctx, leg, 8.2, c, seed=seed + lx, amp=0.6, pass2=False)
        blob(ctx, lx + sw, 9, 7.0, "ink", seed=seed + lx + 30, sx=1.2, sy=0.55)
    # thân lông gù có mấu lông lưng
    body = [(46 * math.cos(a) * (1.04 if math.sin(a) < 0 else 0.94), -56 + bob + 42 * math.sin(a) * (1.0 + 0.07 * math.sin(a * 9))) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, body, c, "ink", 3.4, seed=seed + 10, amp=1.2)
    fill_shape(ctx, [(-40, -44 + bob), (0, -20 + bob), (38, -44 + bob), (32, -24 + bob), (0, -14 + bob), (-34, -24 + bob)], c_dk, seed=seed + 11, amp=0.8, alpha=0.6)
    hatch(ctx, [(-42, -64 + bob), (0, -20 + bob), (-36, -22 + bob)], angle=46, spacing=4.6, width=1.0, color="ink", seed=seed + 12, alpha=0.58)
    hatch(ctx, [(14, -86 + bob), (40, -50 + bob), (18, -44 + bob)], angle=54, spacing=4.8, width=0.9, color="ink", seed=seed + 13, alpha=0.46)
    brush(ctx, [(-26, -86 + bob), (0, -96 + bob), (26, -86 + bob)], 1.7, c_lt, seed=seed + 32, alpha=0.7, pass2=False)
    blob(ctx, -6, -82 + bob, 14, "white", seed=seed + 33, alpha=0.14, sx=1.5, sy=0.55)
    for j, (fx, fy) in enumerate(((-18, -76), (-2, -82), (12, -72), (-20, -52), (2, -50), (16, -48), (-8, -36))):
        brush(ctx, [(fx, fy + bob), (fx - 6, fy + 12 + bob)], 1.8, "ink", seed=seed + 40 + j, alpha=0.55, pass2=False)
        brush(ctx, [(fx + 1.5, fy + bob + 1), (fx - 3, fy + 9 + bob)], 1.0, c_lt, seed=seed + 48 + j, alpha=0.55, pass2=False)
    # gai lưng đen nhọn
    for j, (sx, sy) in enumerate(((-28, -86), (-12, -94), (4, -96), (18, -90), (30, -80))):
        shape(ctx, [(sx - 5, sy + bob), (sx + 2, sy - 15 + bob), (sx + 6, sy + bob + 3)], "ink_soft", "ink", 2.0, seed=seed + 60 + j, smooth=False)
    # tay vồ vuốt nhọn có viền mực
    arm = [(24, -64 + bob), (62, -52 + bob), (78, -32 + bob)]
    brush(ctx, arm, 14.0, "ink", seed=seed + 15, amp=0.9, pass2=False)
    brush(ctx, arm, 8.6, c, seed=seed + 15, amp=0.7, pass2=False)
    brush(ctx, [(30, -68 + bob), (60, -58 + bob)], 1.5, c_lt, seed=seed + 17, alpha=0.65, pass2=False)
    for cl in (-6, 2, 10):
        claw = [(76, -32 + bob), (88 + cl, -16 + bob)]
        brush(ctx, claw, 5.8, "ink", seed=seed + 16 + cl, taper_end=0.1, pass2=False)
        brush(ctx, claw, 3.0, "paper_lt", seed=seed + 16 + cl, taper_end=0.1, pass2=False)
    # tai nhọn có lòng đỏ sẫm
    for ex, ey, tw, tx, ty in ((-10, -90, -2, -10, -120), (34, -88, 24, 42, -116)):
        shape(ctx, [(ex + bob * 0.2, ey + bob), (tx, ty + bob), (tw + 10, ey + 2 + bob)], c, "ink", 2.8, seed=seed + 18 + ex, smooth=False)
        shape(ctx, [(ex + 2, ey - 2 + bob), ((tx + ex) / 2, (ty + ey) / 2 + 2 + bob), (tw + 5, ey - 1 + bob)], K.mix("red_dk", "ink", 0.35), "ink", 1.3, seed=seed + 20 + ex, smooth=False)
    # mõm lợn hồng xám + lỗ mũi + nanh cong + miệng
    blob(ctx, 42, -64 + bob, 16, K.mix("skin_sh", "dusk", 0.25), seed=seed + 20, sx=1.15, sy=0.8)
    outline(ctx, [(42 + 18 * math.cos(a), -64 + bob + 12 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]], 2.4, "ink", seed=seed + 22, closed=True, double=False)
    blob(ctx, 38, -62 + bob, 2.6, "ink", seed=seed + 23)
    blob(ctx, 47, -63 + bob, 2.6, "ink", seed=seed + 24)
    blob(ctx, 38.8, -62.8 + bob, 0.9, "paper_lt", seed=seed + 25, alpha=0.6)
    brush(ctx, [(44, -55 + bob), (56, -46 + bob), (70, -48 + bob)], 2.2, "ink", seed=seed + 26, alpha=0.8, pass2=False)
    brush(ctx, [(48, -52 + bob), (62, -60 + bob), (70, -68 + bob)], 5.2, "paper_lt", seed=seed + 21, amp=0.3, taper_end=0.15, pass2=False)
    brush(ctx, [(48, -52 + bob), (62, -60 + bob), (70, -68 + bob)], 1.6, "ink", seed=seed + 27, alpha=0.7, pass2=False)
    blob(ctx, 60, -42 + bob, 2.4, "red_dk", seed=seed + 28, alpha=0.8)
    # mắt trăng bạc sáng + đồng tử + lông mày dữ
    glow(ctx, 20, -78 + bob, 24, K.mix("white", "dusk", 0.4), 0.5, additive=True)
    blob(ctx, 20, -78 + bob, 6.4, "white", seed=seed + 29)
    outline(ctx, [(20 + 6.6 * math.cos(a), -78 + bob + 6.6 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 1.8, "ink", seed=seed + 34, closed=True, double=False)
    blob(ctx, 21.6, -78 + bob, 2.4, "ink", seed=seed + 35)
    brush(ctx, [(10, -86 + bob), (20, -84 + bob), (28, -80 + bob)], 2.8, "ink", seed=seed + 36, alpha=0.85, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 2. CHIM CHÂN DÀI & TRỨNG (TALLBIRD)
def tallbird(ctx, x, y, s=1.0, t=0.0, facing=1, seed=220):
    bob = math.sin(t * 7 + seed) * 5.0
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 10, 42, 12, 0.24)
    # 2 chân que đen dài ngoằng!
    st = math.sin(t * 10 + seed) * 12
    for lx, ph in ((-12, st), (12, -st)):
        brush(ctx, [(lx * 0.6, -122 + bob), (lx - 10 + ph * 0.4, -62), (lx + ph * 0.7, 8)], 5.6, "ink", seed=seed + lx, amp=0.5, pass2=False)
        brush(ctx, [(lx + ph * 0.7, 8), (lx + 18 + ph * 0.7, 10)], 4.5, "ink", seed=seed + lx + 5, amp=0.3, pass2=False)
    # thân đen tròn + hatch lông mượt + highlight viền + 1 mắt trắng KHỔNG LỒ!
    body = [(34 * math.cos(a), -136 + bob + 30 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, body, K.mix("night", "ink_soft", 0.35), "ink", 3.2, seed=seed + 10, amp=0.9)
    hatch(ctx, [(-32, -138 + bob), (2, -108 + bob), (-28, -112 + bob)], angle=44, spacing=4.6, width=1.0, color="ink", seed=seed + 11, alpha=0.58)
    brush(ctx, [(-20, -158 + bob), (4, -165 + bob), (20, -154 + bob)], 1.4, "paper_sh", seed=seed + 15, alpha=0.48, pass2=False)
    # mỏ nhọn dài + mào
    shape(ctx, [(26, -142 + bob), (60, -134 + bob), (28, -126 + bob)], "ink_soft", "ink", 2.4, seed=seed + 12, smooth=False)
    brush(ctx, [(28, -139 + bob), (54, -135 + bob)], 1.1, "paper_sh", seed=seed + 16, alpha=0.45, pass2=False)
    shape(ctx, [(-6, -162 + bob), (-18, -188 + bob), (8, -166 + bob)], "night", "ink", 2.2, seed=seed + 14, smooth=False)
    blob(ctx, 14, -142 + bob, 14.5, "white", seed=seed + 20)
    blob(ctx, 18, -142 + bob, 6.2, "ink", seed=seed + 21)
    ctx.restore()


# ---------------------------------------------------------------- 3. NHỆN MỰC & NHỆN CHÚA (SPIDER / QUEEN)
def spider_mob(ctx, x, y, s=1.0, t=0.0, queen=False, seed=230):
    """Nhện mực 8 chân khớp; queen=True phóng to, bụng trứng & mắt đỏ."""
    sc = s * (1.85 if queen else 1.0)
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
    _shadow(ctx, 0, 8, 44, 14, 0.26)
    body_c = "night" if not queen else K.mix("ink_soft", "dusk_dk", 0.3)
    body_lt = K.mix(body_c, "paper_sh", 0.32)
    # 8 chân có khớp gối, viền mực + highlight từng đoạn
    for side in (-1, 1):
        for k in range(4):
            wob = math.sin(t * 11 + k * 1.4 + side) * 6.0
            kx = side * (32 + k * 5); ky = -52 + k * 9 + wob
            p0 = (side * (14 + k * 2), -28 + k * 4)
            mid = (kx, ky)
            tip = (side * (46 + k * 5), 4 + wob * 0.4)
            brush(ctx, [p0, mid, tip], 5.8, "ink", seed=seed + side * 10 + k, amp=0.5, pass2=False)
            brush(ctx, [p0, mid, tip], 3.0, body_c if k % 2 else K.mix(body_c, "ink_fade", 0.3), seed=seed + side * 10 + k, amp=0.4, pass2=False)
            brush(ctx, [p0, mid], 1.0, body_lt, seed=seed + 70 + side * 10 + k, alpha=0.6, pass2=False)
            blob(ctx, kx, ky, 2.6, K.mix("ink_fade", "paper_sh", 0.25), seed=seed + 40 + side * 10 + k)
            blob(ctx, kx - 0.7, ky - 0.7, 0.9, "paper_lt", seed=seed + 50 + side * 10 + k, alpha=0.65)
    # bụng sau to có hoa văn
    abdomen = [(-14 + 26 * math.cos(a), -32 + 22 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]]
    shape(ctx, abdomen, body_c, "ink", 3.0, seed=seed + 21, amp=1.0)
    hatch(ctx, [(-38, -34), (-12, -12), (-34, -15)], angle=42, spacing=4.2, width=0.9, color="ink", seed=seed + 25, alpha=0.55)
    if queen:
        for ex, ey in ((-30, -36), (-18, -42), (-26, -24), (-12, -28), (-36, -22)):
            blob(ctx, ex, ey, 4.4, "paper_lt", seed=seed + ex + ey, alpha=0.85)
            blob(ctx, ex - 1.2, ey - 1.4, 1.5, "white", seed=seed + 80 + ex + ey, alpha=0.8)
        blob(ctx, -14, -50, 9, "white", seed=seed + 82, alpha=0.18, sx=1.3, sy=0.6)
    else:
        shape(ctx, [(-22, -44), (-12, -36), (-22, -26)], K.mix("red_dk", "ink", 0.25), "ink", 1.6, seed=seed + 23, smooth=False, fill_alpha=0.75)
        brush(ctx, [(-34, -44), (-22, -48), (-10, -42)], 1.2, body_lt, seed=seed + 26, alpha=0.55, pass2=False)
    # đầu/ngực trước + chùm mắt + nanh
    head = [(10 + 18 * math.cos(a), -26 + 17 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]]
    shape(ctx, head, K.mix(body_c, "ink_fade", 0.18), "ink", 2.8, seed=seed + 27, amp=0.8)
    hatch(ctx, [(0, -34), (20, -16), (2, -14)], angle=46, spacing=4.0, width=0.9, color="ink", seed=seed + 28, alpha=0.5)
    brush(ctx, [(-4, -38), (8, -42), (18, -36)], 1.2, body_lt, seed=seed + 29, alpha=0.6, pass2=False)
    for ex, ey, r in ((10, -31, 4.6), (20, -28, 4.0), (15, -22, 2.8), (5, -24, 2.4)):
        blob(ctx, ex, ey, r + 1.4, "ink", seed=seed + int(ex) + int(ey), alpha=0.8)
        blob(ctx, ex, ey, r, "red" if queen else "paper_lt", seed=seed + int(ex) + int(ey) + 1)
        blob(ctx, ex - r * 0.3, ey - r * 0.3, r * 0.3, "white", seed=seed + int(ex) + int(ey) + 2, alpha=0.85)
    for fx in (4, 14):
        fang = [(fx, -10), (fx - 3, 4), (fx + 4, -9)]
        shape(ctx, fang, "paper_lt", "ink", 1.6, seed=seed + 90 + fx, smooth=False)
    ctx.restore()


# ---------------------------------------------------------------- 4. THẦN RỪNG MỰC (TREEGUARD)
def treeguard(ctx, x, y, s=1.0, t=0.0, facing=1, seed=240):
    sw = math.sin(t * 2.2 + seed) * 5.0
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 12, 68, 20, 0.28)
    # chân rễ khổng lồ
    for lx in (-26, 26):
        shape(ctx, [(lx - 14, -36), (lx + 14, -36), (lx + 24, 10), (lx - 18, 12)], "umber_dk", "ink", 3.4, seed=seed + lx)
    # thân cây + tay cành dài (woodcut bark chuẩn Tập 02!)
    trunk_c = K.mix("umber_dk", "ink", 0.34)
    trunk = [(-38, -30), (-34, -138), (34, -138), (38, -30)]
    shape(ctx, trunk, trunk_c, "ink", 3.4, seed=seed + 5, amp=1.2)
    hatch(ctx, [(-34, -132), (-2, -32), (-34, -32)], angle=84, spacing=4.6, width=1.2, color="ink", seed=seed + 6, alpha=0.62)
    for k in range(5):
        yy = -46 - k * 19
        brush(ctx, [(-30, yy), (28, yy + 3)], 1.2, "umber_lt", seed=seed + 40 + k, alpha=0.35, pass2=False)
    brush(ctx, [(-32, -102), (-78, -66), (-92, -30)], 18.0, "ink", seed=seed + 8, amp=1.4, taper_start=1.0, taper_end=0.45, pass2=False)
    brush(ctx, [(-32, -102), (-78, -66), (-92, -30)], 12.0, trunk_c, seed=seed + 8, amp=1.2, taper_start=1.0, taper_end=0.45, pass2=False)
    brush(ctx, [(32, -104), (82, -80), (96, -120)], 18.0, "ink", seed=seed + 9, amp=1.4, taper_start=1.0, taper_end=0.45, pass2=False)
    brush(ctx, [(32, -104), (82, -80), (96, -120)], 12.0, trunk_c, seed=seed + 9, amp=1.2, taper_start=1.0, taper_end=0.45, pass2=False)
    # tán thông 3 tầng pha trầm woodcut + highlight phải
    leaf_dk = K.mix("sage_dk", "ink", 0.42)
    leaf_lt = K.mix("sage", "ink", 0.30)
    for ty, hw, hh in ((-126, 78, 56), (-172, 62, 52), (-212, 42, 44)):
        pts = [(-hw + sw, ty), (-hw * 0.45 + sw, ty - hh * 0.6), (sw, ty - hh), (hw * 0.45 + sw, ty - hh * 0.6), (hw + sw, ty), (0, ty + 14)]
        shape(ctx, pts, leaf_dk, "ink", 3.0, seed=seed + abs(ty), amp=1.4, smooth=False)
        fill_shape(ctx, [(sw, ty - hh + 2), (hw * 0.42 + sw, ty - hh * 0.56), (hw * 0.88 + sw, ty - 2), (2, ty + 8)], leaf_lt, seed=seed + abs(ty) + 1, alpha=0.52, smooth=False)
        hatch(ctx, [(-hw * 0.88 + sw, ty - 2), (-hw * 0.1 + sw, ty - hh * 0.5), (-4, ty + 8)], angle=58, spacing=4.2, width=1.0, color="ink", seed=seed + abs(ty) + 2, alpha=0.58)
    # khe mắt rực đỏ giận dữ khắc trên thân vỏ!
    for ex in (-14, 14):
        blob(ctx, ex, -92, 6.5, "ink", seed=seed + 20 + ex, sx=1.2, sy=0.7)
        blob(ctx, ex + 2, -92, 3.0, "fire", seed=seed + 25 + ex)
    ctx.restore()


# ---------------------------------------------------------------- 5. HƯƠU ĐỘC NHÃN (DEERCLOPS)
def deerclops(ctx, x, y, s=1.0, t=0.0, facing=1, swipe=0.0, seed=250):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 14, 86, 24, 0.30)
    # chân gầy dài có viền mực + tay dài vuốt đen khổng lồ!
    for lx in (-24, 24):
        brush(ctx, [(lx, -80), (lx + 6, -34), (lx, 12)], 21.0, "ink", seed=seed + lx, amp=1.0, pass2=False)
        brush(ctx, [(lx, -80), (lx + 6, -34), (lx, 12)], 13.5, "paper_dk", seed=seed + lx, amp=0.9, pass2=False)
    # thân lông trắng xám vai u đồ sộ!
    body_c = K.mix("paper_lt", "paper_sh", 0.25)
    body = [(66 * math.cos(a) * (1.10 if math.sin(a) < 0 else 0.92), -136 + 70 * math.sin(a) * (1.0 + 0.07 * math.sin(a * 11))) for a in [i / 24 * TAU for i in range(24)]]
    shape(ctx, body, body_c, "ink", 3.6, seed=seed + 10, amp=1.3)
    hatch(ctx, [(-58, -140), (-8, -76), (-46, -86)], angle=48, spacing=4.6, width=1.1, color="ink", seed=seed + 11, alpha=0.45)
    hatch(ctx, [(-42, -182), (4, -144), (-34, -144)], angle=-42, spacing=5.2, width=1.0, color="ink", seed=seed + 12, alpha=0.46)
    # tay vồ có viền mực sắc nét
    ang = -0.35 - swipe * 1.15
    ctx.save(); ctx.translate(42, -162); ctx.rotate(ang)
    brush(ctx, [(0, 0), (54, 40), (78, 92)], 24.0, "ink", seed=seed + 14, amp=1.2, taper_start=1.0, taper_end=0.55, pass2=False)
    brush(ctx, [(0, 0), (54, 40), (78, 92)], 16.0, "paper_dk", seed=seed + 14, amp=1.1, taper_start=1.0, taper_end=0.55, pass2=False)
    for cl in (-16, 0, 16):
        brush(ctx, [(78, 92), (96 + cl, 134)], 7.2, "ink", seed=seed + 15 + cl, amp=0.5, taper_start=1.0, taper_end=0.1, pass2=False)
    ctx.restore()
    # đầu tròn + cặp sừng hươu lớn có viền mực + 1 CON MẮT ĐỎ LÒA!
    head = [(38 * math.cos(a), -218 + 32 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]]
    shape(ctx, head, "paper_lt", "ink", 3.8, seed=seed + 20, amp=1.1)
    for side in (-1, 1):
        brush(ctx, [(side * 16, -242), (side * 54, -286), (side * 44, -322)], 16.0, "ink", seed=seed + 21 + side, amp=0.9, taper_start=1.0, taper_end=0.22, pass2=False)
        brush(ctx, [(side * 16, -242), (side * 54, -286), (side * 44, -322)], 9.5, "paper_sh", seed=seed + 21 + side, amp=0.8, taper_start=1.0, taper_end=0.22, pass2=False)
        brush(ctx, [(side * 38, -274), (side * 76, -284)], 11.5, "ink", seed=seed + 23 + side, amp=0.6, taper_start=1.0, taper_end=0.22, pass2=False)
        brush(ctx, [(side * 38, -274), (side * 76, -284)], 6.5, "paper_sh", seed=seed + 23 + side, amp=0.5, taper_start=1.0, taper_end=0.22, pass2=False)
    glow(ctx, 12, -220, 56, "red" if swipe > 0.3 else "white", 0.62, additive=True)
    blob(ctx, 12, -220, 17, "white", seed=seed + 28)
    outline(ctx, [(12 + 17 * math.cos(a), -220 + 17 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]], 2.8, "ink", seed=seed + 27, closed=True, double=False)
    blob(ctx, 16, -220, 8.2, "red" if swipe > 0.3 else "ink", seed=seed + 29)
    ctx.restore()


# ---------------------------------------------------------------- 6. NGỖNG SỪNG & LỐC XOÁY CON
def moose_goose(ctx, x, y, s=1.0, t=0.0, facing=1, honk=0.0, seed=260):
    """Ngỗng sừng khổng lồ thân nâu xám, cánh xếp vảy, mỏ cam há hú."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 12, 78, 20, 0.25)
    c = K.mix("umber", "paper_sh", 0.42)
    c_dk = K.mix(c, "ink_fade", 0.45)
    c_lt = K.mix("paper_lt", "cream", 0.4)
    # 2 chân có bàn chân màng
    for lx in (-22, 18):
        leg = [(lx, -34), (lx - 2, -4), (lx + 4, 10)]
        brush(ctx, leg, 11.0, "ink", seed=seed + lx, amp=0.6, pass2=False)
        brush(ctx, leg, 6.6, "fire_dk", seed=seed + lx, amp=0.5, pass2=False)
        foot = [(lx - 4, 10), (lx + 18, 13), (lx + 10, 6), (lx - 8, 6)]
        shape(ctx, foot, K.mix("fire_dk", "umber_dk", 0.3), "ink", 2.2, seed=seed + lx + 5, smooth=False)
        brush(ctx, [(lx - 4, 17), (lx + 2, 10)], 1.6, "ink", seed=seed + lx + 8, alpha=0.7, pass2=False)
    # đuôi lông xòe
    shape(ctx, [(-52, -84), (-92, -98), (-84, -74), (-54, -66)], c_dk, "ink", 2.8, seed=seed + 8)
    hatch(ctx, [(-84, -90), (-60, -80), (-76, -76)], angle=30, spacing=4.2, width=0.9, color="ink", seed=seed + 9, alpha=0.48)
    # thân lớn bo tròn + bóng bụng + gạch lông
    body = [(62 * math.cos(a), -74 + 46 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, body, c, "ink", 3.4, seed=seed + 10, amp=1.2)
    fill_shape(ctx, [(-44, -48), (6, -32), (56, -50), (40, -26), (0, -24), (-40, -34)], c_dk, seed=seed + 11, amp=0.8, alpha=0.55)
    hatch(ctx, [(-58, -78), (-2, -32), (-52, -38)], angle=48, spacing=4.6, width=1.0, color="ink", seed=seed + 12, alpha=0.48)
    hatch(ctx, [(26, -104), (58, -76), (34, -66)], angle=56, spacing=4.6, width=0.9, color="ink", seed=seed + 13, alpha=0.42)
    brush(ctx, [(-22, -108), (10, -116), (34, -104)], 1.7, c_lt, seed=seed + 25, alpha=0.7, pass2=False)
    blob(ctx, -4, -98, 16, "white", seed=seed + 26, alpha=0.15, sx=1.5, sy=0.55)
    # cánh gập vảy lông 3 hàng
    wing = [(-40, -86), (-8, -108), (26, -78), (-4, -58), (-32, -62)]
    shape(ctx, wing, "paper_sh", "ink", 2.8, seed=seed + 14, amp=0.9)
    hatch(ctx, [(-34, -84), (18, -76), (-14, -62)], angle=32, spacing=4.4, width=0.9, color="ink", seed=seed + 27, alpha=0.5)
    for j, (wx, wy) in enumerate(((-26, -84), (-10, -94), (6, -86), (-20, -72), (-2, -72), (12, -70))):
        brush(ctx, [(wx, wy), (wx + 8, wy + 9), (wx + 2, wy + 15)], 1.3, "ink", seed=seed + 30 + j, alpha=0.6, pass2=False)
    # cổ dài S có viền mực + highlight
    neck = [(34, -94), (46, -132), (54, -166), (62, -184)]
    brush(ctx, neck, 29.0, "ink", seed=seed + 12, amp=1.0, pass2=False)
    brush(ctx, neck, 20.5, c, seed=seed + 12, amp=0.9, pass2=False)
    brush(ctx, [(32, -98), (42, -134), (50, -164)], 1.6, c_lt, seed=seed + 15, alpha=0.62, pass2=False)
    hatch(ctx, [(40, -104), (56, -160), (66, -130)], angle=68, spacing=4.6, width=0.9, color="ink", seed=seed + 28, alpha=0.45)
    # đầu + mắt + mào lông
    head = [(66 + 22 * math.cos(a), -192 + 21 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]]
    shape(ctx, head, c_lt, "ink", 3.2, seed=seed + 14, amp=0.9)
    brush(ctx, [(50, -208), (56, -224), (66, -230)], 2.8, K.mix("umber_dk", "ink", 0.3), seed=seed + 19, taper_end=0.25, pass2=False)
    blob(ctx, 66, -196, 3.8, "paper_lt", seed=seed + 20, alpha=0.6)
    blob(ctx, 72, -194, 4.2, "ink", seed=seed + 21)
    blob(ctx, 73.4, -195.4, 1.4, "white", seed=seed + 22, alpha=0.9)
    # cặp sừng lớn có nhánh + gạch sừng
    for sx in (-1, 1):
        base_x = 64 + sx * 6
        ant = [(base_x, -208), (base_x + sx * 16, -228), (base_x + sx * 26, -246)]
        brush(ctx, ant, 10.5, "ink", seed=seed + 16 + sx, amp=0.8, pass2=False)
        brush(ctx, ant, 6.2, "umber_dk", seed=seed + 16 + sx, amp=0.7, pass2=False)
        brush(ctx, ant, 1.4, "paper_sh", seed=seed + 17 + sx, alpha=0.55, pass2=False)
        branch = [(base_x + sx * 14, -226), (base_x + sx * 34, -232), (base_x + sx * 42, -244)]
        brush(ctx, branch, 8.5, "ink", seed=seed + 23 + sx, amp=0.7, pass2=False)
        brush(ctx, branch, 4.8, "umber_dk", seed=seed + 23 + sx, amp=0.6, pass2=False)
    # mỏ: khi honk há to + vòng âm thanh vẽ bằng outline (không raw cairo)
    beak_c = K.mix("fire", "umber_dk", 0.34)
    if honk > 0.1:
        shape(ctx, [(84, -198), (124, -216), (104, -192), (122, -174), (82, -184)], beak_c, "ink", 2.6, seed=seed + 18, smooth=False)
        shape(ctx, [(90, -194), (110, -190), (92, -186)], "red_dk", "ink", 1.6, seed=seed + 30, smooth=False)
        brush(ctx, [(88, -194), (114, -203)], 1.2, "fire_lt", seed=seed + 31, alpha=0.75, pass2=False)
        for r in (44, 70):
            rr = r * honk
            pts = [(126 + rr * math.cos(a), -192 + rr * math.sin(a)) for a in [-0.7 + i / 10 * 1.4 for i in range(11)]]
            outline(ctx, pts, 3.4, "paper_lt", seed=seed + 40 + r, alpha=max(0.2, 0.7 * (1 - r / 100)), closed=False, double=False)
    else:
        shape(ctx, [(84, -196), (120, -188), (84, -178)], beak_c, "ink", 2.4, seed=seed + 19, smooth=False)
        brush(ctx, [(88, -193), (114, -189)], 1.2, "fire_lt", seed=seed + 31, alpha=0.7, pass2=False)
    ctx.restore()


def mosling_tornado(ctx, x, y, s=1.0, t=0.0, seed=265):
    """Lốc xoáy phễu giấy xám có mấu lông, chim non Moosling giữa vòi, mảnh vụn bay."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 10, 46, 14, 0.26)
    # vệt bụi xoay chân đế
    for k in range(3):
        ang = t * 5 + k * 2.1
        blob(ctx, math.cos(ang) * 34, 6 + math.sin(ang) * 4, 12 - k * 2.5, "ink_mist", seed=seed + 60 + k, sx=1.6, sy=0.5, alpha=0.34)
    # phễu 5 đốt xoắn ốc từ hẹp tới rộng, mỗi đốt có viền mực + hatch + highlight
    swirl_c = K.mix("paper_sh", "ink_mist", 0.42)
    swirl_dk = K.mix("ink_mist", "ink_fade", 0.45)
    tiers = ((-4, 14, 16, 0.0), (-28, 24, 20, 0.5), (-56, 34, 24, 1.0), (-88, 44, 26, 1.5), (-122, 54, 28, 2.0))
    for k, (ty, hw, hh, ph) in enumerate(tiers):
        sw = math.sin(t * 12 + ph) * (4 + k * 1.6)
        pts = [(sw - hw, ty + 6), (sw - hw * 0.62, ty - hh * 0.8), (sw, ty - hh), (sw + hw * 0.66, ty - hh * 0.8),
               (sw + hw, ty + 6), (sw + hw * 0.4, ty + 12), (sw - hw * 0.4, ty + 12)]
        shape(ctx, pts, swirl_c if k % 2 == 0 else K.mix("paper_sh", "paper_lt", 0.4), "ink", 2.8, seed=seed + k * 5, amp=1.3)
        hatch(ctx, [(sw + hw * 0.1, ty - hh * 0.8), (sw + hw * 0.9, ty + 2), (sw + hw * 0.1, ty + 8)], angle=46, spacing=4.4, width=0.9, color="ink", seed=seed + k * 5 + 1, alpha=0.5)
        brush(ctx, [(sw - hw * 0.85, ty - 2), (sw - hw * 0.5, ty - hh * 0.7), (sw - hw * 0.1, ty - hh * 0.9)], 1.5, "paper_lt", seed=seed + k * 5 + 2, alpha=0.65, pass2=False)
        for j in range(2):
            wx = sw + (j * 2 - 1) * hw * 0.55
            brush(ctx, [(wx - 8, ty - 2), (wx, ty + 2), (wx + 8, ty - 4)], 1.2, swirl_dk, seed=seed + k * 7 + j, alpha=0.65, pass2=False)
    # xoáy gió mực bao quanh
    for i in range(4):
        yy = -104 + i * 30
        rr = 62 - i * 9
        sw = math.sin(t * 14 + i * 0.9) * 7
        pts = [(-rr + sw, yy + 2), (-rr * 0.3 + sw, yy - 12), (rr * 0.35 + sw, yy - 10), (rr + sw, yy + 4)]
        brush(ctx, pts, 2.2, "ink", seed=seed + 20 + i, amp=1.3, alpha=0.45, pass2=False)
    # Moosling (chim non lông xù có sừng) lộ ra giữa vòi, vỗ cánh
    cx = math.sin(t * 14) * 5
    for side in (-1, 1):
        flap = math.sin(t * 20 + side) * 0.35
        wing_pts = [(cx + side * 12, -76), (cx + side * 44, -82 - flap * 26), (cx + side * 52, -64 - flap * 12), (cx + side * 20, -60)]
        shape(ctx, wing_pts, "paper_lt", "ink", 2.4, seed=seed + 30 + side, amp=0.8)
        brush(ctx, [(cx + side * 14, -74), (cx + side * 44, -76 - flap * 22)], 1.2, "ink_mist", seed=seed + 32 + side, alpha=0.6, pass2=False)
    fluffy = [(cx + 24 * math.cos(a) * (1 + 0.08 * math.sin(a * 7)), -82 + 23 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]]
    shape(ctx, fluffy, K.mix("umber_dk", "paper_sh", 0.3), "ink", 3.0, seed=seed + 10, amp=1.1)
    hatch(ctx, [(cx - 20, -84), (cx + 2, -64), (cx - 14, -66)], angle=44, spacing=4.0, width=0.9, color="ink", seed=seed + 13, alpha=0.52)
    brush(ctx, [(cx - 12, -98), (cx + 2, -103), (cx + 14, -97)], 1.3, "paper_lt", seed=seed + 14, alpha=0.7, pass2=False)
    for hx in (-10, 8):
        shape(ctx, [(cx + hx - 3, -100), (cx + hx, -114), (cx + hx + 4, -99)], "paper_sh", "ink", 1.8, seed=seed + 16 + hx, smooth=False)
    # mắt trắng giận + mỏ há
    for ex in (-8, 7):
        blob(ctx, cx + ex, -86, 5.2, "white", seed=seed + 17 + ex)
        blob(ctx, cx + ex + 1, -85, 2.2, "ink", seed=seed + 19 + ex)
    shape(ctx, [(cx - 6, -80), (cx, -72), (cx + 6, -80)], "fire", "ink", 2.0, seed=seed + 21, smooth=False)
    # mảnh vụn lá, cành, đá bay vòng
    for k, (rad, yy, col, shp) in enumerate(((66, -116, K.mix("sage", "ink", 0.25), 0), (74, -68, K.mix("umber_lt", "umber", 0.4), 1), (60, -30, "paper_sh", 2), (84, -96, K.mix("sage_dk", "ink", 0.2), 0))):
        ang = t * 4.2 + k * 1.7
        dx = math.cos(ang) * rad; dy = yy + math.sin(ang) * 10
        if shp == 0:
            shape(ctx, [(dx - 7, dy - 2), (dx, dy - 6), (dx + 7, dy), (dx - 1, dy + 5)], col, "ink", 1.6, seed=seed + 40 + k, smooth=False)
        elif shp == 1:
            brush(ctx, [(dx - 8, dy - 4), (dx + 2, dy), (dx + 9, dy - 5)], 3.4, "ink", seed=seed + 40 + k, amp=0.5, pass2=False)
            brush(ctx, [(dx - 8, dy - 4), (dx + 2, dy), (dx + 9, dy - 5)], 1.8, col, seed=seed + 40 + k, amp=0.4, pass2=False)
        else:
            blob(ctx, dx, dy, 5.0, col, seed=seed + 40 + k, points=6)
            blob(ctx, dx - 1.4, dy - 1.6, 1.8, "paper_lt", seed=seed + 44 + k, alpha=0.75)
    ctx.restore()


# ---------------------------------------------------------------- 7. CHUỒN CHUỒN DUNG NHAM (DRAGONFLY)
def dragonfly(ctx, x, y, s=1.0, t=0.0, facing=1, enraged=False, seed=270):
    hover = math.sin(t * 6 + seed) * 12
    ctx.save(); ctx.translate(x, y + hover); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 26 - hover, 86, 22, 0.25)
    wing_flap = math.sin(t * 36) * 0.25
    # 2 cặp cánh cong có gân mảnh phía sau!
    for side in (-1, 1):
        ctx.save(); ctx.translate(-12, -110); ctx.rotate(side * (0.50 + wing_flap))
        wp = [(0, 0), (-30, -50), (-26, -108), (-2, -118), (22, -88), (18, -32)]
        shape(ctx, wp, "cream", "ink", 2.6, seed=seed + side, fill_alpha=0.58)
        brush(ctx, [(0, 0), (-6, -104)], 1.6, "ink_mist", seed=seed + 4 + side, alpha=0.55, pass2=False)
        brush(ctx, [(-20, -68), (14, -64)], 1.4, "ink_mist", seed=seed + 7 + side, alpha=0.45, pass2=False)
        ctx.restore()
    if enraged:
        glow(ctx, 0, -90, 148, "fire", 0.56 + 0.1 * math.sin(t * 14), additive=True)
    body_c = K.mix("fire_dk", "ink", 0.16) if enraged else K.mix("sage_dk", "ink", 0.34)
    # đuôi đốt có viền mực rõ ràng + gạch bóng
    brush(ctx, [(-22, -70), (-64, -44), (-96, -8)], 34.0, "ink", seed=seed + 5, amp=1.0, taper_start=1.1, taper_end=0.45, pass2=False)
    brush(ctx, [(-22, -70), (-64, -44), (-96, -8)], 24.0, body_c, seed=seed + 5, amp=0.9, taper_start=1.1, taper_end=0.45, pass2=False)
    for tx, ty in ((-44, -56), (-68, -40), (-86, -20)):
        blob(ctx, tx, ty, 5.2, "fire_lt" if enraged else "cream", seed=seed + abs(tx), alpha=0.68)
    body = [(58 * math.cos(a), -90 + 46 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, body, body_c, "ink", 3.4, seed=seed + 10, amp=1.0)
    hatch(ctx, [(-54, -92), (-4, -46), (-48, -48)], angle=40, spacing=4.6, width=1.1, color="ink", seed=seed + 11, alpha=0.52)
    brush(ctx, [(-34, -108), (-16, -124), (8, -128)], 1.7, "paper_sh", seed=seed + 14, alpha=0.7, pass2=False)
    blob(ctx, -18, -116, 12, "white", seed=seed + 18, alpha=0.16, sx=1.4, sy=0.6)
    # 2 sừng đầu + mắt kép đen lớn có viền lửa + hàm răng
    brush(ctx, [(16, -128), (38, -158)], 7.0, "ink", seed=seed + 12, taper_end=0.2, pass2=False)
    brush(ctx, [(4, -132), (16, -162)], 6.5, "ink", seed=seed + 13, taper_end=0.2, pass2=False)
    blob(ctx, 34, -102, 22, "night", seed=seed + 15)
    outline(ctx, [(34 + 22 * math.cos(a), -102 + 22 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]], 2.4, "fire_lt" if enraged else "ink", seed=seed + 17, closed=True, double=False)
    blob(ctx, 40, -108, 6.5, "fire_lt" if enraged else "white", seed=seed + 16, alpha=0.82)
    for ox in (36, 48):
        brush(ctx, [(ox, -64), (ox + 18, -36)], 8.0, "ink", seed=seed + ox, amp=0.5, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 8. CỰ NHÃN MỰC (EYE OF TERROR)
def eye_of_terror(ctx, x, y, s=1.0, t=0.0, phase2=False, seed=280):
    """Cự nhãn mực khổng lồ: cầu mắt gân đỏ, mống mắt rực, xúc tu sau lưng; phase2 xé hàm răng."""
    hover = math.sin(t * 4.5) * 12
    ctx.save(); ctx.translate(x, y + hover); ctx.scale(s, s)
    _shadow(ctx, 0, 142 - hover, 58, 15, 0.18)
    # hào quang + xúc tu gân bay phía sau
    glow(ctx, 0, 0, 112, "red" if phase2 else K.mix("fire", "red", 0.4), 0.34 + (0.12 if phase2 else 0.0), additive=True)
    for k in range(5):
        ang = 2.05 + k * 0.27
        wave = math.sin(t * 8 + k * 1.3) * 16
        p0 = (math.cos(ang) * 52, math.sin(ang) * 46)
        p1 = (math.cos(ang) * 84 + wave * 0.3, math.sin(ang) * 78 + 10)
        p2 = (math.cos(ang) * 112 + wave, math.sin(ang) * 98 - 6)
        brush(ctx, [p0, p1, p2], 9.0, "ink", seed=seed + 60 + k, amp=1.2, taper_start=1.0, taper_end=0.12, pass2=False)
        brush(ctx, [p0, p1, p2], 5.2, K.mix("red_dk", "ink", 0.25), seed=seed + 60 + k, amp=1.0, taper_start=1.0, taper_end=0.12, pass2=False)
        brush(ctx, [p0, p1], 1.2, K.mix("red", "paper_sh", 0.4), seed=seed + 70 + k, alpha=0.65, pass2=False)
    # cầu mắt lớn
    ball_pts = [(68 * math.cos(a) * (1.03 if math.cos(a) > 0 else 1.0), 64 * math.sin(a)) for a in [i / 24 * TAU for i in range(24)]]
    shape(ctx, ball_pts, K.mix("cream", "paper_sh", 0.32), "ink", 3.8, seed=seed, amp=1.0)
    fill_shape(ctx, [(-58, 8), (-34, 46), (4, 58), (42, 44), (58, 12), (22, 34), (-18, 36)], K.mix("paper_sh", "ink_mist", 0.4), seed=seed + 1, amp=0.8, alpha=0.58)
    hatch(ctx, [(-58, 0), (-24, 52), (-52, 40)], angle=46, spacing=4.6, width=1.0, color="ink", seed=seed + 2, alpha=0.5)
    hatch(ctx, [(24, 30), (56, 8), (48, 38)], angle=48, spacing=4.8, width=0.9, color="ink", seed=seed + 3, alpha=0.44)
    # gân đỏ tỏa từ mống mắt ra rìa
    for k in range(9):
        a = -2.6 + k * 0.65
        x0, y0 = math.cos(a) * 28, math.sin(a) * 26
        x1, y1 = math.cos(a) * 60, math.sin(a) * 56
        xm, ym = (x0 + x1) / 2 + math.sin(t * 3 + k) * 3, (y0 + y1) / 2 + math.cos(t * 2 + k) * 3
        brush(ctx, [(x0, y0), (xm, ym), (x1, y1)], 2.4 if k % 2 else 1.5, K.mix("red", "ink", 0.22), seed=seed + 10 + k, amp=0.7, alpha=0.82, pass2=False)
        brush(ctx, [(xm, ym), (xm + math.cos(a + 0.5) * 10, ym + math.sin(a + 0.5) * 10)], 1.2, K.mix("red_dk", "ink", 0.2), seed=seed + 20 + k, alpha=0.75, pass2=False)
    # highlight mắt
    brush(ctx, [(-36, -38), (-12, -54), (18, -52)], 2.0, "paper_lt", seed=seed + 4, alpha=0.82, pass2=False)
    blob(ctx, -24, -40, 11, "white", seed=seed + 5, alpha=0.34, sx=1.5, sy=0.6)
    # mống mắt + đồng tử khe + vòng vân
    iris_c = K.mix("red", "fire", 0.3) if phase2 else K.mix("umber", "fire", 0.42)
    blob(ctx, 20, 2, 27, iris_c, seed=seed + 30, sx=1.0, sy=0.95)
    outline(ctx, [(20 + 27.5 * math.cos(a), 2 + 25.5 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]], 2.8, "ink", seed=seed + 31, closed=True, double=False)
    hatch(ctx, [(4, -8), (36, 8), (6, 12)], angle=58, spacing=4.2, width=0.9, color="ink", seed=seed + 32, alpha=0.46)
    for k in range(8):
        a = k / 8 * TAU + 0.3
        brush(ctx, [(20 + math.cos(a) * 15, 2 + math.sin(a) * 14), (20 + math.cos(a) * 23, 2 + math.sin(a) * 22)], 1.3, K.mix("fire_lt", "paper_lt", 0.35) if phase2 else K.mix("fire_lt", "paper_lt", 0.5), seed=seed + 34 + k, alpha=0.55, pass2=False)
    blob(ctx, 21, 2, 11.5, "night", seed=seed + 36, sx=0.45, sy=1.15)
    blob(ctx, 17, -3, 3.6, "white", seed=seed + 37, alpha=0.9)
    # mí mắt trên dày + lông mi / nếp nhăn
    outline(ctx, [(-58, -26), (-36, -52), (0, -64), (36, -54), (60, -28)], 5.0, "ink", seed=seed + 40, amp=0.7, closed=False, double=False)
    outline(ctx, [(-54, 26), (-28, 52), (8, 60), (42, 46), (60, 24)], 3.4, "ink", seed=seed + 41, amp=0.7, closed=False, double=False)
    for k, (fx, fy, ex, ey) in enumerate(((-46, -46, -36, -58), (-26, -58, -18, -70), (34, -58, 30, -70))):
        brush(ctx, [(fx, fy), (ex, ey)], 2.4, "ink", seed=seed + 42 + k, taper_end=0.2, pass2=False)
    if phase2:
        # hàm răng nanh xé toác góc dưới phải
        jaw = [(16, 6), (58, -14), (66, 10), (56, 40), (22, 52), (30, 26)]
        shape(ctx, jaw, K.mix("red_dk", "ink", 0.18), "ink", 3.2, seed=seed + 50, amp=0.8, smooth=False)
        hatch(ctx, [(40, 2), (60, 10), (48, 34)], angle=48, spacing=4.2, width=0.9, color="ink", seed=seed + 51, alpha=0.5)
        for k, ty in enumerate((-6, 8, 22, 36)):
            shape(ctx, [(56, ty - 6), (34, ty), (56, ty + 6)], "white", "ink", 1.6, seed=seed + 52 + k, smooth=False)
        brush(ctx, [(24, 46), (40, 34), (52, 14)], 2.2, "fire_lt", seed=seed + 56, alpha=0.75, pass2=False)
        glow(ctx, 44, 18, 46, "fire", 0.34 + 0.08 * math.sin(t * 9), additive=True)
    else:
        # mắt phụ nhỏ mọc lệch
        for ex, ey, r in ((-38, 16, 8.0), (-26, 34, 5.2)):
            blob(ctx, ex, ey, r + 1.6, "ink", seed=seed + 44 + ex)
            blob(ctx, ex, ey, r, K.mix("cream", "paper_sh", 0.3), seed=seed + 45 + ex)
            blob(ctx, ex + 1, ey, r * 0.42, "ink", seed=seed + 46 + ex)
            blob(ctx, ex - r * 0.3, ey - r * 0.35, r * 0.24, "white", seed=seed + 47 + ex, alpha=0.85)
    ctx.restore()


# ---------------------------------------------------------------- 9. THUYỀN BUỒM, MÁY NÉM TUYẾT, MÁY MA THUẬT, LÒ SƯỞI
def sailboat(ctx, x, y, s=1.0, t=0.0, seed=290):
    """Thuyền buồm gỗ nâu trầm, buồm vải vá, cờ đuôi nheo, đèn lồng mũi thuyền."""
    bob = math.sin(t * 2.8) * 6
    ctx.save(); ctx.translate(x, y + bob); ctx.scale(s, s)
    _shadow(ctx, 0, 30, 104, 24, 0.22)
    # sóng nước + bọt viền
    outline(ctx, [(100 * math.cos(a), 18 + 34 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]], 3.2, "paper_lt", seed=seed, alpha=0.8, closed=True, double=False)
    outline(ctx, [(116 * math.cos(a), 28 + 38 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]], 2.0, "ink_mist", seed=seed + 1, alpha=0.55, closed=True, double=False)
    for k, (wx, wy) in enumerate(((-92, 26), (86, 30), (-48, 44), (52, 44))):
        brush(ctx, [(wx - 10, wy), (wx, wy - 4), (wx + 10, wy)], 2.0, "paper_lt", seed=seed + 2 + k, alpha=0.7, pass2=False)
    # thân thuyền bên dưới + ván gỗ
    hull = [(-92, 4), (-72, 32), (72, 32), (92, 4), (60, 10), (0, 14), (-60, 10)]
    shape(ctx, hull, K.mix("umber_dk", "ink", 0.22), "ink", 3.4, seed=seed + 5, amp=1.0)
    hatch(ctx, [(-70, 30), (0, 12), (-64, 12)], angle=8, spacing=4.6, width=1.0, color="ink", seed=seed + 6, alpha=0.56)
    for k in range(4):
        yy = 12 + k * 5
        brush(ctx, [(-74 + k * 3, yy + 3), (0, yy + 8), (74 - k * 3, yy + 3)], 1.2, K.mix("umber", "umber_dk", 0.3), seed=seed + 8 + k, alpha=0.65, pass2=False)
    brush(ctx, [(-84, 8), (-40, 14), (10, 16)], 1.6, "umber_lt", seed=seed + 12, alpha=0.65, pass2=False)
    # boong thuyền bầu dục + rãnh ván + đinh tán
    deck = [(86 * math.cos(a), 4 + 28 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, deck, K.mix("umber", "umber_dk", 0.28), "ink", 3.2, seed=seed + 13, amp=0.8)
    hatch(ctx, [(-76, 8), (0, 30), (-70, 24)], angle=0, spacing=4.8, width=1.0, color="ink", seed=seed + 14, alpha=0.5)
    for vx in (-50, -18, 16, 48):
        brush(ctx, [(vx, -14), (vx + 2, 26)], 1.6, "ink", seed=seed + 15 + vx, alpha=0.62, pass2=False)
    for rx in (-64, -34, 0, 34, 64):
        blob(ctx, rx, 2 + abs(rx) * -0.08, 1.8, "paper_lt", seed=seed + 20 + rx, alpha=0.75)
    # thùng gỗ & dây thừng cuộn trên boong
    shape(ctx, [(-56, 2), (-46, -16), (-30, -16), (-26, 2)], "umber_dk", "ink", 2.2, seed=seed + 24, smooth=False)
    brush(ctx, [(-54, -4), (-28, -4)], 1.6, "paper_sh", seed=seed + 25, alpha=0.6, pass2=False)
    for k in range(2):
        outline(ctx, [(12 * math.cos(a), 24 + k * 3 + 5 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]], 2.0, "paper_sh", seed=seed + 26 + k, alpha=0.8, closed=True, double=False)
    # cột buồm + dây neo + đèn lồng
    mast = [(0, 6), (0, -176)]
    brush(ctx, mast, 10.0, "ink", seed=seed + 30, amp=0.5, pass2=False)
    brush(ctx, mast, 6.2, K.mix("umber_dk", "umber", 0.4), seed=seed + 30, amp=0.4, pass2=False)
    brush(ctx, [(-1.6, 0), (-1.6, -170)], 1.3, "paper_sh", seed=seed + 31, alpha=0.62, pass2=False)
    brush(ctx, [(-86, -62), (0, -160), (84, -54)], 1.4, "ink_mist", seed=seed + 32, alpha=0.6, pass2=False)
    for k, dx in enumerate((-20, -8, 8, 20)):
        brush(ctx, [(dx, -172 + abs(dx) * 0.4), (dx * 0.8, -160 + abs(dx) * 0.3)], 1.6, "ink", seed=seed + 33 + k, pass2=False)
    # buồm vải vá cong phồng gió + nếp gấp + gạch bóng
    sail = [(4, -164), (68, -122), (86, -62), (70, -40), (6, -36), (20, -100)]
    shape(ctx, sail, K.mix("cream", "paper_lt", 0.4), "ink", 3.2, seed=seed + 40, amp=0.9)
    fill_shape(ctx, [(64, -120), (84, -62), (70, -42), (56, -44), (70, -84)], K.mix("paper_sh", "paper_dk", 0.4), seed=seed + 41, amp=0.6, alpha=0.55)
    hatch(ctx, [(10, -44), (80, -50), (66, -106)], angle=-32, spacing=4.8, width=1.0, color="ink", seed=seed + 42, alpha=0.48)
    for k, sx in enumerate((28, 48, 62)):
        brush(ctx, [(sx * 0.4 + 4, -156 + k * 14), (sx, -96), (sx + 8, -44 + k * 2)], 1.4, "ink_fade", seed=seed + 44 + k, alpha=0.62, pass2=False)
    patch = [(30, -86), (52, -90), (56, -68), (32, -64)]
    shape(ctx, patch, K.mix("umber_lt", "paper_sh", 0.35), "ink", 1.8, seed=seed + 48, smooth=False)
    for k in range(3):
        brush(ctx, [(34 + k * 7, -88), (35 + k * 7, -82)], 1.0, "ink", seed=seed + 49 + k, alpha=0.7, pass2=False)
    brush(ctx, [(12, -154), (20, -114), (16, -72)], 1.8, "paper_lt", seed=seed + 52, alpha=0.75, pass2=False)
    # cờ đuôi nheo đỏ trên đỉnh cột
    wave2 = math.sin(t * 6) * 4
    shape(ctx, [(0, -184), (26 + wave2, -178), (10 + wave2, -170), (30 + wave2, -162), (0, -160)], K.mix("red_dk", "red", 0.35), "ink", 2.0, seed=seed + 54, smooth=False)
    # đèn lồng mũi thuyền phát sáng ấm
    brush(ctx, [(78, 4), (78, -34)], 4.4, "ink", seed=seed + 58, pass2=False)
    brush(ctx, [(78, 4), (78, -34)], 2.2, "umber_dk", seed=seed + 58, pass2=False)
    glow(ctx, 78, -32, 26, "fire_lt", 0.42 + 0.08 * math.sin(t * 5), additive=True)
    shape(ctx, [(70, -28), (86, -28), (84, -44), (72, -44)], "fire_lt", "ink", 2.2, seed=seed + 59, smooth=False)
    brush(ctx, [(70, -28), (86, -28)], 2.4, "ink", seed=seed + 60, pass2=False)
    blob(ctx, 78, -46, 3.0, "ink", seed=seed + 61)
    # mỏ neo treo mạn trái
    brush(ctx, [(-84, 2), (-88, 30)], 2.2, "ink", seed=seed + 62, pass2=False)
    outline(ctx, [(-100, 30), (-88, 22), (-76, 30)], 3.4, "ink", seed=seed + 63, closed=False, double=False)
    ctx.restore()


def ice_flingomatic(ctx, x, y, s=1.0, t=0.0, show_ring=True, seed=300):
    """Máy ném tuyết: tháp sắt xám băng, nồi hơi, phễu xoay, cầu tuyết, vòng sương băng."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if show_ring:
        # vòng băng nét đứt bằng brush (không raw cairo), xoay nhẹ theo t
        rx, ry, cy = 150, 50, 14
        for seg in range(14):
            a0 = seg / 14 * TAU + t * 0.5
            a1 = a0 + 0.2
            pts = [(rx * math.cos(a), cy + ry * math.sin(a)) for a in (a0, (a0 + a1) / 2, a1)]
            brush(ctx, pts, 3.8, "ink", seed=seed + 100 + seg, amp=0.4, pass2=False)
            brush(ctx, pts, 2.2, K.mix("cream", "paper_sh", 0.2), seed=seed + 100 + seg, amp=0.3, alpha=0.92, pass2=False)
            if seg % 2 == 0:
                blob(ctx, rx * math.cos(a0), cy + ry * math.sin(a0), 4.0, K.mix("white", "dusk", 0.35), seed=seed + 120 + seg, points=4, alpha=0.85)
                blob(ctx, rx * math.cos(a0) - 1, cy + ry * math.sin(a0) - 1, 1.4, "white", seed=seed + 140 + seg, alpha=0.8)
    _shadow(ctx, 0, 14, 56, 16, 0.25)
    iron = K.mix("paper_sh", "dusk", 0.42)
    iron_dk = K.mix("dusk_dk", "ink_fade", 0.3)
    iron_lt = K.mix("paper_lt", "paper_sh", 0.35)
    # bệ đế rộng có chân vít
    base = [(-48, 14), (-38, -4), (38, -4), (48, 14), (24, 18), (-24, 18)]
    shape(ctx, base, K.mix("ink_fade", "dusk", 0.35), "ink", 3.2, seed=seed, amp=0.8)
    hatch(ctx, [(8, 12), (42, 13), (24, 17), (-4, 15)], angle=24, spacing=4.2, width=0.9, color="ink", seed=seed + 1, alpha=0.52)
    brush(ctx, [(-34, 0), (-12, -1), (14, -1)], 1.5, "paper_sh", seed=seed + 2, alpha=0.7, pass2=False)
    for bx in (-34, 34):
        blob(ctx, bx, 10, 3.0, "ink", seed=seed + 4 + bx)
        blob(ctx, bx - 0.8, 9.2, 1.0, "paper_lt", seed=seed + 6 + bx, alpha=0.7)
    # thân tháp hình hộp thuôn, hai tấm ốp + cửa sổ băng
    body = [(-32, -4), (-26, -92), (26, -92), (32, -4)]
    shape(ctx, body, iron, "ink", 3.4, seed=seed + 10, amp=0.9)
    fill_shape(ctx, [(10, -90), (26, -92), (32, -4), (12, -4)], iron_dk, seed=seed + 11, amp=0.6, alpha=0.55)
    hatch(ctx, [(8, -88), (30, -6), (10, -6)], angle=82, spacing=4.4, width=1.0, color="ink", seed=seed + 12, alpha=0.52)
    brush(ctx, [(-22, -8), (-18, -88)], 1.7, "paper_lt", seed=seed + 13, alpha=0.72, pass2=False)
    for ry in (-18, -54, -84):
        brush(ctx, [(-31 + max(0, (ry + 4) * -0.05), ry), (31 - max(0, (ry + 4) * -0.05), ry)], 1.5, "ink", seed=seed + 14 + abs(ry), alpha=0.65, pass2=False)
        brush(ctx, [(-28, ry - 2), (6, ry - 2)], 0.9, "paper_sh", seed=seed + 17 + abs(ry), alpha=0.55, pass2=False)
    for rx, ry in ((-22, -74), (20, -74), (-24, -10), (24, -10), (-18, -44), (18, -44)):
        blob(ctx, rx, ry, 2.2, "cream", seed=seed + 20 + rx + ry, alpha=0.85)
        blob(ctx, rx - 0.6, ry - 0.6, 0.8, "white", seed=seed + 30 + rx + ry, alpha=0.8)
    # đồng hồ nhiệt độ & băng tuyết đóng ở hông
    dial = [(12 * math.cos(a), -64 + 12 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]]
    shape(ctx, dial, "cream", "ink", 2.2, seed=seed + 22, amp=0.4)
    brush(ctx, [(0, -64), (-5, -70)], 1.6, "red_dk", seed=seed + 23, pass2=False)
    blob(ctx, 0, -64, 1.8, "ink", seed=seed + 24)
    for k, (ix, iy, il) in enumerate(((-30, -36, -12), (-28, -28, -16), (-12, -92, -10), (4, -92, -12), (24, -34, 10))):
        icicle = [(ix - 3, iy), (ix + 3, iy), (ix + il * 0.4, iy + 12), (ix + il * 0.5, iy + 18)]
        shape(ctx, icicle, K.mix("cream", "paper_lt", 0.4), "ink", 1.6, seed=seed + 25 + k, smooth=False)
        brush(ctx, [(ix - 1.2, iy + 2), (ix + il * 0.3, iy + 14)], 0.9, "white", seed=seed + 31 + k, alpha=0.75, pass2=False)
    # nồi hơi trên đỉnh + phễu xoay phủ tuyết
    shape(ctx, [(-22, -92), (-26, -112), (26, -112), (22, -92)], K.mix("ink_fade", "dusk", 0.4), "ink", 2.8, seed=seed + 40, smooth=False)
    hatch(ctx, [(6, -110), (24, -94), (6, -94)], angle=46, spacing=4.0, width=0.9, color="ink", seed=seed + 41, alpha=0.5)
    brush(ctx, [(-20, -108), (-4, -110), (10, -110)], 1.4, "paper_lt", seed=seed + 42, alpha=0.7, pass2=False)
    for k in range(2):
        u = (t * 0.6 + k * 0.5) % 1.0
        blob(ctx, 28 + u * 22, -120 - u * 28, 8 + u * 9, "paper_lt", seed=seed + 44 + k, points=7, alpha=(1 - u) * 0.55 * 0.6)
    ctx.save(); ctx.translate(0, -112); ctx.rotate(math.sin(t * 2.0) * 0.22)
    funnel = [(-14, 6), (-34, -42), (34, -42), (14, 6)]
    shape(ctx, funnel, K.mix("cream", "paper_sh", 0.22), "ink", 3.0, seed=seed + 50, amp=0.8)
    hatch(ctx, [(-28, -38), (-4, 2), (-16, 2)], angle=64, spacing=4.6, width=0.9, color="ink", seed=seed + 51, alpha=0.5)
    brush(ctx, [(-12, 2), (-26, -36), (-30, -38)], 1.5, "paper_lt", seed=seed + 52, alpha=0.8, pass2=False)
    shape(ctx, [(-36, -42), (-28, -50), (28, -50), (36, -42), (0, -36)], K.mix("paper_lt", "cream", 0.4), "ink", 2.4, seed=seed + 53, smooth=False)
    # cầu tuyết trong phễu + hạt tuyết văng
    blob(ctx, 0, -44, 9.5, K.mix("white", "paper_sh", 0.2), seed=seed + 54)
    outline(ctx, [(9.5 * math.cos(a), -44 + 9.5 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 2.0, "ink", seed=seed + 55, closed=True, double=False)
    blob(ctx, -3, -47, 3.0, "white", seed=seed + 56, alpha=0.9)
    for k in range(3):
        sx = 36 + k * 10 + math.sin(t * 5 + k) * 4; sy = -40 + k * 8
        blob(ctx, sx, sy, 2.2 - k * 0.3, "paper_lt", seed=seed + 57 + k, alpha=0.85)
    ctx.restore()
    # biểu tượng bông tuyết trên ngực máy
    for k in range(3):
        a = k * math.pi / 3
        brush(ctx, [(0 - math.cos(a) * 9, -36 - math.sin(a) * 9), (0 + math.cos(a) * 9, -36 + math.sin(a) * 9)], 1.8, "paper_lt", seed=seed + 60 + k, alpha=0.85, pass2=False)
    blob(ctx, 0, -36, 2.4, "white", seed=seed + 64)
    ctx.restore()


def shadow_manipulator(ctx, x, y, s=1.0, t=0.0, seed=310):
    """Tam giác ma thuật đá đen khắc cổ ngữ, ngọc tím lơ lửng, tay bóng vươn ra."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 12, 62, 18, 0.28)
    body_c = K.mix("ink_soft", "dusk_dk", 0.35)
    body_dk = K.mix("ink", "night", 0.45)
    # bệ đá 2 bậc
    shape(ctx, [(-58, 14), (-48, 0), (48, 0), (58, 14), (2, 20)], K.mix("ink_fade", "dusk_dk", 0.45), "ink", 3.2, seed=seed + 50, amp=0.8)
    hatch(ctx, [(10, 12), (50, 11), (20, 18)], angle=22, spacing=4.2, width=0.9, color="ink", seed=seed + 51, alpha=0.55)
    brush(ctx, [(-44, 4), (-12, 2), (16, 2)], 1.5, "paper_sh", seed=seed + 52, alpha=0.62, pass2=False)
    # khối tam giác chính
    tri = [(-54, 2), (0, -152), (54, 2)]
    shape(ctx, tri, body_c, "ink", 3.8, seed=seed, amp=1.0, smooth=False)
    # mặt phải sẫm + mặt trái gạch bóng
    fill_shape(ctx, [(2, -148), (52, 0), (8, 2), (4, -70)], body_dk, seed=seed + 1, amp=0.8, alpha=0.62, smooth=False)
    hatch(ctx, [(-50, 0), (-2, -142), (-2, 0)], angle=62, spacing=4.4, width=1.0, color="ink", seed=seed + 2, alpha=0.55)
    brush(ctx, [(0, -146), (48, -2)], 1.7, "paper_sh", seed=seed + 3, alpha=0.66, pass2=False)
    brush(ctx, [(-50, -2), (-2, -140)], 1.3, K.mix("dusk", "paper_sh", 0.4), seed=seed + 4, alpha=0.58, pass2=False)
    # khắc cổ ngữ: vòng tròn, ký tự, đường gãy
    inner = [(-32, -8), (0, -112), (32, -8)]
    fill_shape(ctx, inner, "night", seed=seed + 5, smooth=False)
    outline(ctx, inner, 2.2, "ink", seed=seed + 6, closed=True, double=False)
    for k, (ry, hw) in enumerate(((-26, 22), (-56, 15), (-84, 8))):
        brush(ctx, [(-hw, ry), (hw, ry)], 1.3, "ink_mist", seed=seed + 7 + k, alpha=0.6, pass2=False)
    for k, (gx, gy, gs) in enumerate(((-24, -6, 1), (22, -6, 1), (-12, -40, 0.8), (14, -40, 0.8), (0, -72, 0.7))):
        col_g = K.mix("red_dk", "dusk", 0.4)
        brush(ctx, [(gx - 4 * gs, gy - 4 * gs), (gx + 4 * gs, gy + 4 * gs)], 1.8, col_g, seed=seed + 10 + k, alpha=0.85, pass2=False)
        brush(ctx, [(gx + 4 * gs, gy - 4 * gs), (gx - 2 * gs, gy + 4 * gs)], 1.8, col_g, seed=seed + 16 + k, alpha=0.85, pass2=False)
    # vết nứt + đinh tán đá
    brush(ctx, [(10, -128), (18, -108), (12, -92), (22, -76)], 1.4, "ink", seed=seed + 20, alpha=0.8, pass2=False)
    for rx, ry in ((-44, -6), (44, -6), (-16, -118), (16, -118)):
        blob(ctx, rx, ry, 2.4, K.mix("ink_fade", "dusk", 0.4), seed=seed + 22 + rx + ry)
        blob(ctx, rx - 0.6, ry - 0.7, 0.9, "paper_sh", seed=seed + 26 + rx + ry, alpha=0.65)
    # tay bóng vươn từ hai cạnh
    for side in (-1, 1):
        wave = math.sin(t * 2.2 + side) * 5
        arm = [(side * 38, -40), (side * 62, -56 + wave), (side * 78, -84 + wave)]
        brush(ctx, arm, 9.0, "ink", seed=seed + 30 + side, amp=0.8, taper_start=1.0, taper_end=0.3, pass2=False)
        brush(ctx, arm, 5.0, body_dk, seed=seed + 30 + side, amp=0.7, taper_start=1.0, taper_end=0.3, pass2=False)
        for k, dx in enumerate((-6, 0, 6)):
            brush(ctx, [(side * 78, -84 + wave), (side * (88 + dx), -98 + wave + abs(dx) * -0.3)], 2.4, "ink", seed=seed + 32 + side * 3 + k, taper_end=0.15, pass2=False)
    # ngọc tím lơ lửng có mặt cắt + quầng sáng
    bob = math.sin(t * 3.5) * 8
    pg = K.mix("dusk", "red", 0.36)
    glow(ctx, 0, -68 + bob, 46, pg, 0.52 + 0.08 * math.sin(t * 4), additive=True)
    gem = [(0, -92 + bob), (17, -68 + bob), (0, -44 + bob), (-17, -68 + bob)]
    shape(ctx, gem, pg, "ink", 2.8, seed=seed + 40, amp=0.5, smooth=False)
    fill_shape(ctx, [(0, -90 + bob), (15, -68 + bob), (0, -66 + bob)], K.mix(pg, "white", 0.38), seed=seed + 41, smooth=False, alpha=0.85)
    fill_shape(ctx, [(-15, -68 + bob), (0, -66 + bob), (0, -46 + bob)], K.mix(pg, "ink", 0.35), seed=seed + 42, smooth=False, alpha=0.75)
    brush(ctx, [(0, -90 + bob), (0, -46 + bob)], 1.2, "ink", seed=seed + 43, alpha=0.7, pass2=False)
    brush(ctx, [(-13, -68 + bob), (13, -68 + bob)], 1.2, "ink", seed=seed + 44, alpha=0.7, pass2=False)
    blob(ctx, -4, -76 + bob, 3.0, "white", seed=seed + 45, alpha=0.85)
    # mảnh ngọc vụn bay quanh
    for k in range(3):
        a = t * 1.8 + k * 2.1
        blob(ctx, math.cos(a) * 30, -68 + bob + math.sin(a) * 14, 3.2 - k * 0.4, K.mix(pg, "white", 0.2), seed=seed + 46 + k, points=4, alpha=0.85)
    ctx.restore()


def scaled_furnace(ctx, x, y, s=1.0, t=0.0, seed=320):
    """Lò sưởi vảy rồng: vòm vảy xếp lớp, sừng hai bên, cửa song sắt lửa bập bùng."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 12, 68, 20, 0.27)
    shell = K.mix("ink_fade", "umber_dk", 0.42)
    shell_lt = K.mix(shell, "paper_sh", 0.34)
    shell_dk = K.mix(shell, "ink", 0.36)
    # 2 sừng rồng cong hai bên
    for side in (-1, 1):
        horn = [(side * 46, -62), (side * 76, -76), (side * 88, -108), (side * 84, -132)]
        brush(ctx, horn, 14.0, "ink", seed=seed + (60 if side > 0 else 61), amp=0.9, taper_start=1.0, taper_end=0.18, pass2=False)
        brush(ctx, horn, 8.4, K.mix("umber_dk", "paper_sh", 0.35), seed=seed + (60 if side > 0 else 61), amp=0.8, taper_start=1.0, taper_end=0.18, pass2=False)
        brush(ctx, [(side * 54, -70), (side * 74, -88)], 1.3, "paper_lt", seed=seed + (62 if side > 0 else 63), alpha=0.65, pass2=False)
    # vòm lò lớn + mặt tối phải
    dome = [(-60, 10), (-58, -30), (-44, -66), (-20, -92), (8, -102), (34, -92), (54, -62), (60, -26), (58, 10)]
    shape(ctx, dome, shell, "ink", 3.6, seed=seed, amp=1.0)
    fill_shape(ctx, [(8, -100), (34, -92), (54, -62), (60, -26), (58, 8), (24, 10), (30, -32), (22, -72)], shell_dk, seed=seed + 1, amp=0.8, alpha=0.6)
    hatch(ctx, [(10, -96), (56, -58), (56, 6), (20, 8), (30, -30), (22, -70)], angle=46, spacing=4.4, width=1.0, color="ink", seed=seed + 2, alpha=0.55)
    hatch(ctx, [(-54, -4), (-22, 8), (-48, 8)], angle=36, spacing=4.2, width=0.9, color="ink", seed=seed + 3, alpha=0.48)
    # 3 hàng vảy rồng xếp lớp
    for row, (ry, n, r) in enumerate(((-78, 5, 10), (-58, 6, 11), (-38, 7, 11.5))):
        for k in range(n):
            cx = -52 + k * (104 / (n - 1)) + (6 if row % 2 else 0) * (1 if k % 2 else -1)
            if abs(cx) > 52: continue
            pts = [(cx + r * math.cos(a), ry + r * 0.9 * math.sin(a)) for a in [0.15 + i / 8 * (math.pi - 0.3) for i in range(9)]]
            brush(ctx, pts, 2.2, "ink", seed=seed + 10 + row * 10 + k, amp=0.5, pass2=False)
            brush(ctx, [(cx - r * 0.42, ry + r * 0.5), (cx, ry - r * 0.5)], 1.4, shell_lt, seed=seed + 40 + row * 10 + k, alpha=0.66, pass2=False)
    # gờ đá/đồng quanh cửa lò + đinh tán
    rim = [(-34, 10), (-32, -40), (-16, -62), (0, -68), (16, -62), (32, -40), (34, 10)]
    shape(ctx, rim, K.mix("umber_dk", "ink", 0.22), "ink", 3.0, seed=seed + 80, amp=0.7)
    hatch(ctx, [(10, -58), (32, -38), (32, 8), (14, 8)], angle=52, spacing=4.2, width=0.9, color="ink", seed=seed + 81, alpha=0.52)
    brush(ctx, [(-28, -36), (-14, -56), (0, -62)], 1.5, "paper_sh", seed=seed + 82, alpha=0.68, pass2=False)
    for k, (rx, ry) in enumerate(((-28, -22), (-26, -44), (0, -64), (26, -44), (28, -22), (-28, 2), (28, 2))):
        blob(ctx, rx, ry, 2.3, K.mix("paper_sh", "umber_lt", 0.4), seed=seed + 83 + k)
        blob(ctx, rx - 0.7, ry - 0.7, 0.8, "paper_lt", seed=seed + 90 + k, alpha=0.75)
    # lòng lò: lửa nhiều lớp khuếch tán + song sắt
    door = [(-24, 6), (-22, -38), (-10, -54), (0, -58), (10, -54), (22, -38), (24, 6)]
    fill_shape(ctx, door, "night", seed=seed + 100)
    pulse = 0.86 + 0.14 * math.sin(t * 9 + seed)
    glow(ctx, 0, -20, 64, "fire", 0.38 * pulse, additive=True)
    fill_shape(ctx, [(-20, 5), (-17, -32), (-6, -46), (4, -48), (14, -38), (18, -30), (20, 5)], "fire_dk", seed=seed + 101, amp=0.8, alpha=0.95)
    fill_shape(ctx, [(-13, 5), (-11, -24), (-3 + math.sin(t * 11) * 2, -38), (4, -30), (10, -22), (12, 5)], "fire", seed=seed + 102, amp=0.8, alpha=0.95)
    fill_shape(ctx, [(-6, 5), (-4, -16), (0 + math.sin(t * 13) * 1.5, -26), (4, -14), (6, 5)], "fire_lt", seed=seed + 103, amp=0.6, alpha=0.95)
    for bx in (-10, 10):
        brush(ctx, [(bx, 5), (bx - bx * 0.06, -44)], 2.6, "ink", seed=seed + 104 + bx, pass2=False)
        brush(ctx, [(bx - 0.6, 0), (bx - bx * 0.08, -38)], 0.9, "paper_sh", seed=seed + 106 + bx, alpha=0.55, pass2=False)
    brush(ctx, [(-22, -22), (0, -26), (22, -22)], 2.8, "ink", seed=seed + 108, pass2=False)
    brush(ctx, [(-21, -24), (0, -28), (21, -24)], 0.9, "paper_sh", seed=seed + 109, alpha=0.55, pass2=False)
    # lưỡi lửa liếm mép trên + khói + tàn lửa
    for k in range(3):
        fx = -12 + k * 12 + math.sin(t * 7 + k) * 3
        fh = 16 + 6 * math.sin(t * 9 + k * 2)
        shape(ctx, [(fx - 6, -44), (fx - 2, -44 - fh * 0.5), (fx + math.sin(t * 8 + k) * 4, -44 - fh), (fx + 3, -44 - fh * 0.4), (fx + 6, -44)], "fire" if k != 1 else "fire_lt", "ink", 2.0, seed=seed + 110 + k, amp=0.9, smooth=True)
    for k in range(3):
        u = (t * 0.55 + k * 0.33) % 1.0
        blob(ctx, -6 + k * 8 + math.sin(t * 2 + k) * 6, -76 - u * 46, 7 + u * 11, "paper_sh", seed=seed + 120 + k, points=8, alpha=(1 - u) * 0.42, sx=1.2, sy=0.9)
    for k in range(3):
        u = (t * 1.1 + k * 0.37) % 1.0
        blob(ctx, math.sin(t * 5 + k * 2) * 14, -30 - u * 58, 2.0 - u * 0.8, "fire_lt", seed=seed + 130 + k, alpha=(1 - u) * 0.85)
    # highlight mui vòm trên-trái + đinh tán đỉnh
    brush(ctx, [(-52, -26), (-40, -62), (-18, -86), (6, -94)], 2.0, "paper_lt", seed=seed + 140, amp=0.8, alpha=0.7, pass2=False)
    blob(ctx, -22, -76, 12, "white", seed=seed + 141, alpha=0.14, sx=1.4, sy=0.6)
    ctx.restore()


# ---------------------------------------------------------------- QA contact sheet
if __name__ == "__main__":
    import tempfile
    out_dir = os.path.join(tempfile.gettempdir(), "kb_qa")
    os.makedirs(out_dir, exist_ok=True)
    surf, ctx = K.new_frame("paper")
    cells = [
        ("werepig", lambda c, x, y: werepig(c, x, y, 1.35, 0.4)),
        ("tallbird", lambda c, x, y: tallbird(c, x, y, 1.05, 0.4)),
        ("spider_queen", lambda c, x, y: spider_mob(c, x, y, 0.95, 0.3, True)),
        ("treeguard", lambda c, x, y: treeguard(c, x, y, 0.88, 0.4)),
        ("deerclops", lambda c, x, y: deerclops(c, x, y, 0.82, 0.4, 1, 0.65)),
        ("moose+tornado", lambda c, x, y: (moose_goose(c, x - 46, y, 0.88, 0.3, 1, 0.7), mosling_tornado(c, x + 90, y, 0.82, 0.4))),
        ("dragonfly", lambda c, x, y: dragonfly(c, x, y + 10, 0.95, 0.4, 1, True)),
        ("eye_of_terror P2", lambda c, x, y: eye_of_terror(c, x, y - 80, 1.25, 0.4, True)),
        ("sailboat", lambda c, x, y: sailboat(c, x, y - 10, 1.05, 0.4)),
        ("flingomatic", lambda c, x, y: ice_flingomatic(c, x, y, 0.82, 0.4, True)),
        ("shadow_manip", lambda c, x, y: shadow_manipulator(c, x, y, 1.15, 0.4)),
        ("scaled_furnace", lambda c, x, y: scaled_furnace(c, x, y, 1.2, 0.4)),
    ]
    for i, (lbl, fn) in enumerate(cells):
        cx = 180 + (i % 3) * 360; cy = 360 + (i // 3) * 440
        fn(ctx, cx, cy)
        K.draw_text(ctx, lbl, cx, cy + 56, K.FONT_SANS, 24, "ink", "cm")
    K.apply_paper(ctx, 0.32)
    p = os.path.join(out_dir, "props_dst_bosses_qa.png")
    K.save_png(surf, p)
    print("Saved", p)

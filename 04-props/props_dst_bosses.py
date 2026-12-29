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
    ctx.save(); ctx.translate(x + lunge * 16 * facing, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 10, 52, 16, 0.26)
    c = K.mix("dusk_dk", "ink_soft", 0.5)
    for lx in (-22, 16):
        brush(ctx, [(lx, -26), (lx + math.sin(t * 10 + lx) * 8, 8)], 12.0, "ink", seed=seed + lx, amp=0.8, pass2=False)
        brush(ctx, [(lx, -26), (lx + math.sin(t * 10 + lx) * 8, 8)], 7.0, c, seed=seed + lx, amp=0.6, pass2=False)
    body = [(44 * math.cos(a), -56 + 40 * math.sin(a) * (1.0 + 0.08 * math.sin(a * 9))) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, body, c, "ink", 3.4, seed=seed + 10, amp=1.2)
    hatch(ctx, [(-42, -62), (0, -18), (-36, -20)], angle=46, spacing=4.6, width=1.0, color="ink", seed=seed + 11, alpha=0.58)
    for fx, fy in ((-18, -74), (0, -78), (-14, -48), (6, -46)):
        brush(ctx, [(fx, fy), (fx - 7, fy + 11)], 1.6, "ink", seed=seed + 30 + fx, alpha=0.48, pass2=False)
    brush(ctx, [(-26, -84), (0, -94), (26, -84)], 1.4, "paper_sh", seed=seed + 32, alpha=0.38, pass2=False)
    # tay vồ vuốt nhọn có viền mực
    brush(ctx, [(24, -64), (62, -52), (76, -34)], 13.0, "ink", seed=seed + 15, amp=0.9, pass2=False)
    brush(ctx, [(24, -64), (62, -52), (76, -34)], 7.5, c, seed=seed + 15, amp=0.7, pass2=False)
    for cl in (-5, 3):
        brush(ctx, [(74, -34), (86 + cl, -20)], 5.6, "ink", seed=seed + 16 + cl, taper_end=0.1, pass2=False)
        brush(ctx, [(74, -34), (86 + cl, -20)], 3.0, "white", seed=seed + 16 + cl, taper_end=0.1, pass2=False)
    # tai nhọn + mõm lợn nanh cong + mắt trăng xanh sáng!
    shape(ctx, [(-10, -90), (-2, -118), (10, -92)], c, "ink", 2.8, seed=seed + 18, smooth=False)
    shape(ctx, [(12, -92), (24, -120), (32, -88)], c, "ink", 2.8, seed=seed + 19, smooth=False)
    blob(ctx, 42, -66, 15, "skin_sh", seed=seed + 20, sx=1.1, sy=0.78)
    brush(ctx, [(44, -56), (62, -68)], 4.8, "white", seed=seed + 21, amp=0.4, pass2=False)
    glow(ctx, 22, -78, 22, (0.65, 0.85, 1.0), 0.55, additive=True)
    blob(ctx, 22, -78, 5.2, "white", seed=seed + 22)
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
    sc = s * (1.85 if queen else 1.0)
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
    _shadow(ctx, 0, 8, 44, 14, 0.25)
    # 8 chân gập khớp
    for side in (-1, 1):
        for k in range(3):
            wob = math.sin(t * 11 + k * 1.4 + side) * 6.0
            kx = side * (36 + k * 6); ky = -40 + k * 8 + wob
            brush(ctx, [(side * 16, -24 + k * 5), (kx, ky), (side * (46 + k * 6), 4 + wob * 0.4)], 4.8, "ink", seed=seed + side * 10 + k, amp=0.5, pass2=False)
            blob(ctx, kx, ky, 2.0, "ink_fade", seed=seed + 40 + side * 10 + k, alpha=0.7)
    body = [(32 * math.cos(a), -28 + 26 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]]
    shape(ctx, body, "night" if not queen else "ink_soft", "ink", 3.0, seed=seed + 20, amp=1.0)
    hatch(ctx, [(-28, -30), (2, -4), (-22, -6)], angle=42, spacing=4.2, width=0.9, color="ink", seed=seed + 25, alpha=0.55)
    brush(ctx, [(-18, -46), (2, -52), (18, -44)], 1.3, "paper_sh", seed=seed + 26, alpha=0.42, pass2=False)
    if queen:
        # bụng gai + vòng trứng trắng sau lưng + hatch
        blob(ctx, -18, -46, 18, "ink", seed=seed + 22, sx=1.1, sy=0.95)
        hatch(ctx, [(-34, -46), (-8, -32), (-30, -34)], angle=46, spacing=4.2, width=0.9, color="ink_fade", seed=seed + 27, alpha=0.38)
        for ex, ey in ((-24, -48), (-12, -52), (-16, -38)):
            blob(ctx, ex, ey, 4.5, "paper_lt", seed=seed + ex, alpha=0.8)
    # chùm mắt đỏ/trắng sáng
    for ex, ey, r in ((8, -30, 5.0), (20, -28, 4.2), (14, -22, 3.0)):
        blob(ctx, ex, ey, r, "red" if queen else "white", seed=seed + int(ex))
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
    hatch(ctx, [(-42, -182), (4, -144), (-34, -144)], angle=-42, spacing=5.2, width=1.0, color="ink_fade", seed=seed + 12, alpha=0.32)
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
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 12, 76, 20, 0.24)
    for lx in (-22, 18):
        brush(ctx, [(lx, -34), (lx, 10)], 9.0, "fire_dk", seed=seed + lx, amp=0.6, pass2=False)
    body = [(62 * math.cos(a), -74 + 44 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, body, K.mix("paper_dk", "ink_fade", 0.22), "ink", 3.4, seed=seed + 10, amp=1.3)
    hatch(ctx, [(-58, -76), (-2, -32), (-52, -38)], angle=48, spacing=4.6, width=1.0, color="ink", seed=seed + 11, alpha=0.46)
    brush(ctx, [(-22, -108), (10, -116), (34, -104)], 1.4, "paper_lt", seed=seed + 25, alpha=0.52, pass2=False)
    # cổ dài có viền mực + đầu tròn có viền + sừng + mỏ cam há rộng khi hú!
    brush(ctx, [(34, -96), (50, -148), (62, -184)], 28.0, "ink", seed=seed + 12, amp=1.0, pass2=False)
    brush(ctx, [(34, -96), (50, -148), (62, -184)], 20.0, K.mix("paper_dk", "ink_fade", 0.20), seed=seed + 12, amp=0.9, pass2=False)
    # cánh gập trên thân + gạch lông
    shape(ctx, [(-38, -82), (-4, -104), (24, -76), (-18, -56)], "paper_sh", "ink", 2.8, seed=seed + 13)
    hatch(ctx, [(-34, -80), (14, -74), (-16, -58)], angle=32, spacing=4.4, width=0.9, color="ink", seed=seed + 26, alpha=0.48)
    head = [(64 + 22 * math.cos(a), -190 + 21 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]]
    shape(ctx, head, "paper_lt", "ink", 3.2, seed=seed + 14)
    for sx in (-12, 12):
        brush(ctx, [(64 + sx, -208), (64 + sx * 2.2, -238)], 9.5, "ink", seed=seed + 16 + sx, amp=0.8, pass2=False)
        brush(ctx, [(64 + sx, -208), (64 + sx * 2.2, -238)], 5.5, "umber_dk", seed=seed + 16 + sx, amp=0.7, pass2=False)
    if honk > 0.1:
        shape(ctx, [(78, -196), (118, -212), (96, -188), (116, -172), (76, -182)], "fire_dk", "ink", 2.6, seed=seed + 18, smooth=False)
        for r in (44, 72):
            ctx.new_path(); ctx.arc(124, -190, r * honk, -0.7, 0.7)
            ctx.set_source_rgba(*K.col("white", 0.65 * (1 - r / 90))); ctx.set_line_width(4.0); ctx.stroke()
    else:
        shape(ctx, [(78, -194), (114, -186), (78, -178)], "fire_dk", "ink", 2.4, seed=seed + 19, smooth=False)
    blob(ctx, 70, -194, 4.0, "ink", seed=seed + 20)
    ctx.restore()


def mosling_tornado(ctx, x, y, s=1.0, t=0.0, seed=265):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # Phễu lốc xoáy hình nón nghiêng mềm + dải gió xoắn ốc
    cone = [(-16, 4), (-36, -42), (-54, -92), (-74, -158), (74, -158), (56, -92), (38, -42), (16, 4)]
    fill_shape(ctx, cone, "ink_mist", seed=seed + 1, amp=1.6, alpha=0.26)
    for i in range(7):
        yy = -12 - i * 22
        rr = 18 + i * 9
        sw = math.sin(t * 14 + i * 0.9) * (6 + i * 1.1)
        pts = [(-rr + sw, yy + 3), (-rr * 0.35 + sw, yy - 8), (rr * 0.45 + sw, yy - 6), (rr + sw, yy + 4)]
        brush(ctx, pts, 9.5 - i * 0.4, "ink_mist", seed=seed + i, amp=1.4, alpha=0.62, pass2=False)
        brush(ctx, [(-rr * 0.78 + sw, yy - 1), (rr * 0.65 + sw, yy - 5)], 1.5, "ink", seed=seed + 20 + i, alpha=0.48, pass2=False)
    brush(ctx, [(-46, -138), (22, -96), (-18, -52), (12, -16)], 2.2, "ink", seed=seed + 30, alpha=0.42, pass2=False)
    # mấu sừng bé + mắt trắng giận dữ giữa vòi rồng (woodcut hatch)
    cx = math.sin(t * 14) * 6
    shape(ctx, [(cx + 22 * math.cos(a), -84 + 20 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]], K.mix("sage", "ink", 0.25), "ink", 2.8, seed=seed + 10)
    hatch(ctx, [(cx - 18, -86), (cx, -68), (cx - 14, -70)], angle=45, spacing=4.2, width=0.9, color="ink", seed=seed + 13, alpha=0.48)
    blob(ctx, cx - 7, -88, 4.2, "white", seed=seed + 11)
    blob(ctx, cx + 7, -88, 4.2, "white", seed=seed + 12)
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
    hover = math.sin(t * 4.5) * 14
    ctx.save(); ctx.translate(x, y + hover); ctx.scale(s, s)
    glow(ctx, 0, 0, 128, "red" if phase2 else "white", 0.42, additive=True)
    # gân đuôi bay phía sau
    for dy in (-22, 0, 22):
        brush(ctx, [(-56, dy), (-98, dy + math.sin(t * 8 + dy) * 14), (-124, dy)], 7.0, "red_dk", seed=seed + dy, amp=1.4, taper_start=1.0, taper_end=0.1, pass2=False)
    ball = [(68 * math.cos(a), 64 * math.sin(a)) for a in [i / 24 * TAU for i in range(24)]]
    shape(ctx, ball, K.mix("cream", "paper_sh", 0.20), "ink", 3.8, seed=seed, amp=1.0)
    hatch(ctx, [(-56, -8), (-6, 52), (-46, 36)], angle=48, spacing=4.6, width=1.0, color="ink", seed=seed + 3, alpha=0.40)
    brush(ctx, [(-38, -48), (-8, -60), (22, -52)], 1.6, "paper_lt", seed=seed + 4, alpha=0.62, pass2=False)
    # tia gân đỏ
    for a in (2.2, 2.7, 3.2, 3.7, 4.1):
        brush(ctx, [(math.cos(a) * 62, math.sin(a) * 58), (math.cos(a) * 32, math.sin(a) * 30)], 2.6, "red", seed=seed + int(a * 10), alpha=0.75, pass2=False)
    if phase2:
        # Xé đôi thành hàm răng nanh đỏ rực (khít gọn trong viền cầu mắt!)
        jaw = [(18, -42), (56, -24), (42, 0), (56, 24), (18, 42), (24, 0)]
        shape(ctx, jaw, K.mix("red_dk", "ink", 0.16), "ink", 3.2, seed=seed + 10, smooth=False)
        for ty in (-26, -12, 12, 26):
            shape(ctx, [(44, ty - 5), (26, ty), (44, ty + 5)], "white", "ink", 1.4, seed=seed + 20 + ty, smooth=False)
    else:
        blob(ctx, 22, 0, 26, "red", seed=seed + 30)
        blob(ctx, 26, 0, 12, "ink", seed=seed + 31)
        blob(ctx, 18, -8, 5.5, "white", seed=seed + 32, alpha=0.92)
    ctx.restore()


# ---------------------------------------------------------------- 9. THUYỀN BUỒM, MÁY NÉM TUYẾT, MÁY MA THUẬT, LÒ SƯỞI
def sailboat(ctx, x, y, s=1.0, t=0.0, seed=290):
    bob = math.sin(t * 2.8) * 6
    ctx.save(); ctx.translate(x, y + bob); ctx.scale(s, s)
    # vòng nước sóng quanh thuyền
    outline(ctx, [(98 * math.cos(a), 14 + 34 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]], 3.0, "white", seed=seed, alpha=0.72, closed=True, double=False)
    deck = [(86 * math.cos(a), 4 + 30 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, deck, K.mix("umber", "umber_dk", 0.30), "ink", 3.2, seed=seed + 1, amp=0.8)
    hatch(ctx, [(-84, 6), (0, 32), (-74, 24)], angle=0, spacing=5.2, width=1.0, color="ink", seed=seed + 3, alpha=0.42)
    for vx in (-50, -18, 16, 48):
        brush(ctx, [(vx, -16), (vx, 24)], 1.6, "ink", seed=seed + 10 + vx, alpha=0.62, pass2=False)
    # cột buồm + buồm trắng cong phồng gió có gạch bóng vải
    brush(ctx, [(0, 4), (0, -172)], 9.0, K.mix("umber_dk", "ink", 0.34), seed=seed + 20, amp=0.5, pass2=False)
    sail = [(2, -162), (76, -110), (88, -46), (4, -36), (26, -98)]
    shape(ctx, sail, "cream", "ink", 2.8, seed=seed + 22, amp=0.9)
    hatch(ctx, [(8, -50), (82, -48), (66, -108)], angle=-28, spacing=5.5, width=0.9, color="ink_fade", seed=seed + 23, alpha=0.32)
    # mỏ neo nhỏ
    blob(ctx, -46, 0, 9, "ink_mist", seed=seed + 25)
    ctx.restore()


def ice_flingomatic(ctx, x, y, s=1.0, t=0.0, show_ring=True, seed=300):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if show_ring:
        ctx.save()
        ctx.set_dash([14, 10])
        ctx.new_path(); ctx.scale(1.0, 0.34); ctx.arc(0, 12, 195, 0, TAU)
        ctx.set_source_rgba(*K.col("fire_lt", 0.72)); ctx.set_line_width(4.0); ctx.stroke()
        ctx.restore()
    _shadow(ctx, 0, 10, 48, 14, 0.24)
    iron = K.mix("paper_sh", "dusk", 0.38)
    body = [(-34, 8), (-28, -74), (28, -74), (34, 8)]
    shape(ctx, body, iron, "ink", 3.0, seed=seed)
    hatch(ctx, [(-32, -70), (-6, 6), (-32, 6)], angle=84, spacing=4.6, width=1.0, color="ink", seed=seed + 1, alpha=0.45)
    for rx, ry in ((-24, -66), (24, -66), (-28, 0), (28, 0)):
        blob(ctx, rx, ry, 2.0, "cream", seed=seed + 10 + rx + ry, alpha=0.8)
    blob(ctx, 0, -34, 14, "fire", seed=seed + 2, alpha=0.90)
    outline(ctx, [(14 * math.cos(a), -34 + 14 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]], 2.0, "ink", seed=seed + 3, closed=True, double=False)
    # phễu xoay trên đỉnh bắn cầu tuyết
    ctx.save(); ctx.translate(0, -76); ctx.rotate(math.sin(t * 2.0) * 0.25)
    shape(ctx, [(-18, 0), (-36, -44), (36, -44), (18, 0)], "cream", "ink", 2.8, seed=seed + 5)
    hatch(ctx, [(-32, -42), (-4, -2), (-16, -2)], angle=65, spacing=4.8, width=0.9, color="ink_fade", seed=seed + 6, alpha=0.42)
    ctx.restore()
    ctx.restore()


def shadow_manipulator(ctx, x, y, s=1.0, t=0.0, seed=310):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 10, 56, 16, 0.26)
    tri = [(-56, 8), (0, -148), (56, 8)]
    shape(ctx, tri, K.mix("ink_soft", "ink", 0.18), "ink", 3.6, seed=seed, smooth=False)
    hatch(ctx, [(-52, 6), (-2, -138), (0, 6)], angle=62, spacing=4.4, width=1.0, color="ink", seed=seed + 5, alpha=0.52)
    brush(ctx, [(2, -142), (50, 4)], 1.4, "paper_sh", seed=seed + 6, alpha=0.38, pass2=False)
    for ry in (-32, -62, -96):
        hw = 28 if ry == -32 else (20 if ry == -62 else 11)
        brush(ctx, [(-hw, ry), (hw, ry)], 1.2, "ink_mist", seed=seed + abs(ry), alpha=0.42, pass2=False)
    inner = [(-32, -8), (0, -112), (32, -8)]
    fill_shape(ctx, inner, "night", seed=seed + 1, smooth=False)
    # ngọc tím lơ lửng
    bob = math.sin(t * 3.5) * 8
    pg = K.mix("dusk", "red", 0.42)
    glow(ctx, 0, -68 + bob, 44, pg, 0.62, additive=True)
    shape(ctx, [(0, -90 + bob), (16, -68 + bob), (0, -46 + bob), (-16, -68 + bob)], pg, "ink", 2.6, seed=seed + 4, smooth=False)
    ctx.restore()


def scaled_furnace(ctx, x, y, s=1.0, t=0.0, seed=320):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 12, 66, 20, 0.26)
    dome = [(-58 * math.cos(i / 16 * math.pi), 6 - 102 * math.sin(i / 16 * math.pi)) for i in range(17)]
    shape(ctx, dome, K.mix("ink_fade", "ink", 0.42), "ink", 3.4, seed=seed, amp=1.0)
    hatch(ctx, [(-56, -8), (-6, -98), (-26, 4)], angle=44, spacing=4.2, width=1.1, color="ink", seed=seed + 1, alpha=0.60)
    for ry in (-32, -62):
        brush(ctx, [(-50 if ry == -32 else -36, ry), (50 if ry == -32 else 36, ry)], 1.4, "paper_sh", seed=seed + abs(ry), alpha=0.32, pass2=False)
    glow(ctx, 0, -34, 88, "fire", 0.58 + 0.08 * math.sin(t * 10), additive=True)
    door = [(-26, 6), (-22, -46), (0, -60), (22, -46), (26, 6)]
    fill_shape(ctx, door, "fire", seed=seed + 2)
    fill_shape(ctx, [(-14, 6), (-10, -32), (0, -44), (10, -32), (14, 6)], "fire_lt", seed=seed + 3)
    outline(ctx, door, 3.0, "ink", seed=seed + 4, closed=False, double=False)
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

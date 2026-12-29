# -*- coding: utf-8 -*-
"""props_dst_world — 10 đạo cụ/quần xã mở rộng vẽ CHUẨN PHONG CÁCH TẬP 01 & TẬP 02.

DNA mỹ thuật Tập 01–02 (theo 04-props/props_ep02.py & 04-props/props.py):
  - Bóng tiếp đất mềm RadialGradient (KHÔNG elip xám cứng).
  - Bảng màu giấy da mực trầm (K.mix pha ink / paper_sh / umber_dk, hạn chế màu tươi bệt).
  - Gạch bóng woodcut dày (hatch spacing 3.5..6.5, alpha 0.42..0.72).
  - Vết nứt, đinh tán, rãnh vỏ,highlight mép trên-trái + viền mực run tay.

Chạy trực tiếp file để xuất bảng QA vào $TMPDIR/kb_qa/props_dst_world_qa.png.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07-render"))
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, hatch, blob, glow, PAL
import cairo

TAU = math.tau


def _rad_shadow(ctx, x, y, rx, ry, a=0.22):
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, ry / max(1e-3, rx))
    g = cairo.RadialGradient(0, 0, 0, 0, 0, rx)
    g.add_color_stop_rgba(0, 0.09, 0.08, 0.07, a)
    g.add_color_stop_rgba(0.68, 0.09, 0.08, 0.07, a * 0.52)
    g.add_color_stop_rgba(1, 0.09, 0.08, 0.07, 0.0)
    ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU); ctx.set_source(g); ctx.fill(); ctx.restore()


# ---------------------------------------------------------------- 1. HỐ GIUN (WORMHOLE)
def wormhole(ctx, x, y, s=1.0, t=0.0, open_=0.6, seed=601):
    """Hố giun thịt đỏ sẫm viền môi gập ghềnh, vòng răng trắng, họng tối xoáy sâu."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 10, 76, 25, 0.29)
    rim_c = K.mix("red_dk", "ink", 0.34)
    rim_dk = K.mix(rim_c, "ink", 0.42)
    flesh = K.mix("red", "paper_sh", 0.44)
    flesh_lt = K.mix("paper_lt", "red", 0.25)
    # gờ thịt ngoài gập ghềnh + múi thịt dày
    outer = [(66 * math.cos(a) * (1 + 0.08 * math.sin(a * 7 + t * 1.5)), 24 * math.sin(a) + 2 * math.cos(a * 3)) for a in [i / 26 * TAU for i in range(26)]]
    shape(ctx, outer, rim_c, "ink", 3.0, seed=seed, amp=1.2)
    fill_shape(ctx, [(4, -24), (48, -16), (64, 2), (42, 20), (10, 14)], rim_dk, seed=seed + 1, amp=0.9, alpha=0.58)
    hatch(ctx, outer, angle=32, spacing=5.0, width=1.0, color="ink", seed=seed + 2, alpha=0.46)
    # môi trong hồng nhạt + nếp nhăn
    lip = [(52 * math.cos(a), -1 + 18 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, lip, flesh, "ink", 2.4, seed=seed + 3, amp=0.9)
    hatch(ctx, [(-44, 2), (8, 18), (-34, 14)], angle=28, spacing=4.4, width=0.9, color="ink", seed=seed + 4, alpha=0.46)
    for k, a in enumerate((-2.7, -1.9, -0.8, 0.2)):
        px, py = 44 * math.cos(a), -1 + 15 * math.sin(a)
        brush(ctx, [(px * 0.76, py * 0.76), (px, py)], 1.4, "ink", seed=seed + 6 + k, alpha=0.6, pass2=False)
    brush(ctx, [(-44, -8), (-26, -18), (0, -20)], 1.7, flesh_lt, seed=seed + 10, alpha=0.78, pass2=False)
    # họng tối xoáy bên trong
    k = max(0.35, min(1.0, open_))
    pit = [(37 * k * math.cos(a), -1 + 12.5 * k * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, pit, "night", "ink", 2.2, seed=seed + 12, amp=0.6)
    for j in range(3):
        rr = (0.72 - j * 0.2) * k
        pts = [(37 * rr * math.cos(a + t * 0.8 + j * 1.1), -1 + 12.5 * rr * math.sin(a + t * 0.8 + j * 1.1)) for a in [i / 16 * TAU for i in range(16)]]
        outline(ctx, pts, 1.7, K.mix("dusk", "paper_sh", 0.35 - j * 0.08), seed=seed + 14 + j, alpha=0.6, closed=True, double=False)
    blob(ctx, 0, -1, 4.5 * k, "ink", seed=seed + 18, alpha=0.9)
    # vòng răng trắng mảnh
    for i in range(11):
        a = i / 11 * TAU + t * 0.5
        bx, by = 34 * k * math.cos(a), -1 + 11.5 * k * math.sin(a)
        tx, ty = 22 * k * math.cos(a), -1 + 6.5 * k * math.sin(a)
        shape(ctx, [(bx - 3.4, by), (tx, ty), (bx + 3.4, by)], "cream", "ink", 1.2, seed=seed + 20 + i, smooth=False)
        blob(ctx, (bx + tx) / 2 - 0.6, (by + ty) / 2, 0.8, "white", seed=seed + 32 + i, alpha=0.6)
    # hơi thịt bốc lên
    for i in range(3):
        u = (t * 0.6 + i * 0.33) % 1.0
        blob(ctx, -24 + i * 24 + math.sin(t * 2 + i) * 6, -22 - u * 26, 6 + u * 8, K.mix("red_dk", "paper_sh", 0.5), seed=seed + 44 + i, points=7, alpha=(1 - u) * 0.3)
    ctx.restore()


# ---------------------------------------------------------------- 2. ĐẦU LỢN CẮM CỌC
def pig_head_spike(ctx, x, y, s=1.0, seed=610):
    """Đầu heo thối cắm cọc gỗ có dây thừng, mắt chữ X, mõm hồng nhạt."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 5, 26, 7, 0.25)
    # cọc gỗ nhọn có vân & dây buộc
    pole = [(-4, 5), (4, 5), (3, -70), (-3, -70)]
    shape(ctx, pole, K.mix("umber_dk", "ink", 0.32), "ink", 2.2, seed=seed, smooth=False)
    hatch(ctx, pole, angle=-10, spacing=3.9, width=0.9, color="ink", seed=seed + 1, alpha=0.58)
    brush(ctx, [(-2, 2), (-1.6, -66)], 1.0, "paper_sh", seed=seed + 2, alpha=0.6, pass2=False)
    for ry in (-4, -10):
        brush(ctx, [(-6, ry), (6, ry - 2)], 2.0, K.mix("umber_lt", "umber", 0.35), seed=seed + 3 + ry, pass2=False)
    # 2 tai cụp có lòng đỏ sẫm
    for side in (-1, 1):
        ear = [(side * 16, -80), (side * 28, -94), (side * 9, -88)]
        shape(ctx, ear, K.mix("skin_sh", "ink_fade", 0.36), "ink", 1.8, seed=seed + 4 + side, smooth=False)
        shape(ctx, [(side * 17, -82), (side * 24, -89), (side * 12, -86)], K.mix("red_dk", "skin_sh", 0.45), "ink", 1.0, seed=seed + 6 + side, smooth=False)
    # đầu heo + bóng sườn + gạch + highlight
    head = [(19 * math.cos(a), -72 + 16 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]]
    shape(ctx, head, K.mix("skin_sh", "ink_fade", 0.24), "ink", 2.6, seed=seed + 8, amp=0.9)
    fill_shape(ctx, [(2, -86), (16, -76), (14, -60), (2, -58), (6, -72)], K.mix("skin_sh", "ink_fade", 0.5), seed=seed + 9, alpha=0.5)
    hatch(ctx, [(-18, -74), (0, -56), (-14, -58)], angle=45, spacing=4.2, width=0.9, color="ink", seed=seed + 10, alpha=0.48)
    brush(ctx, [(-14, -80), (-4, -86), (8, -84)], 1.4, "paper_lt", seed=seed + 11, alpha=0.66, pass2=False)
    # mõm hồng phồng + 2 lỗ mũi + đinh tán
    blob(ctx, 0, -68, 8.0, K.mix("skin", "red", 0.14), seed=seed + 12, sx=1.25, sy=0.78)
    outline(ctx, [(10 * math.cos(a), -68 + 6.4 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 1.8, "ink", seed=seed + 13, closed=True, double=False)
    blob(ctx, -3, -68, 1.8, "ink", seed=seed + 14)
    blob(ctx, 3, -68, 1.8, "ink", seed=seed + 15)
    # mắt chữ X + đường khâu miệng + vết máu khô
    for ex in (-7, 7):
        brush(ctx, [(ex - 2.6, -79), (ex + 2.6, -75)], 1.5, "ink", seed=seed + 16 + ex, pass2=False)
        brush(ctx, [(ex + 2.6, -79), (ex - 2.6, -75)], 1.5, "ink", seed=seed + 18 + ex, pass2=False)
    for k in range(3):
        brush(ctx, [(-6 + k * 6, -61), (-4 + k * 6, -58)], 1.2, "ink", seed=seed + 20 + k, alpha=0.75, pass2=False)
    brush(ctx, [(2, -58), (4, -48), (2, -42)], 2.2, K.mix("red_dk", "ink", 0.2), seed=seed + 24, alpha=0.75, pass2=False)
    # dòi/ruồi bay nhỏ
    blob(ctx, 15, -92, 1.5, "ink", seed=seed + 25, alpha=0.8)
    ctx.restore()


# ---------------------------------------------------------------- 3. ĐÁ HỒI SINH (TOUCH STONE)
def touch_stone(ctx, x, y, s=1.0, t=0.0, active=True, seed=620):
    """Bàn thờ Đá Hồi Sinh: bệ ván gỗ nứt, 2 cọc đầu heo, bia đá khắc cổ ngữ phát sáng bạc."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 10, 90, 27, 0.26)
    # bệ ván gỗ tròn 2 lớp
    side = [(-74, 2), (-66, 14), (0, 22), (66, 14), (74, 2), (0, 12)]
    shape(ctx, side, K.mix("umber_dk", "ink", 0.28), "ink", 2.6, seed=seed + 30, amp=0.8)
    dais = [(74 * math.cos(a), 2 + 24 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, dais, K.mix("umber", "ink_fade", 0.30), "ink", 2.8, seed=seed, amp=0.9)
    hatch(ctx, dais, angle=0, spacing=5.2, width=1.0, color="ink", seed=seed + 1, alpha=0.46)
    for vx in (-46, -16, 16, 46):
        brush(ctx, [(vx, -18 + abs(vx) * -0.2), (vx + 2, 22 - abs(vx) * 0.22)], 1.4, "ink", seed=seed + 3 + vx, alpha=0.6, pass2=False)
    brush(ctx, [(-60, -4), (-24, -14), (10, -16)], 1.5, "paper_sh", seed=seed + 8, alpha=0.6, pass2=False)
    for k, (nx, ny) in enumerate(((-52, 12), (-24, 18), (10, 20), (42, 16))):
        blob(ctx, nx, ny, 1.8, "paper_sh", seed=seed + 10 + k, alpha=0.75)
    # 2 cọc đầu heo hai bên
    pig_head_spike(ctx, -54, 8, 0.46, seed=seed + int(abs(-54)))
    pig_head_spike(ctx, 54, 8, 0.46, seed=seed + 54)
    # bia đá khắc cổ ngữ + vân đá
    slab_c = K.mix("paper_sh", "ink_fade", 0.24)
    slab_dk = K.mix("ink_fade", "dusk", 0.35)
    slab = [(-22, 4), (-26, -34), (-18, -62), (-4, -78), (10, -76), (22, -58), (26, -30), (22, 4)]
    shape(ctx, slab, slab_c, "ink", 3.0, seed=seed + 40, amp=0.9)
    fill_shape(ctx, [(6, -72), (20, -58), (24, -30), (20, 2), (6, 2), (12, -34)], slab_dk, seed=seed + 41, amp=0.7, alpha=0.52)
    hatch(ctx, [(-24, -38), (0, 2), (-20, 2)], angle=42, spacing=4.2, width=1.1, color="ink", seed=seed + 42, alpha=0.54)
    brush(ctx, [(-18, -56), (-4, -72), (10, -70)], 1.6, "paper_lt", seed=seed + 43, alpha=0.76, pass2=False)
    brush(ctx, [(14, -66), (20, -52), (18, -44)], 1.2, "ink", seed=seed + 44, alpha=0.7, pass2=False)
    for k, (gx, gy) in enumerate(((-16, -14), (18, -12))):
        blob(ctx, gx, gy, 4.5, K.mix("sage_dk", "sage", 0.4), seed=seed + 45 + k, points=6, alpha=0.65)
    # phù hiệu cổ ngữ: vòng tròn + mũi tên + chấm
    if active:
        glow(ctx, 0, -38, 56, K.mix("white", "dusk", 0.45), 0.36 + 0.10 * math.sin(t * 4), additive=True)
        rune_c = "white"
        rune_sh = K.mix("dusk", "ink", 0.2)
    else:
        rune_c = "ink_fade"
        rune_sh = "ink"
    outline(ctx, [(15 * math.cos(a), -40 + 15 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]], 2.2, rune_sh, seed=seed + 50, closed=True, double=False)
    outline(ctx, [(15 * math.cos(a), -40 + 15 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]], 1.4, rune_c, seed=seed + 51, closed=True, double=False)
    brush(ctx, [(0, -56), (0, -22)], 2.8, rune_sh, seed=seed + 52, pass2=False)
    brush(ctx, [(-9, -40), (0, -52), (9, -40)], 2.6, rune_sh, seed=seed + 53, pass2=False)
    brush(ctx, [(0, -55), (0, -23)], 1.8, rune_c, seed=seed + 54, pass2=False)
    brush(ctx, [(-9, -40), (0, -51), (9, -40)], 1.8, rune_c, seed=seed + 55, pass2=False)
    blob(ctx, 0, -40, 2.8, rune_c, seed=seed + 56)
    if active:
        for k in range(4):
            u = (t * 0.5 + k * 0.25) % 1.0
            blob(ctx, -20 + k * 13 + math.sin(t * 2 + k) * 4, -66 - u * 34, 2.2 - u * 1.0, "white", seed=seed + 60 + k, alpha=(1 - u) * 0.8)
    ctx.restore()


# ---------------------------------------------------------------- 4. CÂY THÔNG HÓA ĐÁ (PETRIFIED TREE)
def petrified_tree(ctx, x, y, s=1.0, seed=630):
    """Cây thông hóa đá: thân đá nứt, 3 tầng tán đá phiến có vân & rêu xám."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 4, 6, 40, 11, 0.27)
    st_dk = K.mix("paper_sh", "ink_fade", 0.38)
    st_lt = K.mix("paper_dk", "paper_sh", 0.42)
    st_hi = K.mix("paper_lt", "paper_sh", 0.35)
    moss = K.mix("sage_dk", "ink_fade", 0.3)
    # gốc đá + rễ đá chìa ra
    for rx, ry in ((-18, 4), (18, 5), (-6, 7)):
        blob(ctx, rx, ry, 7.0, st_dk, seed=seed + 60 + rx, sx=1.3, sy=0.6)
    trunk = [(-14, 4), (-11, -56), (11, -56), (14, 4)]
    shape(ctx, trunk, st_dk, "ink", 2.6, seed=seed, amp=0.7, smooth=False)
    hatch(ctx, [(-12, -52), (0, 2), (-12, 2)], angle=82, spacing=4.0, width=1.1, color="ink", seed=seed + 1, alpha=0.6)
    brush(ctx, [(8, -50), (10, 0)], 1.4, st_hi, seed=seed + 2, alpha=0.68, pass2=False)
    brush(ctx, [(-6, -44), (-4, -28), (-9, -18), (-6, -6)], 1.4, "ink", seed=seed + 3, alpha=0.8, pass2=False)
    blob(ctx, 4, -20, 5.5, moss, seed=seed + 4, points=7, alpha=0.7)
    # 3 tầng tán đá phiến
    for i, (ty, hw, hh) in enumerate(((-44, 44, 36), (-78, 34, 34), (-108, 22, 30))):
        pts = [(-hw, ty), (-hw * 0.48, ty - hh * 0.72), (0, ty - hh), (hw * 0.50, ty - hh * 0.68), (hw, ty), (0, ty + 8)]
        shape(ctx, pts, st_dk, "ink", 2.8, seed=seed + 5 + i, amp=1.0, smooth=False)
        fill_shape(ctx, [(0, ty - hh + 2), (hw * 0.46, ty - hh * 0.65), (hw * 0.88, ty - 2), (2, ty + 4)], st_lt, seed=seed + 15 + i, alpha=0.68, smooth=False)
        hatch(ctx, [(-hw * 0.88, ty - 2), (-hw * 0.1, ty - hh * 0.5), (-4, ty + 4)], angle=56, spacing=3.8, width=1.0, color="ink", seed=seed + 25 + i, alpha=0.58)
        brush(ctx, [(hw * 0.12, ty - hh * 0.86), (hw * 0.36, ty - hh * 0.55), (hw * 0.52, ty - hh * 0.2)], 1.5, st_hi, seed=seed + 30 + i, alpha=0.78, pass2=False)
        brush(ctx, [(-hw * 0.28, ty - hh * 0.5), (-hw * 0.12, ty - 4), (-hw * 0.2, ty + 2)], 1.3, "ink", seed=seed + 35 + i, alpha=0.8, pass2=False)
        brush(ctx, [(hw * 0.2, ty - hh * 0.42), (hw * 0.3, ty - hh * 0.16)], 1.1, "ink", seed=seed + 40 + i, alpha=0.65, pass2=False)
        blob(ctx, -hw * 0.5, ty - 6, 4.5, moss, seed=seed + 45 + i, points=6, alpha=0.65)
        blob(ctx, hw * 0.3, ty - hh * 0.3, 2.2, "white", seed=seed + 50 + i, alpha=0.55)
    # đá vụn chân gốc
    for k, (rx, ry, r) in enumerate(((-26, 8, 4.2), (26, 9, 3.8), (16, 11, 2.8))):
        blob(ctx, rx, ry, r, st_dk, seed=seed + 70 + k, points=6)
        blob(ctx, rx - r * 0.3, ry - r * 0.4, r * 0.4, st_hi, seed=seed + 74 + k, alpha=0.7)
    ctx.restore()


# ---------------------------------------------------------------- 5. MỎ MUỐI BIỂN (SALT STACK)
def salt_stack(ctx, x, y, s=1.0, t=0.0, seed=640):
    """Trụ tinh thể muối trắng ngà nhiều mảnh, sắc cạnh lấp lánh, vũng muối dưới chân."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 8, 46, 14, 0.25)
    # vũng nước muối + gợn sóng
    pool = [(-40, 8), (-24, 2), (0, 0), (26, 2), (42, 8), (24, 14), (-22, 14)]
    shape(ctx, pool, K.mix("paper_sh", "sage", 0.3), "ink", 2.2, seed=seed, amp=0.8)
    outline(ctx, [(40 * math.cos(a), 8 + 11 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]], 1.7, "paper_lt", seed=seed + 1, alpha=0.75, closed=True, double=False)
    sc = K.mix("cream", "paper_lt", 0.55)
    sc_sh = K.mix("paper_sh", "dusk", 0.24)
    sc_dk = K.mix("paper_sh", "ink_fade", 0.32)
    sc_lt = K.mix("white", "cream", 0.5)
    # 2 tinh thể phụ sau lưng
    for k, (ox, oy, h, w) in enumerate(((-26, 2, 62, 13), (24, 2, 54, 12))):
        cr = [(ox - w, 2), (ox - w * 0.7 + ox * 0.08, -h * 0.6), (ox * 1.08, -h), (ox + w * 0.8, -h * 0.5), (ox + w, 2)]
        shape(ctx, cr, sc_sh, "ink", 2.4, seed=seed + 5 + k, amp=0.8, smooth=False)
        fill_shape(ctx, [(ox, -h + 4), (ox + w * 0.7, -h * 0.5), (ox + w * 0.85, 2), (ox, 2)], sc_dk, seed=seed + 7 + k, alpha=0.55, smooth=False)
        brush(ctx, [(ox - w * 0.5, -h * 0.3), (ox - 1, -h * 0.9)], 1.5, sc_lt, seed=seed + 9 + k, alpha=0.85, pass2=False)
        brush(ctx, [(ox, -h * 0.85), (ox, 0)], 1.1, "ink", seed=seed + 11 + k, alpha=0.55, pass2=False)
    # trụ chính cao sắc cạnh nhiều mặt
    pillar = [(-20, 6), (-22, -30), (-14, -58), (-24, -76), (-10, -108), (0, -128), (12, -106), (20, -74), (12, -56), (22, -30), (20, 6)]
    shape(ctx, pillar, sc, "ink", 2.8, seed=seed + 20, amp=0.9, smooth=False)
    fill_shape(ctx, [(-18, 4), (-14, -56), (-8, -104), (0, -124), (0, 4)], sc_sh, seed=seed + 21, alpha=0.62, smooth=False)
    fill_shape(ctx, [(2, -122), (10, -104), (18, -72), (10, -54), (20, -28), (18, 4), (4, 4), (8, -32), (2, -60), (8, -88)], sc_dk, seed=seed + 22, alpha=0.5, smooth=False)
    hatch(ctx, [(-18, -64), (-2, -4), (-18, -4)], angle=45, spacing=4.2, width=0.9, color="ink", seed=seed + 23, alpha=0.46)
    hatch(ctx, [(6, -96), (20, -32), (8, -8)], angle=52, spacing=4.6, width=0.9, color="ink", seed=seed + 24, alpha=0.42)
    # cạnh phẳng tinh thể + vệt sáng
    brush(ctx, [(0, -126), (-8, -104), (-20, -74)], 1.6, sc_lt, seed=seed + 25, alpha=0.9, pass2=False)
    brush(ctx, [(-16, -56), (-18, -28)], 1.4, sc_lt, seed=seed + 26, alpha=0.8, pass2=False)
    brush(ctx, [(0, -124), (0, 4)], 1.2, "ink", seed=seed + 27, alpha=0.45, pass2=False)
    brush(ctx, [(8, -98), (14, -74), (10, -58)], 1.2, "ink", seed=seed + 28, alpha=0.6, pass2=False)
    brush(ctx, [(2, -44), (12, -28), (10, 0)], 1.2, "ink", seed=seed + 29, alpha=0.55, pass2=False)
    blob(ctx, -8, -92, 8, "white", seed=seed + 30, alpha=0.2, sx=0.7, sy=1.4)
    # lấp lánh 4 cánh sao
    for k, (sx, sy, r) in enumerate(((-12, -112, 5.0), (12, -78, 3.8), (-16, -38, 3.0), (4, -60, 2.4))):
        pulse = 0.55 + 0.45 * abs(math.sin(t * 3 + k * 1.7 + seed))
        brush(ctx, [(sx - r, sy), (sx + r, sy)], 1.5, "white", seed=seed + 32 + k, alpha=pulse, pass2=False)
        brush(ctx, [(sx, sy - r), (sx, sy + r)], 1.5, "white", seed=seed + 36 + k, alpha=pulse, pass2=False)
        blob(ctx, sx, sy, r * 0.42, "white", seed=seed + 40 + k, alpha=pulse)
    # hạt muối vụn chân
    for k, (gx, gy, r) in enumerate(((-32, 8, 3.0), (30, 9, 3.4), (10, 12, 2.4), (-14, 12, 2.0), (38, 5, 2.2))):
        blob(ctx, gx, gy, r, sc, seed=seed + 44 + k, points=6)
        outline(ctx, [(gx + (r + 0.8) * math.cos(a), gy + (r * 0.75) * math.sin(a)) for a in [i / 8 * TAU for i in range(8)]], 1.2, "ink", seed=seed + 50 + k, closed=True, double=False)
    ctx.restore()


# ---------------------------------------------------------------- 6. CÂY THỊT LÁ (LUREPLANT)
def lureplant(ctx, x, y, s=1.0, t=0.0, seed=650):
    """Cây thịt lá: 5 lá gai sẫm xòe dưới, củ thịt đốm trắng đung đưa, mắt thịt trắng đỏ."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 10, 56, 17, 0.27)
    sw = math.sin(t * 2.6 + seed) * 4.0
    leaf_c = K.mix("sage_dk", "ink", 0.30)
    leaf_dk = K.mix(leaf_c, "ink", 0.4)
    leaf_lt = K.mix("sage", "paper_sh", 0.35)
    # 5 lá xòe sẫm có gân giữa + gạch + highlight
    for ang, L in ((-1.15, 46), (-0.58, 54), (0.0, 50), (0.58, 54), (1.15, 46)):
        ctx.save(); ctx.rotate(ang + sw * 0.004)
        leaf = [(0, 6), (-15, -L * 0.42), (-6, -L * 0.78), (0, -L), (7, -L * 0.76), (15, -L * 0.42)]
        shape(ctx, leaf, leaf_c, "ink", 2.4, seed=seed + int(ang * 10) + 20, amp=1.0)
        fill_shape(ctx, [(2, 0), (14, -L * 0.42), (6, -L * 0.74), (1, -L * 0.8)], leaf_dk, seed=seed + int(ang * 10) + 30, alpha=0.5)
        hatch(ctx, [(2, -4), (12, -L * 0.42), (2, -L * 0.7)], angle=60, spacing=4.2, width=0.9, color="ink", seed=seed + int(ang * 10) + 40, alpha=0.46)
        brush(ctx, [(0, 2), (0, -L * 0.88)], 1.4, "ink", seed=seed + 5 + int(ang * 10), pass2=False)
        brush(ctx, [(-9, -L * 0.4), (-2, -L * 0.3)], 1.1, "ink", seed=seed + 7 + int(ang * 10), alpha=0.6, pass2=False)
        brush(ctx, [(9, -L * 0.4), (2, -L * 0.3)], 1.1, "ink", seed=seed + 9 + int(ang * 10), alpha=0.6, pass2=False)
        brush(ctx, [(-11, -L * 0.48), (-5, -L * 0.74)], 1.3, leaf_lt, seed=seed + 11 + int(ang * 10), alpha=0.7, pass2=False)
        ctx.restore()
    # củ thịt tròn đốm trắng + vết nứt miệng
    bulb_c = K.mix("red_dk", "paper_sh", 0.24)
    bulb_dk = K.mix(bulb_c, "ink", 0.38)
    bx, by = sw * 0.5, -26 + sw * 0.25
    bulb = [(bx + 27 * math.cos(a), by + 24 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, bulb, bulb_c, "ink", 3.0, seed=seed + 50, amp=1.1)
    fill_shape(ctx, [(bx + 2, by + 22), (bx + 24, by + 6), (bx + 14, by - 12), (bx + 2, by + 2)], bulb_dk, seed=seed + 51, alpha=0.55)
    hatch(ctx, [(bx - 24, by), (bx + 2, by + 22), (bx - 18, by + 16)], angle=40, spacing=4.2, width=1.0, color="ink", seed=seed + 52, alpha=0.5)
    brush(ctx, [(bx - 18, by - 12), (bx - 4, by - 21), (bx + 12, by - 18)], 1.7, "paper_lt", seed=seed + 53, alpha=0.74, pass2=False)
    blob(ctx, bx - 6, by - 12, 10, "white", seed=seed + 54, alpha=0.16, sx=1.4, sy=0.55)
    for k, (dx, dy, r) in enumerate(((-14, -6, 3.6), (-2, -14, 2.8), (12, -8, 3.2), (-10, 8, 2.6), (8, 6, 3.4), (16, 2, 2.0))):
        blob(ctx, bx + dx, by + dy, r, K.mix("cream", "paper_lt", 0.4), seed=seed + 56 + k, points=7)
        blob(ctx, bx + dx - r * 0.25, by + dy - r * 0.25, r * 0.35, "white", seed=seed + 62 + k, alpha=0.8)
    shape(ctx, [(bx - 8, by + 4), (bx + 2, by + 10), (bx + 12, by + 2), (bx + 2, by + 3)], "night", "ink", 1.8, seed=seed + 64, smooth=False)
    for k in range(3):
        shape(ctx, [(bx - 4 + k * 5, by + 5 + k * 0.5), (bx - 1 + k * 5, by + 9), (bx + 2 + k * 5, by + 4)], "cream", "ink", 0.9, seed=seed + 66 + k, smooth=False)
    # 2 mầm mắt thịt hai bên + cỏ chân
    for ex, ey in ((-46, 8), (48, 10)):
        stalk = [(ex, ey), (ex + sw * 0.5, ey - 18), (ex + sw * 0.7, ey - 32)]
        brush(ctx, stalk, 6.0, "ink", seed=seed + 70 + ex, amp=0.6, pass2=False)
        brush(ctx, stalk, 3.4, K.mix("red_dk", "umber_dk", 0.35), seed=seed + 70 + ex, amp=0.5, pass2=False)
        blob(ctx, ex + sw * 0.7, ey - 36, 8.6, "cream", seed=seed + 72 + ex)
        outline(ctx, [(ex + sw * 0.7 + 8.8 * math.cos(a), ey - 36 + 8.8 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 2.0, "ink", seed=seed + 74 + ex, closed=True, double=False)
        blob(ctx, ex + sw * 0.7 + 1.6, ey - 36, 4.0, "red_dk", seed=seed + 76 + ex)
        blob(ctx, ex + sw * 0.7 + 0.4, ey - 37.6, 1.4, "white", seed=seed + 78 + ex, alpha=0.85)
    ctx.restore()


# ---------------------------------------------------------------- 7. BÙ NHÌN BÍ NGÔ (SCARECROW)
def scarecrow(ctx, x, y, s=1.0, t=0.0, seed=660):
    """Bù nhìn bí ngô: cột & thanh ngang, áo vá rơm, đầu bí khắc mắt miệng, mũ rơm."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 8, 38, 11, 0.23)
    wood = K.mix("umber_dk", "ink", 0.34)
    # cột gỗ + thanh ngang + dây thừng + vân gỗ
    for pts, sd in (([(0, 8), (0, -112)], seed), ([(-46, -76), (46, -76)], seed + 1)):
        brush(ctx, pts, 7.4, "ink", seed=sd, amp=0.5, pass2=False)
        brush(ctx, pts, 4.4, wood, seed=sd, amp=0.4, pass2=False)
    brush(ctx, [(-1.4, 4), (-1.4, -110)], 1.2, "paper_sh", seed=seed + 2, alpha=0.6, pass2=False)
    for ry in (-74, -78):
        brush(ctx, [(-4, ry), (4, ry - 2)], 2.0, K.mix("umber_lt", "umber", 0.35), seed=seed + 3 + ry, pass2=False)
    # rơm khô thò ở tay áo & gấu áo
    for k, (gx, gy, tx, ty) in enumerate(((-46, -76, -58, -64), (-44, -78, -54, -88), (46, -76, 58, -66), (44, -78, 54, -90), (-20, -38, -28, -24), (0, -36, 2, -20), (22, -38, 30, -26))):
        brush(ctx, [(gx, gy), ((gx + tx) / 2, (gy + ty) / 2 + 2), (tx, ty)], 2.4, "ink", seed=seed + 6 + k, taper_end=0.2, pass2=False)
        brush(ctx, [(gx, gy), ((gx + tx) / 2, (gy + ty) / 2 + 2), (tx, ty)], 1.3, K.mix("umber_lt", "paper_dk", 0.35), seed=seed + 6 + k, taper_end=0.2, pass2=False)
    # áo vải vá rách + mảng tối + gạch + highlight
    coat_c = K.mix("paper_dk", "umber_lt", 0.45)
    coat_dk = K.mix(coat_c, "umber_dk", 0.45)
    coat = [(-24, -82), (24, -82), (32, -38), (14, -30), (-4, -36), (-20, -28), (-32, -40)]
    shape(ctx, coat, coat_c, "ink", 2.8, seed=seed + 20, amp=1.0)
    fill_shape(ctx, [(4, -80), (23, -80), (30, -40), (14, -32), (6, -48)], coat_dk, seed=seed + 21, alpha=0.55)
    hatch(ctx, coat, angle=70, spacing=4.8, width=1.0, color="ink", seed=seed + 22, alpha=0.46)
    patch = [(-16, -64), (2, -66), (4, -48), (-14, -46)]
    shape(ctx, patch, K.mix("sage", "paper_sh", 0.4), "ink", 1.8, seed=seed + 23, smooth=False)
    for k in range(3):
        brush(ctx, [(-12 + k * 6, -64), (-11 + k * 6, -58)], 1.0, "ink", seed=seed + 24 + k, alpha=0.72, pass2=False)
    for k, (bx, by) in enumerate(((10, -70), (12, -56), (16, -42))):
        blob(ctx, bx, by, 2.0, "paper_sh", seed=seed + 28 + k)
        blob(ctx, bx, by, 1.0, "ink", seed=seed + 31 + k, alpha=0.8)
    brush(ctx, [(-20, -74), (-8, -80), (4, -78)], 1.6, "paper_lt", seed=seed + 34, alpha=0.66, pass2=False)
    # cổ áo rơm + đầu bí ngô có múi + mũ rơm
    brush(ctx, [(-18, -83), (0, -86), (18, -83)], 4.2, K.mix("umber_lt", "paper_dk", 0.35), seed=seed + 35, pass2=False)
    p_c = K.mix("fire_dk", "umber_lt", 0.42)
    p_dk = K.mix(p_c, "umber_dk", 0.42)
    head = [(21 * math.cos(a), -100 + 17 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]]
    shape(ctx, head, p_c, "ink", 2.8, seed=seed + 40, amp=0.8)
    fill_shape(ctx, [(4, -116), (18, -108), (16, -88), (4, -84), (8, -100)], p_dk, seed=seed + 41, alpha=0.5)
    hatch(ctx, [(-18, -102), (0, -84), (-14, -86)], angle=44, spacing=4.0, width=0.9, color="ink", seed=seed + 42, alpha=0.46)
    for k, rx in enumerate((-10, 0, 10)):
        brush(ctx, [(rx * 0.5, -114), (rx, -100), (rx * 0.5, -86)], 1.3, "ink", seed=seed + 44 + k, alpha=0.55, pass2=False)
    brush(ctx, [(-12, -110), (-2, -115), (8, -111)], 1.4, "paper_lt", seed=seed + 48, alpha=0.68, pass2=False)
    # mắt tam giác + miệng răng cưa tối có lửa mờ
    for ex in (-7, 7):
        shape(ctx, [(ex - 4, -104), (ex, -110), (ex + 4, -104)], "night", "ink", 1.4, seed=seed + 50 + ex, smooth=False)
        blob(ctx, ex, -105, 1.3, "fire_lt", seed=seed + 52 + ex, alpha=0.85)
    shape(ctx, [(-9, -94), (-4, -98), (0, -94), (5, -98), (9, -94), (5, -90), (0, -93), (-4, -90)], "night", "ink", 1.4, seed=seed + 54, smooth=False)
    blob(ctx, 0, -93, 2.2, "fire", seed=seed + 55, alpha=0.6)
    # mũ rơm rộng vành + đai rách
    hat_c = K.mix("paper_dk", "umber_lt", 0.4)
    brim = [(-32, -112), (-18, -108), (0, -110), (20, -108), (32, -114), (16, -120), (-14, -120)]
    shape(ctx, brim, hat_c, "ink", 2.6, seed=seed + 60, amp=0.9)
    cone = [(-15, -120), (-8, -136), (0, -142), (9, -134), (15, -120), (0, -116)]
    shape(ctx, cone, hat_c, "ink", 2.4, seed=seed + 61, amp=0.7)
    hatch(ctx, cone, angle=64, spacing=4.0, width=0.9, color="ink", seed=seed + 62, alpha=0.5)
    hatch(ctx, [(-28, -112), (0, -110), (-14, -116)], angle=10, spacing=4.0, width=0.9, color="ink", seed=seed + 63, alpha=0.46)
    brush(ctx, [(-13, -121), (0, -118), (13, -121)], 3.2, K.mix("red_dk", "ink", 0.25), seed=seed + 64, pass2=False)
    brush(ctx, [(-8, -134), (0, -140)], 1.4, "paper_lt", seed=seed + 65, alpha=0.75, pass2=False)
    # con quạ đậu trên cánh tay phải
    crow_c = K.mix("night", "ink_soft", 0.35)
    blob(ctx, 40, -90, 8.5, crow_c, seed=seed + 70, sx=1.25, sy=0.8)
    outline(ctx, [(40 + 10 * math.cos(a), -90 + 7 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 1.8, "ink", seed=seed + 71, closed=True, double=False)
    blob(ctx, 49, -95, 4.4, crow_c, seed=seed + 72)
    shape(ctx, [(52, -96), (61, -93), (52, -91)], "fire_dk", "ink", 1.3, seed=seed + 73, smooth=False)
    blob(ctx, 50.4, -96.4, 1.0, "paper_lt", seed=seed + 74, alpha=0.9)
    brush(ctx, [(32, -88), (24, -80), (16, -82)], 3.8, "ink", seed=seed + 75, taper_end=0.2, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 8. CÂY QUẢ ĐÈN HANG ĐỘNG
def light_bulb_plant(ctx, x, y, s=1.0, t=0.0, seed=670):
    """Cây bóng đèn: 2 thân cong lá xanh xám, 3 bóng thủy tinh toả sáng dịu, dây tóc ấm."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 6, 36, 11, 0.24)
    sw = math.sin(t * 2.4 + seed) * 4.0
    leaf_c = K.mix("sage_dk", "ink", 0.28)
    leaf_lt = K.mix("sage", "paper_sh", 0.35)
    stem_c = K.mix("sage_dk", "umber_dk", 0.35)
    # 2 thân cong + lá
    stems = [[(0, 4), (-8, -30), (-10 + sw * 0.4, -64), (-2 + sw, -88)], [(-2, 2), (10, -22), (18 + sw * 0.5, -46)]]
    for k, st in enumerate(stems):
        brush(ctx, st, 6.4, "ink", seed=seed + k * 2, amp=0.7, pass2=False)
        brush(ctx, st, 3.4, stem_c, seed=seed + k * 2, amp=0.6, pass2=False)
        brush(ctx, [(p[0] - 1.2, p[1]) for p in st], 1.0, "paper_sh", seed=seed + k * 2 + 1, alpha=0.6, pass2=False)
    for k, (lx, ly, ang, L) in enumerate(((-12, -28, -1.0, 24), (-8, -50, 0.9, 26), (8, -30, -0.7, 20), (16, -18, 1.1, 18), (2, -8, 2.9, 16))):
        ctx.save(); ctx.translate(lx, ly); ctx.rotate(ang)
        leaf = [(0, 0), (-7, -L * 0.55), (0, -L), (7, -L * 0.55)]
        shape(ctx, leaf, leaf_c, "ink", 1.9, seed=seed + 10 + k, amp=0.7)
        fill_shape(ctx, [(1, -2), (6, -L * 0.5), (1, -L * 0.86)], K.mix(leaf_c, "ink", 0.35), seed=seed + 15 + k, alpha=0.5)
        brush(ctx, [(0, -2), (0, -L * 0.86)], 1.1, leaf_lt, seed=seed + 20 + k, alpha=0.7, pass2=False)
        ctx.restore()
    # 3 bóng đèn thủy tinh treo: to ở giữa, nhỏ 2 bên
    bulbs = ((2 + sw, -90, 15.0, 1.0), (-18 + sw * 0.7, -68, 9.0, 0.7), (22 + sw * 0.6, -52, 9.5, 0.66))
    bulb_c = K.mix("cream", "paper_lt", 0.55)
    bulb_sh = K.mix("paper_sh", "dusk", 0.32)
    for k, (bx, by, r, pw) in enumerate(bulbs):
        glow(ctx, bx, by, r * 3.4, K.mix("fire_lt", "white", 0.35), (0.26 + 0.06 * math.sin(t * 5 + k)) * pw, additive=True)
        # đuôi đèn
        brush(ctx, [(bx, by - r - 2), (bx, by - r * 1.7)], 3.6, "umber_dk", seed=seed + 30 + k, pass2=False)
        # vỏ bóng
        bulb = [(bx + r * math.cos(a), by + r * 1.22 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]]
        shape(ctx, bulb, bulb_c, "ink", 2.4 + k * -0.2, seed=seed + 32 + k, amp=0.6)
        fill_shape(ctx, [(bx + r * 0.15, by + r * 1.05), (bx + r * 0.85, by + r * 0.3), (bx + r * 0.55, by - r * 0.1), (bx + r * 0.05, by + r * 0.4)], bulb_sh, seed=seed + 36 + k, alpha=0.5)
        hatch(ctx, [(bx + r * 0.1, by + r * 0.9), (bx + r * 0.8, by + r * 0.2), (bx + r * 0.3, by - r * 0.2)], angle=46, spacing=4.0, width=0.9, color="ink", seed=seed + 40 + k, alpha=0.42)
        # dây tóc ấm + chao phản quang
        brush(ctx, [(bx - r * 0.3, by + r * 0.5), (bx - r * 0.1, by - r * 0.10), (bx + r * 0.05, by + r * 0.42), (bx + r * 0.24, by - r * 0.12), (bx + r * 0.4, by + r * 0.45)], 1.6, "fire", seed=seed + 44 + k, alpha=0.85, pass2=False)
        blob(ctx, bx, by + r * 0.1, r * 0.42, "fire_lt", seed=seed + 46 + k, alpha=0.5)
        brush(ctx, [(bx - r * 0.62, by - r * 0.2), (bx - r * 0.32, by - r * 0.72)], 1.7, "white", seed=seed + 48 + k, alpha=0.88, pass2=False)
        blob(ctx, bx - r * 0.3, by - r * 0.72, r * 0.28, "white", seed=seed + 50 + k, alpha=0.85, points=6)
    # chấm sáng bay lơ lửng
    for k in range(4):
        u = (t * 0.4 + k * 0.25) % 1.0
        blob(ctx, -24 + k * 16 + math.sin(t * 2 + k) * 4, -104 - u * 26, 1.8 - u * 0.8, "fire_lt", seed=seed + 54 + k, alpha=(1 - u) * 0.8)
    ctx.restore()


# ---------------------------------------------------------------- 9. TẮC KÈ CỎ (GRASS GECKO)
def grass_gecko(ctx, x, y, s=1.0, t=0.0, facing=1, seed=680):
    """Tắc kè cỏ: thân xanh rêu ú umber, đuôi 3 lá cỏ, 4 chân nhỏ có ngón, mắt lồi."""
    skit = math.sin(t * 14 + seed) * 4.0
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _rad_shadow(ctx, 0, 7, 36, 10, 0.23)
    gc = K.mix("sage", "umber_lt", 0.35)
    gc_dk = K.mix(gc, "sage_dk", 0.5)
    gc_lt = K.mix("sage", "paper_lt", 0.4)
    # đuôi 3 lá cỏ cong có gân + viền
    for ang, L, sd in ((-0.45, 32, 1), (0.0, 42, 2), (0.45, 32, 3)):
        tx = -22 - math.cos(ang) * L
        ty = -18 - math.sin(ang) * L * 0.7 - 10
        mx = -22 - math.cos(ang) * L * 0.55
        my = -18 - math.sin(ang) * L * 0.35 - 6
        pts = [(-22, -16), (mx, my - 3), (tx, ty)]
        brush(ctx, pts, 5.6, "ink", seed=seed + sd, amp=0.5, taper_end=0.18, pass2=False)
        brush(ctx, pts, 3.0, K.mix("sage", "paper_sh", 0.25), seed=seed + sd, amp=0.4, taper_end=0.18, pass2=False)
        brush(ctx, [(mx, my - 1), (tx - 4, ty + 4)], 1.0, gc_dk, seed=seed + sd + 5, alpha=0.7, pass2=False)
    # 4 chân nhỏ có ngón
    for k, (lx, ph) in enumerate(((-12, skit), (12, -skit), (18, skit * 0.7), (-16, -skit * 0.7))):
        foot = [(lx, -12), (lx + ph * 0.55, 2), (lx + ph * 0.55 - 4, 7)]
        brush(ctx, foot, 4.8, "ink", seed=seed + 10 + k, amp=0.4, pass2=False)
        brush(ctx, foot, 2.4, gc, seed=seed + 10 + k, amp=0.3, pass2=False)
        for j in (-3, 0, 3):
            brush(ctx, [(lx + ph * 0.55 - 4, 7), (lx + ph * 0.55 - 4 + j, 11)], 1.4, "ink", seed=seed + 14 + k * 3 + j, pass2=False)
    # thân + bụng sáng + gạch + mào gai cỏ sau lưng
    body = [(30 * math.cos(a), -18 + 14 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, body, gc, "ink", 2.8, seed=seed + 20, amp=0.9)
    fill_shape(ctx, [(-18, -12), (8, -9), (26, -16), (18, -6), (-8, -6)], gc_dk, seed=seed + 21, alpha=0.5)
    hatch(ctx, [(-24, -18), (4, -8), (-20, -8)], angle=40, spacing=4.2, width=0.9, color="ink", seed=seed + 22, alpha=0.48)
    brush(ctx, [(-16, -25), (4, -30), (20, -26)], 1.5, gc_lt, seed=seed + 23, alpha=0.74, pass2=False)
    for k, sx in enumerate((-16, -8, 0, 8)):
        shape(ctx, [(sx - 3, -28), (sx + 1, -38 - (k % 2) * 3), (sx + 4, -27)], K.mix("sage_dk", "ink", 0.2), "ink", 1.4, seed=seed + 24 + k, smooth=False)
    # đầu to + mắt lồi trắng + đồng tử + miệng
    head = [(16 * math.cos(a), -22 + 12 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]]
    shape(ctx, head, gc, "ink", 2.6, seed=seed + 30, amp=0.6)
    blob(ctx, 20, -26, 6.2, "white", seed=seed + 32)
    outline(ctx, [(20 + 6.4 * math.cos(a), -26 + 6.4 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 1.8, "ink", seed=seed + 33, closed=True, double=False)
    blob(ctx, 21.6, -26, 2.6, "ink", seed=seed + 34)
    blob(ctx, 20.6, -27.2, 1.0, "white", seed=seed + 35, alpha=0.9)
    brush(ctx, [(22, -14), (28, -16)], 1.6, "ink", seed=seed + 36, pass2=False)
    brush(ctx, [(4, -34), (14, -38)], 2.2, "ink", seed=seed + 37, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 10. BỨC TƯỢNG ĐÊM TRĂNG (MOON STATUE)
def moon_statue(ctx, x, y, s=1.0, t=0.0, full_moon=True, seed=690):
    """Tượng Nữ Thần Mặt Trăng: bệ đá 2 bậc, tượng áo dài ôm nguyệt cầu, vòng trăng sau đầu."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 10, 58, 18, 0.29)
    st_c = K.mix("paper_sh", "dusk", 0.22)
    st_dk = K.mix("dusk", "ink_fade", 0.4)
    st_lt = K.mix("paper_lt", "paper_sh", 0.35)
    # bệ đá 2 bậc + rêu + nứt
    low = [(-46, 8), (-38, -6), (38, -6), (46, 8), (22, 14), (-22, 14)]
    shape(ctx, low, st_dk, "ink", 2.8, seed=seed, amp=0.8)
    hatch(ctx, [(10, 6), (42, 7), (22, 12), (-2, 10)], angle=22, spacing=4.2, width=0.9, color="ink", seed=seed + 1, alpha=0.52)
    brush(ctx, [(-34, -2), (-12, -4), (12, -4)], 1.5, "paper_sh", seed=seed + 2, alpha=0.68, pass2=False)
    up = [(-34, -6), (-30, -20), (30, -20), (34, -6), (0, 0)]
    shape(ctx, up, st_c, "ink", 2.6, seed=seed + 3, amp=0.7)
    hatch(ctx, [(8, -18), (30, -8), (8, -4)], angle=36, spacing=4.2, width=0.9, color="ink", seed=seed + 4, alpha=0.5)
    brush(ctx, [(-26, -16), (-4, -18), (14, -18)], 1.3, st_lt, seed=seed + 5, alpha=0.72, pass2=False)
    blob(ctx, -30, -8, 5.0, K.mix("sage_dk", "sage", 0.35), seed=seed + 6, points=6, alpha=0.7)
    # vòng trăng sau đầu (crescent/disk)
    moon_c = K.mix("white", "paper_lt", 0.45)
    if full_moon:
        glow(ctx, 0, -112, 68, K.mix("white", "dusk", 0.42), 0.32 + 0.10 * math.sin(t * 4), additive=True)
        ring_pts = [(30 * math.cos(a), -114 + 30 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
        shape(ctx, ring_pts, moon_c, "ink", 2.6, seed=seed + 10, amp=0.5)
        hatch(ctx, [(6, -136), (28, -110), (10, -94)], angle=50, spacing=4.2, width=0.9, color="ink", seed=seed + 11, alpha=0.4)
        blob(ctx, -10, -124, 7.0, "white", seed=seed + 12, alpha=0.85)
    else:
        ring_pts = [(30 * math.cos(a), -114 + 30 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
        shape(ctx, ring_pts, K.mix("dusk", "paper_sh", 0.3), "ink", 2.6, seed=seed + 10, amp=0.5)
        blob(ctx, 10, -118, 26, K.mix("paper", "dusk", 0.12), seed=seed + 12, alpha=0.95)
        brush(ctx, [(14, -138), (26, -118), (16, -98)], 1.4, "ink", seed=seed + 13, alpha=0.55, pass2=False)
    # thân tượng áo choàng dài + nếp gấp + hatch + highlight
    fig = [(-24, -20), (-26, -62), (-18, -92), (-10, -104), (0, -108), (10, -104), (18, -92), (26, -62), (24, -20), (12, -16), (-12, -16)]
    shape(ctx, fig, st_c, "ink", 3.2, seed=seed + 20, amp=1.0)
    fill_shape(ctx, [(4, -102), (17, -90), (25, -62), (23, -22), (8, -18), (12, -60), (6, -86)], st_dk, seed=seed + 21, alpha=0.55)
    hatch(ctx, [(-24, -60), (-2, -18), (-20, -19)], angle=50, spacing=4.2, width=1.0, color="ink", seed=seed + 22, alpha=0.52)
    for k, ox in enumerate((-14, -4, 6, 15)):
        brush(ctx, [(ox * 0.5, -58), (ox * 0.9, -48), (ox, -22)], 1.3, "ink", seed=seed + 24 + k, alpha=0.62, pass2=False)
    brush(ctx, [(-20, -84), (-12, -98), (0, -104)], 1.7, st_lt, seed=seed + 28, alpha=0.78, pass2=False)
    # đầu + mặt nhắm mắt + tóc đá + vương miện hoa sen
    head = [(15 * math.cos(a), -112 + 15 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]]
    shape(ctx, head, st_lt, "ink", 2.4, seed=seed + 30, amp=0.6)
    for ex in (-5, 5):
        brush(ctx, [(ex - 3, -112), (ex, -110), (ex + 3, -112)], 1.4, "ink", seed=seed + 32 + ex, pass2=False)
    brush(ctx, [(-2.5, -103), (0, -102), (2.5, -103)], 1.2, "ink", seed=seed + 34, pass2=False)
    for k, (cx, cy, ang) in enumerate(((-12, -124, -0.7), (-5, -130, -0.3), (4, -130, 0.3), (12, -124, 0.7))):
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(ang)
        shape(ctx, [(0, 4), (-4, -5), (0, -10), (4, -5)], st_c, "ink", 1.6, seed=seed + 36 + k, smooth=False)
        ctx.restore()
    # tay ôm nguyệt cầu phát sáng trước ngực
    orb_y = -64
    orb_c = moon_c if full_moon else K.mix("dusk", "paper_sh", 0.45)
    if full_moon:
        glow(ctx, 0, orb_y, 40, K.mix("white", "dusk", 0.4), 0.36 + 0.1 * math.sin(t * 4 + 1), additive=True)
    for side in (-1, 1):
        arm = [(side * 20, -78), (side * 14, -64), (side * 7, orb_y + 2)]
        brush(ctx, arm, 7.4, "ink", seed=seed + 44 + side, amp=0.5, pass2=False)
        brush(ctx, arm, 4.4, st_c, seed=seed + 44 + side, amp=0.4, pass2=False)
        blob(ctx, side * 7, orb_y + 2, 4.2, st_lt, seed=seed + 46 + side)
    blob(ctx, 0, orb_y, 11.5, orb_c, seed=seed + 50)
    outline(ctx, [(12 * math.cos(a), orb_y + 12 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]], 2.2, "ink", seed=seed + 51, closed=True, double=False)
    blob(ctx, -3.4, orb_y - 3.4, 4.4, "white", seed=seed + 52, alpha=0.9)
    blob(ctx, 4, orb_y + 4, 2.6, K.mix("paper_sh", "dusk", 0.3), seed=seed + 53, alpha=0.7)
    if full_moon:
        for k in range(4):
            u = (t * 0.45 + k * 0.25) % 1.0
            blob(ctx, math.sin(t * 1.8 + k * 2) * 30, -96 - u * 34, 2.0 - u * 0.8, "white", seed=seed + 56 + k, alpha=(1 - u) * 0.8)
    ctx.restore()


if __name__ == "__main__":
    import tempfile
    out_dir = os.path.join(tempfile.gettempdir(), "kb_qa")
    os.makedirs(out_dir, exist_ok=True)
    surf, ctx = K.new_frame("paper")
    cells = [
        ("wormhole", lambda c, x, y: wormhole(c, x, y, 1.55, 0.4, 0.8)),
        ("pig_head_spike", lambda c, x, y: pig_head_spike(c, x, y + 20, 1.65)),
        ("touch_stone (active)", lambda c, x, y: touch_stone(c, x, y + 20, 1.45, 0.4, True)),
        ("petrified_tree", lambda c, x, y: petrified_tree(c, x, y + 20, 1.45)),
        ("salt_stack", lambda c, x, y: salt_stack(c, x, y + 20, 1.5, 0.4)),
        ("lureplant", lambda c, x, y: lureplant(c, x, y + 10, 1.5, 0.4)),
        ("scarecrow", lambda c, x, y: scarecrow(c, x, y + 25, 1.5, 0.4)),
        ("light_bulb_plant", lambda c, x, y: light_bulb_plant(c, x, y + 20, 1.75, 0.4)),
        ("grass_gecko", lambda c, x, y: grass_gecko(c, x, y, 2.2, 0.4, 1)),
        ("moon_statue", lambda c, x, y: moon_statue(c, x, y + 30, 1.3, 0.4, True)),
    ]
    for i, (lbl, fn) in enumerate(cells):
        cx = 180 + (i % 3) * 360; cy = 340 + (i // 3) * 410
        fn(ctx, cx, cy)
        K.draw_text(ctx, lbl, cx, cy + 72, K.FONT_SANS, 24, "ink", "cm")
    K.apply_paper(ctx, 0.45)
    p = os.path.join(out_dir, "props_dst_world_qa.png")
    K.save_png(surf, p)
    print("Saved", p)

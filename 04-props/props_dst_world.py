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
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 8, 72, 24, 0.28)
    rim_c = K.mix("red_dk", "ink", 0.35)
    flesh_lt = K.mix("red", "paper_sh", 0.42)
    outer = [(64 * math.cos(a) * (1 + 0.07 * math.sin(a * 7 + t)), 26 * math.sin(a)) for a in [i / 22 * TAU for i in range(22)]]
    shape(ctx, outer, rim_c, "ink", 2.8, seed=seed, amp=1.0)
    hatch(ctx, outer, angle=32, spacing=5.2, width=1.0, color="ink", seed=seed + 1, alpha=0.48)
    lip = [(52 * math.cos(a), -2 + 19 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, lip, flesh_lt, "ink", 2.2, seed=seed + 2, amp=0.8)
    # họng tối xoáy bên trong + vòng răng trắng mảnh
    k = max(0.35, min(1.0, open_))
    pit = [(36 * k * math.cos(a), -1 + 12 * k * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]]
    fill_shape(ctx, pit, "night", seed=seed + 3, amp=0.5)
    for i in range(10):
        a = i / 10 * TAU + t * 0.6
        bx, by = 34 * k * math.cos(a), -1 + 11 * k * math.sin(a)
        tx, ty = 22 * k * math.cos(a), -1 + 6 * k * math.sin(a)
        shape(ctx, [(bx - 3, by), (tx, ty), (bx + 3, by)], "cream", "ink", 1.1, seed=seed + 10 + i, smooth=False)
    ctx.restore()


# ---------------------------------------------------------------- 2. ĐẦU LỢN CẮM CỌC
def pig_head_spike(ctx, x, y, s=1.0, seed=610):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 4, 24, 7, 0.24)
    pole = [(-3.5, 4), (3.5, 4), (2.8, -68), (-2.8, -68)]
    shape(ctx, pole, K.mix("umber_dk", "ink", 0.34), "ink", 2.0, seed=seed, smooth=False)
    hatch(ctx, pole, angle=-10, spacing=3.8, width=0.9, color="ink", seed=seed + 1, alpha=0.6)
    head = [(19 * math.cos(a), -72 + 16 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]]
    shape(ctx, head, K.mix("skin_sh", "ink_fade", 0.28), "ink", 2.4, seed=seed + 2, amp=0.9)
    hatch(ctx, [(-18, -74), (0, -56), (-14, -58)], angle=45, spacing=4.2, width=0.9, color="ink", seed=seed + 3, alpha=0.45)
    # 2 tai cụp + mõm + mắt chữ X
    shape(ctx, [(-16, -80), (-26, -92), (-8, -86)], K.mix("skin_sh", "ink_fade", 0.36), "ink", 1.8, seed=seed + 4, smooth=False)
    shape(ctx, [(16, -80), (26, -92), (8, -86)], K.mix("skin_sh", "ink_fade", 0.36), "ink", 1.8, seed=seed + 5, smooth=False)
    blob(ctx, 0, -68, 7.5, K.mix("skin", "red", 0.16), seed=seed + 6, sx=1.25, sy=0.75)
    for ex in (-6, 6):
        brush(ctx, [(ex - 2.5, -78), (ex + 2.5, -74)], 1.4, "ink", seed=seed + 10 + ex, pass2=False)
        brush(ctx, [(ex + 2.5, -78), (ex - 2.5, -74)], 1.4, "ink", seed=seed + 12 + ex, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 3. ĐÁ HỒI SINH (TOUCH STONE)
def touch_stone(ctx, x, y, s=1.0, t=0.0, active=True, seed=620):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 8, 86, 26, 0.25)
    # nền ván gỗ tròn rạn nứt
    dais = [(74 * math.cos(a), 2 + 24 * math.sin(a)) for a in [i / 20 * TAU for i in range(20)]]
    shape(ctx, dais, K.mix("umber", "ink_fade", 0.35), "ink", 2.6, seed=seed, amp=0.9)
    hatch(ctx, dais, angle=0, spacing=6.5, width=1.1, color="ink", seed=seed + 1, alpha=0.38)
    for px, py in ((-54, 10), (54, 10)):
        pig_head_spike(ctx, px, py, 0.42, seed=seed + int(abs(px)))
    # phiến đá khắc cổ
    slab_c = K.mix("paper_sh", "ink_fade", 0.28)
    slab = [(-22, 4), (-26, -34), (-16, -66), (0, -76), (18, -64), (26, -32), (22, 4)]
    shape(ctx, slab, slab_c, "ink", 2.8, seed=seed + 10, amp=0.8)
    hatch(ctx, [(-24, -40), (0, 2), (-20, 2)], angle=42, spacing=4.2, width=1.1, color="ink", seed=seed + 11, alpha=0.52)
    brush(ctx, [(0, -74), (16, -62), (22, -28)], 1.4, "paper_lt", seed=seed + 12, alpha=0.65, pass2=False)
    # phù hiệu rạn phát sáng nếu active
    if active:
        glow(ctx, 0, -38, 52, (0.65, 0.85, 1.0), 0.38 + 0.12 * math.sin(t * 4), additive=True)
        rune_c = "white"
    else:
        rune_c = "ink_soft"
    brush(ctx, [(0, -56), (0, -20)], 2.8, rune_c, seed=seed + 15, pass2=False)
    brush(ctx, [(-11, -40), (0, -52), (11, -40)], 2.4, rune_c, seed=seed + 16, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 4. CÂY THÔNG HÓA ĐÁ (PETRIFIED TREE)
def petrified_tree(ctx, x, y, s=1.0, seed=630):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 4, 4, 34, 9, 0.26)
    st_dk = K.mix("paper_sh", "ink_fade", 0.40)
    st_lt = K.mix("paper_dk", "paper_sh", 0.45)
    # gốc đá nứt
    trunk = [(-14, 4), (-11, -56), (11, -56), (14, 4)]
    shape(ctx, trunk, st_dk, "ink", 2.4, seed=seed, amp=0.7, smooth=False)
    hatch(ctx, [(-12, -52), (0, 2), (-12, 2)], angle=82, spacing=4.0, width=1.1, color="ink", seed=seed + 1, alpha=0.62)
    # 3 khối đá hình chóp tán thông có khe nứt tối
    for i, (ty, hw, hh) in enumerate(((-44, 44, 36), (-78, 34, 34), (-108, 22, 30))):
        pts = [(-hw, ty), (-hw * 0.48, ty - hh * 0.72), (0, ty - hh), (hw * 0.50, ty - hh * 0.68), (hw, ty), (0, ty + 8)]
        shape(ctx, pts, st_dk, "ink", 2.6, seed=seed + 5 + i, amp=0.9, smooth=False)
        fill_shape(ctx, [(0, ty - hh + 2), (hw * 0.46, ty - hh * 0.65), (hw * 0.88, ty - 2), (2, ty + 4)], st_lt, seed=seed + 15 + i, alpha=0.65, smooth=False)
        hatch(ctx, [(-hw * 0.88, ty - 2), (-hw * 0.1, ty - hh * 0.5), (-4, ty + 4)], angle=56, spacing=3.8, width=1.0, color="ink", seed=seed + 25 + i, alpha=0.58)
        brush(ctx, [(-hw * 0.3, ty - hh * 0.4), (-hw * 0.12, ty - 4)], 1.4, "ink", seed=seed + 35 + i, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 5. MỎ MUỐI BIỂN (SALT STACK)
def salt_stack(ctx, x, y, s=1.0, t=0.0, seed=640):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    # vòng sóng xanh rêu quanh chân
    outline(ctx, [(42 * math.cos(a), 6 + 12 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]], 2.2, "paper_lt", seed=seed, alpha=0.7, closed=True, double=False)
    sc = K.mix("cream", "paper_lt", 0.5)
    sh = K.mix("paper_sh", "sage", 0.28)
    pillar = [(-22, 6), (-18, -38), (-28, -56), (-16, -78), (-10, -110), (0, -124), (12, -106), (18, -74), (28, -52), (20, -34), (22, 6)]
    shape(ctx, pillar, sc, "ink", 2.4, seed=seed + 2, amp=0.8, smooth=False)
    fill_shape(ctx, [(-20, 4), (-16, -76), (-8, -108), (0, -120), (0, 4)], sh, seed=seed + 3, alpha=0.55, smooth=False)
    hatch(ctx, [(-18, -70), (-2, -4), (-18, -4)], angle=45, spacing=4.2, width=0.9, color="ink_fade", seed=seed + 4, alpha=0.45)
    # vệt tinh thể lấp lánh
    brush(ctx, [(4, -104), (14, -74)], 1.6, "white", seed=seed + 6, alpha=0.9, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 6. CÂY THỊT LÁ (LUREPLANT)
def lureplant(ctx, x, y, s=1.0, t=0.0, seed=650):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 8, 52, 16, 0.26)
    sw = math.sin(t * 2.6 + seed) * 3.0
    # lá xòe sẫm
    for ang, L in ((-1.0, 48), (-0.45, 56), (0.45, 56), (1.0, 48)):
        ctx.save(); ctx.rotate(ang)
        leaf = [(0, 4), (-14, -L * 0.45), (0, -L), (14, -L * 0.45)]
        shape(ctx, leaf, K.mix("sage_dk", "ink", 0.34), "ink", 2.2, seed=seed + int(ang * 10))
        brush(ctx, [(0, 0), (0, -L * 0.85)], 1.2, "ink", seed=seed + 5 + int(ang * 10), pass2=False)
        ctx.restore()
    # củ tròn hồng đỏ gân vàng ở giữa
    bulb = [(28 * math.cos(a), -24 + sw * 0.2 + 24 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]]
    shape(ctx, bulb, K.mix("red_dk", "paper_sh", 0.25), "ink", 2.6, seed=seed + 10)
    hatch(ctx, [(-26, -24), (-4, 0), (-22, -2)], angle=40, spacing=4.0, width=0.9, color="ink", seed=seed + 11, alpha=0.48)
    # 2 mầm mắt thịt nhỏ bên cạnh
    for ex, ey in ((-46, 4), (48, 6)):
        brush(ctx, [(ex, ey), (ex + sw * 0.5, ey - 28)], 5.2, K.mix("red_dk", "umber_dk", 0.4), seed=seed + ex, pass2=False)
        blob(ctx, ex + sw * 0.5, ey - 32, 8.0, "white", seed=seed + ex + 2)
        blob(ctx, ex + sw * 0.5 + 1.5, ey - 32, 3.6, "red_dk", seed=seed + ex + 3)
    ctx.restore()


# ---------------------------------------------------------------- 7. BÙ NHÌN BÍ NGÔ (SCARECROW)
def scarecrow(ctx, x, y, s=1.0, t=0.0, seed=660):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 6, 36, 10, 0.22)
    brush(ctx, [(0, 6), (0, -112)], 6.5, K.mix("umber_dk", "ink", 0.35), seed=seed, pass2=False)
    brush(ctx, [(-44, -76), (44, -76)], 5.5, K.mix("umber_dk", "ink", 0.35), seed=seed + 1, pass2=False)
    # áo vải vá rách
    coat = [(-22, -80), (22, -80), (30, -34), (-30, -34)]
    shape(ctx, coat, K.mix("paper_dk", "umber_lt", 0.45), "ink", 2.4, seed=seed + 3, smooth=False)
    hatch(ctx, coat, angle=70, spacing=5.0, width=0.9, color="ink", seed=seed + 4, alpha=0.35)
    # đầu bí ngô khắc mắt + mũ rơm
    p_c = K.mix("fire_dk", "umber_lt", 0.40)
    shape(ctx, [(20 * math.cos(a), -98 + 16 * math.sin(a)) for a in [i / 16 * TAU for i in range(16)]], p_c, "ink", 2.4, seed=seed + 8)
    for ex in (-7, 7):
        shape(ctx, [(ex - 3, -100), (ex, -106), (ex + 3, -100)], "ink", "ink", 1.0, seed=seed + 10 + ex, smooth=False)
    shape(ctx, [(-26, -110), (26, -110), (14, -124), (-14, -124)], K.mix("paper_dk", "fire_lt", 0.25), "ink", 2.2, seed=seed + 15, smooth=False)
    ctx.restore()


# ---------------------------------------------------------------- 8. CÂY QUẢ ĐÈN HANG ĐỘNG
def light_bulb_plant(ctx, x, y, s=1.0, t=0.0, seed=670):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 4, 24, 7, 0.22)
    sw = math.sin(t * 2.4 + seed) * 4.0
    stem = [(0, 4), (-8, -32), (-10 + sw * 0.4, -68), (8 + sw, -84)]
    brush(ctx, stem, 6.2, "ink", seed=seed, amp=0.6, pass2=False)
    brush(ctx, stem, 3.2, K.mix("sage_dk", "ink", 0.3), seed=seed, amp=0.5, pass2=False)
    bx, by = 10 + sw, -70
    glow(ctx, bx, by, 48, (0.70, 0.90, 1.0), 0.50 + 0.08 * math.sin(t * 5), additive=True)
    bulb = [(bx + 12 * math.cos(a), by + 15 * math.sin(a)) for a in [i / 14 * TAU for i in range(14)]]
    shape(ctx, bulb, "white", "ink", 2.0, seed=seed + 4)
    blob(ctx, bx - 3, by - 4, 4.5, (0.76, 0.94, 1.0), seed=seed + 5, alpha=0.8)
    ctx.restore()


# ---------------------------------------------------------------- 9. TẮC KÈ CỎ (GRASS GECKO)
def grass_gecko(ctx, x, y, s=1.0, t=0.0, facing=1, seed=680):
    skit = math.sin(t * 14 + seed) * 4.0
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    _rad_shadow(ctx, 0, 6, 36, 10, 0.22)
    gc = K.mix("sage", "umber_lt", 0.35)
    # đuôi cỏ xòe
    for ang, L in ((-0.4, 34), (0.0, 42), (0.4, 32)):
        brush(ctx, [(-22, -16), (-22 - math.cos(ang) * L, -18 - math.sin(ang) * L * 0.7 - 12)], 4.2, "ink", seed=seed + int(ang * 10), pass2=False)
        brush(ctx, [(-22, -16), (-22 - math.cos(ang) * L, -18 - math.sin(ang) * L * 0.7 - 12)], 2.4, "paper_dk", seed=seed + int(ang * 10), pass2=False)
    for lx, ph in ((-14, skit), (14, -skit)):
        brush(ctx, [(lx, -12), (lx + ph * 0.5, 6)], 5.0, "ink", seed=seed + lx, pass2=False)
    body = [(28 * math.cos(a), -18 + 14 * math.sin(a)) for a in [i / 18 * TAU for i in range(18)]]
    shape(ctx, body, gc, "ink", 2.4, seed=seed + 8)
    hatch(ctx, [(-24, -18), (6, -6), (-20, -6)], angle=40, spacing=4.2, width=0.9, color="ink", seed=seed + 9, alpha=0.4)
    blob(ctx, 20, -24, 5.2, "white", seed=seed + 12)
    blob(ctx, 21.5, -24, 2.2, "ink", seed=seed + 13)
    ctx.restore()


# ---------------------------------------------------------------- 10. BỨC TƯỢNG ĐÊM TRĂNG (MOON STATUE)
def moon_statue(ctx, x, y, s=1.0, t=0.0, full_moon=True, seed=690):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _rad_shadow(ctx, 0, 8, 52, 16, 0.28)
    st_c = K.mix("paper_sh", "dusk", 0.22)
    shape(ctx, [(-38, 6), (38, 6), (30, -18), (-30, -18)], st_c, "ink", 2.6, seed=seed, smooth=False)
    # thân tượng đá vương miện hoa sen
    fig = [(-22, -16), (-28, -68), (-16, -98), (-24, -128), (0, -148), (24, -128), (16, -98), (28, -68), (22, -16)]
    shape(ctx, fig, st_c, "ink", 2.8, seed=seed + 2)
    hatch(ctx, [(-26, -70), (-2, -18), (-20, -18)], angle=50, spacing=4.2, width=1.1, color="ink", seed=seed + 3, alpha=0.52)
    if full_moon:
        glow(ctx, 0, -110, 62, (0.68, 0.85, 1.0), 0.55 + 0.12 * math.sin(t * 4), additive=True)
        blob(ctx, 0, -110, 12, "white", seed=seed + 5)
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

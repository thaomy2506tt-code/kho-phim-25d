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
    """Vòng 7 viên đá xám quanh đống củi; cold=True vẽ Lò Lửa Lạnh xanh băng mùa Hè."""
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 12, 74, 24, 0.24)
    # nền tro
    blob(ctx, 0, 4, 48, "ink_soft" if not cold else K.mix("dusk", "paper_sh", 0.5), seed=seed, sx=1.25, sy=0.45, alpha=0.82)
    # củi bắt chéo
    for ang, ox, oy in ((-0.32, -8, 2), (0.34, 8, 4), (0.04, 0, -2)):
        ctx.save(); ctx.translate(ox, oy); ctx.rotate(ang)
        log = [(-28, -5), (28, -5), (26, 6), (-26, 6)]
        shape(ctx, log, "umber_dk", "ink", 2.4, seed=seed + int(ang * 100), amp=0.8)
        ctx.restore()
    # vòng đá trước & sau
    stones = [(-54, -4, 15, 11), (-34, -18, 14, 10), (0, -22, 16, 11), (36, -17, 14, 10),
              (55, -2, 15, 11), (30, 14, 17, 12), (-2, 18, 18, 12), (-36, 13, 16, 12)]
    base_c = K.mix("paper_sh", "dusk", 0.28) if cold else "paper_sh"
    hi_c = "paper_lt"
    for i, (sx, sy, rx, ry) in enumerate(stones):
        pts = [(sx + math.cos(k / 8 * TAU) * rx, sy + math.sin(k / 8 * TAU) * ry) for k in range(8)]
        shape(ctx, pts, base_c, "ink", 2.6, seed=seed + 20 + i, amp=1.0)
        blob(ctx, sx - rx * 0.25, sy - ry * 0.25, rx * 0.36, hi_c, seed=seed + 40 + i, points=6, alpha=0.55, sx=1.2, sy=0.7)
        hatch(ctx, pts, angle=38, spacing=4.4, width=1.0, color="ink", seed=seed + 60 + i, alpha=0.48, amp=0.4)
    # lửa
    if lit and fuel > 0.02:
        sz = 0.45 + 0.72 * max(0.0, min(1.0, fuel))
        if cold:
            glow(ctx, 0, -34 * sz, 110 * sz, (0.45, 0.86, 0.98), 0.42 + 0.06 * math.sin(t * 7), additive=True)
            sw = math.sin(t * 11 + seed) * 6.0 * sz
            outer = [(0, 4), (-22 * sz, -8 * sz), (-14 * sz + sw * 0.4, -38 * sz), (sw, -76 * sz), (16 * sz + sw * 0.5, -36 * sz), (22 * sz, -8 * sz)]
            inner = [(0, 2), (-11 * sz, -8 * sz), (sw * 0.6, -48 * sz), (11 * sz, -8 * sz)]
            fill_shape(ctx, outer, (0.40, 0.78, 0.96), seed=seed + 80, amp=1.4, alpha=0.92)
            fill_shape(ctx, inner, "white", seed=seed + 81, amp=0.9, alpha=0.95)
        else:
            PR.flame(ctx, 0, 2, s=3.4 * sz, t=t, size=1.0, seed=seed + 85, glow_alpha=0.50, embers=True)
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
    hatch(ctx, [(-38, -28), (18, -8), (-36, -8)], angle=28, spacing=4.8, width=0.9, color="ink", seed=seed + 9, alpha=0.36)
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
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 8, 38, 12, 0.20)
    # chân đế gang/gỗ woodcut + gạch bóng + đinh tán
    base_pts = [(-22, 6), (22, 6), (8, -12), (-8, -12)]
    shape(ctx, base_pts, K.mix("umber_dk", "ink", 0.28), "ink", 2.6, seed=seed, amp=0.8)
    hatch(ctx, [(0, -11), (20, 5), (0, 5)], angle=48, spacing=4.2, width=0.9, color="ink", seed=seed + 11, alpha=0.54)
    brush(ctx, [(0, -10), (0, -76)], 7.2, K.mix("ink_fade", "ink", 0.42), seed=seed + 1, amp=0.6, pass2=False)
    brush(ctx, [(-1.5, -14), (-1.5, -72)], 1.2, "paper_sh", seed=seed + 12, alpha=0.45, pass2=False)
    # đáy lồng + rãnh ván + đinh tán
    tray = [(-34, -76), (34, -76), (28, -68), (-28, -68)]
    shape(ctx, tray, K.mix("umber", "umber_dk", 0.30), "ink", 2.8, seed=seed + 2, amp=0.8)
    hatch(ctx, [(-26, -75), (26, -75), (24, -69), (-24, -69)], angle=0, spacing=3.8, width=0.8, color="ink", seed=seed + 13, alpha=0.42)
    for rx in (-22, 0, 22):
        blob(ctx, rx, -72, 1.5, "paper_sh", seed=seed + 14 + rx, alpha=0.8)
    # chim bên trong
    if bird:
        bob = math.sin(t * 4.5 + seed) * 1.8
        bc = K.mix("red", "ink", 0.16) if bird == "red" else "ink"
        brush(ctx, [(-24, -102), (24, -102)], 3.2, "umber_dk", seed=seed + 3, amp=0.4, pass2=False)
        blob(ctx, 0, -116 + bob, 11.5, bc, seed=seed + 4, sx=1.1, sy=0.95)
        hatch(ctx, [(-10, -116 + bob), (4, -106 + bob), (-8, -106 + bob)], angle=42, spacing=3.8, width=0.9, color="ink", seed=seed + 15, alpha=0.42)
        blob(ctx, 10, -119 + bob, 4.2, "fire_lt", seed=seed + 5, points=5)
        if (t * 0.7 + seed) % 3.2 > 0.14:
            blob(ctx, 4, -120 + bob, 2.0, "white", seed=seed + 6, points=6)
    # nan sắt vòm
    for ox in (-30, -18, -6, 6, 18, 30):
        pts = [(ox, -76), (ox * 1.02, -122), (ox * 0.55, -148), (0, -156)]
        brush(ctx, pts, 2.4, "ink_soft", seed=seed + 20 + int(ox), amp=0.5, pass2=False)
    outline(ctx, [(-34, -76), (-35, -120), (-20, -150), (0, -158), (20, -150), (35, -120), (34, -76)], 3.2, "ink", seed=seed + 30, amp=0.9, closed=False, double=False)
    ctx.new_path(); ctx.arc(0, -166, 8, 0, TAU); ctx.set_source_rgba(*K.col("ink")); ctx.set_line_width(2.6); ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- 6. LỀU VẢI (TENT)
def tent(ctx, x, y, s=1.0, t=0.0, glow_in=0.0, seed=60):
    """Lều chóp teepee vải xám kem, cửa tam giác tối."""
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 14, 96, 26, 0.24)
    # gậy đỉnh bắt chéo
    for dx in (-26, 0, 26):
        brush(ctx, [(0, -158), (dx, -196)], 5.5, "umber_dk", seed=seed + dx, amp=0.8, pass2=False)
    body = [(-86, 6), (-14, -152), (0, -164), (14, -152), (86, 6), (26, 14), (-26, 14)]
    shape(ctx, body, K.mix("paper_sh", "sage", 0.28), "ink", 3.6, seed=seed + 10, amp=1.4)
    hatch(ctx, [(12, -148), (82, 4), (24, 12), (2, -78)], angle=58, spacing=4.8, width=1.0, color="ink", seed=seed + 11, alpha=0.54)
    for ox in (-48, -28, 34, 56):
        brush(ctx, [(0, -154), (ox, 8)], 1.2, "ink_fade", seed=seed + 20 + ox, alpha=0.45, pass2=False)
    brush(ctx, [(-80, 0), (-12, -148)], 1.6, "paper_lt", seed=seed + 14, alpha=0.62, pass2=False)
    brush(ctx, [(-12, -156), (12, -156)], 2.8, "umber_dk", seed=seed + 15, pass2=False)
    door = [(-26, 12), (-16, -54), (0, -78), (16, -54), (26, 12)]
    fill_shape(ctx, door, "night", seed=seed + 12, amp=1.0)
    if glow_in > 0.02:
        glow(ctx, 0, -24, 52, "fire_lt", 0.45 * glow_in, additive=True)
    outline(ctx, door, 2.8, "ink", seed=seed + 13, amp=0.8, closed=False, double=False)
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
    """Ụ tổ ong vàng rơm có vân lục giác & lỗ tối."""
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 10, 56, 18, 0.22)
    hc = K.mix("umber_lt", "fire_lt", 0.30)
    mound = [(-50, 4), (-52, -32), (-36, -68), (-12, -88), (16, -86), (40, -64), (52, -28), (48, 6)]
    shape(ctx, mound, hc, "ink", 3.4, seed=seed, amp=1.4)
    hatch(ctx, [(6, -82), (48, -28), (46, 4), (-4, 4)], angle=42, spacing=4.6, width=1.0, color="ink", seed=seed + 3, alpha=0.52)
    for ry in (-70, -54, -38, -22, -6):
        w_ = 22 if ry <= -70 else (34 if ry <= -54 else (42 if ry <= -38 else 46))
        brush(ctx, [(-w_, ry), (0, ry + 7), (w_, ry - 2)], 2.0, K.mix("umber_dk", "ink", 0.25), seed=seed + abs(ry), amp=0.9, alpha=0.72, pass2=False)
    brush(ctx, [(-44, -28), (-28, -66), (-8, -82)], 1.5, "paper_lt", seed=seed + 4, alpha=0.55, pass2=False)
    # lỗ tối chân phải + viền
    blob(ctx, 18, -14, 14, "ink", seed=seed + 10, sx=0.85, sy=1.15)
    # 2 ong vo ve bay vòng ngoài tổ (lệch pha tránh đè giữa thân trông như mắt!)
    for k in range(2):
        ang = t * 3.8 + k * math.pi + 1.05
        bx = math.cos(ang) * 78; by = -66 + math.sin(ang * 2) * 18
        blob(ctx, bx - 1, by - 5, 4.0, "white", seed=seed + 24 + k, alpha=0.75, sx=0.8, sy=1.2)
        blob(ctx, bx, by, 5.5, "fire_lt", seed=seed + 20 + k, sx=1.3, sy=0.9)
        blob(ctx, bx + 2, by, 3.0, "ink", seed=seed + 22 + k, sx=0.7, sy=0.9)
    ctx.restore()


# ---------------------------------------------------------------- 9. ĐÁ NHIỆT (THERMAL STONE)
def thermal_stone(ctx, x, y, s=1.0, t=0.0, temp=0.0, seed=90):
    """temp: -1.0 xanh băng, 0.0 xám nguội, +0.6 cam đỏ nóng, +1.0 trắng rực."""
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    if temp < -0.25:
        c = K.mix("paper_sh", (0.35, 0.78, 0.96), min(1.0, abs(temp)))
        glow(ctx, 0, -14, 48, (0.45, 0.85, 1.0), 0.35 * abs(temp), additive=True)
    elif temp > 0.25:
        c = K.mix("fire", "white", max(0.0, (temp - 0.55) / 0.45)) if temp > 0.55 else K.mix("paper_sh", "fire", temp / 0.55)
        glow(ctx, 0, -14, 62, "fire_lt" if temp > 0.75 else "fire", (0.32 + 0.28 * temp) * (0.9 + 0.1 * math.sin(t * 7)), additive=True)
    else:
        c = "paper_sh"
    stone = [(28 * math.cos(k / 16 * TAU), -15 + 22 * math.sin(k / 16 * TAU) * (0.94 if k % 2 else 1.0)) for k in range(16)]
    shape(ctx, stone, c, "ink", 3.2, seed=seed, amp=0.8)
    hatch(ctx, [(2, -16), (26, -12), (16, 4), (-14, 4)], angle=42, spacing=4.2, width=0.9, color="ink", seed=seed + 6, alpha=0.42)
    blob(ctx, -8, -22, 9, "white", seed=seed + 1, alpha=0.28, sx=1.2, sy=0.7)
    # vân xoáy tròn giữa + vết nứt nhỏ
    ctx.new_path(); ctx.arc(0, -15, 11, 0, TAU)
    ctx.set_source_rgba(*K.col("ink", 0.65)); ctx.set_line_width(2.2); ctx.stroke()
    brush(ctx, [(-16, -24), (-9, -18)], 1.6, "ink", seed=seed + 3, alpha=0.55, pass2=False)
    brush(ctx, [(12, -8), (19, -4)], 1.6, "ink", seed=seed + 4, alpha=0.55, pass2=False)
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
        hatch(ctx, [(-30, 8), (30, 8), (16, 15), (-16, 15)], angle=28, spacing=4.0, width=0.9, color="ink", seed=seed + 6, alpha=0.38)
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
        hatch(ctx, [(px, -h / 2 + 2), (px + 4, h / 2 - 2), (px, h / 2 - 2)], angle=86, spacing=3.2, width=0.8, color="ink", seed=seed + 20 + i, alpha=0.45)
        brush(ctx, [(px - 2, -h / 2 + 4), (px - 2, h / 2 - 4)], 1.0, "paper_lt", seed=seed + 30 + i, alpha=0.45, pass2=False)
    brush(ctx, [(-28, -4), (28, -6)], 5.0, "umber_dk", seed=seed + 10, amp=0.5, pass2=False)
    brush(ctx, [(-28, 8), (28, 6)], 4.0, "umber_dk", seed=seed + 11, amp=0.5, pass2=False)
    ctx.restore()


# ---------------------------------------------------------------- 12. CỘT THU LÔI & Ô ĐẤT
def lightning_rod(ctx, x, y, s=1.0, t=0.0, charged=0.0, seed=150):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 8, 28, 10, 0.22)
    base = [(-16, 6), (16, 6), (12, -16), (-12, -16)]
    shape(ctx, base, "paper_sh", "ink", 2.6, seed=seed)
    hatch(ctx, [(0, -15), (15, 5), (0, 5)], angle=45, spacing=4.2, width=0.9, color="ink", seed=seed + 2, alpha=0.52)
    brush(ctx, [(0, -14), (0, -168)], 7.2, "ink", seed=seed + 1, amp=0.5, pass2=False)
    brush(ctx, [(0, -14), (0, -168)], 4.2, K.mix("ink_fade", "paper_sh", 0.35), seed=seed + 1, amp=0.4, pass2=False)
    for dx in (-18, 0, 18):
        brush(ctx, [(0, -142), (dx, -178 if dx == 0 else -164)], 3.8, K.mix("umber_lt", "fire", 0.32), seed=seed + 5 + dx, amp=0.4, pass2=False)
    blob(ctx, 0, -182, 9.0, "white" if charged > 0.2 else "paper_sh", seed=seed + 10)
    outline(ctx, [(9 * math.cos(a), -182 + 9 * math.sin(a)) for a in [i / 12 * TAU for i in range(12)]], 1.8, "ink", seed=seed + 11, closed=True, double=False)
    if charged > 0.05:
        glow(ctx, 0, -182, 54, (0.65, 0.90, 1.0), 0.55 * charged * (0.8 + 0.2 * math.sin(t * 22)), additive=True)
    ctx.restore()


def farm_plot(ctx, x, y, s=1.0, t=0.0, stage="giant_potato", seed=160):
    """Ô đất vuông phối cảnh xiên. stage: empty | sprout | giant_potato."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    tile = [(-92, 6), (-56, -42), (56, -42), (92, 6), (0, 34)]
    shape(ctx, tile, K.mix("umber_dk", "ink", 0.24), "ink", 3.4, seed=seed, amp=1.6)
    hatch(ctx, [(-82, 4), (0, 30), (80, 4)], angle=14, spacing=6.0, width=0.9, color="ink", seed=seed + 3, alpha=0.38)
    for hx, hy in ((-40, -16), (0, -18), (40, -16), (-22, 6), (22, 6)):
        blob(ctx, hx, hy, 8.0, "ink", seed=seed + hx, alpha=0.46, sx=1.5, sy=0.65)
        if stage == "sprout":
            brush(ctx, [(hx, hy), (hx - 5, hy - 18)], 3.4, "sage", seed=seed + 10 + hx, amp=0.5, pass2=False)
            brush(ctx, [(hx, hy), (hx + 6, hy - 16)], 3.4, "sage_dk", seed=seed + 20 + hx, amp=0.5, pass2=False)
    if stage == "giant_potato":
        g = [(-44, 0), (-52, -48), (-28, -94), (16, -98), (46, -62), (42, -6), (0, 12)]
        shape(ctx, g, K.mix("paper_dk", "umber_lt", 0.28), "ink", 3.6, seed=seed + 30, amp=1.4)
        hatch(ctx, [(6, -94), (44, -62), (40, -6), (-2, 10)], angle=38, spacing=4.4, width=1.0, color="ink", seed=seed + 31, alpha=0.52)
        brush(ctx, [(-42, -48), (-24, -88), (8, -94)], 1.5, "paper_lt", seed=seed + 32, alpha=0.55, pass2=False)
        for ox, oy in ((-16, -54), (14, -36), (-4, -22)):
            blob(ctx, ox, oy, 3.8, "umber_dk", seed=seed + 40 + ox, alpha=0.72)
        brush(ctx, [(0, -96), (-18, -118)], 4.0, "sage_dk", seed=seed + 50, amp=0.6, pass2=False)
        brush(ctx, [(0, -96), (16, -122)], 4.0, "sage", seed=seed + 51, amp=0.6, pass2=False)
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
        brush(ctx, [(-28, -98), (10, -108), (44, -96)], 1.5, "umber_lt", seed=seed + 12, alpha=0.38, pass2=False)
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
    ctx.save(); ctx.translate(x + lunge * 16 * facing, y); ctx.scale(s * facing, s)
    _shadow(ctx, 0, 12, 58, 15, 0.24)
    col_map = {"normal": K.mix("ink_soft", "ink", 0.16), "ice": K.mix("dusk", (0.45, 0.85, 1.0), 0.45), "fire": K.mix("red_dk", "ink", 0.20)}
    c = col_map.get(variant, "ink_soft")
    if variant == "fire":
        glow(ctx, 0, -40, 76, "fire", 0.36 + 0.1 * math.sin(t * 14), additive=True)
    elif variant == "ice":
        glow(ctx, 0, -40, 72, (0.55, 0.88, 1.0), 0.32 + 0.08 * math.sin(t * 10), additive=True)
    # 4 chân cong năng động (có khớp đùi/cẳng!)
    stride = math.sin(t * 12 + seed) * 12
    for lx, ph in ((-34, stride), (-20, -stride), (18, -stride), (34, stride)):
        brush(ctx, [(lx, -28), (lx - 6 + ph * 0.25, -10), (lx + ph * 0.45, 10)], 6.8, c, seed=seed + lx, amp=0.5, taper_start=1.1, taper_end=0.55, pass2=False)
    # đuôi lông vểnh + thân hóp bụng săn chắc + gai lưng woodcut
    brush(ctx, [(-44, -40), (-62, -56), (-72, -74)], 6.8, c, seed=seed + 12, amp=0.8, taper_start=1.0, taper_end=0.25, pass2=False)
    body = [(-48, -38), (-34, -52), (-14, -54), (0, -64), (10, -54), (24, -64), (36, -54), (48, -50),
            (46, -28), (22, -22), (0, -30), (-26, -22), (-46, -26)]
    shape(ctx, body, c, "ink", 3.2, seed=seed + 10, amp=0.8)
    hatch(ctx, [(-42, -36), (38, -26), (18, -24), (-28, -24)], angle=42, spacing=4.6, width=0.9, color="ink", seed=seed + 15, alpha=0.48)
    for rx in (-18, -6, 6, 18):
        brush(ctx, [(rx, -48), (rx - 4, -34)], 1.2, "paper_sh", seed=seed + 30 + rx, alpha=0.35, pass2=False)
    # đầu nhọn + tai sói vểnh + mõm há răng nhọn!
    ear = [(34, -56), (26, -78), (44, -62)]
    shape(ctx, ear, c, "ink", 2.8, seed=seed + 18, smooth=False)
    head = [(36, -54), (58, -62), (88, -50), (70, -44), (54, -42), (78, -28), (46, -32)]
    shape(ctx, head, c, "ink", 3.0, seed=seed + 20, amp=0.7, smooth=False)
    for tx, ty in ((62, -48), (72, -46), (60, -35)):
        shape(ctx, [(tx - 3, ty), (tx, ty + (6 if ty < -40 else -6)), (tx + 3, ty)], "white", "ink", 1.2, seed=seed + tx, smooth=False)
    # mắt rực hung dữ
    blob(ctx, 52, -53, 4.6, "fire_lt" if variant != "ice" else "white", seed=seed + 25)
    blob(ctx, 53, -53, 1.9, "ink", seed=seed + 26)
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

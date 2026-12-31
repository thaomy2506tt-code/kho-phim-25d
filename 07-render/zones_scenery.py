# -*- coding: utf-8 -*-
"""zones_scenery.py — cảnh nền RIÊNG cho từng ô bản đồ (khác nhau nhưng nối liền bằng đường mòn chung).

Mỗi ô rộng 4320 đơn vị thế giới (= 4 màn hình). Bố cục từng ô (hậu cảnh -> trung cảnh -> lối đi):
  Base: ô cát dọn sạch 4 góc, ngã tư đường mòn (đi ngang A<->B, đi dọc B<->C/D), thông già ven ô.
  A1 đồng cỏ cành khô | A2 rừng thông tầng sâu | A3 bãi đá (vàng/thường/đá lửa) | A4 đồng cỏ bò.
  B1 sân sự kiện hàng rào | B2 đất đỏ củi khô | B3 tổ nhện tơ trắng | B4 đầm lầy nước/sậy.
  C1 hậu cảnh cỏ bò | C2 sa mạc xương rồng | C3 cao nguyên đá | C4 dãy núi xa + mây.
  D1 tiền cảnh di tích (cột đá vỡ) | D2 tiền cảnh bia mộ + cây chết, sương thấp.
Đường mòn chung: dải đất mòn ngang qua mọi ô ở y~1395 + đá lát thưa; ô Base có thêm lối dọc lên C / xuống D.
"""
import math
import inkcore as K
import props as PR
import props_v3 as PV3
import props_ep02 as P2
import props_dst_lib as PDL
import props_dst_world2 as PDW2

TILE = 4320
ZONE_CENTERS = {
    "A4": -17280, "A3": -12960, "A2": -8640, "A1": -4320, "Base": 0,
    "B1": 4320, "B2": 8640, "B3": 12960, "B4": 17280,
    "C1": -1080, "C2": -4320, "C3": -8640, "C4": -12960, "D1": 1080, "D2": 4320, "D3": 8640, "D4": 12960,
}


# Trọng số mặt đất dọc trục X: (tâm ô, tỉ trọng cỏ xanh, cát sạch, đỏ, tối/rừng, đá vụn, ướt đầm)
AXIS = [
    (-17280, (0.9, 0.1, 0.0, 0.2, 0.1, 0.0)),  # A4 đồng cỏ bò
    (-12960, (0.25, 0.3, 0.0, 0.1, 0.9, 0.0)),  # A3 bãi đá
    (-8640, (0.55, 0.05, 0.0, 0.95, 0.3, 0.0)),  # A2 rừng thông
    (-4320, (1.0, 0.15, 0.0, 0.25, 0.15, 0.0)),  # A1 đồng cỏ cành khô
    (0, (0.35, 1.0, 0.0, 0.3, 0.2, 0.0)),        # Base ô cát đã dọn
    (4320, (0.3, 0.9, 0.05, 0.3, 0.2, 0.0)),     # B1 sân sự kiện
    (8640, (0.15, 0.35, 0.95, 0.55, 0.35, 0.0)),  # B2 đất đỏ củi khô
    (12960, (0.2, 0.1, 0.0, 0.95, 0.3, 0.1)),    # B3 tổ nhện tối
    (17280, (0.45, 0.15, 0.0, 0.5, 0.3, 1.0)),   # B4 đầm lầy ướt
]
# C/D là các LÀN theo chiều sâu dùng chung hệ đất với hồ sơ trọng số riêng khi đứng ở làn đó
DEPTH_PROFILES = {
    "C1": (0.9, 0.15, 0.0, 0.25, 0.15, 0.0), "C2": (0.1, 1.0, 0.05, 0.1, 0.3, 0.0),
    "C3": (0.25, 0.35, 0.0, 0.25, 0.85, 0.0), "C4": (0.3, 0.3, 0.0, 0.2, 0.6, 0.0),
    "D1": (0.35, 0.5, 0.0, 0.35, 0.5, 0.0), "D2": (0.25, 0.25, 0.0, 0.7, 0.3, 0.05),
    "D3": (0.3, 0.45, 0.0, 0.45, 0.65, 0.0), "D4": (0.45, 0.2, 0.0, 0.85, 0.3, 0.1),
}


def _axis_weights(x, override=None):
    if override == "C":
        centers = [ZONE_CENTERS[z] for z in ("C1", "C2", "C3", "C4")]
        keys = ["C1", "C2", "C3", "C4"]
        j = min(range(4), key=lambda k: abs(x - centers[k]))
        return DEPTH_PROFILES[keys[j]]
    if override == "D":
        centers = [ZONE_CENTERS[z] for z in ("D1", "D2", "D3", "D4")]
        keys = ["D1", "D2", "D3", "D4"]
        j = min(range(4), key=lambda k: abs(x - centers[k]))
        return DEPTH_PROFILES[keys[j]]
    if override is not None:
        return DEPTH_PROFILES.get(override, AXIS[4][1])
    if x <= AXIS[0][0]:
        return AXIS[0][1]
    if x >= AXIS[-1][0]:
        return AXIS[-1][1]
    for i in range(len(AXIS) - 1):
        x0, w0 = AXIS[i]; x1, w1 = AXIS[i + 1]
        if x0 <= x <= x1:
            f = (x - x0) / (x1 - x0)
            f = f * f * (3 - 2 * f)  # smoothstep: chuyển sắc mượt giữa hai ô, không khấc
            return tuple(w0[k] + (w1[k] - w0[k]) * f for k in range(6))
    return AXIS[4][1]


def _ground_tint(x, override=None):
    g, sand, red, dark, rock, wet = _axis_weights(x, override)
    col = K.mix("sage", "paper_sh", 0.35 + sand * 0.30)
    col = K.mix(col, "umber_dk", dark * 0.35 + red * 0.25)
    col = K.mix(col, K.mix("red_dk", "umber_dk", 0.5), red * 0.55)
    col = K.mix(col, K.mix("paper_sh", "umber_lt", 0.4), sand * 0.40)
    col = K.mix(col, K.mix("sage_dk", "ink", 0.4), wet * 0.4)
    return col


def world_ground(ctx, t, x0, x1, y=1372.0, override=None, seed=3000):
    """ĐẤT NỀN CHUNG DUY NHẤT: dải đất gradient liên tục theo trục thế giới x (strip 24đv chồng nhau nên
    không còn vạch nối ô), vật mọc (cỏ/đá/cây chết/sậy) theo chỉ số ô tuyệt đối floor(x/460) — lia qua ranh ô liền mạch."""
    # nền đặc phủ kín tới đáy khung trước (hết vệt hở dưới dải đất), rồi blob gradient mềm bên trên
    _ccol = _ground_tint((x0 + x1) / 2, override)
    ctx.save()
    ctx.set_source_rgba(_ccol[0], _ccol[1], _ccol[2], 1.0)
    ctx.rectangle(x0 - 400, y - 9000, (x1 - x0) + 800, 13200)
    ctx.fill()
    ctx.restore()
    # dãy đồi hậu cảnh: hàm liên tục của x thế giới, mép dưới nằm ngoài đáy khung mọi mức zoom (không đường thẳng ngang)
    _wts = _axis_weights((x0 + x1) / 2, override)
    _hcol = K.mix("sage", "paper_sh", 0.22 + _wts[1] * 0.20)
    _hcol = K.mix(_hcol, "umber_dk", _wts[3] * 0.25)
    _hcol = K.mix(_hcol, "ink", 0.16)  # đồi đậm nét hơn: tách lớp với trời, cuốn mắt hơn
    _pts = []
    _x = x0 - 400
    while _x <= x1 + 400:
        _pts.append((_x, 1065.0 + 38.0 * math.sin(_x * 0.0009 + 1.3) + 20.0 * math.sin(_x * 0.0037)))
        _x += 120.0
    _pts.append((x1 + 400, y + 4200))
    _pts.append((x0 - 400, y + 4200))
    K.shape(ctx, _pts, _hcol, None, 0, seed=seed + 17, amp=5.0, smooth=True)
    x = x0
    k = 0
    while x < x1:
        col = _ground_tint(x + 120, override)
        jit = (K.h01(seed + 91, k) - 0.5) * 46.0
        K.blob(ctx, x + 120, y + 130 + jit, 210.0, col, seed=seed + 500 + k, sx=1.15, sy=0.62, alpha=0.55)
        x += 120.0
        k += 1
    # VÒNG TRÒN ĐẤT TRỐNG ở Base mới (tâm lửa 0,0): bên trong không cỏ, ngoài vòng cỏ/cây mọc dần
    ctx.save()
    K.blob(ctx, 0, y + 6, 1650.0, K.mix("paper_sh", "umber_lt", 0.42), seed=seed + 77, sx=1.0, sy=0.20, alpha=0.92)
    K.blob(ctx, 0, y - 2, 1220.0, K.mix("paper_lt", "umber_lt", 0.35), seed=seed + 78, sx=1.0, sy=0.16, alpha=0.55)
    ctx.restore()
    # vật mọc theo ô tuyệt đối (cùng một lưới cho mọi vùng); trong vòng tròn Base thì không mọc cỏ/cây
    cell = 460.0
    i0 = int(math.floor(x0 / cell)); i1 = int(math.ceil(x1 / cell))
    for i in range(i0, i1 + 1):
        cx = i * cell + cell / 2
        if override is None and abs(cx) < 1500:
            continue  # vòng đất trống quanh lửa: không cỏ/cây mọc trong trại
        g, sand, red, dark, rock, wet = _axis_weights(cx, override)
        h = K.h01(seed + 5, i)
        if g > 0.3 and h < g * 0.9:
            PV3.tall_grass(ctx, cx - 90 + h * 160, y + 6, h=0.9 + h * 0.3, seed=seed + abs(i % 991), t=t, n=8, alpha=0.95, tone=1, lean=0.12)
            if K.h01(seed + 41, i) > 0.55:
                PV3.tall_grass(ctx, cx + 60 - h * 90, y + 16, h=0.75, seed=seed + abs(i % 989), t=t, n=6, alpha=0.9, tone=1, lean=-0.1)
            if g > 0.7 and K.h01(seed + 43, i) > 0.6:
                _mushroom_small(ctx, cx + 120, y + 18, s=0.9 + h * 0.5, seed=seed + abs(i % 977), red=K.h01(seed + 47, i) > 0.5)
            if g > 0.6 and K.h01(seed + 71, i) > 0.72:
                PDW2.berry_bush(ctx, cx - 140, y - 24, s=1.05, berries=K.h01(seed + 73, i) > 0.4, seed=seed + abs(i % 967))
            if g > 0.55 and K.h01(seed + 79, i) > 0.62:
                for _fk in range(3):
                    K.blob(ctx, cx - 60 + _fk * 55, y - 8 + (_fk % 2) * 12, 7.0,
                           K.mix("fire_lt", "paper_lt", 0.4) if _fk % 2 else K.mix("red_dk", "paper_lt", 0.4),
                           seed=seed + abs(i % 961) + _fk, points=6, alpha=0.95)
        if dark > 0.5 and K.h01(seed + 53, i) > 0.30:
            _pine_stage(ctx, cx - 40, y - 120, int(K.h01(seed + 59, i) * 6) % 6, seed=seed + abs(i % 971), tone=0.45 + dark * 0.3, t=t)
            if dark > 0.75 and K.h01(seed + 61, i) > 0.5:
                _pine_stage(ctx, cx + 170, y - 105, int(K.h01(seed + 67, i) * 5) % 5, seed=seed + abs(i % 967), tone=0.55 + dark * 0.25, t=t)
        if dark > 0.6 and h > 0.55:
            PR.dead_tree(ctx, cx - 60, y - 95, s=2.2 + h * 0.8, seed=seed + abs(i % 983), tone=0.6)
        if rock > 0.5 and h > 0.5:
            PR.boulder(ctx, cx + 80, y - 18, 1.3 + h * 0.9, seed=seed + abs(i % 977))
        if wet > 0.5 and h < 0.4:
            PV3.tall_grass(ctx, cx - 40, y - 4, h=1.25, seed=seed + abs(i % 971), t=t, n=7, alpha=0.95, tone=0, lean=-0.1)
        if sand > 0.75 and h > 0.72:
            K.blob(ctx, cx + 60, y + 22, 26.0, K.mix("paper_lt", "umber_lt", 0.3), seed=seed + abs(i % 967), sx=1.4, sy=0.4, alpha=0.7)


def _road_world(ctx, x0, x1, y=1445.0, tint_mix=0.5):
    """CON ĐƯỜNG CHUNG: dải mòn đất liền theo lưới tuyệt đối + đá lẻ thưa (không hàng đá song song thẳng tắp gây vạch)."""
    ctx.save()
    x = float(math.floor(x0 / 95.0) * 95.0)
    k = int(math.floor(x0 / 95.0))
    while x < x1:
        col = K.mix(_ground_tint(x + 95), K.mix("paper_sh", "umber_lt", 0.45), tint_mix)
        jy = (K.h01(3101, k) - 0.5) * 34.0
        K.blob(ctx, x + 95, y + 10 + jy, 150.0, col, seed=3100 + abs(k % 997), sx=1.25, sy=0.30 + K.h01(3105, k) * 0.16, alpha=0.5)
        if K.h01(3110, k) > 0.72:
            yy = y - 30 + K.h01(3111, k) * 64.0
            w = 16.0 + K.h01(3102, k) * 14.0
            K.blob(ctx, x + 30 + K.h01(3103, k) * 50, yy, w,
                   K.mix("paper_sh", "ink_mist", 0.35), seed=3104 + abs(k % 989), sx=1.35, sy=0.45, alpha=0.85)
        x += 95.0
        k += 1
    ctx.restore()


def _pine_stage(ctx, x, y, stage, seed=3200, tone=0.5, t=0.0):
    """Thông Evergreen theo giai đoạn wiki: 0 mầm non, 1 thấp, 2 thường, 3 cao, 4 khổng lồ, 5 lumpy (u bướu)."""
    scales = [0.65, 1.15, 1.8, 2.5, 3.1, 1.9]  # sapling / small / medium / tall / old / lumpy (wiki: vòng đời 4 giai đoạn)
    P2.pine_tree(ctx, x, y, s=scales[stage], seed=seed, tone=tone + (0.3 if stage == 4 else 0.0), sway=0.2 * math.sin(t * 1.3 + seed))
    if stage == 4:  # Old/Aged: tán xám thưa, vài vệt gỗ mục
        for k in range(3):
            K.blob(ctx, x - 30 + k * 32, y - 150 - k * 42, 20.0, K.mix("paper_sh", "ink_mist", 0.4), seed=seed + 60 + k, points=8, amp=3.0, alpha=0.55)
    if stage == 5:
        for k in range(3):
            K.blob(ctx, x - 18 + k * 20, y - 90 - k * 55, 15.0, K.mix("umber_dk", "ink", 0.35), seed=seed + 30 + k, points=7, amp=2.0, alpha=0.9)


def _twiggy(ctx, x, y, s=1.0, seed=3300, t=0.0):
    """Twiggy Tree nguyên tác: thân xoắn trụi, cành khẳng khiu chỉ vài cụm lá thưa ở đầu cành."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    brown = K.mix("umber_dk", "ink", 0.35)
    K.brush(ctx, [(0, 0), (-8, -70), (4, -135)], 13.0, brown, seed=seed, amp=2.0, pass2=False)
    ends = []
    for ((bx, by), (tx, ty)) in (((-4, -80), (-52, -118)), ((0, -105), (44, -138)), ((3, -128), (-14, -168))):
        K.brush(ctx, [(bx, by), ((bx + tx) / 2 + 8, (by + ty) / 2), (tx, ty)], 6.0, brown, seed=seed + int(bx), amp=2.0, pass2=False)
        ends.append((tx, ty))
    for k, (ex, ey) in enumerate(ends):
        for j in range(3):
            K.blob(ctx, ex - 12 + j * 12, ey - 6 + (j % 2) * 10, 10.0, K.mix("sage", "ink_mist", 0.3), seed=seed + 40 + k * 3 + j, points=7, amp=2.4, alpha=0.92, sx=1.3, sy=0.6)
    ctx.restore()


def _birch(ctx, x, y, s=1.0, seed=3400, t=0.0):
    """Birchnut Tree: thân nhạt có vằn tối, tán tròn nhiều lớp xanh rậm, cành rủ."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    K.brush(ctx, [(0, 0), (3, -120)], 15.0, K.mix("paper_lt", "paper_sh", 0.4), seed=seed, amp=1.2, pass2=False)
    for k in range(4):
        K.brush(ctx, [(-6, -26 - k * 24), (8, -29 - k * 24)], 3.4, "ink", seed=seed + k, amp=0.7, alpha=0.75, pass2=False)
    for (cx0, cy0, r) in ((0, -165, 62), (-48, -140, 44), (50, -142, 46), (4, -205, 48)):
        K.blob(ctx, cx0, cy0, r, K.mix("sage", "ink_mist", 0.32), seed=seed + int(r), points=11, amp=5.0, alpha=0.96)
    for k in range(4):
        K.brush(ctx, [(-40 + k * 26, -150), (-34 + k * 26, -108)], 2.6, K.mix("sage_dk", "ink", 0.3), seed=seed + 20 + k, amp=2.0, alpha=0.7, pass2=False)
    ctx.restore()


def _mushtree(ctx, x, y, s=1.0, seed=3500, red=True):
    """Mushtree: thân nấm dày nhạt + mũ nấm vòm to đốm trắng."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    K.shape(ctx, [(-20, 0), (-14, -78), (14, -78), (20, 0)], K.mix("paper_lt", "paper_sh", 0.35), "ink", 2.6, seed=seed, amp=1.6, smooth=False)
    cap_col = K.mix("red_dk", "ink", 0.25) if red else K.mix("sage", "ink_mist", 0.35)
    K.shape(ctx, [(-62, -78), (-40, -118), (0, -132), (42, -116), (62, -78), (30, -66), (-30, -66)], cap_col, "ink", 2.8, seed=seed + 1, amp=2.0, smooth=True)
    for (sx, sy) in ((-34, -96), (6, -112), (34, -94), (-12, -84)):
        K.blob(ctx, sx, sy, 7.0, "paper_lt", seed=seed + 2 + int(sx), points=7, alpha=0.95)
    ctx.restore()


def _petrified(ctx, x, y, s=1.0, seed=3600):
    """Petrified Tree: cây hóa đá xám, cành góc cạnh."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    grey = K.mix("ink_mist", "paper_sh", 0.35)
    K.shape(ctx, [(-13, 0), (-6, -95), (7, -95), (13, 0)], grey, "ink", 2.6, seed=seed, amp=2.0, smooth=False)
    for (bx, by, tx, ty) in (((0, -60), (-44, -104)), ((2, -82), (38, -122)), ((4, -92), (-8, -138))):
        K.brush(ctx, [bx, ((bx[0] + tx[0]) / 2, (by[1] + ty[1]) / 2), tx], 7.0, grey, seed=seed + int(bx[0]), amp=1.5, pass2=False)
    ctx.restore()


def _reed_clump(ctx, x, y, s=1.0, seed=3700, t=0.0, plume=False):
    """Sậy đầm lầy: cụm thân cao mảnh + bắp nâu; plume=True thêm đầu bông mềm như giấy cói."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for k in range(6):
        lean = -14 + k * 6
        K.brush(ctx, [(k * 7 - 16, 0), (k * 7 - 16 + lean * 0.4 + 3.0 * math.sin(t * 2.0 + k), -95 - (k % 3) * 16)], 3.4,
                K.mix("sage_dk", "ink", 0.35), seed=seed + k, amp=1.6, pass2=False)
        if k % 2 == 0:
            K.blob(ctx, k * 7 - 16 + lean * 0.4, -104 - (k % 3) * 16, 6.5, K.mix("umber_dk", "ink", 0.3), seed=seed + 20 + k, sx=0.7, sy=1.6, alpha=0.95)
        if plume and k % 3 == 0:
            K.blob(ctx, k * 7 - 16 + lean * 0.4, -122 - (k % 3) * 16, 10.0, K.mix("paper_lt", "paper_sh", 0.3), seed=seed + 30 + k, sx=0.8, sy=1.5, alpha=0.8)
    ctx.restore()


def _mushroom_small(ctx, x, y, s=1.0, seed=3800, red=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    K.brush(ctx, [(0, 0), (1, -14)], 7.0, K.mix("paper_lt", "paper_sh", 0.3), seed=seed, amp=0.8, pass2=False)
    K.shape(ctx, [(-13, -13), (-6, -24), (7, -24), (13, -13)], K.mix("red_dk", "ink", 0.25) if red else K.mix("umber_lt", "ink", 0.3), "ink", 2.0, seed=seed + 1, amp=1.2, smooth=True)
    ctx.restore()


def _path(ctx, cx, seed=2000, tint=None):
    """Lối mòn chung toàn map: mọi lời gọi đều về cùng một lưới đá _road_world theo tọa độ tuyệt đối."""
    _road_world(ctx, cx - 2150, cx + 2150, y=1445.0)


def _hills(ctx, cx, y, tones, seed=2100):
    """Đồi hậu cảnh xếp lớp (A4/C1)."""
    for i, (dx, w, h, tone) in enumerate(tones):
        pts = [(cx + dx - w, y + 60), (cx + dx - w * 0.4, y - h), (cx + dx + w * 0.3, y - h * 0.72), (cx + dx + w, y + 60)]
        K.shape(ctx, pts, tone, None, 0, seed=seed + i * 7, amp=10.0, smooth=True)


def _pine_row(ctx, cx, y, n, seed=2200, tones=(0.5, 0.65, 0.8), spread=3400):
    """Hàng thông xếp lớp sâu dần (A2 rừng dày; các ô khác dùng 1-2 cây lẻ)."""
    for k in range(n):
        x = cx - spread / 2 + spread * (k / max(1, n - 1)) + ((k * 173) % 90 - 45)
        if abs(x - cx) < 550:
            continue  # chừa trống tâm ô (bãi lửa không mọc cây chắn ngay sau lưng)
        s = 1.5 + (k % 3) * 0.35
        P2.pine_tree(ctx, x, y, s=s, seed=seed + k * 13, tone=tones[k % len(tones)], sway=0.15 * math.sin(k))


def _cactus(ctx, x, y, s=1.0, seed=2300):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    green = K.mix("sage_dk", "ink", 0.25)
    K.brush(ctx, [(0, 0), (2, -110)], 26.0, green, seed=seed, amp=1.5, pass2=False)
    K.brush(ctx, [(0, 0), (2, -110)], 15.0, K.mix("sage", "ink_mist", 0.3), seed=seed + 1, amp=1.2, pass2=False)
    for sgn, yy in ((-1, -55), (1, -78)):
        K.brush(ctx, [(sgn * 8, yy), (sgn * 34, yy - 6), (sgn * 36, yy - 34)], 13.0, green, seed=seed + 2 + sgn, amp=1.5, pass2=False)
    ctx.restore()


def _gravestone(ctx, x, y, s=1.0, tilt=0.1, seed=2400):
    ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.scale(s, s)
    K.shape(ctx, [(-26, 0), (-26, -52), (0, -68), (26, -52), (26, 0)], K.mix("paper_sh", "ink_mist", 0.3), "ink", 2.6, seed=seed, amp=1.2, smooth=False)
    K.brush(ctx, [(-12, -30), (12, -30)], 3.0, "ink_fade", seed=seed + 1, amp=0.8, alpha=0.7, pass2=False)
    ctx.restore()


def _ruin_pillar(ctx, x, y, s=1.0, broken=0.4, seed=2500):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    h = 150.0 * (1.0 - broken * 0.55)
    K.shape(ctx, [(-30, 0), (-24, -h), (24, -h), (30, 0)], K.mix("paper_sh", "ink_mist", 0.35), "ink", 2.8, seed=seed, amp=1.5, smooth=False)
    K.shape(ctx, [(-24, -h), (24, -h), (16, -h - 22), (-10, -h - 14)], K.mix("paper_lt", "ink_mist", 0.3), "ink", 2.2, seed=seed + 1, amp=2.0, smooth=False)
    ctx.restore()


def _lane(ctx, cx, y, seed=2700, tint=None, half_w=2100):
    """Làn đường NGANG xuyên ô (đường lên C / xuống D xoay ngang như A/B):
    nền đường mòn + hàng đá lát 2 bên mép + bụi cỏ/thông đá bao 2 bên làn."""
    col = tint or K.mix("paper_sh", "umber_lt", 0.42)
    _x = cx - half_w
    _k = 0
    while _x < cx + half_w:
        K.blob(ctx, _x + 260, y + (K.h01(seed + 55, _k) - 0.5) * 34.0, 330.0, col, seed=seed + _k, sx=1.15, sy=0.20, alpha=0.55)
        K.blob(ctx, _x + 390, y + 14 + (K.h01(seed + 57, _k) - 0.5) * 28.0, 300.0, col, seed=seed + 100 + _k, sx=1.15, sy=0.18, alpha=0.40)
        _x += 260.0
        _k += 1
    for side, yy in ((-1, y - 34), (1, y + 40)):
        x = cx - half_w + 60
        k = 0
        while x < cx + half_w - 60:
            w = 20.0 + (k * 29) % 16
            K.blob(ctx, x, yy + (K.h01(seed + 77, k + (0 if side < 0 else 500)) - 0.5) * 22.0, w, K.mix("paper_sh", "ink_mist", 0.35), seed=seed + 10 + k + (0 if side < 0 else 60), sx=1.35, sy=0.45, alpha=0.9)
            x += w * 1.8 + 18
            k += 1


def _blend_edge(ctx, cx, side, tint, seed=2900, t=0.0):
    """Dải chuyển tiếp mềm ở mép ô: sắc đất của ô kề bên lấn dần vào + cỏ/đá lẫn nhau — lia qua ranh ô liền mạch, không vách."""
    edge_x = cx + side * 2050
    for k in range(4):
        a = 0.34 - k * 0.07
        K.blob(ctx, edge_x - side * k * 130, 1358, 300.0 - k * 40, tint, seed=seed + k, sx=1.2, sy=0.30, alpha=max(0.05, a))
    for i, dx in enumerate((-260, -80, 120)):
        if (i + (0 if side < 0 else 1)) % 2 == 0:
            PR.dry_grass(ctx, edge_x + dx, 1372, 2.7, seed=seed + 20 + i, t=t, sway_amp=0.7)
        else:
            PR.boulder(ctx, edge_x + dx, 1382, 1.15, seed=seed + 30 + i)


def draw_zone(S, ctx, t, zone, ground=True):
    """Vẽ cảnh riêng của ô `zone` trong không gian thế giới (gọi SAU lớp nền trời, trong lớp zoom của ô)."""
    cx = ZONE_CENTERS[zone]
    if zone[0] in "CD":
        ctx.save(); ctx.translate(0, 240)  # làn tiền cảnh phía dưới Base (đi xuống = gần hơn, lớn hơn)
    if ground:
        world_ground(ctx, t, cx - 2300, cx + 2300, override=(zone if zone[0] in "CD" else None), seed=3000 + abs(cx) % 997)
    _blend_edge(ctx, cx, -1, K.mix("sage_dk", "umber_dk", 0.45), seed=2900 + abs(cx) % 997, t=t)
    _blend_edge(ctx, cx, 1, K.mix("paper_sh", "umber_lt", 0.45), seed=2950 + abs(cx) % 997, t=t)
    if zone == "Base":
        _path(ctx, cx, seed=2000)
        # (Đã bỏ cột đá dọc lên/xuống đâm qua tâm lửa + hàng cỏ thẳng phía sau bếp — gây vạch dọc/ngang ngay trên bãi lửa.
        #  Đường lên C / xuống D là làn NGANG ở lớp sâu/gần, không dựng cột đá đứng ở tâm.)
        for i, gx in enumerate((-1400, 300, 1500)):
            PR.boulder(ctx, cx + gx, 1495, 1.35, seed=2780 + i)
            PV3.tall_grass(ctx, cx + gx + 90, 1510, h=1.1, seed=2785 + i, t=t, n=6, alpha=0.95, tone=1, lean=-0.1)
        _pine_row(ctx, cx, 1245, 7, seed=2200, spread=4200)
        _birch(ctx, cx - 1950, 1320, s=1.8, seed=2195, t=t)
        _twiggy(ctx, cx + 1980, 1325, s=1.6, seed=2196, t=t)
        for i, gx in enumerate((-1700, -1200, 1350, 1850)):
            PV3.tall_grass(ctx, gx, 1398, h=0.9, seed=2030 + i, t=t, n=6, alpha=0.95, tone=1, lean=-0.12 if i % 2 else 0.12)
    elif zone == "A1":
        _hills(ctx, cx, 1180, [(-1200, 1500, 130, K.mix("sage", "ink_mist", 0.4)), (900, 1700, 170, K.mix("sage_dk", "ink", 0.35))], seed=2100)
        _path(ctx, cx, seed=2050)
        for i, gx in enumerate((-1500, -700, 300, 1100, 1700)):
            PR.dry_grass(ctx, cx + gx, 1365, 3.1, seed=2060 + i, t=t, sway_amp=0.9)
            PV3.tall_grass(ctx, cx + gx + 80, 1372, h=1.0, seed=2070 + i, t=t, n=7, alpha=0.95, tone=1, lean=0.15)
        for i, gx in enumerate((-1100, 500, 1500)):
            PR.twig(ctx, cx + gx, 1380, 2.9, seed=2080 + i, t=t)
            PR.bush(ctx, cx + gx + 130, 1335, 3.2, seed=2085 + i, sway=0.4 * math.sin(t * 1.5 + i))
        PR.dead_tree(ctx, cx - 1750, 1300, s=2.6, seed=2090, tone=0.35)
        _birch(ctx, cx + 1250, 1310, s=1.7, seed=2091, t=t)
        _twiggy(ctx, cx - 500, 1320, s=1.5, seed=2092, t=t)
        PDW2.berry_bush(ctx, cx - 1050, 1352, s=1.3, berries=True, seed=2093)
        PDW2.berry_bush(ctx, cx + 1650, 1355, s=1.15, berries=False, seed=2094)
    elif zone == "A2":
        _pine_row(ctx, cx, 1180, 13, seed=2120, tones=(0.75, 0.9, 1.05), spread=4200)
        _pine_row(ctx, cx, 1265, 10, seed=2140, tones=(0.35, 0.5), spread=4000)
        _pine_row(ctx, cx, 1335, 6, seed=2155, tones=(0.2, 0.35), spread=3800)
        _twiggy(ctx, cx - 900, 1310, s=1.8, seed=2145, t=t)
        _birch(ctx, cx + 1500, 1315, s=1.6, seed=2146, t=t)
        _pine_stage(ctx, cx + 400, 1335, 0, seed=2147, tone=0.4, t=t)
        _pine_stage(ctx, cx - 1700, 1325, 5, seed=2148, tone=0.75, t=t)
        _path(ctx, cx, seed=2150)
        for i, gx in enumerate((-1400, -600, 700, 1500)):
            K.blob(ctx, cx + gx, 1372, 40.0, K.mix("umber", "ink", 0.3), seed=2160 + i, sx=1.2, sy=0.48, alpha=0.95)
            K.blob(ctx, cx + gx, 1362, 24.0, K.mix("paper_sh", "umber_lt", 0.3), seed=2165 + i, sx=1.2, sy=0.45, alpha=0.8)
        for i, gx in enumerate((-900, 200, 1200)):
            P2.pine_log(ctx, cx + gx, 1378, 1.1, ang=0.2 * i, seed=2170 + i)
    elif zone == "A3":
        _path(ctx, cx, seed=2190)
        P2.gold_boulder(ctx, cx - 900, 1310, s=2.8, seed=40)
        PR.boulder(ctx, cx - 350, 1325, s=3.4, seed=41)
        PR.boulder(ctx, cx + 550, 1335, s=2.6, seed=42)
        P2.gold_boulder(ctx, cx + 1350, 1320, s=2.2, seed=43, crack=0.4)
        for i, gx in enumerate((-1500, -100, 900, 1750)):
            PR.boulder(ctx, cx + gx, 1370, 1.2, seed=2195 + i)
            PR.flint(ctx, cx + gx + 60, 1385, 2.4, seed=2200 + i, t=t, spark=(i == 1))
        PR.dry_grass(ctx, cx + 1600, 1360, 2.6, seed=2205, t=t, sway_amp=0.7)
    elif zone == "A4":
        _hills(ctx, cx, 1160, [(-1400, 1800, 150, K.mix("sage", "ink_mist", 0.45)), (1100, 1900, 190, K.mix("sage_dk", "ink", 0.4))], seed=2210)
        _path(ctx, cx, seed=2220)
        for i, gx in enumerate((-1500, -1050, -600, -150, 300, 750, 1150, 1600)):
            PDL.beefalo(ctx, cx + gx, 1305, s=1.05 + (i % 3) * 0.12, t=t, facing=1 if i % 2 else -1, seed=180 + i * 7)
        for i, gx in enumerate((-900, 500, 1350)):
            PDL.beefalo(ctx, cx + gx, 1325, s=0.55, t=t, facing=-1, seed=300 + i * 11)  # bê con theo mẹ
        for i, gx in enumerate((-1700, -600, 500, 1600)):
            PV3.tall_grass(ctx, cx + gx, 1380, h=1.05, seed=2230 + i, t=t, n=8, alpha=0.95, tone=1, lean=0.1)
            K.blob(ctx, cx + gx + 90, 1388, 16.0, K.mix("umber_dk", "ink", 0.2), seed=2240 + i, sx=1.3, sy=0.5, alpha=0.8)
    elif zone == "B1":
        _path(ctx, cx, seed=2250)
        x = cx - 1500
        k = 0
        while x < cx + 1500:
            K.brush(ctx, [(x, 1300), (x + 3, 1238)], 7.0, K.mix("umber_dk", "ink", 0.3), seed=2260 + k, amp=0.8, pass2=False)
            if k % 2 == 0:
                K.brush(ctx, [(x, 1256), (x + 46, 1250)], 5.0, K.mix("umber", "ink", 0.3), seed=2310 + k, amp=0.8, pass2=False)
            x += 46; k += 1
        for i in range(5):
            P2.pine_log(ctx, cx + 1500 + (i % 2) * 60, 1372 - (i // 2) * 26, 1.1, ang=0.15 * i, seed=2320 + i)
        K.blob(ctx, cx - 1650, 1375, 30.0, K.mix("paper_sh", "ink_mist", 0.3), seed=2330, sx=1.3, sy=0.5, alpha=0.9)
    elif zone == "B2":
        _path(ctx, cx, seed=2350, tint=K.mix("red_dk", "paper_sh", 0.4))
        PR.dead_tree(ctx, cx - 1200, 1300, s=3.2, seed=2360, tone=0.8)
        PR.dead_tree(ctx, cx + 1400, 1310, s=2.4, seed=2361, tone=0.9)
        for i, gx in enumerate((-800, 100, 1000)):
            P2.pine_log(ctx, cx + gx, 1378, 1.15, ang=0.25 * i, seed=2370 + i)
            K.blob(ctx, cx + gx + 70, 1392, 17.0, "ink", seed=2380 + i, points=7, amp=1.6, alpha=0.9)
        for i, gx in enumerate((-1600, 400)):
            PR.dry_grass(ctx, cx + gx, 1362, 2.7, seed=2390 + i, t=t, sway_amp=0.9)
    elif zone == "B3":
        _path(ctx, cx, seed=2410)
        PR.dead_tree(ctx, cx - 1300, 1290, s=3.4, seed=2420, tone=0.5)
        PR.dead_tree(ctx, cx + 1500, 1300, s=2.8, seed=2421, tone=0.6)
        PDW2.spider_den(ctx, cx + 300, 1320, s=1.9, tier=2, seed=820)
        for (x0, y0, x1, y1) in ((cx - 1300, 1080, cx - 300, 1180), (cx - 300, 1180, cx + 700, 1060)):
            for k in range(3):
                f = 0.25 + k * 0.25
                K.brush(ctx, [(x0 + (x1 - x0) * f, y0 + 26), (x0 + (x1 - x0) * f, y1 - 6)], 2.2, "paper_lt", seed=2430 + int(x0) % 97 + k, amp=1.2, alpha=0.5, pass2=False)
            K.brush(ctx, [(x0, y0 + 18), ((x0 + x1) / 2, (y0 + y1) / 2 + 34), (x1, y1 + 18)], 2.6, "paper_lt", seed=2440 + int(x0) % 89, amp=2.0, alpha=0.55, pass2=False)
        for i, ex in enumerate((-500, 100, 800)):
            K.blob(ctx, cx + ex, 1352, 22.0, K.mix("paper_lt", "ink_mist", 0.25), seed=2450 + i, points=8, amp=2.0, alpha=0.9)
    elif zone == "B4":
        P2.pond_edge(ctx, cx, 1368, s=4.2, t=t, seed=90, ripple=0.7)
        _path(ctx, cx - 1400, seed=2470)
        for i, gx in enumerate((-1500, -900, 900, 1600)):
            PV3.tall_grass(ctx, cx + gx, 1345, h=1.5, seed=2480 + i, t=t, n=7, alpha=0.95, tone=0, lean=-0.12 if i % 2 else 0.12)
        PR.dead_tree(ctx, cx + 1700, 1300, s=3.0, seed=2490, tone=0.45)
        _reed_clump(ctx, cx - 1600, 1362, s=1.5, seed=2492, t=t, plume=True)
        _reed_clump(ctx, cx + 300, 1368, s=1.3, seed=2493, t=t)
        _reed_clump(ctx, cx + 1900, 1360, s=1.6, seed=2494, t=t, plume=True)
        for i, gx in enumerate((-700, 600)):
            K.blob(ctx, cx + gx, 1358, 13.0, K.mix("paper_lt", "sage", 0.4), seed=2495 + i, sx=1.5, sy=0.4, alpha=0.5)
    elif zone == "C1":
        _hills(ctx, cx, 1120, [(-1600, 2100, 190, K.mix("sage", "ink_mist", 0.5)), (1200, 2200, 230, K.mix("sage_dk", "ink", 0.45))], seed=2500)
        for i, gx in enumerate((-1500, -1000, -550, -100, 350, 800, 1250, 1650)):
            PDL.beefalo(ctx, cx + gx, 1245, s=0.8 + (i % 3) * 0.08, t=t, facing=1 if i % 2 else -1, seed=190 + i * 7)
        for i, gx in enumerate((-1600, 0, 1600)):
            K.blob(ctx, cx + gx, 1330, 60.0, K.mix("paper_sh", "ink_mist", 0.3), seed=2510 + i, sx=1.4, sy=0.4, alpha=0.8)
        _path(ctx, cx, seed=2520)
    elif zone == "C2":
        for i in range(3):
            K.blob(ctx, cx - 1400 + i * 1400, 1270, 1500.0, K.mix("paper_sh", "umber_lt", 0.45), seed=2530 + i, sx=1.35, sy=0.22, alpha=0.9)
        _path(ctx, cx, seed=2540, tint=K.mix("paper_sh", "umber_lt", 0.5))
        _cactus(ctx, cx - 1200, 1245, s=1.5, seed=2550)
        _cactus(ctx, cx + 900, 1320, s=1.1, seed=2551)
        _cactus(ctx, cx + 1700, 1245, s=1.8, seed=2552)
        _cactus(ctx, cx - 500, 1345, s=1.2, seed=2553)
        _cactus(ctx, cx + 1400, 1350, s=1.3, seed=2554)
        PR.boulder(ctx, cx + 200, 1335, s=2.2, seed=2553)
        K.blob(ctx, cx - 500, 1390, 120.0, K.mix("paper_lt", "ink_mist", 0.35), seed=2554, sx=1.5, sy=0.3, alpha=0.7)
    elif zone == "C3":
        for i, (dx, w, h) in enumerate(((-1500, 1300, 420), (0, 1600, 540), (1500, 1300, 380))):
            pts = [(cx + dx - w, 1220), (cx + dx - w * 0.25, 1220 - h), (cx + dx + w * 0.2, 1220 - h * 0.78), (cx + dx + w, 1220)]
            K.shape(ctx, pts, K.mix("ink_mist", "paper_sh", 0.35), "ink", 2.5, seed=2560 + i * 9, amp=14.0, smooth=False)
        _path(ctx, cx, seed=2570)
        PR.boulder(ctx, cx - 800, 1330, s=2.8, seed=2575)
        PR.boulder(ctx, cx + 1000, 1340, s=2.0, seed=2576)
        _pine_row(ctx, cx, 1260, 4, seed=2577, tones=(0.8, 0.95), spread=3400)
    elif zone == "C4":
        for i, (dx, w, h) in enumerate(((-1700, 1900, 560), (200, 2200, 700), (1800, 1800, 500))):
            pts = [(cx + dx - w, 1240), (cx + dx - w * 0.2, 1240 - h), (cx + dx + w * 0.25, 1240 - h * 0.8), (cx + dx + w, 1240)]
            K.shape(ctx, pts, K.mix("paper_sh", "ink_mist", 0.55), "ink", 2.2, seed=2580 + i * 9, amp=12.0, smooth=False)
            K.shape(ctx, [(cx + dx - w * 0.2, 1240 - h), (cx + dx + w * 0.25, 1240 - h * 0.8), (cx + dx + w * 0.05, 1240 - h * 0.62)],
                    "paper_lt", None, 0, seed=2585 + i, amp=8.0, smooth=False)
        for i, gx in enumerate((-1000, 300, 1500)):
            K.blob(ctx, cx + gx, 880, 260.0, K.mix("paper_lt", "ink_mist", 0.3), seed=2590 + i, sx=1.8, sy=0.5, alpha=0.65)
        _path(ctx, cx, seed=2595)
    elif zone == "D1":
        _path(ctx, cx, seed=2600)
        _ruin_pillar(ctx, cx - 1500, 1345, s=1.7, broken=0.35, seed=2610)
        _ruin_pillar(ctx, cx - 1050, 1358, s=1.25, broken=0.65, seed=2611)
        _ruin_pillar(ctx, cx + 1400, 1350, s=1.5, broken=0.5, seed=2612)
        K.blob(ctx, cx + 400, 1368, 220.0, K.mix("paper_sh", "ink_mist", 0.35), seed=2613, sx=1.5, sy=0.5, alpha=0.9)
        PR.dead_tree(ctx, cx + 1750, 1335, s=2.4, seed=2614, tone=0.4)
    elif zone == "D3":
        _path(ctx, cx, seed=2870, tint=K.mix("ink_mist", "paper_sh", 0.3))
        # di tích tầm đất thường như A/B: tường đá vỡ + cột ngã ven đường
        for i, (gx, gh) in enumerate(((-1500, 1.0), (-700, 0.7), (1100, 0.85))):
            _ruin_pillar(ctx, cx + gx, 1348, s=1.7 * gh, broken=0.3 + i * 0.15, seed=2880 + i)
        K.shape(ctx, [(cx - 1900, 1352), (cx - 1200, 1332), (cx - 500, 1350), (cx - 520, 1412), (cx - 1900, 1420)],
                K.mix("paper_sh", "ink_mist", 0.35), "ink", 2.6, seed=2890, amp=3.0, smooth=False)
        for i, gx in enumerate((-1700, -200, 1400)):
            PV3.tall_grass(ctx, cx + gx, 1378, h=1.15, seed=2895 + i, t=t, n=7, alpha=0.98, tone=1, lean=0.1)
    elif zone == "D4":
        _path(ctx, cx, seed=2910, tint=K.mix("ink_mist", "paper_sh", 0.3))
        # rừng tối tiền cảnh: thông khổng lồ 2 bên làn + sương thấp + bia mộ xa
        P2.pine_tree(ctx, cx - 1750, 1335, s=2.3, seed=2920, tone=1.1)
        P2.pine_tree(ctx, cx + 1750, 1335, s=2.4, seed=2921, tone=1.15)
        P2.pine_tree(ctx, cx - 950, 1345, s=1.9, seed=2922, tone=0.95)
        _gravestone(ctx, cx + 600, 1365, s=1.7, tilt=0.12, seed=2923)
        _gravestone(ctx, cx - 500, 1375, s=2.0, tilt=-0.09, seed=2924)
        for i, gx in enumerate((-1200, 0, 1200)):
            K.blob(ctx, cx + gx, 1660, 700.0, K.mix("paper_lt", "ink_mist", 0.4), seed=2930 + i, sx=1.6, sy=0.35, alpha=0.30)
    elif zone == "D2":
        _path(ctx, cx, seed=2620, tint=K.mix("ink_mist", "paper_sh", 0.3))
        _gravestone(ctx, cx - 1300, 1360, s=1.6, tilt=-0.14, seed=2630)
        _gravestone(ctx, cx - 700, 1372, s=1.35, tilt=0.09, seed=2631)
        _gravestone(ctx, cx + 200, 1362, s=1.8, tilt=-0.06, seed=2632)
        _gravestone(ctx, cx + 1100, 1375, s=1.25, tilt=0.16, seed=2633)
        PR.dead_tree(ctx, cx + 1650, 1340, s=2.7, seed=2634, tone=0.55)
        for i, gx in enumerate((-1700, 0, 1700)):
            K.blob(ctx, cx + gx, 1560, 700.0, K.mix("paper_lt", "ink_mist", 0.4), seed=2640 + i, sx=1.6, sy=0.35, alpha=0.30)
    if zone[0] in "CD":
        ctx.restore()

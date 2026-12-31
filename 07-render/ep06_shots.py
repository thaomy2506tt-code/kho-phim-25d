# -*- coding: utf-8 -*-
"""ep06_shots.py — Tập 06 Ngày 6 (PREVIEW bản đầu: Chó Săn đầu tiên & đuốc thiêu nồi).

Dùng lại helper chuẩn từ ep03_shots (Sổ Tập 2, vòng sáng nhả đồ, nền base đã dọn, lửa đêm rộng...).
Camera pan-follow theo khu A(nhà-máy) -> D(rừng) -> E(đầm/hang nhện) -> B(bếp).
"""
import math
import inkcore as K
import props as PR
import props_v3 as PV3
import props_ep02 as P2
import props_dst_lib as PDL
import props_dst_lib2 as PDL2
import props_dst_world2 as PDW2
import props_dst_bosses as PDB
import props_dst_gear as PDG
from voi import pose
import zones_scenery as ZS
from ep03_shots import (_pill, _pop, _day_bg, _voi, _book_mission_standard, _cleared_ground,
                        _eject_ring, _night_fire, _shadow_peek, _garland_head, _wet_shiver, _cover)

TAU = math.tau


def _follow_zoom(S, ctx, vx, scale, anchor_x=390.0, cy=1120):
    """Camera BÁM THEO nhân vật: dùng dx bù trừ của begin_zoom để khóa Vối tại anchor_x trên màn hình
    (begin_zoom thuần chỉ là điểm neo phóng — không có dx thì Vối vẫn chạy xuyên khung)."""
    dx = anchor_x - 540.0 - (vx - 540.0) * scale
    S.begin_zoom(ctx, scale, 540, cy, dx=dx)


def _torch_in_hand(S, ctx, anchors, t, ang=0.5):
    """Đuốc đang cháy trong tay Vối: cán gỗ + ngọn lửa + quầng sáng (đêm hang nhện)."""
    hx, hy = S._u_anchor(ctx, anchors, "hand_near")
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang)
    K.brush(ctx, [(0, 34), (0, -52)], 9.0, K.mix("umber_dk", "ink", 0.3), seed=1300, amp=0.7, pass2=False)
    K.blob(ctx, 0, -58, 17.0, K.mix("fire_dk", "ink", 0.25), seed=1301, points=8, amp=2.5, alpha=0.95)
    K.blob(ctx, 2 * math.sin(t * 9.0), -72, 12.0, "fire_lt", seed=1302, points=7, amp=2.0, alpha=0.95)
    ctx.restore()
    K.glow(ctx, hx + 20 * math.sin(ang), hy - 70, 60.0, "fire_lt", 0.30, additive=True)
    return hx, hy


def _wind_world(S, ctx, t, u, x0, x1, strength=0.7, seed=1700, env=None):
    """Gió thổi qua không gian rộng: vệt gió ngang cong lượn + lá khô bay cuốn theo luồng (trái->phải)."""
    if env is None:
        env = 1.0
    a = strength * env
    if a <= 0.03:
        return
    span = max(400.0, x1 - x0)
    for k in range(7):
        sp = 380.0 + (k % 3) * 130.0
        x = x0 + ((t * sp + k * span / 7.0) % span)
        y = 760.0 + (k * 173) % 520 + 26.0 * math.sin(t * 2.1 + k * 1.7)
        L = 110.0 + (k % 4) * 42.0
        sag = 16.0 * math.sin(t * 3.0 + k * 2.3)
        K.brush(ctx, [(x, y), (x + L * 0.5, y + sag), (x + L, y + sag * 0.4)], 3.2 - (k % 3) * 0.7,
                "paper_lt", seed=seed + k, amp=2.2, alpha=0.42 * a, pass2=False, taper_start=0.15, taper_end=0.75)
        K.brush(ctx, [(x, y), (x + L * 0.5, y + sag), (x + L, y + sag * 0.4)], 1.5,
                "ink_fade", seed=seed + 40 + k, amp=1.6, alpha=0.20 * a, pass2=False, taper_start=0.15, taper_end=0.75)
    for k in range(9):
        sp = 300.0 + (k % 4) * 90.0
        x = x0 + ((t * sp + k * span / 9.0) % span)
        y = 980.0 + (k * 131) % 380 + 46.0 * math.sin(t * 3.4 + k * 2.1)
        ang = t * (2.0 + (k % 3)) + k
        ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
        K.blob(ctx, 0, 0, 8.0, K.mix("sage", "umber_lt", 0.35), seed=seed + 80 + k, sx=1.5, sy=0.55, alpha=0.75 * a)
        ctx.restore()


def _path_stones(ctx, x0, x1, y=1445.0, seed=1400):
    """Đá lát đường theo LƯỚI TUYỆT ĐỐI floor(x/95) — mọi lời gọi ở mọi ô đều khớp pha, nối liền thành một con đường."""
    x = float(math.floor(x0 / 95.0) * 95.0)
    k = int(math.floor(x0 / 95.0))
    while x < x1:
        w = 20.0 + K.h01(seed + 2, k) * 14.0
        K.blob(ctx, x + 30 + K.h01(seed + 3, k) * 40, y + (k % 3) * 7 - 6, w, K.mix("paper_sh", "ink_mist", 0.35), seed=seed + abs(k % 997), sx=1.35, sy=0.42, alpha=0.85)
        x += 95.0
        k += 1


def _fence_run(ctx, x0, x1, y=1268.0, seed=1420):
    """Hàng rào gỗ thấp phía sau sân B1 (đánh dấu ranh giới ô sự kiện)."""
    x = x0
    k = 0
    while x < x1:
        K.brush(ctx, [(x, y + 34), (x + 3, y - 26)], 7.0, K.mix("umber_dk", "ink", 0.3), seed=seed + k, amp=0.8, pass2=False)
        if k % 2 == 0:
            K.brush(ctx, [(x, y - 8), (x + 44, y - 14)], 5.0, K.mix("umber", "ink", 0.3), seed=seed + 50 + k, amp=0.8, pass2=False)
        x += 44
        k += 1


def _zone_scenery_base(S, ctx, t):
    """Ô Base như ảnh game: ô cát dọn sạch nằm GIỮA nền cỏ xanh + thông già quanh rìa ô, lối mòn-sỏi nối 4 góc."""
    _path_stones(ctx, -1900, 2000, seed=1430)
    # thông già đứng ven rìa ô (trái/phải) — ranh giới ô Base với A/B kề bên
    P2.pine_tree(ctx, -2050, 1295, s=2.3, seed=1601, sway=0.3 * math.sin(t * 1.2))
    P2.pine_tree(ctx, 2150, 1290, s=2.4, seed=1602, sway=0.3 * math.sin(t * 1.4))
    P2.pine_tree(ctx, -2280, 1280, s=1.9, seed=1603, sway=0.25 * math.sin(t * 1.1))
    # cụm cỏ xanh cao ven ô (ngoài đất trại đã dọn)
    for i, gx in enumerate((-1750, -1550, 1700, 1920)):
        PV3.tall_grass(ctx, gx, 1395, h=0.95, seed=1610 + i, t=t, n=6, alpha=0.95, tone=1, lean=-0.15 if i % 2 else 0.15)
    PR.small_tuft(ctx, -1500, 1400, 3.0, seed=1440, sway=0.4)
    PR.small_tuft(ctx, 1650, 1402, 3.0, seed=1441, sway=0.4)
    PR.dry_grass(ctx, -1780, 1380, 2.7, seed=1442, t=t, sway_amp=0.6)
    PR.dry_grass(ctx, 1880, 1384, 2.7, seed=1443, t=t, sway_amp=0.6)


def _zone_scenery_a1a2(S, ctx, t):
    """A1 đồng cỏ cành khô -> A2 rừng thông: cỏ khô dày dần, cành khô rụng, gốc cây cũ đã đốn, thông già ven lối."""
    for i, gx in enumerate((-4200, -3600, -3000, -2400)):
        PR.dry_grass(ctx, gx, 1360, 3.0, seed=1450 + i, t=t, sway_amp=0.8)
    for i, gx in enumerate((-3900, -2700)):
        PR.twig(ctx, gx, 1372, 2.8, seed=1460 + i, t=t)
    # gốc cây đã đốn từ trước ở A2 (cạnh cây đang đốn)
    K.blob(ctx, -5350, 1358, 42.0, K.mix("umber", "ink", 0.3), seed=1470, sx=1.2, sy=0.5, alpha=0.95)
    K.blob(ctx, -5350, 1348, 26.0, K.mix("paper_sh", "umber_lt", 0.3), seed=1471, sx=1.2, sy=0.45, alpha=0.8)


def _zone_scenery_b1(S, ctx, t):
    """B1 sân sự kiện: hàng rào sau sân, đống gỗ chất ở góc B2 kề bên, đá lát lối vào từ Base."""
    _path_stones(ctx, 2200, 4200, seed=1480)
    _fence_run(ctx, 2350, 3300, seed=1490)
    for i in range(4):
        P2.pine_log(ctx, 3850 + (i % 2) * 55, 1362 - (i // 2) * 24, 1.05, ang=0.15 * i, seed=1500 + i)
    PR.small_tuft(ctx, 2280, 1380, 2.8, seed=1505, sway=0.4)
    PR.dry_grass(ctx, 4050, 1378, 2.7, seed=1506, t=t, sway_amp=0.6)


def _zone_scenery_b3(S, ctx, t):
    """B3 Tổ Nhện: tơ nhện giăng giữa các thông chết, túi trứng nhện, xương khô ven hang."""
    for (x0, y0, x1, y1) in ((7800, 1050, 8300, 1150), (8300, 1150, 8700, 1040), (7900, 1180, 8400, 1100)):
        for k in range(3):
            f = 0.25 + k * 0.25
            K.brush(ctx, [(x0 + (x1 - x0) * f, y0 + 26), (x0 + (x1 - x0) * f, y1 - 6)], 2.2, "paper_lt", seed=1510 + int(x0) % 97 + k, amp=1.2, alpha=0.5, pass2=False)
        K.brush(ctx, [(x0, y0 + 18), ((x0 + x1) / 2, (y0 + y1) / 2 + 34), (x1, y1 + 18)], 2.6, "paper_lt", seed=1520 + int(x0) % 89, amp=2.0, alpha=0.55, pass2=False)
    for i, ex in enumerate((8150, 8450, 8750)):
        K.blob(ctx, ex, 1352, 22.0, K.mix("paper_lt", "ink_mist", 0.25), seed=1530 + i, points=8, amp=2.0, alpha=0.9)
        K.blob(ctx, ex, 1346, 9.0, "ink_fade", seed=1533 + i, points=7, alpha=0.7)


def _route_trees(S, ctx, t, vx, seed=2900):
    """Cây ven đường đặt theo THẾ GIỚI liên tục quanh Vối (hàm băm theo ô 460 đơn vị — lia qua bao xa cũng liền mạch)."""
    step = 275.0
    i0 = int(math.floor((vx - 1400) / step))
    for i in range(i0, i0 + 12):
        gx = i * step + K.h01(seed, i) * 120.0
        if abs(gx) < 1650:
            continue  # chỉ chừa vòng đất trống quanh lửa; cây ven đường vẫn đứng nguyên khi Vối chạy ngang qua (đi trước mặt cây)
        sc = 1.25 + K.h01(seed + 7, i) * 0.7
        _hv = K.h01(seed + 17, i)
        if _hv > 0.82:
            ZS._twiggy(ctx, gx, 1315, s=sc * 0.95, seed=seed + abs(i % 997), t=t)
        elif _hv > 0.68:
            ZS._birch(ctx, gx, 1318, s=sc * 0.9, seed=seed + abs(i % 997), t=t)
        else:
            ZS._pine_stage(ctx, gx, 1290, int(K.h01(seed + 19, i) * 5) % 5, seed=seed + abs(i % 997), tone=0.65 + K.h01(seed + 13, i) * 0.3, t=t)
        if K.h01(seed + 21, i) > 0.45:
            PR.boulder(ctx, gx + 130, 1335, 1.1 + K.h01(seed + 31, i) * 0.7, seed=seed + abs(i % 991))


def _bg_parallax(S, ctx, t, u, vx, dusk=0.0, night=0.0, seed=700):
    """Nền MỘT HỆ DUY NHẤT: trời riêng (gradient + grade), đồi hậu cảnh là hàm thế giới liên tục theo x
    -> lia camera bao xa cũng liền mạch, không còn lớp đất WORLD thứ hai chồng lên gây vách nối."""
    # bầu trời gradient dọc (24 dải chồng sắc mịn) — sáng/chiều/tối chuyển màu rõ, có chiều sâu
    _top = K.mix((0.62, 0.76, 0.86), (0.98, 0.58, 0.30), min(1.0, dusk * 1.2))
    _top = K.mix(_top, (0.06, 0.08, 0.17), night)
    _hor = K.mix((0.97, 0.93, 0.84), (0.99, 0.66, 0.34), min(1.0, dusk * 1.2))
    _hor = K.mix(_hor, (0.15, 0.17, 0.27), night)
    ctx.save()
    for _i in range(24):
        _f = _i / 23.0
        _c = K.mix(_top, _hor, _f * _f * 0.7 + _f * 0.3)
        ctx.set_source_rgba(_c[0], _c[1], _c[2], 1.0)
        ctx.rectangle(0, _i * 80, 1080, 82)
        ctx.fill()
    ctx.restore()
    if dusk > 0.002:
        S.GRADE(ctx, "dusk", min(1.0, dusk * 1.25))
    if night > 0.002:
        S.GRADE(ctx, "night", min(1.0, night * 1.15))
    if night < 0.5:
        _sx, _sy = 830 - 60 * dusk, 400 + 60 * dusk
        for _r, _a in ((300.0, 0.10), (210.0, 0.16), (130.0, 0.22)):
            K.blob(ctx, _sx, _sy, _r, "fire_lt", seed=2955, points=18, amp=6.0, alpha=_a * (1.0 - dusk * 0.4))
        K.blob(ctx, _sx, _sy, 56.0, "paper_lt", seed=2960, points=14, amp=4.0, alpha=0.85)
        for _k in range(5):
            _cx = ((t * 9.0 + _k * 310.0) % 1400.0) - 160.0
            _cy = 230.0 + (_k * 47) % 150
            for _j in range(4):
                K.blob(ctx, _cx + _j * 52, _cy + (_j % 2) * 10, 46.0, "paper_lt", seed=2970 + _k * 4 + _j, sx=1.5, sy=0.55, alpha=0.50 - dusk * 0.25)
        S._birds(ctx, t, 420, 3, 0.32, 16)
    else:
        S._moon_stars(ctx, t, alpha=0.92 * night, cx=826.0, cy=298.0)
def _walk_locked(S, vx, dist, facing=-1, step=150.0, run=False, y=1290.0):
    """Đi/chạy KHÓA nhịp chân theo QUÃNG ĐƯỜNG đã đi (hết trượt chân kiểu bay):
    pha = quãng đường / độ dài bước; biên độ bước + độ nhấc chân tăng theo tốc độ chạy."""
    ph = abs(dist) / step * math.pi
    amp = 26.0 if run else 17.0
    return S.walk_pose(ph, x=vx, y=y, s=3.82, facing=facing, speed=1.0, stride=amp,
                       lift=9.0 if run else 6.0,
                       bob=(-4.6 if run else -3.2) * abs(math.sin(ph)), lean=0.28 if run else 0.16,
                       hand_near=(5.0 - 10.0 * math.sin(ph), -37.5 + 2.4 * abs(math.sin(ph))),
                       hand_far=(-4.0 + 10.0 * math.sin(ph), -37.5 + 2.4 * abs(math.sin(ph))))


def _logsuit_on(S, ctx, vx, vy, t, cracked=0.0):
    """Giáp Gỗ MẶC THAY áo: mẫu giáp thật (PDL.log_suit) phủ đúng thân Vối + bóng đổ vai + vết nứt khi cracked."""
    PDL.log_suit(ctx, vx + 5, vy - 112, s=1.45, seed=110)
    K.blob(ctx, vx - 42, vy - 205, 16.0, K.mix("umber_dk", "ink", 0.35), seed=1150, alpha=0.35)
    K.blob(ctx, vx + 50, vy - 202, 15.0, K.mix("umber_dk", "ink", 0.35), seed=1151, alpha=0.35)
    if cracked > 0.05:
        for k in range(2):
            K.brush(ctx, [(vx - 18 + k * 26, vy - 196), (vx - 6 + k * 26, vy - 132)], 4.0,
                    K.mix("ink", "umber_dk", 0.4), seed=1152 + k, amp=1.6, alpha=0.75 * cracked, pass2=False)


def dawn_book_warn(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    _bg_parallax(S, ctx, t, u, -1250.0, dusk=0.06)
    _follow_zoom(S, ctx, -1250.0, 0.74 + 0.02 * u, anchor_x=240.0, cy=1105)
    _cleared_ground(ctx, seed=1000)
    _zone_scenery_base(S, ctx, t)
    P2.science_machine(ctx, -1080, 1295, s=1.85, t=t, seed=50)
    PDL.fire_pit(ctx, 0, 1340, s=2.0, t=t, lit=True, fuel=0.25, seed=10)
    PDL.crock_pot(ctx, 1080, 1325, s=1.85, t=t, state="idle", seed=20)
    # Vối đứng TRÁI nhìn sổ bên phải (đúng bố cục Tập 2)
    vx = -1250.0
    wake = S.ease_io(S.seg(u, 0.15, 0.45))
    S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
    pp = pose(x=vx, y=1288.0, s=3.82, facing=1, crouch=5.5 - 4.6 * wake, lean=0.22 - 0.14 * wake,
              bob=0.4 * math.sin(t * 2.3), head_tilt=0.06, gaze=(0.78, -0.05),
              foot_near=(5.0, 0.0), foot_far=(-5.0, 0.0),
              hand_near=(10.0 + 5.0 * wake, -36.0 - 6.0 * wake), hand_far=(-3.0, -36.0),
              cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
    S.RIG.draw(ctx, pp, expr="tired" if wake < 0.6 else "tense")
    S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
    _book_mission_standard(S, ctx, t, lt, mission="Chế Giáp Gỗ · Giáo", ingredients="8 Gỗ · 2 Dây · Đá Lửa",
                           goal="Tiếng hú tối nay!", item_kind="logsuit", item_label="GIÁP GỖ", bx=-700.0, by=1000.0)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _wind_world(S, ctx, t, u, -2000, 2000, strength=0.45, seed=1700)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S02 — CHẶT GỖ: RÌU CŨ GÃY, GHÉP RÌU MỚI, ĐỐN 2 CÂY
def chop_logs(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    vx = S._lerp(-1800.0, -5380.0, S.ease_out(S.seg(u, 0.02, 0.34)))
    _bg_parallax(S, ctx, t, u, vx, dusk=0.08)
    _follow_zoom(S, ctx, vx, 1.02 + 0.02 * u, anchor_x=400.0, cy=1105)
    _zone_scenery_a1a2(S, ctx, t)
    _route_trees(S, ctx, t, vx)
    _path_stones(ctx, -5600, -1600, seed=1430)
    P2.pine_tree(ctx, -5600, 1290, s=2.3, seed=301, sway=0.3 * math.sin(t * 1.3))
    P2.pine_tree(ctx, -6100, 1285, s=2.5, seed=302, sway=0.25 * math.sin(t * 1.1))
    fall = S.seg(u, 0.62, 0.78)
    if fall > 0.02:
        for i in range(3):
            P2.pine_log(ctx, -5450 + i * 85, 1362, 1.1, ang=0.2 * i, seed=12 + i)
    broke = u >= 0.48
    chop = S.bump(u, 0.38, 0.48) + S.bump(u, 0.62, 0.70) + S.bump(u, 0.76, 0.84) + S.bump(u, 0.88, 0.96)
    if u < 0.36:
        wp = _walk_locked(S, vx, abs(vx + 1800.0), facing=-1, step=150.0, run=False, y=1290.0)
        S._backpack_back(ctx, vx, 1290.0, 3.82, facing=-1, s=1.84, seed=30, bob=0.0)
        S.RIG.draw(ctx, wp, expr="determined")
        S._backpack_strap(ctx, vx, 1290.0, 3.82, facing=-1, seed=33)
        _pop(ctx, vx, 1040, S.seg(u, 0.10, 0.30), "Ra rừng chặt gỗ đã!", seed=1204)
        S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
        S.vignette(ctx, 0.16)
        S.end_zoom(ctx)
        return
    S._backpack_back(ctx, vx, 1288.0, 3.82, facing=-1, s=1.84, seed=30, bob=0.0)
    pp = pose(x=vx, y=1288.0, s=3.82, facing=-1, crouch=3.0 + 3.0 * chop, lean=-0.08 - 0.28 * chop,
              bob=-1.8 * chop + 0.4 * math.sin(t * 2.4), head_tilt=-0.10 - 0.16 * chop, gaze=(-0.65, 0.28),
              foot_near=(6.0, 0.0), foot_far=(-6.0, 0.0),
              hand_near=(-15.0 - 7.0 * chop, -28.0 - 15.0 * chop), hand_far=(-9.0 - 6.0 * chop, -36.0 - 12.0 * chop),
              cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
    anchors = S.RIG.draw(ctx, pp, expr="shock" if 0.48 < u < 0.60 else "determined")
    S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=-1, seed=33)
    if not broke:
        S._tool_in_hand(ctx, anchors, kind="axe", ang=-(0.85 + 0.7 * chop), ts=2.3, seed=14, broken=False)
    elif u < 0.64:
        P2.axe(ctx, vx - 120, 1348, s=1.6, ang=-0.7, broken=True, seed=15)
        _pop(ctx, vx - 120, 1180, S.seg(u, 0.49, 0.64), "Rìu cũ gãy!", col="red", seed=1200)
    else:
        S._tool_in_hand(ctx, anchors, kind="axe", ang=-(0.85 + 0.7 * chop), ts=2.3, seed=16, broken=False)
    _pop(ctx, -5400, 1120, S.seg(u, 0.86, 0.99), "+8 Gỗ — đủ giáp!", seed=1201)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _wind_world(S, ctx, t, u, -5800, -1500, strength=0.95, seed=1750)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


def craft_spear(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    _bg_parallax(S, ctx, t, u, S._lerp(-150.0, -700.0, S.ease_out(S.seg(u, 0.0, 0.18))), dusk=0.12)
    _follow_zoom(S, ctx, S._lerp(-150.0, -700.0, S.ease_out(S.seg(u, 0.0, 0.18))), 1.03 + 0.02 * u, anchor_x=400.0, cy=1105)
    _cleared_ground(ctx, seed=1000)
    _zone_scenery_base(S, ctx, t)
    MX = -1080.0
    P2.science_machine(ctx, MX, 1295, s=1.85, t=t, seed=50)
    PDL.fire_pit(ctx, 0, 1340, s=2.0, t=t, lit=True, fuel=0.8, seed=10)
    PDL.crock_pot(ctx, 1080, 1325, s=1.85, t=t, state="idle", seed=20)
    gear_k = S.ease_io(S.seg(u, 0.15, 0.3)) * (1.0 - S.ease_io(S.seg(u, 0.8, 0.95)))
    if gear_k > 0.03:
        S._sparkle_twinkle(ctx, t, MX, 1130, 90, 3, 16, 66, alpha=0.7 * gear_k)
    # nguyên liệu trượt vào máy: 2 cành + dây thừng + đá lửa bay vào máng
    for i, (gx, gy) in enumerate(((-1520, 1362), (-1440, 1378), (-1560, 1338), (-1380, 1352))):
        fu = S.seg(u, 0.08 + i * 0.06, 0.22 + i * 0.06)
        if fu < 0.99:
            ix = S._lerp(gx, MX - 110, S.ease_out(fu)); iy = S._lerp(gy, 1240, S.ease_out(fu))
            PR.twig(ctx, ix, iy, 2.2, seed=1210 + i, t=t)
    if u >= 0.48:
        eu = S.seg(u, 0.48, 0.66)
        ex = S._lerp(MX - 120, MX + 130, S.ease_out(eu))
        PDG.spear(ctx, ex, 1210, s=1.7, ang=-0.9, seed=700)
        _eject_ring(S, ctx, ex, 1210, S.seg(u, 0.50, 0.72))
    vx = S._lerp(-150.0, -700.0, S.ease_out(S.seg(u, 0.0, 0.18)))
    if u < 0.18:
        wp = _walk_locked(S, vx, abs(vx + 150.0), facing=-1, step=130.0, run=False, y=1310.0)
        S._backpack_back(ctx, vx, 1310.0, 3.82, facing=-1, s=1.84, seed=30, bob=0.0)
        S.RIG.draw(ctx, wp, expr="determined")
        S._backpack_strap(ctx, vx, 1310.0, 3.82, facing=-1, seed=33)
        S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
        S.vignette(ctx, 0.16)
        S.end_zoom(ctx)
        return
    S._backpack_back(ctx, vx, 1310.0, 3.82, facing=-1, s=1.84, seed=30, bob=0.0)
    pp = pose(x=vx, y=1310.0, s=3.82, facing=-1, crouch=3.2, lean=-0.06, bob=0.4 * math.sin(t * 2.4),
              head_tilt=-0.05, gaze=(-0.7, 0.1), foot_near=(5.0, 0.0), foot_far=(-5.0, 0.0),
              hand_near=(-14.0, -42.0), hand_far=(-6.0, -38.0),
              cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
    anchors = S.RIG.draw(ctx, pp, expr="hopeful" if u < 0.48 else "excited")
    S._backpack_strap(ctx, vx, 1310.0, 3.82, facing=-1, seed=33)
    if u >= 0.66:
        PDG.spear(ctx, vx - 60, 1180, s=1.5, ang=0.85, seed=701)
    _pop(ctx, MX + 130, 1020, S.seg(u, 0.55, 0.8), "GIÁO GỖ!", col="red_dk", seed=1202)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S04 — CHẾ + MẶC GIÁP GỖ TẠI MÁY
def craft_logsuit(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    _bg_parallax(S, ctx, t, u, -700.0, dusk=0.18)
    _follow_zoom(S, ctx, -700.0, 0.74, anchor_x=540.0, cy=1105)
    _cleared_ground(ctx, seed=1000)
    _zone_scenery_base(S, ctx, t)
    MX = -1080.0
    P2.science_machine(ctx, MX, 1295, s=1.85, t=t, seed=50)
    PDL.fire_pit(ctx, 0, 1340, s=2.0, t=t, lit=True, fuel=0.8, seed=10)
    PDL.crock_pot(ctx, 1080, 1325, s=1.85, t=t, state="idle", seed=20)
    if u >= 0.45:
        eu = S.seg(u, 0.45, 0.62)
        ex = S._lerp(MX - 110, MX + 120, S.ease_out(eu))
        PDL.log_suit(ctx, ex, 1225, s=1.55, seed=110)
        _eject_ring(S, ctx, ex, 1225, S.seg(u, 0.48, 0.70))
    vx = -700.0
    S._backpack_back(ctx, vx, 1310.0, 3.82, facing=-1, s=1.84, seed=30, bob=0.0)
    arm = S.bump(u, 0.30, 0.45)
    pp = pose(x=vx, y=1310.0, s=3.82, facing=-1, crouch=3.0, lean=-0.04, bob=0.4 * math.sin(t * 2.4),
              head_tilt=-0.04, gaze=(-0.7, 0.1), foot_near=(5.0, 0.0), foot_far=(-5.0, 0.0),
              hand_near=(-13.0 - 6.0 * arm, -38.0 - 10.0 * arm), hand_far=(-6.0, -38.0),
              cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
    S.RIG.draw(ctx, pp, expr="hopeful" if u < 0.5 else "determined")
    if u >= 0.62:
        _logsuit_on(S, ctx, vx, 1310.0, t)
    S._backpack_strap(ctx, vx, 1310.0, 3.82, facing=-1, seed=33)
    _pop(ctx, MX + 120, 1020, S.seg(u, 0.55, 0.8), "GIÁP GỖ — mặc vào!", seed=1203)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S05 — CHÓ SĂN TẤN CÔNG (camera pan theo từ rừng)
def hound_attack(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    # HỆ Ô TILE (mỗi ô = 4 màn hình = 4320 đơn vị): Ô Base x[-2160,2160] — Lửa ở TÂM (0,1340), Máy ở góc 1 (-1080),
    # Bếp/Nồi ở góc 2 (+1080). Ô B1 x[2160,6480] — sân sự kiện đánh sói.
    # Vối chạy THẬT: góc Máy (-700) -> qua tâm Lửa (0) -> qua góc Bếp (1080) -> qua vạch ô (2160) -> sân B1 (2700).
    # Camera PAN liên tục theo Vối qua từng góc/ô (mỗi lúc thấy 1 sub-frame), phóng cận khi giao tranh trong B1.
    run_u = S.seg(u, 0.03, 0.34)
    close = S.ease_io(S.seg(u, 0.44, 0.56)) * (1.0 - S.ease_io(S.seg(u, 0.86, 0.97)))
    # CAMERA LUÔN ĐI THEO VỐI: tâm khung bám đúng vị trí Vối (+ chừa hướng nhìn về phía sói, đẩy nhẹ theo nhịp đâm)
    vx = S._lerp(-700.0, 2700.0, S.ease_out(run_u))
    thrust_pre = S.bump(u, 0.48, 0.62) + S.bump(u, 0.68, 0.80)
    _bg_parallax(S, ctx, t, u, vx, dusk=0.65, night=0.35 * S.ease_io(S.seg(u, 0.5, 0.9)))
    _follow_zoom(S, ctx, vx + 30 * thrust_pre, 0.92 + 0.23 * close, anchor_x=390.0, cy=1120)
    _cleared_ground(ctx, seed=1000)
    K.blob(ctx, 4320, 1368, 1050.0, K.mix("paper_sh", "umber_lt", 0.38), seed=1280, sx=1.0, sy=0.30, alpha=0.55)  # ô B1 mờ phía xa
    _zone_scenery_base(S, ctx, t)
    _zone_scenery_b1(S, ctx, t)
    _route_trees(S, ctx, t, vx)
    K.blob(ctx, 2700, 1368, 520.0, K.mix("paper_sh", "umber_lt", 0.38), seed=1282, sx=1.0, sy=0.30, alpha=0.95)   # sân đánh trong B1
    # Ô BASE đủ 4 góc khi camera ở đây: Máy góc1 | Lửa tâm | Nồi góc2
    P2.science_machine(ctx, -1080, 1295, s=1.85, t=t, seed=50)
    fuel = 0.85 - 0.2 * u
    PDL.fire_pit(ctx, 0, 1340, s=2.0, t=t, lit=True, fuel=fuel, seed=10)
    PDL.crock_pot(ctx, 1080, 1325, s=1.85, t=t, state="idle", seed=20)
    P2.pine_tree(ctx, 3600, 1285, s=2.0, seed=330, sway=0.3 * math.sin(t * 1.3))
    P2.pine_tree(ctx, 3950, 1295, s=1.8, seed=331, sway=0.25 * math.sin(t * 1.1))
    # 5 SÓI MỰC từ rừng B2 lao vào ô B1, dừng đối đầu ở x3250 (trong khung B1)
    lead_x = S._lerp(4200, 3250, S.ease_out(S.seg(u, 0.10, 0.40)))
    lead_dead = u >= 0.78
    if not lead_dead:
        lunge1 = 24.0 * S.bump(u, 0.44, 0.60) + 14.0 * S.bump(u, 0.66, 0.78)
        shake = 6.0 * math.sin(t * 26.0) * S.bump(u, 0.60, 0.78)
        PDL.hound(ctx, lead_x + shake, 1345, s=1.85, t=t, facing=-1, lunge=lunge1, seed=190)
    else:
        ctx.save(); ctx.translate(3255, 1368); ctx.rotate(1.25)
        PDL.hound(ctx, 0, 0, s=1.85, t=t, facing=-1, lunge=0, seed=190)
        ctx.restore()
        K.brush(ctx, [(3220, 1280), (3232, 1268)], 5.0, "ink", seed=1255, amp=0.5, pass2=False)
        K.brush(ctx, [(3232, 1280), (3220, 1268)], 5.0, "ink", seed=1256, amp=0.5, pass2=False)
        _pop(ctx, 3255, 1180, S.seg(u, 0.80, 0.95), "Sói gục!", col="red_dk", seed=1257)
    pack = [(3550, 1330, 0.30, 0.52), (3750, 1352, 0.42, 0.62), (3500, 1362, 0.55, 0.72), (3950, 1342, 0.62, 0.80)]
    for pi, (px0, py, t0, t1) in enumerate(pack):
        px = S._lerp(px0 + 220, px0, S.ease_out(S.seg(u, t0, t1)))
        flee = 280.0 * S.ease_io(S.seg(u, 0.86 + pi * 0.02, 1.0))
        lg = 16.0 * S.bump(u, t1, t1 + 0.12)
        PDL.hound(ctx, px + flee, py, s=1.6, t=t, facing=-1, lunge=lg, seed=191 + pi)
    # Vối: chạy thật Góc1 -> tâm -> Góc2 -> vạch ô -> B1 (0.03-0.34), rồi đứng ở sân B1 (x2700) chĩa giáo chặn sói
    thrust = thrust_pre
    recoil = S.bump(u, 0.50, 0.58) + S.bump(u, 0.70, 0.78)
    if u < 0.34:
        wp = _walk_locked(S, vx, vx + 700.0, facing=1, step=190.0, run=True, y=1290.0)
        S._backpack_back(ctx, vx, 1290.0, 3.82, facing=1, s=1.84, seed=30, bob=1.2 * math.sin(t * 9.0))
        S.RIG.draw(ctx, wp, expr="scared")
        _logsuit_on(S, ctx, vx, 1290.0, t, cracked=0.0)
        S._backpack_strap(ctx, vx, 1290.0, 3.82, facing=1, seed=33)
        PDG.spear(ctx, vx + 70, 1180, s=1.55, ang=1.0, seed=702)
        S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
        S.vignette(ctx, 0.20)
        S.end_zoom(ctx)
        return
    S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
    pp = pose(x=vx, y=1288.0, s=3.82, facing=1, crouch=3.4 + 1.6 * thrust - 0.8 * recoil, lean=0.10 + 0.24 * thrust - 0.12 * recoil,
              bob=-1.8 * thrust + 0.4 * math.sin(t * 2.4), head_tilt=0.06, gaze=(0.72, 0.18),
              foot_near=(7.0, 0.0), foot_far=(-7.0, 0.0),
              hand_near=(17.0 + 8.0 * thrust, -32.0 - 8.0 * thrust), hand_far=(11.0 + 7.0 * thrust, -40.0 - 6.0 * thrust),
              cloak=-0.4 * math.sin(t * 1.8), hair=-0.25 * math.sin(t * 2.0))
    anchors = S.RIG.draw(ctx, pp, expr="determined")
    _logsuit_on(S, ctx, vx, 1288.0, t, cracked=S.seg(u, 0.55, 0.9))
    S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
    hx, hy = S._u_anchor(ctx, anchors, "hand_near")
    PDG.spear(ctx, hx + 55 + 35 * thrust, hy - 6, s=1.65, ang=1.05 + 0.25 * thrust, seed=702)
    claw = S.bump(u, 0.50, 0.60) + S.bump(u, 0.71, 0.80)
    if claw > 0.05:
        for k in range(3):
            K.brush(ctx, [(vx + 20 + k * 14, 1080 + k * 26), (vx + 78 + k * 8, 1140 + k * 20)], 5.0, "paper_lt", seed=1260 + k, amp=1.5, alpha=claw, pass2=False)
        PV3.sfx_text(ctx, "CÀO!", vx + 90, 1030, size=50, color="fire_lt", outline="ink", rot=-0.08, alpha=claw, seed=1263)
    if u > 0.12:
        PV3.sfx_text(ctx, "HÚÜ!", 3400, 1000, size=52, color="paper_lt", outline="ink", rot=-0.05,
                     alpha=S.seg(u, 0.12, 0.28) * (1.0 - S.seg(u, 0.55, 0.8)), seed=1252)
    if u >= 0.88:
        gather = S.seg(u, 0.88, 1.0)
        K.blob(ctx, 3255, 1378, 20.0, K.mix("red_dk", "ink", 0.35), seed=1264, points=8, amp=2.0, alpha=gather)
        K.blob(ctx, 3232, 1368, 9.0, "paper_lt", seed=1265, points=6, alpha=gather)
        _pop(ctx, 3255, 1230, S.seg(u, 0.89, 1.0), "Thịt quái (độc!) + Răng", col="red", seed=1266)
    _pop(ctx, vx, 985, S.seg(u, 0.45, 0.65), "Máu tụt — giáp đỡ đòn!", col="red", seed=1253)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _wind_world(S, ctx, t, u, -600, 4000, strength=0.85, seed=1800, env=0.55 + 0.45 * S.seg(u, 0.08, 0.35))
    S.vignette(ctx, 0.20)
    S.end_zoom(ctx)


# ================================================================ S05b — VỀ LỬA HỒI SỨC (nối Sói -> Nhện đúng mạch Dewey)
def rest_heal(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    # Vối từ sân B1 đi bộ về bên Lửa Đá (tâm ô Base), ngồi xuống ăn quả mọng cầm hơi, nhìn Sổ: cần Hạch Nhện hồi máu
    vx = S._lerp(2700.0, -260.0, S.ease_io(S.seg(u, 0.02, 0.40)))
    _follow_zoom(S, ctx, vx, 0.95 + 0.08 * S.ease_io(S.seg(u, 0.4, 0.6)), anchor_x=400.0, cy=1120)
    _bg_parallax(S, ctx, t, u, vx, dusk=0.78, night=0.30 * S.ease_io(S.seg(u, 0.45, 0.85)))
    _cleared_ground(ctx, seed=1000)
    _zone_scenery_base(S, ctx, t)
    P2.science_machine(ctx, -1080, 1295, s=1.85, t=t, seed=50)
    PDL.fire_pit(ctx, 0, 1340, s=2.0, t=t, lit=True, fuel=0.65, seed=10)
    PDL.crock_pot(ctx, 1080, 1325, s=1.85, t=t, state="idle", seed=20)
    eat = S.bump(u, 0.48, 0.72)
    if u < 0.40:
        wp = _walk_locked(S, vx, 2700.0 - vx, facing=-1, step=170.0, run=False, y=1290.0)
        S._backpack_back(ctx, vx, 1290.0, 3.82, facing=-1, s=1.84, seed=30, bob=0.0)
        S.RIG.draw(ctx, wp, expr="tired")
        S._backpack_strap(ctx, vx, 1290.0, 3.82, facing=-1, seed=33)
        _logsuit_on(S, ctx, vx, 1290.0, t, cracked=0.7)
    else:
        S._backpack_back(ctx, vx, 1306.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
        pp = pose(x=vx, y=1306.0, s=3.82, facing=1, crouch=6.8, lean=0.14, bob=0.4 * math.sin(t * 2.2),
                  head_tilt=0.16, gaze=(0.45, 0.35), foot_near=(9.0, 0.0), foot_far=(-9.0, 0.0),
                  hand_near=(8.0 + 3.0 * math.sin(t * 8.0) * eat, -30.0 - 12.0 * eat),
                  hand_far=(2.0, -30.0), cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
        S.RIG.draw(ctx, pp, expr="tired")
        _logsuit_on(S, ctx, vx, 1306.0, t, cracked=0.7)
        S._backpack_strap(ctx, vx, 1306.0, 3.82, facing=1, seed=33)
        if eat > 0.15:
            K.blob(ctx, vx + 44, 1135 + 3 * math.sin(t * 8.0), 10.0, "red", seed=1350, alpha=eat)
        _pop(ctx, vx, 1020, S.seg(u, 0.50, 0.72), "Máu thấp... cần Hạch Nhện!", col="red", seed=1351)
    _book_mission_standard(S, ctx, t, lt, mission="Ra Hang Nhện", ingredients="Lấy Hạch Nhện", goal="Hồi máu!", item_kind="charcoal", item_label="HẠCH NHỆN", bx=0.0, by=920.0, flip_at=2.2)
    _night_fire(S, ctx, t, lt, dur, fx=0.0, fy=1336.0, amount=0.45 * S.ease_io(S.seg(u, 0.35, 0.58)))
    _shadow_peek(S, ctx, t, lt, dur, at=0.30)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.20)
    S.end_zoom(ctx)


# ================================================================ S06 — ĐÊM: RA HANG NHỆN (đuốc 75s)
def spider_raid(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    # Mạch: cầm đuốc đi tới hang -> DỰNG bãi lửa gỗ nhỏ ở bãi trống -> CẮT đuốc cắm đất làm đèn -> lao vào đánh nhện, né đòn
    pan = S.ease_io(S.seg(u, 0.05, 0.32))
    vx_pre = S._lerp(12190.0, 12640.0, S.ease_io(S.seg(u, 0.05, 0.32))) - 90.0 * S.bump(u, 0.50, 0.60) + 40.0 * (S.bump(u, 0.58, 0.70) + S.bump(u, 0.80, 0.90))
    _bg_parallax(S, ctx, t, u, vx_pre, night=0.85)
    _follow_zoom(S, ctx, vx_pre, 1.02 + 0.04 * S.seg(u, 0.55, 0.75), anchor_x=400.0, cy=1105)
    S._moon_stars(ctx, t, alpha=0.9, cx=826.0, cy=298.0)
    PDW2.spider_den(ctx, 12960, 1320, s=1.9, tier=2, seed=820)
    _zone_scenery_b3(S, ctx, t)
    ZS.world_ground(ctx, t, 7600, 9400, seed=3400)
    _route_trees(S, ctx, t, vx_pre)
    _path_stones(ctx, 7200, 9200, seed=1560)
    P2.pine_tree(ctx, 12600, 1280, s=1.9, seed=340, sway=0.2 * math.sin(t * 1.2))
    # bãi lửa gỗ nhỏ dựng ở bãi trống trước hang (có từ u~0.35, cháy suốt lúc đánh)
    if u >= 0.26:
        P2.pine_log(ctx, 12532, 1352, 0.95, ang=0.3, seed=61)
    if u >= 0.32:
        P2.pine_log(ctx, 12556, 1360, 0.9, ang=-0.35, seed=62)
        P2.pine_log(ctx, 12544, 1344, 0.85, ang=0.9, seed=63)
    if u >= 0.40:
        _campk = S.ease_out(S.seg(u, 0.40, 0.50))
        P2.campfire(ctx, 12540, 1348, s=1.7, t=t, lit=True, seed=61, size_mult=0.55 + 0.6 * _campk)
        _eject_ring(S, ctx, 12540, 1310, S.seg(u, 0.40, 0.54))
    # đuốc cắm đất cạnh bãi lửa sau khi cất (u>0.42): cán cắm nghiêng, lửa cháy làm mốc sáng
    if u >= 0.42:
        ctx.save(); ctx.translate(12495, 1330); ctx.rotate(0.35)
        K.brush(ctx, [(0, 30), (0, -46)], 8.0, K.mix("umber_dk", "ink", 0.3), seed=1305, amp=0.6, pass2=False)
        K.blob(ctx, 0, -54, 15.0, K.mix("fire_dk", "ink", 0.25), seed=1306, points=8, amp=2.5, alpha=0.95)
        K.blob(ctx, 2 * math.sin(t * 9.0), -68, 10.0, "fire_lt", seed=1307, points=7, amp=2.0, alpha=0.95)
        ctx.restore()
        K.glow(ctx, 12510, 1260, 85.0, "fire_lt", 0.26, additive=True)
        _pop(ctx, 700, 1130, S.seg(u, 0.42, 0.52), "Dựng lửa, cất đuốc!", seed=1310)
    # Vối: đi tới hang cầm đuốc (0-0.42) -> dựng lửa (0.35) -> lao vào đánh (0.42-0.75) -> né đòn + đâm (nhịp sau)
    thrust = S.bump(u, 0.58, 0.70) + S.bump(u, 0.80, 0.90)
    dodge = S.bump(u, 0.50, 0.60)
    if u < 0.42:
        vx = S._lerp(12190.0, 12640.0, S.ease_io(S.seg(u, 0.05, 0.32)))
        if u < 0.32:
            wp = _walk_locked(S, vx, vx - 7600.0, facing=1, step=110.0, run=False, y=1290.0)
            S._backpack_back(ctx, vx, 1290.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
            S.RIG.draw(ctx, wp, expr="tense")
            S._backpack_strap(ctx, vx, 1290.0, 3.82, facing=1, seed=33)
            K.glow(ctx, vx + 130, 1180, 110.0, "fire_lt", 0.22, additive=True)
        else:
            _voi(S, ctx, t, x=12640.0, expr="determined", crouch=3.6)
    else:
        vx = 12660.0 - 90.0 * dodge + 40.0 * thrust
        S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
        pp = pose(x=vx, y=1288.0, s=3.82, facing=1, crouch=3.4 + 1.4 * thrust - 1.2 * dodge, lean=0.10 + 0.22 * thrust - 0.30 * dodge,
                  bob=-1.6 * thrust + 0.4 * math.sin(t * 2.4), head_tilt=0.05, gaze=(0.72, 0.20),
                  foot_near=(7.0, 0.0), foot_far=(-7.0, 0.0),
                  hand_near=(15.0 + 8.0 * thrust, -32.0 - 8.0 * thrust), hand_far=(10.0 + 7.0 * thrust, -40.0 - 6.0 * thrust),
                  cloak=-0.4 * math.sin(t * 1.8), hair=-0.25 * math.sin(t * 2.0))
        anchors = S.RIG.draw(ctx, pp, expr="determined")
        _logsuit_on(S, ctx, vx, 1288.0, t, cracked=0.65)
        S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
        hx, hy = S._u_anchor(ctx, anchors, "hand_near")
        PDG.spear(ctx, hx + 55 + 35 * thrust, hy - 6, s=1.6, ang=1.05 + 0.25 * thrust, seed=703)
        if dodge > 0.3:
            _pop(ctx, vx, 1010, S.seg(u, 0.50, 0.62), "Né cú vồ!", seed=1311)
    # Nhện 1: lao vồ (0.48-0.6) -> bị né -> bị giáo đâm trúng (0.68) -> CHẾT: ngã vật, tan thành mực văng, biến mất + rớt hạch/tơ
    s1_dead = u >= 0.70
    if not s1_dead:
        s1x = S._lerp(12850, 12640, S.ease_io(S.seg(u, 0.42, 0.58))) + 30.0 * S.bump(u, 0.60, 0.70)
        PDB.spider_mob(ctx, s1x, 1348, s=1.55, t=t, seed=230)
    else:
        du = S.seg(u, 0.70, 0.82)
        if du < 0.99:
            ctx.save(); ctx.translate(12750, 1370); ctx.rotate(1.35 * du)
            PDB.spider_mob(ctx, 0, 0, s=1.55, t=t, seed=230)
            ctx.restore()
            for k in range(8):
                ang = k * 0.79 + du * 3.0
                K.blob(ctx, 12750 + 60 * du * math.cos(ang), 1320 + 50 * du * math.sin(ang) - 30 * du, 13.0 * (1.0 - du * 0.6), "ink", seed=1320 + k, alpha=0.8 * (1.0 - du))
        # rớt: Hạch Nhện đỏ + tơ trắng
        if du > 0.55:
            K.blob(ctx, 12750, 1372, 17.0, K.mix("red_dk", "ink", 0.2), seed=1330, points=8, amp=1.8, alpha=0.95)
            for k in range(3):
                K.brush(ctx, [(800 + k * 26, 1378), (812 + k * 26, 1392)], 3.5, "paper_lt", seed=1331 + k, amp=1.0, alpha=0.9, pass2=False)
            _pop(ctx, 12750, 1210, S.seg(u, 0.78, 0.95), "Hạch Nhện + Tơ!", seed=1334)
    # Nhện 2 chui ra nửa chừng rồi rụt về hang khi thấy đồng bọn chết
    s2x = S._lerp(12970, 12830, S.ease_io(S.seg(u, 0.60, 0.78))) + 160.0 * S.ease_io(S.seg(u, 0.84, 0.98))
    PDB.spider_mob(ctx, s2x, 1358, s=1.4, t=t, seed=231)
    _night_fire(S, ctx, t, lt, dur, fx=12540.0, fy=1340.0, amount=0.80)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _wind_world(S, ctx, t, u, 7200, 9200, strength=0.8, seed=1850)
    S.vignette(ctx, 0.24, col=(0.08, 0.07, 0.12))
    S.end_zoom(ctx)


# ================================================================ S07 — VỀ NHÀ: ĐUỐC BÉN NỒI
def torch_home(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    vx_pre = S._lerp(7000.0, 880.0, S.ease_io(S.seg(u, 0.02, 0.55)))
    _bg_parallax(S, ctx, t, u, vx_pre, night=0.85)
    _follow_zoom(S, ctx, vx_pre, 1.03, anchor_x=400.0, cy=1105)
    _cleared_ground(ctx, seed=1000)
    K.blob(ctx, 4500, 1362, 420.0, K.mix('red_dk', 'umber_dk', 0.45), seed=1540, sx=1.2, sy=0.30, alpha=0.8)
    for i in range(3):
        P2.pine_log(ctx, 5300 + i * 70, 1360 - (22 if i == 2 else 0), 1.05, ang=0.15 * i, seed=1545 + i)
    _path_stones(ctx, 1200, 8200, seed=1550)
    _route_trees(S, ctx, t, vx_pre)
    P2.science_machine(ctx, -1080, 1295, s=1.85, t=t, seed=50)
    burn = S.ease_io(S.seg(u, 0.58, 0.74))
    PDL.fire_pit(ctx, 0, 1340, s=2.0, t=t, lit=True, fuel=0.35, seed=10)
    PDL.crock_pot(ctx, 1080, 1325, s=1.85, t=t, state="burnt" if burn > 0.4 else "idle", seed=20)
    if 0.03 < burn <= 0.4:
        K.blob(ctx, 1080, 1285, 85.0, K.mix("ink", "umber_dk", 0.4), seed=1285, sx=1.1, sy=0.9, alpha=burn * 1.5)
    if burn > 0.03:
        K.glow(ctx, 1080, 1240, 260 * burn, "fire_lt", 0.4 * burn, additive=True)
        for k in range(2):
            uu = (t * 0.5 + k * 0.5) % 1.0
            PV3.smoke(ctx, 1080, 1180, u=uu, seed=1270 + k * 7, s=1.3, alpha=0.5 * burn, n=4)
        PV3.sfx_text(ctx, "BÙM!", 1080, 1050, size=64, color="fire_lt", outline="ink", rot=-0.06, alpha=burn, seed=1275)
    vx = S._lerp(7000.0, 880.0, S.ease_io(S.seg(u, 0.02, 0.55))) + 30.0 * S.bump(u, 0.75, 0.95)
    if u < 0.55:
        wp = _walk_locked(S, vx, 7000.0 - vx, facing=-1, step=260.0, run=True, y=1290.0)
        S._backpack_back(ctx, vx, 1290.0, 3.82, facing=-1, s=1.84, seed=30, bob=1.2 * math.sin(t * 9.0))
        S.RIG.draw(ctx, wp, expr="scared")
        _logsuit_on(S, ctx, vx, 1290.0, t, cracked=0.7)
        S._backpack_strap(ctx, vx, 1290.0, 3.82, facing=-1, seed=33)
        _pop(ctx, vx, 1020, S.seg(u, 0.10, 0.32), "Chạy về nhà đã!", col="red", seed=1277)
        _night_fire(S, ctx, t, lt, dur, fx=0.0, fy=1336.0, amount=0.84 * S.ease_io(S.seg(u, 0.15, 0.70)))
        S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
        S.vignette(ctx, 0.24, col=(0.08, 0.07, 0.12))
        S.end_zoom(ctx)
        return
    S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
    pp = pose(x=vx, y=1288.0, s=3.82, facing=1, crouch=3.4, lean=0.14, bob=0.5 * math.sin(t * 2.6),
              head_tilt=0.05, gaze=(0.72, 0.15), foot_near=(6.0, 0.0), foot_far=(-6.0, 0.0),
              hand_near=(14.0, -48.0), hand_far=(9.0, -38.0),
              cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
    anchors = S.RIG.draw(ctx, pp, expr="scared" if burn > 0.3 else "tired")
    _logsuit_on(S, ctx, vx, 1288.0, t, cracked=0.7)
    S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
    if u < 0.75:
        _torch_in_hand(S, ctx, anchors, t, ang=0.65)
    _pop(ctx, 1080, 980, S.seg(u, 0.55, 0.8), "Đuốc bén nồi rồi!", col="red", seed=1276)
    _night_fire(S, ctx, t, lt, dur, fx=0.0, fy=1336.0)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _wind_world(S, ctx, t, u, 0, 8500, strength=0.9, seed=1900, env=0.6 + 0.6 * S.seg(u, 0.5, 0.7))
    S.vignette(ctx, 0.24, col=(0.08, 0.07, 0.12))
    S.end_zoom(ctx)


# ================================================================ S08 — BÌNH MINH: NỒI CHÁY DỞ + CẢNH BÁO NGÀY 7
def dawn_aftermath(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    _bg_parallax(S, ctx, t, u, -350.0, dusk=0.06)
    _follow_zoom(S, ctx, -350.0, 1.03, anchor_x=400.0, cy=1105)
    _cleared_ground(ctx, seed=1000)
    _zone_scenery_base(S, ctx, t)
    P2.science_machine(ctx, -1080, 1295, s=1.85, t=t, seed=50)
    PDL.fire_pit(ctx, 0, 1340, s=2.0, t=t, lit=True, fuel=0.3, seed=10)
    PDL.crock_pot(ctx, 1080, 1325, s=1.85, t=t, state="burnt", seed=20)
    _voi(S, ctx, t, x=-350.0, expr="tired", crouch=4.2)
    _book_mission_standard(S, ctx, t, lt, mission="Ngày 7: Dựng lại nồi", ingredients="Đá Cắt · Than · Cành",
                           goal="Tránh Tê Giác Máy!", item_kind="crock", item_label="NỒI MỚI", flip_at=1.2, bx=-150.0, by=1000.0)
    _pop(ctx, 1080, 1150, S.seg(u, 0.15, 0.4), "Nồi cháy dở... mai+dựng lại!", seed=1280)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.14)
    S.end_zoom(ctx)


def cover_card_ep06(S, ctx, lt, dur, t):
    _cover(S, ctx, lt, dur, t, "NGÀY 6", "Chó Săn Đầu Tiên & Nồi Cháy")

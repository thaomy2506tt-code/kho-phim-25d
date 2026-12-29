# -*- coding: utf-8 -*-
"""ep02_v2_shots.py — 9 shot mới cho Tập 02 bản v2 (Phương án A, tròn 2 ngày Sáng-Trưa-Chiều-Chạng Vạng-Đêm).

Bám đúng ADN mỹ thuật gỗ khắc mực giấy da Tập 01–02 và tái sử dụng nguyên bản helper/rig từ scene_ep02.py.
Được import vào scene_ep02.py sau khi định nghĩa các helper/hằng dùng chung.
"""
import math
import inkcore as K
import props as PR
import props_v3 as PV3
import props_ep02 as P2
import props_dst_lib as PDL
import props_dst_world2 as PDW2
import voi as VOI
from voi import pose

TAU = math.tau


def _pill(ctx, x, y, txt, col="ink", bg="paper_lt", border="ink", alpha=1.0, size=24, seed=1):
    """Nhãn nhặt đồ / báo thiếu nhỏ gọn kiểu giấy da mực."""
    if alpha <= 0.02:
        return
    ctx.save()
    w = max(130.0, len(txt) * size * 0.62 + 34.0)
    h = size + 22.0
    pts = [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2),
           (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
    K.shape(ctx, pts, bg, border, 2.4, seed=seed, amp=0.8, fill_alpha=0.92 * alpha, line_alpha=alpha, smooth=False)
    K.draw_text(ctx, txt, x, y + 1.0, K.FONT_SANS, size, col, "cm", alpha=alpha)
    ctx.restore()


def _item_pop(ctx, x, y, u, txt, col="ink", bg="paper_lt", seed=10):
    """Nhãn nổi bay lên mờ dần khi nhặt / vứt đồ."""
    if not (0.0 <= u < 1.0):
        return
    a = min(1.0, u / 0.14) * (1.0 - max(0.0, (u - 0.62) / 0.38))
    _pill(ctx, x, y - u * 54.0, txt, col=col, bg=bg, alpha=a, size=23, seed=seed)


# ---------------------------------------------------------------- 1. S03: NHẶT SÁNG NGÀY 2 (2 Cành, 2 Đá Lửa, 4 Cỏ, 3 Dâu + Ăn 2 Dâu)
def gather_morning(S, ctx, lt, dur, t):
    u_shot = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.06 + 0.04 * S.ease_io(u_shot), 540, 1080)
    S._bg_day(ctx, (10 + 110 * u_shot, 24), t=t, dusk=0.05)
    S._sun(ctx, 820, 400, 390, 0.25)
    S._clouds(ctx, t, y0=250, alpha=0.28, seed=14, speed=6.5, n=4)
    S._birds(ctx, t, y=380, n=3, alpha=0.38, seed=2)
    S._far_pines(ctx, t, y=990, tone=0.45, seed=312)
    S._grass_back(ctx, t, 1326, 1, 88, 6, 0.90)

    # Tài nguyên nằm dọc lối mòn (tự tắt khi Vối nhặt tới!)
    items = [
        (0.10, 0.24, 320, 1324, "twig", "+2 Cành"),
        (0.24, 0.38, 465, 1332, "flint", "+2 Đá Lửa"),
        (0.38, 0.52, 610, 1326, "grass", "+4 Cỏ Khô"),
        (0.52, 0.66, 835, 1322, "berry", "+3 Quả Mọng"),
    ]
    for t0, t1, ix, iy, kind, _ in items:
        picked = u_shot >= (t0 + t1) * 0.5
        if kind == "twig":
            PR.twig(ctx, ix - 16, iy, 2.9, seed=21, t=t, picked=picked)
            PR.twig(ctx, ix + 18, iy + 6, 2.7, seed=26, t=t, picked=picked)
        elif kind == "flint":
            PR.flint(ctx, ix, iy, 3.1, seed=22, t=t, picked=picked, spark=not picked and u_shot > t0)
        elif kind == "grass":
            PR.dry_grass(ctx, ix, iy, 3.1, seed=23, t=t, picked=picked)
            PR.dry_grass(ctx, ix + 34, iy + 8, 2.7, seed=24, t=t, picked=picked)
        elif kind == "berry":
            PDW2.berry_bush(ctx, ix, iy + 8, s=1.45, berries=not picked, seed=25)

    # Vối chạy nhặt từng món rồi dừng lại ăn 2 quả mọng (0.68..1.0)
    if u_shot < 0.68:
        walk_u = u_shot / 0.68
        vx = S._lerp(190.0, 685.0, S.ease_io(walk_u))
        vy = 1286.0
        wp = S.walk_pose(t * 1.15, x=vx, y=vy, s=3.75, facing=1, stride=0.95)
        dip = max(S.bump(u_shot, t0 + 0.03, t1 - 0.02) for t0, t1, *_ in items)
        wp["crouch"] = wp.get("crouch", 0.0) + 12.0 * dip
        wp["lean"] = 0.05 + 0.14 * dip
        S.RIG.draw(ctx, wp, expr="hopeful" if dip > 0.2 else "worried")
    else:
        vx, vy = 685.0, 1286.0
        eat_k = S.bump(u_shot, 0.72, 0.92)
        chew = math.sin(t * 16.0) * 1.8 * eat_k
        pp = pose(x=vx, y=vy, s=3.78, facing=-1, crouch=2.0, lean=0.04,
                  bob=0.5 * math.sin(t * 2.5) + chew,
                  hand_near=(6.5 + 3.0 * eat_k, -46.0 - 12.0 * eat_k),
                  hand_far=(-3.5, -36.0), gaze=(0.45, 0.0))
        S.RIG.draw(ctx, pp, expr="happy" if u_shot > 0.80 else "excited")
        if eat_k > 0.15:
            K.blob(ctx, vx - 34, vy - 210 + chew * 3, 9.0, K.mix("red", "ink", 0.12), seed=91)
            K.blob(ctx, vx - 37, vy - 213 + chew * 3, 2.8, "paper_lt", seed=92)
            _item_pop(ctx, vx - 10, vy - 270, (u_shot - 0.72) / 0.26, "Đói: 24% => 34%", col="umber_dk", bg="paper_lt", seed=93)

    for idx, (t0, t1, ix, iy, _, lbl) in enumerate(items):
        mid = (t0 + t1) * 0.5
        if mid <= u_shot < mid + 0.22:
            _item_pop(ctx, ix, iy - 165, (u_shot - mid) / 0.22, lbl, col="ink", bg="paper_lt", seed=40 + idx)

    S._front_grass(ctx, t, 1506, 1.12, 89, 2, 8)
    S._fg_branch(ctx, t, -1, 560, 52, 0.72)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ---------------------------------------------------------------- 2. S05: CHẶT 2 CÂY THÔNG LỚN (durbar 100% => 62% => 25%)
def chop_two_trees(S, ctx, lt, dur, t):
    u_shot = S.clamp(lt / max(0.01, dur))
    sw_t = S.ease_io(S.seg(u_shot, 0.48, 0.54))
    cam_x = S._lerp(20.0, 210.0, sw_t)
    # 6 nhát chặt (3 nhát cây 1, 3 nhát cây 2)
    hits1 = [0.10, 0.22, 0.34]
    hits2 = [0.58, 0.70, 0.82]
    shake = 0.0
    for ht in hits1 + hits2:
        if 0.0 <= u_shot - ht < 0.045:
            shake = math.sin((u_shot - ht) * 280.0) * 10.0 * (1.0 - (u_shot - ht) / 0.045)
    S.begin_zoom(ctx, 1.14 + 0.03 * math.sin(u_shot * math.pi), 540 + shake, 1110)
    S._bg_day(ctx, (cam_x, 26), t=t, dusk=0.08)
    S._sun(ctx, 790, 410, 380, 0.24)
    S._clouds(ctx, t, y0=260, alpha=0.25, seed=18, speed=6.0, n=3)
    S._far_pines(ctx, t, y=995, tone=0.45, seed=322)
    S._grass_back(ctx, t, 1326, 1, 90, 6, 0.90)

    if u_shot < 0.51:
        fall = S.ease_in(S.seg(u_shot, 0.35, 0.44))
        sway = math.sin(t * 2.0) * 0.4 + (0.04 if shake != 0 else 0.0)
        if fall >= 0.85:
            P2.pine_tree(ctx, 680, 1298, s=2.75, seed=71, sway=sway, fallen=False, stump=True)
        else:
            ctx.save(); ctx.translate(680, 1298); ctx.rotate(fall * 1.42)
            P2.pine_tree(ctx, 0, 0, s=2.75, seed=71, sway=sway, fallen=False, stump=False)
            ctx.restore()
        if fall > 0.78:
            for ox, oy, a in ((740, 1320, 0.15), (795, 1334, -0.22), (842, 1318, 0.35)):
                P2.pine_log(ctx, ox, oy, s=1.35, ang=a, seed=int(ox))
            P2.pine_cone(ctx, 705, 1340, s=1.2, seed=75)
            _item_pop(ctx, 760, 1210, (u_shot - 0.39) / 0.12, "+3 Gỗ · +1 Hạt", bg="paper_lt", seed=76)
        vx, tx_h = 468.0, hits1
    else:
        fall = S.ease_in(S.seg(u_shot, 0.83, 0.92))
        sway = math.sin(t * 2.1 + 1.0) * 0.4 + (0.05 if shake != 0 else 0.0)
        if fall >= 0.85:
            P2.pine_tree(ctx, 680, 1298, s=2.82, seed=72, sway=sway, fallen=False, stump=True)
        else:
            ctx.save(); ctx.translate(680, 1298); ctx.rotate(fall * 1.42)
            P2.pine_tree(ctx, 0, 0, s=2.82, seed=72, sway=sway, fallen=False, stump=False)
            ctx.restore()
        if fall > 0.78:
            for ox, oy, a in ((738, 1322, -0.18), (792, 1336, 0.20), (844, 1316, -0.32)):
                P2.pine_log(ctx, ox, oy, s=1.35, ang=a, seed=int(ox) + 5)
            P2.pine_cone(ctx, 702, 1340, s=1.2, seed=79)
            _item_pop(ctx, 760, 1210, (u_shot - 0.87) / 0.13, "+3 Gỗ (Tổng 6)", bg="paper_lt", seed=80)
        vx, tx_h = 468.0, hits2

    # Vối vung rìu theo 3 nhịp anticipation -> strike -> recoil
    swing = 0.0
    for ht in tx_h:
        if ht - 0.045 <= u_shot < ht:
            swing = -0.85 * ((u_shot - (ht - 0.045)) / 0.045)
        elif ht <= u_shot < ht + 0.055:
            swing = 1.0 * (1.0 - (u_shot - ht) / 0.055 * 0.4)
    pp = pose(x=vx, y=1286.0, s=3.82, facing=1,
              lean=0.06 + 0.18 * swing, crouch=3.0 + max(0.0, swing) * 4.0,
              hand_near=(10.0 + 12.0 * swing, -46.0 + 10.0 * swing),
              hand_far=(-2.0, -34.0), gaze=(0.75, -0.10))
    expr = "determined" if u_shot < 0.65 else "worried"
    anc = S.RIG.draw(ctx, pp, expr=expr)
    S._tool_in_hand(ctx, anc, kind="axe", ang=-0.65 + 1.05 * swing, ts=1.75, broken=False, seed=31)
    if shake != 0:
        S._sparks(ctx, 640, 1210, 0.4, seed=int(t * 20), n=6, scale=1.15)
        K.draw_text_outline(ctx, "CỘP!", 632, 1085, K.FONT_BLACK, 44, "fire_lt", "ink", 5.0, "cm")

    S._front_grass(ctx, t, 1506, 1.12, 91, 2, 8)
    S.vignette(ctx, 0.18)
    S.end_zoom(ctx)


# ---------------------------------------------------------------- 3. S07: TRƯA NGÀY 2 — GOM CỎ/CÀNH & ĐẦY TÚI (vứt hạt thông!)
def gather_fullbag(S, ctx, lt, dur, t):
    u_shot = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.08 + 0.03 * u_shot, 540, 1080)
    S._bg_day(ctx, (180 - 110 * u_shot, 28), t=t, dusk=0.10)
    S._sun(ctx, 620, 320, 420, 0.28)
    S._clouds(ctx, t, y0=250, alpha=0.28, seed=24, speed=7.0, n=4)
    S._far_pines(ctx, t, y=995, tone=0.46, seed=334)
    S._grass_back(ctx, t, 1326, 1, 92, 6, 0.90)

    picks = [
        (0.08, 0.22, 740, 1326, "grass", "+5 Cỏ Khô"),
        (0.22, 0.36, 590, 1330, "twig", "+5 Cành Khô"),
        (0.36, 0.48, 440, 1332, "flint", "+1 Đá Lửa"),
        (0.48, 0.60, 210, 1322, "berry", "+2 Quả Mọng"),
    ]
    for t0, t1, ix, iy, kind, _ in picks:
        done = u_shot >= (t0 + t1) * 0.5
        if kind == "grass":
            PR.dry_grass(ctx, ix, iy, 3.2, seed=41, t=t, picked=done)
            PR.dry_grass(ctx, ix - 32, iy + 8, 2.8, seed=42, t=t, picked=done)
        elif kind == "twig":
            PR.twig(ctx, ix, iy, 3.1, seed=43, t=t, picked=done)
        elif kind == "flint":
            PR.flint(ctx, ix, iy, 3.0, seed=44, t=t, picked=done)
        elif kind == "berry":
            PDW2.berry_bush(ctx, ix, iy + 8, s=1.40, berries=not done, seed=45)

    # Vối chạy sang trái nhặt đồ rồi đứng khựng vì ĐẦY TÚI, thả 3 hạt thông xuống đất!
    if u_shot < 0.62:
        vx = S._lerp(820.0, 395.0, S.ease_io(u_shot / 0.62))
        dip = max(S.bump(u_shot, t0 + 0.02, t1 - 0.01) for t0, t1, *_ in picks)
        wp = S.walk_pose(t * 1.12, x=vx, y=1286.0, s=3.75, facing=-1, stride=0.9)
        wp["crouch"] = wp.get("crouch", 0.0) + 11.0 * dip
        S.RIG.draw(ctx, wp, expr="hopeful")
    else:
        vx, vy = 395.0, 1286.0
        drop_u = S.ease_out(S.seg(u_shot, 0.68, 0.88))
        pp = pose(x=vx, y=vy, s=3.78, facing=1, crouch=2.5 + 3.0 * drop_u, lean=0.06,
                  hand_near=(11.0, -34.0 + 12.0 * drop_u), hand_far=(-4.0, -40.0), gaze=(0.55, 0.25))
        S.RIG.draw(ctx, pp, expr="worried")
        # 3 hạt thông rơi từ tay xuống đất
        for k in range(3):
            px = vx + 54 + k * 28
            py = S._lerp(1165.0, 1330.0 + (k % 2) * 8, min(1.0, drop_u * (1.0 + k * 0.14)))
            P2.pine_cone(ctx, px, py, s=1.18, seed=85 + k)
        _pill(ctx, vx + 40, vy - 295 + math.sin(t * 14.0) * 3.0, "ĐẦY TÚI! (Bỏ 3 Hạt)",
              col="paper_lt", bg="red_dk", border="ink", alpha=1.0, size=24, seed=94)

    for idx, (t0, t1, ix, iy, _, lbl) in enumerate(picks):
        mid = (t0 + t1) * 0.5
        if mid <= u_shot < mid + 0.20:
            _item_pop(ctx, ix, iy - 165, (u_shot - mid) / 0.20, lbl, bg="paper_lt", seed=50 + idx)

    S._front_grass(ctx, t, 1506, 1.12, 93, 2, 8)
    S.vignette(ctx, 0.17)
    S.end_zoom(ctx)


# ---------------------------------------------------------------- 4. S12: NHỔ CỦ NHÂN SÂM #1 CHẾT KHÔ (Dusk 2)
def dead_mandrake(S, ctx, lt, dur, t):
    u_shot = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.18 + 0.04 * u_shot, 540, 1140)
    S._bg_meadow(ctx, t, dusk=0.52, night=0.14, seed=36)
    S._sun(ctx, 210, 620, 380, 0.28, col="fire")
    S._far_pines(ctx, t, y=1000, tone=0.54, seed=344)
    P2.campfire(ctx, 260, 1342, s=2.2, t=t, lit=True, seed=61)
    S._grass_back(ctx, t, 1330, 1, 94, 6, 0.90)

    pull = S.ease_out(S.seg(u_shot, 0.22, 0.72))
    mx, my = 620.0, S._lerp(1332.0, 1170.0, pull)
    if u_shot < 0.80:
        P2.mandrake(ctx, mx, my, s=2.2, t=0.0, pulled=pull > 0.25, seed=101)
    # Vối tiến lại nhổ củ sâm #1 chết khô im lìm
    vx = S._lerp(420.0, 520.0, S.ease_io(S.seg(u_shot, 0.0, 0.30)))
    pp = pose(x=vx, y=1286.0, s=3.84, facing=1,
              crouch=12.0 * S.bump(u_shot, 0.20, 0.52),
              lean=0.14 * S.bump(u_shot, 0.20, 0.52),
              hand_near=(14.0, -32.0 - 14.0 * pull), hand_far=(-3.0, -36.0), gaze=(0.65, 0.20))
    S.RIG.draw(ctx, pp, expr="surprised" if 0.35 < u_shot < 0.72 else "hopeful")
    if u_shot > 0.52:
        _item_pop(ctx, 620, 1065, (u_shot - 0.52) / 0.40, "+1 Nhân Sâm (ngủ im)", bg="paper_lt", seed=102)
    S._front_grass(ctx, t, 1506, 1.12, 95, 2, 8)
    S.vignette(ctx, 0.28)
    S.end_zoom(ctx)


# ---------------------------------------------------------------- 5. S15: SÁNG NGÀY 3 — CỦ SÂM CHUI ĐẤT NGỦ + ĂN QUẢ DÂU CUỐI
def mandrake_burrow(S, ctx, lt, dur, t):
    u_shot = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.14, 540, 1120)
    S._bg_day(ctx, (30, 26), t=t, dusk=0.0)
    S._sun(ctx, 840, 380, 420, 0.28)
    S._clouds(ctx, t, y0=250, alpha=0.30, seed=29, speed=7.0, n=4)
    S._far_pines(ctx, t, y=995, tone=0.44, seed=355)
    P2.campfire(ctx, 640, 1340, s=2.05, t=t, lit=False, seed=61)
    S._grass_back(ctx, t, 1326, 1, 96, 6, 0.90)

    # Củ sâm run lên rồi chui tọt xuống đất biến mất (0.12..0.48)
    burrow = S.ease_in(S.seg(u_shot, 0.14, 0.48))
    if burrow < 0.99:
        mx = 515.0 + math.sin(t * 26.0) * 4.0 * (1.0 - burrow)
        my = 1328.0 + 78.0 * burrow
        ctx.save()
        ctx.rectangle(420, 1180, 190, 156); ctx.clip()
        P2.mandrake(ctx, mx, my, s=2.05, t=t, pulled=True, seed=105)
        ctx.restore()
    # Đống đất nhỏ sau khi chui xuống
    if burrow > 0.2:
        K.blob(ctx, 515, 1334, 28 * min(1.0, burrow), "umber_dk", seed=106, sx=1.5, sy=0.42, alpha=0.85)
    if 0.36 <= u_shot < 0.68:
        _item_pop(ctx, 515, 1225, (u_shot - 0.36) / 0.32, "Sâm chui đất ngủ!", bg="paper_lt", seed=107)

    # Vối chớp mắt ngơ ngác rồi ăn nốt quả dâu cuối (0.64..0.95)
    eat_k = S.bump(u_shot, 0.66, 0.92)
    pp = pose(x=368.0, y=1286.0, s=3.80, facing=1, crouch=2.5,
              lean=0.03, head_tilt=0.08 * (1.0 - eat_k),
              hand_near=(10.0 - 3.0 * eat_k, -40.0 - 14.0 * eat_k),
              hand_far=(-3.0, -36.0), gaze=(0.65, 0.22 - 0.18 * eat_k))
    S.RIG.draw(ctx, pp, expr="surprised" if u_shot < 0.62 else "happy")
    if eat_k > 0.15:
        K.blob(ctx, 410, 1084, 8.5, K.mix("red", "ink", 0.12), seed=108)
    S._front_grass(ctx, t, 1506, 1.12, 97, 2, 8)
    S.vignette(ctx, 0.15)
    S.end_zoom(ctx)


# ---------------------------------------------------------------- 6. S17: DỰNG MÁY KHOA HỌC -> PHÁT HIỆN THIẾU 1 CÀNH (3/4 !)
def sci_unlock_shortage(S, ctx, lt, dur, t):
    u_shot = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.10 + 0.05 * S.ease_io(u_shot), 540, 1080)
    S._bg_day(ctx, (120, 26), t=t, dusk=0.0)
    S._sun(ctx, 820, 390, 400, 0.26)
    S._far_pines(ctx, t, y=995, tone=0.45, seed=366)
    S._grass_back(ctx, t, 1326, 1, 98, 6, 0.90)

    P2.campfire(ctx, 540, 1336, s=2.05, t=t, lit=False, seed=61)
    # Máy Khoa Học hiện ra mờ -> rõ (xem công thức Ba Lô Cỏ)
    P2.science_machine(ctx, 742, 1280, s=2.12, t=t, seed=50)
    pp = pose(x=378.0, y=1286.0, s=3.80, facing=1, crouch=2.5,
              lean=0.05, head_tilt=-0.05 if u_shot < 0.4 else 0.08,
              hand_near=(10.5, -42.0), hand_far=(-3.0, -35.0), gaze=(0.75, -0.35))
    S.RIG.draw(ctx, pp, expr="hopeful" if u_shot < 0.40 else "surprised")

    # Thẻ thông báo công thức & thiếu 1 Cành Khô!
    ca = S.ease_out(S.seg(u_shot, 0.14, 0.28))
    if ca > 0.02:
        pts = [(220, 500), (860, 500), (860, 770), (220, 770)]
        K.shape(ctx, pts, "paper_lt", "ink", 3.4, seed=511, amp=0.9, fill_alpha=0.96 * ca, smooth=False)
        K.draw_text(ctx, "BA LÔ CỎ (+8 Ô)", 540, 558, K.FONT_HAND, 42, "ink", "cm", alpha=ca)
        _pill(ctx, 390, 650, "Cỏ Khô: 6/4 OK", col="paper_lt", bg="sage_dk", alpha=ca, size=24, seed=512)
        miss_bg = "red_dk" if u_shot > 0.36 else "umber"
        _pill(ctx, 690, 650, "Cành Khô: 3/4 !", col="paper_lt", bg=miss_bg, alpha=ca, size=24, seed=513)
        if u_shot > 0.40:
            K.draw_text(ctx, "Thiếu đúng 1 Cành Khô — đi hái thêm!", 540, 725, K.FONT_SANS, 25, "red_dk", "cm", alpha=ca)

    S._front_grass(ctx, t, 1506, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ---------------------------------------------------------------- 7. S18: ĐI HÁI BỔ SUNG (+3 Cành, +2 Cỏ)
def gather_for_bag(S, ctx, lt, dur, t):
    u_shot = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.09, 540, 1080)
    S._bg_day(ctx, (60 - 80 * u_shot, 24), t=t, dusk=0.04)
    S._sun(ctx, 790, 390, 390, 0.25)
    S._far_pines(ctx, t, y=995, tone=0.45, seed=377)
    S._grass_back(ctx, t, 1326, 1, 100, 6, 0.90)

    nodes = [
        (0.14, 0.42, 680, 1328, "twig", "+3 Cành Khô"),
        (0.46, 0.72, 420, 1326, "grass", "+2 Cỏ Khô"),
    ]
    for t0, t1, ix, iy, kind, lbl in nodes:
        done = u_shot >= (t0 + t1) * 0.5
        if kind == "twig":
            PR.twig(ctx, ix - 22, iy, 3.0, seed=61, t=t, picked=done)
            PR.twig(ctx, ix + 24, iy + 6, 2.9, seed=62, t=t, picked=done)
        else:
            PR.dry_grass(ctx, ix - 16, iy, 3.1, seed=63, t=t, picked=done)
            PR.dry_grass(ctx, ix + 22, iy + 4, 2.9, seed=64, t=t, picked=done)
        mid = (t0 + t1) * 0.5
        if mid <= u_shot < mid + 0.28:
            _item_pop(ctx, ix, iy - 220, (u_shot - mid) / 0.28, lbl, bg="paper_lt", seed=65 + int(ix))

    vx = S._lerp(820.0, 350.0, S.ease_io(S.clamp(u_shot / 0.80)))
    dip = max(S.bump(u_shot, t0 + 0.04, t1 - 0.04) for t0, t1, *_ in nodes)
    wp = S.walk_pose(t * 1.18, x=vx, y=1286.0, s=3.75, facing=-1 if u_shot < 0.82 else 1, stride=0.95)
    wp["crouch"] = wp.get("crouch", 0.0) + 12.0 * dip
    S.RIG.draw(ctx, wp, expr="happy" if u_shot > 0.72 else "determined")
    if u_shot > 0.76:
        _pill(ctx, 540, 560, "Cỏ 8/4 OK · Cành 6/4 OK", col="paper_lt", bg="sage_dk", alpha=1.0, size=26, seed=67)
    S._front_grass(ctx, t, 1506, 1.12, 101, 2, 8)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ---------------------------------------------------------------- 8. S20: CHIỀU NGÀY 3 — ĐEO BA LÔ MỚI GOM ĐỒ DỰ TRỮ
def day3_afternoon(S, ctx, lt, dur, t):
    u_shot = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.06 + 0.03 * u_shot, 540, 1080)
    S._bg_day(ctx, (40 + 130 * u_shot, 26), t=t, dusk=0.14 + 0.10 * u_shot)
    S._sun(ctx, 260 + 40 * u_shot, 430 + 60 * u_shot, 410, 0.28, col="fire_lt")
    S._clouds(ctx, t, y0=250, alpha=0.26, seed=33, speed=6.5, n=4)
    S._birds(ctx, t, y=400, n=4, alpha=0.44, seed=6)
    S._far_pines(ctx, t, y=995, tone=0.48, seed=388)
    S._grass_back(ctx, t, 1326, 1, 102, 6, 0.90)

    # Cây thông chặt lấy +3 Gỗ + bụi cỏ/cành/dâu
    fall = S.ease_in(S.seg(u_shot, 0.22, 0.34))
    if fall >= 0.85:
        P2.pine_tree(ctx, 410, 1296, s=2.55, seed=82, sway=math.sin(t * 2.0) * 0.4, fallen=False, stump=True)
    else:
        ctx.save(); ctx.translate(410, 1296); ctx.rotate(fall * 1.42)
        P2.pine_tree(ctx, 0, 0, s=2.55, seed=82, sway=math.sin(t * 2.0) * 0.4, fallen=False, stump=False)
        ctx.restore()
    if fall > 0.72:
        P2.pine_log(ctx, 465, 1324, s=1.25, ang=0.18, seed=83)
    done_g = u_shot > 0.56
    done_b = u_shot > 0.76
    PR.dry_grass(ctx, 640, 1326, 3.1, seed=84, t=t, picked=done_g)
    PR.twig(ctx, 705, 1332, 3.0, seed=85, t=t, picked=done_g)
    PDW2.berry_bush(ctx, 825, 1324, s=1.45, berries=not done_b, seed=86)

    vx = S._lerp(290.0, 775.0, S.ease_io(S.clamp(u_shot / 0.82)))
    bob = 0.6 * math.sin(t * 2.8)
    wp = S.walk_pose(t * 1.12, x=vx, y=1286.0, s=3.75, facing=1, stride=0.92)
    # Ba lô cỏ luôn nằm SAU lưng Vối!
    S._backpack_back(ctx, vx, 1286.0, 3.75, facing=1, s=1.82, seed=30, bob=bob * 1.6)
    anc = S.RIG.draw(ctx, wp, expr="happy")
    S._backpack_strap(ctx, vx, 1286.0, 3.75, facing=1, seed=33)
    if u_shot < 0.42:
        S._tool_in_hand(ctx, anc, kind="axe", ang=-0.65 + 0.6 * math.sin(t * 10.0), ts=1.65, broken=False, seed=31)

    for t0, ix, iy, lbl in ((0.30, 440, 1090, "+3 Gỗ"), (0.56, 665, 1110, "+4 Cỏ · +3 Cành"), (0.76, 825, 1100, "+3 Quả Mọng")):
        if t0 <= u_shot < t0 + 0.24:
            _item_pop(ctx, ix, iy, (u_shot - t0) / 0.24, lbl, bg="paper_lt", seed=87 + int(ix))

    S._front_grass(ctx, t, 1506, 1.12, 103, 2, 8)
    S.vignette(ctx, 0.18)
    S.end_zoom(ctx)


# ---------------------------------------------------------------- 9. S21: CHẠNG VẠNG NGÀY 3 RÕ NÉT (về trại tiếp +2 Gỗ & ăn 2 Dâu!)
def day3_dusk(S, ctx, lt, dur, t):
    u_shot = S.clamp(lt / max(0.01, dur))
    dusk_k = S._lerp(0.28, 0.68, S.ease_io(u_shot))
    night_k = 0.44 * S.ease_in(S.seg(u_shot, 0.56, 1.0))
    S.begin_zoom(ctx, 1.10 + 0.04 * u_shot, 540, 1080)
    S._bg_day(ctx, (100, 26), t=t, dusk=dusk_k, night=night_k)
    # Mặt trời lặn thấp đỏ cam sau rặng thông!
    S._sun(ctx, 190, 560 + 210 * S.ease_io(u_shot), 460, 0.36 * (1.0 - 0.55 * night_k), col="fire")
    S._birds(ctx, t, y=460, n=5, alpha=0.50 * (1.0 - night_k), seed=9)
    S._far_pines(ctx, t, y=995, tone=0.52, seed=399)
    S._grass_back(ctx, t, 1326, 1, 104, 6, 0.90)

    MX, MY, MS = 750.0, 1277.0, 2.18
    FX, FY, FS = 548.0, 1334.0, 2.28
    fuel_up = S.ease_out(S.seg(u_shot, 0.42, 0.54))
    P2.science_machine(ctx, MX, MY, s=MS, t=t, seed=50)
    P2.campfire(ctx, FX, FY, s=FS, t=t, lit=True, seed=61, size_mult=0.80 + 0.42 * fuel_up)

    # Vối chạy về trại (0..0.38), bỏ 2 khúc gỗ vào lửa (0.38..0.58), ăn 2 dâu (0.64..0.90)
    if u_shot < 0.38:
        vx = S._lerp(180.0, 368.0, S.ease_io(u_shot / 0.38))
        wp = S.walk_pose(t * 1.15, x=vx, y=1286.0, s=3.78, facing=1, stride=0.92)
        S._backpack_back(ctx, vx, 1286.0, 3.78, facing=1, s=1.82, seed=30, bob=0.0)
        S.RIG.draw(ctx, wp, expr="determined")
        S._backpack_strap(ctx, vx, 1286.0, 3.78, facing=1, seed=33)
    else:
        vx = 368.0
        toss = S.bump(u_shot, 0.40, 0.54)
        eat = S.bump(u_shot, 0.66, 0.88)
        pp = pose(x=vx, y=1286.0, s=3.80, facing=1, crouch=2.5 + 3.0 * toss,
                  lean=0.05 + 0.12 * toss,
                  hand_near=(13.0 + 10.0 * toss - 4.0 * eat, -38.0 - 14.0 * eat),
                  hand_far=(-3.0, -36.0), gaze=(0.75, 0.05))
        S._backpack_back(ctx, vx, 1286.0, 3.80, facing=1, s=1.82, seed=30, bob=0.0)
        S.RIG.draw(ctx, pp, expr="happy" if u_shot > 0.52 else "hopeful")
        S._backpack_strap(ctx, vx, 1286.0, 3.80, facing=1, seed=33)
        if 0.42 <= u_shot < 0.66:
            _item_pop(ctx, FX, FY - 150, (u_shot - 0.42) / 0.24, "+2 Gỗ giữ lửa!", bg="fire_lt", seed=120)
        if 0.66 <= u_shot < 0.90:
            _item_pop(ctx, vx + 10, 960, (u_shot - 0.66) / 0.24, "Ăn 2 Quả Mọng", bg="paper_lt", seed=121)

    S._front_grass(ctx, t, 1506, 1.12, 105, 2, 8)
    S._fireflies(ctx, t, n=8, seed=122, y0=1020, y1=1480, alpha=0.55 * dusk_k)
    if night_k > 0.02:
        S.night_light(ctx, t, (FX, FY - 72.0), holes_r=780.0 - 400.0 * (night_k / 0.44),
                      amount=0.80 * (night_k / 0.44) * 0.68, depth=1500, warm=0.58, warm_r=420.0, dark=0.22,
                      extra_holes=[(MX, MY - 140.0, 240.0)], seed=817, core=0.10)
    S.vignette(ctx, 0.20 + 0.08 * night_k)
    S.end_zoom(ctx)

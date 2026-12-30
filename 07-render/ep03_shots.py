# -*- coding: utf-8 -*-
"""ep03_shots.py — các shot Tập 03 (Ngày 4-5: Nồi Nấu Ăn & Cái Bẫy Kẹo Đắng).

Mẫu (S, ctx, lt, dur, t) như ep02_v2_shots.py: S là module scene_ep03 (đã clone khung Ep02 v2).
Mỗi shot tự cân bằng begin_zoom/end_zoom đúng 1 lần; lớp đêm vẽ SAU nhân vật.
"""
import math
import inkcore as K
import props as PR
import props_v3 as PV3
import props_ep02 as P2
import props_dst_lib as PDL
import props_dst_lib2 as PDL2
import props_dst_world2 as PDW2
from voi import pose

TAU = math.tau


def _pill(ctx, x, y, txt, col="ink", bg="paper_lt", border="ink", alpha=1.0, size=24, seed=1):
    if alpha <= 0.02:
        return
    ctx.save()
    w = max(130.0, len(txt) * size * 0.62 + 34.0)
    h = size + 22.0
    pts = [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
    K.shape(ctx, pts, bg, border, 2.4, seed=seed, amp=0.8, fill_alpha=0.92 * alpha, line_alpha=alpha, smooth=False)
    K.draw_text(ctx, txt, x, y + 1.0, K.FONT_SANS, size, col, "cm", alpha=alpha)
    ctx.restore()


def _pop(ctx, x, y, u, txt, col="ink", bg="paper_lt", seed=10):
    if not (0.0 <= u < 1.0):
        return
    a = min(1.0, u / 0.14) * (1.0 - max(0.0, (u - 0.62) / 0.38))
    _pill(ctx, x, y - u * 54.0, txt, col=col, bg=bg, alpha=a, size=23, seed=seed)


def _day_bg(S, ctx, t, u, dusk=0.0, night=0.0, seed=700):
    S._bg_day(ctx, (150 + 40 * u, 70), t, dusk=dusk, night=night)
    if night < 0.5:
        S._sun(ctx, 830 - 60 * dusk, 400 + 60 * dusk, 400, 0.26 - 0.10 * dusk)
        S._clouds(ctx, t, 250, 0.24 - 0.08 * dusk, 14, 6.0, 4)
        S._birds(ctx, t, 420, 3, 0.32, 16)
    else:
        S._moon_stars(ctx, t, alpha=0.92 * night, cx=826.0, cy=298.0)
    S._far_pines(ctx, t, 1006, 0.55, specs=[(-14, 2.0, 201), (140, 1.6, 202), (322, 1.85, 203), (982, 1.85, 204), (1124, 2.05, 205)], seed=seed)
    S._grass_back(ctx, t, 1338, 1, 95, 8, 0.86)
    S._flowers(ctx, t, [(252, 1352, 1.25, "paper_lt", 206), (916, 1372, 1.35, "fire_lt", 207)], alpha=0.62)


def _voi(S, ctx, t, x=372.0, y=1288.0, expr="hopeful", crouch=2.6, gp=0.0, backpack=True, bob_a=0.5):
    bob = bob_a * math.sin(t * 2.4) - 1.4 * gp
    if backpack:
        S._backpack_back(ctx, x, y, 3.82, facing=1, s=1.84, seed=30, bob=bob * 1.9)
    pp = pose(x=x, y=y, s=3.82, facing=1, crouch=crouch, lean=0.03 - 0.05 * gp,
              bob=bob, head_tilt=-0.03 + 0.05 * gp,
              gaze=(0.55, 0.10 - 0.15 * gp), foot_near=(3.4, 0.0), foot_far=(-2.8, 0.0),
              hand_near=(10.0 + 4.0 * gp, -38.0 - 6.0 * gp), hand_far=(-3.0, -36.0),
              cloak=-0.4 * math.sin(t * 1.9), hair=-0.2 * math.sin(t * 2.1))
    anchors = S.RIG.draw(ctx, pp, expr=expr)
    if backpack:
        S._backpack_strap(ctx, x, y, 3.82, facing=1, seed=33)
    return anchors


def _book(S, ctx, t, lt, bx=590.0, by=760.0, title="NHIỆM VỤ", lines=(), color="red", flip_at=0.3, seed=650):
    ba = S.ease_out(S.seg(lt, flip_at, flip_at + 0.6))
    if ba <= 0.012:
        return
    bs, bang = 1.30, 0.012 * math.sin(t * 1.6)
    fl = S.seg(lt, flip_at, flip_at + 0.9)
    if fl >= 0.995:
        fl = 0.0
    K.glow(ctx, bx, by, 340.0, "red", 0.13 * ba, additive=True)
    PV3.open_book(ctx, bx, by, bs, ang=bang, alpha=ba, glow_a=0.40, flip=fl)

    def B(px, py):
        return PV3.book_xy(bx, by, bs, bang, (px, py))

    S._text_wipe(ctx, title, *B(-64, -58), K.FONT_GOTH, 30, color, S.seg(lt, flip_at + 0.3, flip_at + 0.7), "cm", alpha=ba, wght=800)
    for i, (txt, col, sz) in enumerate(lines):
        t0 = flip_at + 0.55 + i * 0.35
        p = B(-66, -14 + i * 34)
        S._text_wipe(ctx, txt, p[0], p[1], K.FONT_HAND2, sz, col, S.seg(lt, t0, t0 + 0.35), "cm", alpha=ba)


def _rain(S, ctx, t, n=26, alpha=0.5):
    for k in range(n):
        x = (k * 173 + int(t * 260) * 97) % 1120 - 20
        y = (k * 311 + int(t * 900) * 53) % 1500 + 80
        x += y * 0.06
        K.brush(ctx, [(x, y), (x - 8, y + 34)], 2.6, "paper_lt", seed=800 + k, amp=0.4, alpha=alpha * ((k % 5) / 5 * 0.6 + 0.4), pass2=False)


def _wet_shiver(S, ctx, t, vx, vy, strength=1.0):
    """Vối ướt mưa: run lập cập (vẽ thêm bóng mờ lệch nhịp) + giọt nước rỏ từ áo + vũng bắn quanh chân."""
    if strength <= 0.03:
        return
    # vệt ướt sẫm trên thân áo (mô phỏng vải thấm nước, bám quanh người)
    K.blob(ctx, vx + 6, vy - 150, 52.0 * strength, K.mix("umber_dk", "ink", 0.35), seed=975,
           sx=0.85, sy=1.25, alpha=0.28 * strength)
    # giọt rỏ từ vạt áo/tay áo
    for k in range(4):
        ph = (t * 1.7 + k * 0.31) % 1.0
        gx = vx - 26 + k * 18 + math.sin(t * 3 + k) * 3
        gy = vy - 120 + ph * 120
        K.blob(ctx, gx, gy, 4.5 * (1.0 - ph * 0.5), K.mix("paper_lt", "ink_mist", 0.4), seed=976 + k, alpha=0.75 * strength * (1.0 - ph))
    # sóng vũng nước quanh chân
    for k in range(2):
        uu = (t * 1.3 + k * 0.5) % 1.0
        S._soft_ring(ctx, vx, vy + 52, uu, r0=40.0, r1=150.0, alpha=0.55 * strength, col="paper_lt")


def _night_fire(S, ctx, t, lt, dur, fx=648.0, fy=1330.0, dawn=0.0, amount=0.84):
    S.night_light(ctx, t, (fx, fy - 70.0), holes_r=360.0, amount=amount * (1.0 - 0.40 * dawn), depth=1500,
                  warm=0.62, warm_r=410.0, dark=0.18, extra_holes=[(372.0, 1100.0, 180.0)], seed=910, core=0.10)
    K.glow(ctx, fx, fy - 56.0, 245.0 + 20.0 * math.sin(t * 9.0), "fire_lt", 0.22, additive=True)
    for k in range(2):
        uu = (t * 0.28 + k * 0.5) % 1.0
        PV3.smoke(ctx, fx + 4.0, fy - 95.0, u=uu, seed=920 + k * 7, s=1.1, alpha=0.30, n=4)
    S._motes(ctx, t, fx - 86, fx + 86, 960, 1280, 7, "fire_lt", 0.66, 95)
    if dawn > 0.01:
        S._sun(ctx, 860, 560 - 60 * dawn, 420, 0.10 * dawn)
    S._fireflies(ctx, t, n=10, seed=115, y0=1040, y1=1480, alpha=0.5 * (1.0 - dawn))


def _shadow_peek(S, ctx, t, lt, dur, at=0.45):
    u = lt / max(0.01, dur)
    pk = S.ease_io(S.seg(u, at, at + 0.08)) * (1.0 - S.ease_io(S.seg(u, at + 0.16, at + 0.25)))
    if pk <= 0.01:
        return
    sx0, sy0 = 1030.0 - 130.0 * pk, 1170.0
    for k in range(3):
        tipx = sx0 - (55 + k * 12) * pk
        tipy = sy0 - 34 + k * 30
        K.brush(ctx, [(sx0 + 40, sy0 + k * 18), ((sx0 + tipx) / 2, (sy0 + tipy) / 2 - 8), (tipx, tipy)],
                10.0 - k * 1.5, "ink", seed=950 + k, amp=1.5, alpha=0.55 * pk, pass2=False)
    if pk > 0.5:
        PV3.sfx_text(ctx, "XÈO!", 960.0, 1105.0, size=54, color="fire_lt", outline="ink", rot=-0.1, alpha=pk, seed=955)


# ================================================================ S01 — SÁNG NGÀY 4: TRẠI ĐÃ CÓ HÌNH HÀI
def day4_base_morning(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.05 - 0.04 * u, 540, 1100)
    _day_bg(S, ctx, t, u, dusk=0.05)
    P2.science_machine(ctx, 750.0, 1277.0, s=2.18, t=t, seed=50)
    P2.campfire(ctx, 548.0, 1334.0, s=2.30, t=t, lit=True, seed=61, size_mult=1.08)
    gp = S.ease_io(S.seg(u, 0.75, 0.95))
    _voi(S, ctx, t, expr="worried" if gp < 0.5 else "hopeful", gp=gp)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _pop(ctx, 590, 980, S.seg(u, 0.55, 0.85), "Đói: ~35% — phải dựng Nồi!", col="red_dk", seed=61)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S02 — SỔ TAY GIAO VIỆC
def book_mission_pot(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.03 + 0.03 * u, 540, 1108)
    _day_bg(S, ctx, t, u, dusk=0.08)
    P2.science_machine(ctx, 750.0, 1277.0, s=2.18, t=t, seed=50)
    P2.campfire(ctx, 548.0, 1334.0, s=2.30, t=t, lit=True, seed=61, size_mult=1.08)
    _voi(S, ctx, t, expr="tense", gp=S.ease_io(S.seg(u, 0.2, 0.5)))
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _book(S, ctx, t, lt, title="NHIỆM VỤ", lines=[
        ("Thu 6 Than", "ink", 30), ("Lửa Trại Đá + Nồi Nấu Ăn", "red_dk", 24)], flip_at=0.8)
    S.vignette(ctx, 0.18)
    S.end_zoom(ctx)


# ================================================================ S03 — ĐẬP HAI TẢNG ĐÁ (21 Đá)
def smash_two_boulders(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.02 + 0.03 * u, 560, 1110)
    _day_bg(S, ctx, t, u, dusk=0.04)
    # Hai tảng đá lớn cạnh trại: tảng 1 nứt dần rồi vỡ ở u~0.55, tảng 2 vỡ ở u~0.85.
    # Xác đá vỡ phải ở lại hiện trường thành KHỐI ĐÁ LỚN (không vụn thành sỏi biến mất).
    c1 = S.seg(u, 0.44, 0.55)
    c2 = S.seg(u, 0.76, 0.85)
    if c1 < 0.99:
        PR.boulder(ctx, 700, 1316, 3.7, seed=44 + int(20 * c1))
        if c1 > 0.03:
            S._debris(ctx, 700, 1300, S.seg(u, 0.40, 0.55), n=6, seed=501)
    else:
        # nửa tảng đá vỡ còn nguyên khối + mảnh vỡ lớn
        PR.boulder(ctx, 672, 1328, 2.6, seed=64)
        PR.boulder(ctx, 742, 1336, 2.0, seed=65)
        S._debris(ctx, 700, 1310, S.seg(u, 0.55, 0.70), n=7, seed=501)
    if c2 < 0.99:
        PR.boulder(ctx, 950, 1324, 3.3, seed=55 + int(20 * c2))
        if c2 > 0.03:
            S._debris(ctx, 950, 1310, S.seg(u, 0.72, 0.85), n=6, seed=520)
    else:
        PR.boulder(ctx, 930, 1334, 2.3, seed=75)
        PR.boulder(ctx, 992, 1342, 1.8, seed=76)
        S._debris(ctx, 950, 1320, S.seg(u, 0.85, 0.97), n=7, seed=520)
    swing = S.bump(u, 0.10, 0.40) + S.bump(u, 0.48, 0.72) + S.bump(u, 0.78, 0.95) * 0.6
    vx = 452.0 + 90.0 * S.ease_io(S.seg(u, 0.55, 0.65))
    anchors = _voi(S, ctx, t, x=vx, expr="determined" if swing < 0.4 else "tense", gp=swing)
    # CUỐC CHIM cầm chặt trong tay, quạt theo nhịp vung đập (thiếu cái này là lỗi giây 31)
    ang = 0.55 + 0.85 * swing + 0.08 * math.sin(t * 9.0)
    S._tool_in_hand(ctx, anchors, kind="pick", ang=ang, ts=2.3, seed=22)
    _pop(ctx, 700, 1120, S.seg(u, 0.55, 0.72), "+12 Đá!", seed=63)
    _pop(ctx, 950, 1130, S.seg(u, 0.85, 0.98), "+9 Đá = 21 Đá!", seed=64)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S04 — GHÉP ĐÁ CẮT (3 Đá -> 1)
def cut_stone_merge(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.08 - 0.03 * u, 540, 1120)
    _day_bg(S, ctx, t, u, dusk=0.06)
    # Đá Cắt là đồ nhánh Máy Khoa Học: PHẢI ghép tại cỗ máy (bánh răng quay + tia lửa), không ghép tay không.
    P2.science_machine(ctx, 760, 1280, s=2.05, t=t, seed=50)
    gear_k = S.ease_io(S.seg(u, 0.12, 0.30)) * (1.0 - S.ease_io(S.seg(u, 0.85, 0.98)))
    if gear_k > 0.03:
        S._sparkle_twinkle(ctx, t, 760, 1150, 90, 3, 16, 66, alpha=0.7 * gear_k)
        K.glow(ctx, 760, 1180, 150 * gear_k, "paper_lt", 0.18 * gear_k, additive=True)
    for i in range(3):
        done = S.seg(u, 0.18 + i * 0.24, 0.30 + i * 0.24)
        cx, cy = 430 + i * 130, 1330.0
        if done < 0.99:
            for j in range(3):
                PR.boulder(ctx, cx - 18 + j * 18, cy + 6, 0.95, seed=600 + i * 10 + j)
        if done > 0.02:
            a = S.ease_out(done)
            pts = [(cx - 26, cy - 20), (cx + 26, cy - 20), (cx + 26, cy + 16), (cx - 26, cy + 16)]
            K.shape(ctx, pts, K.mix("paper_sh", "ink_mist", 0.25), "ink", 3.0, seed=610 + i, amp=0.7,
                    fill_alpha=a, line_alpha=a, smooth=False)
            K.brush(ctx, [(cx - 18, cy - 12), (cx + 10, cy + 8)], 2.2, "paper_lt", seed=615 + i, amp=0.5,
                    alpha=a, pass2=False)
    _voi(S, ctx, t, x=330.0, expr="hopeful", gp=S.ease_io(S.seg(u, 0.15, 0.45)))
    _pop(ctx, 560, 1090, S.seg(u, 0.78, 0.98), "Máy Khoa Học: 3 Đá -> 1 Đá Cắt!", seed=66)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S05 — ĐỐT CÂY LẤY THAN (có kiểm soát)
def burn_charcoal(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.02 + 0.04 * u, 540, 1090)
    _day_bg(S, ctx, t, u, dusk=0.10)
    fire = S.ease_io(S.seg(u, 0.12, 0.25)) * (1.0 - S.ease_io(S.seg(u, 0.62, 0.78)))
    # hai cây thông: trái còn nguyên, phải cháy dở -> trụ đen
    P2.pine_tree(ctx, 250, 1290, s=2.2, seed=301, sway=0.4 * math.sin(t * 1.4))
    P2.pine_tree(ctx, 800, 1290, s=2.2, seed=302, sway=0.2 * math.sin(t * 1.2), tone=0.55 * fire)
    if fire > 0.03:
        K.glow(ctx, 800, 1150, 260 * fire, "fire_lt", 0.30 * fire, additive=True)
        for k in range(2):
            uu = (t * 0.5 + k * 0.5) % 1.0
            PV3.smoke(ctx, 800, 1080, u=uu, seed=700 + k * 7, s=1.5, alpha=0.45 * fire, n=5)
        PV3.sfx_text(ctx, "XÈO!", 800, 980, size=58, color="fire_lt", outline="ink", rot=-0.08, alpha=fire, seed=705)
    # than rơi + đống cát dập lửa hụt
    char_k = S.ease_io(S.seg(u, 0.55, 0.85))
    for i in range(6):
        if char_k > i / 6.0:
            K.blob(ctx, 740 + i * 26, 1362, 13.0, "ink", seed=720 + i, points=7, amp=1.2, alpha=0.95)
            K.blob(ctx, 736 + i * 26, 1358, 4.0, "paper_sh", seed=730 + i, alpha=0.5 * char_k)
    K.blob(ctx, 620, 1372, 44.0, K.mix("paper_sh", "umber_lt", 0.4), seed=740, sx=1.5, sy=0.45, alpha=0.8)
    _pop(ctx, 800, 1020, S.seg(u, 0.80, 0.98), "+6 Than!", seed=67)
    _voi(S, ctx, t, x=430.0, expr="scared" if fire > 0.5 else "worried", gp=S.ease_io(S.seg(u, 0.3, 0.6)))
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.18)
    S.end_zoom(ctx)


# ================================================================ S06 — DỰNG LỬA TRẠI ĐÁ
def fire_pit_build(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.04 - 0.02 * u, 540, 1105)
    _day_bg(S, ctx, t, u, dusk=0.14)
    lit = u >= 0.62
    PDL.fire_pit(ctx, 600, 1330, s=2.3, t=t, lit=lit, fuel=0.9, seed=10)
    _voi(S, ctx, t, x=360.0, expr="happy" if lit else "determined", gp=1.0 - S.ease_io(S.seg(u, 0.62, 0.8)))
    if u < 0.62:
        for i in range(5):
            on = u >= 0.08 + i * 0.10
            if on:
                PR.boulder(ctx, 520 + i * 40, 1358, 1.05, seed=810 + i)
    _pop(ctx, 600, 1060, S.seg(u, 0.62, 0.85), "LỬA TRẠI ĐÁ!", col="red_dk", seed=68)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S07 — DỰNG NỒI NẤU ĂN
def crock_pot_build(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.03 + 0.03 * u, 540, 1100)
    _day_bg(S, ctx, t, u, dusk=0.38)
    PDL.fire_pit(ctx, 600, 1340, s=2.3, t=t, lit=True, fuel=0.9, seed=10)
    P2.science_machine(ctx, 330, 1290, s=1.7, t=t, seed=50)  # Nồi thuộc nhánh Máy Khoa Học -> máy phải trong khung
    built = u >= 0.55
    if built:
        PDL.crock_pot(ctx, 600, 1310, s=2.1, t=t, state="idle", seed=20)
    _pop(ctx, 600, 1020, S.seg(u, 0.55, 0.80), "NỒI NẤU ĂN!", col="red_dk", seed=69)
    if u < 0.35:
        _pop(ctx, 430, 1120, S.seg(u, 0.08, 0.30), "Thiếu 1 Cành!", col="red", seed=70)
        PR.twig(ctx, 470, 1350, 2.6, seed=71, t=t)
    _voi(S, ctx, t, x=340.0, expr="excited" if built else "hopeful", gp=1.0 - S.ease_io(S.seg(u, 0.55, 0.75)))
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.18)
    S.end_zoom(ctx)


# ================================================================ S08 — NẤU ĐẦU TIÊN (THỊT VIÊN)
def first_stew_eat(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.02 + 0.03 * u, 540, 1105)
    _day_bg(S, ctx, t, u, dusk=0.55)
    PDL.fire_pit(ctx, 620, 1340, s=2.3, t=t, lit=True, fuel=0.95, seed=10)
    cooking = S.seg(u, 0.10, 0.45)
    done = u >= 0.50
    PDL.crock_pot(ctx, 620, 1310, s=2.1, t=t, state=("done" if done else ("cooking" if cooking > 0.05 else "idle")), seed=20)
    if done:
        PDL.dish_icon(ctx, 470, 1150 + 4 * math.sin(t * 3), s=1.5, dish="meatballs", seed=100)
        _pop(ctx, 470, 1020, S.seg(u, 0.50, 0.75), "Thịt Viên!", seed=72)
    _voi(S, ctx, t, x=360.0, expr="happy" if done else "hopeful", gp=S.bump(u, 0.55, 0.85))
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.18)
    S.end_zoom(ctx)


# ================================================================ S09 — CÁI BẪY KẸO ĐẮNG
def honey_taffy_trap(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.04 + 0.05 * u, 540, 1100)
    _day_bg(S, ctx, t, u, dusk=0.62, night=0.35 * S.ease_io(S.seg(u, 0.45, 0.9)))
    P2.pine_tree(ctx, 870, 1280, s=2.0, seed=330, sway=0.3 * math.sin(t * 1.3))
    if u < 0.35:
        PDL.beehive(ctx, 830, 1120, s=1.1, t=t, seed=80)
        for i in range(2):
            PV3.smoke(ctx, 300 + i * 500, 700, u=(t * 0.2 + i * 0.3) % 1.0, seed=760 + i, s=0.7, alpha=0.18, n=3)
    PDL.fire_pit(ctx, 600, 1340, s=2.3, t=t, lit=True, fuel=0.95, seed=10)
    burst = S.seg(u, 0.52, 0.60)
    PDL.crock_pot(ctx, 600, 1310, s=2.1, t=t, state="burnt" if u >= 0.55 else "cooking", seed=20)
    bite = S.bump(u, 0.68, 0.92)
    if u >= 0.55:
        PDL.dish_icon(ctx, 480, 1170, s=1.5, dish="taffy", seed=110)
        _pop(ctx, 480, 1030, S.seg(u, 0.55, 0.80), "KẸO CỨNG −3 Máu!", col="red", bg="paper_lt", seed=73)
    if burst > 0.02 and burst < 0.99:
        PV3.sfx_text(ctx, "BÙM!", 600, 1050, size=66, color="fire_lt", outline="ink", rot=-0.06, alpha=burst, seed=780)
    _voi(S, ctx, t, x=340.0, expr="shock" if bite > 0.2 else "excited", gp=bite)
    if bite > 0.25:
        S._sweat(ctx, 400.0, 1060.0, t, n=2, alpha=0.8 * bite, seed=790)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.22)
    S.end_zoom(ctx)


# ================================================================ S10 — ĐÊM 4 KÌ BÍ
def night4_mystery(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.03 + 0.02 * u, 540, 1105)
    dawn = S.ease_io(S.seg(u, 0.88, 1.0))
    _day_bg(S, ctx, t, u, night=0.84 * (1.0 - 0.45 * dawn))
    PDL.fire_pit(ctx, 648, 1336, s=2.3, t=t, lit=True, fuel=0.9, seed=10)
    PDL.crock_pot(ctx, 760, 1320, s=1.7, t=t, state="idle", seed=20)
    P2.science_machine(ctx, 880, 1285, s=1.8, t=t, seed=50)
    _voi(S, ctx, t, expr="tired", crouch=3.4, gp=S.ease_io(S.seg(u, 0.3, 0.7)))
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _night_fire(S, ctx, t, lt, dur, dawn=dawn)
    _shadow_peek(S, ctx, t, lt, dur, at=0.42)
    PV3.glow_eyes_cluster(ctx, t, k=0.35, n=8, seed=960, region=(80, 620, 360, 980), alpha=0.5)
    _pop(ctx, 300, 900, S.seg(u, 0.18, 0.34), "rắc... lá khô?", col="paper_lt", bg="ink", seed=74)
    S.vignette(ctx, 0.24, col=(0.08, 0.07, 0.12))
    S.end_zoom(ctx)


# ================================================================ S11 — BÌNH MINH MƯA + SỔ TAY
def dawn_rain_book(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.04 - 0.02 * u, 540, 1100)
    _day_bg(S, ctx, t, u, dusk=0.05)
    PDL.fire_pit(ctx, 648, 1336, s=2.3, t=t, lit=True, fuel=0.5, seed=10)
    _voi(S, ctx, t, expr="hopeful")
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _book(S, ctx, t, lt, title="NGÀY 5", lines=[("Chế Xẻng · Trồng cây", "ink", 26), ("Hái hoa", "ink", 28)], flip_at=0.9)
    _rain(S, ctx, t, n=22, alpha=0.45)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S12 — MƯA: CHẾ XẺNG
def rain_shovel_craft(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.03 + 0.03 * u, 540, 1105)
    _day_bg(S, ctx, t, u, dusk=0.06)
    P2.science_machine(ctx, 760, 1277, s=2.0, t=t, seed=50)
    # xẻng: cán gỗ + lưỡi sắt, xuất hiện ở tay máy lúc u~0.5
    if u >= 0.45:
        ctx.save(); ctx.translate(760, 1150); ctx.rotate(-0.5)
        K.shape(ctx, [(-8, -70), (8, -70), (8, 40), (-8, 40)], K.mix("umber", "ink", 0.2), "ink", 2.6, seed=850, amp=0.6)
        K.shape(ctx, [(-26, 40), (26, 40), (18, 92), (-18, 92)], K.mix("paper_sh", "ink_mist", 0.3), "ink", 2.8, seed=851, amp=0.7)
        ctx.restore()
        _pop(ctx, 760, 1010, S.seg(u, 0.45, 0.70), "XẺNG ĐẤT!", seed=75)
    shiver = 0.55 + 0.45 * math.sin(t * 24.0)
    _voi(S, ctx, t, x=350.0 + 2.2 * shiver, expr="worried", gp=S.ease_io(S.seg(u, 0.3, 0.6)) * 0.5 + 0.3 * shiver)
    _wet_shiver(S, ctx, t, 350.0, 1288.0, strength=0.85)
    _pop(ctx, 350, 1010, S.seg(u, 0.55, 0.85), "Ướt lạnh — run cả người!", col="ink_mist", seed=83)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _rain(S, ctx, t, n=34, alpha=0.65)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S13 — TRỒNG VƯỜN Ở TRẠI
def transplant_garden(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.05 - 0.03 * u, 540, 1100)
    _day_bg(S, ctx, t, u, dusk=0.08)
    # KHU VƯỜN RIÊNG (trái trại, xa Lửa Trại Đá ở x~660): luống đất + gốc cành + bụi quả — KHÔNG đặt sát lửa.
    PDL.farm_plot(ctx, 250, 1366, s=1.5, t=t, stage="sprout", seed=160)
    PDL.farm_plot(ctx, 470, 1372, s=1.5, t=t, stage="empty", seed=170)
    PR.twig(ctx, 250, 1295, 2.2, seed=860, t=t)
    if u >= 0.55:
        PDW2.berry_bush(ctx, 680, 1358, s=1.35, berries=True, seed=25)
        _pop(ctx, 470, 1130, S.seg(u, 0.55, 0.8), "Vườn riêng của trại!", seed=76)
    else:
        _pop(ctx, 470, 1130, S.seg(u, 0.15, 0.4), "Đào luống trồng cây...", seed=84)
    # Vối ướt lạnh run, nửa cuối shot ôm vai rút về phía nhà (bên phải) tìm hơi lửa
    shiver = 0.5 + 0.5 * math.sin(t * 26.0)
    vx = 380.0 + 130.0 * S.ease_io(S.seg(u, 0.62, 0.92))
    _voi(S, ctx, t, x=vx + 2.0 * shiver, expr="worried", gp=S.bump(u, 0.15, 0.55) * 0.5 + 0.35 * shiver)
    _wet_shiver(S, ctx, t, vx, 1288.0, strength=1.0)
    _pop(ctx, vx, 990, S.seg(u, 0.62, 0.9), "Lạnh quá... về lửa sưởi!", col="ink_mist", seed=85)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _rain(S, ctx, t, n=30, alpha=0.6)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S14 — HÁI HOA + VÒNG HOA
def flower_garland(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.08 - 0.04 * u, 540, 1120)
    _day_bg(S, ctx, t, u, dusk=0.10)
    pick_x = [300, 410, 520, 630, 740]
    # ---- Pha 1 (u<0.55): Vối đi từng bước, CÚI xuống hái từng cụm hoa (tay chạm đất rồi mới mất hoa)
    for i, fx in enumerate(pick_x):
        t_pick = 0.06 + i * 0.095
        if u < t_pick + 0.05:
            S._flowers(ctx, t, [(fx, 1362, 1.6, "fire_lt" if i % 2 else "paper_lt", 910 + i)], alpha=0.95)
            if t_pick - 0.04 < u < t_pick + 0.05:
                S._soft_ring(ctx, fx, 1362, S.seg(u, t_pick - 0.04, t_pick + 0.05), r0=14.0, r1=52.0, alpha=0.5, col="fire_lt")
    if u < 0.55:
        seg_i = min(4, int(u / 0.11)) if u > 0.02 else 0
        fx = pick_x[seg_i]
        local = (u - (0.06 + seg_i * 0.095)) / 0.095
        bend = S.bump(u, 0.06 + seg_i * 0.095 - 0.01, 0.06 + seg_i * 0.095 + 0.055)
        vx = fx - 62.0
        shiver = 0.5 + 0.5 * math.sin(t * 22.0)
        S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
        pp = pose(x=vx + 1.6 * shiver, y=1288.0, s=3.82, facing=1,
                  crouch=2.6 + 5.2 * bend, lean=0.05 + 0.38 * bend,
                  bob=0.4 * math.sin(t * 2.4),
                  head_tilt=0.05 + 0.30 * bend,
                  gaze=(0.5, 0.35 + 0.45 * bend), foot_near=(4.0, 0.0), foot_far=(-3.0, 0.0),
                  hand_near=(10.0 + 14.0 * bend, -36.0 + 20.0 * bend),
                  hand_far=(-3.0, -36.0 - 6.0 * bend),
                  cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
        S.RIG.draw(ctx, pp, expr="hopeful")
        S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
        _wet_shiver(S, ctx, t, vx, 1288.0, strength=0.55)
        _pop(ctx, fx, 1240, S.seg(u, 0.06 + seg_i * 0.095, 0.06 + seg_i * 0.095 + 0.09), "+ Hoa", seed=77 + seg_i)
    # ---- Pha 2 (0.55<=u<0.90): NGỒI XỔM xuống thảm lá, hai tay bện vòng hoa từng bông một
    elif u < 0.90:
        vx = 470.0
        weave = S.seg(u, 0.58, 0.88)
        # thảm lá ngồi
        K.blob(ctx, vx, 1372, 66.0, K.mix("sage_dk", "ink", 0.25), seed=985, sx=1.5, sy=0.4, alpha=0.85)
        S._backpack_back(ctx, vx, 1306.0, 3.82, facing=1, s=1.84, seed=30, bob=1.0)
        pp = pose(x=vx, y=1306.0, s=3.82, facing=1,
                  crouch=8.5, lean=0.22, bob=0.3 * math.sin(t * 2.2),
                  head_tilt=0.22, gaze=(0.25, 0.55),
                  foot_near=(13.0, 0.0), foot_far=(-13.0, 0.0),
                  hand_near=(7.0 + 3.0 * math.sin(t * 7.0), -24.0 + 2.0 * math.cos(t * 7.0)),
                  hand_far=(2.0 + 3.0 * math.cos(t * 7.0), -26.0),
                  cloak=-0.2 * math.sin(t * 1.8), hair=-0.15 * math.sin(t * 2.0))
        S.RIG.draw(ctx, pp, expr="happy")
        S._backpack_strap(ctx, vx, 1306.0, 3.82, facing=1, seed=33)
        # vòng hoa lớn dần trên đùi: từng bông nối tiếp theo cung tròn
        n_done = int(weave * 9.99)
        for k in range(n_done + 1):
            ang = -math.pi / 2 + k / 9.0 * TAU * 0.96
            hx, hy = vx + 8 + 54 * math.cos(ang), 1318 + 34 * math.sin(ang) * 0.55
            K.blob(ctx, hx, hy, 12.0, "fire_lt" if k % 2 else "paper_lt", seed=930 + k, points=6, amp=1.4, alpha=0.98)
    # ---- Pha 3 (u>=0.90): cẩn thận đội vòng hoa lên đầu
    else:
        vx = 470.0
        lift = S.seg(u, 0.90, 0.97)
        S._backpack_back(ctx, vx, 1296.0, 3.82, facing=1, s=1.84, seed=30, bob=0.5)
        pp = pose(x=vx, y=1296.0, s=3.82, facing=1, crouch=5.6, lean=0.10,
                  bob=0.4 * math.sin(t * 2.4), head_tilt=0.10, gaze=(0.35, 0.25),
                  foot_near=(6.0, 0.0), foot_far=(-6.0, 0.0),
                  hand_near=(9.0, -52.0 * lift - 12.0), hand_far=(-2.0, -44.0 * lift - 20.0),
                  cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
        S.RIG.draw(ctx, pp, expr="happy")
        S._backpack_strap(ctx, vx, 1296.0, 3.82, facing=1, seed=33)
        gx = vx + 8 + 40 * lift
        gy = 1318 - 252 * lift
        for k in range(9):
            ang = k / 9.0 * TAU
            hx, hy = gx + 54 * math.cos(ang) * (1.0 - 0.15 * lift), gy + 20 * math.sin(ang)
            K.blob(ctx, hx, hy, 12.0, "fire_lt" if k % 2 else "paper_lt", seed=940 + k, points=6, amp=1.4, alpha=0.98)
        _pop(ctx, vx, 930, S.seg(u, 0.90, 0.99), "Vòng Hoa!", seed=87)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _rain(S, ctx, t, n=16, alpha=0.35)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S15 — THOÁNG ĐẦM LẦY
def _merm_dst(ctx, x, y, s=1.0, t=0.0, facing=-1, seed=450):
    """Người Cá (Merm) theo nguyên tác DST: thân đứng khom, đầu cá dài, mắt lồi 2 bên,
    vây mào răng cưa trên đầu + vây mang hình quạt, gai dọc lưng, tay dài có màng, cầm giáo."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    teal = K.mix("sage_dk", "ink", 0.18)
    teal_lt = K.mix("sage", "ink_mist", 0.30)
    belly = K.mix("paper_sh", "sage", 0.45)
    # chân có màng (bàn chân vây)
    for lx in (-13, 13):
        K.brush(ctx, [(lx, -30), (lx + 3, 6)], 10.0, "ink", seed=seed + lx, amp=0.8, pass2=False)
        K.brush(ctx, [(lx, -30), (lx + 3, 6)], 5.5, teal, seed=seed + lx + 1, amp=0.8, pass2=False)
        K.shape(ctx, [(lx - 4, 8), (lx + 16, 6), (lx + 10, 14), (lx - 2, 14)], teal_lt, "ink", 2.0, seed=seed + lx + 2, smooth=False)
    # thân khom: ngực phình, bụng nhạt, lưng cong có gai vây
    body = [(-24, -34), (-30, -66), (-18, -102), (4, -118), (24, -104), (28, -68), (18, -36), (0, -26)]
    K.shape(ctx, body, teal, "ink", 3.0, seed=seed + 4, amp=1.4, smooth=True)
    K.shape(ctx, [(-8, -40), (14, -44), (16, -78), (-4, -84)], belly, None, 0, seed=seed + 5, amp=1.2, smooth=True)
    # gai vây dọc lưng (phía sau = -x khi facing=1 nội bộ)
    for k in range(4):
        gx, gy = -22 - 2 * k, -62 - k * 13
        K.shape(ctx, [(gx, gy + 8), (gx - 16, gy - 6), (gx + 4, gy - 4)], teal_lt, "ink", 1.8, seed=seed + 20 + k, smooth=False)
    # vảy: hatching chéo trên thân
    for k in range(3):
        yy = -52 - k * 16
        K.brush(ctx, [(-16, yy), (12, yy - 6)], 1.6, "ink", seed=seed + 30 + k, amp=1.0, alpha=0.5, pass2=False)
    # tay dài trước ngực (tay cầm giáo ở phía trước +x)
    K.brush(ctx, [(14, -92), (34, -70), (42, -52)], 9.0, "ink", seed=seed + 40, amp=1.2, pass2=False)
    K.brush(ctx, [(14, -92), (34, -70), (42, -52)], 4.8, teal, seed=seed + 41, amp=1.2, pass2=False)
    # bàn tay có màng: 3 ngón quạt
    for k in range(3):
        K.brush(ctx, [(42, -52), (52 + k * 4, -44 - k * 7)], 4.0, teal_lt, seed=seed + 50 + k, amp=0.6, pass2=False)
    # giáo: cán gỗ dài + đầu đá nhọn, chĩa chếch xuống nước
    K.brush(ctx, [(52, -96), (58, -40)], 6.5, K.mix("umber_dk", "ink", 0.3), seed=seed + 60, amp=0.8, pass2=False)
    K.shape(ctx, [(52, -96), (64, -118), (66, -94)], K.mix("paper_sh", "ink_mist", 0.3), "ink", 2.2, seed=seed + 61, smooth=False)
    # tay sau buông thõng
    K.brush(ctx, [(-16, -92), (-30, -64), (-28, -42)], 9.0, "ink", seed=seed + 70, amp=1.0, pass2=False)
    K.brush(ctx, [(-16, -92), (-30, -64), (-28, -42)], 4.8, teal, seed=seed + 71, amp=1.0, pass2=False)
    # ---- đầu cá: hộp sọ dài, mõm tù, 2 mắt lồi 2 bên, mào vây răng cưa, vây mang quạt, khe mang
    head = [(-14, -118), (20, -132), (34, -122), (30, -104), (10, -98), (-16, -104)]
    K.shape(ctx, head, teal, "ink", 3.0, seed=seed + 80, amp=1.2, smooth=True)
    # mõm dưới + miệng
    K.brush(ctx, [(8, -102), (28, -104)], 3.4, "ink", seed=seed + 81, amp=0.8, pass2=False)
    for kx in (14, 22):
        K.blob(ctx, kx, -104, 3.0, "paper_lt", seed=seed + 82 + kx, alpha=0.9)
    # mắt lồi
    for ex, ey in ((16, -122), (-6, -124)):
        K.blob(ctx, ex, ey, 8.5, "white", seed=seed + 90 + ex, points=9, amp=0.8)
        K.blob(ctx, ex + 2, ey + 1, 3.8, "ink", seed=seed + 95 + ex, points=7)
        K.blob(ctx, ex + 3, ey - 1, 1.4, "paper_lt", seed=seed + 99 + ex, alpha=0.9)
    # mào vây răng cưa trên đỉnh đầu
    crest = [(12, -130), (4, -152), (-2, -132), (-8, -154), (-14, -132), (-20, -148)]
    # vẽ 3 tia vây
    for (x0, y0), (x1, y1) in (((10, -128), (2, -150)), ((-2, -130), (-10, -152)), ((-12, -126), (-22, -146))):
        K.shape(ctx, [(x0 - 6, y0), (x1, y1), (x0 + 8, y0 + 4)], teal_lt, "ink", 2.0, seed=seed + 100 + int(x0), smooth=False)
    # vây mang hình quạt 2 bên má
    for sgn in (1, -1):
        fx, fy = sgn * 16, -112
        K.shape(ctx, [(fx, fy), (fx + sgn * 22, fy - 14), (fx + sgn * 20, fy + 10), (fx + sgn * 6, fy + 14)], teal_lt, "ink", 2.2, seed=seed + 110 + sgn, smooth=False)
        for k in range(3):
            K.brush(ctx, [(fx, fy), (fx + sgn * (14 + k * 3), fy - 8 + k * 8)], 1.4, "ink", seed=seed + 120 + k + sgn, amp=0.5, alpha=0.6, pass2=False)
    # khe mang
    for k in range(2):
        K.brush(ctx, [(-10 + k * 8, -116), (-6 + k * 8, -104)], 2.4, "ink", seed=seed + 130 + k, amp=0.6, alpha=0.7, pass2=False)
    ctx.restore()


def swamp_glimpse(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.02 + 0.04 * u, 540, 1090)
    S._bg_meadow(ctx, t, dusk=0.22, seed=36)
    S._far_pines(ctx, t, 1002, 0.50, specs=[(-12, 2.0, 71), (146, 1.6, 72), (322, 1.85, 73), (974, 1.8, 74), (1118, 2.05, 75)], seed=390)
    P2.pond_edge(ctx, 540, 1368, s=3.4, t=t, seed=90, ripple=0.7)
    # bụi sậy ven đầm (Người Cá nấp sau sậy, chỉ ló nửa thân)
    PV3.tall_grass(ctx, 880, 1345, h=1.25, seed=331, t=t, n=6, alpha=0.95, tone=1, lean=-0.15)
    PV3.tall_grass(ctx, 1010, 1352, h=1.35, seed=332, t=t, n=6, alpha=0.95, tone=1, lean=0.15)
    rise = S.ease_io(S.seg(u, 0.25, 0.45))
    # Xúc Tu trồi khỏi mặt nước + phì hơi
    PDL2.tentacle(ctx, 560, 1332, s=1.7, t=t, rise=rise, seed=440)
    PDL2.tentacle(ctx, 700, 1344, s=1.35, t=t, rise=rise * 0.8, seed=441)
    # NGƯỜI CÁ nguyên tác: đứng trong nước sau sậy, cầm giáo, gằn gừ đe dọa khi Vối đến gần
    if u >= 0.18:
        bob = 3.0 * math.sin(t * 2.2) * rise
        _merm_dst(ctx, 920, 1318 + bob, s=1.55, t=t, facing=-1, seed=450)
        if u > 0.35:
            PV3.sfx_text(ctx, "GRR...", 920, 1010, size=44, color="sage_dk", outline="ink", rot=-0.04, alpha=S.seg(u, 0.35, 0.5), seed=460)
    back = S.ease_io(S.seg(u, 0.55, 0.85))
    _voi(S, ctx, t, x=300.0 - 70 * back, expr="scared" if rise > 0.4 else "worried", gp=back)
    _pop(ctx, 640, 1080, S.seg(u, 0.35, 0.6), "Xúc Tu & Người Cá!", col="red", seed=78)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _rain(S, ctx, t, n=14, alpha=0.35)
    S.vignette(ctx, 0.18)
    S.end_zoom(ctx)


# ================================================================ S16 — GÀ TÂY RANH QUA VƯỜN
def gobbler_garden(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.03 + 0.03 * u, 540, 1105)
    _day_bg(S, ctx, t, u, dusk=0.45)
    PDW2.berry_bush(ctx, 700, 1358, s=1.5, berries=True, seed=25)
    gx = 820.0 - 320.0 * S.ease_io(S.seg(u, 0.15, 0.85))
    PDL2.gobbler(ctx, gx, 1340, s=1.7, t=t, facing=-1, seed=420)
    _voi(S, ctx, t, x=340.0, expr="determined", gp=S.bump(u, 0.3, 0.8))
    _pop(ctx, gx, 1180, S.seg(u, 0.35, 0.6), "Gà Tây Ranh!", seed=79)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.18)
    S.end_zoom(ctx)


# ================================================================ S17 — CHẠNG VẠNG: NỒI HỨNG NƯỚC MƯA
def dusk_prep_rainpot(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.03 + 0.02 * u, 540, 1105)
    _day_bg(S, ctx, t, u, dusk=0.72, night=0.25 * S.ease_io(S.seg(u, 0.6, 1.0)))
    PDL.fire_pit(ctx, 620, 1340, s=2.3, t=t, lit=True, fuel=0.9, seed=10)
    PDL.crock_pot(ctx, 620, 1310, s=2.0, t=t, state="idle", seed=20)
    # mặt nước mưa trong nồi
    K.blob(ctx, 620, 1248, 52.0, K.mix("paper_lt", "ink_mist", 0.3), seed=880, sx=1.5, sy=0.32, alpha=0.75)
    _pop(ctx, 620, 1080, S.seg(u, 0.45, 0.75), "Nồi hứng nước mưa…", seed=80)
    warm_k = S.ease_io(S.seg(u, 0.55, 0.85))
    _voi(S, ctx, t, x=430.0, expr="relieved" if warm_k > 0.4 else "worried", gp=warm_k)
    # sưởi ấm: áo ướt bốc hơi cạnh lửa + ướt giảm dần
    if warm_k > 0.05:
        for k in range(2):
            uu = (t * 0.45 + k * 0.5) % 1.0
            PV3.smoke(ctx, 430, 1130, u=uu, seed=885 + k * 7, s=0.8, alpha=0.35 * warm_k, n=3)
        _wet_shiver(S, ctx, t, 430.0, 1288.0, strength=0.45 * (1.0 - warm_k))
        _pop(ctx, 430, 980, S.seg(u, 0.60, 0.92), "Sưởi ấm đã...", col="red_dk", seed=86)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.20)
    S.end_zoom(ctx)


# ================================================================ S18 — ĐÊM 5: TIẾNG HÚ XA
def night5_howl(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.03 + 0.02 * u, 540, 1105)
    dawn = S.ease_io(S.seg(u, 0.88, 1.0))
    _day_bg(S, ctx, t, u, night=0.88 * (1.0 - 0.45 * dawn))
    PDL.fire_pit(ctx, 648, 1336, s=2.3, t=t, lit=True, fuel=0.9, seed=10)
    PDL.crock_pot(ctx, 770, 1320, s=1.7, t=t, state="idle", seed=20)
    _voi(S, ctx, t, expr="scared", crouch=3.6, gp=S.ease_io(S.seg(u, 0.25, 0.5)))
    # vòng hoa trên đầu trong đêm
    for k in range(9):
        ang = k / 9.0 * TAU
        hx, hy = 372.0 + 58 * math.cos(ang), 1288 - 252 + 20 * math.sin(ang)
        K.blob(ctx, hx, hy, 12.0, "fire_lt" if k % 2 else "paper_lt", seed=940 + k, points=6, amp=1.4, alpha=0.9)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _night_fire(S, ctx, t, lt, dur, dawn=dawn)
    _shadow_peek(S, ctx, t, lt, dur, at=0.55)
    howl = S.bump(u, 0.18, 0.38)
    if howl > 0.03:
        _pop(ctx, 540, 800, howl, "…tiếng hú…", col="paper_lt", bg="ink", seed=81)
    PV3.glow_eyes_cluster(ctx, t, k=0.5, n=10, seed=970, region=(700, 560, 1020, 900), alpha=0.55)
    S.vignette(ctx, 0.26, col=(0.08, 0.07, 0.12))
    S.end_zoom(ctx)


# ================================================================ S19 — SỔ TAY CẢNH BÁO KÉP
def book_warn_fullmoon(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.05 + 0.02 * u, 540, 1105)
    dawn = S.ease_io(S.seg(u, 0.85, 1.0))
    _day_bg(S, ctx, t, u, night=0.85 * (1.0 - 0.4 * dawn))
    PDL.fire_pit(ctx, 648, 1336, s=2.3, t=t, lit=True, fuel=0.9, seed=10)
    _voi(S, ctx, t, expr="worried", crouch=3.2)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _night_fire(S, ctx, t, lt, dur, dawn=dawn)
    _book(S, ctx, t, lt, by=730.0, title="CẢNH BÁO", lines=[
        ("Ngày 6: TIẾNG HÚ", "red_dk", 27), ("Đêm Trăng Rằm: còn 6 ngày", "ink", 22)], flip_at=0.7)
    S.vignette(ctx, 0.24, col=(0.08, 0.07, 0.12))
    S.end_zoom(ctx)


# ================================================================ S20 — BÌNH MINH: BASE V1
def base_dawn_home(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.10 - 0.10 * u, 540, 1120)
    _day_bg(S, ctx, t, u, dusk=0.04)
    P2.science_machine(ctx, 420, 1280, s=1.9, t=t, seed=50)
    PDL.fire_pit(ctx, 640, 1336, s=2.1, t=t, lit=True, fuel=0.7, seed=10)
    PDL.crock_pot(ctx, 790, 1320, s=1.8, t=t, state="idle", seed=20)
    PDW2.berry_bush(ctx, 300, 1360, s=1.4, berries=True, seed=25)
    PR.twig(ctx, 180, 1366, 2.4, seed=860, t=t)
    _voi(S, ctx, t, x=520.0, expr="happy")
    _pop(ctx, 540, 940, S.seg(u, 0.5, 0.8), "Base của Vối!", col="ink", seed=82)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.14)
    S.end_zoom(ctx)


# ================================================================ ẢNH BÌA ĐUÔI 0.25s (8 frame, sau stinger)
def _cover(S, ctx, lt, dur, t, title, sub):
    # Khung dọc 1080x1920 phủ kín: nền giấy, mắt mực lớn + tiêu đề dọc giữa để chọn thumbnail trong app YouTube.
    ctx.save()
    ctx.set_source_rgb(*K.PAL["paper"][:3] if isinstance(K.PAL["paper"], tuple) else (0.93, 0.89, 0.80))
    ctx.paint()
    K.blob(ctx, 540, 560, 210.0, K.mix("paper_lt", "paper_sh", 0.35), seed=990, points=12, amp=8.0, alpha=0.9)
    try:
        S.draw_eyes(ctx, 540, 560, size=120, open_=1.0, look=(0.0, 0.0), alpha=1.0, slant=0.2, t=t, seed=991, glow=0.25, gap=1.02)
    except Exception:
        K.blob(ctx, 540, 560, 120.0, "ink", seed=991, points=10, amp=6.0)
        K.blob(ctx, 540, 560, 44.0, "paper_lt", seed=992, points=8, amp=3.0)
    K.draw_text(ctx, title, 540, 980, K.FONT_BLACK, 92, "ink", "cm", alpha=1.0)
    K.draw_text(ctx, sub, 540, 1095, K.FONT_HAND2, 44, "red_dk", "cm", alpha=1.0)
    K.brush(ctx, [(240, 1165), (540, 1190), (840, 1165)], 6.0, "ink", seed=993, amp=2.0, alpha=0.85, pass2=False)
    K.draw_text(ctx, "XỨ MỰC", 540, 1560, K.FONT_GOTH, 54, "ink_fade", "cm", alpha=0.95)
    ctx.restore()


def cover_card_day3(S, ctx, lt, dur, t):
    _cover(S, ctx, lt, dur, t, "NGÀY 3", "Đập Đá Vàng & Máy Khoa Học")


def cover_card_day4(S, ctx, lt, dur, t):
    _cover(S, ctx, lt, dur, t, "NGÀY 4", "Nồi Nấu Ăn & Kẹo Cứng")


def cover_card_day5(S, ctx, lt, dur, t):
    _cover(S, ctx, lt, dur, t, "NGÀY 5", "Mưa Đầu Mùa & Tiếng Hú")


def cover_card_ep04(S, ctx, lt, dur, t):
    _cover(S, ctx, lt, dur, t, "NGÀY 4", "Nồi Nấu Ăn & Kẹo Cứng")


def cover_card_ep05(S, ctx, lt, dur, t):
    _cover(S, ctx, lt, dur, t, "NGÀY 5", "Mưa Đầu Mùa & Tiếng Hú")

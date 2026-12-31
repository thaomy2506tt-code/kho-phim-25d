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
    worried = expr in ("worried", "scared", "tense")
    # BÓNG ĐỔ tiếp đất dưới chân (nâng cấp hình ảnh): bóng mềm bám đất giúp Vối "đứng trên đất" thật, hết cảm giác bay/mờ
    K.blob(ctx, x + 6, y + 58, 74.0, K.mix("ink", "umber_dk", 0.35), seed=3100, sx=1.35, sy=0.30, alpha=0.34)
    K.blob(ctx, x + 6, y + 54, 46.0, K.mix("ink", "umber_dk", 0.4), seed=3101, sx=1.3, sy=0.28, alpha=0.30)
    if backpack:
        S._backpack_back(ctx, x, y, 3.82, facing=1, s=1.84, seed=30, bob=bob * 1.9)
    # Lo lắng rõ nét: rụt vai (crouch+), mắt đảo nhìn quanh theo nhịp chậm, tay bấu chặt
    gaze_x = 0.55 + (0.30 * math.sin(t * 0.7) if worried else 0.0)
    pp = pose(x=x, y=y, s=3.82, facing=1, crouch=crouch + (0.9 if worried else 0.0), lean=0.03 - 0.05 * gp,
              bob=bob, head_tilt=-0.03 + 0.05 * gp + (0.07 * math.sin(t * 0.9) if worried else 0.0),
              gaze=(gaze_x, 0.10 - 0.15 * gp), foot_near=(3.4, 0.0), foot_far=(-2.8, 0.0),
              hand_near=(10.0 + 4.0 * gp, -38.0 - 6.0 * gp), hand_far=(-3.0, -36.0),
              cloak=-0.4 * math.sin(t * 1.9), hair=-0.2 * math.sin(t * 2.1) - (0.35 if worried else 0.0))
    anchors = S.RIG.draw(ctx, pp, expr=expr)
    # Viền sáng trên tóc/vai (rim light): nét sáng mảnh phía nguồn sáng giúp nhân vật tách khỏi nền, hết mờ nhạt
    K.brush(ctx, [(x - 52, y - 238), (x - 18, y - 268), (x + 26, y - 258)], 5.0, "paper_lt", seed=3102, amp=1.2, alpha=0.55, pass2=False)
    K.brush(ctx, [(x + 30, y - 196), (x + 48, y - 148)], 4.0, "paper_lt", seed=3103, amp=1.0, alpha=0.35, pass2=False)
    if backpack:
        S._backpack_strap(ctx, x, y, 3.82, facing=1, seed=33)
    return anchors


def _book_mission_standard(S, ctx, t, lt, mission="", ingredients="", goal="", item_kind="", item_label="",
                           bx=688.0, by=1012.0, flip_at=0.10):
    """SỔ NHIỆM VỤ CHUẨN TẬP 2 (áp dụng từ Tập 06): sách to bên phải, Vối đứng trái nhìn sang.
    Trang trái: NHIỆM VỤ (GOTH) + gạch đỏ + tên nhiệm vụ (HAND lớn) + nguyên liệu (nhỏ mờ) + mục tiêu (HAND đỏ).
    Trang phải: hình vật phẩm ở giữa phát sáng (tia lấp lánh) + tên vật phẩm ở đáy. Chữ luôn nằm gọn trong trang."""
    sc, ang = 2.55, -0.015
    fl = S.seg(lt, flip_at, flip_at + 0.78)
    if fl >= 0.995:
        fl = 0.0
    gl = 0.50 + 0.28 * S.ease_out(S.seg(lt, flip_at + 0.65, flip_at + 1.5)) + 0.07 * math.sin(t * 3.1)
    K.glow(ctx, bx - 40, by - 6, 410, "paper_lt", 0.20 + 0.05 * math.sin(t * 2.4), additive=True)
    PV3.open_book(ctx, bx, by, sc, ang=ang, glow_a=gl, flip=fl)

    def B(px, py):
        return PV3.book_xy(bx, by, sc, ang, (px, py))

    hx, hy = B(-64, -62)
    S._text_wipe(ctx, "NHIỆM VỤ", hx, hy, K.FONT_GOTH, 42, "ink", S.seg(lt, flip_at + 0.62, flip_at + 1.0), "cm", alpha=1.0, wght=800)
    ul = S.ease_out(S.seg(lt, flip_at + 0.86, flip_at + 1.32))
    if ul > 0.02:
        a0 = B(-106, -38); a1 = B(-106 + 84 * ul, -38)
        K.brush(ctx, [a0, ((a0[0] + a1[0]) / 2, a0[1] + 4), a1], 5.5, "red", seed=603, amp=1.6, alpha=0.9,
                taper_start=0.4, taper_end=0.2, pass2=False)
    def _fit(txt, base, maxw=215.0, fac=0.55):
        return max(15, min(base, int(maxw / max(1, len(txt) * fac))))
    if mission:
        mlines = [m.strip() for m in mission.split("·")] if "·" in mission else [mission]
        my0 = -22 if len(mlines) > 1 else -10
        for mi, mtxt in enumerate(mlines[:2]):
            t1x, t1y = B(-64, my0 + mi * 34)
            S._text_wipe(ctx, mtxt, t1x, t1y, K.FONT_HAND, _fit(mtxt, 50), "ink", S.seg(lt, flip_at + 0.85 + mi * 0.18, flip_at + 1.35 + mi * 0.18), "cm", alpha=1.0, wght=800)
    if ingredients:
        t2x, t2y = B(-64, 34)
        S._text_wipe(ctx, ingredients, t2x, t2y, K.FONT_HAND2, _fit(ingredients, 25, 215.0, 0.52), "ink_fade", S.seg(lt, flip_at + 1.30, flip_at + 1.72), "cm", alpha=1.0)
    if goal:
        t3x, t3y = B(-64, 70)
        S._text_wipe(ctx, goal, t3x, t3y, K.FONT_HAND, _fit(goal, 44), "red_dk", S.seg(lt, flip_at + 1.90, flip_at + 2.45), "cm", alpha=1.0, wght=800)
    ap = S.ease_out(S.seg(lt, flip_at + 0.90, flip_at + 1.45))
    ax, ay = B(68, -2)
    if ap > 0.02 and item_kind:
        K.glow(ctx, ax, ay, 110, "fire_lt", 0.18 * ap, additive=True)
        kk = 0.72 + 0.28 * ap
        if item_kind == "axe":
            P2.axe(ctx, ax, ay, s=1.42 * kk, ang=-0.48, seed=19)
        elif item_kind == "pick":
            P2.pickaxe(ctx, ax, ay, s=1.42 * kk, ang=-0.48, seed=20)
        elif item_kind == "shovel":
            _shovel_sprite(ctx, ax, ay, -0.5, seed=850)
        elif item_kind == "fire_pit":
            PDL.fire_pit(ctx, ax, ay + 30, s=1.25 * kk, t=t, lit=True, fuel=0.9, seed=10)
        elif item_kind == "crock":
            PDL.crock_pot(ctx, ax, ay + 24, s=1.35 * kk, t=t, state="idle", seed=20)
        elif item_kind == "charcoal":
            for i in range(3):
                K.blob(ctx, ax - 30 + i * 32, ay + 8, 17.0, "ink", seed=600 + i, points=7, amp=1.4, alpha=ap)
        elif item_kind == "log":
            P2.pine_log(ctx, ax, ay, s=1.15 * kk, ang=0.3, seed=12)
        elif item_kind == "stone":
            PR.boulder(ctx, ax, ay + 10, 1.5 * kk, seed=44)
        elif item_kind == "backpack":
            P2.backpack(ctx, ax, ay, s=1.5 * kk, seed=30)
        elif item_kind == "logsuit":
            PDL.log_suit(ctx, ax, ay + 26, s=1.5 * kk, seed=110)
        elif item_kind == "campfire":
            P2.campfire(ctx, ax, ay + 20, s=1.6 * kk, t=t, lit=True, seed=61)
        if item_label:
            lab = B(68, 66)
            S._text_wipe(ctx, item_label, lab[0], lab[1], K.FONT_HAND2, 30, "red_dk", S.seg(lt, flip_at + 1.25, flip_at + 1.65), "cm", alpha=1.0)
    if lt > flip_at + 1.25:
        S._sparkle_twinkle(ctx, t, bx + 22, by - 26, 150, 5, 22, 11, alpha=0.85 * S.clamp((lt - flip_at - 1.25) * 2.0))


def _book(S, ctx, t, lt, bx=540.0, by=700.0, title="NHIỆM VỤ", lines=(), color="red", flip_at=0.3, seed=650):
    ba = S.ease_out(S.seg(lt, flip_at, flip_at + 0.6))
    if ba <= 0.012:
        return
    bs, bang = 1.62, 0.010 * math.sin(t * 1.6)  # sách TO, nổi hẳn lên trên khung hình
    fl = S.seg(lt, flip_at, flip_at + 0.9)
    if fl >= 0.995:
        fl = 0.0
    K.glow(ctx, bx, by, 430.0, "red", 0.16 * ba, additive=True)
    PV3.open_book(ctx, bx, by, bs, ang=bang, alpha=ba, glow_a=0.45, flip=fl)

    def B(px, py):
        return PV3.book_xy(bx, by, bs, bang, (px, py))

    # Mọi dòng chữ đều nằm gọn trong nửa trang (tọa độ |x|<=78, font gọn) — hết tràn ra ngoài sổ.
    p = B(-58, -82)
    S._text_wipe(ctx, title, p[0], p[1], K.FONT_GOTH, 27, color, S.seg(lt, flip_at + 0.3, flip_at + 0.7), "cm", alpha=ba, wght=800)
    for i, (txt, col, sz) in enumerate(lines):
        t0 = flip_at + 0.55 + i * 0.35
        p = B(-52, -34 + i * 36)
        S._text_wipe(ctx, txt, p[0], p[1], K.FONT_HAND2, max(16, min(sz, 25, int(230 / max(1, len(txt))))), col, S.seg(lt, t0, t0 + 0.35), "cm", alpha=ba)


def _rain(S, ctx, t, n=26, alpha=0.5):
    for k in range(n):
        x = (k * 173 + int(t * 260) * 97) % 1120 - 20
        y = (k * 311 + int(t * 900) * 53) % 1500 + 80
        x += y * 0.06
        K.brush(ctx, [(x, y), (x - 8, y + 34)], 2.6, "paper_lt", seed=800 + k, amp=0.4, alpha=alpha * ((k % 5) / 5 * 0.6 + 0.4), pass2=False)


def _garland_head(ctx, vx, vy, t, seed=945):
    """Vòng Hoa Vối đã bện: luôn đội trên đầu qua các shot sau (không tự biến mất)."""
    for k in range(9):
        ang = k / 9.0 * TAU + 0.1 * math.sin(t * 2.0)
        hx, hy = vx + 4 + 52 * math.cos(ang), vy - 248 + 18 * math.sin(ang)
        K.blob(ctx, hx, hy, 11.5, "fire_lt" if k % 2 else "paper_lt", seed=seed + k, points=6, amp=1.4, alpha=0.97)


def _shovel_sprite(ctx, x, y, ang, seed=960):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    K.shape(ctx, [(-7, -64), (7, -64), (7, 34), (-7, 34)], K.mix("umber", "ink", 0.2), "ink", 2.4, seed=seed, amp=0.6)
    K.shape(ctx, [(-24, 34), (24, 34), (16, 84), (-16, 84)], K.mix("paper_sh", "ink_mist", 0.3), "ink", 2.6, seed=seed + 1, amp=0.7)
    ctx.restore()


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


def _cleared_ground(ctx, seed=995):
    """Đất nền CHUNG một hệ của toàn map (zones_scenery.world_ground): gradient liên tục theo trục thế giới,
    không còn ô đất cát riêng lẻ gây vách nối khi lia qua ranh ô. Tọa độ cũ của Ep03-05 quanh x540 vẫn nằm trong hệ."""
    import zones_scenery as ZS
    ZS.world_ground(ctx, 0.0, 540 - 2800, 540 + 2800, seed=3000 + (seed % 997))


def _eject_ring(S, ctx, x, y, u):
    """Đồ chế từ Sách/Máy: vòng sáng lan tỏa từ điểm nhả đồ rồi tắt dần (mọi đồ chế đều có)."""
    if not (0.0 <= u < 1.0):
        return
    r = 30.0 + 190.0 * S.ease_out(u)
    K.glow(ctx, x, y, r * 0.85, "paper_lt", 0.38 * (1.0 - u), additive=True)
    S._soft_ring(ctx, x, y, u, r0=26.0, r1=210.0, alpha=0.85 * (1.0 - u * 0.5), col="paper_lt")


def _crock_panel(S, ctx, t, u, slots, result_txt=None):
    """Bảng nguyên liệu của Nồi: hiện các ô đồ đã bỏ vào nhưng KHÔNG ghi công thức (chỉ có dấu ?)."""
    if u <= 0.02:
        return
    a = S.ease_out(S.seg(u, 0.02, 0.12))
    cx, cy, w, h = 625.0, 725.0, 440.0, 205.0
    pts = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    K.shape(ctx, pts, K.mix("paper", "paper_sh", 0.25), "ink", 3.0, seed=996, amp=1.0, fill_alpha=0.94 * a, line_alpha=a, smooth=False)
    K.draw_text(ctx, "NỒI NẤU ĂN", cx, cy - 74, K.FONT_GOTH, 27, "ink", "cm", alpha=a)
    for i in range(4):
        sx = cx - 135 + i * 90
        on = u >= 0.18 + i * 0.20
        K.blob(ctx, sx, cy - 8, 30.0, K.mix("paper_sh", "ink_mist", 0.3) if on else K.mix("paper_lt", "paper_sh", 0.4), seed=997 + i, points=10, amp=1.5, alpha=a)
        if on and i < len(slots):
            lbl = slots[i]
            if lbl == "honey":
                K.blob(ctx, sx, cy - 12, 17.0, K.mix("fire", "umber_lt", 0.35), seed=1001 + i, points=7, alpha=a)
            elif lbl == "frog":
                K.blob(ctx, sx, cy - 10, 18.0, K.mix("sage", "ink", 0.2), seed=1002 + i, points=8, amp=2.0, alpha=a)
            elif lbl == "berry":
                K.blob(ctx, sx, cy - 12, 11.0, "red", seed=1003 + i, points=7, alpha=a)
                K.blob(ctx, sx + 14, cy - 4, 10.0, "red_dk", seed=1004 + i, points=7, alpha=a)
            else:
                K.brush(ctx, [(sx - 14, cy - 4), (sx + 14, cy + 4)], 5.0, "umber_dk", seed=1005 + i, amp=0.6, alpha=a, pass2=False)
        else:
            K.draw_text(ctx, "?", sx, cy - 16, K.FONT_BLACK, 34, "ink_fade", "cm", alpha=0.8 * a)
    if result_txt:
        K.draw_text(ctx, result_txt, cx, cy + 66, K.FONT_HAND2, 26, "red_dk", "cm", alpha=a)


def _night_fire(S, ctx, t, lt, dur, fx=648.0, fy=1330.0, dawn=0.0, amount=0.84):
    S.night_light(ctx, t, (fx, fy - 70.0), holes_r=680.0, amount=amount * (1.0 - 0.40 * dawn), depth=1500,
                  warm=0.60, warm_r=580.0, dark=0.18, extra_holes=[(372.0, 1100.0, 180.0)], seed=910, core=0.10)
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
    S.begin_zoom(ctx, 1.08 - 0.05 * u, 540, 1100)
    _day_bg(S, ctx, t, u, dusk=0.05)
    _cleared_ground(ctx, seed=1000)
    P2.science_machine(ctx, 300, 1295, s=1.8, t=t, seed=50)
    P2.campfire(ctx, 620, 1345, s=2.1, t=t, lit=True, seed=61, size_mult=1.0)
    # chỗ Nồi còn trống: chỉ có vạch than/kiềng chờ (mối nợ hôm nay)
    _pop(ctx, 810, 1240, S.seg(u, 0.45, 0.7), "Chỗ này... phải có nồi!", col="red_dk", seed=61)
    # Vối ngủ gục (u<0.3) -> giật mình tỉnh, ôm bụng đói (0.3-0.6) -> đứng lên nhìn quanh trại (0.6-1)
    vx = 470.0
    wake = S.ease_io(S.seg(u, 0.22, 0.45))
    S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
    pp = pose(x=vx, y=1288.0, s=3.82, facing=1,
              crouch=9.5 - 6.0 * wake, lean=0.30 - 0.22 * wake,
              bob=0.5 * math.sin(t * 2.2) * (1.0 - wake) - 1.2 * S.bump(u, 0.30, 0.42),
              head_tilt=0.28 - 0.30 * wake, gaze=(0.3, 0.45 - 0.35 * wake),
              foot_near=(5.0, 0.0), foot_far=(-5.0, 0.0),
              hand_near=(4.0 + 8.0 * wake, -18.0 - 20.0 * wake), hand_far=(-3.0, -30.0),
              cloak=-0.3 * math.sin(t * 1.8) * (1.0 - wake), hair=-0.2 * math.sin(t * 2.0))
    S.RIG.draw(ctx, pp, expr="tired" if wake < 0.5 else "worried")
    S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
    if wake > 0.4:
        _pop(ctx, vx - 30, 1040, S.seg(u, 0.42, 0.65), "Bụng trống rỗng...", col="red", seed=62)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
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
        ("Thu 6 Than", "ink", 30), ("Lửa Trại Đá", "red_dk", 26), ("Nồi Nấu Ăn", "red_dk", 26)], flip_at=0.8)
    S.vignette(ctx, 0.18)
    S.end_zoom(ctx)


# ================================================================ S03 — ĐẬP HAI TẢNG ĐÁ (21 Đá)
def smash_two_boulders(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.00 + 0.03 * u, 560, 1105)
    _day_bg(S, ctx, t, u, dusk=0.04)
    # Tảng đá Nguyên Tác rât TO (gần nửa chiều cao Vối), vỡ ở u~0.55 và u~0.85, xác đá còn lại thành đống khối lớn.
    c1 = S.seg(u, 0.44, 0.55); c2 = S.seg(u, 0.76, 0.85)
    if c1 < 0.99:
        PR.boulder(ctx, 720, 1290, 5.2, seed=44 + int(20 * c1))
        if c1 > 0.03:
            S._debris(ctx, 720, 1260, S.seg(u, 0.40, 0.55), n=8, seed=501)
    else:
        PR.boulder(ctx, 690, 1310, 3.4, seed=64)
        PR.boulder(ctx, 790, 1328, 2.6, seed=65)
        for i in range(4):
            PR.boulder(ctx, 640 + i * 42, 1352 + (i % 2) * 10, 1.5, seed=510 + i)
        S._debris(ctx, 720, 1290, S.seg(u, 0.55, 0.70), n=7, seed=501)
    if c2 < 0.99:
        PR.boulder(ctx, 930, 1300, 4.0, seed=55 + int(20 * c2))
        if c2 > 0.03:
            S._debris(ctx, 930, 1280, S.seg(u, 0.72, 0.85), n=8, seed=520)
    else:
        PR.boulder(ctx, 915, 1320, 2.7, seed=75)
        PR.boulder(ctx, 975, 1334, 2.0, seed=76)
        S._debris(ctx, 930, 1300, S.seg(u, 0.85, 0.97), n=7, seed=520)
    # Vối 2 TAY cầm cuốc bổ xuống: tay xa cũng vươn ra nắm cán, thân cúi theo nhịp giáng
    swing = S.bump(u, 0.10, 0.40) + S.bump(u, 0.46, 0.72) + S.bump(u, 0.78, 0.95) * 0.7
    vx = 430.0 + 90.0 * S.ease_io(S.seg(u, 0.55, 0.65)) + 150.0 * S.ease_io(S.seg(u, 0.68, 0.78))
    S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
    pp = pose(x=vx, y=1288.0, s=3.82, facing=1,
              crouch=3.0 + 3.4 * swing, lean=0.08 + 0.30 * swing,
              bob=-2.0 * swing + 0.4 * math.sin(t * 2.4),
              head_tilt=0.10 + 0.18 * swing, gaze=(0.62, 0.30 + 0.3 * swing),
              foot_near=(6.0, 0.0), foot_far=(-7.0, 0.0),
              hand_near=(17.0 + 7.0 * swing, -26.0 - 16.0 * swing),
              hand_far=(11.0 + 6.0 * swing, -34.0 - 14.0 * swing),
              cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
    anchors = S.RIG.draw(ctx, pp, expr="determined" if swing < 0.45 else "tense")
    S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
    ang = 0.95 + 0.75 * swing
    S._tool_in_hand(ctx, anchors, kind="pick", ang=ang, ts=2.5, seed=22)
    _pop(ctx, 720, 1080, S.seg(u, 0.55, 0.72), "+12 Đá!", seed=63)
    _pop(ctx, 930, 1090, S.seg(u, 0.85, 0.98), "+9 Đá = 21 Đá!", seed=64)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S04 — GHÉP ĐÁ CẮT (3 Đá -> 1)
def cut_stone_merge(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.04 - 0.02 * u, 540, 1110)
    _day_bg(S, ctx, t, u, dusk=0.06)
    _cleared_ground(ctx)
    MX, MY = 660.0, 1290.0
    P2.science_machine(ctx, MX, MY, s=2.0, t=t, seed=50)
    gear_k = S.ease_io(S.seg(u, 0.10, 0.25)) * (1.0 - S.ease_io(S.seg(u, 0.88, 0.99)))
    if gear_k > 0.03:
        S._sparkle_twinkle(ctx, t, MX, MY - 150, 100, 3, 16, 66, alpha=0.7 * gear_k)
    # 3 viên đá thường chờ nạp bên trái máy; từng viên trượt VÀO máy, máy rung rồi NHẢ Đá Cắt ra máng trái kèm vòng sáng
    out_x = [420, 500, 580]
    for i in range(3):
        t_in = 0.08 + i * 0.26
        eject_u = S.seg(u, t_in + 0.14, t_in + 0.26)
        fed = S.seg(u, t_in, t_in + 0.10)
        if fed < 0.99 and eject_u <= 0.02:
            fx = S._lerp(400 + i * 60, MX - 125, S.ease_out(fed))
            fy = S._lerp(1352, MY - 35, S.ease_out(fed))
            PR.boulder(ctx, fx, fy, 1.25, seed=600 + i)
        if eject_u > 0.02:
            # Đá Cắt trượt từ miệng máy (MX-120, MY-40) ra vị trí đặt, kèm vòng sáng lan tỏa rồi tắt
            ex = S._lerp(MX - 130, out_x[i], S.ease_out(eject_u))
            ey = S._lerp(MY - 30, 1340, S.ease_out(eject_u))
            pts = [(ex - 27, ey - 22), (ex + 27, ey - 22), (ex + 27, ey + 18), (ex - 27, ey + 18)]
            K.shape(ctx, pts, K.mix("paper_sh", "ink_mist", 0.25), "ink", 3.0, seed=610 + i, amp=0.7, smooth=False)
            K.brush(ctx, [(ex - 18, ey - 12), (ex + 10, ey + 8)], 2.2, "paper_lt", seed=615 + i, amp=0.5, alpha=0.9, pass2=False)
            _eject_ring(S, ctx, ex, ey, S.seg(u, t_in + 0.20, t_in + 0.30))
    vx = 360.0
    S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
    push = S.bump(u, 0.10, 0.30) + S.bump(u, 0.36, 0.56) + S.bump(u, 0.62, 0.82)
    pp = pose(x=vx, y=1288.0, s=3.82, facing=1, crouch=3.2 + 1.6 * push, lean=0.10 + 0.18 * push,
              bob=0.4 * math.sin(t * 2.4), head_tilt=0.08, gaze=(0.7, 0.25),
              foot_near=(5.0, 0.0), foot_far=(-4.0, 0.0),
              hand_near=(15.0 + 6.0 * push, -30.0 - 6.0 * push), hand_far=(8.0, -36.0),
              cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
    anchors = S.RIG.draw(ctx, pp, expr="hopeful")
    S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
    _pop(ctx, 500, 1060, S.seg(u, 0.80, 0.98), "Máy nhả 3 Đá Cắt!", seed=66)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S05 — ĐỐT CÂY LẤY THAN (có kiểm soát)
def burn_charcoal(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.02 + 0.04 * u, 540, 1090)
    _day_bg(S, ctx, t, u, dusk=0.10)
    burn = S.ease_io(S.seg(u, 0.12, 0.30))          # lửa bén + lan
    charred = S.ease_io(S.seg(u, 0.38, 0.58))       # cháy đen hoàn toàn, lá rụng hết
    # cây thông lành bên trái (để đối chiếu) + cây bị đốt bên phải
    P2.pine_tree(ctx, 230, 1290, s=2.2, seed=301, sway=0.4 * math.sin(t * 1.4))
    if charred < 0.98:
        P2.pine_tree(ctx, 790, 1290, s=2.2, seed=302, sway=0.2 * math.sin(t * 1.2), tone=burn * 0.85)
        if burn > 0.03:
            # mảng cháy đen lan từ gốc lên ngọn + ngọn lửa liếm
            for k in range(3):
                yy = 1240 - k * 90 - burn * 60
                K.blob(ctx, 790 + (k - 1) * 26, yy, (54 - k * 10) * burn, K.mix("ink", "umber_dk", 0.3), seed=700 + k, points=8, amp=3.0, alpha=0.75 * burn)
            K.glow(ctx, 790, 1180 - burn * 120, 300 * burn, "fire_lt", 0.34 * burn, additive=True)
            for k in range(3):
                uu = (t * 0.55 + k * 0.33) % 1.0
                PV3.smoke(ctx, 790 + (k - 1) * 40, 1030, u=uu, seed=710 + k * 7, s=1.5, alpha=0.5 * burn, n=5)
            PV3.sfx_text(ctx, "XÈO!", 790, 950, size=60, color="fire_lt", outline="ink", rot=-0.08, alpha=burn * (1.0 - charred), seed=705)
    else:
        # CÂY ĐÃ CHÁY: thân đen trụi lá trơ lại hiện trường (KHÔNG biến mất), còn vài cành trụi
        K.shape(ctx, [(772, 1330), (784, 1120), (792, 1030), (806, 1120), (812, 1330)], "ink", "ink", 2.5, seed=720, amp=1.2, smooth=False)
        for (bx, by, tx, ty) in ((788, 1140, 724, 1080), (790, 1100, 850, 1045), (792, 1060, 760, 1010)):
            K.brush(ctx, [(bx, by), ((bx + tx) / 2, (by + ty) / 2 - 6), (tx, ty)], 7.0, "ink", seed=721 + int(bx), amp=1.2, pass2=False)
        K.blob(ctx, 792, 1018, 20.0, "ink", seed=725, points=8, amp=3.0, alpha=0.95)
        # đốm lửa tàn cuối
        for k in range(3):
            uu = (t * 0.7 + k * 0.33) % 1.0
            PV3.smoke(ctx, 792, 1080, u=uu, seed=730 + k * 7, s=0.9, alpha=0.3, n=3)
    # đống cát dập lửa hụt
    sand_k = S.ease_io(S.seg(u, 0.30, 0.42))
    if sand_k > 0.02:
        K.blob(ctx, 640, 1372, 46.0 * sand_k, K.mix("paper_sh", "umber_lt", 0.4), seed=740, sx=1.5, sy=0.45, alpha=0.85)
    # Than chỉ rơi sau khi Vối CHẶT cây cháy
    chop = S.bump(u, 0.62, 0.74) + S.bump(u, 0.76, 0.88)
    char_k = S.ease_io(S.seg(u, 0.70, 0.97))
    for i in range(6):
        if char_k > i / 6.0:
            K.blob(ctx, 720 + i * 27, 1364, 13.5, "ink", seed=750 + i, points=7, amp=1.2, alpha=0.95)
            K.blob(ctx, 716 + i * 27, 1360, 4.0, "paper_sh", seed=760 + i, alpha=0.5 * char_k)
    vx = 430.0 + 230.0 * S.ease_io(S.seg(u, 0.58, 0.66))
    S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
    pp = pose(x=vx, y=1288.0, s=3.82, facing=1,
              crouch=2.6 + 2.6 * chop + 1.6 * sand_k * (1 - char_k),
              lean=0.08 + 0.26 * chop,
              bob=0.4 * math.sin(t * 2.4) - 1.6 * chop, head_tilt=0.08 + 0.15 * chop,
              gaze=(0.65, 0.25), foot_near=(5.0, 0.0), foot_far=(-5.0, 0.0),
              hand_near=(12.0 + 9.0 * chop, -30.0 - 14.0 * chop), hand_far=(7.0 + 6.0 * chop, -36.0 - 10.0 * chop),
              cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
    anchors = S.RIG.draw(ctx, pp, expr="scared" if burn > 0.4 and charred < 0.5 else "determined")
    S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
    if charred > 0.5:
        S._tool_in_hand(ctx, anchors, kind="axe", ang=0.85 + 0.7 * chop, ts=2.3, seed=14)
    _pop(ctx, 790, 960, S.seg(u, 0.82, 0.98), "+6 Than!", seed=67)
    _pop(ctx, 640, 1180, S.seg(u, 0.34, 0.55), "Cát dập lửa hụt!", col="red", seed=88)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.18)
    S.end_zoom(ctx)


# ================================================================ S06 — DỰNG LỬA TRẠI ĐÁ
def fire_pit_build(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.00 + 0.04 * u, 540, 1105)
    _day_bg(S, ctx, t, u, dusk=0.14)
    _cleared_ground(ctx, seed=1000)
    P2.science_machine(ctx, 300, 1295, s=1.8, t=t, seed=50)
    CX, CY = 640.0, 1340.0
    ring = [(CX + 165 * math.cos(a), CY + 34 * math.sin(a) + 14) for a in [i / 10.0 * TAU + 0.31 for i in range(10)]]
    # đống đá chờ xếp bên trái
    pile_left = 10 - sum(1 for i in range(10) if u >= 0.06 + i * 0.05)
    for i in range(max(0, pile_left)):
        PR.boulder(ctx, 360 + (i % 4) * 44, 1360 + (i // 4) * 16, 1.15, seed=810 + i)
    # đá đã xếp vòng xuất hiện đúng lúc Vối đặt xuống
    for i, (sx, sy) in enumerate(ring):
        if u >= 0.06 + i * 0.05:
            # đá vòng vẽ to dần + đất đen tro ở giữa chỉ hiện khi xếp đủ vòng
            PR.boulder(ctx, sx, sy, 1.35, seed=820 + i)
    if u >= 0.56:
        K.blob(ctx, CX, CY + 6, 120.0, K.mix("umber_dk", "ink", 0.25), seed=825, sx=1.35, sy=0.42, alpha=0.85)
    if u >= 0.50:
        P2.pine_log(ctx, CX - 8, CY + 10, 1.05, ang=0.35, seed=12)
        P2.pine_log(ctx, CX + 14, CY + 16, 0.95, ang=-0.4, seed=13)
    lit = u >= 0.70
    if lit:
        PDL.fire_pit(ctx, CX, CY, s=2.0, t=t, lit=True, fuel=0.95, seed=10)
        _eject_ring(S, ctx, CX, CY - 30, S.seg(u, 0.70, 0.90))
        _pill(ctx, CX, CY - 180, "Nhiên liệu: đầy", col="umber_dk", bg="paper_lt", alpha=S.ease_out(S.seg(u, 0.74, 0.86)), size=22, seed=89)
        _pop(ctx, CX, CY - 250, S.seg(u, 0.72, 0.9), "LỬA TRẠI ĐÁ!", col="red_dk", seed=68)
    # Vối bưng đá: đi pile -> vòng đá -> cúi đặt xuống, lặp từng viên; cuối cúi nhóm lửa
    cycle = min(9, int(S.clamp(u / 0.56) * 10)) if u < 0.56 else 9
    cu = (u - cycle * 0.056) / 0.056 if u < 0.56 else 1.0
    tx, ty = ring[min(cycle, 9)]
    sx0 = 360 + (cycle % 4) * 44
    if u < 0.56:
        if cu < 0.45:
            vx = S._lerp(sx0, tx - 70, S.ease_io(S.seg(cu, 0.0, 0.45)))
            carry = True
        else:
            vx = tx - 70
            carry = False
        place = S.bump(cu, 0.45, 0.75)
        S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
        pp = pose(x=vx, y=1288.0, s=3.82, facing=1, crouch=3.2 + 3.0 * place, lean=0.10 + 0.26 * place,
                  bob=0.4 * math.sin(t * 2.4), head_tilt=0.12 + 0.18 * place, gaze=(0.65, 0.30 + 0.2 * place),
                  foot_near=(5.0, 0.0), foot_far=(-5.0, 0.0),
                  hand_near=(13.0 + 5.0 * place, -26.0 + 8.0 * place), hand_far=(8.0 + 4.0 * place, -32.0 + 6.0 * place),
                  cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
        S.RIG.draw(ctx, pp, expr="determined")
        S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
        if carry:
            PR.boulder(ctx, vx + 78, 1218, 1.15, seed=830 + cycle)
    else:
        vx = CX - 150.0
        strike = S.bump(u, 0.62, 0.72)
        _voi(S, ctx, t, x=vx, expr="excited" if lit else "determined", gp=strike)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S07 — DỰNG NỒI NẤU ĂN
def crock_pot_build(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    pull = S.ease_io(S.seg(u, 0.45, 0.75))
    S.begin_zoom(ctx, 0.88 + 0.16 * pull, 540, 1120)
    _day_bg(S, ctx, t, u, dusk=0.38)
    _cleared_ground(ctx, seed=1000)
    P2.science_machine(ctx, 300, 1295, s=1.75, t=t, seed=50)
    PDL.fire_pit(ctx, 620, 1340, s=2.0, t=t, lit=True, fuel=0.95, seed=10)
    if u >= 0.10:
        # Nồi được máy NHẢ ra máng rồi trượt/được đẩy về vị trí cạnh lửa (x810), đến nơi có vòng sáng
        pu = S.seg(u, 0.12, 0.62)
        px = S._lerp(430, 810, S.ease_out(pu))
        py = S._lerp(1280, 1325, S.ease_out(pu))
        PDL.crock_pot(ctx, px, py, s=1.9, t=t, state="idle", seed=20)
        if pu >= 0.99:
            _eject_ring(S, ctx, 810, 1290, S.seg(u, 0.62, 0.82))
        _pop(ctx, px, py - 210, S.seg(u, 0.14, 0.3), "Máy nhả nồi ra!", seed=69)
    if u < 0.12:
        _pop(ctx, 540, 1120, S.seg(u, 0.02, 0.12), "Thiếu 1 Cành!", col="red", seed=70)
        PR.twig(ctx, 560, 1352, 2.6, seed=71, t=t)
    # Vối: ở máy lúc đầu, rồi đi bên nồi đẩy về chỗ, cuối đứng cạnh nồi mừng
    if u < 0.62:
        pu = S.seg(u, 0.12, 0.62)
        vx = S._lerp(420, 700, S.ease_out(pu))
        wp = S.walk_pose(t * 1.1, x=vx, y=1290.0, s=3.82, facing=1, stride=0.9)
        wp["crouch"] = wp.get("crouch", 0.0) + 1.6
        S._backpack_back(ctx, vx, 1290.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
        S.RIG.draw(ctx, wp, expr="excited")
        S._backpack_strap(ctx, vx, 1290.0, 3.82, facing=1, seed=33)
    else:
        _voi(S, ctx, t, x=680.0, expr="excited", gp=1.0 - S.ease_io(S.seg(u, 0.62, 0.8)))
        _pop(ctx, 810, 1040, S.seg(u, 0.62, 0.85), "NỒI NẤU ĂN!", col="red_dk", seed=91)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.18)
    S.end_zoom(ctx)


# ================================================================ S08 — NẤU ĐẦU TIÊN (THỊT VIÊN)
def first_stew_eat(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.00 + 0.03 * u, 540, 1105)
    _day_bg(S, ctx, t, u, dusk=0.55)
    _cleared_ground(ctx)
    P2.science_machine(ctx, 280, 1295, s=1.7, t=t, seed=50)
    PDL.fire_pit(ctx, 600, 1340, s=2.0, t=t, lit=True, fuel=0.9, seed=10)
    done = u >= 0.72
    PDL.crock_pot(ctx, 790, 1325, s=1.9, t=t, state=("done" if done else "cooking"), seed=20)
    # Bảng Nồi LIỀN MẠCH ngay trên nồi: lượt 1 bỏ lộn xộn (đồ bay từ tay Vối vào nồi, ô đầy theo nhịp)
    # -> ra món lạ -> lượt 2 chọn lại đúng tổ hợp -> Thịt Viên no bụng. Bảng không ghi công thức, chỉ ô đồ + "?"
    if u < 0.52:
        _crock_panel(S, ctx, t, S.seg(u, 0.08, 0.34), slots=["frog", "berry", "twig", "frog"], result_txt=None)
    else:
        _crock_panel(S, ctx, t, S.seg(u, 0.54, 0.70), slots=["frog", "frog", "berry", "berry"], result_txt="Thịt Viên: no bụng!")
    for i in range(4):
        # nguyên liệu bay theo vòng cung từ tay Vối (x~540) vào miệng nồi (790,1240), đúng lúc ô tương ứng đầy
        base = 0.10 if u < 0.52 else 0.56
        ft = base + i * 0.055
        fu = S.seg(u, ft, ft + 0.045)
        if 0.02 < fu < 0.99:
            bx = S._lerp(540, 790, S.ease_out(fu)); by = S._lerp(1160, 1245, S.ease_out(fu)) - 70 * math.sin(math.pi * fu)
            colr = ("sage" if u < 0.52 and i in (0, 3) else "red" if i >= 2 or u >= 0.52 else "umber_dk")
            K.blob(ctx, bx, by, 13.0, K.mix(colr, "ink", 0.15), seed=1010 + i + (0 if u < 0.52 else 20), points=7, amp=1.6, alpha=0.95)
    if 0.36 <= u < 0.52:
        _pop(ctx, 560, 930, S.seg(u, 0.36, 0.50), "Món gì lạ vậy??", col="ink", seed=90)
        K.blob(ctx, 790, 1240, 34.0, K.mix("umber_dk", "sage_dk", 0.4), seed=1006, sx=1.3, sy=0.5, alpha=0.9)
    if done:
        PDL.dish_icon(ctx, 640, 1140 + 4 * math.sin(t * 3), s=1.6, dish="meatballs", seed=100)
        _eject_ring(S, ctx, 640, 1140, S.seg(u, 0.72, 0.92))
        _pop(ctx, 640, 1000, S.seg(u, 0.72, 0.95), "Thịt Viên! Đói hồi lên!", seed=72)
    _voi(S, ctx, t, x=430.0, expr="happy" if done else "hopeful", gp=S.bump(u, 0.75, 0.95))
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.18)
    S.end_zoom(ctx)


# ================================================================ S09 — CÁI BẪY KẸO ĐẮNG
def honey_taffy_trap(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    # CHIA 2 KHU RÕ RÀNG, camera PAN theo Vối (không nhảy cảnh):
    #  Khu nhà (máy/lửa/nồi) -> ĐI BỘ qua lối mòn (camera trượt phải, base lùi khỏi khung) -> RỪNG có tổ ong
    #  -> lấy mật -> ĐI NGƯỢC pan về nhà -> nấu kẹo. Tổ ong KHÔNG bao giờ nằm sau bếp.
    out = S.ease_io(S.seg(u, 0.10, 0.34)) * (1.0 - S.ease_io(S.seg(u, 0.66, 0.84)))
    cam_x = 540 + 430 * out
    S.begin_zoom(ctx, 1.03 + 0.02 * u, cam_x, 1105)
    _day_bg(S, ctx, t, u, dusk=0.62, night=0.35 * S.ease_io(S.seg(u, 0.45, 0.9)))
    _cleared_ground(ctx, seed=1000)
    # --- Khu nhà (trái, sẽ lùi khỏi khung khi camera pan sang rừng) ---
    P2.science_machine(ctx, 300, 1295, s=1.7, t=t, seed=50)
    PDL.fire_pit(ctx, 620, 1340, s=2.0, t=t, lit=True, fuel=0.95, seed=10)
    state = "burnt" if u >= 0.90 else "cooking"
    PDL.crock_pot(ctx, 810, 1325, s=1.9, t=t, state=state, seed=20)
    # --- Lối mòn + rừng tổ ong (phải xa, chỉ vào khung khi camera pan tới) ---
    K.blob(ctx, 1080, 1375, 300.0, K.mix("paper_sh", "umber_lt", 0.3), seed=1030, sx=1.3, sy=0.34, alpha=0.7)
    P2.pine_tree(ctx, 1180, 1275, s=2.1, seed=330, sway=0.3 * math.sin(t * 1.3))
    P2.pine_tree(ctx, 1020, 1295, s=1.8, seed=331, sway=0.25 * math.sin(t * 1.1))
    PDL.beehive(ctx, 1140, 1145, s=1.1, t=t, seed=80)
    if u >= 0.48:
        for i in range(4):
            got = u >= 0.50 + i * 0.05
            hx, hy = 1140 + (i - 1.5) * 26, 1235 + (i % 2) * 22
            if not got:
                K.blob(ctx, hx, hy, 15.0, K.mix("fire", "umber_lt", 0.35), seed=1010 + i, points=7, alpha=0.95)
    # Vối: ở bếp (0-0.10) -> ĐI BỘ ra rừng theo camera (0.10-0.42) -> cúi nhặt mật (0.42-0.66)
    #      -> ĐI NGƯỢC về use (0.66-0.84, camera pan về nhà) -> đứng cạnh nồi nấu kẹo (0.84-1)
    if u < 0.10:
        _voi(S, ctx, t, x=500.0, expr="hopeful", gp=S.ease_io(S.seg(u, 0.02, 0.09)))
    elif u < 0.42:
        wu = S.seg(u, 0.10, 0.42)
        vx = S._lerp(500.0, 1020.0, S.ease_io(wu))
        wp = S.walk_pose(t * 1.1, x=vx, y=1290.0, s=3.82, facing=1, stride=0.95)
        S._backpack_back(ctx, vx, 1290.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
        S.RIG.draw(ctx, wp, expr="hopeful")
        S._backpack_strap(ctx, vx, 1290.0, 3.82, facing=1, seed=33)
    elif u < 0.66:
        vx = 1020.0
        S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
        pp = pose(x=vx, y=1288.0, s=3.82, facing=1, crouch=4.4, lean=0.22, bob=0.4 * math.sin(t * 2.4),
                  head_tilt=0.18, gaze=(0.55, 0.35), foot_near=(5.0, 0.0), foot_far=(-5.0, 0.0),
                  hand_near=(15.0, -22.0), hand_far=(-3.0, -34.0), cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
        S.RIG.draw(ctx, pp, expr="excited")
        S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
    elif u < 0.84:
        wu = S.seg(u, 0.66, 0.84)
        vx = S._lerp(1020.0, 500.0, S.ease_io(wu))
        wp = S.walk_pose(t * 1.1, x=vx, y=1290.0, s=3.82, facing=-1, stride=0.95)
        S._backpack_back(ctx, vx, 1290.0, 3.82, facing=-1, s=1.84, seed=30, bob=0.0)
        S.RIG.draw(ctx, wp, expr="excited")
        S._backpack_strap(ctx, vx, 1290.0, 3.82, facing=-1, seed=33)
    else:
        _voi(S, ctx, t, x=500.0, expr="shock" if u > 0.93 else "excited", gp=S.bump(u, 0.93, 1.0))
    _crock_panel(S, ctx, t, S.seg(u, 0.86, 0.95), slots=["honey", "honey", "honey", "honey"], result_txt=None)
    for i in range(4):
        fu = S.seg(u, 0.87 + i * 0.018, 0.87 + i * 0.018 + 0.03)
        if 0.02 < fu < 0.99:
            bx = S._lerp(580, 790, S.ease_out(fu)); by = S._lerp(1170, 1245, S.ease_out(fu)) - 55 * math.sin(math.pi * fu)
            K.blob(ctx, bx, by, 14.0, K.mix("fire", "umber_lt", 0.35), seed=1020 + i, points=7, alpha=0.95)
    burst = S.seg(u, 0.92, 0.98)
    if u >= 0.93:
        PDL.dish_icon(ctx, 600, 1170, s=1.55, dish="taffy", seed=110)
        _eject_ring(S, ctx, 600, 1170, S.seg(u, 0.93, 1.0))
        _pop(ctx, 600, 1030, S.seg(u, 0.93, 1.0), "KẸO CỨNG −3 Máu!", col="red", seed=73)
    if burst > 0.02 and burst < 0.99:
        PV3.sfx_text(ctx, "BÙM!", 790, 1080, size=64, color="fire_lt", outline="ink", rot=-0.06, alpha=burst, seed=780)
    _pop(ctx, 1140, 960, S.seg(u, 0.44, 0.58), "Tổ ong hoang — mật kìa!", col="red_dk", seed=91)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.22)
    S.end_zoom(ctx)


# ================================================================ S10 — ĐÊM 4 KÌ BÍ
def night4_mystery(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 0.96 + 0.05 * u, 540, 1115)
    dawn = S.ease_io(S.seg(u, 0.88, 1.0))
    _day_bg(S, ctx, t, u, night=0.84 * (1.0 - 0.45 * dawn))
    _cleared_ground(ctx)
    # Lửa Trại Đá có THỜI GIAN SỬ DỤNG: nhiên liệu hao dần suốt đêm (flame nhỏ lại), Vối canh lửa
    fuel = 1.0 - 0.45 * u
    PDL.fire_pit(ctx, 620, 1340, s=2.0, t=t, lit=True, fuel=fuel, seed=10)
    PDL.crock_pot(ctx, 815, 1328, s=1.8, t=t, state="idle", seed=20)
    P2.science_machine(ctx, 300, 1298, s=1.75, t=t, seed=50)
    # thanh nhiên liệu lửa nhỏ phía trên bãi lửa
    fw = 150.0
    K.shape(ctx, [(620 - fw / 2, 1158), (620 + fw / 2, 1158), (620 + fw / 2, 1180), (620 - fw / 2, 1180)],
            K.mix("paper_lt", "ink", 0.15), "ink", 2.2, seed=1020, amp=0.5, fill_alpha=0.9, line_alpha=0.9, smooth=False)
    K.shape(ctx, [(620 - fw / 2 + 4, 1162), (620 - fw / 2 + 4 + (fw - 8) * fuel, 1162), (620 - fw / 2 + 4 + (fw - 8) * fuel, 1176), (620 - fw / 2 + 4, 1176)],
            K.mix("fire_dk", "fire", 0.4), None, 0, seed=1021, amp=0.4, fill_alpha=0.95, smooth=False)
    K.draw_text(ctx, "Lửa Đá", 620, 1142, K.FONT_SANS, 21, "paper_lt", "cm", alpha=0.95)
    _voi(S, ctx, t, x=400.0, expr="tired", crouch=3.4, gp=S.ease_io(S.seg(u, 0.3, 0.7)))
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _night_fire(S, ctx, t, lt, dur, fx=620.0, fy=1336.0, dawn=dawn)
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
    _cleared_ground(ctx, seed=1000)
    # Lửa trại đá sau một đêm: nhiên liệu còn rất ít, chỉ còn than hồng + khói (phải thêm củi mới cháy to)
    PDL.fire_pit(ctx, 620, 1340, s=2.0, t=t, lit=True, fuel=0.18, seed=10)
    PDL.crock_pot(ctx, 810, 1325, s=1.85, t=t, state="idle", seed=20)
    P2.science_machine(ctx, 300, 1295, s=1.8, t=t, seed=50)
    _voi(S, ctx, t, x=430.0, expr="hopeful")
    _garland_head(ctx, 430.0, 1288.0, t, seed=946)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _book(S, ctx, t, lt, title="NGÀY 5", lines=[("Chế Xẻng", "ink", 28), ("Trồng cây", "ink", 28), ("Hái hoa", "ink", 28)], flip_at=0.9)
    _rain(S, ctx, t, n=22, alpha=0.45)
    _pop(ctx, 620, 1180, S.seg(u, 0.15, 0.4), "Lửa sắp tắt — phải thêm củi!", col="red", seed=89)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S12 — MƯA: CHẾ XẺNG
def rain_shovel_craft(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.03 + 0.03 * u, 540, 1105)
    _day_bg(S, ctx, t, u, dusk=0.06)
    _cleared_ground(ctx)
    P2.science_machine(ctx, 300, 1295, s=1.85, t=t, seed=50)
    if u >= 0.45:
        # Xẻng (đồ sci1) được máy NHẢ ra máng trái kèm vòng sáng lan tỏa — như mọi đồ chế từ máy
        ex = S._lerp(190, 300, S.ease_out(S.seg(u, 0.45, 0.62)))
        _shovel_sprite(ctx, ex, 1210, -0.5, seed=850)
        _eject_ring(S, ctx, ex, 1210, S.seg(u, 0.48, 0.68))
        _pop(ctx, 300, 1010, S.seg(u, 0.48, 0.72), "XẺNG ĐẤT!", seed=75)
    shiver = 0.55 + 0.45 * math.sin(t * 24.0)
    _voi(S, ctx, t, x=430.0 + 2.2 * shiver, expr="worried", gp=S.ease_io(S.seg(u, 0.3, 0.6)) * 0.5 + 0.3 * shiver)
    _wet_shiver(S, ctx, t, 430.0, 1288.0, strength=0.85)
    _pop(ctx, 430, 1030, S.seg(u, 0.55, 0.85), "Ướt lạnh — run cả người!", col="ink_mist", seed=83)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _rain(S, ctx, t, n=34, alpha=0.65)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S13 — TRỒNG VƯỜN Ở TRẠI
def transplant_garden(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.04 - 0.02 * u, 540, 1105)
    _day_bg(S, ctx, t, u, dusk=0.08)
    # KHU VƯỜN RIÊNG bên trái trại (xa Lửa Đá x620): 2 luống đất trống đã cuốc sẵn, lối mòn nối sang nhà bên phải
    _cleared_ground(ctx, seed=1000)
    K.blob(ctx, 300, 1368, 120.0, K.mix("umber_dk", "ink", 0.25), seed=1001, sx=1.35, sy=0.42, alpha=0.95)
    K.blob(ctx, 520, 1372, 105.0, K.mix("umber_dk", "ink", 0.25), seed=1002, sx=1.35, sy=0.42, alpha=0.95)
    # bụi quả DẠI ngoài đồng (phải, ven lối mòn) — bản gốc để đào
    wild_x = 830.0
    if u < 0.30:
        # Vối đào gốc bụi quả dại bằng xẻng: cúi xúc, hố đất mở dần
        PDW2.berry_bush(ctx, wild_x, 1358, s=1.45, berries=True, seed=25)
        K.blob(ctx, wild_x, 1374, 46.0 * S.seg(u, 0.05, 0.28), K.mix("umber_dk", "ink", 0.3), seed=1003, sx=1.4, sy=0.42, alpha=0.9)
    # Vối: đào (0-0.3) -> bưng bụi quả đi bộ về vườn (0.3-0.62) -> đặt xuống luống, lấp đất vỗ phẳng (0.62-1)
    shiver = 0.5 + 0.5 * math.sin(t * 26.0)
    if u < 0.30:
        vx = wild_x - 120.0
        dig = S.bump(u, 0.06, 0.28)
        S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
        pp = pose(x=vx + 1.8 * shiver, y=1288.0, s=3.82, facing=1, crouch=2.8 + 3.2 * dig, lean=0.10 + 0.30 * dig,
                  bob=0.4 * math.sin(t * 2.4), head_tilt=0.12 + 0.2 * dig, gaze=(0.6, 0.4),
                  foot_near=(5.0, 0.0), foot_far=(-5.0, 0.0),
                  hand_near=(13.0 + 8.0 * dig, -28.0 + 12.0 * dig), hand_far=(5.0, -34.0),
                  cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
        anchors = S.RIG.draw(ctx, pp, expr="determined")
        S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
        _shovel_sprite(ctx, vx + 95, 1245 + 30 * dig, 0.55 + 0.25 * dig, seed=960)
        _pop(ctx, wild_x - 60, 1150, S.seg(u, 0.08, 0.28), "Đào bụi quả dại...", seed=84)
    elif u < 0.62:
        wu = S.seg(u, 0.30, 0.62)
        vx = S._lerp(wild_x - 120.0, 380.0, S.ease_io(wu))
        wp = S.walk_pose(t * 1.1, x=vx, y=1290.0, s=3.82, facing=-1, stride=0.95)
        wp["crouch"] = wp.get("crouch", 0.0) + 2.2
        S._backpack_back(ctx, vx, 1290.0, 3.82, facing=-1, s=1.84, seed=30, bob=0.0)
        S.RIG.draw(ctx, wp, expr="determined")
        S._backpack_strap(ctx, vx, 1290.0, 3.82, facing=-1, seed=33)
        # bưng cả bụi quả (còn nguyên gốc rễ đất) trước ngực
        PDW2.berry_bush(ctx, vx - 78, 1252, s=1.15, berries=True, seed=25)
        K.blob(ctx, vx - 78, 1296, 34.0, K.mix("umber_dk", "ink", 0.3), seed=1004, sx=1.3, sy=0.45, alpha=0.95)
        _pop(ctx, vx, 1050, S.seg(u, 0.34, 0.55), "Bưng về vườn trồng!", seed=85)
    else:
        vx = 380.0
        PDW2.berry_bush(ctx, 300, 1348, s=1.4, berries=True, seed=25)
        K.brush(ctx, [(392, 1300), (430, 1370)], 2.6, "ink", seed=1005, amp=0.8, alpha=0.6, pass2=False)
        pat = S.bump(u, 0.66, 0.96)
        S._backpack_back(ctx, vx, 1288.0, 3.82, facing=-1, s=1.84, seed=30, bob=0.0)
        pp = pose(x=vx, y=1288.0, s=3.82, facing=-1, crouch=3.4 + 2.8 * pat, lean=-0.06 - 0.24 * pat,
                  bob=0.4 * math.sin(t * 2.4), head_tilt=-0.10 - 0.18 * pat, gaze=(-0.4, 0.4),
                  foot_near=(5.0, 0.0), foot_far=(-5.0, 0.0),
                  hand_near=(-14.0 - 6.0 * pat, -30.0 + 10.0 * pat), hand_far=(-6.0, -36.0),
                  cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
        S.RIG.draw(ctx, pp, expr="happy" if u > 0.8 else "determined")
        S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=-1, seed=33)
        _pop(ctx, 300, 1130, S.seg(u, 0.68, 0.92), "Trồng xong! (chờ phân bò)", seed=76)
        if u > 0.62:
            _pop(ctx, vx + 60, 990, S.seg(u, 0.80, 0.98), "Lạnh... về lửa sưởi!", col="ink_mist", seed=86)
    _wet_shiver(S, ctx, t, vx, 1288.0, strength=0.9)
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
    PV3.tall_grass(ctx, 880, 1345, h=1.25, seed=331, t=t, n=6, alpha=0.95, tone=1, lean=-0.15)
    PV3.tall_grass(ctx, 1010, 1352, h=1.35, seed=332, t=t, n=6, alpha=0.95, tone=1, lean=0.15)
    rise = S.ease_io(S.seg(u, 0.22, 0.40))
    PDL2.tentacle(ctx, 560, 1332, s=1.7, t=t, rise=rise, seed=440)
    PDL2.tentacle(ctx, 700, 1344, s=1.35, t=t, rise=rise * 0.8, seed=441)
    if u >= 0.16:
        bob = 3.0 * math.sin(t * 2.2) * rise
        adv = 26.0 * S.ease_io(S.seg(u, 0.40, 0.62))
        _merm_dst(ctx, 920 - adv, 1318 + bob, s=1.55, t=t, facing=-1, seed=450)
        if u > 0.32:
            PV3.sfx_text(ctx, "GRR...", 920, 1010, size=44, color="sage_dk", outline="ink", rot=-0.04, alpha=S.seg(u, 0.32, 0.48), seed=460)
    # Vối đi vào (0-0.4) -> sững lại sợ hãi (0.4-0.58) -> QUAY ĐẦU CHẠY THẲNG về nhà bên trái (0.58-1)
    if u < 0.58:
        vx = 300.0 + 120.0 * S.ease_io(S.seg(u, 0.0, 0.35))
        _voi(S, ctx, t, x=vx, expr="scared" if rise > 0.4 else "worried", gp=S.ease_io(S.seg(u, 0.35, 0.55)))
        _garland_head(ctx, vx, 1288.0, t)
    else:
        ru = S.seg(u, 0.58, 1.0)
        vx = S._lerp(420.0, 30.0, S.ease_io(ru))
        wp = S.walk_pose(t * 1.9, x=vx, y=1290.0, s=3.82, facing=-1, stride=1.35)
        S._backpack_back(ctx, vx, 1290.0, 3.82, facing=-1, s=1.84, seed=30, bob=1.5 * math.sin(t * 9.0))
        S.RIG.draw(ctx, wp, expr="scared")
        S._backpack_strap(ctx, vx, 1290.0, 3.82, facing=-1, seed=33)
        _garland_head(ctx, vx, 1290.0, t)
        for k in range(3):
            ph = (t * 2.2 + k * 0.33) % 1.0
            K.blob(ctx, vx + 40 + ph * 90, 1360, 9.0 * (1.0 - ph), "paper_sh", seed=1010 + k, alpha=0.5 * (1.0 - ph), sx=1.4, sy=0.7)
    _pop(ctx, 640, 1080, S.seg(u, 0.35, 0.58), "Xúc Tu & Người Cá!", col="red", seed=78)
    if u > 0.60:
        _pop(ctx, 300, 960, S.seg(u, 0.62, 0.9), "Chạy về nhà đã!", col="red", seed=87)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    _rain(S, ctx, t, n=14, alpha=0.35)
    S.vignette(ctx, 0.18)
    S.end_zoom(ctx)


# ================================================================ S16 — GÀ TÂY RANH QUA VƯỜN
def gobbler_garden(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.03 + 0.03 * u, 540, 1105)
    _day_bg(S, ctx, t, u, dusk=0.45)
    _cleared_ground(ctx, seed=1000)
    # vườn riêng bên trái trại (đã trồng ở shot trước)
    K.blob(ctx, 300, 1368, 120.0, K.mix("umber_dk", "ink", 0.25), seed=1001, sx=1.35, sy=0.42, alpha=0.95)
    PDW2.berry_bush(ctx, 300, 1348, s=1.4, berries=True, seed=25)
    gx = 820.0 - 330.0 * S.ease_io(S.seg(u, 0.30, 0.90))
    PDL2.gobbler(ctx, gx, 1340, s=1.7, t=t, facing=-1, seed=420)
    if u < 0.30:
        # Vối chạy hụt hơi từ đầm lầy về tới vườn lúc chiều muộn, chống gối thở
        vx = S._lerp(90.0, 430.0, S.ease_out(S.seg(u, 0.0, 0.22)))
        pant = S.seg(u, 0.22, 0.30)
        S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
        pp = pose(x=vx, y=1288.0, s=3.82, facing=1, crouch=3.2 + 2.6 * pant, lean=0.16 + 0.22 * pant,
                  bob=1.8 * math.sin(t * 11.0) * pant, head_tilt=0.15, gaze=(0.7, 0.3),
                  foot_near=(5.0, 0.0), foot_far=(-5.0, 0.0),
                  hand_near=(12.0, -22.0 - 10.0 * pant), hand_far=(-3.0, -34.0),
                  cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
        S.RIG.draw(ctx, pp, expr="scared")
        S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
        _garland_head(ctx, vx, 1288.0, t)
        _pop(ctx, vx, 1000, S.seg(u, 0.05, 0.28), "Phù... về tới nhà rồi!", col="ink", seed=88)
    else:
        _voi(S, ctx, t, x=430.0, expr="determined", gp=S.bump(u, 0.35, 0.85))
        _garland_head(ctx, 430.0, 1288.0, t)
        _pop(ctx, gx, 1180, S.seg(u, 0.40, 0.65), "Gà Tây Ranh!", seed=79)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.18)
    S.end_zoom(ctx)


# ================================================================ S17 — CHẠNG VẠNG: NỒI HỨNG NƯỚC MƯA
def dusk_prep_rainpot(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.03 + 0.02 * u, 540, 1105)
    _day_bg(S, ctx, t, u, dusk=0.72, night=0.25 * S.ease_io(S.seg(u, 0.6, 1.0)))
    _cleared_ground(ctx, seed=1000)
    P2.science_machine(ctx, 300, 1295, s=1.8, t=t, seed=50)
    # Lửa Đá lúc đầu lụn (fuel thấp), Vối thêm củi ở u~0.5 -> bùng lại đủ cháy qua đêm
    fuel = 0.22 + 0.73 * S.ease_io(S.seg(u, 0.48, 0.62))
    PDL.fire_pit(ctx, 620, 1340, s=2.0, t=t, lit=True, fuel=fuel, seed=10)
    PDL.crock_pot(ctx, 810, 1325, s=1.85, t=t, state="idle", seed=20)
    K.blob(ctx, 810, 1252, 50.0, K.mix("paper_lt", "ink_mist", 0.3), seed=880, sx=1.4, sy=0.30, alpha=0.75)
    if u >= 0.50:
        P2.pine_log(ctx, 668, 1330, 1.0, ang=0.25, seed=12)
        P2.pine_log(ctx, 690, 1342, 0.95, ang=-0.3, seed=13)
        _eject_ring(S, ctx, 620, 1300, S.seg(u, 0.52, 0.72))
    warm_k = S.ease_io(S.seg(u, 0.55, 0.85))
    _voi(S, ctx, t, x=460.0, expr="relieved" if warm_k > 0.4 else "worried", gp=warm_k)
    _garland_head(ctx, 460.0, 1288.0, t, seed=946)
    if warm_k > 0.05:
        for k in range(2):
            uu = (t * 0.45 + k * 0.5) % 1.0
            PV3.smoke(ctx, 460, 1130, u=uu, seed=885 + k * 7, s=0.8, alpha=0.35 * warm_k, n=3)
        _wet_shiver(S, ctx, t, 460.0, 1288.0, strength=0.45 * (1.0 - warm_k))
        _pop(ctx, 460, 980, S.seg(u, 0.62, 0.92), "Sưởi ấm đã...", col="red_dk", seed=86)
    _pop(ctx, 810, 1080, S.seg(u, 0.30, 0.55), "Nồi hứng nước mưa…", seed=80)
    _pop(ctx, 620, 1130, S.seg(u, 0.52, 0.75), "Thêm củi: lửa đủ qua đêm!", col="red_dk", seed=90)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.20)
    S.end_zoom(ctx)


# ================================================================ S18 — ĐÊM 5: TIẾNG HÚ XA
def night5_howl(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.03 + 0.02 * u, 540, 1105)
    dawn = S.ease_io(S.seg(u, 0.88, 1.0))
    _day_bg(S, ctx, t, u, night=0.88 * (1.0 - 0.45 * dawn))
    PDL.fire_pit(ctx, 620, 1340, s=2.0, t=t, lit=True, fuel=0.95 - 0.42 * u, seed=10)
    PDL.crock_pot(ctx, 810, 1325, s=1.85, t=t, state="idle", seed=20)
    _voi(S, ctx, t, x=430.0, expr="scared", crouch=3.6, gp=S.ease_io(S.seg(u, 0.25, 0.5)))
    # vòng hoa trên đầu trong đêm
    _garland_head(ctx, 430.0, 1288.0, t, seed=940)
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
        ("Ngày 6: TIẾNG HÚ", "red_dk", 27), ("Trăng Rằm: còn 6 ngày", "ink", 22)], flip_at=0.7)
    S.vignette(ctx, 0.24, col=(0.08, 0.07, 0.12))
    S.end_zoom(ctx)


# ================================================================ S20 — BÌNH MINH: BASE V1
def base_dawn_home(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.10 - 0.10 * u, 540, 1120)
    _day_bg(S, ctx, t, u, dusk=0.04)
    _cleared_ground(ctx, seed=1000)
    P2.science_machine(ctx, 300, 1295, s=1.8, t=t, seed=50)
    PDL.fire_pit(ctx, 620, 1340, s=2.0, t=t, lit=True, fuel=0.45, seed=10)
    PDL.crock_pot(ctx, 810, 1325, s=1.85, t=t, state="idle", seed=20)
    # vườn riêng bên trái (đã trồng bụi quả ở Ngày 5)
    K.blob(ctx, 300, 1368, 110.0, K.mix("umber_dk", "ink", 0.25), seed=1001, sx=1.35, sy=0.42, alpha=0.9)
    PDW2.berry_bush(ctx, 300, 1348, s=1.35, berries=True, seed=25)
    PR.twig(ctx, 170, 1366, 2.2, seed=860, t=t)
    _voi(S, ctx, t, x=520.0, expr="happy")
    _garland_head(ctx, 520.0, 1288.0, t, seed=946)
    _pop(ctx, 540, 940, S.seg(u, 0.5, 0.8), "Base của Vối!", col="ink", seed=82)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.14)
    S.end_zoom(ctx)


def _cover(S, ctx, lt, dur, t, title, sub):
    """Ảnh bìa dọc phủ kín 1080x1920 (0.25s cuối Short) để chọn thumbnail trong app YouTube."""
    ctx.save()
    ctx.set_source_rgb(0.93, 0.89, 0.80)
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

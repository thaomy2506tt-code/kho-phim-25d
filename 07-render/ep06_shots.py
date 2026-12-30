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
from ep03_shots import (_pill, _pop, _day_bg, _voi, _book_mission_standard, _cleared_ground,
                        _eject_ring, _night_fire, _shadow_peek, _garland_head, _wet_shiver, _cover)

TAU = math.tau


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


def _logsuit_on(S, ctx, vx, vy, t, cracked=0.0):
    """Giáp Gỗ mặc trên thân Vối (sau khi vẽ RIG): các thanh gỗ dọc ngực + đai thừng."""
    for k in range(4):
        gx = vx - 34 + k * 24 + 3 * math.sin(t * 2.0 + k)
        K.brush(ctx, [(gx, vy - 218), (gx + 5, vy - 92)], 13.0, K.mix("umber", "ink", 0.25 + cracked * 0.3), seed=1100 + k, amp=1.2, pass2=False)
        K.brush(ctx, [(gx, vy - 218), (gx + 5, vy - 92)], 7.0, K.mix("umber_lt", "umber", 0.3), seed=1110 + k, amp=1.0, alpha=0.8, pass2=False)
    K.brush(ctx, [(vx - 52, vy - 150), (vx + 54, vy - 142)], 7.0, K.mix("paper_sh", "umber", 0.4), seed=1120, amp=1.0, pass2=False)


# ================================================================ S01 — SÁNG NGÀY 6: SỔ CHUẨN TẬP 2
def dawn_book_warn(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.02 + 0.02 * u, 540, 1105)
    _day_bg(S, ctx, t, u, dusk=0.06)
    _cleared_ground(ctx, seed=1000)
    P2.science_machine(ctx, 300, 1295, s=1.8, t=t, seed=50)
    PDL.fire_pit(ctx, 620, 1340, s=2.0, t=t, lit=True, fuel=0.25, seed=10)
    PDL.crock_pot(ctx, 810, 1325, s=1.85, t=t, state="idle", seed=20)
    # Vối đứng TRÁI nhìn sổ bên phải (đúng bố cục Tập 2)
    vx = 170.0
    wake = S.ease_io(S.seg(u, 0.15, 0.45))
    S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
    pp = pose(x=vx, y=1288.0, s=3.82, facing=1, crouch=5.5 - 4.6 * wake, lean=0.22 - 0.14 * wake,
              bob=0.4 * math.sin(t * 2.3), head_tilt=0.06, gaze=(0.78, -0.05),
              foot_near=(5.0, 0.0), foot_far=(-5.0, 0.0),
              hand_near=(10.0 + 5.0 * wake, -36.0 - 6.0 * wake), hand_far=(-3.0, -36.0),
              cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
    S.RIG.draw(ctx, pp, expr="tired" if wake < 0.6 else "tense")
    S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
    _book_mission_standard(S, ctx, t, lt, mission="Chế Giáp Gỗ · Giáo", ingredients="8 Gỗ · 2 Dây Thừng · 1 Đá Lửa",
                           goal="Tiếng hú tối nay!", item_kind="fire_pit", item_label="GIÁP GỖ")
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S02 — CHẶT GỖ: RÌU CŨ GÃY, GHÉP RÌU MỚI, ĐỐN 2 CÂY
def chop_logs(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.02 + 0.02 * u, 540, 1105)
    _day_bg(S, ctx, t, u, dusk=0.08)
    # cây thông bị đốn (pha 2) ngã dần khi đủ gỗ
    fall = S.seg(u, 0.62, 0.78)
    P2.pine_tree(ctx, 800, 1290, s=2.2, seed=301, sway=0.3 * math.sin(t * 1.3))
    if fall > 0.02:
        for i in range(3):
            P2.pine_log(ctx, 700 + i * 90, 1362, 1.1, ang=0.2 * i, seed=12 + i)
    # rìu cũ gãy ở u~0.35 (nửa rìu rơi), ghép mới ở 0.5
    broke = u >= 0.35
    chop = S.bump(u, 0.08, 0.30) + S.bump(u, 0.55, 0.62) + S.bump(u, 0.68, 0.76) + S.bump(u, 0.84, 0.92)
    vx = 430.0 + 160.0 * S.ease_io(S.seg(u, 0.5, 0.6))
    S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
    pp = pose(x=vx, y=1288.0, s=3.82, facing=1, crouch=3.0 + 3.0 * chop, lean=0.08 + 0.28 * chop,
              bob=-1.8 * chop + 0.4 * math.sin(t * 2.4), head_tilt=0.10 + 0.16 * chop, gaze=(0.65, 0.28),
              foot_near=(6.0, 0.0), foot_far=(-6.0, 0.0),
              hand_near=(15.0 + 7.0 * chop, -28.0 - 15.0 * chop), hand_far=(9.0 + 6.0 * chop, -36.0 - 12.0 * chop),
              cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
    anchors = S.RIG.draw(ctx, pp, expr="shock" if 0.35 < u < 0.48 else "determined")
    S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
    if not broke:
        S._tool_in_hand(ctx, anchors, kind="axe", ang=0.85 + 0.7 * chop, ts=2.3, seed=14, broken=False)
    elif u < 0.52:
        P2.axe(ctx, vx + 120, 1348, s=1.6, ang=0.7, broken=True, seed=15)
        _pop(ctx, vx + 120, 1180, S.seg(u, 0.36, 0.52), "Rìu cũ gãy!", col="red", seed=1200)
    else:
        S._tool_in_hand(ctx, anchors, kind="axe", ang=0.85 + 0.7 * chop, ts=2.3, seed=16, broken=False)
    _pop(ctx, 760, 1120, S.seg(u, 0.86, 0.99), "+8 Gỗ — đủ giáp!", seed=1201)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S03 — CHẾ GIÁO TẠI MÁY (nhả ra kèm vòng sáng)
def craft_spear(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.03 + 0.02 * u, 540, 1105)
    _day_bg(S, ctx, t, u, dusk=0.12)
    _cleared_ground(ctx, seed=1000)
    MX = 430.0
    P2.science_machine(ctx, MX, 1295, s=1.95, t=t, seed=50)
    gear_k = S.ease_io(S.seg(u, 0.15, 0.3)) * (1.0 - S.ease_io(S.seg(u, 0.8, 0.95)))
    if gear_k > 0.03:
        S._sparkle_twinkle(ctx, t, MX, 1130, 90, 3, 16, 66, alpha=0.7 * gear_k)
    # nguyên liệu trượt vào máy: 2 cành + dây thừng + đá lửa bay vào máng
    for i, (gx, gy) in enumerate(((250, 1340), (300, 1355), (250, 1310), (340, 1330))):
        fu = S.seg(u, 0.08 + i * 0.06, 0.22 + i * 0.06)
        if fu < 0.99:
            ix = S._lerp(gx, MX - 110, S.ease_out(fu)); iy = S._lerp(gy, 1240, S.ease_out(fu))
            PR.twig(ctx, ix, iy, 2.2, seed=1210 + i, t=t)
    if u >= 0.48:
        eu = S.seg(u, 0.48, 0.66)
        ex = S._lerp(MX - 120, MX + 130, S.ease_out(eu))
        PDG.spear(ctx, ex, 1210, s=1.7, ang=-0.9, seed=700)
        _eject_ring(S, ctx, ex, 1210, S.seg(u, 0.50, 0.72))
    vx = 640.0
    S._backpack_back(ctx, vx, 1288.0, 3.82, facing=-1, s=1.84, seed=30, bob=0.0)
    pp = pose(x=vx, y=1288.0, s=3.82, facing=-1, crouch=3.2, lean=-0.06, bob=0.4 * math.sin(t * 2.4),
              head_tilt=-0.05, gaze=(-0.7, 0.1), foot_near=(5.0, 0.0), foot_far=(-5.0, 0.0),
              hand_near=(-14.0, -42.0), hand_far=(-6.0, -38.0),
              cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
    anchors = S.RIG.draw(ctx, pp, expr="hopeful" if u < 0.48 else "excited")
    S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=-1, seed=33)
    if u >= 0.66:
        PDG.spear(ctx, vx - 60, 1180, s=1.5, ang=0.85, seed=701)
    _pop(ctx, MX + 130, 1020, S.seg(u, 0.55, 0.8), "GIÁO GỖ!", col="red_dk", seed=1202)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S04 — CHẾ + MẶC GIÁP GỖ TẠI MÁY
def craft_logsuit(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.03 + 0.02 * u, 540, 1105)
    _day_bg(S, ctx, t, u, dusk=0.18)
    _cleared_ground(ctx, seed=1000)
    MX = 430.0
    P2.science_machine(ctx, MX, 1295, s=1.95, t=t, seed=50)
    if u >= 0.45:
        eu = S.seg(u, 0.45, 0.62)
        ex = S._lerp(MX - 110, MX + 120, S.ease_out(eu))
        PDL.log_suit(ctx, ex, 1225, s=1.55, seed=110)
        _eject_ring(S, ctx, ex, 1225, S.seg(u, 0.48, 0.70))
    vx = 650.0
    S._backpack_back(ctx, vx, 1288.0, 3.82, facing=-1, s=1.84, seed=30, bob=0.0)
    arm = S.bump(u, 0.30, 0.45)
    pp = pose(x=vx, y=1288.0, s=3.82, facing=-1, crouch=3.0, lean=-0.04, bob=0.4 * math.sin(t * 2.4),
              head_tilt=-0.04, gaze=(-0.7, 0.1), foot_near=(5.0, 0.0), foot_far=(-5.0, 0.0),
              hand_near=(-13.0 - 6.0 * arm, -38.0 - 10.0 * arm), hand_far=(-6.0, -38.0),
              cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
    S.RIG.draw(ctx, pp, expr="hopeful" if u < 0.5 else "determined")
    if u >= 0.62:
        _logsuit_on(S, ctx, vx, 1288.0, t)
    S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=-1, seed=33)
    _pop(ctx, MX + 120, 1020, S.seg(u, 0.55, 0.8), "GIÁP GỖ — mặc vào!", seed=1203)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.16)
    S.end_zoom(ctx)


# ================================================================ S05 — CHÓ SĂN TẤN CÔNG (camera pan theo từ rừng)
def hound_attack(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    pan = S.ease_io(S.seg(u, 0.05, 0.40)) * (1.0 - S.ease_io(S.seg(u, 0.80, 0.98)))
    S.begin_zoom(ctx, 1.03, 540 + 260 * pan, 1105)
    _day_bg(S, ctx, t, u, dusk=0.65, night=0.30 * S.ease_io(S.seg(u, 0.5, 0.9)))
    _cleared_ground(ctx, seed=1000)
    P2.science_machine(ctx, 300, 1295, s=1.8, t=t, seed=50)
    fuel = 0.85 - 0.2 * u
    PDL.fire_pit(ctx, 620, 1340, s=2.0, t=t, lit=True, fuel=fuel, seed=10)
    PDL.crock_pot(ctx, 810, 1325, s=1.85, t=t, state="idle", seed=20)
    P2.pine_tree(ctx, 1050, 1285, s=2.0, seed=330, sway=0.3 * math.sin(t * 1.3))
    # Chó săn lao từ rừng vào (world x 1150 -> 700), con thứ 2 thấp hơn sau
    fight = S.seg(u, 0.42, 0.55)
    hx1 = S._lerp(1150, 760, S.ease_out(S.seg(u, 0.12, 0.42)))
    lunge1 = 26.0 * S.bump(u, 0.45, 0.62) - 120.0 * S.ease_io(S.seg(u, 0.78, 0.92))
    PDL.hound(ctx, hx1, 1345, s=1.85, t=t, facing=-1, lunge=lunge1, seed=190)
    hx2 = S._lerp(1280, 880, S.ease_out(S.seg(u, 0.30, 0.58)))
    lunge2 = 20.0 * S.bump(u, 0.60, 0.74) - 160.0 * S.ease_io(S.seg(u, 0.85, 1.0))
    PDL.hound(ctx, hx2, 1360, s=1.7, t=t, facing=-1, lunge=lunge2, seed=191)
    # Vối mặc giáp cầm giáo chống trả cạnh lửa
    vx = 430.0
    thrust = S.bump(u, 0.48, 0.62) + S.bump(u, 0.68, 0.82)
    S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
    pp = pose(x=vx, y=1288.0, s=3.82, facing=1, crouch=3.4 + 1.4 * thrust, lean=0.10 + 0.22 * thrust,
              bob=-1.6 * thrust + 0.4 * math.sin(t * 2.4), head_tilt=0.06, gaze=(0.72, 0.18),
              foot_near=(7.0, 0.0), foot_far=(-7.0, 0.0),
              hand_near=(16.0 + 9.0 * thrust, -34.0 - 8.0 * thrust), hand_far=(10.0 + 7.0 * thrust, -40.0 - 6.0 * thrust),
              cloak=-0.4 * math.sin(t * 1.8), hair=-0.25 * math.sin(t * 2.0))
    anchors = S.RIG.draw(ctx, pp, expr="scared" if u < 0.42 else "determined")
    _logsuit_on(S, ctx, vx, 1288.0, t, cracked=S.seg(u, 0.55, 0.9))
    S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
    PDG.spear(ctx, vx + 105 + 30 * thrust, 1160, s=1.6, ang=1.15 + 0.3 * thrust, seed=702)
    if u >= 0.80:
        K.blob(ctx, 760, 1372, 13.0, "paper_lt", seed=1250, points=6, amp=1.5, alpha=0.95)
        _pop(ctx, 760, 1210, S.seg(u, 0.82, 0.98), "Răng Chó Săn!", seed=1251)
    if u > 0.15:
        PV3.sfx_text(ctx, "HÚÜ!", 1000, 1020, size=52, color="paper_lt", outline="ink", rot=-0.05,
                     alpha=S.seg(u, 0.15, 0.3) * (1.0 - S.seg(u, 0.6, 0.85)), seed=1252)
    _pop(ctx, vx, 990, S.seg(u, 0.45, 0.65), "Máu tụt — giáp đỡ đòn!", col="red", seed=1253)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.20)
    S.end_zoom(ctx)


# ================================================================ S06 — ĐÊM: RA HANG NHỆN (đuốc 75s)
def spider_raid(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    pan = S.ease_io(S.seg(u, 0.05, 0.35))
    S.begin_zoom(ctx, 1.02, 540 + 430 * pan, 1105)
    _day_bg(S, ctx, t, u, night=0.85)
    S._moon_stars(ctx, t, alpha=0.9, cx=826.0, cy=298.0)
    PDW2.spider_den(ctx, 1050, 1320, s=1.9, tier=2, seed=820)
    P2.pine_tree(ctx, 760, 1280, s=1.9, seed=340, sway=0.2 * math.sin(t * 1.2))
    # 2 nhện dụ lẻ: con đầu ra trước, con hai thấp sau
    s1x = S._lerp(980, 800, S.ease_io(S.seg(u, 0.45, 0.62)))
    PDB.spider_mob(ctx, s1x, 1348, s=1.5, t=t, seed=230)
    s2x = S._lerp(1100, 930, S.ease_io(S.seg(u, 0.62, 0.78)))
    PDB.spider_mob(ctx, s2x, 1358, s=1.4, t=t, seed=231)
    torch_on = u >= 0.08
    vx = S._lerp(350.0, 660.0, S.ease_io(S.seg(u, 0.05, 0.40)))
    S._backpack_back(ctx, vx, 1288.0, 3.82, facing=1, s=1.84, seed=30, bob=0.0)
    thrust = S.bump(u, 0.52, 0.66)
    pp = pose(x=vx, y=1288.0, s=3.82, facing=1, crouch=3.2 + 1.2 * thrust, lean=0.08 + 0.18 * thrust,
              bob=0.4 * math.sin(t * 2.4), head_tilt=0.05, gaze=(0.7, 0.2),
              foot_near=(6.0, 0.0), foot_far=(-6.0, 0.0),
              hand_near=(8.0, -52.0), hand_far=(13.0 + 8.0 * thrust, -34.0 - 6.0 * thrust),
              cloak=-0.3 * math.sin(t * 1.8), hair=-0.2 * math.sin(t * 2.0))
    anchors = S.RIG.draw(ctx, pp, expr="tense" if u < 0.5 else "determined")
    _logsuit_on(S, ctx, vx, 1288.0, t, cracked=0.6)
    S._backpack_strap(ctx, vx, 1288.0, 3.82, facing=1, seed=33)
    if torch_on:
        _torch_in_hand(S, ctx, anchors, t, ang=0.5)
    PDG.spear(ctx, vx + 95 + 26 * thrust, 1170, s=1.5, ang=1.1 + 0.3 * thrust, seed=703)
    if u >= 0.70:
        K.blob(ctx, 790, 1368, 16.0, K.mix("red_dk", "ink", 0.2), seed=1260, points=8, alpha=0.95)
        _pop(ctx, 790, 1210, S.seg(u, 0.72, 0.9), "Hạch Nhện!", seed=1261)
    _night_fire(S, ctx, t, lt, dur, fx=vx + 150, fy=1290.0)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.24, col=(0.08, 0.07, 0.12))
    S.end_zoom(ctx)


# ================================================================ S07 — VỀ NHÀ: ĐUỐC BÉN NỒI
def torch_home(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.03, 540, 1105)
    _day_bg(S, ctx, t, u, night=0.85)
    _cleared_ground(ctx, seed=1000)
    P2.science_machine(ctx, 300, 1295, s=1.8, t=t, seed=50)
    burn = S.ease_io(S.seg(u, 0.45, 0.62))
    PDL.fire_pit(ctx, 620, 1340, s=2.0, t=t, lit=True, fuel=0.35, seed=10)
    PDL.crock_pot(ctx, 810, 1325, s=1.85, t=t, state="burnt" if burn > 0.4 else "idle", seed=20)
    if burn > 0.03:
        K.glow(ctx, 810, 1240, 260 * burn, "fire_lt", 0.4 * burn, additive=True)
        for k in range(2):
            uu = (t * 0.5 + k * 0.5) % 1.0
            PV3.smoke(ctx, 810, 1180, u=uu, seed=1270 + k * 7, s=1.3, alpha=0.5 * burn, n=4)
        PV3.sfx_text(ctx, "BÙM!", 810, 1050, size=64, color="fire_lt", outline="ink", rot=-0.06, alpha=burn, seed=1275)
    vx = 520.0 + 30.0 * S.bump(u, 0.62, 0.9)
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
    _pop(ctx, 810, 980, S.seg(u, 0.55, 0.8), "Đuốc bén nồi rồi!", col="red", seed=1276)
    _night_fire(S, ctx, t, lt, dur, fx=620.0, fy=1336.0)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.24, col=(0.08, 0.07, 0.12))
    S.end_zoom(ctx)


# ================================================================ S08 — BÌNH MINH: NỒI CHÁY DỞ + CẢNH BÁO NGÀY 7
def dawn_aftermath(S, ctx, lt, dur, t):
    u = S.clamp(lt / max(0.01, dur))
    S.begin_zoom(ctx, 1.04 - 0.03 * u, 540, 1100)
    _day_bg(S, ctx, t, u, dusk=0.06)
    _cleared_ground(ctx, seed=1000)
    P2.science_machine(ctx, 300, 1295, s=1.8, t=t, seed=50)
    PDL.fire_pit(ctx, 620, 1340, s=2.0, t=t, lit=True, fuel=0.3, seed=10)
    PDL.crock_pot(ctx, 810, 1325, s=1.85, t=t, state="burnt", seed=20)
    _voi(S, ctx, t, x=500.0, expr="tired", crouch=4.2)
    _book_mission_standard(S, ctx, t, lt, mission="Ngày 7: Dựng lại nồi", ingredients="Đá Cắt · Than · Cành",
                           goal="Tránh Tê Giác Máy!", item_kind="crock", item_label="NỒI MỚI", flip_at=1.2)
    _pop(ctx, 810, 1150, S.seg(u, 0.15, 0.4), "Nồi cháy dở... mai+dựng lại!", seed=1280)
    S._front_grass(ctx, t, 1508, 1.12, 99, 2, 8)
    S.vignette(ctx, 0.14)
    S.end_zoom(ctx)


def cover_card_ep06(S, ctx, lt, dur, t):
    _cover(S, ctx, lt, dur, t, "NGÀY 6", "Chó Săn Đầu Tiên & Nồi Cháy")

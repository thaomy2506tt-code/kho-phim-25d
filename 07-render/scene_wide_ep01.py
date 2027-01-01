# -*- coding: utf-8 -*-
"""scene_wide_ep01.py — TẬP 1 BẢN NGANG (1920x1080): Ngày 1-5 theo DEWEY/BroNub, dựng lại từ dịch ngược.

Mục đích đợt này (gate duyệt): khung ngang 16:9 đúng ngôn ngữ YouTube gốc (gameplay DST),
HUD ngang (thẻ ngày góc trái-trên, 4 chỉ số góc phải-trên nhỏ gọn, phụ đề đáy giữa),
4 cảnh mẫu Ngày 1/2/4/5 tái dùng rig Vối + props dùng chung + nâng cấp nhìn (gradient trời,
bóng tiếp đất, rim light, lo lắng). Chưa phải timeline/audio full — chờ duyệt khung rồi mới làm tiếp.
Cách dùng: python3 scene_wide_ep01.py <out_still.png> <shot> [t] | --clip <outdir> <shot> <t0> <t1>
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for sub in ("03-nhan-vat", "04-props", "05-bo-canh"):
    p = os.path.join(ROOT, sub)
    if p not in sys.path:
        sys.path.insert(0, p)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import cairo
import inkcore as K
import props as PR
import props_v3 as PV3
import props_ep02 as P2
import props_dst_lib as PDL
import bo_canh as BC
import flora_muc as FM
from voi import Voi, pose

W, H = 1920, 1080
GY = 790.0            # đường đất nơi chân nhân vật đứng
HORIZON = 430.0
RIG = Voi()
GRADE = BC.grade


def _voi_w(ctx, t, x, y=GY, expr="hopeful", facing=1, gp=0.0, walk_ph=None, bend=False):
    """Vối bản ngang: bóng tiếp đất + rim light + lo lắng (áp cùng nâng cấp Tập 06)."""
    worried = expr in ("worried", "scared", "tense")
    K.blob(ctx, x + 6, y + 16, 74.0, K.mix("ink", "umber_dk", 0.35), seed=3100, sx=1.35, sy=0.30, alpha=0.34)
    K.blob(ctx, x + 6, y + 13, 46.0, K.mix("ink", "umber_dk", 0.4), seed=3101, sx=1.3, sy=0.28, alpha=0.30)
    if walk_ph is not None:
        # KHUNG ĐI MƯỢT: chu trình sin mượt (tăng-giảm tốc quãng đường), bước chân nhấc theo pha,
        # tay đánh ngược pha chân, người dập nhịp 2× tần số + squash/stretch nhẹ -> hết cảm giác giật cục
        sw = math.sin(walk_ph)
        ph2 = 0.5 - 0.5 * math.cos(2.0 * walk_ph)
        bob = -5.2 * ph2 - 1.0
        foot_n = (3.4 + 12.0 * sw, -6.0 * max(0.0, sw))
        foot_f = (-2.8 - 12.0 * sw, -6.0 * max(0.0, -sw))
        hand_n = (10.0 - 14.0 * sw, -38.0 + 3.0 * ph2)
        hand_f = (-3.0 + 14.0 * sw, -36.0 + 3.0 * ph2)
        lean = 0.22
        sq = 1.0 + 0.035 * math.cos(2.0 * walk_ph)
        cloak_sw = -0.8 * sw
        hair_sw = -0.35 * math.sin(walk_ph + 0.6)
    elif bend:
        sq, cloak_sw, hair_sw = 1.0, -0.2, 0.0
    else:
        sq, cloak_sw, hair_sw = 1.0, -0.4 * math.sin(t * 1.9), -0.2 * math.sin(t * 2.1)
    if walk_ph is not None or bend:
        pass
    if walk_ph is None and not bend:
        # CÚI NHẶT đúng món dưới chân: gập người, tay với chạm đất ngay trước mũi chân (tay ~ mặt đất)
        bob = -7.0
        foot_n, foot_f = (5.0, 0.0), (-4.5, 0.0)
        hand_n = (17.0, -3.0)
        hand_f = (-7.0, -16.0)
        lean = 0.42
    else:
        bob = 0.5 * math.sin(t * 2.4) - 1.4 * gp
        foot_n, foot_f = (3.4, 0.0), (-2.8, 0.0)
        hand_n = (10.0 + 4.0 * gp, -38.0 - 6.0 * gp)
        hand_f = (-3.0, -36.0)
        lean = 0.03 - 0.05 * gp
    gaze_x = 0.55 + (0.30 * math.sin(t * 0.7) if worried else 0.0)
    pp = pose(x=x, y=y, s=3.55, facing=facing, crouch=2.6 + (0.9 if worried else 0.0) + (5.0 if bend else 0.0), lean=lean,
              bob=bob, head_tilt=-0.03 + (0.07 * math.sin(t * 0.9) if worried else 0.0),
              sw=sq, sh=2.0 - sq,
              gaze=(gaze_x, 0.10), foot_near=foot_n, foot_far=foot_f,
              hand_near=hand_n, hand_far=hand_f,
              cloak=cloak_sw, hair=hair_sw - (0.35 if worried else 0.0))
    anchors = RIG.draw(ctx, pp, expr=expr)
    K.brush(ctx, [(x - 52, y - 228), (x - 18, y - 258), (x + 26, y - 248)], 5.0, "paper_lt", seed=3102, amp=1.2, alpha=0.50, pass2=False)
    return anchors


def _bg_wide(ctx, t, phase="day", dusk=0.0, night=0.0, seed=700, camx=0.0, world=False):
    """Nền ngang: trời gradient → đồi liên tục → rừng thông xa → đất liền mạch + đường mòn."""
    top = K.mix((0.62, 0.76, 0.86), (0.98, 0.58, 0.30), min(1.0, dusk * 1.2))
    top = K.mix(top, (0.06, 0.08, 0.17), night)
    hor = K.mix((0.97, 0.93, 0.84), (0.99, 0.66, 0.34), min(1.0, dusk * 1.2))
    hor = K.mix(hor, (0.15, 0.17, 0.27), night)
    ctx.save()
    for i in range(18):
        f = i / 17.0
        c = K.mix(top, hor, f * f * 0.7 + f * 0.3)
        ctx.set_source_rgba(c[0], c[1], c[2], 1.0)
        ctx.rectangle(0, i * (HORIZON / 18.0), W, HORIZON / 18.0 + 2)
        ctx.fill()
    ctx.restore()
    # mặt trời / trăng
    if night < 0.5:
        sx, sy = 1520 - 120 * dusk, 190 + 110 * dusk
        for r, a in ((230.0, 0.10), (150.0, 0.16), (90.0, 0.22)):
            K.blob(ctx, sx, sy, r, "fire_lt", seed=2955, points=18, amp=6.0, alpha=a * (1.0 - dusk * 0.4))
        K.blob(ctx, sx, sy, 44.0, "paper_lt", seed=2960, points=14, amp=4.0, alpha=0.9)
        for k in range(6):
            cx = ((t * 9.0 + k * 430.0 + camx * 0.2) % 2300.0) - 200.0
            cy = 120.0 + (k * 47) % 140
            for j in range(4):
                K.blob(ctx, cx + j * 52, cy + (j % 2) * 10, 46.0, "paper_lt", seed=2970 + k * 4 + j, sx=1.5, sy=0.55, alpha=0.50 - dusk * 0.25)
    else:
        K.blob(ctx, 1560, 170, 52.0, "paper_lt", seed=2961, points=16, amp=3.0, alpha=0.92 * night)
        for k in range(40):
            sx = K.h01(88, k) * W
            sy = K.h01(89, k) * 380
            K.blob(ctx, sx, sy, 2.2, "paper_lt", seed=900 + k, alpha=(0.3 + 0.6 * K.h01(90, k)) * night)
    # đồi liên tục (hàm sin theo x thế giới — lia camera không vỡ vạch nối)
    pts = []
    x = -80.0 - (camx % 120.0)
    while x <= W + 160:
        wx = x + camx
        pts.append((x, HORIZON - 10 + 26.0 * math.sin(wx * 0.0011 + 1.3) + 12.0 * math.sin(wx * 0.004)))
        x += 120.0
    pts += [(W + 80, H), (-80, H)]
    K.shape(ctx, pts, K.mix(K.mix("sage", "paper_sh", 0.25), "ink", 0.16), None, 0, seed=seed + 17, amp=5.0, smooth=True)
    # đất liền mạch từ chân đồi tới đáy khung (tông cát ấm như bản dọc đã duyệt)
    ctx.save()
    ctx.set_source_rgba(*K.mix(K.mix("paper_lt", "paper", 0.35), (0.35, 0.28, 0.38), night * 0.55), 1.0)
    ctx.rectangle(0, HORIZON + 40, W, H - HORIZON)
    ctx.fill()
    ctx.restore()
    xx = -120.0
    k = 0
    while (not world) and xx < W + 120:
        col = K.mix("sage", "paper_sh", 0.30 + 0.20 * K.h01(seed, k))
        if night > 0.3:
            col = K.mix(col, (0.20, 0.20, 0.28), night * 0.6)
        K.blob(ctx, xx + 120, GY + 90 + (K.h01(seed + 91, k) - 0.5) * 60, 200.0, col, seed=seed + 500 + k, sx=1.25, sy=0.55, alpha=0.42)
        xx += 120.0
        k += 1
    # đường mòn ngang qua điểm đứng (chỉ cảnh tĩnh; cảnh follow dùng đường theo ô thế giới)
    for i in range(0 if world else 16):
        rx = i * 130.0 - (camx % 130.0)
        K.blob(ctx, rx + 60, GY + 46 + (K.h01(3101, i) - 0.5) * 22, 120.0,
               K.mix(K.mix("paper_sh", "umber_lt", 0.4), (0.25, 0.24, 0.30), night * 0.5),
               seed=3100 + i, sx=1.3, sy=0.30, alpha=0.45)
    # rừng thông xa + bụi/cỏ sau lưng nhân vật (chỉ cảnh tĩnh)
    for (tx, ts, sd) in ([], [(-30, 2.2, 201), (150, 1.8, 202), (330, 2.0, 203), (1500, 2.0, 204), (1680, 2.3, 205), (1890, 1.9, 206)])[0 if world else 1]:
        FM.pine_side(ctx, tx - camx * 0.3 % 60, HORIZON + 70, ts, seed=sd, tone=0.55, sway=0.3)
    for (bx, by, bs, sd) in ([], [(90, GY + 10, 2.6, 61), (560, GY - 6, 2.2, 62), (1420, GY + 4, 2.8, 63), (1780, GY + 12, 2.4, 64)])[0 if world else 1]:
        FM.shrub_top(ctx, bx, by, bs / 3.2, seed=sd)
    for i in range(0 if world else 9):
        gx = 60 + i * 225.0 + (K.h01(seed, i, 3) - 0.5) * 90
        PV3.tall_grass(ctx, gx, GY + 26, h=0.85, seed=seed + i * 7, t=t, n=7, alpha=0.9, tone=1, lean=0.1)
    if dusk > 0.002:
        GRADE(ctx, "dusk", min(1.0, dusk * 1.25), W=W, H=H)
    if night > 0.002:
        GRADE(ctx, "night", min(1.0, night * 1.15), W=W, H=H)


def _book_wide(ctx, x, y, s=1.0, t=0.0, seed=77):
    """Sổ tay mở ngang: truyện nhiệm vụ nằm gọn phải/trái tuỳ cảnh — bản mẫu nhỏ ở góc cảnh."""
    ctx.save()
    ctx.translate(x, y); ctx.scale(s, s)
    K.shape(ctx, [(-150, -70), (0, -52), (150, -70), (150, 62), (0, 82), (-150, 62)],
            K.mix("paper", "umber_lt", 0.25), "ink", 3.2, seed=seed, amp=1.2, smooth=False)
    K.brush(ctx, [(0, -52), (0, 80)], 2.6, "ink_fade", seed=seed + 1, amp=0.8, pass2=False)
    for i in range(3):
        yy = -34 + i * 26
        ln = 92 - i * 14 * math.sin(t * 0.7 + i)
        K.brush(ctx, [(-128, yy), (-128 + ln, yy + 3)], 3.2, "ink_soft", seed=seed + 2 + i, amp=0.8, pass2=False, alpha=0.75)
    K.blob(ctx, 76, -2, 30.0, "fire_lt", seed=seed + 9, sx=1.0, sy=1.15, alpha=0.85)
    K.blob(ctx, 76, -2, 17.0, "paper_lt", seed=seed + 10, alpha=0.9)
    K.draw_text(ctx, "NHIỆM VỤ", 76, -2, K.FONT_HAND2, 21, "ink", "cm")
    ctx.restore()


def _hud_wide(ctx, day_label, stats, subtitle):
    """HUD NGANG 16:9: thẻ ngày trái-trên · 4 chỉ số phải-trên · phụ đề đáy giữa (3-5 chữ/đợt ở bản full)."""
    ctx.save()
    # thẻ ngày
    K.shape(ctx, [(40, 34), (470, 34), (470, 112), (40, 112)], "paper_lt", "ink", 3.0, seed=401, amp=1.0, smooth=False, fill_alpha=0.92)
    K.draw_text(ctx, day_label, 255, 74, K.FONT_BLACK, 34, "ink", "cm")
    # 4 chỉ số phải-trên (Đói/Máu/Mất não/Bị ướt) — chuẩn ngưỡng: >=72 hoặc <=35 báo đỏ
    names = ["ĐÓI", "MÁU", "MẤT NÃO", "BỊ ƯỚT"]
    x0, y0 = 1420, 34
    K.shape(ctx, [(x0, y0), (x0 + 460, y0), (x0 + 460, y0 + 170), (x0, y0 + 170)], "paper_lt", "ink", 3.0, seed=402, amp=1.0, smooth=False, fill_alpha=0.88)
    for i, (nm, v) in enumerate(zip(names, stats)):
        yy = y0 + 30 + i * 38
        crit = (v <= 35) if nm == "MÁU" else (v >= 72)
        col = "red" if crit else "ink"
        K.draw_text(ctx, nm, x0 + 18, yy + 10, K.FONT_SANS, 21, col, "lm")
        K.shape(ctx, [(x0 + 150, yy), (x0 + 340, yy), (x0 + 340, yy + 16), (x0 + 150, yy + 16)],
                "paper_sh", "ink", 1.8, seed=403 + i, amp=0.5, smooth=False, fill_alpha=0.9)
        fw = max(4.0, (190.0) * max(0.0, min(1.0, v / 100.0)))
        K.shape(ctx, [(x0 + 150, yy), (x0 + 150 + fw, yy), (x0 + 150 + fw, yy + 16), (x0 + 150, yy + 16)],
                "fire" if crit else "sage_dk", None, 0, seed=404 + i, amp=0.4, smooth=False)
        K.draw_text(ctx, f"{int(round(v))}%", x0 + 352, yy + 10, K.FONT_SANS, 21, col, "lm")
    # phụ đề đáy giữa
    K.shape(ctx, [(460, H - 92), (1460, H - 92), (1460, H - 26), (460, H - 26)], "ink", None, 0, seed=405, amp=1.0, smooth=False, fill_alpha=0.78)
    K.draw_text(ctx, _SUB_OVERRIDE if _SUB_OVERRIDE is not None else subtitle, 960, H - 50, K.FONT_SANS, 34, "paper_lt", "cm")
    ctx.restore()


def _logs(ctx, x, y, n=3, seed=55):
    for i in range(n):
        lx, ly = x + (i % 2) * 34 - 16, y - (i // 2) * 20
        K.shape(ctx, [(lx - 42, ly - 11), (lx + 42, ly - 11), (lx + 42, ly + 11), (lx - 42, ly + 11)],
                K.mix("umber", "umber_dk", 0.2), "ink", 2.6, seed=seed + i, amp=0.8, smooth=False)
        K.blob(ctx, lx + 42, ly, 10.0, K.mix("umber_lt", "paper_dk", 0.4), seed=seed + 20 + i, sx=0.5, sy=1.1, alpha=0.95)


# ================================================================ 4 CẢNH MẪU
def shot_w01(ctx, t):
    """Ngày 1 — rơi xuống đồng cỏ, vũng mực + sổ tay: gom 2 Cỏ · 2 Cành · 1 Đá Lửa trước khi tối."""
    _bg_wide(ctx, t, dusk=0.25)
    K.blob(ctx, 1330, GY + 60, 150.0, "ink", seed=620, sx=1.35, sy=0.42, alpha=0.92)
    K.blob(ctx, 1330, GY + 48, 95.0, K.mix("ink", "dusk", 0.35), seed=621, sx=1.3, sy=0.4, alpha=0.85)
    FM.grass_tuft_top(ctx, 420, GY + 8, 1.13, seed=11, t=t)
    FM.twig_top(ctx, 620, GY + 22, 1.07, seed=2, t=t)
    FM.flint_top(ctx, 1150, GY + 26, 1.0, seed=3, t=t, spark=True)
    _book_wide(ctx, 1620, GY - 120, s=1.05, t=t)
    _voi_w(ctx, t, 760, expr="worried")
    _hud_wide(ctx, "NGÀY 1 · BÓNG TỐI ĐẦU TIÊN", [62, 84, 35, 84], "Trước khi trời tối: 2 Cỏ Khô · 2 Cành Khô · 1 Đá Lửa")


def shot_w02(ctx, t):
    """Ngày 2 — đói báo đỏ, lần đầu chặt gỗ bằng Rìu Đá (bước khoá quãng đường, camera ngang tĩnh mẫu)."""
    _bg_wide(ctx, t)
    FM.pine_side(ctx, 1380, GY + 30, 4.6, seed=31, tone=0.15, sway=0.4 * math.sin(t * 1.3))
    _logs(ctx, 1180, GY + 66, n=4)
    FM.grass_tuft_top(ctx, 500, GY + 14, 1.07, seed=12, t=t)
    FM.twig_top(ctx, 700, GY + 26, 1.0, seed=5, t=t)
    x = 760 + 260 * (t / 6.0)  # đi bộ ngang mẫu 0-6s
    anchors = _voi_w(ctx, t, x, expr="tense", walk_ph=(x / 52.0))
    hx, hy = anchors["hand_near"]
    chop = math.sin(t * 2.6)
    P2.axe(ctx, hx + 18, hy + 6, s=1.5, ang=0.7 + 0.55 * chop, seed=10)
    _hud_wide(ctx, "NGÀY 2 · MIẾNG ĂN ĐẦU TIÊN", [18, 72, 48, 30], "Bụng đói báo đỏ — chặt gỗ làm rìu trước đã!")


def shot_w03(ctx, t):
    """Ngày 4 — làng Heo: chỉ đứng nhìn dè chừng từ xa (Vối người mới, không tự nhiên vào phá nhà)."""
    _bg_wide(ctx, t, dusk=0.15)
    PDL.pig_house(ctx, 1450, GY - 130, s=1.55, t=t, lit=True, seed=70)
    PDL.pig_house(ctx, 1090, GY - 96, s=1.15, t=t, lit=False, seed=71)
    PR.boulder(ctx, 560, GY + 20, 2.4, seed=51, tone=0.35)
    FM.shrub_top(ctx, 820, GY + 6, 0.95, seed=52)
    _voi_w(ctx, t, 430, expr="worried")
    _hud_wide(ctx, "NGÀY 4 · LÀNG HEO", [45, 80, 55, 22], "Nhà Heo kìa… đứng xa nhìn thôi, đừng chọc!")


def shot_w04(ctx, t):
    """Ngày 5 — căn cứ đầu: Lửa Trại Đá giữa · Máy Khoa Học trái · Nồi Nấu Ăn phải — lần đầu Thịt Viên."""
    _bg_wide(ctx, t, dusk=0.45)
    P2.science_machine(ctx, 520, GY - 40, s=1.35, t=t, seed=50)
    PDL.fire_pit(ctx, 960, GY + 10, s=1.5, t=t, lit=True, fuel=0.75, seed=10)
    PDL.crock_pot(ctx, 1420, GY - 30, s=1.45, t=t, state="done", seed=20)
    for i, (gx,) in enumerate([(240,), (1680,)]):
        FM.berry_bush_top(ctx, gx, GY + 16, 1.05, seed=20 + i, berries=True, t=t)
    _voi_w(ctx, t, 760, expr="hopeful")
    _hud_wide(ctx, "NGÀY 5 · NỒI CƠM ĐẦU TIÊN", [68, 88, 40, 18], "Thịt Viên đầu tiên! Đêm nay… chó sói lại hú")


def _world_scenery(ctx, t, camx, seed=9100):
    """Cảnh quan THẾ GIỚI THẬT cho camera bám nhân vật (đúng kiểu gameplay gốc):
    vật mọc theo ô thế giới tuyệt đối floor(wx/460) — nhân vật đi tới đâu cảnh trôi tới đó,
    không teleport, không pop-in (chỉ vẽ ô trong khung). Lớp xa parallax 0.6, lớp giữa 1.0."""
    # đất + đường theo ô thế giới (screen = wx - camx)
    i0 = int(math.floor((camx - 400) / 120.0)); i1 = int(math.ceil((camx + W + 400) / 120.0))
    for i in range(i0, i1 + 1):
        wx = i * 120.0
        col = K.mix("sage", "paper_sh", 0.30 + 0.20 * K.h01(seed, i))
        K.blob(ctx, wx + 60 - camx, GY + 95 + (K.h01(seed + 91, i) - 0.5) * 55, 200.0, col,
               seed=seed + 500 + abs(i % 997), sx=1.25, sy=0.55, alpha=0.40)
        if i % 2 == 0:
            K.blob(ctx, wx + 60 - camx, GY + 44 + (K.h01(3101, i) - 0.5) * 20, 115.0,
                   K.mix("paper_sh", "umber_lt", 0.4), seed=3100 + abs(i % 997), sx=1.3, sy=0.30, alpha=0.42)
    # lớp xa: thông nhỏ parallax 0.6 ở chân đồi
    j0 = int(math.floor((camx * 0.6 - 300) / 340.0)); j1 = int(math.ceil((camx * 0.6 + W + 300) / 340.0))
    for j in range(j0, j1 + 1):
        wx = j * 340.0 + K.h01(seed + 7, j) * 150 - 75
        sx = wx - camx * 0.6
        s = 1.5 + K.h01(seed + 8, j) * 0.9
        FM.pine_side(ctx, sx, HORIZON + 95, s, seed=200 + abs(j % 991), tone=0.6, sway=0.3)
    # lớp giữa: vật mọc theo ô 460 (cây/bụi/đá/cỏ khô/cành) — vị trí thế giới cố định
    c0 = int(math.floor((camx - 500) / 460.0)); c1 = int(math.ceil((camx + W + 500) / 460.0))
    for c in range(c0, c1 + 1):
        base_wx = c * 460.0
        h1 = K.h01(seed + 11, c); h2 = K.h01(seed + 12, c); h3 = K.h01(seed + 13, c)
        # thông trung cảnh (sau lưng nhân vật, gốc ở đường chân trời đất)
        if h1 > 0.42:
            tx = base_wx + h2 * 260 - 60 - camx
            FM.pine_side(ctx, tx, GY - 60, 2.6 + h3 * 1.5, seed=300 + abs(c % 991), tone=0.15 + h2 * 0.5, sway=0.35)
        if h2 > 0.55:
            FM.shrub_top(ctx, base_wx + 180 + h3 * 120 - camx, GY + 8, (2.2 + h1 * 1.0) / 3.2, seed=400 + abs(c % 991))
        if h3 > 0.68:
            PR.boulder(ctx, base_wx + 320 - camx, GY + 22, 1.8 + h1 * 0.9, seed=500 + abs(c % 991), tone=0.35)
        # cỏ khô / cành nhặt được đặt sát đường đi (tiền cảnh nhỏ, không chắn nhân vật)
        gx = base_wx + 90 + h1 * 200 - camx
        FM.grass_tuft_top(ctx, gx, GY + 34, 1.1, seed=600 + abs(c % 991), t=t)
        if h2 > 0.6:
            FM.twig_top(ctx, base_wx + 210 + h3 * 160 - camx, GY + 48, 0.93, seed=700 + abs(c % 991), t=t)
        PV3.tall_grass(ctx, base_wx + 40 + h3 * 300 - camx, GY + 40, h=0.8, seed=800 + abs(c % 991), t=t, n=7, alpha=0.9, tone=1, lean=0.1)


def shot_w02_follow(ctx, t):
    """Ngày 2 BẢN FOLLOW THẬT: Vối đi bộ xuyên rừng (camera dịch theo nhân vật, cảnh trôi),
    tới cây thông mục tiêu ở wx=2750 thì dừng chặt 4 nhát — cây đổ, gỗ rơi. t: 0-6 đi, 6-11 chặt."""
    PINE_WX = 2750.0
    ANCHOR = 820.0                      # vị trí Vối trên màn: lệch trái-tâm như gameplay gốc
    SPEED = 420.0                       # px/s thế giới
    walk_until = 6.0
    if t < walk_until:
        dist = SPEED * t
    else:
        dist = SPEED * walk_until       # 2520 — dừng trước gốc thông (2750 - thân cây)
    camx = dist  # camera bám: screen_x của Vối luôn = ANCHOR khi đang đi
    vx = ANCHOR if t < walk_until else ANCHOR
    dusk = 0.0
    _bg_wide(ctx, t, camx=camx, world=True)
    _world_scenery(ctx, t, camx)
    # cây thông mục tiêu (cố định thế giới) + bóng đổ gốc
    pine_sx = PINE_WX - camx
    shake = 0.0
    chopped = 0
    if t >= walk_until:
        ct = t - walk_until
        chopped = min(4, int(ct // 0.9))
        shake = 3.0 * math.sin(ct * 22) if ct < 3.6 else 0.0
    falling = t >= walk_until + 3.6
    if not falling:
        FM.pine_side(ctx, pine_sx + shake, GY + 24, 4.4, seed=31, tone=0.12, sway=0.3)
    else:
        fa = min(1.0, (t - walk_until - 3.6) / 0.8)
        ctx.save()
        ctx.translate(pine_sx, GY + 24); ctx.rotate(1.25 * fa); ctx.translate(-pine_sx, -(GY + 24))
        FM.pine_side(ctx, pine_sx, GY + 24, 4.4, seed=31, tone=0.2, sway=0.0)
        ctx.restore()
        if fa >= 1.0:
            _logs(ctx, pine_sx + 130, GY + 70, n=4, seed=81)
    if t < walk_until:
        anchors = _voi_w(ctx, t, vx, expr="tense", walk_ph=dist / 52.0)
    else:
        ct = t - walk_until
        anchors = _voi_w(ctx, t, vx, expr="tense")
        hx, hy = anchors["hand_near"]
        cyc = (ct % 0.9) / 0.9
        # anticipation (giơ lên) -> bổ xuống nhanh ở cuối nhịp
        ang = 0.9 - 1.5 * (cyc ** 2) if cyc < 0.85 else 0.9 - 1.5 * (0.85 ** 2) + (cyc - 0.85) * 6.0
        P2.axe(ctx, hx + 16, hy + 4, s=1.5, ang=ang, seed=10)
        if 0.80 < cyc < 0.92 and chopped < 4:
            for k in range(3):
                K.blob(ctx, pine_sx - 55 + k * 12, GY - 120 - k * 18, 7.0, "umber_lt",
                       seed=900 + k + chopped * 7, alpha=0.9)
    sub = "Bụng đói báo đỏ — chặt gỗ làm rìu trước đã!" if t < walk_until else "Bổ! Bổ nữa! Cây này gánh đủ gỗ làm giáp…"
    _hud_wide(ctx, "NGÀY 2 · MIẾNG ĂN ĐẦU TIÊN", [18, 72, 48, 30], sub)


def _td_tree(ctx, x, y, s=1.0, seed=1, tone=0.4, t=0.0):
    """Thông DST vẽ lại từ gốc bằng nét mực riêng (flora_muc.pine_top)."""
    FM.pine_top(ctx, x, y, s, seed=seed, stage=3 + (seed % 3), t=t, tone=tone)


def shot_w02_topdown(ctx, t):
    """Ngày 2 GÓC NHÌN TRÊN XUỐNG như game: mặt đất phẳng nhìn chếch (squash dọc 0.62),
    Vối đi chéo lên-phải xuyên đồng cỏ -> dừng chặt cây. Camera bám tâm, sắp lớp theo độ sâu wy."""
    SPEED = 300.0
    WALK_T = 7.0
    dist = SPEED * min(t, WALK_T)
    vx_w = dist * 0.88
    vy_w = 980.0 - dist * 0.42
    camx = vx_w - 960.0
    camy = vy_w - (600.0 - 200.0) / 0.62

    def to_screen(wx, wy):
        return (wx - camx, 200.0 + (wy - camy) * 0.62)

    # bầu trời dải mỏng trên cùng + đất phủ kín phần còn lại
    ctx.save()
    for i in range(8):
        c = K.mix((0.66, 0.79, 0.88), (0.97, 0.93, 0.84), i / 7.0)
        ctx.set_source_rgba(c[0], c[1], c[2], 1.0)
        ctx.rectangle(0, i * 26, W, 28)
        ctx.fill()
    ctx.set_source_rgba(*K.mix("paper_lt", "paper", 0.35), 1.0)
    ctx.rectangle(0, 190, W, H - 190)
    ctx.fill()
    ctx.restore()
    # ô đất thế giới 2D (blob theo lưới tuyệt đối) — không bao giờ lộ vạch nối khi lia
    rows = []
    r0 = int(math.floor(camy / 200.0)) - 1
    r1 = int(math.ceil((camy + (H - 200) / 0.62) / 200.0)) + 1
    for r in range(r0, r1 + 1):
        wy_r = r * 200.0
        _, sy_r = to_screen(0, wy_r)
        c0 = int(math.floor((camx - 300) / 170.0)); c1 = int(math.ceil((camx + W + 300) / 170.0))
        for c in range(c0, c1 + 1):
            wx_c = c * 170.0 + (80.0 if r % 2 else 0.0)
            sx_c = wx_c - camx
            col = K.mix("sage", "paper_sh", 0.28 + 0.25 * K.h01(9100, c, r))
            K.blob(ctx, sx_c, sy_r + 90, 150.0, col, seed=9100 + abs(c * 31 + r * 7) % 997, sx=1.3, sy=0.62, alpha=0.38)
        rows.append((wy_r, sy_r))
    # vật mọc theo ô, thu thập rồi vẽ theo độ sâu (xa trước -> gần sau), Vối chèn giữa theo wy
    items = []
    c0 = int(math.floor((camx - 400) / 460.0)); c1 = int(math.ceil((camx + W + 400) / 460.0))
    rr0 = int(math.floor((camy - 200) / 460.0)); rr1 = int(math.ceil((camy + 1600) / 460.0))
    for r in range(rr0, rr1 + 1):
        for c in range(c0, c1 + 1):
            h1 = K.h01(9200, c, r); h2 = K.h01(9201, c, r); h3 = K.h01(9202, c, r)
            wx = c * 460.0 + h2 * 300
            wy = r * 460.0 + h3 * 300
            if h1 > 0.45:
                items.append((wy, "tree", wx, wy, 0.9 + h3 * 0.7, 300 + abs(c * 13 + r * 29) % 991))
            elif h1 > 0.30:
                items.append((wy, "bush", wx, wy, 2.0 + h2, 400 + abs(c * 13 + r * 29) % 991))
            if h3 > 0.62:
                items.append((wy + 30, "grass", wx + 120, wy + 30, 3.0, 600 + abs(c * 7 + r) % 991))
            if h2 > 0.72:
                items.append((wy + 60, "rock", wx - 90, wy + 60, 1.6 + h1, 500 + abs(c * 17 + r) % 991))
    # cây mục tiêu Ngày 2 ở cuối đường đi
    pine_wx, pine_wy = vx_w + 330, vy_w - 60
    items.append((pine_wy, "target", pine_wx, pine_wy, 1.9, 31))

    def draw_item(kind, wx, wy, s, sd):
        sx, sy = to_screen(wx, wy)
        depth_s = 0.75 + max(0.0, min(1.0, (wy - camy) / 1500.0)) * 0.45
        if kind in ("tree", "target"):
            _td_tree(ctx, sx, sy, s * depth_s, seed=sd, tone=0.35)
        elif kind == "bush":
            FM.shrub_top(ctx, sx, sy, s * 0.55 * depth_s, seed=sd, t=t)
        elif kind == "grass":
            FM.grass_tuft_top(ctx, sx, sy, s * depth_s, seed=sd, t=t)
        elif kind == "rock":
            PR.boulder(ctx, sx, sy, s * 0.7 * depth_s, seed=sd, tone=0.35)

    items.sort(key=lambda it: it[0])
    voi_drawn = False
    for (wy_r, kind, wx, wy, s, sd) in items:
        if (not voi_drawn) and wy_r > vy_w:
            _voi_w(ctx, t, 960, y=600, expr="tense", walk_ph=(t * 13.0) if t < WALK_T else None)
            voi_drawn = True
        draw_item(kind, wx, wy, s, sd)
    if not voi_drawn:
        _voi_w(ctx, t, 960, y=600, expr="tense", walk_ph=(t * 13.0) if t < WALK_T else None)
    # chặt cây khi dừng (t>=7): rìu bổ theo nhịp + mảnh gỗ ở gốc thông mục tiêu
    if t >= WALK_T:
        psx, psy = to_screen(pine_wx, pine_wy)
        ct = t - WALK_T
        cyc = (ct % 0.9) / 0.9
        ang = 0.9 - 1.5 * (cyc ** 2) if cyc < 0.85 else 0.9 - 1.5 * (0.85 ** 2) + (cyc - 0.85) * 6.0
        P2.axe(ctx, 960 + 120, 600 - 130, s=1.5, ang=ang, seed=10)
        if 0.80 < cyc < 0.92:
            for k in range(3):
                K.blob(ctx, psx - 40 + k * 14, psy - 60 - k * 16, 7.0, "umber_lt", seed=900 + k, alpha=0.9)
    _hud_wide(ctx, "NGÀY 2 · MIẾNG ĂN ĐẦU TIÊN", [18, 72, 48, 30],
              "Đi xuyên đồng cỏ tìm gỗ — góc nhìn trên xuống như game" if t < WALK_T else "Bổ! Cây này gánh đủ gỗ làm giáp…")


# ================================================================ NGÀY 1: ĐI TỚI ĐÂU LƯỢM ĐÓ (trên-xuống) + chế đuốc (ngang cận)
PICKUPS = [  # (wx, wy, kind, label) — trải dài đường đi, đi tới đâu lượm đúng thứ đó
    (700.0, 880.0, "grass", "Cỏ Khô"),
    (7200.0, 920.0, "grass", "Cỏ Khô"),
    (14000.0, 810.0, "twig", "Cành Khô"),
    (21000.0, 860.0, "twig", "Cành Khô"),
    (28000.0, 790.0, "flint", "Đá Lửa"),
]
_PSPEED, _PPAUSE = 760.0, 0.28


def _gather_schedule():
    """Lịch trình đi-nhặt: [(t_arrive, t_done, pickup_idx)] — đi bộ tới điểm, dừng cúi nhặt 0.9s."""
    sched, t = [], 0.0
    px, py = 0.0, 980.0
    for i, (wx, wy, _k, _l) in enumerate(PICKUPS):
        t += math.hypot(wx - px, wy - py) / _PSPEED
        sched.append((t, t + _PPAUSE, i))
        t += _PPAUSE
        px, py = wx, wy
    return sched


GATHER_SCHED = _gather_schedule()
GATHER_END = GATHER_SCHED[-1][1] + 1.2 + 5000.0 / _PSPEED


def _gather_pos(t):
    """Vị trí + trạng thái tại t: (wx, wy, walking, bending_idx, done_set)."""
    px, py = 0.0, 980.0
    done = set()
    for (ta, td, i) in GATHER_SCHED:
        wx, wy = PICKUPS[i][0], PICKUPS[i][1]
        if t < ta:
            seg_t = (t - (td - _PPAUSE) - (sum(_PPAUSE for (_a, _d, _j) in GATHER_SCHED if _j < i)))
            # thời gian đi của đoạn này = ta - (td - _PPAUSE) - các pause trước
            start_t = ta - math.hypot(wx - px, wy - py) / _PSPEED
            u = max(0.0, min(1.0, (t - start_t) / max(0.001, ta - start_t)))
            u = u * u * (3 - 2 * u)
            return (px + (wx - px) * u, py + (wy - py) * u, True, None, done)
        if t < td:
            return (wx, wy, False, i, done)
        done.add(i)
        px, py = wx, wy
    # chặng cuối: quay bộ về hướng trại (đi tiếp ~5000px, không đứng im)
    rem = t - GATHER_SCHED[-1][1]
    if rem > 0:
        u2 = min(1.0, rem / (5000.0 / _PSPEED))
        return (px - 5000.0 * u2, py + 400.0 * u2, True, None, done)
    return (px, py, False, None, done)


def _mission_wide(ctx, grass, twig, flint):
    """Đếm nhiệm vụ góc trái-dưới (trên phụ đề): Cỏ Khô x/2 · Cành Khô x/2 · Đá Lửa x/1."""
    ctx.save()
    y0 = H - 178
    K.shape(ctx, [(40, y0), (560, y0), (560, y0 + 62), (40, y0 + 62)], "paper_lt", "ink", 2.6, seed=501, amp=0.8, smooth=False, fill_alpha=0.90)
    K.draw_text(ctx, f"Cỏ Khô {grass}/2 · Cành Khô {twig}/2 · Đá Lửa {flint}/1", 56, y0 + 40, K.FONT_SANS, 27,
                "ink" if flint < 1 else "red_dk", "lm")
    ctx.restore()


def shot_w01_td_gather(ctx, t):
    """Ngày 1 TRÊN-XUỐNG theo đúng phim: Vối đi tới từng bụi cỏ/cành/mỏm đá, dừng cúi NHẶT,
    vật biến mất (cỏ thành gốc cụt), nhãn +1 bay lên, bộ đếm nhiệm vụ chạy theo từng món."""
    vx_w, vy_w, walking, bend_idx, done = _gather_pos(t)
    camx = vx_w - 960.0
    camy = vy_w - (600.0 - 200.0) / 0.62

    def to_screen(wx, wy):
        return (wx - camx, 200.0 + (wy - camy) * 0.62)

    ctx.save()
    for i in range(8):
        c = K.mix((0.66, 0.79, 0.88), (0.97, 0.93, 0.84), i / 7.0)
        ctx.set_source_rgba(c[0], c[1], c[2], 1.0)
        ctx.rectangle(0, i * 26, W, 28)
        ctx.fill()
    ctx.set_source_rgba(*K.mix("paper_lt", "paper", 0.35), 1.0)
    ctx.rectangle(0, 190, W, H - 190)
    ctx.fill()
    ctx.restore()
    r0 = int(math.floor(camy / 200.0)) - 1
    r1 = int(math.ceil((camy + (H - 200) / 0.62) / 200.0)) + 1
    for r in range(r0, r1 + 1):
        _, sy_r = to_screen(0, r * 200.0)
        c0 = int(math.floor((camx - 300) / 170.0)); c1 = int(math.ceil((camx + W + 300) / 170.0))
        for c in range(c0, c1 + 1):
            wx_c = c * 170.0 + (80.0 if r % 2 else 0.0)
            col = K.mix("sage", "paper_sh", 0.28 + 0.25 * K.h01(9100, c, r))
            K.blob(ctx, wx_c - camx, sy_r + 90, 150.0, col, seed=9100 + abs(c * 31 + r * 7) % 997, sx=1.3, sy=0.62, alpha=0.38)
    items = []
    c0 = int(math.floor((camx - 400) / 460.0)); c1 = int(math.ceil((camx + W + 400) / 460.0))
    rr0 = int(math.floor((camy - 200) / 460.0)); rr1 = int(math.ceil((camy + 1600) / 460.0))
    for r in range(rr0, rr1 + 1):
        for c in range(c0, c1 + 1):
            h1 = K.h01(9200, c, r); h2 = K.h01(9201, c, r); h3 = K.h01(9202, c, r)
            wx = c * 460.0 + h2 * 300
            wy = r * 460.0 + h3 * 300
            if any(math.hypot(wx - px, wy - py) < 170 for (px, py, _k, _l) in PICKUPS):
                continue  # chừa chỗ cho điểm nhặt chính, tránh đè vật trùng
            if h1 > 0.45:
                items.append((wy, "tree", wx, wy, 0.9 + h3 * 0.7, 300 + abs(c * 13 + r * 29) % 991))
            elif h1 > 0.30:
                items.append((wy, "bush", wx, wy, 2.0 + h2, 400 + abs(c * 13 + r * 29) % 991))
            if h3 > 0.62:
                items.append((wy + 30, "grass", wx + 120, wy + 30, 3.0, 600 + abs(c * 7 + r) % 991))
            if h2 > 0.72:
                items.append((wy + 60, "rock", wx - 90, wy + 60, 1.6 + h1, 500 + abs(c * 17 + r) % 991))
    for i, (wx, wy, kind, _lab) in enumerate(PICKUPS):
        items.append((wy, f"pick{i}", wx, wy, i, 700 + i))

    def draw_item(kind, wx, wy, s, sd):
        sx, sy = to_screen(wx, wy)
        depth_s = 0.75 + max(0.0, min(1.0, (wy - camy) / 1500.0)) * 0.45
        if kind == "tree":
            _td_tree(ctx, sx, sy, s * depth_s, seed=sd, tone=0.35)
        elif kind == "bush":
            FM.shrub_top(ctx, sx, sy, s * 0.55 * depth_s, seed=sd, t=t)
        elif kind == "grass":
            FM.grass_tuft_top(ctx, sx, sy, s * depth_s, seed=sd, t=t)
        elif kind == "rock":
            PR.boulder(ctx, sx, sy, s * 0.7 * depth_s, seed=sd, tone=0.35)
        elif kind.startswith("pick"):
            idx = int(kind[4:])
            pk = PICKUPS[idx][2]
            picked = idx in done
            if pk == "grass":
                FM.grass_tuft_top(ctx, sx, sy + 12, 1.2, seed=sd, t=t, picked=picked)
            elif pk == "twig":
                if not picked:
                    FM.twig_top(ctx, sx, sy + 16, 1.15, seed=sd, t=t)
            elif pk == "flint":
                PR.boulder(ctx, sx + 40, sy + 10, 2.6, seed=88, tone=0.4)
                if not picked:
                    FM.flint_top(ctx, sx - 46, sy + 22, 1.1, seed=sd, t=t, spark=True)
            # nhãn +1 khi vừa nhặt xong (0.8s đầu sau done)
            if picked:
                td = GATHER_SCHED[idx][1]
                if 0 <= t - td < 0.9:
                    u = (t - td) / 0.9
                    K.shape(ctx, [(sx - 78, sy - 120 - u * 36), (sx + 78, sy - 120 - u * 36),
                                  (sx + 78, sy - 74 - u * 36), (sx - 78, sy - 74 - u * 36)],
                            "paper_lt", "ink", 2.2, seed=800 + idx, amp=0.6, smooth=False, fill_alpha=0.95 * (1 - u * 0.5))
                    K.draw_text(ctx, f"+1 {PICKUPS[idx][3]}", sx, sy - 88 - u * 36, K.FONT_SANS, 24, "ink", "cm")

    items.sort(key=lambda it: it[0])
    voi_drawn = False
    for (wy_r, kind, wx, wy, s, sd) in items:
        if (not voi_drawn) and wy_r > vy_w:
            _voi_w(ctx, t, 960, y=600, expr="worried" if bend_idx is None else "hopeful",
                   walk_ph=(t * 13.0) if walking else None, bend=bend_idx is not None)
            voi_drawn = True
        draw_item(kind, wx, wy, s, sd)
    if not voi_drawn:
        _voi_w(ctx, t, 960, y=600, expr="worried" if bend_idx is None else "hopeful",
               walk_ph=(t * 13.0) if walking else None, bend=bend_idx is not None)
    ng = sum(1 for i in done if PICKUPS[i][2] == "grass")
    nt = sum(1 for i in done if PICKUPS[i][2] == "twig")
    nf = sum(1 for i in done if PICKUPS[i][2] == "flint")
    dusk = max(0.0, min(1.0, (t - (GATHER_END - 3.0)) / 3.0)) * 0.55
    _hud_wide(ctx, "NGÀY 1 · BÓNG TỐI ĐẦU TIÊN", [62, 84, 35, 84],
              "Đi tới đâu lượm đó: cỏ khô ven đường, cành khô dưới tán cây…" if nf < 1 else "Đủ bộ rồi! Chạy về trước khi trời tối — làm đuốc!")
    _mission_wide(ctx, ng, nt, nf)


def _night_wide(ctx, tip, radius, amount):
    """Đêm bản ngang: lớp tối phủ khung, khoét lỗ sáng quanh ngọn đuốc (không dùng night_light dọc)."""
    if amount <= 0.01:
        return
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c2 = cairo.Context(surf)
    c2.set_source_rgba(0.015, 0.02, 0.05, 0.90 * amount)
    c2.rectangle(0, 0, W, H)
    c2.fill()
    c2.set_operator(cairo.OPERATOR_DEST_OUT)
    g = cairo.RadialGradient(tip[0], tip[1], 10, tip[0], tip[1], radius)
    g.add_color_stop_rgba(0, 0, 0, 0, 1.0)
    g.add_color_stop_rgba(0.7, 0, 0, 0, 0.85)
    g.add_color_stop_rgba(1.0, 0, 0, 0, 0.0)
    c2.set_source(g)
    c2.arc(tip[0], tip[1], radius, 0, math.tau)
    c2.fill()
    ctx.set_source_surface(surf, 0, 0)
    ctx.paint()


def shot_w01_side_craft(ctx, lt, dur):
    """Ngày 1 NGANG CẬN: gom đủ -> sổ tay lật trang chế Bó Đuốc -> quẹt lửa -> đêm xuống, giữ vòng sáng."""
    t, u = lt, lt / max(0.01, dur)
    dusk = max(0.0, min(1.0, (u - 0.42) / 0.28))
    night = max(0.0, min(1.0, (u - 0.62) / 0.20)) * (1.0 if u < 0.90 else max(0.0, 1.0 - (u - 0.90) / 0.10))
    _bg_wide(ctx, t, dusk=dusk * 0.7, night=night)
    FM.berry_bush_top(ctx, 855, GY + 24, 1.15, seed=11, berries=True, t=t)
    FM.twig_top(ctx, 945, GY + 36, 1.1, seed=2, t=t)
    FM.flint_top(ctx, 1025, GY + 40, 1.05, seed=3, t=t, spark=(u < 0.44))
    lit = u >= 0.44
    crafting = 0.28 <= u < 0.44
    K.blob(ctx, 776, GY + 16, 74.0, K.mix("ink", "umber_dk", 0.35), seed=3100, sx=1.35, sy=0.30, alpha=0.34)
    pp = pose(x=770, y=GY, s=3.55, facing=1, crouch=2.6,
              lean=0.03, bob=0.5 * math.sin(t * 2.4), head_tilt=-0.03,
              gaze=(0.6, 0.05), foot_near=(3.4, 0.0), foot_far=(-2.8, 0.0),
              hand_near=(16.0, -54.0), hand_far=(-3.0, -36.0),
              cloak=-0.4 * math.sin(t * 1.9), hair=-0.2 * math.sin(t * 2.1))
    anchors = RIG.draw(ctx, pp, expr="hopeful" if lit else "tense", item="torch" if lit else "torch_unlit")
    tip = anchors.get("torch_tip", (830, GY - 260))
    if crafting:
        _cu = (u - 0.28) / 0.16
        K.glow(ctx, tip[0], tip[1], 90 + 160 * _cu, "fire_lt", 0.35 * (1 - _cu * 0.6), additive=True)
        for k in range(6):
            a = k / 6 * math.tau + t * 3.0
            rr = 40 + 120 * _cu
            K.blob(ctx, tip[0] + math.cos(a) * rr, tip[1] + math.sin(a) * rr * 0.7, 6.0, "paper_lt", seed=950 + k, alpha=0.9 * (1 - _cu))
    if lit and u < 0.56:
        for k in range(10):
            a = K.h01(77, k, int(t * 14)) * math.tau
            rr = 20 + K.h01(78, k, int(t * 14)) * 60
            K.blob(ctx, tip[0] + math.cos(a) * rr, tip[1] + math.sin(a) * rr, 4.0, "fire_lt", seed=960 + k, alpha=0.95)
    if 0.22 <= u < 0.56:
        _book_wide(ctx, 1460, GY - 190, s=1.5, t=t)
    if night > 0.01:
        _night_wide(ctx, tip, 330 + 30 * math.sin(t * 7), night)
        K.glow(ctx, tip[0], tip[1], 230, "fire", 0.30 * night, additive=True)
        for k in range(4):  # mắt trong tối ngoài vòng sáng
            ex = 1390 + k * 130
            ey = 430 + (k % 2) * 120 + 8 * math.sin(t * 1.3 + k)
            for sgn in (-1, 1):
                K.blob(ctx, ex + sgn * 17, ey, 7.0, "paper_lt", seed=970 + k * 2, alpha=0.85 * night)
    sub = ("Cỏ + cành + đá lửa đủ bộ — sổ tay lật trang chế Bó Đuốc!" if crafting else
           "TÁCH! Lửa lên rồi — lửa còn, người còn!" if lit and night < 0.3 else
           "Trời tối hẳn rồi… vòng sáng này là ranh giới sống chết." if night >= 0.3 else
           "Đủ nguyên liệu rồi — giờ chế đuốc trước khi tối.")
    _hud_wide(ctx, "NGÀY 1 · BÓNG TỐI ĐẦU TIÊN", [62, 84, 35, 84], sub)
    _mission_wide(ctx, 2, 2, 1)


def _mission_text(ctx, txt, seed=501):
    ctx.save()
    y0 = H - 178
    tw = max(430.0, len(txt) * 15.5 + 60)
    K.shape(ctx, [(40, y0), (40 + tw, y0), (40 + tw, y0 + 62), (40, y0 + 62)], "paper_lt", "ink", 2.6, seed=seed, amp=0.8, smooth=False, fill_alpha=0.90)
    K.draw_text(ctx, txt, 56, y0 + 40, K.FONT_SANS, 27, "ink", "lm")
    ctx.restore()


def _upath(points, start=(0.0, 980.0), speed=700.0, pause=0.30):
    """Lịch trình đi-nhặt theo tỉ lệ u (0..1) của shot: [(u_arrive, u_done, idx)], tổng thời gian ảo."""
    segs, total = [], 0.0
    px, py = start
    for i, (wx, wy) in enumerate(points):
        L = math.hypot(wx - px, wy - py) / speed
        segs.append((total, total + L, i))
        total += L + pause
        px, py = wx, wy
    return segs, total


def _upos(u, segs, total, points, start=(0.0, 980.0)):
    vt = u * total
    px, py = start
    done = set()
    for (a, b, i) in segs:
        wx, wy = points[i]
        if vt < a:
            return (px, py, False, None, done)
        if vt < b:
            f = (vt - a) / max(0.001, b - a)
            f = f * f * (3 - 2 * f)  # ease_io: xuất phát/dừng mượt, không khựng lại đột ngột
            return (px + (wx - px) * f, py + (wy - py) * f, True, None, done)
        if vt < b + (total / max(1, len(segs))) * 0.0:  # không tới được (pause nằm trong segs kế)
            pass
        # kiểm tra đang trong pause sau điểm i: mốc pause kết thúc = điểm bắt đầu đoạn sau (hoặc total)
        nxt = segs[i + 1][0] if i + 1 < len(segs) else total
        if vt < nxt:
            return (wx, wy, False, i, done)
        done.add(i)
        px, py = wx, wy
    return (px, py, False, None, done)


def _td_draw(ctx, t, vx_w, vy_w, voi_fn, extra_items=(), extra_draw=None, seed=9200):
    """Nền trên-xuống + vật theo ô thế giới + sắp lớp độ sâu + Vối chèn đúng lớp (dùng chung Ngày 2/4)."""
    camx = vx_w - 960.0
    camy = vy_w - (600.0 - 200.0) / 0.62

    def to_screen(wx, wy):
        return (wx - camx, 200.0 + (wy - camy) * 0.62)

    ctx.save()
    for i in range(8):
        c = K.mix((0.66, 0.79, 0.88), (0.97, 0.93, 0.84), i / 7.0)
        ctx.set_source_rgba(c[0], c[1], c[2], 1.0)
        ctx.rectangle(0, i * 26, W, 28)
        ctx.fill()
    ctx.set_source_rgba(*K.mix("paper_lt", "paper", 0.35), 1.0)
    ctx.rectangle(0, 190, W, H - 190)
    ctx.fill()
    ctx.restore()
    r0 = int(math.floor(camy / 200.0)) - 1
    r1 = int(math.ceil((camy + (H - 200) / 0.62) / 200.0)) + 1
    for r in range(r0, r1 + 1):
        _, sy_r = to_screen(0, r * 200.0)
        c0 = int(math.floor((camx - 300) / 170.0)); c1 = int(math.ceil((camx + W + 300) / 170.0))
        for c in range(c0, c1 + 1):
            wx_c = c * 170.0 + (80.0 if r % 2 else 0.0)
            col = K.mix("sage", "paper_sh", 0.28 + 0.25 * K.h01(9100, c, r))
            K.blob(ctx, wx_c - camx, sy_r + 90, 150.0, col, seed=9100 + abs(c * 31 + r * 7) % 997, sx=1.3, sy=0.62, alpha=0.38)
    items = []
    c0 = int(math.floor((camx - 400) / 460.0)); c1 = int(math.ceil((camx + W + 400) / 460.0))
    rr0 = int(math.floor((camy - 200) / 460.0)); rr1 = int(math.ceil((camy + 1600) / 460.0))
    for r in range(rr0, rr1 + 1):
        for c in range(c0, c1 + 1):
            h1 = K.h01(seed, c, r); h2 = K.h01(seed + 1, c, r); h3 = K.h01(seed + 2, c, r)
            wx = c * 460.0 + h2 * 300
            wy = r * 460.0 + h3 * 300
            if h1 > 0.45:
                items.append((wy, "tree", wx, wy, 0.9 + h3 * 0.7, 300 + abs(c * 13 + r * 29) % 991))
            elif h1 > 0.30:
                items.append((wy, "bush", wx, wy, 2.0 + h2, 400 + abs(c * 13 + r * 29) % 991))
            if h3 > 0.62:
                items.append((wy + 30, "grass", wx + 120, wy + 30, 3.0, 600 + abs(c * 7 + r) % 991))
            if h2 > 0.72:
                items.append((wy + 60, "rock", wx - 90, wy + 60, 1.6 + h1, 500 + abs(c * 17 + r) % 991))
    items.extend(extra_items)
    items.sort(key=lambda it: it[0])

    def draw_item(kind, wx, wy, s, sd):
        sx, sy = to_screen(wx, wy)
        depth_s = 0.75 + max(0.0, min(1.0, (wy - camy) / 1500.0)) * 0.45
        if kind == "tree":
            _td_tree(ctx, sx, sy, s * depth_s, seed=sd, tone=0.35)
        elif kind == "bush":
            FM.shrub_top(ctx, sx, sy, s * 0.55 * depth_s, seed=sd, t=t)
        elif kind == "grass":
            FM.grass_tuft_top(ctx, sx, sy, s * depth_s, seed=sd, t=t)
        elif kind == "rock":
            PR.boulder(ctx, sx, sy, s * 0.7 * depth_s, seed=sd, tone=0.35)
        elif extra_draw:
            extra_draw(kind, sx, sy, s * depth_s, sd, wx, wy)

    voi_drawn = False
    for (wy_r, kind, wx, wy, s, sd) in items:
        if (not voi_drawn) and wy_r > vy_w:
            voi_fn()
            voi_drawn = True
        draw_item(kind, wx, wy, s, sd)
    if not voi_drawn:
        voi_fn()
    return to_screen


def _label_pop(ctx, sx, sy, txt, u, seed=88):
    if u < 0 or u > 1:
        return
    K.shape(ctx, [(sx - 92, sy - 128 - u * 30), (sx + 92, sy - 128 - u * 30),
                  (sx + 92, sy - 82 - u * 30), (sx - 92, sy - 82 - u * 30)],
            "paper_lt", "ink", 2.2, seed=seed, amp=0.6, smooth=False, fill_alpha=0.95 * (1 - u * 0.4))
    K.draw_text(ctx, txt, sx, sy - 97 - u * 30, K.FONT_SANS, 24, "ink", "cm")


def shot_w02_td_chop(ctx, lt, dur):
    """Ngày 2 TRÊN-XUỐNG: đói -> đi nhặt cành/đá -> chặt thông (cây lắc, đổ, gỗ vào ba lô)
    -> Ếch hồ nhảy ra cướp quả mọng rồi biến mất. u = lt/dur."""
    u = lt / max(0.01, dur)
    pts = [(700.0, 920.0), (1200.0, 880.0), (2070.0, 845.0)]
    segs, total = _upath(pts, pause=0.85)
    walk_span = 0.46
    if u < walk_span:
        vx_w, vy_w, walking, bend, done = _upos(u / walk_span * 0.999, segs, total, pts)
    else:
        vx_w, vy_w, walking, bend, done = (2070.0, 845.0, False, None, {0, 1, 2})
    st = getattr(shot_w02_td_chop, "_state", {})
    # ếch: xuất hiện u 0.82-0.97, nhảy từ hồ (phải-dưới) cướp quả rồi chạy trái
    frog_u = (u - 0.82) / 0.15 if 0.82 <= u < 0.97 else None

    _hold = {}

    def voi_fn():
        _hold["a"] = _voi_w(ctx, lt, 960, y=600, expr="worried" if frog_u is not None else "tense",
               walk_ph=(lt * 13.0) if walking else None,
               bend=bend is not None)

    extras = []
    # điểm nhặt cành/đá (biến mất khi done)
    if 0 not in done:
        extras.append((920.0, "twigpk", 700.0, 920.0, 0, 701))
    if 1 not in done:
        extras.append((880.0, "flintpk", 1200.0, 880.0, 0, 702))
    extras.append((820.0, "targetpine", 2280.0, 820.0, 1.9, 31))

    def extra_draw(kind, sx, sy, s, sd, wx, wy):
        if kind == "twigpk":
            FM.twig_top(ctx, sx, sy + 16, 1.07, seed=sd, t=lt)
            _label_pop(ctx, sx, sy, "+1 Cành Khô", (u - 0.20) / 0.10 if u >= 0.20 else -1, seed=sd)
        elif kind == "flintpk":
            FM.flint_top(ctx, sx, sy + 18, 1.0, seed=sd, t=lt, spark=True)
            _label_pop(ctx, sx, sy, "+1 Đá Lửa", (u - 0.36) / 0.10 if u >= 0.36 else -1, seed=sd)
        elif kind == "targetpine":
            shake = 0.0
            if walk_span <= u < 0.88:
                _p = ((lt - (u - walk_span) * 0.0) / 0.85) % 1.0
                if _p >= 0.72:
                    shake = 5.0 * math.exp(-(_p - 0.72) * 9.0) * math.sin(lt * 30)
                if 0.70 < _p < 0.80:  # mảnh gỗ văng đúng điểm rìu chạm thân
                    for _k in range(3):
                        K.blob(ctx, sx - 8 + _k * 9, sy - 44 - _k * 7, 6.0, "umber_lt", seed=940 + _k + int(_p * 7), alpha=0.95)
            if u < 0.88:
                _td_tree(ctx, sx + shake, sy, s, seed=sd, tone=0.2)
            else:
                fa = min(1.0, (u - 0.88) / 0.07)
                ctx.save()
                ctx.translate(sx, sy); ctx.rotate(1.35 * fa); ctx.translate(-sx, -sy)
                _td_tree(ctx, sx, sy, s, seed=sd, tone=0.3)
                ctx.restore()
                if fa >= 1.0:
                    _logs(ctx, sx + 150, sy + 40, n=4, seed=81)
                    _label_pop(ctx, sx + 120, sy, "+4 Gỗ", min(1.0, (u - 0.95) / 0.05), seed=83)

    to_screen = _td_draw(ctx, lt, vx_w, vy_w, voi_fn, extras, extra_draw)
    # ếch cướp quả (vẽ sau cùng, trên mặt đất)
    if frog_u is not None:
        fx = 1750 - frog_u * 1500
        hop = abs(math.sin(frog_u * 22)) * 46
        sx, sy = to_screen(fx, vy_w + 170)
        K.blob(ctx, sx, sy + 14, 34.0, K.mix("ink", "umber_dk", 0.4), seed=990, sx=1.3, sy=0.35, alpha=0.3)
        K.blob(ctx, sx, sy - hop, 30.0, K.mix("sage_dk", "sage", 0.4), seed=991, sx=1.25, sy=0.85, alpha=0.98)
        for sgn in (-1, 1):
            K.blob(ctx, sx + sgn * 12, sy - 24 - hop, 7.0, "paper_lt", seed=992, alpha=0.95)
            K.blob(ctx, sx + sgn * 12, sy - 24 - hop, 3.2, "ink", seed=993, alpha=0.95)
        K.blob(ctx, sx - 36, sy - 6 - hop, 10.0, "red", seed=994, alpha=0.95)  # quả mọng bị cướp
    # rìu bổ: giơ lên (anticipation) -> bổ nhanh chạm thân -> giật lại. Neo ở tay thật, lưỡi hướng vào gốc thông
    if walk_span <= u < 0.88 and _hold.get("a"):
        _p = (lt / 0.85) % 1.0
        if _p < 0.55:
            ang = 2.0 - 1.35 * (_p / 0.55) ** 2
        elif _p < 0.72:
            _f = (_p - 0.55) / 0.17
            ang = 0.65 + 1.35 * (1 - (1 - _f) ** 2)
        else:
            ang = 2.0 - 0.35 * ((_p - 0.72) / 0.28)
        _hx, _hy = _hold["a"]["hand_near"]
        P2.axe(ctx, _hx + 14, _hy + 6, s=1.6, ang=ang, seed=10)
    nt = 1 if 0 in done else 0
    nf = 1 if 1 in done else 0
    _hud_wide(ctx, "NGÀY 2 · MIẾNG ĂN ĐẦU TIÊN", [18, 72, 48, 30],
              "Bụng đói báo đỏ — đi chặt gỗ làm rìu trước đã!" if u < walk_span else "Bổ! Bổ nữa! Cây này gánh đủ gỗ làm giáp…")
    _mission_text(ctx, f"Rìu Đá: Cành {nt}/1 · Đá Lửa {nf}/1" + (" · Gỗ đủ!" if u >= 0.95 else ""), seed=502)


def _durbar_wide(ctx, x, y, label, frac, w=360):
    ctx.save()
    K.draw_text(ctx, label, x, y - 8, K.FONT_SANS, 24, "ink", "lm")
    K.shape(ctx, [(x, y + 8), (x + w, y + 8), (x + w, y + 34), (x, y + 34)], "paper_lt", "ink", 2.4, seed=601, amp=0.6, smooth=False, fill_alpha=0.92)
    fw = max(2.0, w * max(0.0, min(1.0, frac)))
    K.shape(ctx, [(x, y + 8), (x + fw, y + 8), (x + fw, y + 34), (x, y + 34)], "umber" if frac > 0.35 else "red", None, 0, seed=602, amp=0.5, smooth=False)
    ctx.restore()


def shot_w02_side_axe(ctx, lt, dur):
    """Ngày 2 NGANG CẬN: sổ tay chỉ Rìu Đá -> chế -> bổ thử -> thân rìu NỨT (durbar tụt) -> chế lại
    -> may Ba Lô Cỏ đeo lên lưng. u theo nhịp lời."""
    u = lt / max(0.01, dur)
    _bg_wide(ctx, lt)
    FM.pine_side(ctx, 975, GY + 30, 4.4, seed=31, tone=0.15, sway=0.4 * math.sin(lt * 1.3))
    _logs(ctx, 1170, GY + 66, n=3, seed=55)
    crafted = u >= 0.22
    broken = u >= 0.58
    recrafted = u >= 0.74
    wearing = u >= 0.88
    if wearing:
        bx = 770 - 7.6 * 3.55
        by = GY - 44.6 * 3.55 + 0.5 * math.sin(lt * 2.4)
        P2.backpack(ctx, bx, by, s=1.7, seed=30, worn=True)
    K.blob(ctx, 776, GY + 16, 74.0, K.mix("ink", "umber_dk", 0.35), seed=3100, sx=1.35, sy=0.30, alpha=0.34)
    pp = pose(x=770, y=GY, s=3.55, facing=1, crouch=2.6, lean=0.03, bob=0.5 * math.sin(lt * 2.4),
              head_tilt=-0.03, gaze=(0.6, 0.05), foot_near=(3.4, 0.0), foot_far=(-2.8, 0.0),
              hand_near=(16.0, -50.0), hand_far=(-3.0, -36.0),
              cloak=-0.4 * math.sin(lt * 1.9), hair=-0.2 * math.sin(lt * 2.1))
    anchors = RIG.draw(ctx, pp, expr="worried" if broken and not recrafted else "hopeful")
    hx, hy = anchors["hand_near"]
    if crafted and not broken:
        chop = math.sin(lt * 5.2) if u < 0.58 else 0.4
        P2.axe(ctx, hx + 20, hy + 4, s=1.6, ang=0.75 + 0.5 * chop, seed=10)
        if u < 0.58 and chop > 0.88:  # lưỡi chạm thân: mảnh gỗ văng tại điểm chạm (975, GY-115)
            for _k in range(3):
                K.blob(ctx, 968 + _k * 11, GY - 118 - _k * 9, 6.5, "umber_lt", seed=950 + _k, alpha=0.95)
    elif broken and not recrafted:
        P2.axe(ctx, hx + 20, hy + 30, s=1.6, ang=1.5, broken=True, seed=10)
        K.draw_text(ctx, "NỨT!", hx + 70, hy - 60, K.FONT_BLACK, 44, "red", "cm")
    elif recrafted:
        P2.axe(ctx, hx + 20, hy + 4, s=1.6, ang=0.4, seed=12)
    if (0.10 <= u < 0.22) or (0.66 <= u < 0.74):
        uu = ((u - 0.10) / 0.12) if u < 0.3 else ((u - 0.66) / 0.08)
        K.glow(ctx, hx + 30, hy, 80 + 150 * uu, "fire_lt", 0.30 * (1 - uu * 0.5), additive=True)
    if u < 0.55:
        _book_wide(ctx, 1520, GY - 200, s=1.45, t=lt)
    if crafted:
        frac = 1.0 - max(0.0, (u - 0.22) / 0.36) * 0.72 if not recrafted else 0.28 + max(0.0, (u - 0.74) / 0.26) * 0.72
        _durbar_wide(ctx, 60, 150, "RÌU ĐÁ", frac)
    sub = ("Quyển sách lật trang: Rìu Đá — một cành, một đá lửa, ít cỏ buộc dây." if u < 0.22 else
           "Bổ thử một nhát… gỗ văng tung tóe!" if u < 0.45 else
           "Nứt rồi! Đồ nghề dùng mãi cũng mòn — buộc lại dây, tra đá mới." if u < 0.74 else
           "Rìu thứ hai xong! May thêm Ba Lô Cỏ đeo lên lưng nữa." if u < 0.88 else
           "Có rìu, có ba lô — mai đi tìm đá vàng dựng máy!")
    _hud_wide(ctx, "NGÀY 2 · MIẾNG ĂN ĐẦU TIÊN", [24, 70, 52, 25], sub)
    _mission_text(ctx, "Ba Lô Cỏ: +8 ô" if wearing else "Nhiệm vụ: Chế Rìu Đá · May Ba Lô", seed=503)


def shot_w03_side_science(ctx, lt, dur):
    """Ngày 3 NGANG CẬN: đào đá vân vàng (u<0.13) -> xếp đá/gỗ/bánh răng dựng Máy Khoa Học (0.13-0.47)
    -> máy rung, ù ù, vòng sáng lạnh lan khắp bãi cỏ (0.47-0.78) -> sổ tay mở trang Lửa Trại Đá + Nồi
    -> mặt trời tắt, sương mực bò lên cổ chân Vối (u>=0.80)."""
    u = lt / max(0.01, dur)
    dusk = max(0.0, min(1.0, (u - 0.78) / 0.14)) * 0.88
    _bg_wide(ctx, lt, dusk=dusk)
    for i, gx in enumerate([180, 500, 1005]):
        PR.boulder(ctx, gx, GY + 24, 2.2, seed=120 + i, tone=0.15)
    K.blob(ctx, 985, GY + 40, 26.0, K.mix("fire_lt", "umber_lt", 0.5), seed=121, sx=1.3, sy=0.5, alpha=0.8)  # vân vàng
    built = u >= 0.47
    mining = u < 0.13
    building = 0.13 <= u < 0.47
    # Vối: đào tại chỗ -> tiến tới bệ máy lắp khung -> đứng cạnh máy ngắm, sợ
    expr = "worried" if u >= 0.73 else ("hopeful" if built or building else "tense")
    _bu = max(0.0, min(1.0, (u - 0.13) / 0.34))
    _vx = 770 + 330 * _bu * _bu * (3 - 2 * _bu)
    if u >= 0.73:
        _vx -= 42 * max(0.0, min(1.0, (u - 0.73) / 0.12))  # sợ lùi lại nửa bước
    K.blob(ctx, _vx + 6, GY + 16, 74.0, K.mix("ink", "umber_dk", 0.35), seed=3100, sx=1.35, sy=0.30, alpha=0.34)
    _shiver = 1.5 * math.sin(lt * 42.0) if u >= 0.73 else 0.0
    pp = pose(x=_vx + _shiver, y=GY, s=3.55, facing=1, crouch=2.6, lean=0.03, bob=0.5 * math.sin(lt * 2.4),
              head_tilt=-0.03, gaze=(0.6, 0.05), foot_near=(3.4, 0.0), foot_far=(-2.8, 0.0),
              hand_near=(16.0, -50.0), hand_far=(-3.0, -36.0),
              cloak=-0.4 * math.sin(lt * 1.9), hair=-0.2 * math.sin(lt * 2.1))
    anchors = RIG.draw(ctx, pp, expr=expr)
    hx, hy = anchors["hand_near"]
    if mining:
        dig = math.sin(lt * 5.6)
        P2.axe(ctx, hx + 22, hy + 8, s=1.5, ang=1.0 + 0.55 * dig, seed=14)
        if 0.02 < u < 0.12 and abs(math.sin(lt * 5.6)) > 0.92:
            for k in range(3):
                K.blob(ctx, 968 + k * 24, GY - 34 - k * 10, 6.0, K.mix("paper_sh", "ink_mist", 0.4), seed=130 + k, alpha=0.9)
            _label_pop(ctx, 1005, GY - 60, "+1 Đá Vàng", ((u - 0.02) / 0.10), seed=131)
    if building:
        uu = (u - 0.13) / 0.34
        n_stone = int(min(1.0, uu / 0.40) * 5)
        for i in range(n_stone):
            PR.boulder(ctx, 1240 + i * 46, GY + 26, 1.5, seed=140 + i, tone=0.3)
        if uu > 0.42:
            _fr = min(1.0, (uu - 0.42) / 0.20)
            K.shape(ctx, [(1260, GY - 30 - 90 * _fr), (1470, GY - 30 - 90 * _fr), (1470, GY - 30), (1260, GY - 30)],
                    K.mix("umber", "umber_dk", 0.3), "ink", 3.0, seed=141, amp=0.8, smooth=False)
        if uu > 0.76:
            K.blob(ctx, 1365, GY - 78, 26.0, K.mix("fire_lt", "umber_lt", 0.45), seed=142, alpha=0.95)
            K.blob(ctx, 1365, GY - 78, 13.0, "paper_lt", seed=143, alpha=0.9)
    if built:
        P2.science_machine(ctx, 1365, GY - 30, s=1.5, t=lt, seed=50)
        # máy rung khi mới tỉnh (u 0.47-0.60) + vòng sáng lạnh lan khắp cỏ (0.47-0.95)
        if u < 0.62:
            for k in range(3):
                dx = (k - 1) * 4.5 * math.sin(lt * 34.0 + k)
                K.blob(ctx, 1365 + dx, GY - 90 - k * 16, 4.0, "paper_lt", seed=144 + k, alpha=0.75)
        if u < 0.95:
            uu = max(0.0, min(1.0, (u - 0.47) / 0.48))
            rr = 30 + 620 * uu
            n_r = 14
            for k in range(n_r):
                a = k / n_r * math.tau + lt * 0.7
                ex, ey = 1365 + math.cos(a) * rr, GY - 60 + math.sin(a) * rr * 0.42
                K.blob(ctx, ex, ey, 5.0 + 2.0 * math.sin(lt * 6 + k), "fire_lt", seed=150 + k, alpha=0.75 * (1.0 - uu * 0.78))
            K.glow(ctx, 1365, GY - 70, 130 + 70 * uu, "fire_lt", 0.20 * (1.0 - uu * 0.5), additive=True)
    if 0.26 <= u < 0.83:
        _book_wide(ctx, 540, GY - 210, s=1.35, t=lt)
    if u >= 0.80:
        # sương mực bò lên cổ chân Vối
        nu = max(0.0, min(1.0, (u - 0.80) / 0.10))
        for k in range(5):
            bx = _vx - 26 + k * 13
            hgt = 18 + 36 * nu * (0.6 + 0.4 * math.sin(lt * 3.0 + k * 1.7))
            K.brush(ctx, [(bx, GY + 10), (bx + 6 * math.sin(lt * 2.2 + k), GY + 10 - hgt * 0.5),
                          (bx - 4 * math.sin(lt * 2.6 + k), GY + 10 - hgt)],
                    3.4, K.mix("ink", "ink_mist", 0.4), seed=160 + k, amp=0.5, alpha=0.9 * nu)
    if 0.10 < u < 0.26 and not built:
        uu = (u - 0.10) / 0.16
        K.glow(ctx, hx + 30, hy, 70 + 120 * uu, "fire_lt", 0.26 * (1 - uu * 0.5), additive=True)
    sub = ("Đào đá vân vàng cả buổi mới đủ bộ… bụng lại réo rồi." if u < 0.13 else
           "Xếp đá, dựng khung, gắn bánh răng vàng — cạch một tiếng!" if u < 0.47 else
           "Máy ù ù như vừa tỉnh dậy, vòng sáng lạnh lan khắp bãi cỏ." if u < 0.78 else
           "Trời tối rồi — sương mực bò lên cổ chân, phải tìm than ngay!")
    _hud_wide(ctx, "NGÀY 3 · MÁY KHOA HỌC ĐẦU TIÊN", [20, 66, 58, 20], sub)


def shot_w04_td_pig(ctx, lt, dur):
    """Ngày 4 TRÊN-XUỐNG: đi sâu vào rừng -> Làng Heo hiện ra, Vối dừng xa dè chừng
    -> trên đường về nhặt Than từ cây cháy (mốc mở công thức Ngày 4-5)."""
    u = lt / max(0.01, dur)
    pts = [(900.0, 900.0), (1700.0, 830.0), (2250.0, 760.0)]
    segs, total = _upath(pts, pause=0.85)
    walk_span = 0.60
    if u < walk_span:
        vx_w, vy_w, walking, bend, done = _upos(u / walk_span * 0.999, segs, total, pts)
    else:
        vx_w, vy_w, walking, bend, done = (2250.0, 760.0, False, None, {0, 1, 2})
    # than nằm ở điểm nhặt 2 (chặng về sẽ kể trong lời cuối)

    def voi_fn():
        _voi_w(ctx, lt, 960, y=600, expr="worried" if u >= walk_span else "hopeful",
               walk_ph=(lt * 13.0) if walking else None,
               bend=bend is not None)

    extras = [(560.0, "pighouse1", 2750.0, 560.0, 1.35, 70),
              (505.0, "pighouse2", 3120.0, 505.0, 1.05, 71),
              (830.0, "charcoal", 1700.0, 830.0, 0, 703)]

    def extra_draw(kind, sx, sy, s, sd, wx, wy):
        if kind.startswith("pighouse"):
            PDL.pig_house(ctx, sx, sy - 30 * s, s=s, t=lt, lit=(sd == 70), seed=sd)
        elif kind == "charcoal":
            picked = u >= 0.62
            K.shape(ctx, [(sx - 52, sy - 8), (sx + 30, sy - 16), (sx + 58, sy + 10), (sx - 30, sy + 16)],
                    "ink" if not picked else "ink_soft", "ink", 2.4, seed=sd, amp=0.8, smooth=False)
            K.brush(ctx, [(sx - 30, sy + 2), (sx + 30, sy - 4)], 2.4, "paper_sh", seed=sd + 1, amp=0.5, alpha=0.6, pass2=False)
            if picked:
                _label_pop(ctx, sx, sy, "+1 Than Củi", min(1.0, (u - 0.62) / 0.10), seed=sd)

    _td_draw(ctx, lt, vx_w, vy_w, voi_fn, extras, extra_draw)
    sub = ("Lần theo đường mòn vào sâu trong rừng… mùi khói bếp ở đâu đây?" if u < 0.35 else
           "Qua tán cây — Làng Heo kìa! Nhà gỗ cao vút, khói bếp nghi ngút." if u < walk_span else
           "Đứng xa nhìn trộm thôi… dại gì chọc vào cả một làng heo!")
    _hud_wide(ctx, "NGÀY 4 · LÀNG HEO", [38, 78, 50, 22], sub)
    _mission_text(ctx, "Than Củi: 1/1 — mở công thức lửa đá!" if u >= 0.62 else "Đích đến: Làng Heo (chỉ nhìn, không chọc)", seed=504)


def shot_w04_side_firepit(ctx, lt, dur):
    """Ngày 4 NGANG CẬN: đặt viên đá cuối (u<0.12) -> lửa bùng lên (0.12+) -> mắt đen trong rừng (0.265+)
    -> bóng thò tay vào rồi rụt lại xèo xèo (0.46-0.64) -> Vối ăn quả mọng sống (0.60-0.76)
    -> đói réo, Sổ Tay mở trang cuối: ngày mai dựng Nồi Nấu (u>=0.83)."""
    u = lt / max(0.01, dur)
    dusk = max(0.0, min(1.0, (u - 0.12) / 0.15)) * 0.85
    night = max(0.0, min(1.0, (u - 0.26) / 0.12))
    _bg_wide(ctx, lt, dusk=dusk, night=night)
    P2.science_machine(ctx, 360, GY - 20, s=1.15, t=lt, seed=50)
    cx, cy = 1030, GY + 24
    fire_lit = u >= 0.12
    fuel = max(0.15, 1.0 - u * 0.30)
    if not fire_lit:
        n = int(min(1.0, u / 0.11) * 12)
        for i in range(n):
            a = i / 12 * math.tau + 0.26
            PR.boulder(ctx, cx + math.cos(a) * 105, cy + math.sin(a) * 30, 1.35, seed=160 + i, tone=0.3)
        K.shape(ctx, [(cx - 52, cy + 8), (cx + 52, cy + 8), (cx + 40, cy - 8), (cx - 40, cy - 8)],
                "umber_dk", "ink", 2.6, seed=161, amp=0.7, smooth=False)
    else:
        for i in range(12):
            a = i / 12 * math.tau + 0.26
            PR.boulder(ctx, cx + math.cos(a) * 105, cy + math.sin(a) * 30, 1.35, seed=160 + i, tone=0.3)
        PDL.fire_pit(ctx, cx, cy, s=1.55, t=lt, lit=True, fuel=fuel, seed=10)
        K.glow(ctx, cx, cy - 30, 150 + 60 * min(1.0, (u - 0.12) / 0.12), "fire", 0.38, additive=True)
        if u < 0.30:  # tia lửa bùng lên lúc mới châm
            uu = (u - 0.12) / 0.18
            for k in range(10):
                a = K.h01(171, k, int(lt * 12)) * math.tau
                rr = 16 + (30 + 60 * uu) * (0.4 + 0.6 * K.h01(172, k, int(lt * 12)))
                K.blob(ctx, cx + math.cos(a) * rr, cy - 30 - uu * 40 * K.h01(173, k, int(lt * 30)), 4.0, "fire_lt", seed=180 + k, alpha=0.95 * (1 - 0.6 * uu))
    K.blob(ctx, 871, GY + 16, 74.0, K.mix("ink", "umber_dk", 0.35), seed=3100, sx=1.35, sy=0.30, alpha=0.34)
    pp = pose(x=865, y=GY, s=3.55, facing=1, crouch=2.6, lean=0.03, bob=0.5 * math.sin(lt * 2.4),
              head_tilt=-0.03, gaze=(0.6, 0.05), foot_near=(3.4, 0.0), foot_far=(-2.8, 0.0),
              hand_near=(14.0, -44.0), hand_far=(-3.0, -36.0),
              cloak=-0.4 * math.sin(lt * 1.9), hair=-0.2 * math.sin(lt * 2.1))
    anchors = RIG.draw(ctx, pp, expr="worried" if u >= 0.75 else ("hopeful" if fire_lit else "worried"))
    hx, hy = anchors["hand_near"]
    if not fire_lit and u > 0.04:
        K.blob(ctx, hx + 30, hy + 10, 5.0, "fire_lt", seed=170, alpha=0.95)
    if fire_lit and u < 0.30:
        for k in range(8):
            a = K.h01(171, k, int(lt * 12)) * math.tau
            rr = 16 + K.h01(172, k, int(lt * 12)) * 46
            K.blob(ctx, cx + math.cos(a) * rr, cy - 24 + math.sin(a) * rr * 0.7, 4.0, "fire_lt", seed=180 + k, alpha=0.95)
    # mắt đen trong rừng (u 0.265 - 0.48)
    if 0.26 <= u < 0.50:
        eu = max(0.0, min(1.0, (u - 0.26) / 0.06))
        for k, (ex, ey) in enumerate([(190, 330), (330, 300), (250, 430), (1600, 320), (1730, 360), (1520, 410), (310, 380)]):
            blink = 1.0 if (k % 3 != 1 or math.sin(lt * 1.7 + k) > -0.2) else 0.25
            K.blob(ctx, ex, ey, 9.0 * eu, "paper_lt", seed=190 + k, alpha=0.92 * blink)
            K.blob(ctx, ex, ey, 4.0 * eu, "red", seed=200 + k, alpha=0.95 * blink)
    # bóng đen thò tay vào rìa sáng rồi rụt ra (u 0.46 - 0.64)
    if 0.46 <= u < 0.65:
        for k in range(4):
            ang = math.pi * (1.05 + 0.9 * k / 3.0)  # phía phải/trên
            bx = cx + math.cos(ang) * 170
            by = cy + math.sin(ang) * 80 - 10
            reach = 0.5 + 0.5 * math.sin(lt * 4.2 + k * 1.9)
            tx = bx - math.cos(ang) * 58 * reach
            ty = by - math.sin(ang) * 36 * reach
            K.brush(ctx, [(bx, by), ((bx + tx) / 2, (by + ty) / 2 - 8), (tx, ty)], 7.0, "ink", seed=220 + k, amp=0.6, alpha=0.9)
            if reach > 0.86:
                K.draw_text(ctx, "XÈO!", tx - 10, ty - 26, K.FONT_BLACK, 24, "fire_lt", "cm")
    # ăn quả mọng sống (u 0.58 - 0.76), ăn xong buông tay đói (u>=0.76)
    if 0.58 <= u < 0.76:
        munch = 0.5 + 0.5 * math.sin(lt * 3.4)
        K.blob(ctx, hx + 26 - munch * 10, hy + 6 - munch * 16, 8.0, "red", seed=181, alpha=0.97)
    if u >= 0.83:
        _book_wide(ctx, 1510, GY - 225, s=1.35, t=lt)
    if night > 0.01:
        _night_wide(ctx, (cx, cy - 40), 430, night)
        K.glow(ctx, cx, cy - 30, 240, "fire", 0.3 * night, additive=True)
    sub = ("Xếp viên đá cuối quanh đống củi — lửa trại đá sắp thành hình!" if u < 0.12 else
           "Lửa bùng lên, hắt hơi ấm đỏ rực khắp bãi cỏ." if u < 0.26 else
           "Trong rừng, hàng chục con mắt đen lần lượt mở ra…" if u < 0.48 else
           "Chúng thò tay vào rìa sáng rồi rụt lại XÈO XÈO — lửa còn, chúng chưa dám!" if u < 0.62 else
           "Ăn vụn quả mọng sống cầm hơi… nhưng bụng vẫn đói cồn cào." if u < 0.83 else
           "Trang cuối Sổ Tay: ngày mai, dựng Nồi Nấu Ăn, nấu một bữa tử tế!")
    _hud_wide(ctx, "NGÀY 4 · LỬA TRẠI ĐÁ ĐẦU TIÊN", [30, 74, 44, 18], sub)
    _mission_text(ctx, "Nhiệm vụ: Lửa Trại Đá — cháy cố định" if fire_lit else "Nhiệm vụ: Xếp đá dựng Lửa Trại Đá", seed=505)


def shot_w05_side_crock(ctx, lt, dur):
    """Ngày 5 NGANG CẬN (cao trào tập): Nồi Nấu Ăn cạnh lửa+máy -> bỏ thịt/quả vào nồi (không lộ công thức trước?)
    -> chờ bốc khói -> Thịt Viên đầu tiên -> ăn hồi máu -> hoàng hôn tiếng hú chó săn + stinger mắt."""
    u = lt / max(0.01, dur)
    dusk = max(0.0, min(1.0, (u - 0.78) / 0.22)) * 0.85
    _bg_wide(ctx, lt, dusk=dusk)
    P2.science_machine(ctx, 330, GY - 10, s=1.2, t=lt, seed=50)
    PDL.fire_pit(ctx, 800, GY + 16, s=1.35, t=lt, lit=True, fuel=0.8, seed=10)
    pot_state = "cooking" if 0.32 <= u < 0.72 else ("done" if u >= 0.72 else "idle")
    PDL.crock_pot(ctx, 1330, GY - 16, s=1.5, t=lt, state=pot_state, seed=20)
    # nguyên liệu bay vào nồi ở đầu shot
    if u < 0.32:
        for k, (ox, oy, col) in enumerate([(1205, GY - 170, "red_dk"), (1225, GY - 145, "red"), (1245, GY - 175, "sage_dk")]):
            f = max(0.0, min(1.0, (u - 0.05 - k * 0.07) / 0.12))
            if f <= 0:
                continue
            ix = ox + (1330 - ox) * f
            iy = oy + (GY - 130 - oy) * f - math.sin(f * math.pi) * 70
            K.blob(ctx, ix, iy, 13.0, col, seed=200 + k, alpha=0.97)
    if 0.32 <= u < 0.72:  # khói bốc
        for k in range(4):
            yy = GY - 150 - ((lt * 40 + k * 47) % 130)
            K.blob(ctx, 1330 + 18 * math.sin(lt * 2 + k * 2.1), yy, 13.0, "paper_lt", seed=210 + k, alpha=0.5)
    K.blob(ctx, 1146, GY + 16, 74.0, K.mix("ink", "umber_dk", 0.35), seed=3100, sx=1.35, sy=0.30, alpha=0.34)
    pp = pose(x=1140, y=GY, s=3.55, facing=1, crouch=2.6, lean=0.03, bob=0.5 * math.sin(lt * 2.4),
              head_tilt=-0.03, gaze=(0.65, 0.05), foot_near=(3.4, 0.0), foot_far=(-2.8, 0.0),
              hand_near=(16.0, -46.0), hand_far=(-3.0, -36.0),
              cloak=-0.4 * math.sin(lt * 1.9), hair=-0.2 * math.sin(lt * 2.1))
    anchors = RIG.draw(ctx, pp, expr="hopeful" if u >= 0.72 else "tense")
    hx, hy = anchors["hand_near"]
    if u >= 0.72:  # bát Thịt Viên trong tay -> ăn
        K.blob(ctx, hx + 34, hy + 14, 21.0, "paper_dk", seed=220, sx=1.25, sy=0.55, alpha=0.98)
        K.blob(ctx, hx + 34, hy + 4, 12.0, K.mix("umber", "red_dk", 0.35), seed=221, sx=1.15, sy=0.8, alpha=0.98)
        K.glow(ctx, hx + 34, hy + 6, 60, "fire_lt", 0.25, additive=True)
        if 0.72 <= u < 0.86:
            _label_pop(ctx, 1330, GY - 160, "THỊT VIÊN!", min(1.0, max(0.0, (u - 0.72) / 0.08)), seed=222)
    if u >= 0.86:  # hoàng hôn + mắt chó trong tối mép rừng + cảnh báo đỏ
        for k in range(3):
            ex = 1560 + k * 150
            ey = 520 + (k % 2) * 90
            for sgn in (-1, 1):
                K.blob(ctx, ex + sgn * 19, ey, 8.0, "fire_lt", seed=230 + k * 2, alpha=0.9)
                K.blob(ctx, ex + sgn * 19, ey, 3.4, "ink", seed=231 + k * 2, alpha=0.9)
        K.shape(ctx, [(1180, 210), (1780, 210), (1780, 290), (1180, 290)], "red_dk", "ink", 3.0, seed=232, amp=0.8, smooth=False, fill_alpha=0.94)
        K.draw_text(ctx, "ĐÊM MAI: ĐÀN CHÓ SĂN!", 1480, 258, K.FONT_BLACK, 38, "paper_lt", "cm")
    hungry = 30 if u < 0.72 else 58
    sub = ("Xếp than làm bếp, đặt nồi gang lên — Nồi Nấu Ăn đầu tiên!" if u < 0.20 else
           "Một miếng thịt, ba quả mọng vào nồi… đậy nắp và chờ thôi." if u < 0.40 else
           "Nắp hé ra — bát Thịt Viên nóng hổi bốc khói nghi ngút!" if u < 0.72 else
           "Ăn một miếng là bụng dịu xuống, máu hồi lên, đầu óc tỉnh hẳn!" if u < 0.86 else
           "Nhưng từ rừng sâu… tiếng hú gọi bầy đầu tiên vang lên!")
    _hud_wide(ctx, "NGÀY 5 · NỒI CƠM ĐẦU TIÊN", [hungry, 88, 40, 18], sub)
    _mission_text(ctx, "Thịt sẽ thối rữa — ăn trong ngày!" if u >= 0.72 else "Nhiệm vụ: Dựng Nồi Nấu Ăn", seed=506)


def shot_w00_inkfall(ctx, lt, dur):
    """MỞ ĐẦU BỊ THIẾU: hộp mực đổ -> mực trườn quấn cổ chân -> xoáy kéo Vối rơi tõm từ vũng mực xuống cỏ.
    u = lt/dur: 0-0.28 hộp mực đổ & mực trườn · 0.28-0.56 xoáy nuốt Vối · 0.56-1 rơi từ vũng mực xuống cỏ."""
    u = lt / max(0.01, dur)
    # nền đồng cỏ trên-xuống / chiều nghiêng
    ctx.save()
    for i in range(10):
        c = K.mix((0.68, 0.78, 0.88), (0.97, 0.93, 0.84), i / 9.0)
        ctx.set_source_rgba(c[0], c[1], c[2], 1.0)
        ctx.rectangle(0, i * 30, W, 32)
        ctx.fill()
    ctx.set_source_rgba(*K.mix("paper_lt", "paper", 0.35), 1.0)
    ctx.rectangle(0, 290, W, H - 290)
    ctx.fill()
    ctx.restore()
    for i in range(12):
        K.blob(ctx, 80 + i * 165, GY + 180 + (i % 3) * 50, 150.0,
               K.mix("sage", "paper_sh", 0.3 + 0.2 * K.h01(91, i)), seed=9100 + i, sx=1.3, sy=0.6, alpha=0.35)
    for i in range(6):
        FM.pine_top(ctx, 120 + i * 340, 380 + (i % 2) * 40, 0.75, seed=300 + i, stage=3, t=lt)
    for i in range(5):
        FM.grass_tuft_top(ctx, 150 + i * 380, GY + 120, 0.9, seed=600 + i, t=lt)
    FM.berry_bush_top(ctx, 1680, GY + 80, 1.0, seed=701, t=lt)
    if u < 0.56:
        # hộp mực trên bàn gỗ góc trái đổ nghiêng, dòng mực đen trườn tới chân Vối
        K.shape(ctx, [(90, 300), (330, 300), (350, 420), (70, 420)], K.mix("umber", "umber_dk", 0.3), "ink", 3.0, seed=801, amp=0.8, smooth=False)
        tilt = min(1.0, u / 0.18)
        ctx.save(); ctx.translate(210, 290); ctx.rotate(0.9 * tilt); ctx.translate(-210, -290)
        K.shape(ctx, [(155, 210), (275, 210), (275, 290), (155, 290)], "ink", "ink", 2.6, seed=802, amp=0.6, smooth=False)
        K.shape(ctx, [(165, 220), (265, 220), (265, 275), (165, 275)], "paper_lt", "ink", 2.0, seed=803, amp=0.5, smooth=False, fill_alpha=0.9)
        K.draw_text(ctx, "MỰC", 215, 252, K.FONT_BLACK, 26, "ink", "cm")
        ctx.restore()
        # vũng mực loang dần về phía Vối
        reach = max(0.0, min(1.0, (u - 0.08) / 0.40))
        K.blob(ctx, 300 + reach * 420, GY + 80, 60 + reach * 120, "ink", seed=810, points=16, amp=0.18, sx=1.5, sy=0.42, alpha=0.96)
        for k in range(4):
            K.brush(ctx, [(280 + k * 20, GY + 60), (300 + reach * 420 + (k - 1.5) * 30, GY + 80 + (k % 2) * 18)],
                    6.0, "ink", seed=820 + k, amp=2.0, pass2=False)
        # Vối đứng giật mình, mực quấn cổ chân rồi xoáy kéo xuống
        pull = max(0.0, min(1.0, (u - 0.30) / 0.26))
        K.blob(ctx, 830, GY + 40, 130 * (0.5 + pull), "ink", seed=830, sx=1.4, sy=0.42, alpha=0.9)
        for k in range(3):
            a = lt * 7 + k * 2.1
            K.brush(ctx, [(760 + math.cos(a) * 60, GY + 20 + math.sin(a) * 20),
                          (900 + math.cos(a + 2) * 100, GY - 60 + math.sin(a + 2) * 60)],
                    8.0, "ink", seed=840 + k, amp=3.0, pass2=False)
        if pull < 0.92:
            sc = 1.0 - pull * 0.45
            ctx.save(); ctx.translate(830, GY - pull * 60); ctx.scale(sc, sc); ctx.translate(-830, -GY)
            _voi_w(ctx, lt, 830, y=GY, expr="scared", bend=pull > 0.15)
            ctx.restore()
    else:
        # RƠI TỮ VŨNG MỰC XUỐNG THẢM CỎ: vũng mực đen trên cao (cổng) -> Vối rơi tõm -> splash mực -> nằm hoa mắt -> đứng dậy
        v = (u - 0.56) / 0.44
        # vũng mực/vòng xoáy ở phía trên như cái miệng vừa nhả cậu ra
        K.blob(ctx, 830, 300, 150 + 40 * math.sin(lt * 5), "ink", seed=850, points=18, amp=0.2, sx=1.35, sy=0.55, alpha=0.95 * (1 - v * 0.4))
        K.glow(ctx, 830, 300, 210, "dusk", 0.25, additive=True)
        if v < 0.42:
            f = v / 0.42
            fy = 300 + (GY - 300) * (f ** 1.5)
            sc = 0.45 + 0.55 * f
            ctx.save(); ctx.translate(830, fy); ctx.rotate(0.8 * (1 - f)); ctx.scale(sc, sc); ctx.translate(-830, -fy)
            _voi_w(ctx, lt, 830, y=fy, expr="scared")
            ctx.restore()
        else:
            land = (v - 0.42) / 0.58
            K.blob(ctx, 830, GY + 80, 90 + 90 * land, "ink", seed=860, sx=1.6, sy=0.35, alpha=0.85 * (1 - land * 0.4))
            for k in range(8):
                a = k / 8 * math.tau
                rr = 40 + 160 * min(1.0, land * 2.2)
                K.blob(ctx, 830 + math.cos(a) * rr, GY + 60 + math.sin(a) * rr * 0.35 - 40 * math.sin(min(1.0, land * 2) * math.pi),
                       8.0 * (1 - land * 0.5), "ink", seed=870 + k, alpha=0.9)
            if land < 0.55:
                # nằm ngửa/gập người hoa mắt trên cỏ
                ctx.save(); ctx.translate(830, GY + 30); ctx.rotate(0.42 * (1 - land / 0.55)); ctx.translate(-830, -GY)
                _voi_w(ctx, lt, 830, y=GY, expr="scared", gp=1.0)
                ctx.restore()
                for k in range(4):
                    a = lt * 6 + k * 1.57
                    K.blob(ctx, 830 + math.cos(a) * 60, GY - 270 + math.sin(a) * 20, 8.0, "fire_lt", seed=880 + k, alpha=0.95)
            else:
                _voi_w(ctx, lt, 830, y=GY, expr="worried", gp=0.6)
        if v > 0.75:
            _book_wide(ctx, 1280, GY - 30, s=1.15 + 0.25 * ((v - 0.75) / 0.25), t=lt)
    sub = ("Hộp mực đổ... thứ mực đen trườn dậy như có linh hồn!" if u < 0.28 else
           "Mực quấn chặt lấy cổ chân, kéo Vối vào dòng xoáy đen kịt!" if u < 0.56 else
           "Rơi cái bụp từ vũng mực xuống thảm cỏ... hoa mắt, ướt sũng, lạnh cóng!")
    _hud_wide(ctx, "NGÀY 1 · RƠI XUỐNG XỨ MỰC", [84, 92, 22, 92], sub)


SHOTS = {"w01_day1": shot_w01, "w02_day2": shot_w02, "w02_follow": shot_w02_follow,
         "w02_topdown": shot_w02_topdown, "w01_td_gather": shot_w01_td_gather,
         "w01_side_craft": shot_w01_side_craft,
         "w03_day4": shot_w03, "w04_base5": shot_w04}
# shot theo timeline ngang Ngày 1-5: tên -> (hàm, độ dài mẫu để scale; None = hàm nhận (lt,dur))
SHOTS_U = {
    "w00_inkfall": (shot_w00_inkfall, None),
    "w01_td_gather": (shot_w01_td_gather, GATHER_END),
    "w01_side_craft": (shot_w01_side_craft, None),
    "w02_td_chop": (shot_w02_td_chop, None),
    "w02_side_axe": (shot_w02_side_axe, None),
    "w03_side_science": (shot_w03_side_science, None),
    "w04_td_pig": (shot_w04_td_pig, None),
    "w04_side_firepit": (shot_w04_side_firepit, None),
    "w05_side_crock": (shot_w05_side_crock, None),
}
_SUB_OVERRIDE = None


def render(ctx, shot, t, dur=30.0):
    """shot tĩnh cho QA: shot mẫu cũ nhận t tuyệt đối; shot mới nhận (lt=t, dur)."""
    if shot in SHOTS_U:
        fn, scale = SHOTS_U[shot]
        if scale:
            fn(ctx, t)
        else:
            fn(ctx, t, dur)
    else:
        SHOTS[shot](ctx, t)


def _subtitle_chunk(t, TL):
    """Phụ đề 3-5 chữ/đợt chia đều trong [t0,t1] của dòng đang đọc (chuẩn xưởng)."""
    for (a, b, text) in TL.LINES:
        if a <= t < b:
            words = text.split()
            chunks, cur = [], []
            for wd in words:
                cur.append(wd)
                if len(cur) >= 4:
                    chunks.append(" ".join(cur)); cur = []
            if cur:
                chunks.append(" ".join(cur))
            if not chunks:
                return ""
            idx = int((t - a) / max(0.001, b - a) * len(chunks))
            return chunks[min(idx, len(chunks) - 1)]
    return ""


def render_timeline(ctx, t):
    """Dispatch theo timeline_wide_ep01 (Ngày 1-5): shot theo BOUNDS, phụ đề chunk + HUD đúng ngày."""
    global _SUB_OVERRIDE
    import timeline_wide_ep01 as TL
    idx = 0
    for i in range(len(TL.SHOT_NAMES)):
        if TL.BOUNDS[i] <= t < TL.BOUNDS[i + 1]:
            idx = i
            break
    else:
        idx = len(TL.SHOT_NAMES) - 1
    lt = t - TL.BOUNDS[idx]
    dur = TL.BOUNDS[idx + 1] - TL.BOUNDS[idx]
    name = TL.SHOT_NAMES[idx]
    fn, scale = SHOTS_U[name]
    _SUB_OVERRIDE = _subtitle_chunk(t, TL)
    try:
        if scale:
            fn(ctx, lt / max(0.01, dur) * scale)
        else:
            fn(ctx, lt, dur)
    finally:
        _SUB_OVERRIDE = None


def render_frame_png(path, shot, t, dur=30.0):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*K.PAL["paper_lt"])
    ctx.paint()
    ctx.set_antialias(cairo.ANTIALIAS_GOOD)
    if shot == "__timeline__":
        render_timeline(ctx, t)
    else:
        render(ctx, shot, t, dur)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    surf.write_to_png(path)
    return path


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "--clip":
        outdir, shot = sys.argv[2], sys.argv[3]
        t1 = float(sys.argv[5]) if len(sys.argv) > 5 else 6.0
        t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
        os.makedirs(outdir, exist_ok=True)
        n = int(round((t1 - t0) * 30))
        for i in range(n):
            render_frame_png(os.path.join(outdir, f"f_{i:04d}.png"), shot, t0 + i / 30.0)
        print(f"clip frames: {n} -> {outdir}")
    else:
        out, shot = sys.argv[1], sys.argv[2]
        t = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
        render_frame_png(out, shot, t)
        print("OK", out, shot, t)

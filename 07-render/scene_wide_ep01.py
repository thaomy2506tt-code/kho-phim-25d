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
from voi import Voi, pose

W, H = 1920, 1080
GY = 790.0            # đường đất nơi chân nhân vật đứng
HORIZON = 430.0
RIG = Voi()
GRADE = BC.grade


def _voi_w(ctx, t, x, y=GY, expr="hopeful", facing=1, gp=0.0, walk_ph=None):
    """Vối bản ngang: bóng tiếp đất + rim light + lo lắng (áp cùng nâng cấp Tập 06)."""
    worried = expr in ("worried", "scared", "tense")
    K.blob(ctx, x + 6, y + 16, 74.0, K.mix("ink", "umber_dk", 0.35), seed=3100, sx=1.35, sy=0.30, alpha=0.34)
    K.blob(ctx, x + 6, y + 13, 46.0, K.mix("ink", "umber_dk", 0.4), seed=3101, sx=1.3, sy=0.28, alpha=0.30)
    if walk_ph is not None:
        sw = math.sin(walk_ph)
        bob = -4.2 * abs(math.sin(walk_ph)) - 1.2
        foot_n = (3.4 + 9.0 * sw, -abs(sw) * 2.0)
        foot_f = (-2.8 - 9.0 * sw, -abs(math.cos(walk_ph)) * 2.0)
        hand_n = (10.0 + 11.0 * sw, -38.0 + 2.2 * abs(sw))
        hand_f = (-3.0 - 11.0 * sw, -36.0 + 2.2 * abs(sw))
        lean = 0.16
    else:
        bob = 0.5 * math.sin(t * 2.4) - 1.4 * gp
        foot_n, foot_f = (3.4, 0.0), (-2.8, 0.0)
        hand_n = (10.0 + 4.0 * gp, -38.0 - 6.0 * gp)
        hand_f = (-3.0, -36.0)
        lean = 0.03 - 0.05 * gp
    gaze_x = 0.55 + (0.30 * math.sin(t * 0.7) if worried else 0.0)
    pp = pose(x=x, y=y, s=3.55, facing=facing, crouch=2.6 + (0.9 if worried else 0.0), lean=lean,
              bob=bob, head_tilt=-0.03 + (0.07 * math.sin(t * 0.9) if worried else 0.0),
              gaze=(gaze_x, 0.10), foot_near=foot_n, foot_far=foot_f,
              hand_near=hand_n, hand_far=hand_f,
              cloak=-0.4 * math.sin(t * 1.9), hair=-0.2 * math.sin(t * 2.1) - (0.35 if worried else 0.0))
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
        PR.pinetree(ctx, tx - camx * 0.3 % 60, HORIZON + 70, ts, seed=sd, tone=0.55, sway=0.3)
    for (bx, by, bs, sd) in ([], [(90, GY + 10, 2.6, 61), (560, GY - 6, 2.2, 62), (1420, GY + 4, 2.8, 63), (1780, GY + 12, 2.4, 64)])[0 if world else 1]:
        PR.bush(ctx, bx, by, bs, seed=sd, tone=0.3)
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
    K.draw_text(ctx, subtitle, 960, H - 50, K.FONT_SANS, 34, "paper_lt", "cm")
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
    PR.dry_grass(ctx, 420, GY + 8, 3.4, seed=11, t=t)
    PR.twig(ctx, 620, GY + 22, 3.2, seed=2, t=t)
    PR.flint(ctx, 1150, GY + 26, 3.0, seed=3, t=t, spark=True)
    _book_wide(ctx, 1620, GY - 120, s=1.05, t=t)
    _voi_w(ctx, t, 760, expr="worried")
    _hud_wide(ctx, "NGÀY 1 · BÓNG TỐI ĐẦU TIÊN", [62, 84, 35, 84], "Trước khi trời tối: 2 Cỏ Khô · 2 Cành Khô · 1 Đá Lửa")


def shot_w02(ctx, t):
    """Ngày 2 — đói báo đỏ, lần đầu chặt gỗ bằng Rìu Đá (bước khoá quãng đường, camera ngang tĩnh mẫu)."""
    _bg_wide(ctx, t)
    PR.pinetree(ctx, 1380, GY + 30, 4.6, seed=31, tone=0.15, sway=0.4 * math.sin(t * 1.3))
    _logs(ctx, 1180, GY + 66, n=4)
    PR.dry_grass(ctx, 500, GY + 14, 3.2, seed=12, t=t)
    PR.twig(ctx, 700, GY + 26, 3.0, seed=5, t=t)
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
    PR.bush(ctx, 820, GY + 6, 2.8, seed=52, tone=0.3)
    _voi_w(ctx, t, 430, expr="worried")
    _hud_wide(ctx, "NGÀY 4 · LÀNG HEO", [45, 80, 55, 22], "Nhà Heo kìa… đứng xa nhìn thôi, đừng chọc!")


def shot_w04(ctx, t):
    """Ngày 5 — căn cứ đầu: Lửa Trại Đá giữa · Máy Khoa Học trái · Nồi Nấu Ăn phải — lần đầu Thịt Viên."""
    _bg_wide(ctx, t, dusk=0.45)
    P2.science_machine(ctx, 520, GY - 40, s=1.35, t=t, seed=50)
    PDL.fire_pit(ctx, 960, GY + 10, s=1.5, t=t, lit=True, fuel=0.75, seed=10)
    PDL.crock_pot(ctx, 1420, GY - 30, s=1.45, t=t, state="done", seed=20)
    for i, (gx,) in enumerate([(240,), (1680,)]):
        PR.dry_grass(ctx, gx, GY + 16, 3.0, seed=20 + i, t=t)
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
        PR.pinetree(ctx, sx, HORIZON + 95, s, seed=200 + abs(j % 991), tone=0.6, sway=0.3)
    # lớp giữa: vật mọc theo ô 460 (cây/bụi/đá/cỏ khô/cành) — vị trí thế giới cố định
    c0 = int(math.floor((camx - 500) / 460.0)); c1 = int(math.ceil((camx + W + 500) / 460.0))
    for c in range(c0, c1 + 1):
        base_wx = c * 460.0
        h1 = K.h01(seed + 11, c); h2 = K.h01(seed + 12, c); h3 = K.h01(seed + 13, c)
        # thông trung cảnh (sau lưng nhân vật, gốc ở đường chân trời đất)
        if h1 > 0.42:
            tx = base_wx + h2 * 260 - 60 - camx
            PR.pinetree(ctx, tx, GY - 60, 2.6 + h3 * 1.5, seed=300 + abs(c % 991), tone=0.15 + h2 * 0.5, sway=0.35)
        if h2 > 0.55:
            PR.bush(ctx, base_wx + 180 + h3 * 120 - camx, GY + 8, 2.2 + h1 * 1.0, seed=400 + abs(c % 991), tone=0.3)
        if h3 > 0.68:
            PR.boulder(ctx, base_wx + 320 - camx, GY + 22, 1.8 + h1 * 0.9, seed=500 + abs(c % 991), tone=0.35)
        # cỏ khô / cành nhặt được đặt sát đường đi (tiền cảnh nhỏ, không chắn nhân vật)
        gx = base_wx + 90 + h1 * 200 - camx
        PR.dry_grass(ctx, gx, GY + 34, 3.0, seed=600 + abs(c % 991), t=t)
        if h2 > 0.6:
            PR.twig(ctx, base_wx + 210 + h3 * 160 - camx, GY + 48, 2.8, seed=700 + abs(c % 991), t=t)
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
        PR.pinetree(ctx, pine_sx + shake, GY + 24, 4.4, seed=31, tone=0.12, sway=0.3)
    else:
        fa = min(1.0, (t - walk_until - 3.6) / 0.8)
        ctx.save()
        ctx.translate(pine_sx, GY + 24); ctx.rotate(1.25 * fa); ctx.translate(-pine_sx, -(GY + 24))
        PR.pinetree(ctx, pine_sx, GY + 24, 4.4, seed=31, tone=0.2, sway=0.0)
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


def _td_tree(ctx, x, y, s=1.0, seed=1, tone=0.4):
    """Cây nhìn TỪ TRÊN: bóng tán gốc + thân ngắn + tán lá nhiều cụm đè lên nhau (kiểu DST)."""
    K.blob(ctx, x, y + 4 * s, 30 * s, K.mix("ink", "umber_dk", 0.4), seed=seed + 90, sx=1.3, sy=0.45, alpha=0.30)
    K.shape(ctx, [(x - 5 * s, y), (x + 5 * s, y), (x + 3 * s, y - 16 * s), (x - 3 * s, y - 16 * s)],
            K.mix("umber", "umber_dk", 0.3), "ink", 2.0, seed=seed + 91, amp=0.5, smooth=False)
    cols = [K.mix("sage_dk", "ink", 0.25), K.mix("sage_dk", "paper_sh", tone * 0.4), K.mix("sage", "sage_dk", 0.45)]
    for (dx, dy, r, ci) in [(0, -34, 30, 0), (-21, -22, 22, 1), (21, -24, 24, 2), (-8, -48, 21, 1), (12, -44, 19, 0)]:
        K.blob(ctx, x + dx * s, y + dy * s, r * s, cols[ci], seed=seed + ci * 7 + int(dx), points=12, amp=4.0 * s, alpha=0.97)
    for k in range(5):
        K.blob(ctx, x + (K.h01(seed, k) - 0.5) * 52 * s, y - (18 + K.h01(seed, k + 9) * 34) * s, 5.0 * s,
               "paper_lt", seed=seed + 100 + k, alpha=0.35)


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
            PR.bush(ctx, sx, sy, s * 0.55 * depth_s, seed=sd, tone=0.3)
        elif kind == "grass":
            PR.dry_grass(ctx, sx, sy, s * depth_s, seed=sd, t=t)
        elif kind == "rock":
            PR.boulder(ctx, sx, sy, s * 0.7 * depth_s, seed=sd, tone=0.35)

    items.sort(key=lambda it: it[0])
    voi_drawn = False
    for (wy_r, kind, wx, wy, s, sd) in items:
        if (not voi_drawn) and wy_r > vy_w:
            _voi_w(ctx, t, 960, y=600, expr="tense", walk_ph=(dist / 52.0) if t < WALK_T else None)
            voi_drawn = True
        draw_item(kind, wx, wy, s, sd)
    if not voi_drawn:
        _voi_w(ctx, t, 960, y=600, expr="tense", walk_ph=(dist / 52.0) if t < WALK_T else None)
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
PICKUPS = [  # (wx, wy, kind, label) — đi tới đâu lượm đúng thứ đó, như phim gốc
    (520.0, 880.0, "grass", "Cỏ Khô"),
    (980.0, 905.0, "grass", "Cỏ Khô"),
    (1400.0, 815.0, "twig", "Cành Khô"),
    (1820.0, 855.0, "twig", "Cành Khô"),
    (2280.0, 790.0, "flint", "Đá Lửa"),
]
_PSPEED, _PPAUSE = 320.0, 0.9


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
GATHER_END = GATHER_SCHED[-1][1] + 1.2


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
            return (px + (wx - px) * u, py + (wy - py) * u, True, None, done)
        if t < td:
            return (wx, wy, False, i, done)
        done.add(i)
        px, py = wx, wy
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
            PR.bush(ctx, sx, sy, s * 0.55 * depth_s, seed=sd, tone=0.3)
        elif kind == "grass":
            PR.dry_grass(ctx, sx, sy, s * depth_s, seed=sd, t=t)
        elif kind == "rock":
            PR.boulder(ctx, sx, sy, s * 0.7 * depth_s, seed=sd, tone=0.35)
        elif kind.startswith("pick"):
            idx = int(kind[4:])
            pk = PICKUPS[idx][2]
            picked = idx in done
            if pk == "grass":
                PR.dry_grass(ctx, sx, sy + 12, 3.4, seed=sd, t=t, picked=picked)
            elif pk == "twig":
                if not picked:
                    PR.twig(ctx, sx, sy + 16, 3.2, seed=sd, t=t)
            elif pk == "flint":
                PR.boulder(ctx, sx + 40, sy + 10, 2.6, seed=88, tone=0.4)
                if not picked:
                    PR.flint(ctx, sx - 46, sy + 22, 3.0, seed=sd, t=t, spark=True)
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
                   walk_ph=(math.hypot(vx_w, vy_w) / 52.0) if walking else None, gp=1.0 if bend_idx is not None else 0.0)
            voi_drawn = True
        draw_item(kind, wx, wy, s, sd)
    if not voi_drawn:
        _voi_w(ctx, t, 960, y=600, expr="worried" if bend_idx is None else "hopeful",
               walk_ph=(math.hypot(vx_w, vy_w) / 52.0) if walking else None, gp=1.0 if bend_idx is not None else 0.0)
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


def shot_w01_side_craft(ctx, t):
    """Ngày 1 NGANG CẬN (hướng 1): đủ nguyên liệu -> sổ tay lật trang -> chế Bó Đuốc -> quẹt lửa ->
    trời tối, vòng sáng đuốc giữ Vối sống qua đêm đầu. t: 0-2.5 gom đồ, 2.5-4 chế, 4 châm lửa, 5-9 tối dần."""
    dusk = max(0.0, min(1.0, (t - 4.5) / 3.0))
    night = max(0.0, min(1.0, (t - 6.0) / 2.5))
    _bg_wide(ctx, t, dusk=dusk * 0.7, night=night)
    PR.dry_grass(ctx, 430, GY + 20, 3.2, seed=11, t=t)
    PR.twig(ctx, 560, GY + 34, 3.0, seed=2, t=t)
    PR.flint(ctx, 680, GY + 38, 2.8, seed=3, t=t, spark=(t < 4.0))
    lit = t >= 4.0
    crafting = 2.5 <= t < 4.0
    K.blob(ctx, 776, GY + 16, 74.0, K.mix("ink", "umber_dk", 0.35), seed=3100, sx=1.35, sy=0.30, alpha=0.34)
    pp = pose(x=770, y=GY, s=3.55, facing=1, crouch=2.6,
              lean=0.03, bob=0.5 * math.sin(t * 2.4), head_tilt=-0.03,
              gaze=(0.6, 0.05), foot_near=(3.4, 0.0), foot_far=(-2.8, 0.0),
              hand_near=(16.0, -54.0), hand_far=(-3.0, -36.0),
              cloak=-0.4 * math.sin(t * 1.9), hair=-0.2 * math.sin(t * 2.1))
    anchors = RIG.draw(ctx, pp, expr="hopeful" if lit else "tense", item="torch" if lit else "torch_unlit")
    tip = anchors.get("torch_tip", (830, GY - 260))
    if crafting:
        u = (t - 2.5) / 1.5
        K.glow(ctx, tip[0], tip[1], 90 + 160 * u, "fire_lt", 0.35 * (1 - u * 0.6), additive=True)
        for k in range(6):
            a = k / 6 * math.tau + t * 3.0
            rr = 40 + 120 * u
            K.blob(ctx, tip[0] + math.cos(a) * rr, tip[1] + math.sin(a) * rr * 0.7, 6.0, "paper_lt", seed=950 + k, alpha=0.9 * (1 - u))
    if lit and 4.0 <= t < 5.2:
        for k in range(10):
            a = K.h01(77, k, int(t * 14)) * math.tau
            rr = 20 + K.h01(78, k, int(t * 14)) * 60
            K.blob(ctx, tip[0] + math.cos(a) * rr, tip[1] + math.sin(a) * rr, 4.0, "fire_lt", seed=960 + k, alpha=0.95)
    if 2.0 <= t < 5.0:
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


SHOTS = {"w01_day1": shot_w01, "w02_day2": shot_w02, "w02_follow": shot_w02_follow,
         "w02_topdown": shot_w02_topdown, "w01_td_gather": shot_w01_td_gather,
         "w01_side_craft": shot_w01_side_craft,
         "w03_day4": shot_w03, "w04_base5": shot_w04}


def render(ctx, shot, t):
    SHOTS[shot](ctx, t)


def render_frame_png(path, shot, t):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*K.PAL["paper_lt"])
    ctx.paint()
    ctx.set_antialias(cairo.ANTIALIAS_GOOD)
    render(ctx, shot, t)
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

# -*- coding: utf-8 -*-
"""flora_muc.py — THƯ VIỆN CÂY CỎ VẼ LẠI TỪ GỐC theo dáng DST (nhìn trên-xuống) bằng nét mực XỨ MỰC.

Không tái dùng sprite/library cũ: mọi dáng (thông, bụi quả đỏ dại, bụi cỏ dài, bụi lá, cành khô)
được vẽ lại bằng nét mực đen dày + tô màu mực tàu xanh rêu/đất khô/đỏ son, có gạch bóng woodcut
và bóng đổ tiếp đất — đúng hình dáng DST trên video gốc nhưng mang dấu ấn vẽ tay riêng.
Quy ước: (x,y) là ĐIỂM GỐC DƯỚI ĐẤT; s ~ 1.0 = cỡ chuẩn màn hình ngang (cây ~140px, bụi ~55px).
"""
import math
import inkcore as K

TAU = math.tau


def _ink_blob(ctx, x, y, r, fill, seed, points=12, amp=0.14, sx=1.0, sy=1.0, alpha=1.0, lw=2.2):
    """Khối mực có viền nét đen dày không đều (nét vẽ tay)."""
    pts = []
    for k in range(points):
        a = k / points * TAU
        rr = r * (1.0 + amp * (K.h01(seed, k, "b") - 0.5) * 2.0)
        pts.append((x + math.cos(a) * rr * sx, y + math.sin(a) * rr * sy))
    K.shape(ctx, pts, fill, "ink", lw, seed=seed + 3, amp=0.6, smooth=True)
    if alpha < 1.0:
        return
    return pts


def _shadow(ctx, x, y, r, alpha=0.28):
    K.blob(ctx, x, y, r, "ink", seed=int(x * 7 + y) % 997, sx=1.35, sy=0.36, alpha=alpha, points=12)


# ================================================================ 1. CÂY THÔNG (DST: tán xoáy từ trên)
def pine_top(ctx, x, y, s=1.0, seed=10, stage=3, t=0.0, tone=0.0):
    """Thông nhìn từ trên như DST: gốc ngắn lệch nhẹ + 4-7 tầng cành xoáy hình sao răng cưa,
    mỗi tầng là những chùm kim lá nhọn xoay quanh tâm (không phải đĩa tròn)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    _shadow(ctx, 4, 10, 54 * (0.6 + 0.1 * stage), 0.30)
    sway = 0.03 * math.sin(t * 1.1 + seed)
    # thân gỗ ngắn (nhìn chếch từ trên thấy chút gốc)
    K.shape(ctx, [(-5, 4), (5, 4), (3, -16), (-3, -16)], K.mix("umber_dk", "ink", 0.35), "ink", 2.2,
            seed=seed + 1, amp=0.4, smooth=False)
    # tầng từ dưới lên trên: mỗi tầng là vòng cành hướng tâm, răng cưa nhọn
    n_tiers = 3 + min(4, stage)
    p_dk = K.mix("sage_dk", "ink", 0.48 + tone * 0.25)
    p_md = K.mix("sage_dk", "paper_sh", 0.18 - tone * 0.12)
    p_lt = K.mix("sage", "paper_lt", 0.22 - tone * 0.18)
    for ti in range(n_tiers):
        f = ti / max(1, n_tiers - 1)
        rad = (56 - 34 * f) * (0.65 + 0.08 * stage)
        cy = -16 - 44 * f
        n_b = 9 - int(f * 3)
        rot = seed * 0.7 + ti * 0.55 + sway
        # cành dưới (bóng tối) rồi cành trên (sáng) — đúng cách xếp tán thông DST
        for bi in range(n_b):
            a = rot + bi / n_b * TAU + (K.h01(seed, ti, bi, "a") - 0.5) * 0.25
            L = rad * (0.82 + 0.32 * K.h01(seed, ti, bi, "l"))
            bx, by = math.cos(a) * 6, cy + math.sin(a) * 5
            tx, ty = math.cos(a) * L, cy + math.sin(a) * L * 0.82
            # nhánh xương giữa
            K.brush(ctx, [(bx, by), (tx * 0.82, ty * 0.82)], 3.6 * (1 - f * 0.3), "ink",
                    seed=seed + 100 + ti * 20 + bi, amp=0.5, pass2=False, spacing=5.0)
            # chùm kim lá răng cưa quanh nhánh (hình lông vũ 3 cặp)
            for k in range(3):
                u = 0.35 + k * 0.24
                mx, my = tx * u, cy + (ty - cy) * u
                w = (13 - k * 2.6) * (1 - f * 0.25)
                perp = a + math.pi / 2
                for sgn in (-1, 1):
                    tip = (mx + math.cos(perp) * sgn * w + math.cos(a) * 5,
                           my + math.sin(perp) * sgn * w * 0.82 + math.sin(a) * 5)
                    col = p_dk if (sgn < 0 or k == 0) else (p_md if bi % 2 == 0 else p_lt)
                    K.brush(ctx, [(mx, my), tip], 5.2 * (1 - f * 0.25), "ink",
                            seed=seed + 200 + ti * 50 + bi * 7 + k * 2 + (1 if sgn > 0 else 0),
                            amp=0.5, taper_start=0.9, taper_end=0.15, pass2=False, spacing=4.0)
                    K.brush(ctx, [(mx, my), (tip[0] - math.cos(a) * 2, tip[1] - math.sin(a) * 2)],
                            3.0 * (1 - f * 0.25), col,
                            seed=seed + 200 + ti * 50 + bi * 7 + k * 2 + (1 if sgn > 0 else 0),
                            amp=0.4, taper_start=0.85, taper_end=0.12, pass2=False, spacing=4.0)
            # đầu nhánh nhọn
            K.brush(ctx, [(tx * 0.72, cy + (ty - cy) * 0.72), (tx, ty)], 4.2, p_lt if bi % 2 else p_md,
                    seed=seed + 300 + ti * 20 + bi, amp=0.4, taper_start=0.8, taper_end=0.08, pass2=False, spacing=4.0)
    # đỉnh non (chóp thông DST nhọn nhỏ trên cùng)
    top_y = -16 - 44 * (n_tiers - 1) / max(1, n_tiers - 1)
    K.shape(ctx, [(0, top_y - 22), (-9, top_y + 8), (0, top_y + 2), (9, top_y + 8)],
            p_lt, "ink", 2.2, seed=seed + 900, amp=0.6, smooth=False)
    ctx.restore()


# ================================================================ 2. BỤI QUẢ ĐỎ DẠI (Berry Bush)
def berry_bush_top(ctx, x, y, s=1.0, seed=20, berries=True, t=0.0, tone=0.0):
    """Bụi quả mọng DST nhìn từ trên: gò lá tròn xanh sẫm xẻ thùy nhọn + chùm quả đỏ son nổi bật."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    _shadow(ctx, 3, 8, 38, 0.30)
    leaf_dk = K.mix("sage_dk", "ink", 0.42 + tone * 0.2)
    leaf_md = K.mix("sage_dk", "paper_sh", 0.18 - tone * 0.15)
    leaf_lt = K.mix("sage", "paper_lt", 0.18 - tone * 0.2)
    # gò lá nền dạng răng cưa (14 thùy tròn nhọn — đúng bụi DST)
    pts = []
    for k in range(16):
        a = k / 16 * TAU + seed * 0.13
        rr = 32 * (1 + 0.16 * K.h01(seed, k, "r"))
        pts.append((math.cos(a) * rr, -8 + math.sin(a) * rr * 0.86))
    K.shape(ctx, pts, leaf_dk, "ink", 3.0, seed=seed + 1, amp=1.0, smooth=True)
    # chồng các chùm lá nhọn hướng ra ngoài (mực đen viền + gân sáng)
    for k in range(9):
        a = k / 9 * TAU + seed * 0.31
        L = 24 + 9 * K.h01(seed, k, "L")
        bx, by = math.cos(a) * 8, -10 + math.sin(a) * 7
        tx, ty = math.cos(a) * L, -10 + math.sin(a) * L * 0.86
        perp = a + math.pi / 2
        w = 8.5
        leaf = [(bx, by), (bx + math.cos(perp) * w, by + math.sin(perp) * w),
                (tx, ty), (bx - math.cos(perp) * w, by - math.sin(perp) * w)]
        K.shape(ctx, leaf, leaf_md if k % 2 else leaf_dk, "ink", 2.2, seed=seed + 10 + k, amp=0.6, smooth=False)
        K.brush(ctx, [(bx, by), (tx * 0.88, ty * 0.88)], 1.5, leaf_lt, seed=seed + 30 + k, alpha=0.8, pass2=False)
    # gân/mạch mực nhẹ trên gò
    for k in range(5):
        a = k / 5 * TAU + 0.4
        K.brush(ctx, [(0, -10), (math.cos(a) * 22, -10 + math.sin(a) * 19)], 1.2, "ink",
                seed=seed + 40 + k, alpha=0.45, pass2=False)
    if berries:
        # chùm quả đỏ dại (đỏ thắm + viền mực + đốm sáng trắng + cuống đen)
        spots = [(-18, -22, 6.2), (-2, -34, 6.6), (15, -24, 6.0), (-22, -4, 5.8),
                 (4, -10, 6.4), (20, -6, 5.6), (-8, -14, 5.4), (10, -36, 5.2)]
        for k, (bx, by, r) in enumerate(spots):
            jx = 0.6 * math.sin(t * 1.6 + k + seed)
            K.brush(ctx, [(bx + jx, by - r), (bx + jx + 2, by - r - 5)], 1.6, "ink", seed=seed + 60 + k, pass2=False)
            K.blob(ctx, bx + jx, by, r + 1.6, "ink", seed=seed + 70 + k, points=10, amp=0.08)
            K.blob(ctx, bx + jx, by, r, K.mix("red", "red_dk", 0.22 + 0.06 * (k % 3)), seed=seed + 80 + k, points=10, amp=0.08)
            K.blob(ctx, bx + jx - r * 0.32, by - r * 0.34, r * 0.30, "paper_lt", seed=seed + 90 + k, alpha=0.92)
    ctx.restore()


# ================================================================ 3. BỤI CỎ DÀI (Grass Tuft)
def grass_tuft_top(ctx, x, y, s=1.0, seed=30, t=0.0, picked=False, n=9):
    """Bụi cỏ khô/cỏ dài DST: chùm lá mảnh vươn xòe từ một gốc, đầu nhọn cong theo gió."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    _shadow(ctx, 0, 4, 22, 0.20)
    if picked:
        for i in range(4):
            K.brush(ctx, [(i * 3 - 5, 2), (i * 4 - 7, -4 - (i % 2) * 2)], 2.0, "sage_dk",
                    seed=seed + 200 + i, taper_start=0.9, taper_end=0.3, pass2=False)
        ctx.restore()
        return
    sw = 2.8 * math.sin(t * 1.7 + seed * 0.6)
    cols = ["sage_dk", "umber_lt", "sage", "umber", "sage_dk"]
    for i in range(n):
        f = (i - (n - 1) / 2.0) / max(1, (n - 1) / 2.0)
        a = -math.pi / 2 + f * 1.08 + (K.h01(seed, i, "a") - 0.5) * 0.25
        L = (34 + 24 * K.h01(seed, i, "L")) * (1 - 0.22 * abs(f))
        tx = math.cos(a) * L + sw * (0.4 + 0.6 * K.h01(seed, i, "s"))
        ty = math.sin(a) * L * 1.15
        mid = (tx * 0.45 + sw * 0.25, ty * 0.55)
        bx = f * 6
        K.brush(ctx, [(bx, 2), mid, (tx, ty)], 4.4, "ink", seed=seed + 10 + i,
                amp=0.8, taper_start=0.8, taper_end=0.08, pass2=False, spacing=4.0)
        K.brush(ctx, [(bx, 1), (mid[0] + 0.6, mid[1]), (tx, ty + 2)], 2.6, cols[i % len(cols)],
                seed=seed + 10 + i, amp=0.6, taper_start=0.75, taper_end=0.06, pass2=False, spacing=4.0)
        if i % 3 == 1:
            for j in range(3):
                K.blob(ctx, tx + (j - 1) * 2.6, ty + 5 + abs(j - 1) * 3, 2.4, "umber_lt",
                       seed=seed + 50 + i * 3 + j, points=6, alpha=0.95, sx=0.8, sy=1.2)
    ctx.restore()


# ================================================================ 4. BỤI LÁ / CÀNH DẠI (Leafy Shrub)
def shrub_top(ctx, x, y, s=1.0, seed=40, t=0.0, tone=0.0):
    """Bụi lá rậm DST (không quả): nhiều chùm lá tròn xẻ thùy, bóng đổ mềm."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    _shadow(ctx, 2, 7, 34, 0.26)
    dk = K.mix("sage_dk", "ink", 0.46 + tone * 0.2)
    md = K.mix("sage_dk", "paper_sh", 0.15 - tone * 0.12)
    lt = K.mix("sage", "paper_lt", 0.15 - tone * 0.15)
    for k, (dx, dy, r) in enumerate([(-18, -4, 20), (16, -6, 22), (0, -20, 24), (-10, -26, 18), (14, -24, 17)]):
        pts = []
        for j in range(11):
            a = j / 11 * TAU + k * 0.3
            rr = r * (1 + 0.18 * (K.h01(seed, k, j) - 0.5) * 2)
            pts.append((dx + math.cos(a) * rr, dy + math.sin(a) * rr * 0.86))
        K.shape(ctx, pts, dk if k % 2 == 0 else md, "ink", 2.4, seed=seed + k * 7, amp=0.7, smooth=True)
        K.brush(ctx, [(dx - r * 0.5, dy - r * 0.4), (dx + r * 0.2, dy - r * 0.6)], 2.0, lt,
                seed=seed + 40 + k, alpha=0.6, pass2=False)
    ctx.restore()


# ================================================================ 5. CÀNH KHÔ / ĐÁ LỬA (Item DST)
def twig_top(ctx, x, y, s=1.0, seed=50, t=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 6, 18, 0.22)
    wood = K.mix("umber", "umber_dk", 0.3)
    K.brush(ctx, [(-20, 4), (-4, -2), (12, -10), (23, -18)], 5.2, "ink", seed=seed, amp=0.5, pass2=False)
    K.brush(ctx, [(-20, 4), (-4, -2), (12, -10), (23, -18)], 3.2, wood, seed=seed, amp=0.4, pass2=False)
    for (bx, by, tx, ty) in [(-4, -2, -10, -16), (12, -10, 14, -24), (5, -6, 20, -4)]:
        K.brush(ctx, [(bx, by), (tx, ty)], 3.4, "ink", seed=seed + abs(tx), amp=0.4, pass2=False)
        K.brush(ctx, [(bx, by), (tx, ty)], 2.0, wood, seed=seed + abs(tx), amp=0.3, pass2=False)
    ctx.restore()


def flint_top(ctx, x, y, s=1.0, seed=60, t=0.0, spark=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    _shadow(ctx, 0, 7, 17, 0.24)
    pts = [(-13, 2), (-8, -10), (5, -13), (14, -4), (10, 7), (-5, 9)]
    K.shape(ctx, pts, K.mix("ink_fade", "ink", 0.45), "ink", 2.4, seed=seed, amp=0.6, smooth=False)
    K.brush(ctx, [(-7, -8), (4, -10), (11, -3)], 2.0, "paper_sh", seed=seed + 1, alpha=0.75, pass2=False)
    if spark:
        pulse = 0.55 + 0.45 * math.sin(t * 5.0 + seed)
        K.glow(ctx, 10, -10, 26 * pulse, "fire_lt", 0.45 * pulse, additive=True)
        K.blob(ctx, 13, -14, 3.0, "paper_lt", seed=seed + 2, alpha=0.9)
    ctx.restore()


# ================================================================ 6. THÔNG ĐỨNG (cận cảnh chặt, cùng ngôn ngữ mực)
def pine_side(ctx, x, y, s=4.0, seed=10, sway=0.0, tone=0.0, dark=False):
    """Thông đứng vẽ lại từ gốc: thân mực nâu đen + 5 tầng tán răng cưa xòe, gạch bóng nét mực."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s / 3.2, s / 3.2)
    _shadow(ctx, 0, 6, 38, 0.26)
    trunk = K.mix("umber_dk", "ink", 0.35 + 0.3 * tone)
    leaf_dk = K.mix("sage_dk", "ink", 0.48 + 0.25 * tone)
    leaf_md = K.mix("sage_dk", "paper_sh", 0.16 - tone * 0.1)
    leaf_lt = K.mix("sage", "paper_lt", 0.18 - tone * 0.15)
    K.shape(ctx, [(-4, 3), (4, 3), (2.6, -72), (-2.6, -72)], trunk, "ink", 2.0, seed=seed, amp=0.5, smooth=False)
    K.brush(ctx, [(-1, -4), (-1, -64)], 1.2, "umber", seed=seed + 1, alpha=0.6, pass2=False)
    for i, (ty, hw, hh) in enumerate([(-22, 44, 24), (-38, 38, 22), (-53, 31, 20), (-66, 23, 17), (-77, 15, 14)]):
        sw = sway * (0.35 + i * 0.16)
        # răng cưa 7 nhịp mỗi tầng (dáng DST)
        pts = [(sw, ty - hh - 4)]
        for k in range(7):
            f = k / 6.0
            xx = -hw + 2 * hw * f + sw
            yy = ty + 3 + (K.h01(seed, i, k, "y") - 0.5) * 5
            pts.append((xx, yy))
            if k < 6:
                pts.append((xx + hw / 6.0, ty - hh * (0.35 + 0.45 * (1 - abs(f - 0.5) * 2))))
        pts.append((sw, ty - hh - 4))
        K.shape(ctx, pts, leaf_dk if i % 2 == 0 else leaf_md, "ink", 2.4, seed=seed + 10 + i, amp=0.8, smooth=False)
        # nét lá sáng bên phải + gạch bóng bóng tối bên trái
        K.brush(ctx, [(sw + 2, ty - hh * 0.75), (sw + hw * 0.62, ty - 2)], 3.0, leaf_lt,
                seed=seed + 20 + i, alpha=0.7, taper_start=0.8, taper_end=0.2, pass2=False)
        for k in range(4):
            xx = sw - hw * (0.15 + k * 0.2)
            K.brush(ctx, [(xx, ty - hh * 0.45), (xx - 5, ty)], 1.2, "ink", seed=seed + 30 + i * 5 + k, alpha=0.45, pass2=False)
    ctx.restore()

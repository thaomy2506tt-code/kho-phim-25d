# -*- coding: utf-8 -*-
"""HUD / UI kể chuyện Xứ Mực — vẽ tay bằng code: khung NGÀY + chân dung + đồng hồ ngày,
dải chỉ số sinh tồn dạng vòng tròn % (Đói · Mất não · Máu · Bị ướt — kiểu DST, KHÔNG có Khát), dải Nhiệm vụ, banner Lễ Hội Đèn Mực,
popup tên món đồ, trang sổ tay Bó Đuốc, phụ đề, biển tên (toast), thanh độ bền đuốc."""
import math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07-render"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "03-nhan-vat"))
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, hatch, blob, glow, draw_text, draw_text_outline, PAL
import props as PR
import cairo

TAU = math.tau
INK = PAL["ink"]
W, H = K.W, K.H


# ---------------------------------------------------------------- helpers
def torn_rect_pts(x0, y0, x1, y1, seed=0, step=38, amp=3.0):
    pts = []
    def edge(ax, ay, bx, by, s):
        L = math.hypot(bx - ax, by - ay)
        n = max(2, int(L / step))
        for i in range(n):
            t = i / n
            x = ax + (bx - ax) * t; y = ay + (by - ay) * t
            nx, ny = (by - ay) / L, -(bx - ax) / L
            j = (K.h01(seed, s, i, "j") - 0.5) * 2 * amp
            pts.append((x + nx * j, y + ny * j))
    edge(x0, y0, x1, y0, 0); edge(x1, y0, x1, y1, 1); edge(x1, y1, x0, y1, 2); edge(x0, y1, x0, y0, 3)
    return pts


def torn_panel(ctx, x0, y0, x1, y1, seed=0, fill="paper_lt", line="ink", lw=5.0, shadow=True, amp=3.0, hatch_alpha=0.0):
    pts = torn_rect_pts(x0, y0, x1, y1, seed, amp=amp)
    if shadow:
        K.fill_shape(ctx, [(x + 6, y + 9) for x, y in pts], "ink", seed=seed, amp=1.5, alpha=0.22)
    shape(ctx, pts, fill, line, lw, seed=seed, amp=1.6)
    if hatch_alpha > 0:
        hatch(ctx, pts, angle=38, spacing=14, width=1.6, color="ink", seed=seed + 5, alpha=hatch_alpha, amp=1.0, smooth=False)
    return pts


def ink_plaque(ctx, x0, y0, x1, y1, seed=0, fill="ink", line="ink", alpha=1.0, amp=4.0, radius=16):
    """Mảng mực đặc, mép mực run tay (không bo tròn đều)."""
    pts = torn_rect_pts(x0, y0, x1, y1, seed, step=30, amp=amp)
    fill_shape(ctx, pts, fill, seed=seed, amp=1.0, alpha=alpha, smooth=True)
    outline(ctx, pts, 3.0, line, seed=seed + 1, amp=1.4, closed=True, alpha=alpha, double=False)


# ---------------------------------------------------------------- STATUS METERS (kiểu DST: Đói · Mất não · Máu + Bị ướt)
# 3 chỉ số sinh tồn cốt lõi (Đói, Mất não, Máu) + 1 chỉ số môi trường (Bị ướt) — KHÔNG có Khát (như DST).
# Đói / Mất não / Bị ướt: cao = xấu, ≥72% là tới giới hạn (đỏ nhấp nháy + dấu ! + chữ hiệu ứng).
# Máu: còn bao nhiêu % (cao = tốt); ≤35% là NGUY HIỂM (đỏ nhấp nháy + dấu ! + "sắp gục · phải ăn").
STAT_COL = {
    "doi":  PAL["fire"],
    "nao":  PAL["dusk"],
    "mau":  (0.80, 0.25, 0.22),   # đỏ máu (khác đỏ báo động tươi của crit)
    "uot":  (0.21, 0.30, 0.45),
}
STAT_LIMIT = 0.72
MAU_LIMIT = 0.35
STAT_CFG = {
    "doi": dict(dir="up", limit=STAT_LIMIT,
                stages=[(0.45, "chưa đói"), (0.72, "đói bụng"), (1.01, "MỆT")],
                crit_sub="phải kiếm ăn"),
    "nao": dict(dir="up", limit=STAT_LIMIT,
                stages=[(0.45, "tỉnh táo"), (0.72, "bất an"), (1.01, "ẢO GIÁC")],
                crit_sub="Bóng Mực tấn công"),
    "mau": dict(dir="down", limit=MAU_LIMIT,
                stages=[(0.35, "NGUY HIỂM"), (0.60, "yếu"), (1.01, "ổn định")],
                crit_sub="sắp gục · phải ăn"),
    "uot": dict(dir="up", limit=STAT_LIMIT,
                stages=[(0.35, "khô ráo"), (0.72, "ẩm ướt"), (1.01, "LẠNH")],
                crit_sub="phải sưởi ấm"),
}
# tương thích mã cũ
STAT_STAGES = {k: v["stages"] for k, v in STAT_CFG.items()}
STAT_CRIT_SUB = {k: v["crit_sub"] for k, v in STAT_CFG.items()}


def stat_state(kind, val):
    """Trả (chữ trạng thái, có đang ở giới hạn nguy hiểm không, mức 0/1/2) cho một chỉ số.
    dir "up": càng cao càng xấu (Đói/Mất não/Bị ướt); dir "down": càng thấp càng xấu (Máu)."""
    cfg = STAT_CFG.get(kind)
    if not cfg:
        return "", False, 0
    val = max(0.0, min(1.0, val))
    if cfg["dir"] == "down":
        crit = val <= cfg["limit"] + 1e-9
        word = cfg["stages"][-1][1]
        for lim, w in cfg["stages"]:
            if val <= lim + 1e-9:
                word = w
                break
        level = 2 if crit else (1 if word == "yếu" else 0)
    else:
        crit = val >= cfg["limit"]
        word = cfg["stages"][-1][1]
        for lim, w in cfg["stages"]:
            if val < lim:
                word = w
                break
        level = 2 if crit else 0
    return word, crit, level


def stat_stage(kind, val):
    """Trả (chữ trạng thái hiện tại, có đang tới giới hạn không) cho một chỉ số."""
    w, c, _ = stat_state(kind, val)
    return w, c


def _stat_badge(ctx, cx, cy, r=19.0, seed=0):
    pts = [(cx + math.cos(a) * r * (1 + 0.05 * math.sin(a * 3 + seed)), cy + math.sin(a) * r * (1 + 0.05 * math.cos(a * 2 + seed))) for a in [k / 16 * TAU for k in range(16)]]
    shape(ctx, pts, "paper_lt", "ink", 3.2, seed=seed, amp=0.7)


def _icon_bowl(ctx, cx, cy, seed=0):
    """Đói — bát cơm bốc khói."""
    pts = [(cx - 14, cy - 2), (cx - 12, cy + 6), (cx - 5, cy + 12), (cx, cy + 13), (cx + 5, cy + 12), (cx + 12, cy + 6), (cx + 14, cy - 2)]
    shape(ctx, pts, "paper", "ink", 3.0, seed=seed, amp=0.5)
    brush(ctx, [(cx - 6, cy + 16), (cx, cy + 17), (cx + 6, cy + 16)], 3.2, "ink", seed=seed + 1, amp=0.4, taper_start=0.3, taper_end=0.3, pass2=False)
    for k, ox in enumerate((-5, 5)):
        brush(ctx, [(cx + ox, cy - 6), (cx + ox - 3, cy - 11), (cx + ox + 1, cy - 16)], 2.8, "ink_fade", seed=seed + 3 + k, amp=0.5, taper_start=0.7, taper_end=0.2, pass2=False)


def _icon_heart(ctx, cx, cy, seed=0):
    """Máu — trái tim mực đỏ."""
    pts = []
    for i in range(24):
        a = i / 24.0 * TAU
        hx = 16.0 * math.sin(a) ** 3
        hy = -(13.0 * math.cos(a) - 5.0 * math.cos(2 * a) - 2.0 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + hx * 0.86, cy + hy * 0.86 - 5.0))
    shape(ctx, pts, (0.82, 0.24, 0.20), "ink", 3.0, seed=seed, amp=0.35, smooth=True)
    blob(ctx, cx - 4.6, cy - 4.2, 2.5, "paper_lt", seed=seed + 1, points=6, amp=0.25, alpha=0.78)


def _icon_rain(ctx, cx, cy, seed=0):
    """Bị ướt — mây mưa."""
    cloud = [(cx - 15, cy + 1), (cx - 17, cy - 5), (cx - 11, cy - 10), (cx - 5, cy - 9), (cx - 2, cy - 15), (cx + 6, cy - 15), (cx + 10, cy - 9), (cx + 16, cy - 6), (cx + 16, cy + 1), (cx + 8, cy + 4), (cx - 8, cy + 4)]
    shape(ctx, cloud, "paper", "ink", 3.0, seed=seed, amp=0.5)
    for k, ox in enumerate((-9, 0, 9)):
        brush(ctx, [(cx + ox, cy + 9), (cx + ox - 2, cy + 15)], 3.2, (0.25, 0.38, 0.52), seed=seed + 2 + k, amp=0.3, taper_start=0.5, taper_end=0.2, pass2=False)


def _icon_dizzy(ctx, cx, cy, seed=0):
    """Mất não — vòng xoáy chóng mặt."""
    pts = []
    n = 54
    for k in range(n):
        a = k * 0.34 + 0.4
        r = 1.5 + 13.0 * (k / (n - 1)) ** 0.95
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    brush(ctx, pts, 3.2, "ink", seed=seed, amp=0.35, taper_start=0.35, taper_end=0.25, pass2=False, spacing=1.8)


STAT_ICON = {"doi": _icon_bowl, "nao": _icon_dizzy, "mau": _icon_heart, "uot": _icon_rain}


def draw_status_strip(ctx, stats, t=0.0, alpha=1.0, y=170.0, slide=0.0, mau_pulse=0.0):
    """Dải 4 chỉ số sinh tồn dạng VÒNG TRÒN % dưới thanh NGÀY (kiểu DST: Đói · Mất não · Máu + Bị ướt).
    stats: list (nhãn, giá trị 0..1, khoá).
    - Đói / Mất não / Bị ướt: cao = xấu; ≥72% (tới giới hạn) thì vòng + số % đỏ nhấp nháy, hiện chữ hiệu ứng.
    - Máu: còn bao nhiêu % (cao = tốt); ≤60% vòng ngả vàng ("yếu"); ≤35% đỏ nhấp nháy ("NGUY HIỂM · sắp gục").
      mau_pulse (0..1): nhịp loé đỏ mỗi lần Máu bị rút (bóng mực cắn, lạnh...)."""
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(0, -230 * slide)
    ctx.push_group()
    ph = 114.0
    torn_panel(ctx, 36, y, 1044, y + ph, seed=131, fill="paper", lw=3.5, shadow=True, amp=2.0)
    cw = 252.0
    R = 42.0            # bán kính ngoài vòng
    BW = 10.0           # bề dày vòng
    RM = R - BW * 0.5   # bán kính giữa vòng
    cy = y + 55.0
    for k, (label, val, kind) in enumerate(stats):
        x0 = 36 + k * cw
        val = max(0.0, min(1.0, val))
        word, crit, level = stat_state(kind, val)
        cfg = STAT_CFG.get(kind, {})
        lim = cfg.get("limit", STAT_LIMIT)
        base = STAT_COL.get(kind, "ink")
        pulse = 0.78 + 0.22 * abs(math.sin(t * 6.5 + k)) if crit else 1.0
        mp = max(0.0, min(1.0, mau_pulse)) if kind == "mau" else 0.0
        fillc = "red" if crit else ((0.82, 0.52, 0.20) if level == 1 else base)
        cx = x0 + 64.0
        # quầng đỏ khi tới giới hạn / loé đỏ mỗi nhịp Máu bị rút
        if crit:
            K.glow(ctx, cx, cy, 66, "red", 0.20 * pulse + 0.24 * mp, additive=False)
        elif mp > 0.02:
            K.glow(ctx, cx, cy, 58, "red", 0.34 * mp, additive=False)
        # rãnh vòng + cung %
        ctx.save()
        ctx.new_path(); ctx.arc(cx, cy, RM, 0, TAU)
        ctx.set_source_rgba(*K.col("ink", 0.14)); ctx.set_line_width(BW); ctx.stroke()
        a0 = -math.pi / 2.0
        a1 = a0 + max(0.012, val) * TAU
        ctx.new_path(); ctx.arc(cx, cy, RM, a0, a1)
        ra = pulse if crit else 1.0
        ctx.set_source_rgba(*K.col(fillc, ra))
        ctx.set_line_width(BW + 2.4 * mp); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        ctx.restore()
        # đĩa giấy giữa + viền mực
        ctx.new_path(); ctx.arc(cx, cy, R - BW - 1.2, 0, TAU)
        ctx.set_source_rgba(*K.col("paper_lt")); ctx.fill()
        ctx.new_path(); ctx.arc(cx, cy, R - BW - 1.2, 0, TAU)
        ctx.set_source_rgba(*K.col("ink")); ctx.set_line_width(2.4); ctx.stroke()
        ctx.new_path(); ctx.arc(cx, cy, R + 1.2, 0, TAU)
        ctx.set_source_rgba(*K.col("ink")); ctx.set_line_width(3.0); ctx.stroke()
        # vạch giới hạn trên vòng (72% với Đói/Mất não/Bị ướt; 35% với Máu)
        aL = -math.pi / 2.0 + lim * TAU
        ctx.save()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(cx + math.cos(aL) * (R - BW - 2.5), cy + math.sin(aL) * (R - BW - 2.5))
        ctx.line_to(cx + math.cos(aL) * (R + 3.0), cy + math.sin(aL) * (R + 3.0))
        ctx.set_source_rgba(*K.col("red_dk", 0.9)); ctx.set_line_width(3.2); ctx.stroke()
        ctx.restore()
        # % trong vòng: chỉ số "cao = xấu" làm tròn xuống (chưa chạm vạch thì chưa báo đỏ),
        # riêng Máu "thấp = xấu" làm tròn lên (chưa tụt tới 35% thì chưa báo NGUY HIỂM)
        if cfg.get("dir") == "down":
            pct = int(math.ceil(val * 100.0 - 1e-6))
        else:
            pct = int(math.floor(val * 100.0 + 1e-6))
        txt = f"{pct}%"
        fs = 28.0
        while K.text_width(txt, K.FONT_BLACK, fs) > 2 * (R - BW - 4.5) and fs > 15:
            fs -= 1.0
        tcol = "red" if crit else ("red_dk" if (mp > 0.3 or level >= 1) else "ink")
        draw_text(ctx, txt, cx + 0.5, cy + 0.5, K.FONT_BLACK, fs, tcol, "cm")
        # huy hiệu icon (đè góc trên-trái vòng)
        bx, by = cx - 30.0, cy - 31.0
        ctx.new_path(); ctx.arc(bx, by, 18.0, 0, TAU)
        ctx.set_source_rgba(*K.col("paper_lt")); ctx.fill()
        ctx.new_path(); ctx.arc(bx, by, 18.0, 0, TAU)
        ctx.set_source_rgba(*K.col("ink")); ctx.set_line_width(3.0); ctx.stroke()
        ctx.save()
        ctx.translate(bx, by)
        isc = 0.74 * (1.0 + 0.16 * mp)
        ctx.scale(isc, isc)
        STAT_ICON[kind](ctx, 0, -1, seed=150 + k * 7)
        ctx.restore()
        # dấu ! khi tới giới hạn (góc trên-phải vòng)
        if crit:
            wx, wy = cx + 31.0, cy - 31.0
            rs = 13.5 * (0.92 + 0.12 * abs(math.sin(t * 6.5)))
            ctx.new_path(); ctx.arc(wx, wy, rs, 0, TAU)
            ctx.set_source_rgba(*K.col("red", pulse)); ctx.fill()
            ctx.new_path(); ctx.arc(wx, wy, rs, 0, TAU)
            ctx.set_source_rgba(*K.col("ink")); ctx.set_line_width(2.6); ctx.stroke()
            draw_text(ctx, "!", wx, wy - 0.5, K.FONT_BLACK, 21, "paper_lt", "cm")
        # nhãn + chữ hiệu ứng
        tx = x0 + 116.0
        draw_text(ctx, label, tx, cy - 16, K.FONT_HAND2, 32, "red_dk" if crit else "ink", "lm")
        if crit:
            wsize = 22.0
            while K.text_width(word, K.FONT_BLACK, wsize) > 130.0 and wsize > 14.0:
                wsize -= 1.0
            draw_text(ctx, word, tx, cy + 12, K.FONT_BLACK, wsize, "red", "lm", alpha=0.78 + 0.22 * abs(math.sin(t * 6.5)))
            sub = cfg.get("crit_sub", "")
            ss = 20.0
            while K.text_width(sub, K.FONT_HAND2, ss) > 130.0 and ss > 13.0:
                ss -= 0.8
            draw_text(ctx, sub, tx, cy + 36, K.FONT_HAND2, ss, "red_dk", "lm", alpha=0.95)
        elif level == 1:
            draw_text(ctx, word, tx, cy + 13, K.FONT_BLACK, 22, "red_dk", "lm")
        else:
            draw_text(ctx, word, tx, cy + 13, K.FONT_HAND2, 23, "ink_fade", "lm")
        # vạch ngăn cách
        if k < len(stats) - 1:
            xs = x0 + cw
            brush(ctx, [(xs, y + 18), (xs + 0.8, cy), (xs, y + ph - 16)], 2.2, "ink", seed=170 + k, amp=0.8, alpha=0.20, taper_start=0.4, taper_end=0.4, pass2=False)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# ---------------------------------------------------------------- TOP BAR
def draw_portrait(ctx, rig, cx, cy, r=86.0, expr="neutral", t=0.0, alpha=1.0):
    """Huy hiệu chân dung Vối (bán thân trong khung mực tròn có vòm gothic)."""
    ctx.save()
    # vòm gothic nhọn phía sau đỉnh
    arch = [(cx - r * 0.72, cy - r * 0.55), (cx - r * 0.58, cy - r * 1.08), (cx, cy - r * 1.42), (cx + r * 0.58, cy - r * 1.08), (cx + r * 0.72, cy - r * 0.55)]
    fill_shape(ctx, arch, "ink", seed=880, amp=2.0, alpha=alpha)
    # nền tròn
    ctx.save()
    ctx.new_path(); ctx.arc(cx, cy, r, 0, TAU); ctx.clip()
    ctx.set_source_rgba(*K.col("paper_lt", alpha)); ctx.paint()
    # hatch trang trí nền
    hatch(ctx, [(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy + r), (cx - r, cy + r)], angle=42, spacing=15, width=1.8, color="umber_lt", seed=881, alpha=0.35 * alpha, amp=1.0)
    # Vối bán thân: đầu ở giữa trên, thân lấp đáy
    s = r / 16.5
    pp = dict(x=cx - 2.7 * s, y=cy + 73.0 * s, s=s, facing=1, hand_near=(5, -36), head_tilt=0.02, gaze=(0.35, 0.0), lean=0.03)
    rig.draw(ctx, pp, expr=expr)
    ctx.restore()
    # viền mực kép
    ctx.new_path(); ctx.arc(cx, cy, r, 0, TAU); ctx.set_source_rgba(*K.col("ink", alpha)); ctx.set_line_width(8.5); ctx.stroke()
    ctx.new_path(); ctx.arc(cx, cy, r + 9, 0, TAU); ctx.set_source_rgba(*K.col("ink", alpha)); ctx.set_line_width(3.0); ctx.stroke()
    # giọt mực nhỏ dưới đáy
    for k, dx in enumerate((-30, 0, 34)):
        L = 12 + 10 * (k % 2)
        brush(ctx, [(cx + dx, cy + r + 4), (cx + dx + 1, cy + r + 4 + L)], 6.0, "ink", seed=885 + k, amp=1.0, alpha=alpha, taper_start=0.9, taper_end=0.1, pass2=False)
    ctx.restore()


def draw_clock(ctx, cx, cy, r=54.0, phase="day", prog=0.18, t=0.0, alpha=1.0):
    """Đồng hồ 3 phần Ngày / Chạng Vạng / Đêm. prog 0..1 vòng quay."""
    ctx.save()
    # đĩa nền
    ctx.new_path(); ctx.arc(cx, cy, r + 5, 0, TAU); ctx.set_source_rgba(*K.col("ink", alpha)); ctx.fill()
    # 3 múi: Ngày 0..0.62, Chạng vạng 0.62..0.74, Đêm 0.74..1.0 (góc tính từ đỉnh, thuận chiều kim đồng hồ)
    segs = [(0.0, 0.62, "paper_lt"), (0.62, 0.74, "fire"), (0.74, 1.0, "ink_soft")]
    for a0, a1, cn in segs:
        ctx.new_path(); ctx.move_to(cx, cy)
        ctx.arc(cx, cy, r, -math.pi / 2 + a0 * TAU, -math.pi / 2 + a1 * TAU); ctx.close_path()
        ctx.set_source_rgba(*K.col(cn, alpha)); ctx.fill()
    # vạch chia
    for a in (0.0, 0.62, 0.74):
        ang = -math.pi / 2 + a * TAU
        brush(ctx, [(cx, cy), (cx + math.cos(ang) * r, cy + math.sin(ang) * r)], 4.0, "ink", seed=860 + int(a * 100), amp=0.8, alpha=alpha, pass2=False)
    ctx.new_path(); ctx.arc(cx, cy, r, 0, TAU); ctx.set_source_rgba(*K.col("ink", alpha)); ctx.set_line_width(5.5); ctx.stroke()
    # kim
    ang = -math.pi / 2 + (prog % 1.0) * TAU
    brush(ctx, [(cx - math.cos(ang) * 10, cy - math.sin(ang) * 10), (cx + math.cos(ang) * (r - 6), cy + math.sin(ang) * (r - 6))], 5.5, "red", seed=865, amp=0.6, alpha=alpha, taper_start=0.7, taper_end=0.25, pass2=False)
    blob(ctx, cx, cy, 6.5, "paper_lt", seed=866, points=8, amp=0.6, alpha=alpha)
    ctx.new_path(); ctx.arc(cx, cy, 6.5, 0, TAU); ctx.set_source_rgba(*K.col("ink", alpha)); ctx.set_line_width(3.0); ctx.stroke()
    ctx.restore()


PHASE_LABEL = {"day": "BAN NGÀY", "dusk": "CHẠNG VẠNG", "night": "MÀN ĐÊM"}


def draw_top_bar(ctx, rig, day=1, phase="day", prog=0.18, expr="neutral", t=0.0, alpha=1.0, slide=0.0, mission=None, stats=None, mau_pulse=0.0):
    """Thanh HUD trên. slide: 0..1 (0 = đã vào chỗ, 1 = trượt lên khỏi khung).
    stats: list (nhãn, 0..1, khoá) cho dải chỉ số Đói/Mất não/Máu/Bị ướt; mission: dict 'items';
    mau_pulse: nhịp loé đỏ của vòng Máu khi bị rút."""
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(0, -230 * slide)
    ctx.push_group()
    # --- dải giấy nền
    pts = [(-20, -20), (W + 20, -20), (W + 20, 166)]
    for i in range(14):
        x = W - i * (W + 40) / 14
        pts.append((x, 166 + (K.h01(41, i, "e") - 0.5) * 14 + 5 * math.sin(i * 1.7)))
    pts.append((-20, 150))
    # bóng đổ
    fill_shape(ctx, [(x, y + 10) for x, y in pts], "ink", seed=42, amp=2.0, alpha=0.20)
    fill_shape(ctx, pts, "paper_lt", seed=43, amp=1.6, smooth=False)
    outline(ctx, pts[1:], 5.0, "ink", seed=44, amp=1.8, closed=False, double=False)
    # hatch nhẹ hai bên
    hatch(ctx, [(20, 8), (330, 8), (300, 132), (20, 132)], angle=40, spacing=17, width=1.6, color="umber_lt", seed=45, alpha=0.22)
    hatch(ctx, [(760, 8), (1060, 8), (1060, 132), (790, 132)], angle=40, spacing=17, width=1.6, color="umber_lt", seed=46, alpha=0.22)
    # --- bảng NGÀY (bên trái)
    ink_plaque(ctx, 44, 34, 296, 152, seed=51, fill="ink", amp=4.5)
    draw_text(ctx, "NGÀY", 66, 50, K.FONT_SANS, 27, "paper_lt", "lt", spacing=4)
    draw_text(ctx, str(day), 230, 44, K.FONT_GOTH, 112 if day < 10 else 92, "fire_lt", "ct", wght=800)
    # sao mực nhỏ trang trí
    for k, (sx, sy) in enumerate([(316, 52), (330, 84), (306, 104)]):
        blob(ctx, sx, sy, 3.2 - k * 0.5, "ink_fade", seed=55 + k, points=6, amp=0.4, alpha=0.7)
    # --- huy hiệu chân dung (giữa)
    draw_portrait(ctx, rig, 540, 96, r=78.0, expr=expr, t=t)
    # --- đồng hồ (bên phải)
    draw_clock(ctx, 912, 86, r=46.0, phase=phase, prog=prog, t=t)
    draw_text(ctx, PHASE_LABEL.get(phase, "BAN NGÀY"), 848, 96, K.FONT_HAND2, 28, "ink", "rm")
    if phase == "dusk":
        draw_text(ctx, "3 nhịp!", 848, 60, K.FONT_HAND, 36, "red", "rm", wght=800)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()
    # --- dải chỉ số sinh tồn (dưới thanh NGÀY) + dải nhiệm vụ
    if stats is not None and alpha > 0.5:
        draw_status_strip(ctx, stats, t=t, alpha=alpha, slide=slide, mau_pulse=mau_pulse)
    if mission is not None and alpha > 0.5:
        draw_mission(ctx, mission, alpha=alpha, slide=slide)


def draw_mission(ctx, mission, alpha=1.0, y=292, slide=0.0):
    """Dải nhiệm vụ kiểu kể chuyện: 'Nhiệm vụ: Cỏ Khô 2/2 ✓ · Cành Khô 2/2 ✓ · Đá Lửa 1/1 ✓'."""
    ctx.save()
    ctx.translate(0, -230 * slide)
    txt_parts = []
    total_w = 0
    items = mission.get("items", [])
    for (nm, cur, need) in items:
        txt_parts.append((nm, cur, need))
    # khung giấy nhỏ
    w_box = 720; x0 = 540 - w_box / 2
    torn_panel(ctx, x0, y, x0 + w_box, y + 50, seed=61, fill="paper", lw=3.5, shadow=True, amp=2.0)
    # tiêu đề
    draw_text(ctx, "Nhiệm vụ:", x0 + 22, y + 25, K.FONT_HAND2, 29, "red_dk", "lm")
    x = x0 + 150
    for (nm, cur, need) in txt_parts:
        done = cur >= need
        s = f"{nm} {min(cur, need)}/{need}"
        tw = K.draw_text(ctx, s, x, y + 25, K.FONT_HAND2, 29, "ink_fade" if done else "ink", "lm", alpha=alpha)
        x += tw
        if done:
            # dấu tích mực xanh rêu
            brush(ctx, [(x + 6, y + 25), (x + 13, y + 33), (x + 27, y + 15)], 4.5, "sage_dk", seed=63 + int(x), amp=0.6, taper_start=0.6, taper_end=0.3, pass2=False)
            x += 36
        else:
            x += 8
        if (nm, cur, need) != txt_parts[-1]:
            blob(ctx, x + 4, y + 26, 3.0, "ink_fade", seed=66 + int(x), points=6, amp=0.3)
            x += 22
    ctx.restore()


# ---------------------------------------------------------------- BOTTOM BANNER
def _lantern_icon(ctx, cx, cy, s=1.0, t=0.0):
    """Đèn Mực — biểu tượng lễ hội: đèn lồng giấy viền mực, lửa cam bên trong."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    glow(ctx, 0, 0, 46, "fire_lt", 0.55 + 0.08 * math.sin(t * 7), additive=True)
    # quai
    brush(ctx, [(0, -30), (0, -40)], 4.0, "paper_lt", seed=701, amp=0.5, taper_start=1.0, taper_end=0.6, pass2=False)
    for i, (bx, a) in enumerate([(-8, -0.5), (0, 0.0), (8, 0.5)]):
        brush(ctx, [(0, -40), (bx, -46)], 3.2, "paper_lt", seed=702 + i, amp=0.4, taper_start=1.0, taper_end=0.4, pass2=False)
    # thân đèn
    body = [(-22, -26), (22, -26), (28, -4), (22, 22), (0, 30), (-22, 22), (-28, -4)]
    shape(ctx, body, "red_dk", "ink", 3.2, seed=705, amp=1.4)
    inner = [(-13, -20), (13, -20), (17, -4), (12, 15), (0, 20), (-12, 15), (-17, -4)]
    K.fill_shape(ctx, inner, "fire", seed=706, amp=1.0)
    # lửa nhỏ
    fl = 0.9 + 0.12 * math.sin(t * 15)
    tongue = [(0, 12), (-7, 2), (-3, -8 * fl), (0, -15 * fl), (4, -7 * fl), (7, 1)]
    K.fill_shape(ctx, tongue, "fire_lt", seed=707, amp=0.8)
    tongue2 = [(0, 9), (-3, 2), (0, -8 * fl), (3, 2)]
    K.fill_shape(ctx, tongue2, "cream", seed=708, amp=0.5)
    # nắp & đáy
    shape(ctx, [(-26, -28), (26, -28), (22, -36), (-22, -36)], "ink", "ink", 2.0, seed=709, amp=0.8, smooth=False)
    shape(ctx, [(-18, 23), (18, 23), (13, 32), (-13, 32)], "ink", "ink", 2.0, seed=710, amp=0.8, smooth=False)
    # tua rua
    for k in range(3):
        brush(ctx, [(-8 + k * 8, 32), (-8 + k * 8, 42)], 3.2, "red", seed=711 + k, amp=0.5, taper_start=0.9, taper_end=0.3, pass2=False)
    ctx.restore()


def draw_bottom_banner(ctx, title="LỄ HỘI ĐÈN MỰC", sub="CÒN 6 NGÀY", t=0.0, alpha=1.0, y=1802, slide=0.0):
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(0, 260 * slide)
    ctx.push_group()
    cy = y
    # đuôi ruy băng 2 bên (nếp gấp)
    for side in (-1, 1):
        ex = 540 + side * 470
        tail = [(ex, cy - 46), (ex + side * 56, cy - 46), (ex + side * 32, cy), (ex + side * 58, cy + 46), (ex, cy + 46)]
        fill_shape(ctx, [(x, y2 + 8) for x, y2 in tail], "ink", seed=721, amp=1.5, alpha=0.25)
        shape(ctx, tail, "red_dk", "ink", 4.5, seed=722, amp=1.5, smooth=False)
    # dải chính
    main = [(-20, cy - 54), (100, cy - 56), (300, cy - 52), (540, cy - 55), (780, cy - 51), (980, cy - 55), (1100, cy - 54), (1096, cy + 52), (900, cy + 55), (640, cy + 51), (400, cy + 55), (180, cy + 52), (-20, cy + 54)]
    fill_shape(ctx, [(x, y2 + 9) for x, y2 in main], "ink", seed=723, amp=2.0, alpha=0.28)
    g = cairo.LinearGradient(0, cy - 54, 0, cy + 54)
    g.add_color_stop_rgba(0, 0.80, 0.25, 0.17, 1); g.add_color_stop_rgba(0.5, 0.72, 0.20, 0.14, 1); g.add_color_stop_rgba(1, 0.56, 0.15, 0.10, 1)
    K.fill_shape(ctx, main, (0.72, 0.2, 0.14), seed=724, amp=1.8, smooth=False)
    ctx.save(); ctx.new_path(); K.poly_path(ctx, K.wobbly(main, 1.0, 724, 18, closed=True)); ctx.clip()
    ctx.rectangle(0, cy - 60, W, 126); ctx.set_source(g); ctx.fill()
    # hatch sẫm 2 đầu
    hatch(ctx, [(0, cy - 60), (170, cy - 60), (150, cy + 60), (0, cy + 60)], angle=50, spacing=9, width=2.0, color="red_dk", seed=725, alpha=0.55, amp=0.8)
    hatch(ctx, [(910, cy - 60), (1080, cy - 60), (1080, cy + 60), (930, cy + 60)], angle=50, spacing=9, width=2.0, color="red_dk", seed=726, alpha=0.55, amp=0.8)
    ctx.restore()
    outline(ctx, main, 5.0, "ink", seed=727, amp=1.6, closed=True, double=False, smooth=False)
    # chỉ khâu nét đứt trên/dưới
    for yy in (cy - 40, cy + 40):
        for k in range(0, 40):
            x0 = 30 + k * 26
            if 200 < x0 < 300 or 780 < x0 < 880:
                continue
            tw = K.draw_text(ctx, "·", x0, yy, K.FONT_SANS, 34, "fire_lt", "cm", alpha=0.75)
    # đèn mực bên trái
    _lantern_icon(ctx, 142, cy - 2, 1.08, t)
    # tiêu đề
    draw_text_outline(ctx, title, 575, cy - 2, K.FONT_GOTH, 72, "paper_lt", "ink", 5, "cm", wght=800, spacing=1.5)
    draw_text(ctx, sub, 978, cy + 1, K.FONT_HAND2, 33, "fire_lt", "cm", rot=-0.03)
    # lật nhẹ theo nhịp
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# ---------------------------------------------------------------- SUBTITLE / TEXT
def wrap_text(ctx, text, font, size, max_w, wght=None):
    words = text.split(" ")
    lines = []; cur = ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if K.text_width(trial, font, size, wght) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur); cur = w_
    if cur:
        lines.append(cur)
    return lines


def draw_subtitle(ctx, text, alpha=1.0, y=1668, size=46, max_w=950, color="paper_lt", outline_col="ink", line_h=None, font=None, wght=None):
    if not text or alpha <= 0.01:
        return
    font = font or K.FONT_SANS
    line_h = line_h or int(size * 1.26)
    lines = wrap_text(ctx, text, font, size, max_w, wght)
    # tránh rớt 1-2 chữ lẻ xuống dòng 2: thu nhẹ cỡ chữ để vừa 1 dòng;
    # nếu không vừa (câu quá dài) thì chia 2 dòng cân đối tại chỗ ngắt từ đẹp nhất
    if len(lines) > 1 and len(lines[-1].split(" ")) <= 2:
        fixed = False
        for fac in (0.94, 0.90):
            s2 = int(round(size * fac))
            if s2 < size and K.text_width(text, font, s2, wght) <= max_w:
                size = s2; lines = [text]; fixed = True; break
        if not fixed:
            words = text.split(" ")
            for prefer_punct in (True, False):
                best = None
                for k in range(1, len(words)):
                    if prefer_punct and not words[k - 1].endswith((",", ";", ":", ".", "!", "?")):
                        continue
                    a = " ".join(words[:k]); b = " ".join(words[k:])
                    wa = K.text_width(a, font, size, wght); wb = K.text_width(b, font, size, wght)
                    if wa <= max_w and wb <= max_w:
                        m = max(wa, wb) - (120 if prefer_punct else 0)
                        if best is None or m < best[0]:
                            best = (m, [a, b])
                if best is not None:
                    lines = best[1]
                    break
    line_h = int(size * 1.26)
    n = len(lines)
    y0 = y if n == 1 else (y + 4) - (n - 1) * line_h
    for i, ln in enumerate(lines):
        if wght:
            draw_text(ctx, ln, 542, y0 + i * line_h + 4, font, size, "ink", "cm", alpha=alpha * 0.5, wght=wght, stroke=9)
        draw_text_outline(ctx, ln, 540, y0 + i * line_h, font, size, color, outline_col, 7.5, "cm", alpha=alpha, wght=wght)


def draw_popup(ctx, text, x, y, life=1.0, color="fire_lt", size=58, seed=0):
    """Popup tên món đồ (vd 'Cỏ Khô') — life 0..1 (0 vừa hiện, 1 hết)."""
    if life <= 0 or life >= 1:
        return
    a = 1.0 if life < 0.65 else max(0.0, 1.0 - (life - 0.65) / 0.35)
    yy = y - 86 * (life ** 0.7)
    sc = 1.0 + 0.28 * max(0.0, 1 - life / 0.16)
    draw_text_outline(ctx, text, x, yy, K.FONT_HAND2, size, color, "ink", 8, "cm", alpha=a, scale=sc)


def draw_toast(ctx, text, alpha=1.0, y=300, fill="ink", text_color="paper_lt", size=38, slide=0.0, icon=None, t=0.0):
    """Biển tên nổi (vd 'Bó Đuốc'); icon='flame' vẽ thêm ngọn lửa nhỏ bên trái."""
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(0, (1 - slide) * -26)
    tw = K.text_width(text, K.FONT_HAND2, size)
    extra = 52 if icon == "flame" else 0
    w_box = tw + 84 + extra
    x0 = 540 - w_box / 2
    ctx.save(); ctx.push_group()
    ink_plaque(ctx, x0, y - 32, x0 + w_box, y + 32, seed=931, fill=fill, amp=3.5)
    if icon == "flame":
        PR.flame(ctx, x0 + 46, y + 13, 2.2, t=t, size=0.85, seed=7, glow_alpha=0.45, embers=False)
        draw_text(ctx, text, 540 + extra / 2, y, K.FONT_HAND2, size, text_color, "cm")
    else:
        draw_text(ctx, text, 540, y, K.FONT_HAND2, size, text_color, "cm")
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()
    ctx.restore()


def draw_durbar(ctx, x, y, frac=0.62, alpha=1.0, label="Bó Đuốc"):
    """Thanh độ bền đuốc nhỏ: nhãn + thanh lửa."""
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.push_group()
    w_bar = 230; h_bar = 26
    x0 = x - w_bar / 2
    torn_panel(ctx, x0 - 20, y - 16, x0 + w_bar + 20, y + h_bar + 40, seed=951, fill="paper_lt", lw=3.5, shadow=True, amp=2.0)
    draw_text(ctx, label, x0 - 4, y + 8, K.FONT_HAND2, 25, "ink", "lm")
    draw_text(ctx, f"{int(round(frac * 100))}%", x0 + w_bar + 4, y + 8, K.FONT_HAND2, 26, "red_dk" if frac < 0.35 else "ink", "rm")
    # thanh
    ctx.save(); ctx.translate(x0, y + h_bar + 14)
    ctx.rectangle(0, 0, w_bar, 14); ctx.set_source_rgba(*K.col("ink", 0.22)); ctx.fill()
    ctx.rectangle(0, 0, w_bar * max(0.0, min(1.0, frac)), 14)
    ctx.set_source_rgba(*K.col("red" if frac < 0.35 else "fire")); ctx.fill()
    ctx.rectangle(0, 0, w_bar, 14); ctx.set_source_rgba(*K.col("ink")); ctx.set_line_width(3.0); ctx.stroke()
    ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()


def draw_creature_tag(ctx, x, y, text="Bóng Đói", alpha=1.0, size=64, color="red", seed=5):
    if alpha <= 0.01:
        return
    draw_text_outline(ctx, text, x, y, K.FONT_HAND2, size, color, "ink", 8, "cm", alpha=alpha, rot=-0.04)
    # gạch chân mực đỏ
    br = [(x - 140, y + 34), (x - 30, y + 40), (x + 110, y + 32), (x + 150, y + 38)]
    brush(ctx, br, 7.0, "red_dk", seed=seed, amp=2.0, alpha=alpha, taper_start=0.4, taper_end=0.2, pass2=False)


# ---------------------------------------------------------------- CRAFT CARD (trang sổ tay)
def draw_craft_card(ctx, t_in=1.0, t=0.0, pressed=0.0, done=0.0, items=(("Cỏ Khô", 2, 2), ("Cành Khô", 2, 2))):
    """Trang sổ tay vẽ tay: BÓ ĐUỐC + nguyên liệu + dấu đỏ 'XONG!' (không nút bấm, không con trỏ).
    t_in 0..1 (0 = ẩn, 1 = hiện đủ). pressed 0..1: đóng dấu + hình vẽ bùng lửa. done 0..1: tan đi."""
    if t_in <= 0.01:
        return
    sc = (0.82 + 0.18 * _ease_out(t_in)) * (1.0 - 0.12 * done)
    alpha = min(1.0, t_in * 1.6) * (1.0 - done)
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(540, 930); ctx.scale(sc, sc); ctx.translate(-540, -930)
    ctx.push_group()
    # bóng + trang giấy
    card = torn_rect_pts(220, 618, 860, 1262, 971, step=34, amp=4.0)
    fill_shape(ctx, [(x + 10, y + 14) for x, y in card], "ink", seed=972, amp=2.0, alpha=0.28)
    shape(ctx, card, "paper_lt", "ink", 6.0, seed=973, amp=2.2)
    inner = torn_rect_pts(244, 642, 836, 1238, 975, step=40, amp=2.5)
    outline(ctx, inner, 2.4, "ink_fade", seed=976, amp=1.6, closed=True, alpha=0.7, double=False)
    # tiêu đề
    draw_text(ctx, "TRANG SỔ TAY", 540, 678, K.FONT_HAND2, 32, "ink_fade", "cm", spacing=3)
    draw_text(ctx, "BÓ ĐUỐC", 540, 744, K.FONT_GOTH, 88, "ink", "cm", wght=800, spacing=2)
    brush(ctx, [(360, 790), (540, 796), (720, 786)], 4.5, "fire", seed=977, amp=2.0, taper_start=0.3, taper_end=0.3, pass2=False)
    # hình bó đuốc — bùng lửa khi đã làm xong
    PR.torch_icon(ctx, 540, 944, 3.9, ang=-0.22, t=t, lit=(pressed > 0.04), seed=31, show_flame=(pressed > 0.04))
    # nguyên liệu
    items = tuple(items)
    for i, (nm, cur, need) in enumerate(items):
        ry = 1040 + i * 60
        cut = cur >= need
        if nm.startswith("Cỏ"):
            PR.dry_grass(ctx, 330, ry + 16, 2.0, seed=1, t=0.3, picked=False)
        elif nm.startswith("Cành"):
            PR.twig(ctx, 330, ry + 14, 1.9, seed=2, t=0.3)
        draw_text(ctx, nm, 380, ry, K.FONT_HAND2, 38, "ink", "lm")
        draw_text(ctx, f"×{need}", 640, ry, K.FONT_HAND2, 40, "ink" if cut else "red_dk", "lm")
        if cut:
            brush(ctx, [(724, ry), (737, ry + 13), (762, ry - 14)], 5.5, "sage_dk", seed=980 + i, amp=0.6, taper_start=0.6, taper_end=0.3, pass2=False)
        else:
            blob(ctx, 706, ry, 6.0, "ink_fade", seed=982 + i, points=8, amp=0.6, alpha=0.5)
    # dấu đỏ "XONG!" (thay cho nút bấm + con trỏ chuột)
    if pressed > 0.02:
        st = 1.75 - 0.75 * _ease_out(min(1.0, pressed * 1.15))
        sa = min(1.0, pressed * 3.5)
        ctx.save()
        ctx.translate(540, 1174); ctx.rotate(-0.085); ctx.scale(st, st)
        ring = [(150 * math.cos(k / 20 * TAU), 52 * math.sin(k / 20 * TAU)) for k in range(20)]
        brush(ctx, ring, 7.0, "red_dk", seed=985, closed=True, amp=2.4, alpha=0.92 * sa, pass2=False)
        ring2 = [(130 * math.cos(k / 18 * TAU), 40 * math.sin(k / 18 * TAU)) for k in range(18)]
        outline(ctx, ring2, 3.0, "red_dk", seed=987, amp=1.6, closed=True, alpha=0.85 * sa, double=False)
        draw_text(ctx, "XONG!", 0, -3, K.FONT_GOTH, 54, "red", "cm", alpha=sa, wght=800, spacing=2, rot=-0.03)
        ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)
    ctx.restore()


def _ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


# ---------------------------------------------------------------- interjection / hook texts
def draw_hook_text(ctx, text, alpha=1.0, scale=1.0, y=1560, color="ink", t=0.0, font=None, size=104, rot=-0.02, sub=None, sub_color="red", seed=5):
    if alpha <= 0.01:
        return
    font = font or K.FONT_HAND
    draw_text(ctx, text, 540, y, font, size, color, "cm", alpha=alpha, wght=900, scale=scale, rot=rot, jitter=2.0, seed=seed)
    if sub:
        draw_text(ctx, sub, 540, y + size * 0.62, K.FONT_HAND2, size * 0.58, sub_color, "cm", alpha=alpha, scale=scale, rot=rot)


def draw_next_card(ctx, alpha=1.0, day=2, title="MIẾNG ĂN ĐẦU TIÊN", scale=1.0, cy=900):
    """Thẻ chữ mực cuối tập: NGÀY 2 — MIẾNG ĂN ĐẦU TIÊN."""
    if alpha <= 0.01:
        return
    ctx.save()
    ctx.translate(540, cy); ctx.scale(scale, scale)
    # vệt mực loang sau chữ
    splash = [(-560, -150), (-260, -196), (120, -168), (450, -196), (575, -96), (505, 14), (548, 118), (250, 180), (-200, 196), (-520, 168), (-620, 66), (-590, -66)]
    K.fill_shape(ctx, splash, "ink", seed=991, amp=10, alpha=0.94 * alpha, spacing=26)
    draw_text(ctx, "NGÀY", 0, -168, K.FONT_SANS, 36, "fire_lt", "cm", alpha=alpha, spacing=8)
    draw_text(ctx, str(day), 0, -82, K.FONT_GOTH, 160, "paper_lt", "cm", alpha=alpha, wght=800)
    draw_text_outline(ctx, title, 0, 92, K.FONT_GOTH, 72, "fire_lt", "ink", 6, "cm", alpha=alpha, wght=800, spacing=1.5)
    ctx.restore()


if __name__ == "__main__":
    out = os.path.dirname(os.path.abspath(__file__))
    surf, ctx = K.new_frame("paper")
    # nền tối mô phỏng để soi chữ/banner
    ctx.set_source_rgb(0.86, 0.80, 0.68); ctx.paint()
    from voi import Voi, pose
    rig = Voi()
    stats = [("Đói", 0.55, "doi"), ("Mất não", 0.35, "nao"), ("Máu", 0.82, "mau"), ("Bị ướt", 0.32, "uot")]
    draw_top_bar(ctx, rig, day=1, phase="day", prog=0.18, expr="neutral",
                 mission={"items": [("Cỏ Khô", 2, 2), ("Cành Khô", 2, 2), ("Đá Lửa", 1, 1)]}, stats=stats)
    draw_craft_card(ctx, t_in=1.0, t=0.5, pressed=1.0, done=0.0, items=(("Cỏ Khô", 2, 2), ("Cành Khô", 2, 2)))
    draw_popup(ctx, "Bó Đuốc!", 540, 1410, life=0.45, color="fire_lt", size=66)
    draw_durbar(ctx, 860, 1560, frac=0.62)
    draw_subtitle(ctx, "Vối buộc cỏ khô và cành khô thành bó đuốc.", y=1700)
    draw_bottom_banner(ctx, t=0.4)
    K.apply_paper(ctx, 0.6)
    K.save_png(surf, os.path.join(out, "hud_sheet.png"))
    # sheet 2: thẻ NGÀY 2 + các thành phần khác (đêm căng thẳng: đói + mất não + máu đỏ)
    surf2, ctx2 = K.new_frame("paper")
    ctx2.set_source_rgb(0.82, 0.76, 0.64); ctx2.paint()
    draw_next_card(ctx2, 1.0, 2, "MIẾNG ĂN ĐẦU TIÊN", cy=470)
    stats2 = [("Đói", 0.86, "doi"), ("Mất não", 0.91, "nao"), ("Máu", 0.33, "mau"), ("Bị ướt", 0.05, "uot")]
    draw_creature_tag(ctx2, 320, 980, "Bóng Đói", size=68)
    draw_toast(ctx2, "Bó Đuốc", alpha=1.0, y=1130, slide=1.0, icon="flame", t=0.3)
    draw_popup(ctx2, "Cỏ Khô", 300, 1350, life=0.4)
    draw_durbar(ctx2, 760, 1420, frac=0.31)
    draw_top_bar(ctx2, rig, day=2, phase="dusk", prog=0.66, expr="scared", mission=None, stats=stats2)
    draw_bottom_banner(ctx2, t=0.4)
    K.apply_paper(ctx2, 0.6)
    K.save_png(surf2, os.path.join(out, "hud_sheet2.png"))
    print("ok")

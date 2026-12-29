# -*- coding: utf-8 -*-
"""episode_kit — Tiện ích dùng chung Tập 03 → Tập 50:
  1. chunk_sub_3_5(text, t0, t1, t): chia phụ đề tự động 3–5 chữ/lần khớp thời gian.
  2. so_tay_page(ctx, mode, ...): 4 mẫu trang Sổ Tay chuẩn dst-kb/14:
       - "task":    Giao việc cụ thể + nguyên liệu
       - "warning": Cảnh báo trước (viền đỏ son)
       - "recipe":  Công thức cứu nguy giữa cao trào
       - "mistake": Ghi chú hậu quả hài (dấu gạch đỏ X)

Chạy trực tiếp file để xuất bảng QA vào $TMPDIR/kb_qa/so_tay_pages_qa.png.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "07-render"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "04-props"))
import inkcore as K
from inkcore import brush, fill_shape, outline, shape, draw_text, PAL
import hud as HUD


def chunk_sub_3_5(text, max_words=5, min_words=3):
    """Chia câu tiếng Việt thành danh sách cụm 3–5 chữ cân đối (không rớt 1 chữ lẻ)."""
    words = [w for w in str(text).strip().split() if w]
    n = len(words)
    if n <= max_words:
        return [" ".join(words)] if words else []
    out = []
    i = 0
    while i < n:
        rem = n - i
        if rem <= max_words:
            out.append(" ".join(words[i:]))
            break
        take = max_words
        if rem - take < min_words:
            take = max(min_words, rem // 2)
        out.append(" ".join(words[i:i + take]))
        i += take
    return out


def active_sub_chunk(text, t0, t1, t, max_words=5, min_words=3):
    """Trả cụm chữ 3–5 từ đúng thời điểm t trong [t0, t1]."""
    if not (t0 <= t <= t1):
        return ""
    chunks = chunk_sub_3_5(text, max_words=max_words, min_words=min_words)
    if not chunks:
        return ""
    lens = [max(1, len(c)) for c in chunks]
    tot = float(sum(lens))
    u = (t - t0) / max(1e-6, t1 - t0)
    acc = 0.0
    for c, L in zip(chunks, lens):
        acc += L / tot
        if u <= acc + 1e-9:
            return c
    return chunks[-1]


def so_tay_page(ctx, mode="task", header="", title="", body="", items=(), t_in=1.0, cy=930, seed=771):
    """Vẽ 1 trong 4 mẫu trang Sổ Tay chuẩn dst-kb/14:
    mode: 'task' | 'warning' | 'recipe' | 'mistake'.
    """
    if t_in <= 0.01:
        return
    ease = 1.0 - (1.0 - max(0.0, min(1.0, t_in))) ** 3
    sc = 0.84 + 0.16 * ease
    alpha = min(1.0, t_in * 1.5)
    accent = {"task": "umber_dk", "warning": "red", "recipe": "sage_dk", "mistake": "red_dk"}.get(mode, "ink")
    default_hdr = {
        "task": "NHIỆM VỤ SỔ TAY",
        "warning": "CẢNH BÁO TRƯỚC!",
        "recipe": "CÔNG THỨC CỨU NGUY",
        "mistake": "GHI CHÚ SAI LẦM",
    }.get(mode, "SỔ TAY")
    header = header or default_hdr

    ctx.save()
    ctx.translate(540, cy); ctx.scale(sc, sc); ctx.translate(-540, -cy)
    ctx.push_group()
    card = HUD.torn_rect_pts(180, cy - 260, 900, cy + 260, seed, step=34, amp=4.0)
    fill_shape(ctx, [(x + 10, y + 14) for x, y in card], "ink", seed=seed + 1, amp=1.8, alpha=0.28)
    shape(ctx, card, "paper_lt", "red" if mode == "warning" else "ink", 7.0 if mode == "warning" else 5.5, seed=seed + 2, amp=2.0)
    inner = HUD.torn_rect_pts(204, cy - 236, 876, cy + 236, seed + 3, step=40, amp=2.2)
    outline(ctx, inner, 2.5, accent, seed=seed + 4, amp=1.4, closed=True, alpha=0.72, double=False)

    # header + tiêu đề lớn
    draw_text(ctx, header, 540, cy - 190, K.FONT_SANS, 30, accent, "cm", spacing=3)
    brush(ctx, [(280, cy - 160), (800, cy - 158)], 4.0, accent, seed=seed + 5, amp=1.4, pass2=False)

    ts = 64.0
    while K.text_width(title, K.FONT_GOTH, ts) > 640 and ts > 34:
        ts -= 2.0
    draw_text(ctx, title, 540, cy - 92, K.FONT_GOTH, ts, "red_dk" if mode in ("warning", "mistake") else "ink", "cm", wght=800)

    # dòng mô tả giữa
    if body:
        lines = HUD.wrap_text(ctx, body, K.FONT_HAND2, 38, 610)
        for i, ln in enumerate(lines[:3]):
            draw_text(ctx, ln, 540, cy + 8 + i * 48, K.FONT_HAND2, 38, "ink_soft", "cm")

    # danh sách nguyên liệu / bước ngắn
    if items:
        y_start = cy + (108 if body else 20)
        for i, row in enumerate(items[:3]):
            draw_text(ctx, str(row), 540, y_start + i * 46, K.FONT_SANS, 30, "ink" if mode != "warning" else "red_dk", "cm")

    # dấu đỏ đặc trưng cho mistake
    if mode == "mistake":
        ctx.save(); ctx.translate(780, cy + 128); ctx.rotate(-0.18)
        brush(ctx, [(-46, -46), (46, 46)], 12.0, "red", seed=seed + 10, pass2=False)
        brush(ctx, [(46, -46), (-46, 46)], 12.0, "red", seed=seed + 11, pass2=False)
        ctx.restore()

    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


if __name__ == "__main__":
    import tempfile
    out_dir = os.path.join(tempfile.gettempdir(), "kb_qa")
    os.makedirs(out_dir, exist_ok=True)
    # Test chunking
    s = "Đêm nay quyển sách đã lật trang mới, ngày mai phải dựng Nồi Nấu Ăn."
    ch = chunk_sub_3_5(s)
    assert all(3 <= len(c.split()) <= 5 for c in ch), ch
    print("chunk_sub_3_5 OK:", ch)
    # Render 4 templates
    surf, ctx = K.new_frame("paper")
    for idx, (mode, title, body, items) in enumerate([
        ("task", "Dựng Nồi Nấu Ăn", "Cần nấu chín thức ăn khỏi tụt Não!", ["3 Đá Đẽo · 6 Than · 6 Cành"]),
        ("warning", "ĐÊM 11: TRĂNG RẰM", "Lợn rừng sẽ hóa Sói rượt xuyên đêm!", ["Dự trữ 15 Gỗ · 10 Đá"]),
        ("recipe", "Mẹo Ngỗng Sừng", "Dọn đàn con trước khi đánh mẹ!", ["Lông Ngỗng => Quạt Ba Tiêu"]),
        ("mistake", "4 Mật = Trừ Máu!", "Đừng nhét 4 Mật Ong vào Nồi!", ["Ra Kẹo Cứng: -3 Máu"]),
    ]):
        ctx.save()
        ctx.scale(0.5, 0.5)
        ctx.translate((idx % 2) * 1080, (idx // 2) * 1920)
        so_tay_page(ctx, mode=mode, title=title, body=body, items=items, t_in=1.0, cy=930, seed=770 + idx * 20)
        ctx.restore()
    K.apply_paper(ctx, 0.35)
    p = os.path.join(out_dir, "so_tay_pages_qa.png")
    K.save_png(surf, p)
    print("Saved", p)

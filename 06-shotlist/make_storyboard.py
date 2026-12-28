# -*- coding: utf-8 -*-
"""Dựng bảng storyboard (contact sheet) từ 19 khung hình đại diện trong frames/.
Chạy: python3 make_storyboard.py   (sau khi 07-render/scene.py đã render xong frames)"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, "frames")
FONT = os.path.join(HERE, "..", "07-render", "fonts", "BeVietnamPro-Bold.ttf")

BOUNDS = [0.0, 2.0, 4.5, 8.0, 10.0, 11.5, 13.5, 15.0, 18.0, 20.5, 24.0, 27.0, 31.0, 34.0, 38.0, 43.0, 47.0, 51.0, 54.0, 56.0]
TIMES = [1.35, 4.05, 7.3, 9.32, 10.72, 13.08, 14.35, 16.45, 19.3, 23.4, 26.4, 30.3, 31.8, 37.3, 41.9, 46.2, 50.2, 53.0, 54.66]
TITLES = [
    "Vối bị kéo vào Xứ Mực", "Luật số 1: ĐỪNG ĐỂ TRỜI TỐI · mắt trong chữ Ố", "Tỉnh dậy · tay áo đã có sẵn chữ Vối",
    "Nhặt Cỏ Khô (1)", "Nhặt Cỏ Khô (2)", "Cành Khô · Thỏ Mực", "Đá Lửa · đủ đồ", "Sổ tay · Bó Đuốc",
    "Bó Đuốc bùng lửa", "Chạng vạng · 3 nhịp", "Mực sống tràn vào · Tối rồi!", "Bóng Đói trồi lên · Bóng Mực cắn",
    "Vung đuốc · Tránh ra!", "Đôi mắt lớn mở ra", "Lùi bước · đuốc 62% → 31%", "Cận cảnh: “Chỉ cần lửa không tắt.”",
    "Bước tới · mắt lớn khép lại", "Thẻ NGÀY 2 — MIẾNG ĂN ĐẦU TIÊN", "Giọt mực trắng · gợn sóng hoá mắt",
]


def mmss(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def caption(d, x, y, w, i, size):
    f = ImageFont.truetype(FONT, size)
    f2 = ImageFont.truetype(FONT, max(12, int(size * 0.82)))
    d.text((x + 4, y), f"SHOT {i + 1:02d}", font=f, fill=(255, 176, 80))
    t = f" · {mmss(TIMES[i])}"
    tw = d.textlength(f"SHOT {i + 1:02d}", font=f)
    d.text((x + 4 + tw, y + (size - int(size * 0.82)) // 2 + 1), t, font=f2, fill=(232, 226, 210))
    d.text((x + 4, y + size + 4), TITLES[i], font=f2, fill=(190, 184, 170))


def build_sheet(idx, out_path, cols=3, cell_w=400, cell_h=711, cap_h=66, margin=24, bg=(22, 20, 19)):
    i0, i1 = idx * 5, min(idx * 5 + 5, len(TIMES))
    n = i1 - i0
    rows = 2 if n > 3 else 1
    W = cols * cell_w + 2 * margin
    H = rows * (cell_h + cap_h) + 2 * margin + (18 if rows > 1 else 0)
    sheet = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(sheet)
    for j, i in enumerate(range(i0, i1)):
        r, c = divmod(j, cols)
        if r == 1 and n - cols < cols:
            c = j - cols + (cols - (n - cols)) / 2.0
        x = int(margin + c * cell_w + 5)
        y = margin + r * (cell_h + cap_h + 18)
        im = Image.open(os.path.join(FRAMES, f"shot_{i + 1:02d}.png")).convert("RGB").resize((cell_w - 10, cell_h), Image.LANCZOS)
        sheet.paste(im, (x, y))
        caption(d, x, y + cell_h + 4, cell_w, i, 21)
    sheet.save(out_path, quality=90)
    print("saved", os.path.basename(out_path), sheet.size)


def build_overview(out_path, cols=5, cell_w=270, cell_h=480, cap_h=46, margin=18, bg=(22, 20, 19)):
    rows = (len(TIMES) + cols - 1) // cols
    W = cols * cell_w + 2 * margin
    H = rows * (cell_h + cap_h) + 2 * margin
    sheet = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(sheet)
    for i in range(len(TIMES)):
        r, c = divmod(i, cols)
        x = margin + c * cell_w + 5
        y = margin + r * (cell_h + cap_h)
        im = Image.open(os.path.join(FRAMES, f"shot_{i + 1:02d}.png")).convert("RGB").resize((cell_w - 10, cell_h), Image.LANCZOS)
        sheet.paste(im, (x, y))
        f = ImageFont.truetype(FONT, 16)
        d.text((x, y + cell_h + 4), f"SHOT {i + 1:02d} · {mmss(TIMES[i])}", font=f, fill=(255, 176, 80))
        d.text((x, y + cell_h + 24), TITLES[i][:34], font=ImageFont.truetype(FONT, 13), fill=(190, 184, 170))
    sheet.save(out_path, quality=88)
    print("saved", os.path.basename(out_path), sheet.size)


if __name__ == "__main__":
    for k in range(4):
        build_sheet(k, os.path.join(HERE, f"storyboard_{k + 1}.jpg"))
    build_overview(os.path.join(HERE, "storyboard_overview.jpg"))

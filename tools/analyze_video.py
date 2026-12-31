# -*- coding: utf-8 -*-
"""analyze_video.py — DỊCH NGƯỢC phim ra dữ liệu: cấu trúc cảnh + màu sắc + vị trí chuyển động.

Không dùng AI nặng: cắt cảnh bằng hiệu số khung hình, bảng màu bằng lượng tử hoá PIL,
vị trí nhân vật/phụ kiện đang chuyển động bằng bounding-box của vùng thay đổi giữa các khung liên tiếp.
Chạy: python3 tools/analyze_video.py <video.mp4> [outdir]
Kết quả: report.md (bảng từng cảnh) + montage_annotated.png (khung mẫu vẽ bbox chuyển động).
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

FPS_SAMPLE = 4          # khung/giây dùng để phân tích
SCALE_W = 270           # thu nhỏ khung khi phân tích (tỉ lệ giữ 9:16)
CUT_THRESH = 14.0       # ngưỡng độ lệch sáng TB giữa 2 khung liên tiếp -> cắt cảnh mới


def extract_frames(video, outdir):
    os.makedirs(outdir, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video,
                    "-vf", f"fps={FPS_SAMPLE},scale={SCALE_W}:-2",
                    os.path.join(outdir, "f_%05d.png")], check=True)
    files = sorted(f for f in os.listdir(outdir) if f.startswith("f_") and f.endswith(".png"))
    return [os.path.join(outdir, f) for f in files]


def palette(img, n=5):
    w0, h0 = img.size
    small = img.resize((160, max(8, int(160 * h0 / w0))))
    q = small.quantize(colors=n, method=Image.MEDIANCUT)
    pal = q.getpalette()[: n * 3]
    counts = q.getcolors()
    out = []
    for cnt, idx in sorted(counts or [], reverse=True):
        r, g, b = pal[idx * 3: idx * 3 + 3]
        out.append((f"#{r:02X}{g:02X}{b:02X}", cnt))
    total = sum(c for _, c in out) or 1
    return [(h, round(c / total * 100, 1)) for h, c in out]


def analyze(video, outdir):
    frames = extract_frames(video, outdir)
    _im0 = Image.open(frames[0])
    SRC_W, SRC_H = _im0.size
    LANDSCAPE = SRC_W >= SRC_H
    grays = []
    for f in frames:
        grays.append(np.asarray(Image.open(f).convert("L"), dtype=float))
    dt = 1.0 / FPS_SAMPLE
    # --- cắt cảnh: điểm nhảy độ lệch sáng lớn giữa 2 khung liên tiếp ---
    cuts = [0]
    for i in range(1, len(grays)):
        if float(np.abs(grays[i] - grays[i - 1]).mean()) > CUT_THRESH:
            cuts.append(i)
    cuts.append(len(frames))
    # gộp các đoạn vụn dưới 1 giây (fade/HUD gây cắt giả) vào cảnh trước
    merged = [cuts[0]]
    for c in cuts[1:]:
        if c - merged[-1] >= FPS_SAMPLE:
            merged.append(c)
    if merged[-1] != cuts[-1]:
        merged.append(cuts[-1])
    cuts = merged
    shots = []
    for s_idx in range(len(cuts) - 1):
        a, b = cuts[s_idx], cuts[s_idx + 1]
        mid = frames[(a + b) // 2]
        img = Image.open(mid).convert("RGB")
        # --- bbox chuyển động trong cảnh: hợp nhất vùng thay đổi của các cặp khung liên tiếp ---
        xs, xe, ys, ye = [], [], [], []
        for i in range(a + 1, b):
            d = np.abs(grays[i] - grays[i - 1]) > 26
            if d.sum() > 40:
                yy, xx = np.where(d)
                xs.append(xx.min()); xe.append(xx.max()); ys.append(yy.min()); ye.append(yy.max())
        bbox = None
        if xs:
            # quy đổi về toạ độ gốc của video (ngang 640x360 hoặc dọc 1080x1920)
            kx = SRC_W / SCALE_W
            ky = SRC_H / _im0.size[1]
            bbox = (int(min(xs) * kx), int(min(ys) * ky), int(max(xe) * kx), int(max(ye) * ky))
        shots.append({
            "n": s_idx + 1, "t0": a * dt, "t1": b * dt, "dur": (b - a) * dt,
            "mid": mid, "palette": palette(img), "bright": round(float(np.asarray(img.convert("L"), dtype=float).mean()), 1),
            "bbox": bbox, "a": a, "b": b,
        })
    # --- montage chú thích: khung giữa mỗi cảnh + bbox chuyển động ---
    cols = 3
    tw, th = (533, 300) if LANDSCAPE else (300, 533)
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 30)), (25, 25, 30))
    dr = ImageDraw.Draw(sheet)
    for k, sh in enumerate(shots):
        im = Image.open(sh["mid"]).resize((tw, th))
        x0, y0 = (k % cols) * tw, (k // cols) * (th + 30)
        sheet.paste(im, (x0, y0 + 30))
        if sh["bbox"]:
            bb = sh["bbox"]
            bx0, by0, bx1, by1 = bb[0] * tw // SRC_W, bb[1] * th // SRC_H, bb[2] * tw // SRC_W, bb[3] * th // SRC_H
            dr.rectangle([x0 + bx0, y0 + 30 + by0, x0 + bx1, y0 + 30 + by1], outline=(255, 80, 60), width=3)
        dr.text((x0 + 6, y0 + 8), f"S{sh['n']:02d} {sh['t0']:.1f}-{sh['t1']:.1f}s bright={sh['bright']}", fill=(255, 230, 160))
    sheet.save(os.path.join(outdir, "montage_annotated.png"))
    # --- báo cáo chữ ---
    lines = [f"# Phân tích ngược phim: {os.path.basename(video)}",
             f"Tổng khung phân tích: {len(frames)} @ {FPS_SAMPLE}fps | Số cảnh cắt được: {len(shots)}", ""]
    for sh in shots:
        pal = ", ".join(f"{h} ({p}%)" for h, p in sh["palette"][:4])
        bb = sh["bbox"]
        bbs = f"x{bb[0]}-{bb[2]}, y{bb[1]}-{bb[3]} (toạ độ gốc {SRC_W}x{SRC_H})" if bb else "tĩnh/ít chuyển động"
        lines.append(f"## S{sh['n']:02d} {sh['t0']:.1f}s–{sh['t1']:.1f}s ({sh['dur']:.1f}s) | sáng TB {sh['bright']}")
        lines.append(f"- Bảng màu chính: {pal}")
        lines.append(f"- Vùng chuyển động (nhân vật/vật): {bbs}")
        lines.append("")
    report = os.path.join(outdir, "report.md")
    open(report, "w", encoding="utf-8").write("\n".join(lines))
    print("\n".join(lines[:12]))
    print(f"... ({len(shots)} cảnh) -> {report}")
    return shots


if __name__ == "__main__":
    video = sys.argv[1]
    outdir = sys.argv[2] if len(sys.argv) > 2 else "/data/user/0/ai.antigem/files/usr/tmp/opencode/video_analysis"
    analyze(video, outdir)

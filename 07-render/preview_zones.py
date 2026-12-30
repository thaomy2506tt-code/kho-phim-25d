# -*- coding: utf-8 -*-
"""preview_zones.py — chụp mẫu cảnh nền từng ô bản đồ (Base/A1-A4/B1-B4/C1-C4/D1-D2) để chủ xưởng duyệt.
Mỗi ô = 1 khung tranh đúng hệ tile (camera bám tâm ô, nền trời vẽ lớp màn hình, cảnh ô vẽ trong lớp zoom).
Chạy: python3 07-render/preview_zones.py [outdir]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import inkcore as K
import scene_ep06 as S
import ep03_shots as E3
import ep06_shots as E6
import zones_scenery as ZS

ZONES = ["Base", "A1", "A2", "A3", "A4", "B1", "B2", "B3", "B4", "C1", "C2", "C3", "C4", "D1", "D2", "D3", "D4"]
# tâm khung theo ô: ngang = tâm ô; C = hậu cảnh (zoom nhỏ, tâm cao), D = tiền cảnh (zoom lớn, tâm thấp)
FRAMING = {
    "Base": (0, 0.27, 1150), "A1": (-4320, 1.0, 1120), "A2": (-8640, 1.0, 1120), "A3": (-12960, 1.0, 1120), "A4": (-17280, 0.95, 1120),
    "B1": (4320, 1.0, 1120), "B2": (8640, 1.0, 1120), "B3": (12960, 1.0, 1120), "B4": (17280, 1.0, 1120),
    "C1": (-1080, 0.95, 1450), "C2": (-4320, 0.95, 1450), "C3": (-8640, 0.95, 1450), "C4": (-12960, 0.95, 1450),
    "D1": (1080, 0.95, 1450), "D2": (4320, 0.95, 1450), "D3": (8640, 0.95, 1450), "D4": (12960, 0.95, 1450),
}


def render_zone(path, zone, t=7.3):
    surf, ctx = K.new_frame("paper")
    cx, zoom, cy = FRAMING[zone]
    # nền trời/cỏ màn hình trước (như trong shot thật), rồi zoom vào tâm ô và vẽ cảnh riêng của ô
    E6._bg_parallax(S, ctx, t, 0.5, cx, dusk=0.08)
    if zone.startswith("C"):
        # lớp hậu cảnh C*: đồi/núi/sa mạc nằm trên đường chân trời của nền
        ZS.draw_zone(S, ctx, t, zone)
    E6._follow_zoom(S, ctx, cx, zoom, anchor_x=540.0, cy=cy)
    if not zone.startswith("C"):
        ZS.draw_zone(S, ctx, t, zone)
    # mốc giữa khung để đọc tỉ lệ (chỉ bản preview)
    K.blob(ctx, cx, 1360, 20.0, "red", seed=99, points=8, alpha=0.85)
    S.end_zoom(ctx)
    S.vignette(ctx, 0.16)
    K.save_png(surf, path)
    print("ZONE", zone, "->", path)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "cache", "zone_previews")
    os.makedirs(out, exist_ok=True)
    for z in ZONES:
        render_zone(os.path.join(out, f"zone_{z}.png"), z)
    print("DONE", out)

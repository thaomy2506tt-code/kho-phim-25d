# -*- coding: utf-8 -*-
"""split_timelines_ep03.py — tách timeline Ep03 combined (Ngày 4+5) thành 2 tập độc lập:
Ep03 = Ngày 4 + stinger riêng; Ep04 = Ngày 5 (rebase về 0) + stinger riêng.
Quy luật xưởng (2026-12-30): tập >5 phút phải tách theo ngày; mỗi tập có hook đầu + giọt mực/con mắt cuối.
Chạy: python3 07-render/split_timelines_ep03.py  (đọc timeline_ep03_combined.py nếu có, không thì timeline_ep03.py)
"""
import importlib.util, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(HERE, "timeline_ep03_combined.py")
if not os.path.exists(src_path):
    src_path = os.path.join(HERE, "timeline_ep03.py")
spec = importlib.util.spec_from_file_location("tl_all", src_path)
TL = importlib.util.module_from_spec(spec); spec.loader.exec_module(TL)

NAMES = list(TL.SHOT_NAMES); DAYS = list(TL.SHOT_DAYS); PHASES = list(TL.SHOT_PHASES)
BOUNDS = list(TL.BOUNDS); LINES = list(TL.LINES); ROLES = list(TL.LINE_ROLES)
idx = {n: i for i, n in enumerate(NAMES)}

DAY4 = [n for n in NAMES if DAYS[idx[n]] == 4 and not n.startswith("stinger")]
DAY5 = [n for n in NAMES if DAYS[idx[n]] == 5 and not n.startswith("stinger")]
CTA = "Theo dõi để xem tập tiếp nhé."

def slice_ep(day_shots, day_no, stinger_name):
    b0 = BOUNDS[idx[day_shot_first]] if False else None
    start = BOUNDS[idx[day_shots[0]]]
    end = BOUNDS[idx[day_shots[-1]] + 1]
    names = list(day_shots) + [stinger_name]
    days = [DAYS[idx[n]] for n in day_shots] + [day_no]
    phases = [PHASES[idx[n]] for n in day_shots] + ["night"]
    bounds = [round(b - start, 2) for b in BOUNDS[idx[day_shots[0]]: idx[day_shots[-1]] + 2]]
    # bounds hiện gồm start..end của từng shot ngày; thêm mốc kết stinger
    st_dur = 3.40
    bounds = bounds[:-1] + [round(end - start + 0.4, 2), round(end - start + 0.4 + st_dur, 2)]
    lines, roles = [], []
    for (t0, t1, txt) in LINES:
        if start - 0.01 <= t0 < end - 0.01 and txt != CTA:
            lines.append((round(t0 - start, 2), round(t1 - start, 2), txt))
    # roles theo thứ tự lines gốc (lọc cùng điều kiện)
    for (t0, t1, txt), r in zip(LINES, ROLES):
        if start - 0.01 <= t0 < end - 0.01 and txt != CTA:
            roles.append(r)
    s0 = bounds[-2] + 0.75
    lines.append((round(s0, 2), round(s0 + 1.53, 2), CTA)); roles.append("N")
    total = bounds[-1]
    return names, days, phases, bounds, lines, roles, total

day_shot_first = DAY4[0]
ep3 = slice_ep(DAY4, 4, "stinger_eye_ep03")
ep4 = slice_ep(DAY5, 5, "stinger_eye_ep04")

def write(path, tag, data):
    names, days, phases, bounds, lines, roles, total = data
    buf = ["# -*- coding: utf-8 -*-",
           f'"""{os.path.basename(path)} — {tag} ({len(names)} shot, {total:.2f}s)."""',
           f"TOTAL = {total:.2f}", "FPS = 30", f"NFRAMES = {int(round(total * 30))}",
           f"SHOT_NAMES = {names!r}", f"SHOT_DAYS = {days!r}", f"SHOT_PHASES = {phases!r}",
           f"BOUNDS = {bounds!r}", "LINES = ["]
    for t0, t1, txt in lines:
        buf.append(f"    ({t0:.2f}, {t1:.2f}, {txt!r}),")
    buf += ["]", f"LINE_ROLES = {roles!r}", ""]
    open(path, "w", encoding="utf-8").write("\n".join(buf))
    print("WROTE", path, f"TOTAL={total:.2f} shots={len(names)} lines={len(lines)}")

write(os.path.join(HERE, "timeline_ep03.py"), "Tập 03 Ngày 4 + stinger riêng", ep3)
write(os.path.join(HERE, "timeline_ep04.py"), "Tập 04 Ngày 5 + stinger riêng", ep4)

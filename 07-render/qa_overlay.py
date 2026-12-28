# -*- coding: utf-8 -*-
"""QA overlay: render frame CÓ overlay + paper qua scene_v3.render_frame_png.
Dùng: python3 qa_overlay.py            -> render danh sách mặc định
      python3 qa_overlay.py 24.7 25.8  -> render các mốc chỉ định
"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ("03-nhan-vat", "04-props", "05-bo-canh"):
    p = os.path.join(os.path.dirname(HERE), sub)
    if p not in sys.path:
        sys.path.insert(0, p)
sys.path.insert(0, HERE)
OUT = "/data/user/0/ai.antigem/files/usr/tmp/opencode/v3frames/qa"
os.makedirs(OUT, exist_ok=True)

# (shot, t_abs)
QA = [
    ("s01", 1.0), ("s01", 3.5),
    ("s02", 6.5), ("s02", 8.5),
    ("s03", 10.0), ("s03", 11.3),
    ("s04", 13.2), ("s04", 14.5),
    ("s05", 16.5), ("s05", 19.2),
    ("s06", 21.2), ("s06", 23.8),
    ("s07", 24.70), ("s07", 25.80), ("s07", 28.50),
    ("s08", 30.20), ("s08", 32.50),
    ("s09", 34.50), ("s09", 37.00),
    ("s10", 39.00), ("s10", 40.00),
    ("s11", 41.20), ("s11", 42.60),
    ("s12", 43.90), ("s12", 44.50),
    ("s13", 45.00), ("s13", 46.20), ("s13", 48.30),
    ("s14", 50.50), ("s14", 53.20),
    ("s15", 56.50), ("s15", 58.30),
    ("s16", 60.30), ("s16", 62.30), ("s16", 63.50),
    ("s17", 65.00), ("s17", 66.40), ("s17", 67.60),
    ("s18", 68.60), ("s18", 70.40), ("s18", 71.80),
    ("s19", 73.50), ("s19", 75.50),
    ("s20", 77.20), ("s20", 78.80),
    ("s21", 80.30), ("s21", 82.10), ("s21", 84.80),
    ("s22", 86.10),
    ("s23", 87.50), ("s23", 89.50), ("s23", 91.20),
    ("s24", 92.45),
    ("s25", 93.60), ("s25", 95.80), ("s25", 97.60), ("s25", 99.50),
    ("s26", 100.60),
    ("s27", 101.90), ("s27", 102.90), ("s27", 103.80), ("s27", 105.00),
    ("s28", 107.30), ("s28", 109.90), ("s28", 112.50), ("s28", 113.80),
    ("s29", 114.90), ("s29", 116.20), ("s29", 117.80),
    ("s30", 119.00), ("s30", 120.30), ("s30", 122.40),
    ("s31", 123.80),
    ("s32", 125.40), ("s32", 127.50), ("s32", 129.60), ("s32", 130.90),
    ("s33", 131.80), ("s33", 132.50),
    ("s34", 133.40), ("s34", 134.60), ("s34", 135.80), ("s34", 136.90),
    ("s35", 137.65), ("s35", 138.20), ("s35", 138.75), ("s35", 139.60),
    ("s35", 140.60), ("s35", 141.80), ("s35", 142.60), ("s35", 143.00),
]


def job(a):
    shot, t = a
    t0 = time.time()
    try:
        import scene_v3 as S
        path = os.path.join(OUT, "qa_%s_%06.2f.png" % (shot, t))
        S.render_frame_png(path, t)
        return (shot, t, "ok", time.time() - t0, path)
    except Exception as e:
        import traceback
        return (shot, t, "FAIL " + repr(e) + "\n" + traceback.format_exc(), time.time() - t0, "")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        jobs = []
        for s in sys.argv[1:]:
            jobs.append(("qt", float(s)))
    else:
        jobs = QA
    # giữ nguyên thứ tự shot: map shot từ BOUNDS
    from multiprocessing import Pool
    with Pool(min(6, len(jobs))) as p:
        for r in p.imap(job, jobs):
            print("%s %.2f %s %.2fs" % (r[0], r[1], r[2] if r[2] == "ok" else r[2][:400], r[3]), flush=True)

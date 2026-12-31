# -*- coding: utf-8 -*-
"""engine_wide.py — render frame bản NGANG 1920x1080 theo timeline_wide_ep01 (cho GitHub Actions/local test).

Cách dùng:
  python3 engine_wide.py --outdir DIR --start 0 --end 300 [--workers 6]
"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for sub in ("03-nhan-vat", "04-props", "05-bo-canh"):
    p = os.path.join(ROOT, sub)
    if p not in sys.path:
        sys.path.insert(0, p)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

def job(args):
    i, outdir = args
    import scene_wide_ep01 as SW
    SW.render_frame_png(os.path.join(outdir, f"f_{i:06d}.png"), "__timeline__", i / 30.0)
    return i

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, required=True)
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    jobs = [(i, a.outdir) for i in range(a.start, a.end)
            if not os.path.exists(os.path.join(a.outdir, f"f_{i:06d}.png"))]
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for k, _ in enumerate(ex.map(job, jobs), 1):
            if k % 200 == 0:
                print(f"{k}/{len(jobs)}", flush=True)
    print(f"done {len(jobs)} frames {a.start}..{a.end} -> {a.outdir}")

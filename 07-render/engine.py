# -*- coding: utf-8 -*-
"""Engine render toàn bộ 1680 frame (56 giây x 30 fps) cho build_video.py.
Dùng multiprocessing (8 workers). Chạy: python3 engine.py [outdir] [count]
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for sub in ("03-nhan-vat", "04-props", "05-bo-canh"):
    p = os.path.join(ROOT, sub)
    if p not in sys.path:
        sys.path.insert(0, p)
sys.path.insert(0, HERE)

import multiprocessing
from concurrent.futures import ProcessPoolExecutor


def render_one(args):
    import scene_v3 as S
    i, outdir = args
    path = os.path.join(outdir, "f_%04d.png" % i)
    try:
        S.render_frame_png(path, i / 30.0)
        return path
    except Exception as e:
        print("FAIL", i, repr(e))
        return None


def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "07-render", "cache", "full_frames")
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 4191
    os.makedirs(outdir, exist_ok=True)
    ctx = multiprocessing.get_context('fork')
    with ProcessPoolExecutor(max_workers=8, mp_context=ctx) as ex:
        list(ex.map(render_one, [(i, outdir) for i in range(count)]))
    print("rendered", count, "frames into", outdir)

if __name__ == "__main__":
    main()

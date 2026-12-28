# -*- coding: utf-8 -*-
"""Render TIẾP các frame còn thiếu (bỏ qua frame đã tồn tại, KHÔNG xoá).
Chạy: python3 engine_resume.py [outdir] [count]
Mặc định outdir=cache/full_frames, count=timeline_v3.NFRAMES (hiện 4296 = 143.20s @ 30fps)."""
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


def valid_png(path):
    try:
        if os.path.getsize(path) < 200:
            return False
        with open(path, "rb") as fh:
            head = fh.read(8)
            fh.seek(-8, 2)
            tail = fh.read(8)
        return head == b"\x89PNG\r\n\x1a\n" and b"IEND" in tail
    except Exception:
        return False


def render_one(args):
    import scene_v3 as S
    i, outdir = args
    path = os.path.join(outdir, "f_%04d.png" % i)
    if valid_png(path):
        return path
    try:
        S.render_frame_png(path, i / 30.0)
        return path
    except Exception as e:
        print("FAIL", i, repr(e), flush=True)
        return None


def main():
    import timeline_v3 as TL
    outdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "cache", "full_frames")
    count = int(sys.argv[2]) if len(sys.argv) > 2 else int(TL.NFRAMES)
    os.makedirs(outdir, exist_ok=True)
    todo = []
    for i in range(count):
        p = os.path.join(outdir, "f_%04d.png" % i)
        if not valid_png(p):
            todo.append(i)
    print("TODO", len(todo), "frames (total", count, ")", flush=True)
    if todo:
        ctx = multiprocessing.get_context('fork')
        fails = 0
        with ProcessPoolExecutor(max_workers=8, mp_context=ctx) as ex:
            for k, r in enumerate(ex.map(render_one, [(i, outdir) for i in todo])):
                if r is None:
                    fails += 1
                if (k + 1) % 100 == 0:
                    print("done", k + 1, "/", len(todo), flush=True)
        print("resume rendered", len(todo), "frames, fails", fails, "into", outdir, flush=True)
    else:
        print("nothing to do", flush=True)


if __name__ == "__main__":
    main()

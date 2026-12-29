# -*- coding: utf-8 -*-
"""Engine render XỨ MỰC v3 (1080x1920 @ 30fps) — hỗ trợ render chia phần.

Cách dùng:
  python3 engine.py [outdir] [count]                  # tương thích cũ: frame 0..count-1
  python3 engine.py --outdir DIR --start 0 --end 100  # khoảng frame [start, end) (end exclusive)
  python3 engine.py --outdir DIR --shot stinger_eye   # theo shot: tên / s35 / số thứ tự 1..35
  python3 engine.py --shot s35 --dry-run              # in JSON kế hoạch, KHÔNG render
  python3 engine.py --outdir DIR --resume             # bỏ qua frame đã có & hợp lệ

Ghi chú:
  - Mặc định outdir = 07-render/cache/full_frames; mặc định end = timeline_v3.NFRAMES.
  - Frame i được render tại t = i / FPS (giây) qua scene_v3.render_frame_png.
  - Ghi qua file tạm rồi os.replace để không để lại PNG dở dang khi bị ngắt.
"""
import argparse
import json
import math
import multiprocessing
import os
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for sub in ("03-nhan-vat", "04-props", "05-bo-canh"):
    p = os.path.join(ROOT, sub)
    if p not in sys.path:
        sys.path.insert(0, p)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

DEFAULT_OUTDIR = os.path.join(HERE, "cache", "full_frames")


def _timeline(scene_name="scene_v3"):
    if scene_name.startswith("scene_ep"):
        tl_name = "timeline_" + scene_name[len("scene_"):]
        return __import__(tl_name)
    import timeline_v3 as TL
    return TL


def valid_png(path):
    """PNG tồn tại, đủ lớn, có chữ ký đầu + IEND ở cuối."""
    try:
        sz = os.path.getsize(path)
        if sz < 200:
            return False
        with open(path, "rb") as fh:
            head = fh.read(8)
            fh.seek(-12, 2)
            tail = fh.read(12)
        return head == b"\x89PNG\r\n\x1a\n" and b"IEND" in tail
    except Exception:
        return False


def resolve_shot(spec, scene_name="scene_v3"):
    """Trả về (index 0-based, canonical tên, start_frame, end_frame, t0, t1).

    Chấp nhận: tên shot ('stinger_eye'), dạng 's35'/'S35', hoặc số thứ tự 1..35.
    Khoảng frame suy ra từ BOUNDS: frame i thuộc shot khi t0 <= i/FPS < t1.
    """
    TL = _timeline(scene_name)
    names = list(TL.SHOT_NAMES)
    n = len(names)
    raw = str(spec).strip()
    key = raw.lower()
    idx = None
    if key in names:
        idx = names.index(key)
    elif len(key) > 1 and key[0] == "s" and key[1:].isdigit():
        k = int(key[1:])
        if 1 <= k <= n:
            idx = k - 1
    elif key.isdigit():
        k = int(key)
        if 1 <= k <= n:
            idx = k - 1
    if idx is None:
        raise SystemExit("Không nhận diện được shot %r. Chọn tên trong SHOT_NAMES, s01..s%02d, hoặc 1..%d." % (spec, n, n))
    fps = float(getattr(TL, "FPS", 30))
    t0 = float(TL.BOUNDS[idx])
    t1 = float(TL.BOUNDS[idx + 1])
    nframes = int(TL.NFRAMES)
    start = int(math.ceil(t0 * fps - 1e-9))
    end = int(math.ceil(t1 * fps - 1e-9))
    start = max(0, min(start, nframes))
    end = max(start, min(end, nframes))
    return idx, names[idx], start, end, t0, t1


def build_plan(args):
    scene_name = getattr(args, "scene", "scene_v3") or "scene_v3"
    TL = _timeline(scene_name)
    fps = float(getattr(TL, "FPS", 30))
    nframes = int(TL.NFRAMES)
    total = float(TL.TOTAL)

    outdir = args.outdir
    if outdir is None and args.outdir_pos:
        outdir = args.outdir_pos
    if args.outdir and args.outdir_pos:
        raise SystemExit("Không truyền đồng thời outdir dạng positional và --outdir.")
    outdir = os.path.abspath(outdir or DEFAULT_OUTDIR)

    pos_count = args.count
    if args.shot is not None and (args.start is not None or args.end is not None or pos_count is not None):
        raise SystemExit("--shot không dùng chung với --start/--end/count.")
    if pos_count is not None and (args.start is not None or args.end is not None):
        raise SystemExit("count dạng positional không dùng chung với --start/--end.")

    plan = {"outdir": outdir, "fps": fps, "total": total, "nframes": nframes,
            "workers": args.workers, "resume": bool(args.resume), "scene": scene_name}
    if args.shot is not None:
        idx, name, start, end, t0, t1 = resolve_shot(args.shot, scene_name)
        plan.update(shot_index=idx + 1, shot_name=name, shot_spec="s%02d" % (idx + 1),
                    t0=t0, t1=t1, start=start, end=end)
    elif pos_count is not None:
        if pos_count < 1:
            raise SystemExit("count phải >= 1.")
        plan.update(start=0, end=int(pos_count))
    else:
        start = 0 if args.start is None else int(args.start)
        end = nframes if args.end is None else int(args.end)
        plan.update(start=start, end=end)

    start, end = int(plan["start"]), int(plan["end"])
    if start < 0 or end < 0:
        raise SystemExit("start/end phải >= 0 (nhận start=%d, end=%d)." % (start, end))
    if end > nframes:
        raise SystemExit("end=%d vượt quá tổng số frame của phim (NFRAMES=%d)." % (end, nframes))
    if start >= end:
        raise SystemExit("Khoảng frame rỗng: start=%d, end=%d (cần start < end)." % (start, end))
    plan["count"] = end - start
    plan["label"] = ("shot S%02d %s" % (plan["shot_index"], plan["shot_name"])) if "shot_index" in plan \
        else ("frames %d..%d" % (start, end - 1))
    return plan


def render_one(args):
    """Render 1 frame an toàn (ghi file tạm rồi thay thế). Trả (frame, status, detail)."""
    i, outdir, fps, skip_valid, scene_name = args
    S = __import__(scene_name)
    path = os.path.join(outdir, "f_%04d.png" % i)
    if skip_valid and valid_png(path):
        return i, "skip", path
    tmp = os.path.join(outdir, ".f_%04d.tmp.png" % i)
    try:
        S.render_frame_png(tmp, i / fps)
        if not valid_png(tmp):
            raise RuntimeError("PNG tạo ra không hợp lệ")
        os.replace(tmp, path)
        return i, "ok", path
    except Exception as e:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass
        return i, "fail", "%r\n%s" % (e, traceback.format_exc())


def main(argv=None):
    ap = argparse.ArgumentParser(description="Render engine XỨ MỰC v3 (chia khoảng frame / theo shot).")
    ap.add_argument("outdir_pos", nargs="?", default=None, help="(tương thích cũ) thư mục output")
    ap.add_argument("count", nargs="?", type=int, default=None, help="(tương thích cũ) số frame từ 0")
    ap.add_argument("--outdir", default=None, help="thư mục output (mặc định 07-render/cache/full_frames)")
    ap.add_argument("--start", type=int, default=None, help="frame bắt đầu (0-based, inclusive)")
    ap.add_argument("--end", type=int, default=None, help="frame kết thúc (exclusive)")
    ap.add_argument("--shot", default=None, help="tên shot / sNN / số 1..35 (vd stinger_eye, s35, 35)")
    ap.add_argument("--resume", action="store_true", help="bỏ qua frame đã có & hợp lệ")
    ap.add_argument("--scene", default="scene_v3", help="module scene (scene_v3 | scene_ep02)")
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 4), help="số worker song song")
    ap.add_argument("--dry-run", action="store_true", help="chỉ in JSON kế hoạch rồi thoát")
    args = ap.parse_args(argv)
    if args.workers < 1:
        raise SystemExit("--workers phải >= 1.")
    plan = build_plan(args)
    if args.dry_run:
        print(json.dumps(plan, ensure_ascii=False))
        return 0

    outdir = plan["outdir"]
    os.makedirs(outdir, exist_ok=True)
    frames = list(range(plan["start"], plan["end"]))
    total_n = len(frames)
    print("[engine] %s | frames [%d, %d) = %d frame | %d workers | resume=%s | out=%s" % (
        plan["label"], plan["start"], plan["end"], total_n, plan["workers"], plan["resume"], outdir), flush=True)

    jobs = [(i, outdir, plan["fps"], plan["resume"], plan["scene"]) for i in frames]
    failures = []
    ok = skipped = 0
    t0 = time.time()
    if plan["workers"] == 1:
        results = (render_one(j) for j in jobs)
        pool = None
    else:
        ctx = multiprocessing.get_context("fork")
        pool = ProcessPoolExecutor(max_workers=plan["workers"], mp_context=ctx)
        results = pool.map(render_one, jobs, chunksize=1)
    try:
        for k, (i, status, detail) in enumerate(results, 1):
            if status == "ok":
                ok += 1
            elif status == "skip":
                skipped += 1
            else:
                failures.append((i, detail))
                print("[FAIL] frame %d: %s" % (i, detail.splitlines()[0]), flush=True)
            if k == total_n or k % max(1, total_n // 20) == 0:
                el = time.time() - t0
                rate = k / el if el > 0 else 0.0
                print("[engine] %d/%d (%.0f%%) ok=%d skip=%d fail=%d %.1f fps %.0fs" % (
                    k, total_n, 100.0 * k / total_n, ok, skipped, len(failures), rate, el), flush=True)
    finally:
        if pool is not None:
            pool.shutdown(wait=True)

    if failures:
        print("[engine] Retry tuần tự %d frame lỗi..." % len(failures), flush=True)
        still_failed = []
        for i, _ in failures:
            _, st, det = render_one((i, outdir, plan["fps"], False, plan["scene"]))
            if st == "ok":
                ok += 1
            else:
                still_failed.append((i, det))
                print("[FAIL-RETRY] frame %d: %s" % (i, det.splitlines()[0]), flush=True)
        failures = still_failed

    if failures:
        print("[engine] THẤT BẠI %d frame: %s" % (len(failures), [f[0] for f in failures[:20]]), flush=True)
        return 1
    print("[engine] XONG %d frame (%d render mới, %d bỏ qua) trong %.1fs -> %s" % (
        total_n, ok, skipped, time.time() - t0, outdir), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

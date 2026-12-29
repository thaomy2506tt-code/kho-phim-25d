# -*- coding: utf-8 -*-
"""preflight — Bộ kiểm tra tự động TRƯỚC KHI đẩy render lên GitHub Actions.

Chặn sớm toàn bộ lỗi từng làm sập CI:
  1. Cú pháp AST trên scene, props, timeline.
  2. Khóa màu inkcore.PAL không tồn tại (KeyError: 'wood'...).
  3. Lời gọi thuộc tính module không tồn tại (vd PR.sizzle, HUD.draw_day_card...).
  4. Tính toàn vẹn timeline (BOUNDS tăng dần, NFRAMES khớp TOTAL * FPS).
  5. Smoke-render 1 frame giữa mỗi shot (tùy chọn --smoke) vào /tmp (hoặc $TMPDIR).

Cách dùng:
  python3 07-render/preflight.py --scene scene_ep02 --timeline timeline_ep02
  python3 07-render/preflight.py --scene scene_v3 --timeline timeline_v3 --smoke
"""
import argparse, ast, importlib, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for sub in ("03-nhan-vat", "04-props", "05-bo-canh", "07-render"):
    p = os.path.join(ROOT, sub)
    if p not in sys.path:
        sys.path.insert(0, p)

import inkcore as K

VALID_PAL = set(K.PAL.keys())
PAL_FUNCS = {"col", "mix", "fill_shape", "brush", "outline", "shape", "hatch", "blob", "splatter", "glow"}


def check_ast_file(path):
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src, filename=path)
    return src, tree


def check_pal_calls(tree, path):
    errs = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and node.value.id == "PAL":
            if isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str):
                if node.slice.value not in VALID_PAL:
                    errs.append(f"{os.path.basename(path)}:{node.lineno}: Invalid PAL[{node.slice.value!r}]")
        if isinstance(node, ast.Call):
            fn = node.func.attr if isinstance(node.func, ast.Attribute) else (node.func.id if isinstance(node.func, ast.Name) else "")
            if fn in {"mix", "col"}:
                for arg in node.args[:2]:
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str) and arg.value not in VALID_PAL:
                        errs.append(f"{os.path.basename(path)}:{node.lineno}: Invalid PAL key {arg.value!r} in {fn}()")
    return errs


def check_module_attrs(tree, path):
    """Import mọi alias top-level `import X as Y` rồi kiểm tra toàn bộ `Y.attr`."""
    errs = []
    aliases = {}
    for node in tree.body:
        if isinstance(node, ast.Import):
            for a in node.names:
                name = a.asname or a.name.split(".")[0]
                try:
                    aliases[name] = importlib.import_module(a.name)
                except Exception:
                    pass
    seen = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            mod_name = node.value.id
            if mod_name in aliases:
                key = (mod_name, node.attr)
                if key in seen:
                    continue
                seen.add(key)
                if not hasattr(aliases[mod_name], node.attr):
                    # bỏ qua thuộc tính động runtime như V2.BITE_TIMES nếu chỉ gán
                    errs.append(f"{os.path.basename(path)}:{node.lineno}: module {aliases[mod_name].__name__!r} has no attribute {node.attr!r}")
    return errs


def check_timeline(tl_mod):
    errs = []
    fps = float(getattr(tl_mod, "FPS", 30))
    total = float(getattr(tl_mod, "TOTAL", 0))
    nframes = int(getattr(tl_mod, "NFRAMES", 0))
    bounds = list(getattr(tl_mod, "BOUNDS", []))
    names = list(getattr(tl_mod, "SHOT_NAMES", []))
    if total <= 0 or nframes <= 0:
        errs.append(f"timeline invalid TOTAL={total}, NFRAMES={nframes}")
    expected = int(round(total * fps))
    if abs(nframes - expected) > 1:
        errs.append(f"NFRAMES={nframes} deviates from round(TOTAL*FPS)={expected}")
    if len(bounds) != len(names) + 1:
        errs.append(f"len(BOUNDS)={len(bounds)} != len(SHOT_NAMES)+1={len(names)+1}")
    for i in range(len(bounds) - 1):
        if not (bounds[i] < bounds[i + 1]):
            errs.append(f"BOUNDS not strictly increasing at idx {i}: {bounds[i]} >= {bounds[i+1]}")
    if bounds and abs(bounds[-1] - total) > 0.05:
        errs.append(f"BOUNDS[-1]={bounds[-1]} != TOTAL={total}")
    return errs


def smoke_render(scene_mod, tl_mod):
    errs = []
    out = os.path.join(tempfile.gettempdir(), "xm_preflight_smoke.png")
    bounds = list(tl_mod.BOUNDS)
    names = list(tl_mod.SHOT_NAMES)
    for i, nm in enumerate(names):
        t = (bounds[i] + bounds[i + 1]) * 0.5
        try:
            scene_mod.render_frame_png(out, t)
        except Exception as e:
            errs.append(f"SMOKE FAIL shot {i+1:02d} ({nm}) @ t={t:.2f}s: {e!r}")
    if os.path.exists(out):
        os.remove(out)
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scene", default="scene_ep02")
    ap.add_argument("--timeline", default="timeline_ep02")
    ap.add_argument("--props", nargs="*", default=[])
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()

    errors = []
    files = [os.path.join(HERE, f"{args.scene}.py"), os.path.join(HERE, f"{args.timeline}.py")]
    for pf in args.props:
        cand = pf if os.path.isabs(pf) else os.path.join(ROOT, "04-props", pf)
        files.append(cand)

    for fp in files:
        if not os.path.exists(fp):
            errors.append(f"Missing file: {fp}")
            continue
        _, tree = check_ast_file(fp)
        errors.extend(check_pal_calls(tree, fp))
        errors.extend(check_module_attrs(tree, fp))
        print(f"[ast+pal+attrs] checked {os.path.basename(fp)}")

    tl_mod = importlib.import_module(args.timeline)
    errors.extend(check_timeline(tl_mod))
    print(f"[timeline] {args.timeline}: TOTAL={tl_mod.TOTAL}s, NFRAMES={tl_mod.NFRAMES}, shots={len(tl_mod.SHOT_NAMES)}")

    if args.smoke:
        sc_mod = importlib.import_module(args.scene)
        errors.extend(smoke_render(sc_mod, tl_mod))
        print(f"[smoke] rendered mid-frame of all {len(tl_mod.SHOT_NAMES)} shots")

    if errors:
        print(f"\nPREFLIGHT FAILED ({len(errors)} issues):")
        for e in errors:
            print("  -", e)
        return 1
    print("\nPREFLIGHT OK! Zero issues found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

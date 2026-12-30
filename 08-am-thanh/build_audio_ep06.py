# -*- coding: utf-8 -*-
"""Build narration cho Tập 02 (timeline_ep06.py) — offline-first (dùng tts_cache)."""
import os, sys, json, subprocess
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "07-render")):
    if p not in sys.path:
        sys.path.insert(0, p)
import timeline_ep06 as TL
sys.path.insert(0, os.path.join(ROOT, "08-am-thanh"))
import ttslib

OUT = os.path.join(ROOT, "08-am-thanh")
CLIPS = os.path.join(OUT, "clips_ep06")
os.makedirs(CLIPS, exist_ok=True)
FF = "ffmpeg"
SR = 48000
TOTAL = float(TL.TOTAL)

VOI_INDICES = {i for i, r in enumerate(TL.LINE_ROLES) if r == 'V'}

def role_params(text, is_voi):
    if is_voi:
        return dict(rate="+10%", pitch="+20Hz", volume="+15%")
    return dict(rate="+8%", pitch="-3Hz", volume="+5%")

def synth_robust(text, params, tries=3, sleep=0.7):
    primary = dict(params)
    variants = [primary]
    if primary.get("volume") != "+0%":
        variants.append({**primary, "volume": "+0%"})
    if primary.get("rate") != "+8%":
        variants.append({**primary, "rate": "+8%"})
    variants.append(dict(rate="+8%", pitch=primary.get("pitch", "+0Hz"), volume="+0%"))
    variants.append(dict())
    seen = set()
    last_err = None
    for v in variants:
        key = (v.get("rate"), v.get("pitch"), v.get("volume"))
        if key in seen:
            continue
        seen.add(key)
        try:
            p, d = ttslib.synthesize(text, tries=tries, sleep=sleep, **v)
            if v != primary:
                print("  [fallback TTS] %s -> %s" % (primary, v), flush=True)
            return p, d, v
        except Exception as e:
            last_err = e
            print("  [TTS fail] %s | %s" % (v, str(e)[:90]), flush=True)
    raise RuntimeError("TTS thất bại cho %r: %s" % (text, last_err))

def decode_audio(path):
    raw = subprocess.check_output(
        [FF, "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"])
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

def speech_span(x, win=0.02, rel=0.05, floor=0.004, pre=0.03, post=0.12):
    w = int(win * SR)
    n = len(x) // w
    if n == 0:
        return 0.0, len(x) / SR
    rms = np.sqrt(np.mean(x[:n * w].reshape(n, w) ** 2, axis=1) + 1e-12)
    th = max(floor, rel * float(rms.max()))
    idx = np.where(rms > th)[0]
    if len(idx) == 0:
        return 0.0, len(x) / SR
    st = max(0.0, idx[0] * win - pre)
    en = min(len(x) / SR, (idx[-1] + 1) * win + post)
    return st, en

def trim_compress(x, win=0.02, rel=0.05, floor=0.004, pre=0.03, post=0.12,
                  min_gap=0.24, keep_gap=0.12, merge_gap=0.07):
    w = int(win * SR)
    n = len(x) // w
    if n == 0:
        return x.astype(np.float64)
    rms = np.sqrt(np.mean(x[:n * w].reshape(n, w) ** 2, axis=1) + 1e-12)
    th = max(floor, rel * float(rms.max()))
    on = rms > th
    if not np.any(on):
        return x.astype(np.float64)
    idx = np.where(on)[0]
    start = max(0, int(max(0.0, idx[0] * win - pre) * SR))
    end = min(len(x), int(min(len(x) / SR, (idx[-1] + 1) * win + post) * SR))
    y = x[start:end].astype(np.float64)
    # compress long internal silence
    w2 = int(0.02 * SR)
    n2 = len(y) // w2
    if n2 < 3:
        return y
    rms2 = np.sqrt(np.mean(y[:n2*w2].reshape(n2, w2) ** 2, axis=1) + 1e-12)
    on2 = rms2 > max(0.0035, 0.04 * float(rms2.max()))
    out = []
    i = 0
    while i < n2:
        j = i
        while j < n2 and on2[j] == on2[i]:
            j += 1
        seg = y[i*w2:j*w2]
        if not on2[i]:
            gap = (j-i)*0.02
            if gap > min_gap:
                keep = int(keep_gap * SR)
                out.append(seg[:keep//2])
                out.append(seg[-(keep-keep//2):])
            else:
                out.append(seg)
        else:
            out.append(seg)
        i = j
    out.append(y[n2*w2:])
    return np.concatenate(out) if out else y

def encode_from_array(y, out_path, dur_limit=None):
    if dur_limit is not None:
        y = y[:int(dur_limit * SR)]
    data = np.ascontiguousarray(np.clip(y, -1, 1), dtype=np.float32).tobytes()
    subprocess.run([FF, "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                    "-i", "-", "-c:a", "libmp3lame", "-q:a", "2", out_path],
                   input=data, check=True)

def atempo_compress(y, factor):
    if factor <= 1.0005:
        return y
    data = np.ascontiguousarray(y, dtype=np.float32).tobytes()
    af = "atempo=%.6f" % factor
    p = subprocess.run([FF, "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                        "-i", "-", "-af", af, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                       input=data, capture_output=True)
    if p.returncode != 0 or len(p.stdout) == 0:
        return y
    return np.frombuffer(p.stdout, dtype=np.float32).astype(np.float64)

def fit_line(idx, text, t0, t1):
    window = t1 - t0
    is_voi = idx in VOI_INDICES
    primary = role_params(text, is_voi)
    p, d, used = synth_robust(text, primary)
    y = trim_compress(decode_audio(p))
    vdur = len(y) / SR
    orig_rate = used.get("rate", "")
    atempo = 1.0
    target = max(0.30, window - 0.06)
    if vdur > window - 0.02:
        atempo = min(1.8, vdur / target)
        y = atempo_compress(y, atempo)
        vdur = len(y) / SR
    cut = False
    if vdur > window:
        vdur = window
        cut = True
    out = os.path.join(CLIPS, "line_%02d.mp3" % (idx + 1))
    encode_from_array(y, out, vdur)
    return dict(idx=idx + 1, text=text, t0=t0, t1=t1, window=round(window, 3),
                dur=round(vdur, 3), mrate=used.get("rate", ""), mpitch=used.get("pitch", ""),
                mvol=used.get("volume", ""), orig_rate=orig_rate,
                is_voi=is_voi, atempo=round(atempo, 3),
                fallback=(used != primary), cut=cut, out=out)

def main():
    infos = []
    for idx, (t0, t1, text) in enumerate(TL.LINES):
        info = fit_line(idx, text, t0, t1)
        infos.append(info)
        flag = (" FALLBACK" if info["fallback"] else "") + (" CUT" if info["cut"] else "")
        print("line %02d t=[%.2f,%.2f] win=%.2f speech=%.3fs %-5s%s | %s" %
              (info["idx"], t0, t1, info["window"], info["dur"], info["mrate"], flag, text),
              flush=True)
    clips = [(info["out"], info["t0"], "line%02d" % info["idx"], 1.0) for info in infos]
    clips.sort(key=lambda c: c[1])

    n = len(clips)
    parts = []
    for i, (p, st, _, gain) in enumerate(clips):
        g = "" if gain == 1.0 else "volume=%.2f," % gain
        parts.append("[%d:a]aresample=48000,%sadelay=delays=%d:all=1[v%d]" %
                     (i, g, int(round(st * 1000)), i))
    mix_in = "".join("[v%d]" % i for i in range(n))
    fc = ";".join(parts) + ";" + mix_in + \
        "amix=inputs=%d:duration=longest:dropout_transition=0:normalize=0[mix];" % n + \
        "[mix]alimiter=limit=0.97:level=false,apad=whole_dur=%.1f,atrim=0:%.1f[out]" % (TOTAL, TOTAL)
    cmd = [FF, "-y", "-v", "error"]
    for p, _, _, _ in clips:
        cmd += ["-i", p]
    out_mp3 = os.path.join(OUT, "ep06_narration.mp3")
    cmd += ["-filter_complex", fc, "-map", "[out]",
            "-c:a", "libmp3lame", "-q:a", "2", out_mp3]
    subprocess.run(cmd, check=True)
    dur = ttslib._dur(out_mp3)
    print("saved %s (%.3fs, %d clips)" % (out_mp3, dur or -1, n), flush=True)

    with open(os.path.join(OUT, "ep06_narration_timing.json"), "w", encoding="utf-8") as f:
        json.dump({"total": TOTAL, "lines": infos}, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()

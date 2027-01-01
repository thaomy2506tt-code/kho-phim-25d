# -*- coding: utf-8 -*-
"""build_timeline_wide.py — sinh TTS + đo thật + khóa timeline_wide_ep01.py + narration.wav LIÊN TỤC.

Nguồn lời: 02-kich-ban/cho-duyet/tap-01-ngay1-5-ban-ngang.md (34 dòng, đánh số).
Nhịp: nghỉ giữa câu 0.22s, đuôi shot 0.40s, nghỉ chuyển shot 0.22s -> không ngắt nhịp dừng dài.
Chạy: python3 07-render/build_timeline_wide.py
"""
import hashlib, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "08-am-thanh"))
sys.path.insert(0, HERE)
import ttslib

SCRIPT = os.path.join(ROOT, "02-kich-ban", "cho-duyet", "tap-01-ngay1-5-ban-ngang.md")
SHOT_LINES = [  # (shot_name, [số dòng], day)
    ("w00_inkfall", [1, 2], 1),
    ("w01_td_gather", [3, 4, 5, 6, 7], 1),
    ("w01_side_craft", [8, 9, 10, 11, 12], 1),
    ("w02_td_chop", [13, 14, 15, 16], 2),
    ("w02_side_axe", [17, 18, 19, 20], 2),
    ("w03_side_science", [21, 22, 23, 24], 3),
    ("w04_td_pig", [25, 26, 27], 4),
    ("w04_side_firepit", [28, 29, 30], 4),
    ("w05_side_crock", [31, 32, 33, 34, 35, 36], 5),
]
LINE_GAP, SHOT_TAIL, SHOT_GAP = 0.12, 0.25, 0.12
# Thời lượng MỖI NGÀY theo đúng video DEWEY (mốc [hh:mm:ss] trong dst-kb/01, gồm cả đêm):
# Ngày1 78s (52+26) · Ngày2 49s (24+25) · Ngày3 77s (25+52) · Ngày4 100s (49+51) · Ngày5 50s.
# Thiếu thì cộng đuôi hình cuối ngày cho đủ (không cắt lời); dài hơn thì giữ nguyên (không cắt ngắn nội dung).
DAY_TARGETS = {1: 78.0, 2: 49.0, 3: 77.0, 4: 100.0, 5: 50.0}
ROLE_KW = {
    "N": dict(rate="+8%", pitch="-3Hz", volume="+5%"),
    "N!": dict(rate="+3%", pitch="-7Hz", volume="+8%"),    # dẫn chuyện rùng rợn: trầm + chậm
    "V": dict(rate="+10%", pitch="+20Hz", volume="+15%"),
    "V!": dict(rate="+15%", pitch="+28Hz", volume="+20%"),  # Vối hoảng loạn: nhanh + cao
}


def parse_lines(path):
    out = {}
    for ln in open(path, encoding="utf-8"):
        m = re.match(r"^(\d+)\.\s+(N|V)(!)?\s*:\s+(.*)$", ln.strip())
        if m:
            out[int(m.group(1))] = (m.group(2) + ("!" if m.group(3) else ""), m.group(4).strip())
    return out


def synth_line(text, role):
    """Sinh 1 dòng: câu dài >185 ký tự tự tách theo dấu câu rồi nối audio (tránh nghẽn timeout TTS)."""
    kw = ROLE_KW[role]
    if len(text) <= 185:
        return ttslib.synthesize(text, timeout=30, tries=10, **kw)
    import hashlib as _hl
    key = _hl.md5(f"{text}|{kw['rate']}|{kw['pitch']}|{kw['volume']}".encode()).hexdigest()[:12]
    cache_path = os.path.join(ttslib.CACHE, key + ".mp3")
    if os.path.exists(cache_path):
        return cache_path, dur_of(cache_path)
    chunks, cur = [], ""
    for p in re.split(r"(?<=[.!?;:…])\s+", text):
        if cur and len(cur) + 1 + len(p) > 170:
            chunks.append(cur); cur = p
        else:
            cur = (cur + " " + p).strip()
    if cur:
        chunks.append(cur)
    tmpdir = os.path.join(HERE, "_wide_audio_tmp", "split_" + key)
    os.makedirs(tmpdir, exist_ok=True)
    parts = []
    for i, ch in enumerate(chunks):
        pp, _ = ttslib.synthesize(ch, timeout=30, tries=10, **kw)
        w = os.path.join(tmpdir, f"c{i}.mp3")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", pp, "-c:a", "libmp3lame", "-b:a", "192k", w], check=True)
        parts.append(w)
    lst = os.path.join(tmpdir, "list.txt")
    open(lst, "w").write("\n".join(f"file '{p}'" for p in parts))
    merged = cache_path + ".tmp.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c:a", "libmp3lame", "-b:a", "192k", merged], check=True)
    os.replace(merged, cache_path)
    return cache_path, dur_of(cache_path)


def dur_of(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip())


def main():
    lines = parse_lines(SCRIPT)
    assert len(lines) == 36, len(lines)
    clips = {}   # n -> (path, dur, role, text)
    for n in sorted(lines):
        role, text = lines[n]
        path, _ = synth_line(text, role)
        clips[n] = (path, dur_of(path), role, text)
        print(f"line {n:02d} {role} {clips[n][1]:.2f}s", flush=True)
        import time as _t; _t.sleep(0.5)
    # khóa timeline (+ đệm đủ thời lượng ngày theo video gốc, không cắt lời)
    cursor = 0.0
    bounds, shot_names, shot_days, tl_lines = [0.0], [], [], []
    day_pads = []          # pad[(day-1)] giây đệm cuối ngày (để khớp wav)
    cur_day, day_start_bound = None, 0.0
    for (shot, nums, day) in SHOT_LINES:
        if cur_day is not None and day != cur_day:
            span = bounds[-1] - day_start_bound
            pad = max(0.0, DAY_TARGETS[cur_day] - span)
            day_pads.append(round(pad, 3))
            if pad > 0:
                bounds[-1] = round(bounds[-1] + pad, 3)
                cursor += pad
            print(f"DAY {cur_day}: span {span:.1f}s target {DAY_TARGETS[cur_day]}s pad {pad:.1f}s")
            day_start_bound = bounds[-1] + SHOT_GAP
        cur_day = day
        shot_names.append(shot); shot_days.append(day)
        for j, n in enumerate(nums):
            if j > 0:
                cursor += LINE_GAP
            _p, d, _r, text = clips[n]
            tl_lines.append((round(cursor, 3), round(cursor + d, 3), text))
            cursor += d
        cursor += SHOT_TAIL
        bounds.append(round(cursor, 3))
        cursor += SHOT_GAP
    span = bounds[-1] - day_start_bound
    pad = max(0.0, DAY_TARGETS[cur_day] - span)
    day_pads.append(round(pad, 3))
    print(f"DAY {cur_day}: span {span:.1f}s target {DAY_TARGETS[cur_day]}s pad {pad:.1f}s")
    total = round(bounds[-1] + pad, 3)
    bounds[-1] = total
    # narration.wav: đặt đúng clip tại t0 của từng dòng theo timeline -> khớp 100%, không lệch dồn khoảng lặng
    tmp = os.path.join(HERE, "_wide_audio_tmp")
    os.makedirs(tmp, exist_ok=True)
    inputs, filts = [], []
    for (a, b, _text), (n, (_p, _d, _r, _t)) in zip(tl_lines, sorted(clips.items())):
        wav = os.path.join(tmp, f"t_{n:02d}.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", _p, "-ac", "2", "-ar", "48000", wav], check=True)
        inputs += ["-i", wav]
        filts.append(f"[{len(inputs)//2 - 1}:a]adelay={int(round(a*1000))}|{int(round(a*1000))}[d{n}]")
    amix_in = "".join(f"[d{n}]" for n in sorted(clips))
    filts.append(f"{amix_in}amix=inputs={len(clips)}:normalize=0:duration=longest,apad,atrim=0:{total:.3f}[out]")
    out_wav = os.path.join(ROOT, "08-am-thanh", "wide_ep01_narration.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filts),
                    "-map", "[out]", "-c:a", "pcm_s16le", out_wav], check=True)
    print("narration:", out_wav, round(dur_of(out_wav), 2), "s (timeline total", total, ")")
    out_mp3 = os.path.join(ROOT, "08-am-thanh", "wide_ep01_narration.mp3")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", out_wav, "-c:a", "libmp3lame",
                    "-b:a", "192k", out_mp3], check=True)
    print("narration mp3:", out_mp3, round(dur_of(out_mp3), 2), "s")
    # xuất timeline module
    def fmt_lines():
        rows = []
        for (a, b, text) in tl_lines:
            rows.append(f"    ({a:.3f}, {b:.3f}, {text!r}),")
        return "\n".join(rows)
    src = f'''# -*- coding: utf-8 -*-
"""timeline_wide_ep01.py — SINH TỰ ĐỘNG bởi build_timeline_wide.py. KHÔNG sửa tay.
Nguồn: 02-kich-ban/cho-duyet/tap-01-ngay1-5-ban-ngang.md + TTS đo thật (ffprobe).
Nhịp liền mạch: nghỉ câu {LINE_GAP}s, đuôi shot {SHOT_TAIL}s, chuyển shot {SHOT_GAP}s.
"""
TOTAL = {total:.3f}
FPS = 30
NFRAMES = int(round(TOTAL * FPS))
SHOT_NAMES = {shot_names!r}
SHOT_DAYS = {shot_days!r}
BOUNDS = {bounds!r}
LINES = [
{fmt_lines()}
]
'''
    open(os.path.join(HERE, "timeline_wide_ep01.py"), "w", encoding="utf-8").write(src)
    print("timeline written:", len(tl_lines), "lines,", len(bounds) - 1, "shots, TOTAL", total)


if __name__ == "__main__":
    main()

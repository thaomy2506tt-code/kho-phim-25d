# -*- coding: utf-8 -*-
"""build_narration_en.py — GIỌNG ĐỌC TIẾNG ANH (chính) + timeline chung để đốt phụ đề VI trong khung.

- 34 dòng lấy từ 08-am-thanh/xu-muc-tap01-ngang-ngay1-5.en.srt (bản dịch ma mị).
- Nhãn cảm xúc lấy theo dòng tương ứng của kịch bản Việt (N, N!, V, V!).
- Giọng: N/N! = en-US-ChristopherNeural (kể chuyện trầm), V/V! = en-US-AvaNeural (Vối trẻ, hoảng loạn).
- Timeline mới khóa theo thời lượng giọng ANH thật + mốc thời lượng từng ngày DEWEY;
  LINES viết bằng TIẾNG VIỆT để đốt phụ đề VI trong khung, khớp nhịp tiếng Anh.
Chạy: python3 07-render/build_narration_en.py
"""
import os, re, subprocess, sys, hashlib, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "08-am-thanh"))
import ttslib
from build_timeline_wide import SHOT_LINES, LINE_GAP, SHOT_TAIL, SHOT_GAP, DAY_TARGETS, dur_of

VI_SCRIPT = os.path.join(ROOT, "02-kich-ban", "cho-duyet", "tap-01-ngay1-5-ban-ngang.md")
EN_SRT = os.path.join(ROOT, "08-am-thanh", "xu-muc-tap01-ngang-ngay1-5.en.srt")

VOICES = {
    "N":  ("en-US-ChristopherNeural", "-2%", "-4Hz", "+5%"),
    "N!": ("en-US-ChristopherNeural", "-7%", "-9Hz", "+10%"),
    "V":  ("en-US-AvaNeural",         "+4%", "+8Hz", "+10%"),
    "V!": ("en-US-AvaNeural",         "+12%", "+18Hz", "+18%"),
}
CACHE = os.path.join(ROOT, "08-am-thanh", "tts_cache_en")
os.makedirs(CACHE, exist_ok=True)


def roles():
    out = {}
    for ln in open(VI_SCRIPT, encoding="utf-8"):
        m = re.match(r"^(\d+)\.\s+([NV])(!)?\s*:\s+(.*)$", ln.strip())
        if m:
            out[int(m.group(1))] = m.group(2) + ("!" if m.group(3) else "")
    return out


def srt_entries(path):
    raw = open(path, encoding="utf-8").read().strip().split("\n\n")
    out = []
    for blk in raw:
        ls = [x.strip() for x in blk.splitlines() if x.strip()]
        if len(ls) >= 3 and ls[0].isdigit():
            out.append(int(ls[0]))
    txt = {}
    for blk in raw:
        ls = [x.strip() for x in blk.splitlines() if x.strip()]
        if len(ls) >= 3 and ls[0].isdigit():
            txt[int(ls[0])] = " ".join(ls[2:])
    assert len(txt) == 34, len(txt)
    return txt


def vi_lines():
    out = {}
    for ln in open(VI_SCRIPT, encoding="utf-8"):
        m = re.match(r"^(\d+)\.\s+([NV])(!)?\s*:\s+(.*)$", ln.strip())
        if m:
            out[int(m.group(1))] = m.group(4).strip()
    return out


def synth_en(text, role):
    voice, rate, pitch, vol = VOICES[role]
    key = hashlib.md5(f"en|{voice}|{text}|{rate}|{pitch}|{vol}".encode()).hexdigest()[:12]
    path = os.path.join(CACHE, key + ".mp3")
    if os.path.exists(path):
        return path, dur_of(path)
    chunks = []
    if len(text) > 185:
        cur = ""
        for p in re.split(r"(?<=[.!?;:])\s+", text):
            if cur and len(cur) + 1 + len(p) > 165:
                chunks.append(cur); cur = p
            else:
                cur = (cur + " " + p).strip()
        if cur:
            chunks.append(cur)
    else:
        chunks = [text]
    import asyncio, edge_tts
    parts = []
    tmpdir = os.path.join(HERE, "_wide_audio_tmp", "en_" + key)
    os.makedirs(tmpdir, exist_ok=True)
    for i, ch in enumerate(chunks):
        w = os.path.join(tmpdir, f"c{i}.mp3")
        for attempt in range(10):
            try:
                c = edge_tts.Communicate(ch, voice, rate=rate, pitch=pitch, volume=vol,
                                         connect_timeout=6, receive_timeout=18, max_retries=0)
                data = []
                async def collect():
                    async def stream():
                        async for ev in c.stream():
                            if ev["type"] == "audio":
                                data.append(ev["data"])
                    await asyncio.wait_for(stream(), timeout=35)
                asyncio.run(collect())
                open(w, "wb").write(b"".join(data))
                if dur_of(w):
                    break
            except Exception:
                time.sleep(1.5)
        else:
            raise RuntimeError(f"EN TTS failed line: {ch[:80]}")
        parts.append(w)
    if len(parts) == 1:
        import shutil; shutil.copy(parts[0], path)
    else:
        lst = os.path.join(tmpdir, "list.txt")
        open(lst, "w").write("\n".join(f"file '{p}'" for p in parts))
        merged = path + ".tmp.mp3"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                        "-i", lst, "-c:a", "libmp3lame", "-b:a", "192k", merged], check=True)
        os.replace(merged, path)
    return path, dur_of(path)


def main():
    roles_d, en_d, vi_d = roles(), srt_entries(EN_SRT), vi_lines()
    clips = {}
    for n in range(1, 35):
        p, d = synth_en(en_d[n], roles_d[n])
        clips[n] = (p, d)
        print(f"EN {n:02d} {roles_d[n]:2s} {d:.2f}s", flush=True)
    cursor, bounds, shot_names, shot_days, tl_vi, tl_en = 0.0, [0.0], [], [], [], []
    day_pads, cur_day, day_start = [], None, 0.0
    for (shot, nums, day) in SHOT_LINES:
        if cur_day is not None and day != cur_day:
            span = bounds[-1] - day_start
            pad = max(0.0, DAY_TARGETS[cur_day] - span)
            day_pads.append(round(pad, 3))
            if pad > 0:
                bounds[-1] = round(bounds[-1] + pad, 3); cursor += pad
            print(f"DAY {cur_day}: {span:.1f}s / {DAY_TARGETS[cur_day]:.1f}s pad {pad:.1f}s")
            day_start = bounds[-1] + SHOT_GAP
        cur_day = day
        shot_names.append(shot); shot_days.append(day)
        for j, n in enumerate(nums):
            if j > 0:
                cursor += LINE_GAP
            d = clips[n][1]
            tl_vi.append((round(cursor, 3), round(cursor + d, 3), vi_d[n]))
            tl_en.append((round(cursor, 3), round(cursor + d, 3), en_d[n]))
            cursor += d
        cursor += SHOT_TAIL
        bounds.append(round(cursor, 3))
        cursor += SHOT_GAP
    span = bounds[-1] - day_start
    pad = max(0.0, DAY_TARGETS[cur_day] - span)
    day_pads.append(round(pad, 3))
    print(f"DAY {cur_day}: {span:.1f}s / {DAY_TARGETS[cur_day]:.1f}s pad {pad:.1f}s")
    total = round(bounds[-1] + pad, 3)
    bounds[-1] = total
    # nối audio theo đúng t0
    tmp = os.path.join(HERE, "_wide_audio_tmp", "en_build")
    os.makedirs(tmp, exist_ok=True)
    inputs, filts = [], []
    for (a, _b, _t), n in zip(tl_vi, sorted(clips)):
        wav = os.path.join(tmp, f"e_{n:02d}.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", clips[n][0], "-ac", "2", "-ar", "48000", wav], check=True)
        inputs += ["-i", wav]
        filts.append(f"[{len(inputs)//2 - 1}:a]adelay={int(round(a*1000))}|{int(round(a*1000))}[d{n}]")
    filts.append("".join(f"[d{n}]" for n in sorted(clips)) +
                 f"amix=inputs={len(clips)}:normalize=0:duration=longest,apad,atrim=0:{total:.3f}[out]")
    out_wav = os.path.join(ROOT, "08-am-thanh", "wide_ep01_narration_en.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filts),
                    "-map", "[out]", "-c:a", "pcm_s16le", out_wav], check=True)
    out_mp3 = os.path.join(ROOT, "08-am-thanh", "wide_ep01_narration_en.mp3")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", out_wav, "-c:a", "libmp3lame", "-b:a", "192k", out_mp3], check=True)
    # timeline: LINES = tiếng Việt (đốt sub trong khung), EN_LINES = tiếng Anh, audio = en
    def rows(lst):
        return "\n".join(f"    ({a:.3f}, {b:.3f}, {t!r})," for a, b, t in lst)
    src = f'''# -*- coding: utf-8 -*-
"""timeline_wide_ep01.py — SINH TỰ ĐỘNG bởi build_narration_en.py. KHÔNG sửa tay.
Giọng đọc CHÍNH: TIẾNG ANH (ChristopherNeural / AvaNeural); phụ đề đốt trong khung: TIẾNG VIỆT.
Thời lượng mỗi ngày khớp DEWEY; nghỉ câu {LINE_GAP}s, đuôi shot {SHOT_TAIL}s.
"""
TOTAL = {total:.3f}
FPS = 30
NFRAMES = int(round(TOTAL * FPS))
SHOT_NAMES = {shot_names!r}
SHOT_DAYS = {shot_days!r}
BOUNDS = {bounds!r}
LINES = [
{rows(tl_vi)}
]
EN_LINES = [
{rows(tl_en)}
]
'''
    open(os.path.join(HERE, "timeline_wide_ep01.py"), "w", encoding="utf-8").write(src)
    # cập nhật SRT: VI (đốt/sub) + EN theo timeline mới
    def tc(s):
        h = int(s // 3600); m = int((s % 3600) // 60); sec = s % 60
        return f"{h:02d}:{m:02d}:{int(sec):02d},{int(round((sec-int(sec))*1000)):03d}"
    for suffix, lst in (("vi", tl_vi), ("en", tl_en)):
        p = os.path.join(ROOT, "08-am-thanh", f"xu-muc-tap01-ngang-ngay1-5.{suffix}.srt")
        open(p, "w", encoding="utf-8").write("\n".join(
            f"{i}\n{tc(a)} --> {tc(b)}\n{t}\n" for i, (a, b, t) in enumerate(lst, 1)))
    print("EN narration:", out_mp3, round(dur_of(out_mp3), 2), "s | TOTAL", total, "| 34 lines")


if __name__ == "__main__":
    main()

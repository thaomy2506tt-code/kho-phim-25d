# -*- coding: utf-8 -*-
"""build_pace_v2.py — NHỊP NHANH HƠN + THÊM ĐOẠN MỰC KÉO VỐI RƠI XUỐNG.

- Chèn shot `w00_inkfall` (2 câu mới: hộp mực đổ → mực quấn chân → rơi từ vũng mực xuống cỏ).
- Tăng tốc toàn bộ giọng Anh hiện có 1.14× (atempo, không mất chất giọng) + rút khoảng lặng câu
  0.22→0.12s, đuôi shot 0.40→0.25s, chuyển shot 0.22→0.12s.
- Giữ tối thiểu mốc thời lượng từng ngày DEWEY (không cắt ngắn nội dung).
- Xuất lại timeline_wide_ep01.py, wide_ep01_narration_en.wav/mp3, VI/EN SRT, và cập nhật kịch bản .md.
"""
import os, re, subprocess, sys, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "08-am-thanh"))
import timeline_wide_ep01 as OLD
import build_narration_en as BNE
from build_timeline_wide import DAY_TARGETS, dur_of

TEMPO = 1.14
LINE_GAP, SHOT_TAIL, SHOT_GAP = 0.12, 0.25, 0.12
NEW_VI = [
    "Một buổi chiều yên tĩnh đến rùng rợn: Vối lỡ làm đổ hộp mực — và thứ mực đen ấy trườn dậy như có linh hồn, quấn chặt lấy cổ chân cậu.",
    "Ơ... mực kéo mình xuống kìa! Buông ra...!",
]
NEW_EN = [
    "On a strangely silent afternoon, Voi knocks over an inkpot — and the black ink crawls to life like a spirit, coiling tight around his ankle.",
    "Hey... the ink's pulling me down! Let go...!",
]
NEW_ROLES = ["N!", "V!"]
SHOT_LINES = BNE.SHOT_LINES


def main():
    old_wav = os.path.join(ROOT, "08-am-thanh", "wide_ep01_narration_en.wav")
    tmp = os.path.join(HERE, "_wide_audio_tmp", "pace2")
    os.makedirs(tmp, exist_ok=True)
    clips = {}   # n (mới 3..36) -> wav path, dur
    # 1) cắt và tăng tốc 34 clip cũ theo mốc timeline cũ
    old_vi, old_en = list(OLD.LINES), list(OLD.EN_LINES)
    assert len(old_vi) == 34 and len(old_en) == 34
    for i, ((a, b, _), (a2, b2, _)) in enumerate(zip(old_vi, old_en)):
        assert abs(a - a2) < 0.002
        src = os.path.join(tmp, f"raw_{i+1:02d}.wav")
        dst = os.path.join(tmp, f"spd_{i+3:02d}.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b-a:.3f}",
                        "-i", old_wav, "-ac", "2", "-ar", "48000", "-af", f"atempo={TEMPO}", src], check=True)
        # cắt sát đầu/cuối để bỏ khoảng lặng dư (TTS có ~0.1s im lặng 2 đầu)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af",
                        "silenceremove=start_periods=1:start_silence=0.02:start_threshold=-45dB,"
                        "areverse,silenceremove=start_periods=1:start_silence=0.02:start_threshold=-45dB,areverse",
                        "-ac", "2", "-ar", "48000", dst], check=True)
        clips[i + 3] = (dst, dur_of(dst))
        print(f"spd {i+3:02d} {clips[i+3][1]:.2f}s", flush=True)
    # 2) 2 câu mở mới
    for j, (txt, role) in enumerate(zip(NEW_EN, NEW_ROLES), 1):
        p, _ = BNE.synth_en(txt, role)
        dst = os.path.join(tmp, f"spd_{j:02d}.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p, "-af", f"atempo={TEMPO}",
                        "-ac", "2", "-ar", "48000", dst], check=True)
        clips[j] = (dst, dur_of(dst))
        print(f"new {j:02d} {role} {clips[j][1]:.2f}s", flush=True)
    # 3) timeline mới, giữ mốc tối thiểu mỗi ngày DEWEY
    cursor, bounds, shot_names, shot_days, tl_vi, tl_en = 0.0, [0.0], [], [], [], []
    day_pads, cur_day, day_start = [], None, 0.0
    vi_new = NEW_VI + [x[2] for x in old_vi]
    en_new = NEW_EN + [x[2] for x in old_en]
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
            tl_vi.append((round(cursor, 3), round(cursor + d, 3), vi_new[n - 1]))
            tl_en.append((round(cursor, 3), round(cursor + d, 3), en_new[n - 1]))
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
    # 4) ghép audio theo t0
    inputs, filts = [], []
    for (a, _b, _t), n in zip(tl_vi, sorted(clips)):
        inputs += ["-i", clips[n][0]]
        filts.append(f"[{len(inputs)//2 - 1}:a]adelay={int(round(a*1000))}|{int(round(a*1000))}[d{n}]")
    filts.append("".join(f"[d{n}]" for n in sorted(clips)) +
                 f"amix=inputs={len(clips)}:normalize=0:duration=longest,apad,atrim=0:{total:.3f}[out]")
    out_wav = os.path.join(ROOT, "08-am-thanh", "wide_ep01_narration_en.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filts),
                    "-map", "[out]", "-c:a", "pcm_s16le", out_wav], check=True)
    out_mp3 = os.path.join(ROOT, "08-am-thanh", "wide_ep01_narration_en.mp3")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", out_wav, "-c:a", "libmp3lame", "-b:a", "192k", out_mp3], check=True)
    def rows(lst):
        return "\n".join(f"    ({a:.3f}, {b:.3f}, {t!r})," for a, b, t in lst)
    src = f'''# -*- coding: utf-8 -*-
"""timeline_wide_ep01.py — SINH TỰ ĐỘNG bởi build_pace_v2.py. KHÔNG sửa tay.
Giọng Anh nhịp nhanh (1.14×) + đoạn mở hộp mực rơi xuống; phụ đề Việt đốt trong khung.
Mốc mỗi ngày >= DEWEY; nghỉ câu {LINE_GAP}s, đuôi shot {SHOT_TAIL}s.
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
    def tc(s):
        h = int(s // 3600); m = int((s % 3600) // 60); sec = s % 60
        return f"{h:02d}:{m:02d}:{int(sec):02d},{int(round((sec-int(sec))*1000)):03d}"
    for suffix, lst in (("vi", tl_vi), ("en", tl_en)):
        p = os.path.join(ROOT, "08-am-thanh", f"xu-muc-tap01-ngang-ngay1-5.{suffix}.srt")
        open(p, "w", encoding="utf-8").write("\n".join(
            f"{i}\n{tc(a)} --> {tc(b)}\n{t}\n" for i, (a, b, t) in enumerate(lst, 1)))
    # cập nhật kịch bản .md (đánh số lại 1..36, nhãn cảm xúc)
    md = os.path.join(ROOT, "02-kich-ban", "cho-duyet", "tap-01-ngay1-5-ban-ngang.md")
    lines = open(md, encoding="utf-8").read().splitlines()
    txt = "\n".join(lines)
    txt = re.sub(r"(?m)^(\d+)\.\s+([NV])(!)?\s*:", lambda m: f"{int(m.group(1))+2}. {m.group(2)}{m.group(3) or ''}:", txt)
    txt = txt.replace("## Lời thoại/thuyết minh (đọc liền, không ngắt)",
                      "## Lời thoại/thuyết minh (đọc liền, không ngắt)\n\n### S00 — Mở đầu: rơi từ vũng mực\n1. N!: " + NEW_VI[0] +
                      "\n2. V!: " + NEW_VI[1] + "\n")
    open(md, "w", encoding="utf-8").write(txt + "\n")
    print("PACE2 OK:", out_mp3, round(dur_of(out_mp3), 2), "s |", len(tl_vi), "lines | TOTAL", total)


if __name__ == "__main__":
    main()

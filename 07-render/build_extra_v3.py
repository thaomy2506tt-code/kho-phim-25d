# -*- coding: utf-8 -*-
"""build_extra_v3.py — BỔ SUNG THUYẾT MINH LIÊN TỤC cho Ngày 3 và Ngày 4 (v2 bị hụt 40s im lặng mỗi ngày).

- Giữ nguyên toàn bộ 36 câu v2 (cắt lại từ chính track wide_ep01_narration_en.wav, đã 1.14×).
- Thêm 10 câu tiếng Anh mới (TTS Christopher/Ava) + 10 câu phụ đề Việt, khớp hành động trên hình.
- Đánh số lại 1..46; giữ mốc ngày DEWEY tối thiểu, không còn khoảng im lặng dài.
- Xuất timeline_wide_ep01.py, wide_ep01_narration_en.wav/mp3, VI/EN SRT, kịch bản .md.
"""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "08-am-thanh"))
sys.path.insert(0, os.path.join(HERE, "_wide_audio_tmp", "backup_v2"))
import timeline_wide_ep01_v2 as OLD
import build_narration_en as BNE
from build_timeline_wide import DAY_TARGETS, dur_of

TEMPO = 1.14
LINE_GAP, SHOT_TAIL, SHOT_GAP = 0.12, 0.25, 0.12
TMP = os.path.join(HERE, "_wide_audio_tmp", "v3")
os.makedirs(TMP, exist_ok=True)

# (new_no, role, VI, EN) — 10 câu mới
NEW = [
    (25, "N",
     "Bánh răng vàng khẽ nghiến vào nhau, khung gỗ rung lên bần bật rồi cả cỗ máy cất tiếng ù ù — nghe như có kẻ vừa thở phào trong lồng ngực sắt, hắt vầng sáng lạnh xuống bãi cỏ.",
     "The golden gears grind against each other, the wooden frame shudders, and then the whole machine begins to hum — like something exhaling inside a cage of iron, spilling pale cold light down onto the grass."),
    (26, "N!",
     "Một vầng sáng lạnh lóe quanh máy, vòng sáng lan khắp bãi cỏ, bốn phía im bặt — đến tiếng gió cũng như nín thở trước thứ vừa thức giấc.",
     "A cold light pulses around the machine, the glowing ring spreads over the grass, and the whole field falls dead silent — even the wind seems to hold its breath before the thing that just woke up."),
    (27, "V",
     "Có máy rồi... mà sao tự nhiên lạnh sống lưng vậy nè? Cứ như có ai đứng ngay sau lưng mình, đang thở sát vào gáy ấy...",
     "We have the machine... so why do I feel so cold? It's like someone is standing right behind me, breathing down my neck..."),
    (28, "N!",
     "Mặt trời đã tắt sau rặng thông, sương mực dâng lên từ mặt đất, từng sợi đen bò quấn lấy cổ chân Vối, lạnh như những ngón tay đang khép dần.",
     "The sun has dropped behind the pines, the ink-mist starts rising from the ground, and thin black threads coil around Voi's ankles, cold as fingers closing on his skin."),
    (29, "V!",
     "Trời tối rồi! Mình phải đi tìm than củi ngay lập tức... không là bọn chúng tới lấy mạng mất! Nhanh lên, nhanh lên nào!",
     "It's getting dark! I have to find charcoal right now... or they'll come for my life! Come on, move, move, run!"),
    (34, "N",
     "Vòng đá cuối cùng đặt xuống, củi khô kêu lách tách một hồi rồi ngọn lửa bùng lên, hắt cái ấm đỏ rực khắp bãi cỏ, nóng đến mức như máu đang chảy lại trong người Vối.",
     "The last stone drops into place, the dry wood crackles for a moment, and then the flame leaps up, throwing a red warmth across the whole dark field, hot enough to feel like blood returning to his veins."),
    (35, "N!",
     "Từ trong rừng, hàng chục con mắt đen lần lượt mở ra, lặng lẽ dõi theo đốm lửa duy nhất giữa trời đêm — nhưng không con nào dám bước qua vạch sáng.",
     "Deep in the forest, dozens of dark eyes open one by one, silently watching the only flame in the night — yet not one of them dares to step across the line of light."),
    (36, "V",
     "Bọn chúng... chỉ dám đứng ngoài thôi nhỉ? Có lửa là mình an toàn rồi... đúng không? Không đứa nào chạm được vào mình khi lửa còn cháy... đúng không?",
     "They... they won't dare step in, right? With a fire we're safe... right? Nothing can touch me while this fire is still burning... right?"),
    (38, "N",
     "Vối vơ vội mấy quả mọng còn sót, nhai sống ngấu nghiến, vị chua lẫn mùi bùn đất tan trên đầu lưỡi — chỉ càng làm cái bụng rỗng đau thêm, cồn cào từng cơn như có ai bóp chặt lấy dạ dày.",
     "Voi grabs the last few berries and chews them raw, a sour tang of mud spreading across his tongue — it only makes the hollow ache in his belly worse, gnawing deeper with every bite."),
    (39, "V!",
     "Chỉ ăn thế này thôi à?! Đói muốn chết luôn rồi! Ăn vài quả mọng chua thế này thì chịu sao nổi hết đêm nay đây?!",
     "Only this?! I'm starving to death! How am I supposed to last the whole night on a handful of sour berries?!"),
]

# mapping câu cũ v2 (1..36) -> số mới
def old_map():
    m = {}
    for i in range(1, 25):
        m[i] = i
    for i in range(25, 28):     # td pig
        m[i] = i + 5            # 30..32
    m[28] = 33
    m[29] = 37
    m[30] = 40
    for i in range(31, 37):     # crock
        m[i] = i + 10           # 41..46
    return m

SHOT_LINES_NEW = [
    ("w00_inkfall", [1, 2], 1),
    ("w01_td_gather", [3, 4, 5, 6, 7], 1),
    ("w01_side_craft", [8, 9, 10, 11, 12], 1),
    ("w02_td_chop", [13, 14, 15, 16], 2),
    ("w02_side_axe", [17, 18, 19, 20], 2),
    ("w03_side_science", [21, 22, 23, 24, 25, 26, 27, 28, 29], 3),
    ("w04_td_pig", [30, 31, 32], 4),
    ("w04_side_firepit", [33, 34, 35, 36, 37, 38, 39, 40], 4),
    ("w05_side_crock", [41, 42, 43, 44, 45, 46], 5),
]
SHOT_SECTIONS = [
    ("S00", "Mở đầu: rơi từ vũng mực", 1, 2),
    ("S01", "Ngày 1: rơi xuống Xứ Mực", 3, 7),
    ("S02", "Ngày 1: đêm đầu tiên", 8, 12),
    ("S03", "Ngày 2: miếng ăn đầu tiên", 13, 16),
    ("S04", "Ngày 2: rìu gãy, ba lô đầu tiên", 17, 20),
    ("S05", "Ngày 3: chiếc máy đầu tiên của căn cứ", 21, 29),
    ("S06", "Ngày 4: làng Heo & than củi", 30, 32),
    ("S07", "Ngày 4: lửa trại đá đầu tiên", 33, 40),
    ("S08", "Ngày 5: nồi cơm đầu tiên & tiếng hú đêm", 41, 46),
]
# nhãn cảm xúc các câu cũ (theo vản v2: 1..36)
OLD_ROLES = ["N!", "V!",
             "N", "N", "V!", "N!", "N",
             "N!", "V!", "N!", "N!", "V!",
             "N", "N", "N!", "V!",
             "N", "N!", "N", "V",
             "N", "N", "N!", "V!",
             "N", "N!", "N",
             "N", "N!", "N",
             "N", "N", "N!", "V!", "N!", "N!"]


def main():
    old_wav = os.path.join(HERE, "_wide_audio_tmp", "backup_v2", "wide_ep01_narration_en_v2.wav")
    om = old_map()
    new_roles = {n: r for n, r, _v, _e in NEW}
    vi_d, en_d, role_d = {}, {}, {}
    for old_i, new_i in om.items():
        a, b, vi = OLD.LINES[old_i - 1]
        _a2, _b2, en = OLD.EN_LINES[old_i - 1]
        vi_d[new_i] = vi
        en_d[new_i] = en
        role_d[new_i] = OLD_ROLES[old_i - 1]
    for n, r, vi, en in NEW:
        vi_d[n], en_d[n], role_d[n] = vi, en, r
    # 1) cắt clip cũ từ wav v2
    clips = {}
    for old_i, new_i in om.items():
        a, b, _ = OLD.LINES[old_i - 1]
        w = os.path.join(TMP, f"old_{new_i:02d}.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b-a:.3f}",
                        "-i", old_wav, "-ac", "2", "-ar", "48000", w], check=True)
        clips[new_i] = (w, dur_of(w))
    # 2) TTS 10 câu mới (atempo 1.14 + cắt lặng 2 đầu)
    for n, r, vi, en in NEW:
        p, _ = BNE.synth_en(en, r)
        w = os.path.join(TMP, f"new_{n:02d}.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p, "-af",
                        f"atempo={TEMPO},silenceremove=start_periods=1:start_silence=0.02:start_threshold=-45dB,"
                        "areverse,silenceremove=start_periods=1:start_silence=0.02:start_threshold=-45dB,areverse",
                        "-ac", "2", "-ar", "48000", w], check=True)
        clips[n] = (w, dur_of(w))
        print(f"new {n:02d} {r:2s} {clips[n][1]:.2f}s  {vi[:36]}", flush=True)
    for n in sorted(clips):
        if n in new_roles:
            continue
    # 3) timeline
    cursor, bounds, shot_names, shot_days, tl_vi, tl_en = 0.0, [0.0], [], [], [], []
    day_pads, cur_day, day_start = [], None, 0.0
    for (shot, nums, day) in SHOT_LINES_NEW:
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
    # 4) mix audio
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
    # 5) ghi timeline + SRT
    def rows(lst):
        return "\n".join(f"    ({a:.3f}, {b:.3f}, {t!r})," for a, b, t in lst)
    src = f'''# -*- coding: utf-8 -*-
"""timeline_wide_ep01.py — SINH TỰ ĐỘNG bởi build_extra_v3.py. KHÔNG sửa tay.
Giọng Anh nhịp nhanh (1.14×), thuyết minh liên tục (bổ sung Ngày 3 + Ngày 4); phụ đề Việt đốt trong khung.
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
    # 6) ghi lại kịch bản .md (đánh số 1..46)
    md = os.path.join(ROOT, "02-kich-ban", "cho-duyet", "tap-01-ngay1-5-ban-ngang.md")
    head = open(md, encoding="utf-8").read().split("## Lời thoại/thuyết minh")[0]
    body = ["## Lời thoại/thuyết minh (đọc liền, không ngắt)\n"]
    for sid, title, a, b in SHOT_SECTIONS:
        body.append(f"### {sid} — {title}")
        for n in range(a, b + 1):
            body.append(f"{n}. {role_d[n]}: {vi_d[n]}")
        body.append("")
    body.append("> Ghi chú sản xuất: TTS tiếng Anh là chính (Christopher/Ava), phụ đề Việt đốt trong khung. "
                "Nhịp 1.14×, nghỉ giữa câu 0.12s, không còn khoảng im lặng dài; mốc thời lượng từng ngày >= DEWEY.\n")
    open(md, "w", encoding="utf-8").write(head + "\n".join(body))
    print("EXTRA V3 OK:", out_mp3, round(dur_of(out_mp3), 2), "s |", len(tl_vi), "lines | TOTAL", total)
    # kiểm tra khoảng trống lớn nhất
    for i in range(len(tl_vi) - 1):
        gap = tl_vi[i + 1][0] - tl_vi[i][1]
        if gap > 1.0:
            print(f"  WARN gap {gap:.2f}s after line {i+1}")
    print("  tail gap:", round(total - tl_vi[-1][1], 2))


if __name__ == "__main__":
    main()

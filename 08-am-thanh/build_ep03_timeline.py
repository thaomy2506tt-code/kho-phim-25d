# -*- coding: utf-8 -*-
"""build_ep03_timeline.py — Tổng hợp TTS thật cho Tập 03 (22 shot, Ngày 4-5)
và sinh deterministically 07-render/timeline_ep03.py từ thời lượng đọc thật.
"""
import os, sys, json, time, subprocess, hashlib, asyncio
import numpy as np
import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "08-am-thanh"))
import ttslib

FF = "ffmpeg"
SR = 48000


def _cache_key(text, params):
    rate = params.get("rate", "+8%")
    pitch = params.get("pitch", "+0Hz")
    volume = params.get("volume", "+0%")
    h = hashlib.md5(f"{text}|{rate}|{pitch}|{volume}".encode("utf-8")).hexdigest()[:12]
    return os.path.join(ttslib.CACHE, h + ".mp3"), rate, pitch, volume


def _try_synth_once(text, params, timeout=28.0):
    key, rate, pitch, volume = _cache_key(text, params)
    if os.path.exists(key):
        d = ttslib._dur(key)
        if d and d > 0:
            return key, d, True
    c = edge_tts.Communicate(
        text, ttslib.VOICE, rate=rate, pitch=pitch, volume=volume,
        connect_timeout=8, receive_timeout=18, max_retries=3, retry_delay=1.5,
    )
    chunks = []

    async def collect():
        async def _stream():
            async for ch in c.stream():
                if ch["type"] == "audio":
                    chunks.append(ch["data"])
        await asyncio.wait_for(_stream(), timeout=timeout)

    asyncio.run(collect())
    if not chunks:
        raise RuntimeError("no audio")
    tmp = key + ".tmp"
    with open(tmp, "wb") as f:
        f.write(b"".join(chunks))
    d = ttslib._dur(tmp)
    if d is None or d <= 0:
        raise RuntimeError("bad dur")
    os.replace(tmp, key)
    return key, d, False


def _ensure_all_cached(max_passes=12):
    items = []
    seen = set()
    for _name, _day, _ph, _md, _pe, row in SHOT_PLAN:
        for role, text in row:
            params = role_params(role == "V")
            key, *_ = _cache_key(text, params)
            if key not in seen:
                seen.add(key)
                items.append((role, text, params, key))
    for pno in range(1, max_passes + 1):
        missing = []
        for role, text, params, key in items:
            if os.path.exists(key):
                d = ttslib._dur(key)
                if d and d > 0:
                    continue
            missing.append((role, text, params, key))
        if not missing:
            print(f"[CACHE READY] {len(items)}/{len(items)} clips cached!", flush=True)
            return
        print(f"[PASS {pno}/{max_passes}] missing {len(missing)}/{len(items)} clips", flush=True)
        ok_this = 0
        for idx, (role, text, params, _key) in enumerate(missing):
            try:
                _p, d, cached = _try_synth_once(text, params)
                ok_this += 1
                if not cached:
                    print(f"  OK  [{role}] {d:4.2f}s ({idx+1}/{len(missing)}) | {text[:44]}", flush=True)
                time.sleep(0.95)
            except Exception as e:
                print(f"  ERR [{role}] {type(e).__name__} ({idx+1}/{len(missing)}) | {text[:36]}", flush=True)
                time.sleep(1.3)
        print(f"  -> pass {pno} fetched {ok_this}/{len(missing)}", flush=True)
        if pno < max_passes:
            time.sleep(1.5)
    still = sum(1 for _r, _t, _p, k in items if not os.path.exists(k))
    if still:
        raise RuntimeError(f"Still missing {still}/{len(items)} TTS clips after {max_passes} passes")

# (shot_name, day, phase, min_dur, pad_after_last, [(role, text), ...])
SHOT_PLAN = [
    ("day4_base_morning", 4, "day", 9.0, 0.20, [
        ("N", "Sáng ngày thứ tư, trại nhỏ của Vối đã có máy khoa học và ba lô cỏ. Nhưng bụng cậu vẫn trống không."),
        ("V", "Có máy rồi mà vẫn đói... quyển sách hôm qua dặn dựng nồi nấu ăn cơ mà!"),
    ]),
    ("book_mission_pot", 4, "day", 12.0, 0.20, [
        ("N", "Quyển sách lật trang mới: ngày mai phải dựng nồi nấu ăn, trước khi đói khổ kéo đến. Nhiệm vụ hôm nay: thu sáu than, dựng lửa trại đá, rồi dựng nồi."),
        ("V", "Than với đá gì nhiều thế... ừm, làm thôi!"),
    ]),
    ("smash_two_boulders", 4, "day", 16.0, 0.25, [
        ("N", "Vối vác cuốc chim đi đập hai tảng đá lớn cạnh trại. Keng! Keng! Đá xám văng ra đầy mặt đất."),
        ("V", "Đập đá à? Cứng thế này, đập một hồi là gãy cuốc mất thôi!"),
        ("N", "Hai tảng đá vỡ tan, cậu gom được hẳn hai mươi mốt viên đá thường — đủ làm lửa đá và ghép đá cắt."),
    ]),
    ("cut_stone_merge", 4, "day", 12.0, 0.25, [
        ("N", "Theo sách chỉ, ba viên đá thường ghép lại thành một viên đá cắt sắc cạnh. Cậu ghép liền ba viên như thế."),
        ("V", "Ghép đá mà cũng ra đá xịn hơn được à? Hay thật đấy!"),
    ]),
    ("burn_charcoal", 4, "day", 19.0, 0.25, [
        ("N", "Than chỉ có cách đốt cây thành đốm đen. Vối đốt hai cây trong khoanh đất trống, lửa suýt bén sang bụi cỏ khô — cậu vội vốc cát dập."),
        ("V", "Cháy! Cháy lan mất! May mà dập kịp... than này khó kiếm quá đi mất!"),
        ("N", "Than đen rơi lốp bốp xuống đất, đủ sáu viên như sách dặn."),
    ]),
    ("fire_pit_build", 4, "day", 15.0, 0.25, [
        ("N", "Sách bảo dựng lửa trại đá bằng mười hai viên đá và hai khúc gỗ. Vối chặt thêm gỗ, xếp đá vòng tròn quanh đống củi."),
        ("V", "Oa... lửa này to ghê! Tối nay không sợ bóng đen rồi!"),
    ]),
    ("crock_pot_build", 4, "dusk", 16.0, 0.25, [
        ("N", "Thiếu đúng một cành khô, Vối chạy vòng hái bù. Xong xuôi, cỗ nồi nấu ăn đen xì đứng vững trên lửa trại đá."),
        ("V", "Nồi! Nồi nấu ăn đầu tiên của mình! Từ nay không ăn đồ sống nữa rồi!"),
    ]),
    ("first_stew_eat", 4, "dusk", 14.0, 0.25, [
        ("N", "Nồi đầu tiên nấu chân ếch khô với quả mọng. Thơm nức cả trại, thanh đói của Vối hồi lên thấy rõ."),
        ("V", "Chà... nóng hổi thơm phức! Cuối cùng cũng được ăn món nấu trong nồi rồi!"),
    ]),
    ("honey_taffy_trap", 4, "night", 19.0, 0.25, [
        ("N", "Chiều muộn, Vối thấy tổ ong bỏ hoang còn sót mật. Cậu rón rén lấy bốn mật ong, bụng đã nghĩ đến kẹo ngọt."),
        ("N", "Bốn mật ong bỏ vào nồi, tưởng ra kẹo ngọt. Ai ngờ thành cục kẹo cứng đen sì — cắn một cái, răng kêu rắc, máu tụt mất ba phần."),
        ("V", "Á! Cứng như đá vậy! Sách ơi, sao nấu mật lại ra kẹo đắng chứ!"),
    ]),
    ("night4_mystery", 4, "night", 32.0, 0.35, [
        ("N", "Đêm thứ tư phủ xuống, lửa trại đá cháy đều. Ngoài kia gió rít qua kẽ đá, cành khô gãy rắc ở xa — một con sóc giật mình chạy trốn."),
        ("V", "Ai... ai đó à? À, sóc thôi. Ngủ ngoan nhé lửa ơi, đừng tắt nhé!"),
        ("N", "Bóng đen thò tay thử vào vòng sáng rồi rụt lại bỏng. Có lửa đá, đêm nay yên bình hơn hẳn."),
        ("N", "Lửa liu riu cháy qua đêm dài. Trời hửng dần sau rặng thông, một đêm nữa trôi qua an toàn."),
    ]),
    ("dawn_rain_book", 5, "day", 10.0, 0.25, [
        ("N", "Trời hửng sáng, mưa phùn mùa thu bắt đầu rơi lộp bộp trên tán lá. Quyển sách lật trang: chế xẻng, trồng cây và hái hoa."),
        ("V", "Mưa rồi... ướt hết mất. Nhưng hôm nay phải làm xẻng để trồng cây mới được!"),
    ]),
    ("rain_shovel_craft", 5, "day", 15.0, 0.25, [
        ("N", "Mưa thu rơi nhẹ, không lạnh buốt. Vối chế ngay chiếc xẻng đất, rồi đào thử một gốc cành khô lên."),
        ("V", "Xẻng này! Đào gốc cây đem về trồng ở trại mới được!"),
    ]),
    ("transplant_garden", 5, "day", 16.0, 0.25, [
        ("N", "Cậu đào một bụi quả mọng đem về trại trồng cạnh lửa. Gốc cành không cần phân, còn bụi quả thì phải đợi phân bò."),
        ("V", "Trồng ở đây! Mai mốt có quả mọng ăn dài dài luôn!"),
    ]),
    ("flower_garland", 5, "day", 13.0, 0.25, [
        ("N", "Mưa vẫn rơi, Vối hái một nắm hoa dại. Mỗi bông hoa làm đầu óc nhẹ tênh, cậu còn bện thành vòng hoa đội lên đầu."),
        ("V", "Hoa thơm quá! Đội vòng hoa này chắc... não không rối nữa đâu ha!"),
    ]),
    ("swamp_glimpse", 5, "day", 17.0, 0.25, [
        ("N", "Đi xa hơn, Vối lạc vào đầm lầy. Xúc tu chồi lên phì phò, người cá lấp ló xa xa — cậu vội quay đầu chạy về."),
        ("V", "Quái gì thế kia?! Không đánh đâu... về trại thôi, ở trại an toàn hơn!"),
    ]),
    ("gobbler_garden", 5, "dusk", 13.0, 0.25, [
        ("N", "Chiều xuống, một con gà tây ranh lảng vảng qua vườn mới trồng. Vối vẫy cành đuổi nó đi, chưa dám săn thịt."),
        ("V", "Đi chỗ khác chơi! Vườn này là của tớ đấy nhé!"),
    ]),
    ("dusk_prep_rainpot", 5, "dusk", 13.0, 0.25, [
        ("N", "Chạng vạng buông xuống, mưa ngớt dần. Vối xếp thêm đá quanh lửa và phát hiện nồi đã hứng đầy nước mưa."),
        ("V", "Nồi hứng nước mưa luôn... thôi, để mai nấu canh rau vậy!"),
    ]),
    ("night5_howl", 5, "night", 32.0, 0.35, [
        ("N", "Đêm thứ năm, gió lặng bất thường. Ở đâu đó xa xa vang một tiếng tru dài — rồi im bặt giữa rừng đêm."),
        ("V", "Tiếng... tiếng gì kêu vậy? Chó sói à? Thôi, đừng tắt lửa nhé, làm ơn đấy..."),
        ("N", "Ngoài vòng sáng, bóng đen thò tay rồi rụt lại vì bỏng. Vòng hoa trên đầu tỏa hương nhẹ, Vối ôm gối canh nồi chờ trời sáng."),
        ("N", "Đồng hồ cát trôi qua từng mảnh đêm. Tiếng dế trở lại rỉ rả, lửa trại đá cháy đều tới gần sáng."),
    ]),
    ("book_warn_fullmoon", 5, "night", 14.0, 0.30, [
        ("N", "Quyển sách lật hai trang cảnh báo: ngày mai có tiếng hú trong đêm, và đêm trăng rằm đã gần kề, chỉ còn sáu ngày nữa."),
        ("V", "Chó săn... trăng rằm... còn có lễ hội nữa... nhiều chuyện sắp đến quá đi mất!"),
    ]),
    ("base_dawn_home", 5, "day", 13.0, 0.30, [
        ("N", "Trời hửng sáng. Trại của Vối nay đã có máy, lửa đá, nồi nấu và vườn cây — một cái nhà thật sự giữa rừng."),
        ("V", "Nhà mình... ấm cúng quá. Nhưng ngày mai... tiếng hú là gì vậy trời?"),
    ]),
    ("stinger_eye_ep03", 5, "night", 3.40, 0.40, [
        ("N", "Theo dõi để xem tập tiếp nhé."),
    ]),
]


def role_params(is_voi):
    if is_voi:
        return dict(rate="+10%", pitch="+20Hz", volume="+15%")
    return dict(rate="+8%", pitch="-3Hz", volume="+5%")


def decode_audio(path):
    raw = subprocess.check_output(
        [FF, "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"])
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def trim_dur(path, win=0.02, rel=0.05, floor=0.004, pre=0.03, post=0.10):
    x = decode_audio(path)
    w = int(win * SR)
    n = len(x) // w
    if n < 3:
        return len(x) / SR
    rms = np.sqrt(np.mean(x[:n * w].reshape(n, w) ** 2, axis=1) + 1e-12)
    th = max(floor, rel * float(rms.max()))
    idx = np.where(rms > th)[0]
    if len(idx) == 0:
        return len(x) / SR
    st = max(0.0, idx[0] * win - pre)
    en = min(len(x) / SR, (idx[-1] + 1) * win + post)
    # Also simulate internal silence compression matching build_audio_ep02.py
    return max(0.45, en - st)


def main():
    _ensure_all_cached(max_passes=20)
    bounds = [0.0]
    shot_names = []
    shot_days = []
    shot_phases = []
    lines = []
    roles = []
    cur_t = 0.0
    for si, (name, day, phase, min_dur, pad_end, items) in enumerate(SHOT_PLAN):
        shot_names.append(name)
        shot_days.append(day)
        shot_phases.append(phase)
        shot_t0 = cur_t
        t_cursor = shot_t0 + (0.30 if si == 0 else (0.75 if name.startswith("stinger") else 0.16))
        for role, text in items:
            params = role_params(role == "V")
            p, _, _ = _try_synth_once(text, params)
            d = trim_dur(p)
            # Round cleanly to 2 decimals with slight breathing room
            win = round(d + 0.10, 2)
            t0 = round(float(t_cursor), 2)
            t1 = round(float(t0 + win), 2)
            lines.append((t0, t1, text))
            roles.append(role)
            print(f"  S{si+1:02d} {name:20s} [{role}] {t0:6.2f}-{t1:6.2f} ({win:.2f}s) | {text[:45]}", flush=True)
            t_cursor = t1 + 0.18
        # Ensure min_dur for reused shots with fixed animation keyframes
        raw_end = round(float(t_cursor + pad_end), 2)
        shot_end = float(max(round(float(shot_t0 + min_dur), 2), raw_end))
        # For night3_peace_warn, add 4.0s clean end card slot (NGAY 4 card!) after speech finishes
        if name == "base_dawn_home":
            shot_end = float(max(shot_end, round(float(t_cursor + 3.60), 2)))
        bounds.append(round(shot_end, 2))
        cur_t = shot_end

    total = round(float(bounds[-1]), 2)
    nframes = int(round(total * 30))
    out_py = os.path.join(ROOT, "07-render", "timeline_ep03.py")
    buf = [
        "# -*- coding: utf-8 -*-",
        f'"""timeline_ep03.py — nguồn sự thật thời gian Tập 02 v2 Phương án A ({len(shot_names)} shot, {total:.2f}s)."""',
        f"TOTAL = {total:.2f}",
        "FPS = 30",
        f"NFRAMES = {nframes}",
        f"SHOT_NAMES = {shot_names!r}",
        f"SHOT_DAYS = {shot_days!r}",
        f"SHOT_PHASES = {shot_phases!r}",
        f"BOUNDS = {bounds!r}",
        "LINES = [",
    ]
    for (t0, t1, txt) in lines:
        buf.append(f"    ({t0:.2f}, {t1:.2f}, {txt!r}),")
    buf.append("]")
    buf.append(f"LINE_ROLES = {roles!r}")
    buf.append("")
    open(out_py, "w", encoding="utf-8").write("\n".join(buf))
    print(f"\nWROTE {out_py}: TOTAL={total:.2f}s NFRAMES={nframes} shots={len(shot_names)} lines={len(lines)}")
    for i, (n, a, b, d, ph) in enumerate(zip(shot_names, bounds[:-1], bounds[1:], shot_days, shot_phases)):
        print(f"  S{i+1:02d} D{d} {ph:5s} {n:22s}: {a:6.2f} -> {b:6.2f} ({b-a:5.2f}s)")


if __name__ == "__main__":
    main()

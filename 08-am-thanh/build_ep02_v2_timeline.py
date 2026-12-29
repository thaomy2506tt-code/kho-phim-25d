# -*- coding: utf-8 -*-
"""build_ep02_v2_timeline.py — Tổng hợp TTS thật cho Tập 02 bản v2 (Phương án A, 23 shot)
và sinh deterministically 07-render/timeline_ep02.py từ thời lượng đọc thật.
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


def _try_synth_once(text, params, timeout=18.0):
    key, rate, pitch, volume = _cache_key(text, params)
    if os.path.exists(key):
        d = ttslib._dur(key)
        if d and d > 0:
            return key, d, True
    c = edge_tts.Communicate(
        text, ttslib.VOICE, rate=rate, pitch=pitch, volume=volume,
        connect_timeout=8, receive_timeout=18, max_retries=0, retry_delay=0.3,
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
                time.sleep(0.55)
            except Exception as e:
                print(f"  ERR [{role}] {type(e).__name__} ({idx+1}/{len(missing)}) | {text[:36]}", flush=True)
                time.sleep(0.9)
        print(f"  -> pass {pno} fetched {ok_this}/{len(missing)}", flush=True)
        if pno < max_passes:
            time.sleep(1.5)
    still = sum(1 for _r, _t, _p, k in items if not os.path.exists(k))
    if still:
        raise RuntimeError(f"Still missing {still}/{len(items)} TTS clips after {max_passes} passes")

# (shot_name, day, phase, min_dur, pad_after_last, [(role, text), ...])
SHOT_PLAN = [
    ("day2_hungry", 2, "day", 6.93, 0.20, [
        ("N", "Sáng ngày thứ hai ở Xứ Mực, cả ngày qua chưa có gì vào bụng nên thanh đói của Vối đã tụt đỏ xuống hai mươi tư phần trăm."),
        ("V", "Đói quá... chân tay bủn rủn cả rồi! Hôm nay phải kiếm gì ăn mới được."),
    ]),
    ("book_mission_axe", 2, "day", 4.70, 0.20, [
        ("N", "Quyển sách lại tự lật trang: bắt buộc phải gom cành khô, đá lửa để làm rìu đá trước đã."),
        ("V", "Ừm, phải kiếm đủ đồ chế rìu đã."),
    ]),
    ("gather_morning", 2, "day", 11.50, 0.25, [
        ("N", "Vối chạy dọc lối mòn, vơ nhanh hai cành khô, hai đá lửa, bốn cụm cỏ và ba quả mọng chín đỏ."),
        ("V", "Ăn tạm hai quả đã... vẫn đói meo à, nhưng đỡ chóng mặt rồi!"),
        ("N", "Thanh đói nhích nhẹ lên ba mươi tư phần trăm, nhưng chừng này chẳng thể cầm cự nổi tới tối."),
    ]),
    ("craft_axe", 2, "day", 6.33, 0.25, [
        ("N", "Lấy một cành khô cùng một đá lửa ráp lại. Cốp! Chiếc rìu đá thô sơ đầu tiên đã nằm gọn trong tay."),
        ("V", "Làm được rồi! Giờ đi đốn thông gom củi thôi!"),
    ]),
    ("chop_two_trees", 2, "day", 12.00, 0.25, [
        ("N", "Vối vung rìu đốn liên tiếp hai thân thông lớn. Cộp! Cộp! Rắc — ầm! Từng khúc gỗ tròn rơi đầy mặt cỏ."),
        ("V", "Nặng tay quá... mà khoan, sao lưỡi rìu lại sứt mẻ hết thế này?"),
        ("N", "Cả buổi sáng đã trôi qua, thanh độ bền của chiếc rìu tụt nhanh xuống mức vàng báo động."),
    ]),
    ("chop_axe_breaks", 2, "day", 13.30, 0.25, [
        ("N", "Vừa bổ vào thân thông thứ ba, lưỡi rìu bỗng nứt toác — rắc! Gãy làm đôi ngay trước mặt."),
        ("V", "Ối! Đồ vừa chế sáng nay mà đã hỏng rồi sao?!"),
        ("N", "Ở Xứ Mực, công cụ nào cũng có hạn dùng. Hết cách, Vối đành ghép vội cây rìu thứ hai rồi hạ nốt thân cây cuối."),
    ]),
    ("gather_fullbag", 2, "day", 11.50, 0.25, [
        ("N", "Giữa trưa, cậu cặm cụi gom thêm năm cỏ khô, năm cành cây, một đá lửa và hai quả mọng — đến mức túi đồ căng phồng chật ních."),
        ("V", "Đầy túi mất rồi... đành bỏ tạm mấy hạt thông xuống đất vậy, đừng biến mất nhé!"),
        ("N", "Xong đồ nghề dự phòng, Vối lại lao đi tìm bữa ăn thật sự."),
    ]),
    ("meadow_frogs", 2, "day", 6.17, 0.20, [
        ("N", "Đi dọc đồng cỏ, xa xa có đàn bò lông rậm đang gặm cỏ, còn ngay dưới chân là cả một hồ nước đầy ếch béo."),
        ("V", "Quá đã! Bữa tối đây rồi!"),
    ]),
    ("frogs_ambush_drop", 2, "day", 11.08, 0.20, [
        ("N", "Vừa chạm vào một con, cả bầy ếch đã nhảy xổ ra đánh hội đồng!"),
        ("N", "Từng cú quật lưỡi đánh văng luôn cỏ khô với gỗ trong túi Vối rơi lả tả xuống đất."),
        ("V", "Á! Đau quá! Thả đồ của mình ra đi!"),
    ]),
    ("dodge_collect_legs", 2, "day", 5.49, 0.20, [
        ("N", "Hoảng loạn nhưng không bỏ chạy, Vối né đòn, vung tay hạ gọn hai con rồi gom vội hết đồ lẫn hai cặp chân ếch."),
    ]),
    ("campfire_roast_eat", 2, "dusk", 17.50, 0.25, [
        ("N", "Chạng vạng cam rực phủ xuống, bụng Vối chỉ còn mười tám phần trăm, sắp lả đến nơi."),
        ("N", "Quyển sách mở trang mới: ghép ba cỏ khô với hai khúc gỗ vừa chặt để dựng bãi lửa nhỏ."),
        ("N", "Tách! Ngọn lửa bùng lên ấm áp, Vối vội xiên hai cặp chân ếch cùng quả mọng nướng thơm. Xèo!"),
        ("V", "Chà... nóng hổi thơm phức! Cuối cùng cũng được no một bữa ra trò!"),
    ]),
    ("dead_mandrake", 2, "dusk", 6.80, 0.20, [
        ("N", "Sát mép cỏ, Vối thấy một củ nhân sâm lạ nằm im. Cậu nhổ phắt lên cất gọn vào túi."),
        ("V", "Ơ... củ sâm này yên ắng quá, chắc là đồ quý đây!"),
    ]),
    ("mandrake_chase", 2, "dusk", 7.62, 0.25, [
        ("N", "Tưởng vớ bở, cậu nhổ tiếp củ thứ hai... nhưng nó lại bật dậy nhảy lăng xăng chạy theo sau lưng trêu ngươi!"),
        ("V", "Ơ kìa! Sao củ sâm này lại biết chạy thế này?!"),
    ]),
    ("night2_rest", 2, "night", 22.00, 0.35, [
        ("N", "Màn đêm thứ hai phủ xuống. Vối chạy tọt về bãi lửa, bỏ thêm hai khúc gỗ để lửa cháy bừng tới sáng."),
        ("N", "Củ nhân sâm lạ cũng chịu cuộn tròn ngủ cạnh chân. Ngoài vòng sáng, bóng đen thò tay thử rồi rụt lại — xèo!"),
        ("V", "May quá... có lửa là yên rồi. Ngủ chợp mắt một chút thôi."),
        ("N", "Đồng hồ chậm rãi quay qua từng mảnh đêm. Lửa liu riu đến gần sáng, trời hửng dần, một đêm nữa an toàn."),
    ]),
    ("mandrake_burrow", 3, "day", 7.50, 0.25, [
        ("N", "Sáng ngày thứ ba, vừa thấy nắng lên, củ nhân sâm tối qua đã tự chui tọt xuống đất ngủ mất."),
        ("V", "Ủa, biến đi đâu mất rồi?! Thôi kệ, ăn nốt quả dâu cuối đã."),
    ]),
    ("gold_boulder_pick", 3, "day", 9.32, 0.25, [
        ("N", "Vối tìm thấy bãi đá có vân vàng lấp lánh. Cậu ghép hai cành khô với hai đá lửa thành cuốc chim."),
        ("N", "Keng! Keng! Đá vỡ tung, rơi đầy đất năm viên đá, hai đá lửa và hai thỏi vàng quý giá."),
        ("V", "Vàng thật kìa! Hôm nay đổi đời rồi!"),
    ]),
    ("sci_unlock_shortage", 3, "day", 11.50, 0.25, [
        ("N", "Đủ một vàng, bốn gỗ và bốn đá, Vối mở trang máy khoa học — nhưng vừa xem công thức ba lô cỏ, cậu khựng ngay lại."),
        ("V", "Ơ... cỏ khô thì đủ bốn rồi, sao cành khô mới có ba nhánh thế này?"),
        ("N", "Thiếu đúng một cành khô, Vối lại phải quay ra bụi cây nhặt bổ sung."),
    ]),
    ("gather_for_bag", 3, "day", 7.80, 0.25, [
        ("N", "Cậu vơ nhanh thêm ba cành khô và hai cụm cỏ nữa quanh trại, chuẩn bị may chiếc ba lô đầu tiên."),
        ("V", "Đủ bốn cỏ bốn cành rồi đây, chạy về dựng máy thôi!"),
    ]),
    ("science_backpack", 3, "day", 26.00, 0.25, [
        ("N", "Vối đặt cỗ Máy Khoa Học đầu tiên ngay cạnh trại. Bánh răng đồng bắt đầu xoay rì rầm!"),
        ("N", "Màn hình công thức sáng rực: dây thừng, mũ rơm, bẫy thú, cả ba lô cỏ nữa. Cậu chọn ngay Ba Lô Cỏ!"),
        ("N", "Bốn cụm cỏ khô và bốn cành khô lần lượt rơi vào phễu máy. Bánh răng quay tít, đèn sáng rực."),
        ("N", "Bụp! Chiếc ba lô cỏ ra lò, mở thêm hẳn tám ô chứa đồ!"),
        ("V", "Tuyệt vời! Nhẹ tênh mà giờ không sợ đầy túi nữa rồi!"),
    ]),
    ("day3_afternoon", 3, "day", 12.00, 0.25, [
        ("N", "Còn cả buổi chiều trước mặt, Vối hí hửng dùng chiếc ba lô mới: chặt thêm ba khúc gỗ, nhặt thêm bốn cỏ, ba cành và mấy quả mọng tươi."),
        ("V", "Đeo ba lô thích thật đấy! Chẳng phải vứt bỏ thứ gì ra đất nữa."),
        ("N", "Mọi thứ đều xếp gọn trên lưng, chiếc rìu thứ hai cũng mòn còn hơn ba mươi phần trăm."),
    ]),
    ("day3_dusk", 3, "dusk", 13.50, 0.25, [
        ("N", "Chẳng mấy chốc nắng chiều hạ thấp, chạng vạng cam sẫm lại phủ xuống khu rừng. Đồng hồ quay sang giờ nguy hiểm."),
        ("N", "Vối vội chạy về trại bên cỗ máy mới, bỏ thêm hai khúc gỗ vào bãi lửa rồi ăn hai quả mọng cho ấm bụng."),
        ("V", "Lửa cháy cao lại rồi... tối nay ấm lắm đây!"),
    ]),
    ("night3_peace_warn", 3, "night", 25.00, 0.35, [
        ("N", "Đêm thứ ba bình yên phủ xuống bên ánh lửa ấm và cỗ máy khoa học mới."),
        ("N", "Ngoài rìa sáng, gió đêm rì rào và bàn tay bóng đen lại thò vào rồi rụt vội mỗi khi chạm hơi nóng."),
        ("N", "Nhưng quyển sách bỗng lật trang cảnh báo đỏ: ngày mai phải dựng Nồi Nấu Ăn trước khi quá muộn."),
        ("V", "Lại còn Đêm Trăng Rằm đang tới nữa sao... Ngày mai chắc chắn phải nấu được nồi cơm đầu tiên!"),
        ("N", "Đồng hồ chậm rãi trôi qua hết màn đêm. Trời dần hửng sáng, hành trình sinh tồn còn dài phía trước."),
    ]),
    ("stinger_eye_ep02", 3, "night", 3.40, 0.40, [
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
    _ensure_all_cached(max_passes=12)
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
        t_cursor = shot_t0 + (0.30 if si == 0 else (0.75 if name == "stinger_eye_ep02" else 0.16))
        for role, text in items:
            params = role_params(role == "V")
            p, _, _ = _try_synth_once(text, params)
            d = trim_dur(p)
            # Round cleanly to 2 decimals with slight breathing room
            win = round(d + 0.10, 2)
            t0 = round(t_cursor, 2)
            t1 = round(t0 + win, 2)
            lines.append((t0, t1, text))
            roles.append(role)
            print(f"  S{si+1:02d} {name:20s} [{role}] {t0:6.2f}-{t1:6.2f} ({win:.2f}s) | {text[:45]}", flush=True)
            t_cursor = t1 + 0.18
        # Ensure min_dur for reused shots with fixed animation keyframes
        raw_end = round(t_cursor + pad_end, 2)
        shot_end = max(round(shot_t0 + min_dur, 2), raw_end)
        # For night3_peace_warn, add 4.0s clean end card slot (NGAY 4 card!) after speech finishes
        if name == "night3_peace_warn":
            shot_end = max(shot_end, round(t_cursor + 3.60, 2))
        bounds.append(shot_end)
        cur_t = shot_end

    total = round(bounds[-1], 2)
    nframes = int(round(total * 30))
    out_py = os.path.join(ROOT, "07-render", "timeline_ep02.py")
    buf = [
        "# -*- coding: utf-8 -*-",
        f'"""timeline_ep02.py — nguồn sự thật thời gian Tập 02 v2 Phương án A ({len(shot_names)} shot, {total:.2f}s)."""',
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

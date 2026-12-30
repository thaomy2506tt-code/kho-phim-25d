# -*- coding: utf-8 -*-
"""build_ep06_timeline.py — Tổng hợp TTS thật cho Tập 06 (Ngày 6) và sinh 07-render/timeline_ep06.py từ thời lượng đọc thật.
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
    ("dawn_book_warn", 6, "day", 11.0, 0.25, [
        ("N", "Sáng ngày thứ sáu, quyến sách lật trang cảnh báo: tiếng hú sắp tới, phải chế giáp gỗ và giáo trước khi trời tối."),
        ("V", "Chó săn tối nay á? Phải làm giáp với giáo ngay mới được!"),
    ]),
    ("chop_logs", 6, "day", 16.0, 0.25, [
        ("N", "Vối ra rừng chặt cành khô và đốn thông lấy gỗ. Chiếc rìu cũ mòn từ hôm qua đã nứt gãy, cậu ghép ngay cây rìu mới."),
        ("V", "Ối rìu gãy rồi!... Xong, rìu mới đây, chặt tiếp thôi!"),
        ("N", "Đủ tám khúc gỗ cho giáp và cỏ khô làm dây thừng, Vối chạy về trại."),
    ]),
    ("craft_spear", 6, "day", 13.0, 0.25, [
        ("N", "Tại máy khoa học, hai cành khô, dây thừng và đá lửa được ghép lại. Cỗ máy nhả ra chiếc giáo gỗ sáng loáng."),
        ("V", "Giáo này! Đâm chó săn chắc được đấy!"),
    ]),
    ("craft_logsuit", 6, "day", 13.0, 0.25, [
        ("N", "Tám khúc gỗ với hai dây thừng qua máy, giáp gỗ ra lò. Vối mặc thử lên người, cứng cáp hẳn."),
        ("V", "Giáp này chắc lắm! Tối nay không sợ bị cắn nữa đâu!"),
    ]),
    ("hound_attack", 6, "dusk", 20.0, 0.30, [
        ("N", "Chạng vạng chưa tắt nắng, tiếng hú đã vang lên từ rừng. Bầy chó săn lao thẳng vào trại!"),
        ("V", "Chó săn kìa! Cầm giáo lên... đánh lui chúng ra khỏi lửa!"),
        ("N", "Giáp gỗ đỡ được mấy cú cắn đầu, giáo của Vối đâm đuổi được một con rơi cả răng. Con còn lại bỏ chạy vào rừng tối."),
    ]),
    ("rest_heal", 6, "night", 14.0, 0.30, [
        ("N", "Đánh đuổi được bầy sói, Vối trở về bên lửa, ăn tạm quả mọng cầm hơi. Máu còn thấp, cần hạch nhện để hồi máu."),
        ("V", "Đuối quá... phải ra hang nhện lấy hạch mới được!"),
    ]),
    ("spider_raid", 6, "night", 24.0, 0.30, [
        ("N", "Đêm xuống, Vối cầm đuốc ra hang nhện ở đầm sâu, dụ lẻ từng con một rồi hạ gọn lấy hạch nhện."),
        ("V", "Một con thôi nhé... đánh nó này! Ui, nhện cắn đau quá!"),
        ("N", "Nhặt được hạch nhện rồi, Vối vội quay về nhà trước khi đuốc tàn."),
    ]),
    ("torch_home", 6, "night", 16.0, 0.30, [
        ("N", "Đuốc cháy sắp tàn, Vối chạy vội về trại thêm củi cho lửa đá. Ngọn đuốc quệt qua nồi nấu ăn..."),
        ("V", "Nóng nóng nóng! Nồi cháy rồi, dập lửa mau!"),
    ]),
    ("dawn_aftermath", 6, "day", 13.0, 0.30, [
        ("N", "Trời hửng sáng, nồi nấu ăn cháy đen hỏng mất rồi. Quyển sách lật trang: ngày mai phải dựng lại nồi và tránh xa Tê Giác Máy."),
        ("V", "Nồi cháy mất rồi... mai phải dựng lại cái nồi mới thôi!"),
    ]),
    ("stinger_eye_ep06", 6, "night", 3.40, 0.40, [
        ("N", "Theo dõi để xem tập tiếp nhé."),
    ]),
    ("cover_card_ep06", 6, "night", 0.25, 0.10, []),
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
        if name == "dawn_aftermath":
            shot_end = float(max(shot_end, round(float(t_cursor + 3.60), 2)))
        bounds.append(round(shot_end, 2))
        cur_t = shot_end

    total = round(float(bounds[-1]), 2)
    nframes = int(round(total * 30))
    out_py = os.path.join(ROOT, "07-render", "timeline_ep06.py")
    buf = [
        "# -*- coding: utf-8 -*-",
        f'"""timeline_ep06.py — nguồn sự thật thời gian Tập 02 v2 Phương án A ({len(shot_names)} shot, {total:.2f}s)."""',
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

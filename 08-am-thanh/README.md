# 08-AM-THANH — Âm thanh phim XỨ MỰC (Tập 01)

Cập nhật: 2026-12-28 — **audio v2.2** (nhạc nền ma mị 4 theme + sở thú tiếng động vật/quái mực + master −14 LUFS).

> **Trạng thái duyệt:** `master.wav` v2.2, 4 theme BGM và bộ bestiary đã dựng xong trong thư mục làm việc này.
> MP4 chính thức trong `09-kho-phim/` hiện vẫn mang audio bản đã duyệt trước đó (−15.1 LUFS).
> **Chưa ghi đè MP4 chính thức** — chờ chủ xưởng nghe duyệt bản audio mới.

## Quy chuẩn kỹ thuật
- 48 kHz · stereo · 16-bit PCM (WAV) / MP3 192 kbps.
- Master và mọi bản phát hành MP3: **−14 LUFS** (integrated), **true peak ≤ −1 dBFS**.
- 100% original, tự sinh offline: MIDI viết tay bằng Python (`struct`, PPQ 480) → FluidSynth 2.6.4 + `soundfonts/GeneralUser-GS.sf2`; SFX/quái bằng numpy/scipy; giọng đọc TTS `vi-VN-NamMinhNeural` (edge-tts 7.4.2).
- Không tải/cắt mẫu âm thanh có bản quyền từ bất kỳ đâu.

## Cấu trúc thư mục
```
08-am-thanh/
├── build_audio.py          # TTS giọng đọc → narration.mp3 + clips/ + narration_timing.json
├── compose_bgm.py          # Sáng tác BGM: MIDI → FluidSynth → FFmpeg (−14 LUFS, TP ≤ −1)
├── sfx_bestiary.py         # Tổng hợp 19 tiếng động vật/quái mực + bestiary.json + preview
├── build_mix.py            # Trộn master v2.2 (voice + BGM + bestiary + foley/ambience)
├── master.wav              # Master v2.2: 56.0s, 48 kHz stereo, −14.0 LUFS, TP −1.4 dBFS
├── stems/                  # voice / music / sfx / bestiary / ambience (.wav, 56.0s)
├── cue_sheet.json          # 118 cue + thống kê đo (LUFS, dynamic EQ, ducking)
├── narration.mp3           # Giọng đọc 56.0s
├── narration_timing.json   # Mốc thời gian 21 dòng + whisper
├── music/
│   ├── original/           # *.wav + *.mp3 của 4 theme BGM
│   └── midi/               # *.mid của 4 theme BGM
├── sfx/bestiary/           # 19 *.wav + bestiary.json + preview_bestiary.mp3
└── soundfonts/GeneralUser-GS.sf2
```

## 1. Nhạc nền (BGM) — 4 theme, 56.0s mỗi bản

| Theme | File (trong `music/original/`) | Seed | WAV đo được | MP3 đo được | MIDI |
|---|---|---|---|---|---|
| `episode` (nhạc phim Tập 01) | `xu-muc-tap01-bgm.wav` / `.mp3` | 101 | −14.0 LUFS · TP −1.3 dBFS | −14.3 LUFS · TP −1.3 dBFS | `music/midi/xu-muc-tap01-bgm.mid` (14 track) |
| `investigation` (điều tra, rình rập) | `xu-muc-investigation-s3.wav` / `.mp3` | 3 | −14.0 LUFS · TP −2.3 dBFS | −14.2 LUFS · TP −2.6 dBFS | `music/midi/xu-muc-investigation-s3.mid` (6 track) |
| `disaster` (hiểm hoạ, dồn dập) | `xu-muc-disaster-s7.wav` / `.mp3` | 7 | −14.1 LUFS · TP −1.5 dBFS | −14.3 LUFS · TP −1.6 dBFS | `music/midi/xu-muc-disaster-s7.mid` (6 track) |
| `storytime` (kể chuyện, ma mị) | `xu-muc-storytime-s11.wav` / `.mp3` | 11 | −14.0 LUFS · TP −2.4 dBFS | −14.3 LUFS · TP −2.7 dBFS | `music/midi/xu-muc-storytime-s11.mid` (5 track) |

- Tất cả WAV: 48 kHz stereo PCM 16-bit, đúng 56.000s; MP3: 192 kbps, 48 kHz stereo, 56.000s.
- 4 file `.mid` đều mở và render sạch qua FluidSynth (`rc=0`, 48 kHz).
- Chuỗi hậu kỳ trong `compose_bgm.py`: highpass 35 Hz + aecho không gian + fade in/out → volume + alimiter (trần −1.4 dBFS) → lặp tới khi integrated đạt −14.0 LUFS.

```bash
cd 08-am-thanh
python3 compose_bgm.py --theme episode --seed 101      # → xu-muc-tap01-bgm.{mp3,wav} + .mid
python3 compose_bgm.py --theme investigation --seed 3  # → xu-muc-investigation-s3.*
python3 compose_bgm.py --theme disaster --seed 7       # → xu-muc-disaster-s7.*
python3 compose_bgm.py --theme storytime --seed 11     # → xu-muc-storytime-s11.*
```

## 2. Sở thú âm thanh (bestiary) — 19 tiếng động vật & quái mực

Tất cả WAV trong `sfx/bestiary/`: 48 kHz stereo 16-bit, **true peak −1.5 dBFS** (chuẩn hoá true-peak 4× oversampling, chừa biên cho MP3/AAC). Danh mục máy đọc: `sfx/bestiary/bestiary.json` (`count: 19`).

| File | Tiếng | Nhóm | Dài | Mô tả |
|---|---|---|---|---|
| `chim_rung.wav` | Chim rừng ban ngày | Không khí — ngày | 10.00s | Chim hót lảnh lót thưa trong đồng cỏ Xứ Mực |
| `de_dem.wav` | Dế đêm | Không khí — chạng vạng/đêm | 6.00s | Dế gáy ri ri, nền báo đêm xuống |
| `gio_dem.wav` | Gió đêm | Không khí — đêm | 8.00s | Gió rít nhẹ qua đồng cỏ mực |
| `cu_meo.wav` | Cú mèo | Động vật — đêm | 2.84s | Cú hú "hú… hú-hú" trầm ấm vang xa |
| `qua_muc.wav` | Quạ mực | Động vật — ngày | 2.35s | Quạ đen mực kêu khàn "quạ… quạ…" |
| `tho_muc.wav` | Thỏ Mực | Động vật — ngày | 1.22s | Khịt mũi, rít khe khẽ, sột soạt cỏ |
| `cho_muc_howl.wav` | Chó Mực hoang | Động vật — đêm | 3.60s | Tru dài, xa, lạnh gáy |
| `bong_doi_emerge.wav` | Bóng Đói trồi lên | Quái — Bóng Đói | 2.70s | Ùng ục trầm dâng lên từ vũng mực |
| `bong_doi_roar.wav` | Bóng Đói gầm | Quái — Bóng Đói | 1.40s | Gầm trầm đục, ọc ọc khi trồi khỏi mực |
| `bong_doi_breath.wav` | Bóng Đói thở | Quái — Bóng Đói | 1.70s | Hơi thở ọc ọc trong bóng tối |
| `bong_doi_screech.wav` | Bóng Đói rít | Quái — Bóng Đói | 0.95s | Rít đau đớn khi trúng đuốc |
| `bong_muc_chitter.wav` | Bóng Mực rít răng | Quái — Bóng Mực | 0.62s | Răng lách tách + gầm gừ ướt |
| `bong_muc_skitter.wav` | Bóng Mực bò | Quái — Bóng Mực | 0.92s | Chân nhỏ rào rạt lướt trên cỏ |
| `bong_muc_hiss.wav` | Bóng Mực xì hơi | Quái — Bóng Mực | 0.58s | Hít hà xì hơi khi bị lửa xua |
| `bong_muc_bite.wav` | Bóng Mực cắn | Quái — Bóng Mực | 0.40s | Tách răng + ực mực ướt + thịt trẹo |
| `mat_lon.wav` | Đôi mắt lớn | Quái — Đôi mắt lớn | 3.20s | Ù trầm + thì thầm không khí + hợp âm bóng tối |
| `muc_slither.wav` | Mực sống trườn | Quái — Mực sống | 3.00s | Trườn ướt, bong bóng, ập vào bốn phía |
| `muc_drip.wav` | Giọt mực rơi | Quái — Mực sống | 1.30s | Giọt mực "tõm" + plip + gợn sóng |
| `lua_crackle.wav` | Lửa đuốc | Vật phẩm — lửa | 6.00s | Lửa rì rào + lép bép tí tách |

- **Bản ghép nghe thử:** `sfx/bestiary/preview_bestiary.mp3` — 63.4s, MP3 192 kbps 48 kHz stereo, **−14.2 LUFS**, true peak **−2.0 dBFS** (đo trên file MP3 sau khi giải mã).
- 19 tiếng được đặt đúng nhịp hình trong master v2.2 qua `build_mix.py` (stems `bestiary.wav`): Thỏ Mực 12.10s; quạ mực 5.45 / 9.72 / 14.32 / 52.02s; cú mèo 20.55 / 32.95 / 45.98s; chó Mực tru 23.12 / 33.30s; mực trườn 24.03s; Bóng Đói trồi 24.55s, gầm 27.00s, thở 29.30 / 36.00 / 40.55s, rít 31.69s; Bóng Mực rít/bò 26.42–43.74s và **11 nhịp cắn đúng `BITE_TIMES`** (27.90 → 43.52s); Đôi mắt lớn 4.01s (A5) + 35.50s (mở ra) + 54.78s (gợn sóng cuối); giọt mực 54.55s.

```bash
python3 sfx_bestiary.py   # → 19 wav + bestiary.json + preview_bestiary.mp3
```

## 3. Master v2.2, stems & cue sheet

- **`master.wav`**: 48 kHz stereo, 56.000s, **−14.0 LUFS**, **true peak −1.4 dBFS** (10.25 MB).
- **Thành phần:** giọng đọc (`narration.mp3`) + nhạc nền (`music/original/xu-muc-tap01-bgm.wav`) + 19 tiếng bestiary + foley/ambience tự sinh trong `build_mix.py`.
- **Stems** (`stems/`, mỗi file 56.0s, 48 kHz stereo): `voice.wav`, `music.wav`, `sfx.wav`, `bestiary.wav`, `ambience.wav`.
- **Cue sheet:** `cue_sheet.json` — 118 cue, gồm mốc BGM, foley, ambience, bestiary, 11 nhịp cắn.
- **Trộn thích ứng:** duck theo envelope giọng đọc (nhạc −55%, SFX −30%) + dynamic EQ băng tiếng nói 280–4500 Hz (mục tiêu cách giọng ≥ 13 dB; cắt trung bình 6.36 dB, p90 12.2 dB, tối đa 17.89 dB khi có giọng).
- **Đo trên master:** `voiced_fraction 0.374`; voice-to-music 14.31 dB, voice-to-sfx 16.73 dB, voice-to-background 12.43 dB, băng tiếng nói 17.41 dB; premaster −16.9 LUFS / TP −2.2 dBFS → +2.9 dB → −14.0 LUFS / TP −1.4 dBFS.

```bash
python3 build_mix.py    # ghi master.wav + stems/ + cue_sheet.json
```

## 4. Dựng lại toàn bộ phần âm thanh
```bash
cd 08-am-thanh
# (tuỳ chọn) giọng đọc — cần mạng cho edge-tts:
python3 build_audio.py

python3 sfx_bestiary.py
python3 compose_bgm.py --theme episode --seed 101
python3 compose_bgm.py --theme investigation --seed 3
python3 compose_bgm.py --theme disaster --seed 7
python3 compose_bgm.py --theme storytime --seed 11
python3 build_mix.py
```

## 5. Duyệt & mốc tiếp theo
1. Chủ xưởng nghe duyệt: `master.wav` (hoặc MP4 xem trước), 4 file MP3 theme trong `music/original/`, `sfx/bestiary/preview_bestiary.mp3`.
2. Sau khi duyệt mới remux audio v2.2 vào MP4 chính thức `09-kho-phim/xu-muc-tap01-ngay1-bong-toi-dau-tien.mp4` (video 1680 frame đã duyệt giữ nguyên, không render lại).
3. Các điểm chốt hình ảnh/HUD/nhiệm vụ/thanh đuốc không thay đổi.

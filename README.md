# KHO PHIM 2.5D — Xưởng dựng phim skeleton về sinh tồn 1 mình (MỚI 100%)

Khởi tạo: 2026-12-28 — bắt đầu từ số 0 trong cuộc trò chuyện riêng này.
Cảm hứng phong cách: tự sinh tồn kiểu Don't Starve — **toàn bộ art, nhân vật, cốt truyện, âm thanh là ORIGINAL**, không dùng asset gốc của Klei.

## LUẬT CỐT LÕI (theo chỉ đạo của chủ xưởng, 2026-12-28)
1. **LÀM MỚI TOÀN BỘ** — không tái sử dụng video, art, code, dữ liệu, nhân vật, tên gọi, hay công thức kể chuyện từ BẤT KỲ thư mục cũ nào (`survival-studio/`, `ro-toi-choi-rustudio/`, `tet-28-studio/`, `phim-nguoi-vuong/`...).
2. Mọi sản phẩm sinh ra trong kho này, từ ý tưởng gốc — không "mượn tạm" file cũ.
3. Mỗi giai đoạn lớn (concept → kịch bản → rig/art → render → xuất phim) đều **trình duyệt trước khi làm tiếp**.
4. Không dùng asset có bản quyền (Klei, Roblox, v.v.) — chỉ lấy cảm hứng phong cách.
5. Phong cách kỹ thuật: **2.5D skeleton** — nhân vật/prop dựng bằng xương (bones) + IK, diễn xuất qua rig, render code hóa.
6. Không con trỏ chuột ở bất kỳ khung hình nào.

## CẤU TRÚC KHO
```
01-y-tuong/    series bible, phương án sinh tồn kiểu DST, phân tích lore
02-kich-ban/   kịch bản (cho-duyet/ và da-duyet/)
03-nhan-vat/   rig 2.5D skeleton mới, skins sự kiện, turnarounds
04-props/      vật phẩm sự kiện, mô hình prop, HUD kể chuyện
05-bo-canh/    thế giới, biome, set dựng
06-shotlist/   storyboard, shot list, keyframe đại diện, ngôn ngữ máy quay
07-render/     engine render + scene 19 shot + bản làm việc
08-am-thanh/   giọng đọc, BGM, SFX, master mix
09-kho-phim/   MP4 hoàn chỉnh đã xuất — KHO PHIM THẬT
skills/        12 skill filmmaking từ GitHub (cài 2026-12-28)
```

## BỘ SKILL SẴN DÙNG (chi tiết trong `skills/<tên>/SKILL.md`)
| Giai đoạn | Skill |
|---|---|
| Kịch bản / storyboard | `shuohao-skills` (7 skills con), `spark-video` (6 vai: producer/screenwriter/director/cast/clip-review/vfx-review) |
| Rig nhân vật 2.5D | `kinetic2d-skill` (ảnh → rig Live2D-style + Cubism PSD), `antigravity-animation-skill` (Omni Animate Studio, 2-bone IK), `shortcast` (2D char trong world 3D mực tàu, three.js + Remotion) |
| Mô hình / prop | `cad-skill` (CadQuery → STL, chạy trên điện thoại), `blender-skills` (PC — giao OpenCode nếu cần) |
| Trang phục sự kiện | `character-turnaround-studio` (turnaround + chi tiết costume), `video-costume-design` (5 lớp logic chọn trang phục) |
| Máy quay / đạo diễn | `cinematic-skills` (shot-director, still-to-film), `cinematic-video-prompt-skill` (700+ thuật ngữ, giải thích tiếng Việt), `ai-film-skills` (acting, ánh sáng, cảnh đánh nhau) |

## TRẠNG THÁI (cập nhật 2026-12-28)
- [x] Kho tách riêng + skills riêng (2026-12-28)
- [x] Chọn hướng series: **kể chuyện người dẫn chuyện + lời Vối, HUD nhiệm vụ + chỉ số sinh tồn, không con trỏ**
- [x] `01-y-tuong/series-bible.md` — **v1.2 ĐÃ DUYỆT**: 4 chỉ số `Đói · Mất não · Máu · Bị ướt`, bỏ Khát, mở đầu A+
- [x] `01-y-tuong/phuong-an-sinh-ton-kieu-dst.md` — **v1.1 ĐÃ DUYỆT**, đã vào `scene.py`/`hud.py`
- [x] Kịch bản tập 01 v1.0 (gameplay, lịch sử) — `02-kich-ban/da-duyet/tap-01-ngay-1-bong-toi-dau-tien.md`
- [x] Kịch bản tập 01 **v2.1 (kể chuyện, 21 dòng "chữ nói" nhịp liên tục)** — `02-kich-ban/da-duyet/tap-01-v2-ke-chuyen.md` — **ĐÃ DUYỆT** (bản dựng cuối duyệt 2026-12-28)
- [x] Giai đoạn **rig/art** — ĐÃ DUYỆT:
  - `03-nhan-vat/`: Vối (`voi.py` + `voi_sheet_01.png`) · Bóng Đói (`bong_doi.py` + `bong_doi_sheet.png`) · Đôi mắt lớn (`mat_lon.py` + `mat_lon_sheet*.png`) · Thỏ Mực (`tho_muc.py` + `tho_muc_sheet.png`) · Bóng Mực (`bong_muc.py` + `bong_muc_sheet.png`)
  - `04-props/`: props + lửa + lớp mực (`props.py` + `props_sheet.png`) · HUD kể chuyện (`hud.py` + `hud_sheet*.png`: dải 4 chỉ số Đói/Mất não/Máu/Bị ướt, dải Nhiệm vụ, sổ tay Bó Đuốc, biển tên, durbar — **không con trỏ**)
  - `05-bo-canh/`: đồng cỏ Xứ Mực 3 lớp parallax + grade Ngày/Chạng Vạng/Đêm (`bo_canh.py` + `preview_world_*.png`)
- [x] `07-render/`: `inkcore.py` + `scene.py` — 19 shot, `LINES` v2.1 (21 dòng), HUD 4 chỉ số + `% Máu` (3 nguồn rút máu, 11 nhịp cắn), A+ (s01 v3, A5, A4), durbar 62% → 31%
- [x] `08-am-thanh/` — chi tiết trong `08-am-thanh/README.md`:
  - `build_audio.py` → `narration.mp3` (56.0s) + `clips/line_01..21.mp3` + `clips/whisper_trimmed.mp3` + `narration_timing.json` (edge-tts 7.4.2, `vi-VN-NamMinhNeural`; 21/21 dòng dùng đúng thông số gốc, không fallback, không cắt)
  - `compose_bgm.py` → **4 theme BGM 56.0s** (MIDI → FluidSynth + `GeneralUser-GS.sf2` → FFmpeg): `xu-muc-tap01-bgm.*` (episode, seed 101) · `xu-muc-investigation-s3.*` · `xu-muc-disaster-s7.*` · `xu-muc-storytime-s11.*` — WAV/MP3 trong `music/original/`, MIDI trong `music/midi/`; mỗi bản −14.0…−14.3 LUFS, true peak ≤ −1.3 dBFS, MP3 192 kbps
  - `sfx_bestiary.py` → **19 tiếng động vật/quái mực** trong `sfx/bestiary/` (48 kHz stereo, true peak −1.5 dBFS) + `bestiary.json` + `preview_bestiary.mp3` (63.4s, −14.2 LUFS, TP −2.0 dBFS)
  - `build_mix.py` → **`master.wav` v2.2** (48 kHz stereo, 56.0s, **−14.0 LUFS**, true peak −1.4 dBFS) + 5 stems `stems/{voice,music,sfx,bestiary,ambience}.wav` + `cue_sheet.json` (118 cue; dynamic EQ băng tiếng nói + duck theo giọng đọc)
  - ⏳ **Chờ duyệt audio v2.2** để remux vào MP4 chính thức (video 1680 frame giữ nguyên); MP4 trong `09-kho-phim/` hiện vẫn là bản đã duyệt với audio cũ
- [x] Render lại **1680 frame** (30 fps) theo `LINES` v2.1 + HUD/durbar/A+ mới → `07-render/cache/full_frames/f_0000..1679.png` (đủ 1680, 1080×1920, 0 lỗi)
- [x] **MP4 chính thức Tập 01:** `09-kho-phim/xu-muc-tap01-ngay1-bong-toi-dau-tien.mp4` — 21.7 MB · 1080×1920 · 30 fps · 56.0s · 1680 frame · H.264 High (preset medium, CRF 18, yuv420p) · AAC 192 kbps 48 kHz stereo · `+faststart` · **−15.1 LUFS**, true peak −1.0 dBFS — **ĐÃ DUYỆT** (2026-12-28)
- [x] **MP4 chính thức Tập 02 v2 (Phương án A — trọn 2 ngày 2–3):** `09-kho-phim/xu-muc-tap02-ngay2-3-riu-gay-bay-ech-may-khoa-hoc.mp4` — **212 MB** (`222,133,922` bytes) · 1080×1920 · 30 fps · **302.07s** · **9062 frame** · 23 shot (`scene_ep02.py` + `ep02_v2_shots.py`) · 62 dòng thoại `N`/`V` (`0 CUT`, `0 FALLBACK`, BGM `~40%`) · H.264 High (`5.67 Mbps`) · AAC 201 kbps 48 kHz stereo · **`I: -14.1 LUFS`**, **`Peak: -1.0 dBFS`**, `LRA: 3.1 LU` · thanh đáy **`LỄ HỘI ĐÈN MỰC | CÒN 5 NGÀY → CÒN 4 NGÀY`** · đủ `day → dusk → night → dawn` cả Ngày 2 & Ngày 3 — **ĐÃ DUYỆT** (2026-12-30, commit `9791ca5`, CI `52555330398` + `52561218387`)
  - Kịch bản đã duyệt: `02-kich-ban/da-duyet/tap-02-ngay-2-3-v2-tron-2-ngay.md`
  - Bàn giao OpenCode: `01-y-tuong/dst-kb/OPENCODE_HANDOFF_EP02_V2.md`
- [x] 19 keyframe chính thức — `06-shotlist/frames/shot_01..19.png` + 4 storyboard + overview (`make_storyboard.py` với tiêu đề v2.1)
- [x] Tài liệu chốt v2.1: `02-kich-ban/da-duyet/tap-01-v2-ke-chuyen.md`, `06-shotlist/keyframes.md`, `01-y-tuong/series-bible.md` v1.2, `01-y-tuong/phuong-an-sinh-ton-kieu-dst.md` v1.1, `README.md`

## DỰNG LẠI TOÀN BỘ
```bash
# 1) Render 1680 frame (8 workers, ~15–25 phút tuỳ máy)
cd 07-render && python3 engine.py cache/full_frames 1680 && cd ..

# 2) Giọng đọc (cần mạng edge-tts) + BGM 4 theme + sở thú SFX + trộn master v2.2
cd 08-am-thanh && python3 build_audio.py \
  && python3 sfx_bestiary.py \
  && python3 compose_bgm.py --theme episode --seed 101 \
  && python3 compose_bgm.py --theme investigation --seed 3 \
  && python3 compose_bgm.py --theme disaster --seed 7 \
  && python3 compose_bgm.py --theme storytime --seed 11 \
  && python3 build_mix.py && cd ..

# 3) Xuất MP4 (mặc định ghi vào 09-kho-phim/)
python3 build_video.py --out /duong/dan/xu-muc-tap01.mp4

# (sau khi duyệt) keyframe + storyboard chính thức
cd 07-render && python3 scene.py && cd ../06-shotlist && python3 make_storyboard.py
```

## THÔNG SỐ BẢN DỰNG TẬP 01
- 1080×1920 (9:16) · 30 fps · 56.0s · 1680 frame · H.264 High / yuv420p / CRF 18 (medium) · AAC 192 kbps 48 kHz stereo · `+faststart`
- HUD: `Đói · Mất não · Máu · Bị ướt` — Đói/Mất não/Bị ướt crit ≥ 72% (đỏ + `!`); Máu yếu ≤ 60%, NGUY HIỂM ≤ 35% (đỏ + `!`); Máu làm tròn lên, 3 chỉ số kia làm tròn xuống
- Máu: 100% @4.45 → 90% @6.23 (LẠNH 5.8%/s) → 69% @31.28 → 60% @38.12 → 35% @47.74 → 31% @54.0 (11 nhịp cắn 3.5% + Đói 0.78%/s)
- Giữ 2 điểm chốt: nhiệm vụ **2 Cỏ Khô · 2 Cành Khô · 1 Đá Lửa**; thanh đuốc **62% → 31%**

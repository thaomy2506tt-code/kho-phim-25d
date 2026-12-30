# BÀN GIAO CHO OPENCODE — TẬP 02 v2 (PHƯƠNG ÁN A · 302.05s · 23 SHOT)

> **Cập nhật:** Tối 2026-12-29 (do OpenCode chạm Free limit nên Gemini đã hoàn thiện toàn bộ Tập 02 v2).
> **Kho:** `kho-phim-25d` (`main`). Không đụng `AGENTS.md`, `08-am-thanh/cue_sheet.json`, Tập 01 (`scene_v3.py`, `timeline_v3.py`, `props.py`), hoặc `09-kho-phim/` trước khi chủ xưởng duyệt.

## 1. Những gì đã hoàn tất tối 2026-12-29
- **Kịch bản đã duyệt:** `02-kich-ban/da-duyet/tap-02-ngay-2-3-v2-tron-2-ngay.md` (bản gốc cũng ở `02-kich-ban/cho-duyet/`).
- **Timeline thật (100% TTS offline):** `07-render/timeline_ep02.py` sinh từ `08-am-thanh/build_ep02_v2_timeline.py` — **`TOTAL = 302.05s`**, **`NFRAMES = 9062` (`30 fps`)**, **`23` shot**, **`62` dòng thoại `N`/`V` xuyên suốt** (tái sử dụng câu đã cache của OpenCode ở bản Ep02 v1 để giữ đúng gu + 28 clip mới đã lưu trọn trong `08-am-thanh/tts_cache/`).
  - Ngày 2 (`0.00 -> 165.96s`): `day` (`S01–S10`) => `dusk` (`S11–S13`) => `night` (`S14`, `22.00s`).
  - Ngày 3 (`165.96 -> 298.65s`): `day` (`S15–S20`) => `dusk` (`S21`, `14.66s`) => `night` (`S22`, `31.31s`).
  - Kết chuẩn (`298.65 -> 302.05s`): `S23 stinger_eye_ep02` (`3.40s`, *"Theo dõi để xem tập tiếp nhé."*).
- **9 shot mới:** `07-render/ep02_v2_shots.py` (`gather_morning`, `chop_two_trees`, `gather_fullbag`, `dead_mandrake`, `mandrake_burrow`, `sci_unlock_shortage`, `gather_for_bag`, `day3_afternoon`, `day3_dusk`), bám gỗ khắc mực giấy da Tập 01–02.
- **Nối động `07-render/scene_ep02.py`:**
  - Dùng `S_IDX` + `_B(name)` thay toàn bộ `BOUNDS[...]` cứng.
  - **Thanh đáy khớp Tập 1:** `HUD.draw_bottom_banner(ctx, title="LỄ HỘI ĐÈN MỰC", sub=f"CÒN {7 - day} NGÀY", ...)` => Ngày 2 **`CÒN 5 NGÀY`**, Ngày 3 **`CÒN 4 NGÀY`**.
  - **Đủ 2 pha `day => dusk => night => dawn`** đọc trực tiếp từ `TL.SHOT_DAYS` và `TL.SHOT_PHASES`.
  - **Khớp công thức DST (`crafting_recipes.json`):** `S11_FEED` nạp đủ **`4 Cỏ Khô + 4 Cành Khô`**, `s11_science_backpack` bù `lt + 4.4` (Máy Khoa Học đã dựng ở `S17`) để khớp nhịp `"Bụp! Chiếc ba lô cỏ ra lò"`.
  - **Đã qua QA 28 frame có overlay + sửa 7 lỗi bố cục:** dời Vối tránh đứng đè bụi dâu (`S03`, `S07`), nâng nhãn `_item_pop`, giữ sâm chết rõ ở `S12`, thu gọn chữ `NỒI NẤU ĂN` khỏi gáy Sổ Tay (`S22`), tăng chuyển tối cuối `S21 day3_dusk`, sửa `side=-1` ở `_fg_branch` (`S03`).
- **Âm thanh:** `08-am-thanh/build_mix_ep02.py` neo toàn bộ SFX động theo `_B(name)`. `ep02_narration.mp3` đạt `62/62` dòng (`0 CUT`, `0 FALLBACK`), `master.wav` đạt **`I: -14.1 LUFS`**, **`Peak: -1.1 dBFS`**, `LRA: 3.2 LU` (BGM `~40%`).
- **Workflow & Render hoàn tất:**
  - `render-v3.yml` run `52555330398` (`commit 0433d84`, `chunks=12`): **12/12 chunk xanh (`9062/9062 frame`)**. *(Đã sửa lỗi duy nhất `S._sparks(..., r=74)` => `scale=1.15` + quét 144 frame = 0 lỗi.)*
  - `assemble-chunks.yml` run `52561218387` (`commit 144fdd3`): ghép tuần tự tiết kiệm đĩa (<2 GB peak thay vì tải gộp `12.6 GB` PNG gây treo), hoàn thành trong **`14m32s`**.
  - **File MP4 preview đã tải & kiểm chứng:** `$TMPDIR/ep02_v2_out/xu-muc-tap02-v3.mp4` (`212 MB`, `1080×1920`, `30 fps`, **`9062 frames`**, `302.07s` / `5:02`, H.264 `5.67 Mbps`, AAC `48 kHz` stereo `201 kbps`, **`I: -14.1 LUFS`**, **`Peak: -1.0 dBFS`**, `LRA: 3.1 LU`).
  - Lưu ý kỹ thuật Tập 03+: nâng cấp `render-v3.yml` để encode thẳng mỗi chunk thành `.mp4` (`CRF 18 -g 30 -keyint_min 30 -sc_threshold 0`) ngay trong `render-frames` rồi `concat -c copy` nhằm giảm `12.6 GB` PNG xuống `~200 MB` và tránh treo đĩa ở `assemble-full`.
  - `.github/workflows/build-tts.yml` đã tạo sẵn nhưng IP Azure dễ bị `edge-tts` bóp `1006` — ưu tiên chạy round-robin cục bộ như `build_ep02_v2_timeline.py`.

## 2. Trạng thái duyệt & việc tiếp theo cho OpenCode
1. **Tập 02 v2 đã ĐƯỢC CHỦ XƯỞNG DUYỆT (2026-12-30):**
   - MP4 chính thức đã lưu & kiểm tra khớp bit tại: `09-kho-phim/xu-muc-tap02-ngay2-3-riu-gay-bay-ech-may-khoa-hoc.mp4` (`222,133,922` bytes).
   - `README.md` đã cập nhật trạng thái Tập 02 v2.
   - Bản nháp cũ `v1` (`$TMPDIR/ep02_out/`) đã xoá. *(Hỏi chủ xưởng trước khi xoá `master_fixed.wav` / `08-am-thanh/clips_ep02/`.)*
2. **Nâng cấp CI & Làm Tập 03 (Ngày 4–5):**
   - Nâng cấp `.github/workflows/render-v3.yml` để encode thẳng mỗi chunk thành `.mp4` (`CRF 18 -g 30 -keyint_min 30 -sc_threshold 0`) ngay trong `render-frames` rồi `concat -c copy`.
   - **QUY TẮC MỚI (chủ xưởng chốt 2026-12-30) — MỖI ĐĂNG YOUTUBE SHORT PHẢI `< 180s` (3:00):**
     - Tập 02 v2 (`302.07s`) đã được cắt thành 2 file Shorts tại mốc chuyển bình minh Ngày 2 → Sáng Ngày 3 (`165.96s`):
       - `09-kho-phim/xu-muc-tap02-phan1-ngay2-short.mp4` (`0..165.96s` + `stinger_eye` => `~169.38s` / `2:49`, `CÒN 5 NGÀY`)
       - `09-kho-phim/xu-muc-tap02-phan2-ngay3-short.mp4` (`165.96..302.07s` => `~136.11s` / `2:16`, `CÒN 4 NGÀY`)
     - Từ **Tập 03 trở đi**, bắt buộc thiết kế/xuất tách sẵn **2 phần Short (`Phần 1 = Ngày 4`, `Phần 2 = Ngày 5`, mỗi phần `110–170s` < `180s`)**, mỗi phần có `stinger_eye` CTA cuối riêng để YouTube nhận đúng định dạng **Shorts**!
     - Từ **Tập 04, Tập 05 trở đi (chủ xưởng chốt 2026-12-30):** nối thêm **1 tấm ảnh bìa dọc `1080×1920`** ở **cuối cùng của mỗi Short (`0.25s` ≈ `8 frame`, im lặng sau `stinger_eye`)** để chọn làm thumbnail trực tiếp trong app YouTube mà không ảnh hưởng hook `0–2.5s` đầu hay nhịp audio (vẫn đảm bảo tổng `< 180s`).
   - Bám `01-y-tuong/dst-kb/01-dewey-100-ngay-chi-tiet.md`, `02-bronub-100-ngay-chi-tiet.md`, `23-nhip-ngay-dem-va-chuyen-canh-lien-mach.md`.
   - Khóa đúng luật: thanh đáy **`LỄ HỘI ĐÈN MỰC | CÒN 3 NGÀY => CÒN 2 NGÀY`**, đủ `Sáng => Trưa => Chiều => Chạng Vạng => Đêm => Bình Minh` cho từng ngày, `Nồi Nấu Ăn` + `Lửa Trại Đá` + cảnh báo **Đêm Trăng Rằm**.
   - Bắt buộc đi đủ 7 cổng `AGENTS.md` + `skills/xu-muc-25d-production/SKILL.md` và giữ tách biệt `kho-phim-25d/`.
   - **Tái sử dụng mẫu:** `build_ep02_v2_timeline.py` (cache round-robin) + `_B(name)` + `ep02_v2_shots.py` + `render-v3.yml` (`chunks=12`).

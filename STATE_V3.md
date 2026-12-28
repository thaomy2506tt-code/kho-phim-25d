# STATE V3 — XỨ MỰC Tập 01 “Ngày 1 — Bóng Tối Đầu Tiên” (kịch bản v3, 139.70s)

> **File bàn giao / nén ngữ cảnh.** Đọc file này là đủ để làm tiếp, không cần đọc lại lịch sử chat.
> Cập nhật: 2026-12-28 (sau khi sửa S20–S34 + refactor nền đêm). Workdir: `/data/user/0/ai.antigem/files/usr/tmp/opencode/v3work/kho-phim-25d`.

## 0. TÓM TẮT 1 PHÚT
- **Phim:** XỨ MỰC Tập 01 (Shorts 1080×1920, 30 fps, 2.5D skeleton vẽ 100% bằng code pycairo). **Kịch bản v3** do user yêu cầu: mở đầu mới theo ví dụ user, **thuyết minh dày + đọc liên tục gần như không ngắt**, mục đích phim rõ, sửa logic lửa/bóng tối.
- **Đã xong:** 33 dòng TTS v3 (cache mp3), `timeline_v3.py`, `scene_v3.py` đủ 35 shot + HUD/STAT/overlay/render, refactor nền đêm S20–S27 (`_muc_gather_bg`), viết lại S28–S34, sửa S27 cảnh đuốc rơi/tắt lửa, sửa S32 chuyển đêm→hửng sáng, dời thẻ NGÀY 2 sau HUD (134.22s). `engine.py` đã trỏ `scene_v3`, mặc định 4191 frame.
- **Chưa xong:** QA overlay toàn bộ 35 shot (S01–S19 + S35 xem lại), xoá cache full_frames cũ (501 frame) + render 4191 frame, làm audio v3 (139.70s), ghép preview MP4 v3 trong tmp, viết kịch bản v3 đầy đủ vào `02-kich-ban/cho-duyet/`, trình user xin duyệt.
- **Tuyệt đối chưa ghi official** `09-kho-phim/` hay `02-kich-ban/da-duyet/` cho tới khi user duyệt.

## 1. LUẬT & RÀNG BUỘC (không được quên)
- Toàn bộ deliverable **tiếng Việt**; **100% original**, không reuse code/art/data/nhân vật của repo cũ; **không con trỏ chuột** ở bất kỳ khung hình nào.
- **Logic lửa/bóng tối:** lửa còn → bóng đen KHÔNG dám vào, chỉ thò tay vào vùng sáng rồi giật rụt lại (bỏng, bốc khói); **chỉ khi lửa tắt (S27→S28) bóng mới lao vào cắn**. Trước khi lửa tắt TUYỆT ĐỐI không có đòn cắn trừ Máu; mọi vết cắn & Máu tụt chỉ trong S28 (106.32–114.13, 12 nhịp `BITE_TIMES`).
- **2 điểm đã chốt:** nhiệm vụ **2 Cỏ Khô · 2 Cành Khô · 1 Đá Lửa** (giữ tên chuẩn “Cành Khô”, ghi chú “rơm khô”; khi trình duyệt hỏi user có muốn đổi hẳn thành “Rơm Khô” không); thanh đuốc **62% → 31%** (S25) → **0%** (S27).
- **Ngưỡng HUD:** Đói/Mất não/Bị ướt crit ≥ 72% (đỏ + `!`); Máu crit ≤ 35% “NGUY HIỂM”, yếu ≤ 60%; Máu làm tròn LÊN, các chỉ số khác làm tròn XUỐNG.
- **BGM/SFX:** tự sinh 100% original, offline, chuẩn −14 LUFS, true peak ≤ −1 dBFS, MP3 192k.
- **Approval gate:** trước khi ghi official (keyframes/storyboard/MP4 vào `09-kho-phim/`) phải trình preview + kịch bản và xin user duyệt.
- **Mở đầu user ví dụ (đã nằm trong S01–S07):** Vối làm rơi đổ hộp mực → mực chạm chân kéo vào dòng xoáy → thả “cái bụp” xuống thảm cỏ dài, hoa mắt → xoa quanh lượm được sách có dòng chữ → sách hiện nhiệm vụ bắt buộc trước khi trời tối (2 cỏ, 2 rơm/cành, đá lửa có xung quanh bản đồ) → thoại Vối: “Ôi, sao người mình ướt quá vậy nè… lạnh quá!”.
- Feedback user (nguyên văn tinh thần): “mạch chuyện rời rạc, không liên kết, không đọc liên tục, ngắt quãng nhiều, không rõ mục đích”; “hãy sáng tạo và viết thêm nội dung thật dày vào”; “PHIM PHẢI CÓ THUYẾT MINH THẬT KỸ VÀO”; tham chiếu TikTok `https://vt.tiktok.com/ZStYV2xAU/` (chỉ tải được HTML).
- **Official v2.1 đã duyệt trước đó** (19 keyframe, 1680 frame, 56.0s); audio v2.2 (−14.0 LUFS, TP −1.4) đã xong nhưng **official MP4 vẫn mang audio cũ (−15.1 LUFS)** — chưa remux, chờ duyệt; nhắc user cửa duyệt này khi trình v3.

## 2. SỐ LIỆU CHUẨN V3
- `timeline_v3.py`: `TOTAL = 139.70`, `FPS = 30`, `NFRAMES = 4191`, `BOUNDS` (36 mốc, 35 shot), `LINES` (33 dòng), `SHOT_NAMES` (35), `BITE_TIMES` (12).
- Giọng TTS: dẫn chuyện `vi-VN-NamMinhNeural` rate +8% pitch −3Hz volume +5%; câu Vối rate +10% pitch +20Hz volume +15%. Cache 33 mp3: `/data/user/0/ai.antigem/files/usr/tmp/opencode/ttsmeasure/cache/` (key = md5(text|rate|pitch|volume)[:12].mp3; xem `v3gaps.py`).
- Tổng tiếng nói 129.5s / 139.7s phim (khoảng trống chỉ ~10s rải rác, không ngắt quãng dài).
- `BITE_TIMES` = [106.95, 107.55, 108.15, 108.75, 109.35, 109.95, 110.55, 111.15, 111.75, 112.35, 112.95, 113.55]
- `BITE_DMG` = 4.3 (mỗi nhịp trong S28; S28 có 12 nhịp liên tiếp cách 0.6s). `V2.BITE_TIMES` được đồng bộ ở đầu `scene_v3.py` để `_lunge_state`/`bite_kick`/`draw_bite_fx` dùng đúng mốc v3.
- `STAT_TABLE` (nội suy ease_io giữa các mốc, cột doi, nao, uot): 24.35 (0.35,0.14,0.84) · 27.0 (0.50,0.32,0.72) · 29.62 (0.46,0.34,0.62) · 38.28 (0.46,0.42,0.60) · 54.53 (0.56,0.50,0.55) · 59.10 (0.62,0.55,0.50) · 63.88 (0.62,0.58,0.48) · 72.40 (0.66,0.40,0.46) · 76.25 (0.66,0.52,0.45) · 79.57 (0.66,0.55,0.44) · 86.73 (0.70,0.53,0.42) · 92.75 (0.70,0.58,0.40) · 100.18 (0.70,0.61,0.38) · 101.27 (0.70,0.65,0.36) · 106.32 (0.70,0.65,0.34) · 108.50 (0.70,0.70,0.32) · 110.50 (0.70,0.80,0.30) · 113.40 (0.70,0.94,0.28) · 118.26 (0.70,0.86,0.26) · 120.50 (0.70,0.58,0.24) · 124.66 (0.70,0.52,0.22) · 131.33 (0.70,0.36,0.20) · 132.00 (0.72,0.36,0.20) · 133.10 (0.79,0.36,0.19) · 134.50 (0.82,0.36,0.18).
- Máu: `HP_T0=24.35, HP_T1=134.5, HP_DT=0.01`; `STAT_RATES={"uot":5.8,"doi":0.78}` (%/s) + 12×4.3% bite. Đã mô phỏng: Máu 100%→~84.6% cuối đoạn lạnh (ướt ≥72% trong 24.35–26.99), tụt mạnh trong S28 → 33.0% @114.13 → cuối phim ~31.1%; Đói báo đỏ từ 132.0 (72%→82% @134.5); Mất não ≥72% trong [109.09, 119.39]; Bị ướt ≥72% chỉ [24.35, 26.99].
- `mission_at`: None trước 24.35 & sau 54.3; Cỏ Khô 0→1→2 (39.43, 41.57); Cành Khô 0→1→2 (43.85, 44.45); Đá Lửa 0→1 (52.1).
- Durbar “Bó Đuốc” (overlay): 94.45–97.25 (62→31%), 101.5–104.7 (31→0%). Toast “Bó Đuốc”: 56.0–58.0. HUD top+bottom: bật 24.35–134.45 (slide-in 24.35–24.95 / 24.5–25.1; slide-out 134.0–134.45).
- Thẻ NGÀY 2 “MIẾNG ĂN ĐẦU TIÊN”: overlay 134.22–137.20 (alpha ease_out 134.22–134.90, fade 136.84–137.18; scale 0.90→1.0; cy=520) — đặt sau khi HUD trượt ra, khớp nhịp “Ngày hai” (L33 phrase 1.19–1.71 → ~134.15).
- Phụ đề: t<2.2 → y=1640 size 44; 43<t<47 → y=1690 size 52 paper_lt/outline ink; còn lại y=1690 size 46. Mỗi thời điểm chỉ 1 dòng.
- `phase_at`: day <64.4, dusk 64.4–71.0, night ≥71.0. `prog_at`: (24.35,.56)(33.41,.68)(43.27,.80)(59.1,.86)(63.88,.90)(68.11,.96)(71.2,1.0).
- `PAPER_ALPHA` (35 giá trị, index=S01..S35): 0.42,0.40,0.00,0.44,0.44,0.00,0.40,0.00,0.38,0.42,0.42,0.42,0.42,0.42,0.42,0.40,0.38,0.36,0.38,0.38,0.40,0.00,0.38,0.40,0.40,0.00,0.38,0.00,0.00,0.38,0.00,0.38,0.36,0.36,0.00.

### 2.1. 35 SHOT
| # | Shot | Bắt đầu | Kết thúc | Dài |
|---|---|---|---|---|
| S01 | `inkbox_drop` | 0.00 | 5.25 | 5.25 |
| S02 | `tendril_vortex` | 5.25 | 9.42 | 4.17 |
| S03 | `tunnel_fall` | 9.42 | 11.82 | 2.40 |
| S04 | `grass_landing` | 11.82 | 15.09 | 3.27 |
| S05 | `groping_book` | 15.09 | 20.18 | 5.09 |
| S06 | `book_mission` | 20.18 | 24.35 | 4.17 |
| S07 | `voi_wet_cold` | 24.35 | 29.62 | 5.27 |
| S08 | `rule_card` | 29.62 | 33.41 | 3.79 |
| S09 | `festival_book` | 33.41 | 38.28 | 4.87 |
| S10 | `pick_grass1` | 38.28 | 40.73 | 2.45 |
| S11 | `pick_grass2` | 40.73 | 43.27 | 2.54 |
| S12 | `twigs_reach` | 43.27 | 44.86 | 1.59 |
| S13 | `tho_muc` | 44.86 | 49.32 | 4.46 |
| S14 | `flint_pick` | 49.32 | 54.53 | 5.21 |
| S15 | `craft_card` | 54.53 | 59.10 | 4.57 |
| S16 | `ignite` | 59.10 | 63.88 | 4.78 |
| S17 | `dusk3` | 63.88 | 68.11 | 4.23 |
| S18 | `night_falls` | 68.11 | 72.40 | 4.29 |
| S19 | `bong_doi_rises` | 72.40 | 76.25 | 3.85 |
| S20 | `bong_muc_gather` | 76.25 | 79.57 | 3.32 |
| S21 | `hand_burn` | 79.57 | 85.68 | 6.11 |
| S22 | `chung_ko_dam_vao` | 85.68 | 86.73 | 1.05 |
| S23 | `rule_probe` | 86.73 | 92.20 | 5.47 |
| S24 | `tranh_ra` | 92.20 | 92.75 | 0.55 |
| S25 | `torch_drains` | 92.75 | 100.18 | 7.43 |
| S26 | `lua_oi_dung_tat` | 100.18 | 101.27 | 1.09 |
| S27 | `trip_torch_drops` | 101.27 | 106.32 | 5.05 |
| S28 | `darkness_bites` | 106.32 | 114.13 | 7.81 |
| S29 | `flint_strike` | 114.13 | 118.26 | 4.13 |
| S30 | `relight_burst` | 118.26 | 123.25 | 4.99 |
| S31 | `lan_nay` | 123.25 | 124.66 | 1.41 |
| S32 | `till_dawn` | 124.66 | 131.33 | 6.67 |
| S33 | `ngay_mai_eat` | 131.33 | 132.94 | 1.61 |
| S34 | `day2_card` | 132.94 | 137.20 | 4.26 |
| S35 | `stinger_eye` | 137.20 | 139.70 | 2.50 |

### 2.2. 33 DÒNG “CHỮ NÓI” (N = dẫn chuyện, V = Vối; thời gian tuyệt đối, giây)
| # | Role | Bắt đầu | Kết thúc | Lời |
|---|---|---|---|---|
| L01 | N | 0.00 | 5.09 | Chuyện bắt đầu vào một buổi chiều rất bình thường: Vối vô tình làm đổ hộp mực. Nhưng thứ mực ấy… không hề bình thường. |
| L02 | N | 5.25 | 9.26 | Nó trườn tới, quấn chặt lấy cổ chân, rồi kéo cậu ngã nhào vào một dòng xoáy đen kịt. |
| L03 | N | 9.42 | 14.91 | Vối bị hút xuyên qua bóng tối, rồi thả rơi cái bụp xuống một thảm cỏ dài. Hoa mắt, chóng mặt, trời đã ngả về chiều. |
| L04 | N | 15.11 | 20.02 | Vối xoa xoa xung quanh, tay chạm phải một quyển sách cũ. Vừa mở ra, những dòng chữ tự hiện lên: |
| L05 | N | 20.18 | 24.13 | Trước khi trời tối, hãy tìm đủ hai Cỏ Khô, hai Cành Khô và một Đá Lửa quanh bản đồ. |
| L06 | V | 24.35 | 26.46 | Ôi, sao người mình ướt quá vậy nè… lạnh quá! |
| L07 | N | 26.62 | 33.19 | Cậu ướt sũng, lạnh cóng, bụng cồn cào. Quyển sách chỉ giục một việc: gom đủ nguyên liệu, làm thành bó đuốc, trước khi mặt trời tắt hẳn. |
| L08 | N | 33.41 | 38.06 | Còn sáu ngày nữa là Lễ hội Đèn Mực. Nhưng muốn tới được đó, trước tiên cậu phải sống sót qua đêm nay. |
| L09 | N | 38.28 | 43.11 | Không chần chừ, cậu lao đi tìm nguyên liệu. Hai bụi Cỏ Khô nằm ngay ven lối mòn, nhặt một hồi là đủ. |
| L10 | N | 43.27 | 44.76 | Vừa chạm vào Cành Khô thứ hai… |
| L11 | V | 44.86 | 45.49 | Á! Thỏ Mực! |
| L12 | N | 45.57 | 49.14 | …thì một con Thỏ Mực nhảy vọt ra. Ở Xứ Mực, đến thỏ cũng biết hù người. |
| L13 | N | 49.32 | 54.33 | Còn thiếu mỗi Đá Lửa. Vối lục quanh mỏm đá, nhặt được viên đá xám — tách! Tia lửa bật ra trong tay. |
| L14 | N | 54.53 | 58.90 | Quyển sách lật trang: Cỏ Khô, Cành Khô xếp thành Bó Đuốc. Cộp! Trên tay Vối đã có một bó đuốc. |
| L15 | N | 59.10 | 63.17 | Cậu quẹt đá lửa. Tách! Tách! Ngọn lửa cam bùng lên, thắp sáng cả vùng đồng cỏ. |
| L16 | V | 63.31 | 63.70 | Cháy rồi! |
| L17 | N | 63.88 | 67.93 | Nhưng niềm vui chẳng kéo dài được bao lâu, vì ở Xứ Mực, chạng vạng chỉ kéo dài đúng ba nhịp. |
| L18 | N | 68.11 | 72.22 | Một… hai… ba. Hết nhịp thứ ba, mặt trời tắt hẳn, màn đêm ập xuống như mực đổ. |
| L19 | N | 72.40 | 79.39 | Và mực thì sống dậy. Bóng Đói trồi lên từ vũng mực, cao gầy, hai tay dài như nét bút lông. Lũ Bóng Mực bò tới, tụ quanh rìa vòng sáng. |
| L20 | N | 79.57 | 85.54 | Nhưng kìa! Một bàn tay đen thò vào vùng sáng. Xèo! Nó giật bắn trở ra, bốc khói. Thì ra ánh lửa làm chúng bỏng. |
| L21 | V | 85.68 | 86.61 | Chúng… không dám vào? |
| L22 | N | 86.73 | 92.10 | Đúng vậy. Lửa còn, bóng tối chỉ dám thò tay vào thăm dò rồi rụt lại. Chỉ khi lửa tắt, chúng mới dám lao vào. |
| L23 | V | 92.20 | 92.59 | Tránh ra! |
| L24 | N | 92.75 | 100.04 | Nhưng bó đuốc cháy mãi cũng cạn. Thanh lửa tụt từ sáu mươi hai phần trăm xuống còn ba mươi mốt. Vòng sáng co lại, bàn tay đen thò vào ngày một sâu hơn. |
| L25 | V | 100.18 | 101.11 | Lửa ơi, đừng tắt…! |
| L26 | N | 101.27 | 106.14 | Vối lùi bước, vấp phải hòn đá, bó đuốc tuột khỏi tay rơi tõm vào vũng mực. Xèo! Ngọn lửa tắt ngấm. |
| L27 | N | 106.32 | 113.95 | Không còn ánh sáng, chúng lao vào như điên. Bóng Mực cắn xé tứ phía, Máu Vối tụt không phanh, Mất não vọt lên đỏ rực — hàng trăm con mắt trắng mở ra trong mực. |
| L28 | N | 114.13 | 118.10 | Trong cơn hỗn loạn, tay Vối quờ trúng viên đá lửa. Cậu nghiến răng, quẹt mạnh — tách! |
| L29 | N | 118.26 | 123.11 | Ngọn lửa bùng lên, vòng sáng nổ tung. Lũ bóng đen rú lên, rụt tay lại, tan thành mực loãng. |
| L30 | V | 123.25 | 124.50 | Lần này… lửa sẽ không tắt! |
| L31 | N | 124.66 | 131.15 | Đêm đầu tiên ở Xứ Mực, Vối học được luật số một: lửa còn, người còn. Cậu ôm chặt đuốc, đứng giữa vòng sáng cho tới khi trời hửng. |
| L32 | V | 131.33 | 132.80 | Ngày mai… phải kiếm gì để ăn. |
| L33 | N | 132.96 | 136.75 | Bụng cậu đã đói đến mức báo đỏ. Ngày hai — Miếng ăn đầu tiên — bắt đầu. |

## 3. FILE & ĐƯỜNG DẪN
- **Workdir v3 (làm việc):** `/data/user/0/ai.antigem/files/usr/tmp/opencode/v3work/kho-phim-25d/`
  - `07-render/scene_v3.py` (~2470 dòng, nguồn chính: 35 shot + HUD/STAT/overlay/render).
  - `07-render/timeline_v3.py` (nguồn sự thật thời gian).
  - `07-render/scene.py` (v2 gốc — nguồn helper: `WORLD, RIG, BONG, draw_flame, draw_eyes, draw_muc, BONG.draw, night_light, ink_puddle, draw_growl*, _lunge_state, _zoom_pt, begin_zoom/end_zoom, vignette, bite_kick, bite_last, s19 as s19_v2`; scene_v3 import từ đây, KHÔNG sửa scene.py).
  - `07-render/engine.py` **(đã sửa: import scene_v3, mặc định 4191 frame, 8 workers)**.
  - `07-render/t_v3.py` (test 1 shot, KHÔNG overlay/paper), `07-render/t_v3p.py` (test nhiều frame song song 6 proc), `_s20_27.txt`, `_s28_34.txt` (bản nháp block đã splice — có thể bỏ).
  - `07-render/cache/full_frames/` đang có **501 frame CŨ (f_0000..0500, 16:25 — từ trước khi sửa S20+)** → **PHẢI XOÁ trước khi render lại**.
  - `03-nhan-vat/`, `04-props/` (`props_v3.py`, `hud.py`), `05-bo-canh/` (bản sao từ official).
  - `08-am-thanh/`: mới có `build_audio.py, build_mix.py, compose_bgm.py, sfx_bestiary.py, ttslib.py, soundfonts/` (bản v2, TOTAL=56.0) — **chưa có** music/sfx/stems/clips của v3; cần chép/sinh lại và sửa TOTAL=139.70.
  - `02-kich-ban/cho-duyet/` trống — nơi ghi kịch bản v3 xin duyệt.
- **Official (nguồn):** `/data/user/0/ai.antigem/files/home/projects/antigravity-repos/kho-phim-25d/` — nguyên vẹn v2.1: `09-kho-phim/xu-muc-tap01-ngay1-bong-toi-dau-tien.mp4` (56.0s, audio cũ −15.1 LUFS), `08-am-thanh/` đủ music/sfx/stems v2.2, `README.md` trạng thái v2.
- **Tmp phụ:** `/data/user/0/ai.antigem/files/usr/tmp/opencode/`:
  - `ttsmeasure/cache/` 33 mp3 v3; `v3_final_lines.json` (33 dòng text cuối); `v3gaps.py` (in cụm từ + timing từng dòng TTS: `python3 v3gaps.py 10 12 ...`).
  - `v3frames/` ảnh PNG frame test; `montage.py` (`python3 montage.py out.jpg img1 img2 ...` → lưới 3 cột); montage QA: `v3_m_s25n.jpg, v3_m_s27m.jpg, v3_m_s28m.jpg, v3_m_s30.jpg, v3_m_s32_34.jpg, v3_m_s32chk.jpg`.
  - `v3work/kho-phim-25d/STATE_V3.md` (file này).
- **Skill lưu lại:** `kho-phim-25d/skills/xu-muc-25d-production/SKILL.md` (official repo, skill riêng của xưởng) + bản sao trong `v3work/kho-phim-25d/skills/xu-muc-25d-production/SKILL.md`.

## 4. ĐÃ HOÀN THÀNH & ĐÃ SỬA (đợt này)
1. **Refactor nền đêm S20–S27:** tách `s20_bong_muc_gather` thành `_muc_gather_bg(ctx, lt, t, crawlers="pre"|"all")` + `_muc_crawler` + `_torch_sprite`. Nền gồm: `begin_zoom(1.03)` + WORLD + grade night + boulder + dry_grass + vũng mực & Bóng Đói (348,1196) + 5 Bóng Mực (đã bò tới). **KHÔNG** vẽ Vối/đuốc/lửa/night_light; mỗi shot S20–S27 tự vẽ Vối + flame + night_light của mình (hết trùng Vối/đuốc/durbar). S20 giữ nguyên bố cục (pre crawlers → Vối → end_zoom → flame → post crawlers → night_light).
2. **S25:** bỏ durbar vẽ trong shot (overlay vẽ 94.45–97.25); Vối lùi 610→450 (`vx0 = 610 - 90*back1 - 70*back2`), facing=1; pebble tại (580,1312); giữ 2 Bóng Mực đuổi + đôi mắt lớn (790,700).
3. **S26:** nền refactor; `holes_r=286`, flame lit=0.22 size .86 (vòng sáng khớp S25→S27, không nhảy lên 520).
4. **S27 viết lại:** Vối facing=1 lùi 700→598; hòn đá (580,1312); vũng mực (532,1322) r=94; trip lt 0.78–1.22; cầm đuốc lt<1.42 → tuột tay 1.42, bay xoay rơi `_torch_sprite` 1.42–2.42 (bóng đèn 252→44) → chìm 2.42+ (lửa tắt, đêm phủ kín, `night_light` holes_r 44→7, vẽ sprite + puddle + splash SAU lớp tối) → splash 2.36–3.02 → “XÈO!” + sizzle 3.30–3.90 → smoke 3.45–4.75. Overlay durbar 101.5–104.7 (31→0). Đã sửa lỗi sprite bị lớp tối che (đảo thứ tự: night_light trước, sprite/splash/XÈO/smoke sau).
5. **S28:** bỏ mắt khổng lồ đè Vối; `_ink_dark_bg`; `glow_eyes_cluster(k=ease_io(seg(lt,0.7,5.4)), n=150, exclude=(700,1230,205))` vẽ trước rồi big eyes (790,700,size 130) đè lên trên; 4 Bóng Mực scale 2.38/2.22/2.05/2.15 tại (336,1288)(1010,1318)(488,1000)(892,1470) + `draw_bite_fx` theo `BITE_TIMES`; lt>6.45 hiện boulder (540,1358)+flint (652,1256) + sparkle; Vối tại (700,1272) s=3.9 item=None.
6. **S29:** nền `_ink_dark_bg`; Vối quỳ quờ flint (652,1256), ST=1.20 “TÁCH!” + `_sparks` + sizzle; **đã sửa: glow/sparkle của flint chỉ vẽ khi `lt <= ST+0.55` (đã picked thì tắt)**; rise 1.75–2.45 cầm `torch_unlit`, lửa bén bằng `PR.flame`; eye cluster mờ dần; big eyes.
7. **S30:** giữ nguyên (đã xem 0.4–4.5: ổn) — lửa bùng, 2 vòng sáng, night_light mở rộng, Bóng Đói + 5 crawlers rú/rụt/tan (dissolve), puddles còn lại; S31 “Lần này… lửa sẽ không tắt!” ổn.
8. **S32:** nền WORLD + grade night→dusk, Vối ôm đuốc; **sửa chuyển cảnh hửng sáng:** `hole_r = 520 + 860*ease_out(seg(lt,4.20,5.85))` + `night_light(amount=nk)` (vòng sáng loang rộng dần thay vì mảng đen xé ở đỉnh); đã xem 0.8/2.2/4.4/5.0–5.6/5.8/6.4: tốt.
9. **S33/S34:** bình minh (WORLD + dusk 0.42 + glow ấm); S33 Vối ngồi ôm bụng + growl “ọc ọc”; S34 đứng dậy nhìn quanh (lookL/lookR) → bước đi trái 44px, growl; **overlay thẻ NGÀY 2 dời sang 134.22–137.20 cy=520** (trước đây bật 132.94 đè HUD).
10. **S35:** `s19_v2` (giọt mực trắng → mắt cuối) giữ nguyên.
11. **engine.py:** đã trỏ `scene_v3`, mặc định 4191 frame.

### QA đã xem (t_v3 — KHÔNG overlay/paper)
- S20–S24 (s20 0.6/2.4, s21 2.3, s23 1.0, s24 0.15): ổn, hết trùng Vối.
- S25 (1.6/2.5/3.6/6.5), S26 (0.5), S27 (1.0/1.7/2.2/2.6/2.8/3.5): ổn sau khi đảo thứ tự lớp tối.
- S28 (0.4/3.2/5.5/7.2), S29 (1.35/2.2/3.2): ổn.
- S30 (0.4/1.2/2.2/3.3/4.5), S31 (0.4/1.0), S32 (0.8/2.2/4.4/5.0–5.6/5.8/6.4), S33 (0.3/0.9), S34 (0.3/1.6/2.9): ổn.
- S01–S16: checkpoint trước xác nhận OK (nên xem lại nhanh 1–2 frame/shot khi QA overlay); **S17, S18, S19, S35 chưa xem lại trong đợt này** (S35 dùng s19_v2).

## 5. VIỆC CÒN LẠI (làm theo thứ tự)
1. **QA overlay toàn bộ 35 shot:** viết script nhỏ gọi `scene_v3.render_frame_png(path, t)` tại 2–3 mốc/shot (có paper + HUD + phụ đề + durbar + card + hit_fx) → montage xem bằng mắt. Kiểm tra: phụ đề 33 dòng hiện đúng/không đè HUD-banner; HUD slide-in/out; durbar 62→31 (94.45–97.25) & 31→0 (101.5–104.7) chỉ 1 thanh; toast “Bó Đuốc” 56–58; thẻ NGÀY 2 chỉ hiện sau 134.22 (đúng nhịp “Ngày hai”), nằm gọn, không đè nhân vật; crit đỏ+`!`: ướt 24.35–26.99, mất não 109.1–119.4, đói từ 132.0; máu ≤35% đỏ; không con trỏ chuột; chữ tiếng Việt hiển thị đúng font (BeVietnamPro/PatrickHand/Playfair/DancingScript).
2. **Render full:** `rm -f 07-render/cache/full_frames/*.png` (bỏ 501 frame cũ) → `cd 07-render && python3 engine.py cache/full_frames 4191` (8 workers; ~15–30 phút nếu máy rảnh; trước đây load máy ~20 do app khác). Kiểm tra đủ 4191 file, không FAIL, frame 0 & 4190 hợp lệ.
3. **Audio v3 (139.70s) trong workdir `08-am-thanh/`:**
   - Sửa `build_audio.py`: TOTAL=139.70; nguồn 33 mp3 TTS đã có trong `ttsmeasure/cache/` (key md5; role N/V → đúng rate/pitch/volume; có thể bỏ bước gọi mạng, chỉ decode + đặt theo `LINES` t0, fade ngắn, trộn ra `narration.mp3` + `clips/line_XX.mp3` + `narration_timing.json`). Đã có sẵn 33 mp3 nên KHÔNG cần mạng.
   - `compose_bgm.py`/`sfx_bestiary.py`: sinh/ghép BGM + SFX cho 139.70s (chép thư viện music/sfx/stems v2.2 từ official sang làm vốn hoặc sinh lại; cần cue: BỤP S04, TÁCH S14/S16/S29, XÈO S21/S27, tick đồng hồ S17 (66.6/67.2/67.8) & S18 (68.35/68.95/69.55), 12 nhịp cắn `BITE_TIMES` 106.95–113.55, tiếng đuốc rơi/splash 103.6, hửng sáng S32 ~128.9–130.5, growl S33/S34, whisper/ambience đêm…).
   - `build_mix.py`: DUR/TOTAL=139.70; master −14 LUFS, TP ≤ −1.2 dBFS; stems voice/music/sfx/bestiary/ambience; QA bằng ffmpeg ebur128 (mẫu v2: `master.wav` 48k stereo).
4. **Ghép preview MP4 v3 trong tmp** (chưa ghi official): 4191 frame + master audio → H.264 High CRF18 yuv420p 30fps + AAC 192k 48k stereo +faststart; kiểm tra ffprobe: dur ~139.70s, 4191 frame, 1080×1920; đặt tên rõ `xu-muc-tap01-v3-preview.mp4` trong tmp (vd `/data/user/0/ai.antigem/files/usr/tmp/opencode/v3_preview/`).
5. **Viết kịch bản v3 đầy đủ** → `02-kich-ban/cho-duyet/tap-01-v3-ke-chuyen.md`: mục đích phim (rõ), luật lửa/bóng tối, nhân vật, bảng 35 shot (thời gian/hình/lời kể/HUD-âm thanh), 33 dòng LINES (N/V), bảng STAT + ngưỡng, `BITE_TIMES`, bảng durbar, ghi chú “Cành Khô (rơm khô)”, lý do thời lượng 139.7s, khác biệt v2.1 → v3.
6. **Trình user:** kịch bản v3 + preview MP4 v3 (đường dẫn tmp), xin duyệt trước khi ghi official `09-kho-phim/` (MP4 v3, 35 keyframe, storyboard, cập nhật README, `02-kich-ban/da-duyet/`). Hỏi user: (a) giữ “Cành Khô” hay đổi hẳn “Rơm Khô”; (b) đồng ý độ dài 139.7s không; (c) nhắc cửa duyệt remux audio v2.2 vào MP4 v2.1 official (vẫn đang −15.1 LUFS) — có làm hay thay luôn bằng v3.

## 6. GOTCHAS KỸ THUẬT
- `night_light(...)` vẽ lớp mực tối LÊN TRÊN mọi thứ đã vẽ trước đó (chỉ chừa lỗ tròn quanh `tip`). → Mọi thứ cần hiện trên lớp tối (sprite đuốc rơi, splash, XÈO, smoke, Bóng Đói/crawlers tan ở S30, mắt lớn ở S25) phải vẽ SAU `night_light`. Ngược lại Vối/đuốc phải vẽ TRƯỚC + `end_zoom` rồi mới `draw_flame` + `night_light` (như S20–S27).
- `s20_bong_muc_gather` giờ = `_muc_gather_bg(pre)` + Vối + flame + post crawlers + night_light. Các shot khác chỉ gọi `_muc_gather_bg(ctx, min(lt,3.32), t, crawlers="all")`; helper đã gồm `begin_zoom(1.03,540,1080)` nên shot KHÔNG được gọi thêm `begin_zoom`, và vẫn gọi đúng MỘT `end_zoom(ctx)` sau `RIG.draw`.
- Toạ độ trong `begin_zoom`: vẽ world trong zoom; `anchors[...]` của `RIG.draw` là toạ độ thiết bị (đã áp zoom) → dùng trực tiếp cho `draw_flame`/`night_light`/glow; còn vẽ sprite sau `end_zoom` thì tự đổi bằng `_zoom_pt(wx, wy, 1.03, 540, 1080)`.
- `_torch_sprite(ctx, x, y, ang, lit, t, s)`: cán `umber`, đầu `umber_lt`/`ink_soft`, lửa ở đầu `(x+sin(ang)*38s, y-cos(ang)*38s)`.
- `scene_v3.py` đặt `V2.BITE_TIMES = TL.BITE_TIMES; V2.BITE_DMG = 4.3` ở đầu file → mọi helper import từ `scene` dùng đúng nhịp v3. Khi `t_v3.py`/`t_v3p.py` import scene_v3, điều này tự áp dụng.
- `t_v3.py`/`t_v3p.py` KHÔNG vẽ overlay/paper/hit_fx (chỉ gọi thẳng hàm shot). Muốn test HUD/phụ đề/thẻ phải gọi `scene_v3.render_frame_png` hoặc `render(ctx, t)`.
- `HUD.draw_next_card(ctx, alpha, day=2, title="MIẾNG ĂN ĐẦU TIÊN", scale, cy)` vẽ vệt mực ±620×±196 quanh (540,cy). Thẻ nằm trong `draw_overlays` (134.22–137.20).
- `_ink_dark_bg(ctx, c=(0.045,0.040,0.056))` tô nền tối đặc (S28/S29/S31…); S30/S32 dùng WORLD + `V2.grade(ctx,"night",1.0)`.
- `PV3.glow_eyes_cluster(ctx, t, k, n, seed, region=(60,520,1020,1180), exclude=(cx,cy,r), alpha)`: `k=1` là mở hết; `exclude` chỉ nhận 1 hình tròn. Trong S28 `exclude=(700,1230,205)`.
- `PR.draw_ink_layer` cần `push_group()` + `pop_group_to_source(); ctx.paint()` — chỉ gọi qua `night_light` (đã bọc sẵn).
- `V2.grade(ctx, "dusk"|"night", k)`; `grade` chỉ đổi tông sau khi WORLD.draw. S33/S34 dùng WORLD cam (190,84) + `V2.grade(ctx,"dusk",0.42)` + glow ấm = bình minh.
- Trước đây có lỗi treo/chậm bất thường vài frame (cache font/paper lần đầu, máy load cao) — không phải lỗi code; chạy lại bình thường. Render song song bằng `t_v3p.py` (Pool 6).
- Đừng để `draw_eyes(540,1305,size=150)` trong S28 (lỗi cũ đã bỏ). Đôi mắt lớn Xứ Mực motif chuẩn: `(790,700), size=130, slant=0.2, seed=77, gap=1.02`.
- Khi sửa `scene_v3.py`: file lớn (~131KB) → dùng script python thay thế chuỗi chính xác + `ast.parse` kiểm tra; tránh ghi đè toàn bộ. `t_v3p.py` nhận tham số dạng `"shotname lt1 lt2 ..."`.

## 7. LỆNH NHANH
```bash
cd /data/user/0/ai.antigem/files/usr/tmp/opencode/v3work/kho-phim-25d/07-render
python3 t_v3p.py "s28_darkness_bites 0.4 3.2 5.5 7.2" "s32_till_dawn 5.0 5.4 5.8"
python3 -c "import ast; ast.parse(open('scene_v3.py',encoding='utf-8').read()); print('syntax ok')"
# full render (nhớ xoá cache cũ trước):
rm -f cache/full_frames/*.png && python3 engine.py cache/full_frames 4191
# đo audio:
ffmpeg -hide_banner -i master.wav -af ebur128=peak=true -f null - 2>&1 | tail -12
# ghép preview:
ffmpeg -y -framerate 30 -i cache/full_frames/f_%04d.png -i ../../08-am-thanh/master.wav -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest preview_v3.mp4
```

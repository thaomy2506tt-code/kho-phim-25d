---
name: xu-muc-25d-production
description: Quy trình sản xuất phim ngắn 2.5D "XỨ MỰC" (Shorts 1080x1920, 30fps, 100% code-drawn pycairo + TTS + BGM/SFX tự sinh) trong kho `kho-phim-25d`. Dùng khi viết/sửa kịch bản, thêm/sửa shot trong scene, làm HUD/chỉ số, lồng tiếng, trộn âm, render frame/MP4, QA và trình duyệt phim.
---

# Xứ Mực 2.5D — Kỹ năng sản xuất (xưởng `kho-phim-25d`)

## 1. Luật cứng của xưởng (không được vi phạm)
- **100% original**: không reuse code/art/data/nhân vật/tên gọi của repo khác; chỉ lấy cảm hứng phong cách (sinh tồn kiểu DST).
- **Góc nhìn người mới của Vối (chuyển thể từ tài liệu pro-player)**:
  - **Nhịp chuẩn series: 2 ngày trong game = 1 tập**, **không giới hạn cứng số giây hay số shot** — **bám sát cốt truyện & diễn biến thực tế theo ngày trong 2 video YouTube người chơi (`DEWEY` & `BroNub`, tổng hợp tại `01-y-tuong/dst-100-ngay-phan-tich.md`)**, chỉ chuyển hóa sang hình ảnh/tên gọi Xứ Mực + Sổ Tay.
  - **Khung 4 bước chuẩn mỗi tập:**
    1. **Sổ tay nhiệm vụ người mới:** Sổ tay lật trang giao việc mới và cảnh báo trước mùa mới / sự kiện sắp xảy ra (Trăng Rằm, Đông, Xuân, Hè...).
    2. **Diễn biến & Độ bền đạo cụ:** Mọi công cụ (rìu, đuốc, cuốc, xẻng, giáp...) đều có **độ bền/thời gian dùng** (dùng lâu sẽ gãy/cạn → phải **chế tạo lại nhiều lần**); Vối phải **tìm kiếm tài nguyên liên tục** để vừa sống qua ngày vừa chuẩn bị cho mùa/sự kiện sắp tới.
    3. **Cao trào tùy tập:** Không rập khuôn — **có tập bình yên** (dựng căn cứ, trồng trọt, tích trữ), **có tập gần chết rồi vượt qua** (đói, quái săn, biến cố thời tiết, boss).
    4. **Kết mở & CTA:** Bật thẻ ngày tiếp theo + cảnh báo tập sau → tối dần → giọt mực rơi → con mắt + nụ cười quỷ mị + *"Theo dõi để xem tập tiếp nhé"*.
  - Tuyệt đối **không** để Vối chơi kiểu pro-player/speedrun (không biết sẵn công thức, không tự nhiên đi đập Nhà Heo hay farm Ngựa Máy ngay ngày 1–3).
  - Mọi đạo cụ/kỹ năng mới tham khảo từ DST phải đặt vào **tình huống Vối gặp lần đầu**: bỡ ngỡ → đụng biến cố/nguy hiểm đẩy lên **cao trào** → **Sổ Tay / Quyển Sách** tự lật trang hiện chữ + công thức hướng dẫn → Vối tự tay làm được lần đầu tiên trong gang tấc.
- **Deliverable tiếng Việt**; thoại/ phụ đề có dấu đầy đủ, font hỗ trợ tiếng Việt: BeVietnamPro (SANS/BLACK), PatrickHand (HAND2), DancingScript (HAND), PlayfairDisplay (SERIF) trong `07-render/fonts/`.
- **Không con trỏ chuột** ở bất kỳ khung hình nào.
- **Logic lửa/bóng tối**: lửa còn → bóng đen không dám vào, chỉ thò tay vào vùng sáng rồi rụt lại vì bỏng (XÈO!); **chỉ khi lửa tắt** bóng mới lao vào cắn & Máu mới tụt. Không có đòn cắn nào ngoài cửa sổ lửa tắt.
- **Ngưỡng HUD (từ Tập 02 trở đi)**: Đói/Bụng (`dir="down"`, chuẩn DST): **< 30% là báo động đỏ + `!`** (ăn vào hồi lên); Máu crit ≤ 35% “NGUY HIỂM”, yếu ≤ 60%; Mất não / Bị ướt crit ≥ 72% (đỏ + `!`). Máu làm tròn LÊN, chỉ số khác làm tròn XUỐNG.
- **Nhiệm vụ Sổ Tay**: luôn giao **từng công việc cụ thể** (vd *"Tạo Rìu Đá"*, *"Tạo Ba Lô Cỏ"*, *"Dựng Máy Khoa Học"*), không ghi chung chung theo ngày.
- **Âm thanh**: 100% tự sinh offline; master −14 LUFS, true peak ≤ −1 dBFS, xuất MP3 192 kbps. Nhạc nền giữ `BGM_RMS_PRE_DB = -17.5`, `DUCK_MUSIC = 0.35`, `DYN_SEP_DB = 8.0` để nghe rõ không khí mà không lấn giọng đọc.
- **Approval gate**: mọi thứ vào `09-kho-phim/`, `02-kich-ban/da-duyet/`, keyframe/storyboard official phải được user duyệt trước. Làm nháp trong workdir hoặc tmp, trình preview + kịch bản, xin duyệt, rồi mới ghi official.

## 2. Cấu trúc kho & nguồn sự thật
```
kho-phim-25d/
  02-kich-ban/{cho-duyet,da-duyet}/   kịch bản (v2.1 đã duyệt; v3 đang ở cho-duyet)
  03-nhan-vat/  voi.py, bong_doi.py, bong_muc.py, mat_lon.py, tho_muc.py
  04-props/     props.py, props_v3.py, hud.py (STAT_LIMIT=.72, MAU_LIMIT=.35)
  05-bo-canh/   bo_canh.py (WORLD, grade day/dusk/night)
  07-render/    inkcore.py, scene.py (v2 gốc), scene_v3.py (v3), timeline_v3.py, engine.py
  08-am-thanh/  build_audio.py, compose_bgm.py, sfx_bestiary.py, build_mix.py, ttslib.py, soundfonts/
  09-kho-phim/  MP4 chính thức (chỉ ghi sau duyệt)
  skills/       skills nhập từ GitHub + skill xưởng này
```
- **Nguồn sự thật GitHub & Workdir**:
  - Repo chính: `kho-phim-25d/` (đã gắn GitHub Actions `.github/workflows/render-v3.yml` — **luôn đẩy render nặng lên GitHub Actions**, không render full 4000+ frame trên điện thoại).
  - Workdir nháp (nếu cần test cục bộ): `TMPDIR` / `07-render/cache/`.
- **Nguồn thời gian duy nhất**: `07-render/timeline_v3.py` (`TOTAL`, `FPS=30`, `NFRAMES`, `BOUNDS`, `LINES`, `SHOT_NAMES`, `BITE_TIMES`). Mọi thứ khác (scene, audio, phụ đề, HUD) phải đọc từ đây, không hardcode lệch.
- **TTS cache offline**: `08-am-thanh/tts_cache/<md5(text|rate|pitch|volume)[:12]>.mp3` (commit vào Git để GitHub Actions chạy 100% offline, không phụ thuộc mạng). `ttslib.py` tự đọc `TTS_CACHE_DIR` hoặc `08-am-thanh/tts_cache/`.
- **Khung kết chuẩn (Stinger + CTA)**: shot cuối (`S35` `stinger_eye`) luôn giữ nhịp chuyển tối → giọt mực/nước rơi → con mắt + nụ cười quỷ mị → thoại + phụ đề CTA (*"Theo dõi để xem tập tiếp nhé"*).

## 3. Quy trình làm 1 tập (theo thứ tự)
1. **Kịch bản**: viết dày, liền mạch; mỗi dòng “chữ nói” có role `N` (dẫn chuyện `vi-VN-NamMinhNeural` rate +8% pitch −3Hz vol +5%) hoặc `V` (Vối, rate +10% pitch +20Hz vol +15%); giữ nhịp đọc liên tục (khoảng trống giữa các dòng ngắn, tránh ngắt quãng dài).
2. **TTS + đo thời lượng thật**: sinh từng dòng, đo độ dài bằng ffmpeg decode (48k mono int16), cắt khoảng lặng đầu/cuối chuẩn; dựng `timeline_v3.py` với `LINES=[(t0,t1,text)]` bám sát thời lượng thật + đệm chuyển cảnh ngắn; `BOUNDS` chia shot bao trọn lời.
3. **Scene**: `scene_v3.py` gồm 35 hàm `sNN_*` (S01..S35), mỗi hàm `(ctx, lt, dur, t)`; `SHOTS` list đúng thứ tự; `render(ctx, t)` dispatch `shot_at(t)` → shot vẽ → `apply_paper` → `draw_hit_fx` → vignette → `draw_overlays`.
4. **HUD/overlay**: phụ đề **chỉ hiện 3–5 chữ mỗi lần** (dùng `_sub_chunk` chia đều theo độ dài cụm trong `[t0, t1]`, không dồn cả câu dài che khung hình), top bar + bottom banner, durbar, toast, thẻ ngày, hit_fx.
5. **QA ảnh**: render frame test bằng `t_v3p.py` (không overlay/paper) hoặc `scene_v3.render_frame_png` (có overlay + paper) → ghép montage `montage.py` → xem bằng mắt từng shot (bố cục, chữ, ánh sáng, không trùng nhân vật, không lỗi lớp). **Luôn QA bằng frame có overlay trước khi render full.**
6. **Test cục bộ theo phần nhỏ & Render full trên GitHub Actions**:
   - **Không** render full 4000+ frame trên điện thoại. Chỉ test 1 shot hoặc vài frame bằng `python3 07-render/engine.py --shot <s35|stinger_eye> --out <tmp>` hoặc `--start <f0> --end <f1>`.
   - Commit code + `08-am-thanh/tts_cache/*.mp3` → `git push origin main` → chạy `gh workflow run render-v3.yml` (workflow tự chia **4–6 chunk song song**, ghép audio `master.wav` và xuất 1 file `.mp4` trong **Artifacts**).
   - Khi sửa 1 đoạn nhỏ (vd `S35`), có thể test nhanh trên GitHub Actions bằng input `shot` / `frame_start`–`frame_end` trước khi chạy full.
7. **Audio**: `build_audio.py` (TOTAL, 33 dòng → `clips/line_XX.mp3`, `narration.mp3`, `narration_timing.json`) → `compose_bgm.py` (BGM MIDI + FluidSynth + GeneralUser-GS.sf2, offline) → `sfx_bestiary.py` (SFX quái/đuốc/lửa) → `build_mix.py` (48 kHz stereo, dynamic EQ băng tiếng nói, duck theo giọng, master −14 LUFS, TP ≤ −1.2 dBFS, stems + cue_sheet.json). QA loudness bằng `ffmpeg -i master.wav -af ebur128=peak=true -f null -`.
8. **Preview + trình duyệt**: ghép MP4 nháp trong tmp (H.264 CRF18 yuv420p 30fps + AAC 192k 48k +faststart); viết kịch bản đầy đủ vào `02-kich-ban/cho-duyet/`; trình user đường dẫn + câu hỏi cần chốt; chờ duyệt.
9. **Ghi official (sau duyệt)**: MP4 vào `09-kho-phim/`, keyframe `06-shotlist/frames/`, storyboard, copy kịch bản sang `da-duyet/`, cập nhật README trạng thái.

## 4. Mẫu code & quy ước vẽ (pycairo)
- Toạ độ khung 1080×1920, gốc trên-trái; nhân vật Vối `RIG.draw(ctx, pose(x=..., y=1272, s=3.9, facing=±1, ...), expr=..., item="torch"|"torch_unlit"|None)` trả `anchors` (`torch_tip`, `hand_near`, `head`, ...) theo **toạ độ thiết bị** (đã áp zoom).
- **`night_light(ctx, t, tip, holes_r, amount, depth=1500, warm, core, ...)`** vẽ lớp mực tối đè lên mọi thứ đã vẽ trước, chỉ khoét lỗ tròn quanh `tip`. Vì vậy: Vối + đuốc vẽ TRƯỚC, gọi `end_zoom`, rồi `draw_flame` + `night_light`; mọi thứ cần nổi trên bóng tối (Bóng Đói/crawler tan ở S30, đuốc rơi/splash/XÈO/smoke ở S27, đôi mắt lớn S25) vẽ SAU `night_light`.
- **Nền đêm dùng chung S20–S27**: `_muc_gather_bg(ctx, lt, t, crawlers="pre"|"all")` (đã gồm `begin_zoom(1.03,540,1080)` + WORLD + grade night + boulder + dry_grass + vũng mực + Bóng Đói + 5 Bóng Mực). KHÔNG vẽ Vối/đuốc/lửa/night_light trong nền. Shot dùng nền này không được gọi thêm `begin_zoom`; chỉ gọi đúng MỘT `end_zoom(ctx)` sau `RIG.draw`.
- Đổi toạ độ world→màn hình khi đã `end_zoom` mà vẫn muốn khớp zoom: `_zoom_pt(wx, wy, 1.03, 540, 1080)`.
- `BONG.draw(ctx, cp, t=t)` nhận `cp` dict (x, y, s, facing, rise, sway, lean, head_tilt, mouth, arm_near, arm_far, eye, dissolve, seed); `dissolve` 0..1 làm tan.
- `draw_muc(ctx, x, y, s, t, facing, seed, look, mouth, lunge, rise, bob, dissolve)` trả `info["mouth"]` để vẽ `draw_bite_fx`.
- `PV3.glow_eyes_cluster(ctx, t, k, n, seed, region, exclude, alpha)`: `k=1` mở hết; `exclude=(cx,cy,r)` tránh đè nhân vật.
- Đôi mắt lớn Xứ Mực: `draw_eyes(ctx, 790, 700, size=130, open_=..., look=(...,...), alpha=..., slant=0.2, t=t, seed=77, glow=..., gap=1.02)`.
- Sprite đuốc rời tay/đắm: `_torch_sprite(ctx, x, y, ang, lit, t, s)`.
- Chuyển đêm→ngày: tăng dần `V2.grade(ctx,"night",nk)` + `night_light(amount=nk, holes_r=hole_r)` với `hole_r` lớn dần (vòng sáng loang ra), thêm `V2.grade(ctx,"dusk",0.42*dk)` + glow mặt trời.
- Kiểm tra cú pháp sau mỗi lần sửa file lớn: `python3 -c "import ast; ast.parse(open('scene_v3.py',encoding='utf-8').read())"`. Sửa bằng script thay chuỗi chính xác + assert `count==1`.

## 5. Bẫy thường gặp (rút kinh nghiệm)
- **Gọi lại shot khác làm nền** (vd s20) sẽ vẽ trùng Vối/đuốc/durbar/lồng zoom. → Tách helper nền chỉ-vẽ-bối-cảnh, mỗi shot tự vẽ nhân vật + lửa của mình.
- **Vẽ sprite trước `night_light`** sẽ bị lớp tối che mất. → Vẽ sau.
- **`BITE_TIMES` của v2 trong `scene.py`** khác v3. → `scene_v3.py` gán `V2.BITE_TIMES = TL.BITE_TIMES` và `V2.BITE_DMG` ngay đầu file; `_lunge_state`, `bite_kick`, `draw_bite_fx`, `mau_pulse`, `draw_hit_fx` đều đọc mốc này.
- **Phụ thuộc thời gian tuyệt đối**: `phase_at`, `prog_at`, `mission_at`, overlay durbar/card/toast/hit_fx dùng `t` tuyệt đối; phần diễn xuất trong shot dùng `lt` cục bộ. Đừng trộn lẫn.
- **Thẻ chương đè HUD** nếu bật trước khi HUD trượt ra: HUD out 134.0–134.45 → card in từ 134.22, khớp từ “Ngày hai” (~134.15).
- **Glow của vật đã nhặt** (flint S29): phải tắt khi `picked` (chỉ vẽ khi `lt <= ST+0.55`).
- **Cache frame cũ**: `cache/full_frames` có thể còn frame của bản trước (vd 501 frame cũ) → luôn `rm` trước khi render full; kiểm tra đủ số frame & đuôi file.
- **Máy chậm/load cao**: vài frame đầu chậm do cache font/paper, không phải bug; `t_v3p.py` (Pool 6) test nhanh hơn; engine 8 workers.
- **`t_v3.py` không vẽ overlay/paper**: để test HUD/phụ đề/thẻ/hit_fx phải dùng `render_frame_png`.
- **Giọng TTS & cụm từ**: nếu cần canh cue (TÁCH, XÈO, “Ngày hai”…), chạy `v3gaps.py` để lấy thời gian từng cụm trong dòng rồi cộng `t0` của dòng.

## 6. Checklist trước khi trình duyệt
- [ ] `ast.parse` sạch; tất cả 35 shot render 2–3 mốc có overlay không lỗi.
- [ ] Logic lửa: không có cắn/Máu tụt trước khi lửa tắt; S28 đủ 12 nhịp `BITE_TIMES`; S29–S30 lửa bùng lại, bóng tan.
- [ ] HUD: crit ướt 24.35–26.99, mất não 109.1–119.4, đói từ 132.0; durbar 62→31→0 không trùng 2 thanh; thẻ NGÀY 2 đúng nhịp, không đè.
- [ ] Phụ đề 33 dòng đúng text, đúng cửa sổ, không đè banner/HUD.
- [ ] 4191 frame đủ, không FAIL; video 139.70s, 1080×1920, 30fps; audio −14 LUFS, TP ≤ −1 dBFS, MP3 192k.
- [ ] Không con trỏ chuột; không reuse asset lạ.
- [ ] Kịch bản v3 đầy đủ ở `02-kich-ban/cho-duyet/` + preview MP4 trong tmp + câu hỏi chốt (Cành Khô/Rơm Khô, độ dài, cửa duyệt audio v2.2).

## 7. Lệnh nhanh
```bash
# 1. Test nhanh 1 shot hoặc khoảng frame (tiết kiệm thời gian & token)
cd kho-phim-25d
python3 07-render/engine.py --shot s35 --out /tmp/test_s35
python3 07-render/engine.py --start 4116 --end 4296 --out /tmp/test_tail

# 2. Build âm thanh & kiểm tra loudness (-14 LUFS, TP <= -1.2 dBFS)
cd 08-am-thanh && python3 build_audio.py && python3 build_mix.py
ffmpeg -hide_banner -i master.wav -af ebur128=peak=true -f null - 2>&1 | tail -12

# 3. Đẩy lên GitHub & render full song song (4–6 chunks)
git add -A && git commit -m "feat: epXX ..." && git push origin main
gh workflow run render-v3.yml -f chunks=4 -f theme=investigation
```

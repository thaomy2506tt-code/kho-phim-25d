# LUẬT NHỊP NGÀY–ĐÊM, THỜI LƯỢNG & XUYÊN SUỐT TỪNG GIỜ (`Ep02+` & `Ep03 => 50`)

> **Chỉ đạo trực tiếp từ chủ xưởng (2026-12-29):**
> *"Làm rõ thời gian phim cho ngày và đêm hơn nhé (đêm hơi ngắn). Phim dài cũng được nhưng phải đảm bảo sự xuyên suốt của phim và bám từng ngày từng giờ trong game của 2 kênh YouTube chơi Don't Starve Together (`DEWEY` & `BroNub`)."*

---

## 1. Bỏ giới hạn ngắn gò bó — ưu tiên xuyên suốt Ngày -> Chạng Vạng -> Đêm
- **Không ép phim ngắn** bằng cách cắt mất ban đêm hoặc nhảy cóc từ *Chạng Vạng Ngày N* thẳng sang *Sáng Ngày N+1*.
- Một tập **2 ngày trong game** có thể dài **`150s – 240s+`** (tùy diễn biến thật của `DEWEY` & `BroNub` theo mốc giờ trong `01-dewey-100-ngay-chi-tiet.md`, `02-bronub-100-ngay-chi-tiet.md`, `episodes.json`).
- **Bắt buộc mỗi ngày trong tập đều đi đủ 3 chặng sáng–chiều–tối rõ ràng:**
  1. **NGÀY (`Day`)** — làm rõ chuyển sắc trời sáng, HUD đồng hồ chạy từng ô, các việc cụ thể + mòn công cụ.
  2. **CHẠNG VẠNG (`Dusk`)** — trời ngả tím/cam hổ phách rõ rệt, nhạc nền hạ trầm, Sổ Tay nhắc chuẩn bị lửa/đồ ăn/chỗ trú.
  3. **ĐÊM (`Night`)** — **KHÔNG được lướt 3–7 giây!** Dù là đêm bình yên vẫn phải cho khán giả *cảm nhận trọn vẹn ban đêm*: tiếng gió/côn trùng/quái rình, `night_light` quanh lửa trại/đuốc, kiểm tra đồ/nấu ăn/giữ ấm/nỗi sợ mơ hồ, rồi **trời hửng dần** sang sáng hôm sau.

---

## 2. Tỉ lệ đồng hồ DST chuẩn (16 ô/ngày, 30s/ô trong game — theo `mechanics.json`)

| Mùa (Ngày) | Ngày (`Day`) | Chạng vạng (`Dusk`) | Đêm (`Night`) | Gợi ý thời lượng tối thiểu mỗi chặng Đêm trên phim |
|---|---|---|---|---|
| **Mùa Thu** (Ngày 1–20) | `8/16` (`50%`) | `6/16` (`37.5%`) | `2/16` (`12.5%`) | **Tối thiểu `18–30s`/đêm** (đêm biến cố `30–50s`!) |
| **Mùa Đông** (Ngày 21–35) | `5/16` (`31%`) | `5/16` (`31%`) | **`6/16` (`37.5%`)** | **Tối thiểu `35–60s`/đêm** (đêm dài nhất năm, rét, đóng băng!) |
| **Mùa Xuân** (Ngày 36–55) | `5/16` (`31%`) | `8/16` (`50%`) | `3/16` (`18.75%`) | **Tối thiểu `22–40s`/đêm** (mưa sét, ếch, ướt lạnh!) |
| **Mùa Hè** (Ngày 56–70) | `11/16` (`68.75%`) | `1/16` (`6.25%`) | `4/16` (`25%`) | **Tối thiểu `25–45s`/đêm** (mát lại để đi kiếm đồ, coi chừng cháy/nóng!) |

*Quy ước hiển thị thời gian rõ ràng trên phim:*
- **Đồng hồ trên HUD** phải quay mượt **từng ô (`segment`) khớp lời dẫn & hành động** — không đứng im rồi nhảy vọt `180°`!
- Khi chuyển **Ngày -> Chạng Vạng -> Đêm -> Bình Minh**, luôn có **cầu nối hình + âm `1.5–3s`** (màu trời `bo_canh.grade()`, ánh lửa `night_light`, SFX gió/dế/lửa lách tách/gà gáy bình minh) để người xem luôn biết **"bây giờ đang là mấy giờ trong ngày"**.
- Bám sát **trình tự từng giờ thật** trong 2 video `DEWEY` & `BroNub` (xem cột `dewey_ts` / `bronub_ts` trong `episodes.json` và đối chiếu `[HH:MM:SS]` trong file `01`/`02`). Không trộn lẫn việc của ban đêm vào ban ngày hay ngược lại.

---

## 3. Rà soát áp dụng ngay cho Tập 02 đang làm dở (`scene_ep02.py`, `timeline_ep02.py`)
Khi chat OpenCode mới tiếp nhận `scene_ep02.py` + `timeline_ep02.py` (đang sửa dở lúc `18:41`, `AST OK`, `PREFLIGHT OK`):
1. **Khôi phục dòng cảnh báo bị rớt** giữa `L27` (`117.65`) và `L28` (`123.79`) để xóa khoảng lặng chết `6.14s` (`"Nhưng quyển sách đã lật sang trang mới: ngày mai phải dựng Nồi Nấu Ăn, trước khi quá muộn."` hoặc câu chốt bám sát diễn biến).
2. **Kiểm chứng công thức Ba Lô Cỏ ở `L24`** (`"Ba cỏ khô và một dây leo"` vs chuẩn `crafting_recipes.json`: **`4 Cỏ Khô + 4 Cành Khô`**) — sửa nếu lệch!
3. **Bổ sung / kéo rõ Đêm 2 & Đêm 3:**
   - Hiện tại `s08–s09` (`53.99–79.11`) đang ở Chạng Vạng 2 rồi nhảy thẳng sang *Sáng Ngày 3* (`79.11`) — **chưa có Đêm 2 rõ ràng!**
   - Hiện tại `s12_night3_peace_warn` (`114.43–122.19`) chỉ dài **`7.76s`** cho cả Đêm 3 — cần mở rộng cho khán giả cảm nhận rõ đêm bên đống lửa ấm, đồng hồ chạy qua đêm, Sổ Tay cảnh báo Nồi Nấu Ăn, rồi trời hửng mới chuyển sang kết.
4. **Build lại âm thanh Tập 02** (`ep02_narration.mp3` + `build_mix_ep02.py` => `master.wav` `-14 LUFS`, peak `<= -1 dBFS`), commit **cả 4 file `tts_cache/*.mp3` mới** trước khi đẩy GitHub Actions `render-v3.yml` (có `chunks=8` mới do commit `b99f877`!).

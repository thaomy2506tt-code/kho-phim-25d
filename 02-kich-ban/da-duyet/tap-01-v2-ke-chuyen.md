# KỊCH BẢN TẬP 01 — `[ST1M] Ngày 1 – Bóng Tối Đầu Tiên` · BẢN KỂ CHUYỆN v2.1

- Series: **XỨ MỰC (ST1M)** — sinh tồn kể chuyện (người dẫn chuyện + lời thoại của Vối)
- Định dạng: Shorts dọc **1080×1920 · 30 fps · 56 giây** · tiếng Việt có phụ đề cứng
- Phiên bản: **2.1 — ĐÃ DUYỆT** (2026-12-28) · bản dựng cuối đã được chủ xưởng duyệt và xuất chính thức · thay thế v2.0 (và v1.0 gameplay lưu ở `tap-01-ngay-1-bong-toi-dau-tien.md`)
- Nhân vật: **Vối** · Bối cảnh: Xứ Mực (đồng cỏ) · Vật phẩm mở khóa: **Bó Đuốc** · Sinh vật: **Bóng Đói**, **Thỏ Mực**, **Bóng Mực**, **Đôi mắt lớn**
- Banner đáy: **LỄ HỘI ĐÈN MỰC · Còn 6 ngày**

> **Thay đổi v2.1 so với v2.0 (theo chỉ đạo chủ xưởng 2026-12-28 — đã vào `scene.py`/`hud.py`):**
> 1. **Lời kể "chữ nói" nhịp liên tục — 21 dòng** bám sát từng nhịp hình (thay 13 dòng dẫn chuyện + 8 câu Vối rời rạc của v2.0); không còn khoảng lặng phụ đề dài, hết câu này sang câu kia đúng nhịp shot.
> 2. **4 chỉ số sinh tồn: Đói · Mất não · Máu · Bị ướt** — **bỏ hoàn toàn Khát**; thêm **% Máu (HP)** với 3 nguồn rút máu: LẠNH (Bị ướt ≥ 72%) 5.8%/s · Đói ≥ 72% 0.78%/s · **11 nhịp Bóng Mực cắn × 3.5%**.
> 3. **Mở đầu A+:** shot 1 mắt trắng khổng lồ mở sớm (lt 0.28–0.66) + 3 vòi mực; **A5** mắt trắng trong lòng chữ "Ố" của "TỐI." (shot 2, lt 2.04–2.50); **A4** gợn sóng hoá con mắt cuối shot 19 (lt ~0.98–1.985); whisper *"Vối…"* rất khẽ ở shot 1 (t = 0.45s).
> 4. **Âm thanh:** TTS `vi-VN-NamMinhNeural` (edge-tts 7.4.2) + BGM/SFX tự sinh 100% nguyên bản (`08-am-thanh/`), xuất `master.wav` 48 kHz stereo 56.0s.
> 5. **Giữ nguyên 2 điểm đã duyệt:** nhiệm vụ **2 Cỏ Khô · 2 Cành Khô · 1 Đá Lửa**; thanh đuốc **62% → 31%** (shot 15). Vẫn **không con trỏ chuột** ở bất kỳ khung hình nào.
> 6. **Kể chuyện thuần, không "chơi game"** — bỏ nút bấm, thay bằng trang sổ tay có dấu "XONG!" (như v2.0).

---

## 1. BẢNG SHOT (tổng 56s)

| # | Giây | Nhịp | Hình ảnh / Máy quay | Hành động + biểu cảm Vối | Chữ nói trên màn hình (phụ đề) | UI / Overlay | Âm thanh (BGM · SFX · giọng) |
|---|---|---|---|---|---|---|---|
| 1 | 0.0–2.0 | **HOOK** | Nền mực tối, mực loang gợn từ mép. **Vối lộn nhào rơi xuyên mực**, chân tay vung, xoáy mực + vệt tốc độ; **3 vòi mực** vươn quấn gót/vạt áo. Bên dưới, **đôi mắt trắng khổng lồ mở sớm** (lt 0.28–0.66), khẽ dõi theo | Vối: mắt mở to, mặt sợ, tóc áo choàng bay ngược | 0.10–2.10 · *"Vối bị kéo vào Xứ Mực…"* | — (không HUD) | Pad trầm + mực sủi "rì rì"; 2 tiếng bass trầm; riser; **whisper "Vối…"** rất khẽ (t = 0.45) |
| 2 | 2.0–4.5 | HOOK | Cắt cứng sang nền giấy ngà; mặt trời mực nét run, tia mực toả dần; gạch chéo đỏ son; chữ viết tay **ĐỪNG ĐỂ TRỜI TỐI.**; **A5:** lt 2.04–2.50 mực tràn kín lòng chữ "Ố", hai mắt trắng mở ra liếc nhanh rồi chớp tắt | — | 2.20–4.68 · *"Nơi có một luật: đừng để trời tối."* | Ghi chú *"luật số 1 của Xứ Mực"* | Bút lông quệt "xoẹt"; pad Rê thứ trầm + cú đập |
| 3 | 4.5–8.0 | **MỞ MÀN** | Fade giấy trắng → Xứ Mực nhìn chếch; Vối tỉnh dậy giữa đồng cỏ **ướt lạnh run** (ôm mình, nước nhỏ giọt, hơi thở lạnh); cúi nhìn tay áo có chữ "Vối"; HUD trượt vào | Vối: ngơ ngác, run, khựng khi đọc chữ trên tay áo → thì thầm tên mình | 4.75–7.58 · *"Tỉnh dậy giữa đồng cỏ, tay áo đã có sẵn một chữ…"* → 7.65–8.25 · Vối: *"Vối…?"* | HUD trên (`NGÀY 1` · chân dung · đồng hồ) + **dải 4 chỉ số Đói · Mất não · Máu · Bị ướt** (Bị ướt 84% đỏ `!` LẠNH, Máu 100%→ tụt do lạnh) + dải `Nhiệm vụ: Cỏ Khô 0/2 · Cành Khô 0/2 · Đá Lửa 0/1` + banner đáy | Nhạc ngày nhẹ có nhịp; whoosh HUD; gió lạnh dịu |
| 4 | 8.0–10.0 | **TÌM ĐỒ** | Lia theo Vối chạy tới bụi cỏ khô; cúi nhặt (9.18) | Vối: mắt sáng, háo hức | 8.65–11.05 · *"Tìm đủ thứ để nhóm lửa."* (kéo sang shot 5) | Popup `Cỏ Khô` · Nhiệm vụ Cỏ Khô 1/2 | Chime nhặt đồ "leng keng" |
| 5 | 10.0–11.5 | TÌM ĐỒ | Cắt nhanh: bụi cỏ khô thứ hai; Vối nhặt (10.52) | Vối nhặt lia lịa | (tiếp dòng trên) → 11.15–12.15 · *"Hai cành khô."* | Popup `Cỏ Khô` · Nhiệm vụ Cỏ Khô 2/2 ✓ | Chime nhặt đồ |
| 6 | 11.5–13.5 | TÌM ĐỒ | Cắt: Vối nhặt 2 cành khô (11.70, 11.97); **Thỏ Mực** (cục mực tròn tai dài) giật mình nhảy vọt khỏi bụi (12.22); dấu `!` + tên sinh vật | Vối giật bắn lùi 1 bước rồi bật cười | (tiếp *"Hai cành khô."*) → 12.22–13.48 · Vối: *"Á! Thỏ Mực!"* | Popup `Cành Khô` · tên `Thỏ Mực` · Nhiệm vụ Cành Khô 2/2 ✓ | Chime cành khô; tiếng Thỏ Mực "chít chít" |
| 7 | 13.5–15.0 | TÌM ĐỒ | Cắt: mỏm đá, Vối nhặt viên đá lửa (13.92), tia lửa "tách" bật ra, xoay trên tay | Vối: tò mò rồi mừng | 13.55–15.12 · *"Rồi Vối thấy đá lửa."* | Popup `Đá Lửa` · Nhiệm vụ Đá Lửa 1/1 ✓ (đủ 3/3) | Spark "tách tách" + chime |
| 8 | 15.0–18.0 | TÌM ĐỒ | **Trang sổ tay BÓ ĐUỐC** bung giữa màn hình: hình ngọn lửa, `2 Cỏ Khô`, `2 Cành Khô` tích dần; **dấu đỏ "XONG!"** đóng lên (~16.38) → popup `Bó Đuốc!` (~16.55); Vối đứng bên phải khoanh tay chờ, reo khi xong | Vối: gật gù chờ, reo mừng khi đóng dấu | 15.25–17.45 · *"Cỏ khô, cành khô thành bó đuốc."* | Trang sổ tay `SỔ TAY · BÓ ĐUỐC` (không nút bấm, **không con trỏ**) → dấu `XONG!` → popup `Bó Đuốc!` | "Cộp!" đóng dấu + chime 3 nốt; nhạc ấm lên |
| 9 | 18.0–20.5 | TÌM ĐỒ | Cắt: Vối quẹt đá lửa (18.16, 18.30), giơ Bó Đuốc lên, lửa **cam** bùng (18.30–18.52) — màu duy nhất rực trong khung | Vối: cười đắc ý | 18.05–19.35 · *"Vối quẹt đá lửa."* → 19.40–20.30 · Vối: *"Cháy rồi!"* | **Biển tên `Bó Đuốc`** kèm icon lửa cam (18.55–20.45) | Spark ×2 → "fwoosh!" lửa bùng; nhạc Rê trưởng ấm |
| 10 | 20.5–24.0 | TÌM ĐỒ | Hậu cảnh ngả cam cháy (chạng vạng); Vối ngẩng nhìn trời, nụ cười tắt dần; đồng hồ quay *tick-tick-tick* (21.3 / 22.0 / 22.7) | Vối: lo lắng | 20.75–23.00 · *"Nhưng chạng vắng chỉ kéo dài ba nhịp."* | Clock `CHẠNG VẠNG` · **"3 nhịp!"** + 3 vòng tick quanh đồng hồ | 3 tiếng tick gỗ (BGM + SFX); nhạc tối dần |
| 11 | 24.0–27.0 | **BIẾN CỐ** | Máy quay đẩy chậm vào Vối giữa đồng cỏ trống; **mực đen tràn vào từ bốn mép khung**; vòng sáng đuốc co lại; trời sập tối | Vối siết đuốc, đảo mắt nhìn quanh, nuốt nước bọt | 24.08–26.75 · *"Đêm xuống, mực sống tràn vào từ bốn phía."* → 26.83–27.65 · Vối: *"Tối rồi…!"* | Clock `MÀN ĐÊM` · vòng sáng đuốc · **Mất não** vọt đỏ `!` (≥72% từ 26.32) | Mực sủi "rào—", trống tim, riser dâng |
| 12 | 27.0–31.0 | BIẾN CỐ | Từ trong mực, **Bóng Đói** trồi lên (27.0): dáng mực cao gầy, mắt trắng, hai tay dài như nét bút lông; **Bóng Mực** bò khỏi vũng mực, lao vào cắn (27.90, 28.80, 29.70, 30.60) | Vối giật bắn, khuỵu gối, chĩa đuốc về trước, mặt sợ | 27.75–30.25 · *"Rồi từ trong mực, Bóng Đói trồi lên."* → 30.32–31.80 · *"Bóng Mực lao tới cắn."* | Tên `Bóng Đói` (nét đỏ son) · Mất não đỏ `!` · Máu tụt mỗi nhịp cắn (kèm nhịp loé đỏ vòng Máu + viền đỏ khung) | Bass đập 27.0; tiếng rít trầm; 4 nhịp cắn "squelch" + thump; trống tim dồn |
| 13 | 31.0–34.0 | BIẾN CỐ | Bóng Đói lao tới, tay bút vươn dài. Vối **vung đuốc** (hit 31.68) — **vòng sáng lửa cam** bung ra, flash ấm, hất văng Bóng Đói tan thành giọt mực; Bóng Mực thứ 5 cắn (31.28) rồi tan theo vòng lửa | Vối: mắt nhắm tịt rồi hé ra; Bóng Đói rú lên, tan chảy | 31.86–32.65 · Vối: *"Tránh ra!"* | Vòng sáng + flash ấm | Riser ngắn + whoosh vung đuốc; rít tan; nhạc lắng nhẹ |
| 14 | 34.0–38.0 | BIẾN CỐ | Vối thở phào, hạ đuốc → **Đói tới giới hạn**: khuỵu xuống, bụng cồn cào "ọc ọc"; trong mực phía trên, **đôi mắt trắng khổng lồ** từ từ mở ra (35.65–37.25); máy quay đẩy chậm; Bóng Mực bò vào, một con cắn (37.42) | Vối: mệt, giật mình ngẩng lên, đồng tử co nhỏ | 36.75–38.30 · *"Bóng Mực bâu lấy chân."* | Mất não vọt lại đỏ `!` (≥72% trước 36.75); Đói đỏ `!` từ 27.0 | "Ọc ọc…" (growl bụng) + riser mắt mở; nhịp cắn 37.42; pad căng rung |
| 15 | 38.0–43.0 | BIẾN CỐ | Vối lùi từng bước giữa mực, **vấp hòn đá** suýt ngã; ngọn lửa đuốc chập chờn nhỏ dần; Bóng Mực đuổi theo cắn (38.55, 39.72, 41.00, 42.10); đôi mắt lớn dõi theo | Vối hoảng, hai tay che lửa, thổi phù phù; mắt liếc về đôi mắt lớn | 38.85–40.35 · Vối: *"Lửa ơi, đừng tắt…!"* | **Thanh lửa `Bó Đuốc` 62% → 31%** (hiện 38.8, tụt đều tới 42.6, rung nhẹ khi chập chờn) · Đói / Mất não đỏ `!` · Máu tụt mạnh (57% → 43%) | 4 nhịp cắn; riser căng như dây đàn; trống tim dồn |
| 16 | 43.0–47.0 | **CHỐT** | Cận cảnh Vối: ánh lửa cam hắt lên mặt. Nhìn xuống đuốc → nhìn vào mực tối → cười gằn, đứng thẳng; Bóng Mực cắn tay cầm đuốc (43.52) rồi bị sức nóng ép lùi, tan vào mực | Vối: cắn môi, rồi cười gằn; đứng dậy | 43.65–45.15 · Vối: *"Chỉ cần lửa không tắt."* | HUD mờ dần dịu xuống (Mất não rời ngưỡng đỏ); vignette ấm | Pad Rê trưởng ấm; tim chậm lại; pluck 4 nốt; nhịp cắn 43.52 |
| 17 | 47.0–51.0 | CHỐT | Vối giơ đuốc cao, **bước tới** (47.55, 47.86, 48.17) về phía bóng tối; bụng cồn cào; **đôi mắt lớn chớp chậm rồi khép lại** (48.5–49.55), chìm vào mực | Vối: nhướng mày, hơi bất ngờ rồi bình tĩnh | 47.65–50.20 · Vối: *"Ngày mai… phải kiếm gì để ăn."* | — (Mất não đã hết đỏ) | Bước chân trầm; "ọc ọc"; pad tối; riser nhỏ |
| 18 | 51.0–54.0 | CHỐT | Kéo lùi thật xa: Vối bé xíu giữa vòng sáng cam giữa biển mực đen; chữ mực hiện trên nền tối | Vối: gượng dậy, nâng đuốc, nhìn quanh tìm thức ăn; bụng cồn cào | — | **Thẻ mực `NGÀY 2 — MIẾNG ĂN ĐẦU TIÊN`** (hiện 51.10); HUD thoát (51.0–51.5); banner đã tắt | Whoosh + thump thẻ; trống tim; pad dồn lên; "ọc ọc" |
| 19 | 54.0–56.0 | CHỐT | Cắt cứng sang **đen tuyệt đối**. 1 giọt mực trắng nhỏ xuống, chạm đáy (54.56) → vệt bắn + 2 vòng gợn trắng; **A4:** gợn sóng cuối (lt ~0.98–1.985) biến thành con mắt: khép → hé mở → liếc trái → phải → khép hẳn → tắt vào đen | — | — | — | Whoosh giọt rơi → "tõm" trầm; 3 chime gợn mảnh; im bặt dần (không outro) |

---

## 2. 21 DÒNG "CHỮ NÓI" (v2.1 — nhịp liên tục bám sát hình)

Nguyên tắc: phụ đề hiện đúng khung `[t0, t1]` bên dưới, cắt sát nhau (hết câu này là sang câu kế), mỗi câu bám đúng shot/hành động; **không đặt trong ngoặc kép** — lời của Vối phân biệt bằng nội dung + nhịp.

| # | t0–t1 (s) | Câu chữ | Shot | Giọng TTS (rate · pitch · volume) |
|---|---|---|---|---|
| 01 | 0.10–2.10 | Vối bị kéo vào Xứ Mực… | s01 | +10% · +20Hz · +15% (câu có "Vối") |
| 02 | 2.20–4.68 | Nơi có một luật: đừng để trời tối. | s02 | +8% · −3Hz · +5% (dẫn chuyện) |
| 03 | 4.75–7.58 | Tỉnh dậy giữa đồng cỏ, tay áo đã có sẵn một chữ… | s03 | +8% · −3Hz · +5% |
| 04 | 7.65–8.25 | Vối…? | s03 | +10% · +20Hz · +15% (Vối nói) |
| 05 | 8.65–11.05 | Tìm đủ thứ để nhóm lửa. | s04–s05 | +8% · −3Hz · +5% |
| 06 | 11.15–12.15 | Hai cành khô. | s05–s06 | +8% · −3Hz · +5% |
| 07 | 12.22–13.48 | Á! Thỏ Mực! | s06 | +8% · −3Hz · +5% |
| 08 | 13.55–15.12 | Rồi Vối thấy đá lửa. | s07 | +10% · +20Hz · +15% (câu có "Vối") |
| 09 | 15.25–17.45 | Cỏ khô, cành khô thành bó đuốc. | s08 | +8% · −3Hz · +5% |
| 10 | 18.05–19.35 | Vối quẹt đá lửa. | s09 | +10% · +20Hz · +15% (câu có "Vối") |
| 11 | 19.40–20.30 | Cháy rồi! | s09 | +8% · −3Hz · +5% |
| 12 | 20.75–23.00 | Nhưng chạng vắng chỉ kéo dài ba nhịp. | s10 | +8% · −3Hz · +5% |
| 13 | 24.08–26.75 | Đêm xuống, mực sống tràn vào từ bốn phía. | s11 | +8% · −3Hz · +5% |
| 14 | 26.83–27.65 | Tối rồi…! | s11 | +8% · −3Hz · +5% |
| 15 | 27.75–30.25 | Rồi từ trong mực, Bóng Đói trồi lên. | s12 | +8% · −3Hz · +5% |
| 16 | 30.32–31.80 | Bóng Mực lao tới cắn. | s12 | +8% · −3Hz · +5% |
| 17 | 31.86–32.65 | Tránh ra! | s13 | +8% · −3Hz · +5% |
| 18 | 36.75–38.30 | Bóng Mực bâu lấy chân. | s14 | +8% · −3Hz · +5% |
| 19 | 38.85–40.35 | Lửa ơi, đừng tắt…! | s15 | +8% · −3Hz · +5% |
| 20 | 43.65–45.15 | Chỉ cần lửa không tắt. | s16 | +8% · −3Hz · +5% |
| 21 | 47.65–50.20 | Ngày mai… phải kiếm gì để ăn. | s17 | +8% · −3Hz · +5% |

- Khoảng không chữ: 32.65–36.75 (vung đuốc tan + đôi mắt lớn mở), 40.35–43.65 (lùi bước, che lửa), 45.15–47.65, 50.20–56.0 (thẻ NGÀY 2 + giọt mực + A4).
- Whisper riêng ở shot 1: *"Vối…"* rất khẽ (rate +4%, pitch −4Hz, volume −6%), đặt t = 0.45s, hạ âm lượng khi trộn (gain 0.55), cắt lặng đầu/đuôi (dài 0.31s).

---

## 3. HUD & 4 CHỈ SỐ SINH TỒN (kiểu DST)

- **Dải chỉ số thứ tự cố định: Đói · Mất não · Máu · Bị ướt** — mỗi chỉ số là vòng tròn % có vạch giới hạn; **bỏ hoàn toàn Khát**.
  | Chỉ số | Icon | Quy ước | Ngưỡng đỏ (crit) | Chữ stage | Chữ hiệu ứng khi crit |
  |---|---|---|---|---|---|
  | Đói | bát cơm | cao = xấu | ≥ 72% | <45 *chưa đói* · 45–71 *đói bụng* · ≥72 **MỆT** | *phải kiếm ăn* |
  | Mất não | vòng xoáy | cao = xấu | ≥ 72% | <45 *tỉnh táo* · 45–71 *bất an* · ≥72 **ẢO GIÁC** | *Bóng Mực tấn công* |
  | Máu | tim đỏ | thấp = xấu | ≤ 35% (**NGUY HIỂM**) · vàng ≤ 60% *yếu* | >60 *ổn định* · 35–60 *yếu* · ≤35 **NGUY HIỂM** | *sắp gục · phải ăn* |
  | Bị ướt | mây mưa | cao = xấu | ≥ 72% (**LẠNH**) | <35 *khô ráo* · 35–71 *ẩm ướt* · ≥72 **LẠNH** | *phải sưởi ấm* |
- **Làm tròn:** Đói / Mất não / Bị ướt làm tròn **xuống** (chỉ đỏ `!` khi đã thật sự chạm ngưỡng); **Máu làm tròn lên** (chỉ hiện "35%" khi thực sự ≤ 35%).
- **% Máu (HP):** hiện từ 4.45s ở 100%, bị rút bởi 3 nguồn:
  | Nguồn | Điều kiện | Tốc độ | Giai đoạn |
  |---|---|---|---|
  | LẠNH | Bị ướt ≥ 72% | **5.8%/s** | 4.45 → 6.23 (100% → 90%) |
  | Đói | Đói ≥ 72% (MỆT) | **0.78%/s** | 27.04 → 54.0 |
  | Bóng Mực cắn | Mất não ≥ 72% (ẢO GIÁC) | **11 nhịp × 3.5%** | 27.90 · 28.80 · 29.70 · 30.60 · 31.28 · 37.42 · 38.55 · 39.72 · 41.00 · 42.10 · 43.52 |
  - Timeline quan sát: **100% @4.45 → ~90% @6.23 → 69% @31.28 → 60% @38.12 → 35% @47.74 (NGUY HIỂM) → ~31% @54.0**.
- **Hiệu ứng kèm theo:** mỗi nhịp Máu bị rút → nhịp loé đỏ vòng Máu (~0.55s) + viền đỏ loé nhẹ toàn khung + Vối giật mình (flinch) + vết cắn (3 vệt vuốt + giọt đỏ son) tại chỗ Bóng Mực cắn; khi Bị ướt ≥ 72% → sắc lạnh xanh-xám + Vối run ôm mình (đầu tập).
- Bảng mốc chỉ số (theo `stats_at` trong `scene.py`):

| t (s) | Đói | Mất não | Máu | Bị ướt |
|---|---|---|---|---|
| 4.45 | 34% | 12% | 100% | 84% |
| 6.23 | 38% | 10% | 90% | 71% |
| 8.00 | 42% | 10% | 90% | 60% |
| 12.00 | 50% | 12% | 90% | 44% |
| 15.00 | 56% | 14% | 90% | 32% |
| 20.50 | 62% | 18% | 90% | 20% |
| 24.00 | 68% | 46% | 90% | 12% |
| 26.32 | 71% | 72% | 90% | 8% |
| 27.00 | 72% | 76% | 90% | 8% |
| 27.90 | 72% | 77% | 86% | 7% |
| 28.80 | 72% | 81% | 82% | 7% |
| 29.70 | 73% | 86% | 78% | 7% |
| 30.60 | 73% | 89% | 73% | 7% |
| 31.28 | 74% | 89% | 69% | 6% |
| 34.00 | 76% | 57% | 67% | 6% |
| 37.42 | 78% | 84% | 61% | 5% |
| 38.55 | 79% | 86% | 57% | 4% |
| 39.72 | 79% | 87% | 52% | 4% |
| 41.00 | 80% | 89% | 48% | 4% |
| 42.10 | 80% | 91% | 43% | 4% |
| 43.52 | 81% | 89% | 39% | 4% |
| 46.40 | 83% | 54% | 37% | 4% |
| 47.74 | 83% | 50% | 35% | 3% |
| 51.00 | 87% | 36% | 33% | 3% |
| 54.00 | 87% | 36% | 31% | 3% |

- **Thanh trên:** khung `NGÀY 1` + chân dung Vối (biểu cảm đổi theo `EXPR_HUD`) + đồng hồ Ngày/Chạng Vạng/Đêm (`BAN NGÀY` → `CHẠNG VẠNG` → `MÀN ĐÊM`), có "3 nhịp!" + vòng tick ở shot 10.
- **Dải Nhiệm vụ** (5.15–17.95s): `Nhiệm vụ: Cỏ Khô 0/2 · Cành Khô 0/2 · Đá Lửa 0/1` — tích dần: Cỏ 1/2 (9.18), Cỏ 2/2 (10.52), Cành 1/2 (11.70), Cành 2/2 (11.97), Đá Lửa 1/1 (13.92) ✓ đủ 3/3; tự trượt đi trước trang sổ tay.
- **Popup nhặt đồ:** chỉ tên món (`Cỏ Khô`, `Cành Khô`, `Đá Lửa`) — không "+1"; không còn toast "Nhiệm vụ hoàn thành!".
- **Trang sổ tay (shot 8):** `SỔ TAY` / `BÓ ĐUỐC`, hình ngọn lửa, hai dòng nguyên liệu tự tích ✓, dấu tròn đỏ `XONG!`, popup `Bó Đuốc!` — không nút bấm, không con trỏ.
- **Biển tên (shot 9):** `Bó Đuốc` kèm icon lửa cam. **Thẻ tên sinh vật:** `Bóng Đói` (shot 12), `Thỏ Mực` (shot 6).
- **Thanh độ bền đuốc (shot 15):** thẻ giấy `Bó Đuốc 62% → 31%`, tụt đều từ 38.8 → 42.6s, rung nhẹ khi lửa chập chờn.
- **Thẻ chữ mực (shot 18):** `NGÀY 2 — MIẾNG ĂN ĐẦU TIÊN` (hiện 51.10s).
- **Banner đáy:** `LỄ HỘI ĐÈN MỰC · CÒN 6 NGÀY` — hiện từ 4.72s, trượt đi cùng HUD ở 51.0–51.5s.
- **Phụ đề:** chữ trắng viền mực đậm ở đáy khung (trên banner), tự xuống dòng cân đối, ưu tiên ngắt sau dấu câu; nếu dòng cuối lẻ ≤ 2 chữ thì thu cỡ nhẹ (0.94/0.90) cho vừa 1 dòng.

---

## 4. MỞ ĐẦU A+ & KẾT A4 (đã duyệt, đã vào `scene.py`)

- **Shot 1 (s01 v3):** Vối rơi xuyên mực; **3 vòi mực** vươn quấn gót/vạt áo; **đôi mắt trắng khổng lồ mở sớm** lt 0.28–0.66 (đồng tử liếc theo Vối); xoáy mực + vệt tốc độ; whisper *"Vối…"*.
- **A5 (shot 2):** lt 2.04–2.50 (t ≈ 4.04–4.50) mực tràn kín lòng chữ **"Ố"** trong "TỐI.", hai đốm mắt trắng mở ra, liếc nhanh rồi chớp tắt.
- **A4 (shot 19):** lt ~0.98–1.985 (t ≈ 54.98–55.985) vòng gợn trắng cuối biến thành con mắt: khép → hé mở → liếc trái → phải → khép hẳn → tắt vào đen.
- Lý do (theo `01-y-tuong/phan-tich-lore-dst.md` §4): giữ DNA "mắt trắng trong bóng tối" và "cái đe doạ vẫn còn đó khi tưởng đã an toàn" — không phá cấu trúc 19 shot.

---

## 5. ÂM THANH (v2.1)

- **Giọng đọc:** edge-tts 7.4.2, voice **`vi-VN-NamMinhNeural`**.
  - Người dẫn chuyện: `rate +8%`, `pitch −3Hz`, `volume +5%`.
  - Câu có chữ **"Vối"** (dòng 1, 4, 8, 10): `rate +10%`, `pitch +20Hz`, `volume +15%`.
  - Câu quá dài khung: tự tăng rate (tối đa `+16%`) theo độ dài tiếng nói thật (v2.1 hiện **không câu nào cần tăng** — 21/21 dòng khớp khung ngay ở thông số gốc).
  - Whisper *"Vối…"*: `rate +4%`, `pitch −4Hz`, `volume −6%`, hạ âm lượng khi trộn (gain 0.55), đặt t = 0.45s.
- **Xử lý:** mỗi clip TTS được cắt khoảng lặng đầu/đuôi (RMS 20ms, giữ ~0.03s trước tiếng + 0.12s sau tiếng; nếu câu có khoảng lặng nội bộ dài >0.24s thì nén về 0.12s) rồi trộn theo **mốc thời gian tuyệt đối** (`adelay` + `amix`) thành `08-am-thanh/narration.mp3` dài đúng 56.0s. Kèm `clips/line_01..21.mp3`, `clips/whisper_trimmed.mp3`, `narration_timing.json`.
- **BGM + SFX:** tự sinh 100% bằng numpy/scipy trong `08-am-thanh/build_mix.py` (pad, bass/thump, trống tim, riser, whoosh, pluck, chime, tick gỗ, spark, squelch tiếng cắn, growl bụng đói, squeak Thỏ Mực, gợn sóng…). BGM/SFX duck theo envelope giọng đọc (BGM −45%, SFX −18% khi có tiếng nói).
- **Trộn & chuẩn hoá:** `08-am-thanh/master.wav` 48 kHz stereo 56.0s; đo **−15.1 LUFS** (integrated), true peak **−1.1 dBFS**; kèm stem `stems/voice.wav`, `music.wav`, `sfx.wav`.
- **Các mốc SFX chính:** bút quệt 2.04 · HUD vào 4.55 · nhặt Cỏ 9.18 / 10.52 · Cành 11.70 / 11.97 · Thỏ Mực 12.24 / 12.86 · Đá Lửa 13.90 / 14.03 · đóng dấu 16.38 + chime 16.54 · quẹt đá 18.14 / 18.30 + lửa bùng 18.38 · tick chạng vạng 21.3 / 22.0 / 22.7 · mực/Bóng Đói 24.25–27.0 · **Bóng Mực cắn đúng 11 mốc BITE_TIMES** · vung đuốc 31.62–31.68 · bụng đói 34.78–35.98, mắt lớn mở 35.65 · thanh đuốc 38.82 · bước tới 47.55 / 47.86 / 48.17 · bụng đói 49.25, 51.20 · thẻ NGÀY 2 51.02–51.10 · giọt mực 54.56 + gợn sóng 54.98 / 55.35 / 55.70.

---

## 6. KHÁC BIỆT v2.0 → v2.1 & 2 ĐIỂM GIỮ NGUYÊN

| Mục | v2.0 | v2.1 (bản dựng hiện tại) |
|---|---|---|
| Lời kể / phụ đề | 13 dòng dẫn chuyện + 8 câu Vối (nhiều khoảng trống, lệch hình) | **21 dòng "chữ nói" nhịp liên tục**, bám sát từng nhịp hình (0.10 → 50.20s) |
| Chỉ số | Đói · **Khát** · Bị ướt · Mất não | **Đói · Mất não · Máu · Bị ướt** — bỏ Khát, thêm **% Máu** |
| Rút máu | — | LẠNH 5.8%/s · Đói 0.78%/s · 11 nhịp cắn × 3.5% (100% → ~31%) |
| Mở đầu | Vối rơi + mắt mở | **A+**: s01 v3 (mắt mở sớm, 3 vòi mực) · A5 mắt trong chữ "Ố" · A4 gợn sóng hoá mắt cuối shot 19 · whisper |
| Nhiệm vụ | 2 Cỏ Khô · 2 Cành Khô · 1 Đá Lửa | **Giữ nguyên** |
| Thanh đuốc | 62% → 31% | **Giữ nguyên** (đã kiểm chứng 51% @39.8 → 31% @42.5) |
| Con trỏ chuột | Không có | **Không có** |

## 7. KẾT QUẢ DUYỆT BẢN DỰNG CUỐI (đã duyệt 2026-12-28)

1. **ĐÃ DUYỆT** bản dựng cuối (preview `preview_xu_muc_tap01_v21.mp4`, 1680 frame + master âm thanh) → ghi chính thức:
   - **MP4:** `09-kho-phim/xu-muc-tap01-ngay1-bong-toi-dau-tien.mp4` — 21.7 MB · 1080×1920 · 30 fps · 56.0s · 1680 frame · H.264 High / yuv420p / CRF 18 (medium) · AAC 192 kbps 48 kHz stereo · `+faststart` · **−15.1 LUFS**, true peak −1.0 dBFS.
   - **19 keyframe chính thức:** `06-shotlist/frames/shot_01..19.png` (render lại từ `scene.py` v2.1).
   - **Storyboard:** `06-shotlist/storyboard_1..4.jpg` + `storyboard_overview.jpg` (tiêu đề cập nhật v2.1).
   - **Tài liệu:** `keyframes.md`, `series-bible.md` v1.2, `phuong-an-sinh-ton-kieu-dst.md` v1.1, `README.md` đã cập nhật.
2. Chế độ đọc / âm lượng BGM / mốc phụ đề: giữ như bản duyệt (không yêu cầu chỉnh).
3. Không còn hạng mục chờ duyệt cho tập 01 v2.1.

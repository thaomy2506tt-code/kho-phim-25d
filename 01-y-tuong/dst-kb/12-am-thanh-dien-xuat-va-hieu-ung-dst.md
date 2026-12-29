# ÂM THANH, DIỄN XUẤT VI MÔ & ÁNH SÁNG KIỂU DST (CHO `08-am-thanh` & `07-render`)

> Giúp OpenCode làm **âm thanh sống động, diễn xuất 3 nhịp rõ nét, báo nguy không cần thoại dài** theo tinh thần DST — 100% tự sinh offline bằng `numpy/scipy` + `FluidSynth` + `pycairo`.

---

## 1. Nghệ thuật "Báo nguy không lời" kiểu DST (dùng cho Hook & Chuyển cảnh!)

| Sự kiện sắp tới | Tín hiệu âm thanh trước `5–15s` | Tín hiệu thị giác trên khung hình |
|---|---|---|
| **Bóng tối nuốt chửng** | Gió lùa rít mỏng, tắt hẳn nhạc nền → tiếng thì thầm *"Vối…"* | Bóng đen khép tròn vào tâm; mắt trắng mở hé ngoài rìa |
| **Đợt Chó Săn** | `3` nhịp sủa/hú từ xa dần (`0.5s` → gần `0.2s`), trống căng | Vối khựng lại, dấu `?` hoặc `!` bật nhẹ, tai vểnh hướng mép màn hình |
| **Hươu Độc Nhãn Đêm 30** | **Hơi thở khò khè trầm đục** + bước chân **`THÙM… THÙM`** | Rung nhẹ camera `±3px` trước khi bóng sừng xuất hiện |
| **Gấu Lửng Thu 2** | Tiếng **ngáp dài / gầm bụng đói** + đất rung từng chặp | Lá rụng bay loạn khỏi cành thông |
| **Đóng băng (`<0°C`)** | Gió bấc hú cao, tiếng răng va *cạch-cạch* | **Tinh thể băng trắng bò vào `4` góc màn hình**, hơi thở khói trắng |
| **Quá nhiệt (`>70°C`)** | Ve kêu dồn dập + tiếng không khí rùng mình | **Viền cam đỏ nhấp nháy + gợn sóng nhiệt dọc mép** |
| **Mất Não nặng (`≥72%`)** | Tiếng đàn trầm lệch tông + nhịp tim bịp-bụp | Đôi mắt trắng + **Bàn Tay Bóng Tối** bò vào vặn lửa nhỏ lại! |
| **Mưa & Sét mùa Xuân** | Tiếng mưa *lách tách* dày dần → **tĩnh lặng `0.3s` trước chớp** → *ĐOÀNG!* | Flash trắng `2` frame rồi tắt → khói bốc từ rương/bụi cây |

---

## 2. Bản thiết kế SFX tự sinh offline (ánh xạ thẳng vào `08-am-thanh/`)

| Hành động / Sinh vật | Cách tổng hợp `numpy/scipy` (mô phỏng nhanh, sạch!) | Chữ nổ gợi ý trên hình |
|---|---|---|
| **Chặt thông (`Axe`)** | Thump thấp `120→55Hz` (`90ms`) + noise bandpass `600–1400Hz` (`45ms`); nhát đổ thêm tiếng *răng rắc* nhiều burst | **`CỘP!`** → **`RẮC!`** |
| **Gãy công cụ** | Hai burst noise giòn `1.8kHz` + `900Hz` cách nhau `40ms` + tiếng rơi *tạch* | **`RẮC!!`** |
| **Đập đá / vàng (`Pickaxe`)** | Sin kép kim loại `1.8kHz + 2.7kHz` decay nhanh `110ms` + cát vỡ | **`KENG!`** |
| **Đánh lửa (`Flint`)** | Noise high-pass `3.5kHz` `25ms` → burst `whoosh` bandpass quét `300→900Hz` | **`TÁCH!`** → **`PHÙ!`** |
| **Xiên nướng / Chạm lửa** | Noise high-pass `2.5–6kHz` rung biên độ (`sizzle` `400–800ms`) | **`XÈO!`** |
| **Nấu xong Nồi Nấu Ăn** | Tiếng bọt sôi (LFO sin `400Hz` ngẫu nhiên) → **chuông `ding` `1046Hz + 2093Hz`** | **`TING!`** |
| **Ếch quật lưỡi** | Quét pitch cao `350→800Hz` cực nhanh `40ms` + slap thấp | **`BỐP!`** |
| **Quét rơi đồ / Đập Búa** | Impact trầm `90Hz` + `3` tiếng gõ gỗ lệch pitch dần | **`RẦM!`** |
| **Lật trang Sổ Tay** | Noise lọc `1.2–4kHz` envelope nhanh mềm `180ms` | **`SOẠT`** |
| **Sáo Ngủ (`Pan Flute`)** | `4` nốt sáo trúc pentatonic (`FluidSynth` hoặc sin + breath noise nhẹ) | `♪ ~` |
| **Tê Giác Máy húc** | Riser cơ khí răng cưa + va chạm trầm `50Hz` + rung lò xo | **`RẦMMM!`** |
| **Tia Sét / Chó Lửa nổ** | Flash crack `2–8kHz` `20ms` → boom lowpass `180Hz` kéo dài `900ms` | **`ĐOÀNG!`** |
| **Bàn Tay Bóng Tối rụt** | Scratch thấp đảo ngược + hiss tắt lửa | **`XÈO!`** |

---

## 3. Thư viện Diễn xuất Vi mô 3 nhịp (`Anticipation → Action → Recoil`)

Dùng khi viết chi tiết từng shot cho `RIG.draw(ctx, pose(...))`:

| Động tác | Nhịp 1: Chuẩn bị (`20%`) | Nhịp 2: Hành động chính (`35%`) | Nhịp 3: Phản lực (`45%`) |
|---|---|---|---|
| **Vung Rìu / Cuốc** | Ngả lưng ra sau, tay kéo cao qua vai | Bổ vút xuống góc `110°`, **nhấn 1–2 frame rung** | Tay dội nhẹ lên `15°`, lá/mảnh đá bắn ra |
| **Ôm bụng đói (`<30%`)** | Chùng vai cúi đầu | Hai tay ép bụng, thân gập nhẹ + run biên độ nhỏ | Hít thở ngắt quãng, dấu giọt mồ hôi |
| **Lạnh run mùa Đông** | Rụt cổ khép 2 khuỷu tay | Run tần số cao `sin(t*28)*2.5px` | Hơi thở khói trắng bay lên mỗi `1.2s` |
| **Bị Ếch quật rơi đồ** | Giật nảy ngửa người | Vòng sáng hit đỏ `2` frame, tay vung mất thăng bằng | Vật phẩm xoay tròn văng parabol xuống đất |
| **Nhặt đồ / Lượm rác** | Quỳ/cúi sâu thấp `y+24` | Tay vươn chạm đất, vật co nhỏ bay về túi | Đứng bật lên, toast tên món bật nhẹ |
| **Châm lửa lúc cận đêm** | Hai tay run co sát mặt | Tia lửa loé sáng trắng `2` frame | Vòng sáng bùng rộng đẩy lùi bóng tối, vai thả lỏng |
| **Quẹt trượt đốt cháy nồi** | Quay ngoắt cầm đuốc sát quá | Đốm lửa đỏ bén bệ gỗ → bùng cột lửa vàng | Nhảy lùi 1 bước, mắt mở to chữ `O`, mồ hôi tuôn |
| **Thổi Sáo Ngủ** | Nâng 2 tay đặt ngang miệng | Thân hơi nghiêng nhịp nhàng theo làn sóng âm | Hít sâu thả vai khi quái gục ngủ |

---

## 4. Bảng Chuyển Sắc Ánh Sáng (`inkcore.PAL` — 100% khóa hợp lệ!)

| Bối cảnh / Mùa | Nền giấy / Grade chính | Màu nhấn tương phản | Hiệu ứng môi trường |
|---|---|---|---|
| **Thu (Ban ngày)** | `paper` → `paper_dk` | `umber`, `sage`, `fire_lt` (lá rụng) | Gió thổi lá rơi chéo chậm |
| **Chạng vạng (`Dusk`)** | `mix("paper","dusk",0.35)` | `fire`, `dusk_dk` | Bóng dài, rìa tối ấm |
| **Đêm (`Night`)** | `night` + lỗ sáng `night_light(..., amount=0.0)` | `fire_lt`/`fire` (duy nhất rực sáng!) | Mắt trắng rình ngoài vòng lửa |
| **Trăng Rằm (`Full Moon`)** | `mix("dusk","white",0.28)` | `cream`, `dusk_dk` | **Không cần đuốc**, sáng xanh lạnh toàn khung |
| **Đông (`Winter`)** | `mix("paper_lt","dusk",0.14)` | `red` (khăn/băng), `fire` (Đá Nhiệt) | Tuyết rơi dày + băng trắng 4 góc |
| **Xuân (`Spring`)** | `mix("paper","sage",0.22)` | `dusk`, `white` (chớp sét) | Mưa chéo dài + flash trắng khi chớp |
| **Hè (`Summer`)** | `mix("paper","fire_lt",0.20)` | `fire_dk`, `red` (lửa nổ) | Viền nóng cam + gợn sóng nhiệt |
| **Sa Mạc Bão Cát** | `mix("paper_dk","umber_lt",0.50)` | `umber_dk`, `cream` | Dải cát chéo uốn lượn che tầm mắt |
| **Hang Động (`Caves`)** | `mix("night","ink_soft",0.45)` | `white` + xanh nhạt (Quả Đèn) | Quầng sáng mềm quanh đèn đặt đất |
| **Đảo Mặt Trăng** | `mix("paper_lt","white",0.45)` | `dusk` nhẹ, `ink_mist` | Không khí lạnh trong, mắt Khai Sáng trên HUD |

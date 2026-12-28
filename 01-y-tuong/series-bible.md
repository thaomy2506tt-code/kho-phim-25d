# SERIES BIBLE — XỨ MỰC (ST1M)
*Sinh tồn một mình — kể chuyện người dẫn chuyện + lời thoại Vối.*

Phiên bản 1.2 · 2026-12-28 · Trạng thái: **ĐÃ DUYỆT v1.0 (gameplay) · ĐÃ DUYỆT điều chỉnh v1.1 (kể chuyện) · ĐÃ DUYỆT v1.2 (4 chỉ số Đói · Mất não · Máu · Bị ướt, mở đầu A+) — đã vào `scene.py`/`hud.py`**

> **Điều chỉnh v1.2 (chủ xưởng chốt 2026-12-28 — đã vào `scene.py`):**
> - **4 chỉ số sinh tồn: Đói · Mất não · Máu · Bị ướt** — **bỏ Khát**; thêm **% Máu (HP)** với 3 nguồn rút máu: LẠNH (Bị ướt ≥ 72%) 5.8%/s · Đói ≥ 72% 0.78%/s · **11 nhịp Bóng Mực cắn × 3.5%**.
> - Ngưỡng: Đói / Mất não / Bị ướt **≥ 72%** đỏ + `!` (cao = xấu); **Máu ≤ 35%** đỏ + `!` NGUY HIỂM, **≤ 60%** vàng "yếu". Đói/Mất não/Bị ướt làm tròn xuống; Máu làm tròn lên.
> - **Mở đầu A+:** shot 1 mắt trắng khổng lồ mở sớm + 3 vòi mực; A5 mắt trắng trong lòng chữ "Ố" của "TỐI."; A4 gợn sóng hoá con mắt cuối shot 19; whisper "Vối…".
> - **21 dòng "chữ nói" nhịp liên tục** bám sát hình (bỏ phụ đề rời rạc kiểu v2.0).

> **Điều chỉnh v1.1 (theo chủ xưởng chốt 2026-12-28):**
> - Chuyển từ *"đang chơi game"* sang **kể chuyện thuần**: Vối rơi xuống Xứ Mực, không phải người chơi trong game.
> - Người dẫn chuyện kể **ngôi thứ ba** ("Vối bị kéo vào Xứ Mực…"), xen **lời trực tiếp của Vối** (giọng khác nhịp, câu ngắn).
> - **Bỏ con trỏ chuột / nút bấm**; HUD giữ **dạng nhiệm vụ** và thêm **dải chỉ số sinh tồn**.
> - Shot 1 mở bằng **Vối rơi xuống mực, đôi mắt trắng khổng lồ mở ra bên dưới**.

## 0. Câu chốt
> **"Đừng để trời tối."**

Một cô bé/cậu bé tên **Vối** rơi xuống **Xứ Mực** — thế giới giấy da chỉ vẽ bằng mực đen, nơi chỉ có chữ "Vối" viết trên tay áo là manh mối duy nhất về mình. Mỗi tập là một **Ngày** sinh tồn: nhặt đồ, dựng lửa, chống đói, giữ Máu, và sống sót qua màn đêm nơi **Bóng Đói** thức giấc.
Người dẫn chuyện kể ở ngôi thứ ba, giọng trầm, chậm rãi, như đọc một câu chuyện cổ tích đen; Vối chỉ nói những câu ngắn, thật, đúng lúc sợ hoặc lúc vui.

## 1. Định dạng
- Shorts dọc **1080×1920**, **30 fps**, **48–60 giây/tập** (tập 01: 56s), tiếng Việt, phụ đề cứng.
- Khung hình **2.5D skeleton** nhìn chếch kiểu minh họa truyện; camera có push-in / lia điện ảnh; không có yếu tố "giao diện game" kiểu con trỏ hay nút bấm.
- **Lớp kể chuyện trên màn hình (vẽ tay tối giản)**: khung `NGÀY N` + chân dung + đồng hồ Ngày/Chạng Vạng/Đêm; **dải 4 chỉ số sinh tồn** `Đói · Mất não · Máu · Bị ướt`; **dải Nhiệm vụ** khi đi nhặt đồ; popup chỉ tên món đồ; **sổ tay** thay bảng chế tạo; **biển tên** khi có vật phẩm/sinh vật mới. Không che nhân vật, không rối mắt.
- **Chữ nói (phụ đề)**: các câu ngắn nhịp liên tục bám sát hình (tập 01: 21 dòng), chữ trắng viền mực, tự xuống dòng cân đối, ưu tiên ngắt sau dấu câu.
- **Âm thanh**: TTS `vi-VN-NamMinhNeural` (edge-tts 7.4.2) cho người dẫn chuyện + lời Vối; BGM + SFX tự sinh 100% nguyên bản (numpy/scipy); master 48 kHz stereo, chuẩn ~−15 LUFS, true peak ≤ −1 dBFS.
- Tên tập: **`[ST1M] Ngày N – <Biến cố/Vật phẩm>`** — vd `[ST1M] Ngày 1 - Bóng Tối Đầu Tiên`.

## 2. Thế giới: XỨ MỰC
- Thế giới **giấy da ngà** vẽ bằng **mực đen**. Bảng màu: mực đen + giấy ngà + **cam lửa** (màu duy nhất được phép rực lên) + **đỏ son** (nguy hiểm).
- Ban ngày: đồng cỏ trống, rừng thông mực, mỏm đá, bãi cỏ khô.
- Hoàng hôn: đồng hồ ngày quay vụt — chạng vạng chỉ kéo dài **3 nhịp tick**.
- **Đêm = mực loang** từ bốn mép màn hình chảy vào ("mực sống"). Trong mực có **Bóng Đói**: sinh vật mực, mắt trắng, tay dài như nét bút lông; chỉ chừa vòng sáng quanh lửa.
- **Luật Mất tỉnh táo**: khi **Mất não ≥ 72%**, **Bóng Mực** (bóng mực đen nhỏ, mắt trắng, miệng răng cưa trắng) sinh ra từ vũng mực, bò sát đất lao tới **cắn** — mỗi cú cắn trừ thẳng **3.5% Máu**; chúng sợ lửa, tan khi gặp vòng sáng.
- **Luật Lực sinh tồn**: **Đói ≥ 72%** (MỆT) làm Máu rỉ **0.78%/s**; **Bị ướt ≥ 72%** (LẠNH) làm Máu rỉ **5.8%/s**.
- **Lửa là trục sống còn**: đuốc cạn dần theo thời gian; lửa trại giữ vòng sáng lớn hơn.
- **Đôi mắt lớn** trong mực: sinh vật ẩn khổng lồ chỉ quan sát — xuất hiện ở mở đầu, shot 2 (mắt trong chữ "Ố"), shot 14–15 và khép lại ở shot 17; tàn ảnh hoá con mắt ở cuối shot 19.

## 3. Nhân vật chính: VỐI
- Rơi xuống Xứ Mực, **không nhớ gì** — chỉ thấy chữ "Vối" viết trên tay áo (bí ẩn mùa 1: ai viết?).
- Dáng gầy, áo choàng giấy nâu vá, tóc mực rối, mắt mực tròn, biểu cảm nét vẽ.
- Tính cách: gan lỳ, tò mò, ít nói — sợ thật khi đêm xuống nhưng vẫn biết tự trấn an ("Chỉ cần lửa không tắt.").
- Mục tiêu mùa 1: sống qua 7 ngày đầu, bước vào **Lễ Hội Đèn Mực** mùa đông.

## 4. Công thức 1 tập (48–60s)
| Giây | Nhịp | Nội dung |
|---|---|---|
| 0–4 | **HOOK** | Câu lạnh sống lưng + hình ảnh mạnh (Vối rơi xuống mực / đôi mắt trắng / luật "đừng để trời tối"), cắt cứng |
| 4–10 | Mở màn | `NGÀY N`, Vối tỉnh dậy, mục tiêu hôm nay hiện thành dải **Nhiệm vụ** |
| 10–27 | **TÌM ĐỒ** | Nhặt nguyên liệu / dựng lửa / sổ tay — cắt nhanh 1–1.5s, popup tên món đồ |
| 27–44 | **BIẾN CỐ** | Đêm / quái / cái bẫy / vị khách lạ — cao trào; chỉ số Mất não vọt đỏ, Máu tụt |
| 44–56 | **CHỐT** | Cliffhanger + câu chốt (của Vối hoặc người dẫn chuyện), cắt cứng sang đen — không outro |

Mỗi tập phải có **ít nhất 1 thứ mới**: vật phẩm, sinh vật, luật chơi hoặc câu hỏi mới.

## 5. Lộ trình mùa 1 — "7 Ngày Đầu"
| Tập | Tên | Thứ mới |
|---|---|---|
| 01 | Ngày 1 – Bóng Tối Đầu Tiên | Nhặt cỏ/cành/đá lửa → craft Bó Đuốc → đêm đầu gặp Bóng Đói; ra mắt 4 chỉ số (Đói · Mất não · Máu · Bị ướt) và Bóng Mực |
| 02 | Ngày 2 – Miếng Ăn Đầu Tiên | Bẫy thỏ / quả rừng, phát hiện Bóng Đói sợ lửa |
| 03 | Ngày 3 – Kẻ Trộm Trong Sương | Sinh vật lấy trộm đuốc/cỏ khi Vối quay lưng |
| 04 | Ngày 4 – Bàn Vẽ | Craft bàn chế tạo đầu tiên, mở khóa công thức mới |
| 05 | Ngày 5 – Tuyết Đầu Mùa | Mùa đông về, hé lộ Lễ Hội Đèn Mực |
| 06–07 | Ngày 6–7 – Chuẩn Bị Lễ Hội | Chỗ trú, dự trữ đồ ăn, hé lộ sự kiện |
| 08+ | **Lễ Hội Đèn Mực** (chuỗi tập sự kiện) | Mỗi tập 1 vật phẩm lễ hội: "Đuốc Kẹo Quế", "Mũ Len Đỏ", "Đèn Lồng Mực"… — nhân vật khách mời mang tới |

## 6. Quy tắc sản xuất của xưởng (kho-phim-25d)
1. **Làm mới 100%** — không dùng video/art/code/nhân vật/công thức từ thư mục cũ.
2. Không dùng asset gốc của Klei — chỉ lấy cảm hứng phong cách.
3. Trình duyệt từng giai đoạn: **kịch bản → rig/art → render → xuất phim**.
4. Kỹ thuật **2.5D skeleton** (xương + IK), render code trong `07-render/`, xuất MP4 vào `09-kho-phim/`.
5. Giọng: `vi-VN-NamMinhNeural` — người dẫn chuyện `rate +8% · pitch −3Hz · volume +5%`; câu có chữ "Vối" `rate +10% · pitch +20Hz · volume +15%`; câu quá dài khung tự tăng rate tới `+16%`; whisper "Vối…" `rate +4% · pitch −4Hz · volume −6%` (nhỏ, đặt t = 0.45s).
6. Âm thanh: TTS cắt lặng đầu/đuôi, trộn theo mốc tuyệt đối; BGM + SFX tự sinh (numpy/scipy), duck theo giọng đọc, master ~−15 LUFS.
7. Không con trỏ chuột trong bất kỳ khung hình nào.

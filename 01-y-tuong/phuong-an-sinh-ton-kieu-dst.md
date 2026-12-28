# PHƯƠNG ÁN SINH TỐN KIỂU DST — % Máu (HP), bỏ Khát, và Bóng Mực

Phiên bản 1.1 · Trạng thái: **ĐÃ DUYỆT** (chủ xưởng chốt 2026-12-28) — **đã vào `scene.py` + `hud.py`**, đã kiểm chứng trên frame preview; bản dựng cuối **ĐÃ DUYỆT** và đã ghi official: `06-shotlist/frames/shot_01..19.png` + storyboard + MP4 `09-kho-phim/xu-muc-tap01-ngay1-bong-toi-dau-tien.mp4`.

> Lịch sử: bản 1.0 (CHỜ DUYỆT, preview tạm trong `07-render/cache/`) → chủ xưởng duyệt → port vào `scene.py`/`hud.py` (bản 1.1 này). Các file preview ở §9 vẫn là ảnh chụp lúc trình duyệt (dạng tạm) — bản chính thức là frame render từ `scene.py`.

Người dùng gửi: *"lên phương án giống DST nhất có thể và thêm vào % máu nữa, đây là thế giới của mực nên nó phải được mô tả rõ, đói cũng có thể gây mất máu, hoặc các hiệu ứng kèm theo như mất não gây hiệu ứng các bóng mật đen tấn công làm mất máu, lạnh cũng thế. hãy bỏ vấn đề khát đi cho nhân vật dễ thở hơn, thay vào đó là máu."*

---

## 0. Tóm tắt vận động

- **Bỏ Khát hoàn toàn** — không còn dải Khát, không còn trạng thái Khát, không còn hiệu ứng Khát.
- **4 chỉ số sinh tồn** thay thế: **Đói · Mất não · Máu · Bị ướt**.
  - `Đói · Mất não · Bị ướt`: **thanh đầy = xấu** (DST), ngưỡng đỏ ≥ 72%.
  - `Máu`: **thấp = xấu** (tính chất "% máu" — càng tụt càng nguy hiểm), ngưỡng đỏ ≤ 35%, ngưỡng "yếu" ≤ 60%.
- **% Máu (HP)** hiển thị trong dải chỉ số (icon tim đỏ) và có nhịp loé đỏ mỗi lần Máu bị rút (bóng mực cắn, lạnh, đói).
- **Thế giới của mực được mô tả rõ** (đoạn §1) và sẽ được phản ánh trong narration (đoạn §8, tùy chọn).
- **Mất não ≥ 72%** → **Bóng Mực** (sinh vật mực) xuất hiện và tấn công làm rút máu (11 nhịp cắn × 3.5%).
- **Đói ≥ 72%** → Máu rỉ đều (0.78%/s); **Bị ướt ≥ 72% (LẠNH)** → Máu rỉ đều (5.8%/s).
- Giữ nguyên 2 điểm đã chốt: công thức nhiệm vụ **2 Cỏ Khô · 2 Cành Khô · 1 Đá Lửa**; thanh đuốc **62% → 31%**.

---

## 1. Thế giới của Xứ Mực được mô tả rõ

> **Xứ Mực là một thế giới bản đồ "giấy da":** không gian được vẽ bằng **mực đen** trên giấy ngà; ban ngày là đồng cỏ trống, rừng thông mực, mỏm đá, bãi cỏ khô. Ban đêm, **mực tràn vào từ bốn mép màn hình** và lộ dạng màng đen loang — đó là lúc "trời tối". Có hai luật nền (đã có sẵn trong v2, giữ nguyên):

1. **Luật Mất tỉnh táo** — khi **Mất não** vượt ngưỡng **72%**, thế giới mực "thức giấc": các **Bóng Mực** sinh ra từ vũng mực loang, là bóng mực đen nhỏ bò sát đất (mắt trắng sáng, miệng rách hình răng cưa trắng), chúng lao tới **cắn** — mỗi cú cắn trừ thẳng **3.5% Máu**.
2. **Luật Lực sinh tồn** — **Đói ≥ 72%** (cồn cào, cơ thể cạn kiệt) và **Bị ướt ≥ 72% (LẠNH)** (không khí lạnh đánh thức bản năng sinh tồn) khiến **Máu rỉ đều** theo tốc độ 0.78%/s (đói) hoặc 5.8%/s (LẠNH).

**Lửa là trục sống còn** — đuốc, ngọn lửa trại giữ vòng sáng; Bóng Mực sợ lửa, Bóng Đói cũng chỉ chừa vòng sáng quanh lửa. **Lễ Hội Đèn Mực** (mùa đông) là điểm kết thúc mùa 1.

---

## 2. 4 chỉ số sinh tồn (spec chi tiết)

Dải thứ tự: **Đói · Mất não · Máu · Bị ướt**. Mỗi chỉ số là vòng tròn %; hạn tick đỏ nằm trong vòng tròn, chỉ số ở đạt hạn thì vòng + số % chuyển **đỏ nhấp nháy** + dấu `!` + chữ hiệu ứng.

| Chỉ số | Icon | Đơn vị | Quy ước | Ngưỡng đỏ (crit) | Chữ stage | Chữ hiệu ứng (crit_sub) |
|---|---|---|---|---|---|---|
| Đói | bát cơm | cao = xấu | ≥ 72% đỏ | ≥ 0.72 | <0.45: *chưa đói* · 0.45–<0.72: *đói bụng* · ≥0.72: **MỆT** | *phải kiếm ăn* |
| Mất não | vòng xoáy | cao = xấu | ≥ 0.72 đỏ | ≥ 0.72 | <0.45: *tỉnh táo* · 0.45–<0.72: *bất an* · ≥0.72: **ẢO GIÁC** | *Bóng Mực tấn công* |
| Máu | tim đỏ | thấp = xấu | ≤ 0.35 đỏ | ≤ 0.35 | >0.60: *ổn định* · 0.35–≤0.60: **yếu** · ≤0.35: **NGUY HIỂM** | *sắp gục · phải ăn* |
| Bị ướt | mây | cao = xấu | ≥ 0.72 đỏ | ≥ 0.72 | <0.35: *khô ráo* · 0.35–<0.72: *ẩm ướt* · ≥0.72: **LẠNH** | *phải sưởi ấm* |

Quy ước hiển thị %:
- Đói / Mất não / Bị ướt (cao = xấu): làm tròn **xuống** — chỉ báo đỏ/`!` khi giá trị đã chạm đạt ngưỡng (vd 72% chỉ xuất hiện khi ≥ 72%).
- Máu (thấp = xấu): làm tròn **lên** — chữ % chỉ xuống dạng "35%" khi thực sự ≤ 35% (NGUY HIỂM); trước đó hiển thị "36%", "37%…" cho tới khi tụt tới 35%.
- Vòng tròn: cung % theo giá trị; vạch đỏ giới hạn nằm ở ngưỡng (72% cho Đói/Mất não/Bị ướt; 35% cho Máu).
- Nhịp loé đỏ cho vòng Máu khi Máu bị rút (mỗi cú cắn / lần rỉ máu, ~0.55s), kể cả khi Máu chưa tới ngưỡng crit; khi Máu ≤ 35% thì toàn bộ vòng + số % + chữ hiệu ứng chuyển đỏ nhấp nháy (như các chỉ số khác).

---

## 3. Máu (% HP) — công thức tổng hợp

Máu là **% còn lại** (100% = tốt, 0% = gục). Máu bắt đầu 100% khi dải chỉ số xuất hiện (t ≈ 4.45s) và bị rút theo 3 nguồn:

| Nguồn | Điều kiện | Tốc độ | Giai đoạn |
|---|---|---|---|
| LẠNH (Bị ướt ≥ 72%) | Bị ướt ở ngưỡng đỏ | **5.8%/s** | t ≈ 4.45 → 6.23 (≈ 1.78s → mất ~10.3%) |
| Đói ≥ 72% (MỆT) | Đói ở ngưỡng đỏ | **0.78%/s** | t ≈ 27.04 → 54.0 (≈ 26.96s → mất ~21.0%) |
| Bóng Mực cắn (Mất não ≥ 72%) | 11 nhịp cắn, mỗi nhịp trừ thẳng **3.5%** | — | mỗi nhịp tại các thời gian bên bảng §4 |

Tổng thiệt hại ≈ 69.8% → còn ≈ **30.2%** khi kịch bản kết thúc (t = 54.0s).

Bảng mốc (điểm quan sát trong storyboard):

| t (s) | Đói | Mất não | Máu | Bị ướt | Ý nghĩa |
|---|---|---|---|---|---|
| 4.45 | 34% | 12% | **100%** | 84% (LẠNH) | dải xuất hiện; lạnh bắt đầu rỉ Máu |
| 6.23 | 38% | 11% | ~90% | 72% (đã rời ngưỡng LẠNH) | hết LẠNH |
| 26.32 | 76% | 72%+ (ẢO GIÁC) | ~90% | 8% | Mất não tới ngưỡng → Bóng Mực xuất hiện |
| 27.04 | 72%+ (MỆT) | 76% | ~90% | 8% | Đói tới ngưỡng → Đói rỉ Máu |
| 31.28 | 74% | 89% | 69% | 7% | sau 5 cú cắn (5 × 3.5% = 17.5%) |
| 32.0 | 74% | 82% | 68% | 7% | shot 13 (Bóng Mực tan, Bóng Đói chỉ sợ lửa) |
| 38.12 | 79% | 86% | **60%** | 5% | Máu xuống ngưỡng "yếu" |
| 38.57 | 79% | 86% | 56% | 4% | 7 cú cắn |
| 42.10 | 81% | 91% | 43% | 4% | 10 cú cắn |
| 43.52 | 81% | 85% | 38% | 4% | 11 cú cắn (cú cắn trong shot 16) |
| 47.74 | 84% | 50% | **35%** | 4% | Máu chạm ngưỡng **NGUY HIỂM** (≤35%) |
| 51.0 | 87% | 36% | 32% | 3% | bắt đầu "Ngày thứ hai" (HUD ẩn) |
| 54.0 | 87% | 36% | ~30% | 3% | kịch bản kết thúc |

Timeline đầy đủ (mốc nhịp cắn): 27.90, 28.80, 29.70, 30.60, 31.28, 37.42, 38.55, 39.72, 41.00, 42.10, 43.52 (xác suất 3.5% mỗi nhịp).

---

## 4. Bóng Mực — thiết kế, xuất hiện, cắn

**Bóng Mực** là sinh vật mực: thân mực đen bóng (~96×62 đơn vị gốc), lưng gù có gai mực, hai tay dài vuốt nhọn, **hai mắt trắng sáng** (hình hạnh nhân, con ngươi khe dọc theo hướng nhìn), **miệng rách thành hình răng cưa trắng**. Đuôi mực ngoằn ngoèo; chúng **sợ lửa** (tan ra khi trùng vòng sáng lửa).

**Xuất hiện / cắn** (khi Mất não ≥ 72%):

| Nhịp | t (s) | Shot | Vị trí | Thông tin |
|---|---|---|---|---|
| 1 | 27.90 | s12 | con #1 (x=560, y=1336, facing +1) | lao tới cắn |
| 2 | 28.80 | s12 | con #2 (x=872, y=1352, facing −1) | cắn |
| 3 | 29.70 | s12 | con #1 | cắn |
| 4 | 30.60 | s12 | con #2 | cắn |
| 5 | 31.28 | s13 | con (x=752, y=1330, facing −1) | cắn (vừa khi Bóng Đói trồi lên; Bóng Mực tan theo lửa vung đuốc) |
| 6 | 37.42 | s14 | con (x=484, y=1350) | cắn trộm ở dưới chân Vối (trong bóng tối) |
| 7 | 38.55 | s15 | imp đuôi phải (vx0+205) | cắn khi Vối lùi |
| 8 | 39.72 | s15 | imp đuôi trái (vx0+122) | cắn |
| 9 | 41.00 | s15 | imp đuôi phải | cắn |
| 10 | 42.10 | s15 | imp đuôi trái | cắn |
| 11 | 43.52 | s16 | con gần tay cầm đuốc | cắn tay Vối |

Trong mỗi shot, các con Bóng Mực xuất hiện theo nhịp (rise), có lunge/mouth theo từng nhịp cắn, được vẽ **sau** các lớp night_light/firelight (trên nền đã sáng), đúng vị trí quanh chân Vối trong s12–s16.

---

## 5. Hiệu ứng kèm theo (FX)

1. **Vết cắn**: 3 vệt vuốt (mực sẫm) + giọt đỏ son bắn ra tại mép miệng con cắn; Vối giật mình (kick/flinch: lệch vị trí, co cơ, bụng hụt) trong ±0.4s sau mỗi nhịp cắn.
2. **Nhịp loé đỏ của vòng Máu** (`mau_pulse`): 1 ngay khi cú cắn → tắt dần ~0.55s; gợn nhẹ khi LẠNH rỉ Máu (từ 4.45s, nhịp nhẹ).
3. **Viền đỏ pulse toàn khung** mỗi cú cắn (0.5s, phủ nhẹ ở viền khung) + **sắc xanh-xám lạnh** khi Bị ướt ở ngưỡng LẠNH (t 4.45–6.2s).
4. **Sắc mực loang** khi Bóng Mực xuất hiện; khi chúng tan vào mực (s13, s16), thân lún xuống vũng mực và **giọt/vũng mực bắn lên**.
5. **Tag "Bóng Mực"** xuất hiện lần đầu (s12, nhỏ, kiểu tag sinh vật).
6. Vòng tròn Máu trong HUD: khi bị rút, viền vòng nhấp nháy đỏ (độ dày vòng tăng theo pulse).

---

## 6. Bảng đối chiếu DST (tính năng / thay thế / chênh lệch có chủ đích)

| Tính năng DST | Thay thế trong XỨ MỰC (original) | Chênh lệch có chủ đột |
|---|---|---|
| Hunger / Đói | **Đói** | — |
| Sanity | **Mất não** | ngưỡng crit: DST mất tỉnh táo (≤50–15%) → mắt mở trong đêm; ở đây **Mất não ≥ 72%** → **Bóng Mực** xuất hiện & cắn (gần sát nhất vốn có) |
| Health | **Máu** | **Máu thêm hiển thị %** + rút đều theo Đói/LẠNH/các cú cắn; DST chết = mất lượt; ở đây "NGUY HIỂM ≤35%" = sắp gục |
| Wetness | **Bị ướt** | giữ; **Bị ướt ≥ 72% (LẠNH)** → Máu rỉ đều 5.8%/s (DST: LẠNH không trừ máu) |
| Khát (Thirst) | **bỏ** | theo yêu cầu chủ xưởng |
| Night Monster (Grue) | **Bóng Mực** (bóng mực đen, mắt trắng, miệng răng cưa trắng) | thiết kế mới original; tấn công = cắn (rút 3.5% Máu mỗi nhịp), không phải sát thương |
| Mặt trăng / Them | không dùng | — |
| Đếm ngày / mùa | giữ (8 phút/ngày, mùa 70 ngày, "LỄ HỘI ĐÈN MỰC · Còn 6 ngày") | — |
| Luật trước – lore sau | giữ (câu luật "đừng để trời tối") | — |
| Bóng tối là một ai đó | Bóng Mực xuất hiện từ vũng mực khi Mất não ≥ 72% | — |
| Lửa là trục sống | giữ | — |

2 điểm đã chốt (giữ nguyên): công thức nhiệm vụ **2 Cỏ Khô · 2 Cành Khô · 1 Đá Lửa**; thanh đuốc **62% → 31%** (shot 15).

---

## 7. Mở đầu — đã chốt **A+** (giống DST nhất có thể, đã vào `scene.py`)

Đánh giá nằm trong `phan-tich-lore-dst.md` §4 (A/A+/B). Chủ xưởng chọn **A+** = A + A5 + A4 + s01 v3 + whisper:

Trọng tâm đã triển khai:
- **A (bắt buộc)**: 2 câu dẫn (shot 1: *"Vối bị kéo vào Xứ Mực…"*; shot 3: *"…tay áo đã có sẵn một chữ…"*).
- **s01 v3 (hình shot 1)**: đôi mắt trắng khổng lồ mở sớm (lt 0.28–0.66) + 3 vòi mực vươn quấn gót/vạt áo Vối.
- **A5 (mảnh shot 2, lt 2.04–2.50, t ≈ 4.04–4.50)**: mực tràn kín lòng chữ "Ố" của chữ **"TỐI."**, hai đốm mắt trắng mở ra liếc nhanh rồi chớp tắt.
- **A4 (mảnh shot 19, lt ~0.98–1.985, t ≈ 54.98–55.985)**: sau giọt mực trắng "tõm", vòng gợn trắng cuối biến thành hình một con mắt: khép → hé mở → nhìn quanh (liếc trái→phải) → khép hẳn, rồi tắt vào đen (im lặng).
- **Audio**: tiếng thì thầm *"Vối…"* rất khẽ ở shot 1 (t = 0.45s, gain 0.55 trong mix, rate +4% · pitch −4Hz · volume −6%).

Phương án B (B1/B2) không chọn (rối hook 0–0.45s hoặc phá cấu trúc 19 shot).

Hai điểm giữ: công thức 2 Cỏ Khô · 2 Cành Khô · 1 Đá Lửa; thanh đuốc 62% → 31%.

---

## 8. Điều chỉnh lời kể — đã áp dụng thành **21 dòng "chữ nói" v2.1**

Các điều chỉnh đề xuất đã được duyệt và gộp vào `LINES` 21 dòng nhịp liên tục (xem đầy đủ ở `../02-kich-ban/da-duyet/tap-01-v2-ke-chuyen.md` §2 và `scene.py` `LINES`):

| Vị trí | v2.0 | v2.1 (đang dùng) |
|---|---|---|
| Shot 1 (0.10–2.10) | *Vối rơi xuống Xứ Mực…* | **"Vối bị kéo vào Xứ Mực…"** |
| Shot 3 (4.75–7.58) | *Tỉnh dậy giữa đồng cỏ, trên tay áo chỉ có một chữ…* | **"Tỉnh dậy giữa đồng cỏ, tay áo đã có sẵn một chữ…"** |
| Shot 11 (24.08–26.75) | *Mực bắt đầu tràn vào từ bốn phía.* | **"Đêm xuống, mực sống tràn vào từ bốn phía."** |
| Shot 14 (36.75–38.30) | *Vối lùi lại, vấp phải hòn đá.* | **"Bóng Mực bâu lấy chân."** (lùi bước/thanh đuốc đi cùng lời "Lửa ơi, đừng tắt…!" ở shot 15) |
| Các shot còn lại | 13 dòng dẫn + 8 câu Vối rời rạc | 21 dòng nhịp liên tục bám hình (thêm "Hai cành khô.", "Bóng Mực lao tới cắn.", "Tránh ra!", "Chỉ cần lửa không tắt.", "Ngày mai… phải kiếm gì để ăn."…) |

---

## 9. File ảnh preview (dạng tạm, chụp lúc trình duyệt)

Gauge / hiệu ứng sinh tồn (dải 4 chỉ số Đói · Mất não · Máu · Bị ướt, KHÔNG có Khát):

- `/data/user/0/ai.antigem/files/home/projects/antigravity-repos/kho-phim-25d/07-render/cache/strips/stat_vong_tron_de-xuat.jpg`
  (5 khung: t=5.25 · 16.0 · 28.82 · 43.55 · 48.30)

Hiệu ứng LẠNH (Bị ướt ≥72% → Máu rỉ):

- `/data/user/0/ai.antigem/files/home/projects/antigravity-repos/kho-phim-25d/07-render/cache/strips/hieu_ung_uot_lanh_s03.jpg`

Hiệu ứng Bóng Mực (các nhịp cắn trong s12–s16):

- `/data/user/0/ai.antigem/files/home/projects/antigravity-repos/kho-phim-25d/07-render/cache/strips/hieu_ung_bong_muc_s12_s13.jpg`
- `/data/user/0/ai.antigem/files/home/projects/antigravity-repos/kho-phim-25d/07-render/cache/strips/hieu_ung_bong_muc_s14_s15.jpg`
- `/data/user/0/ai.antigem/files/home/projects/antigravity-repos/kho-phim-25d/07-render/cache/strips/hieu_ung_bong_muc_s16.jpg`

Máu cạn → NGUY HIỂM (≤35%):

- `/data/user/0/ai.antigem/files/home/projects/antigravity-repos/kho-phim-25d/07-render/cache/strips/hieu_ung_mau_crit_s17_s18.jpg`

Mảnh A+ còn thiếu (đề xuất mở đầu):

- A5 (mắt trong chữ "TỐI.", shot 2): `/data/user/0/ai.antigem/files/home/projects/antigravity-repos/kho-phim-25d/07-render/cache/strips/a5_mat_trong_chu_toi.jpg`
- A4 (gợn sóng hoá mắt cuối shot 19): `/data/user/0/ai.antigem/files/home/projects/antigravity-repos/kho-phim-25d/07-render/cache/strips/a4_gon_song_hoa_mat.jpg` và `/data/user/0/ai.antigem/files/home/projects/antigravity-repos/kho-phim-25d/07-render/cache/strips/a4_gon_song_hoa_mat_lon.jpg`
- A (shot 1 v3): `/data/user/0/ai.antigem/files/home/projects/antigravity-repos/kho-phim-25d/07-render/cache/strips/s01_v3_de-xuat.jpg` (+ frame riêng `s01_v3_f0.png` … `s01_v3_f5.png`)

---

## 10. Kết quả duyệt (đã chốt — 2026-12-28)

1. **4 chỉ số `Đói · Mất não · Máu · Bị ướt`, bỏ Khát hoàn toàn** — ĐÃ DUYỆT. Đói/Mất não/Bị ướt cao = xấu, ≥72% đỏ + `!`; Máu thấp = xấu, ≤35% đỏ + `!` NGUY HIỂM, ≤60% vàng "yếu".
2. **Ngưỡng** Đói/Mất não/Bị ướt crit ≥ 72%; Máu crit ≤ 35%, yếu ≤ 60% — ĐÃ DUYỆT. Làm tròn: Đói/Mất não/Bị ướt xuống; Máu lên.
3. **Máu (% HP) + 3 nguồn rút máu**: LẠNH (Bị ướt ≥72%) 5.8%/s · Đói ≥72% 0.78%/s · 11 nhịp cắn × 3.5% (27.90 → 43.52s); timeline 100% @4.45 → ~90% @6.23 → 69% @31.28 → 60% @38.12 → 35% @47.74 → ~31% @54.0 — ĐÃ DUYỆT, đã vào `scene.py`.
4. **Thiết kế Bóng Mực + hiệu ứng cắn** (thân mực đen, gai mực, 2 mắt trắng sáng, miệng răng cưa trắng, sợ lửa; slash + giọt đỏ, flinch Vối, nhịp loé vòng Máu, viền đỏ pulse) — ĐÃ DUYỆT.
5. **A+** (A5 trong chữ "TỐI.", A4 con mắt cuối shot 19, s01 v3 mắt mở sớm + 3 vòi mực, whisper "Vối…") — ĐÃ DUYỆT, đã vào `scene.py` + `build_audio.py`.
6. **Điều chỉnh lời kể** — ĐÃ DUYỆT, gộp thành **21 dòng chữ nói v2.1** (xem §8 + `tap-01-v2-ke-chuyen.md`).
7. **Mở đầu:** chốt **A+**.
8. **Giữ:** nhiệm vụ **2 Cỏ Khô · 2 Cành Khô · 1 Đá Lửa**; thanh đuốc **62% → 31%**.

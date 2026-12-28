# KEYFRAMES — Tập 01 `[ST1M] Ngày 1 – Bóng Tối Đầu Tiên` (bản kể chuyện v2.1)

- 19 khung hình đại diện (1080×1920, 9:16) dựng từ **rig + art thật** — **bản chính thức v2.1** (render lại từ `scene.py` sau khi chủ xưởng duyệt bản dựng cuối 2026-12-28).
- Ảnh gốc: `frames/shot_01.png` … `frames/shot_19.png`
- Bảng tổng hợp: `storyboard_1.jpg` … `storyboard_4.jpg` (5 shot/bảng) · `storyboard_overview.jpg` (toàn bộ 19 shot)
- Dựng lại: `cd 07-render && python3 scene.py` → `cd ../06-shotlist && python3 make_storyboard.py`
- **Định hướng v2.1 (chủ xưởng chốt 2026-12-28, đã vào `scene.py`/`hud.py`):** kể chuyện thuần (Vối rơi xuống Xứ Mực, không phải "đang chơi game"); **bỏ hoàn toàn con trỏ chuột**; **21 dòng "chữ nói" nhịp liên tục** bám sát hình; **4 chỉ số sinh tồn: Đói · Mất não · Máu · Bị ướt** (bỏ Khát, thêm % Máu); **mở đầu A+** (s01 v3 + A5 mắt trong chữ "Ố" + A4 gợn sóng hoá mắt cuối shot 19 + whisper "Vối…"); giữ HUD dạng **nhiệm vụ** và 2 điểm đã chốt: **2 Cỏ Khô · 2 Cành Khô · 1 Đá Lửa**, thanh đuốc **62% → 31%**.

| Shot | Giây | Khung chụp | Nội dung khung hình | Chữ nói trên màn hình (phụ đề) | UI / Overlay |
|---|---|---|---|---|---|
| 01 | 0.0–2.0 | 1.35s | **Vối lộn nhào rơi xuyên mực**, xoáy mực + vệt tốc độ; **3 vòi mực** vươn quấn gót/vạt áo; bên dưới **đôi mắt trắng khổng lồ mở sớm** (lt 0.28–0.66), dõi theo Vối | "Vối bị kéo vào Xứ Mực…" (0.10–2.10) | — (không HUD) · whisper "Vối…" t = 0.45 |
| 02 | 2.0–4.5 | 4.05s | Nền giấy ngà, mặt trời mực bị gạch đỏ; chữ viết tay "ĐỪNG ĐỂ TRỜI TỐI."; **A5:** mắt trắng trong lòng chữ "Ố" (lt 2.04–2.50) | "Nơi có một luật: đừng để trời tối." (2.20–4.68) | Ghi chú "luật số 1 của Xứ Mực" |
| 03 | 4.5–8.0 | 7.30s | Vối tỉnh dậy giữa đồng cỏ, ướt lạnh run, cúi nhìn tay áo có chữ "Vối" | "Tỉnh dậy giữa đồng cỏ, tay áo đã có sẵn một chữ…" (4.75–7.58) → "Vối…?" (7.65–8.25) | HUD trên (`NGÀY 1` · chân dung · clock NGÀY) + **dải chỉ số Đói · Mất não · Máu · Bị ướt** (Bị ướt 84% đỏ `!` LẠNH, Máu 100%) + dải `Nhiệm vụ: Cỏ Khô 0/2 · Cành Khô 0/2 · Đá Lửa 0/1` + banner đáy |
| 04 | 8.0–10.0 | 9.32s | Vối cúi nhặt bụi cỏ khô (9.18) | "Tìm đủ thứ để nhóm lửa." (8.65–11.05) | Popup `Cỏ Khô` · nhiệm vụ Cỏ Khô 1/2 |
| 05 | 10.0–11.5 | 10.72s | Nhặt bụi cỏ khô thứ hai (10.52) | (tiếp dòng trên) → "Hai cành khô." (11.15–12.15) | Popup `Cỏ Khô` · nhiệm vụ Cỏ Khô 2/2 ✓ |
| 06 | 11.5–13.5 | 13.08s | Vối nhặt 2 cành khô (11.70, 11.97), **Thỏ Mực** giật mình nhảy khỏi bụi (12.22) | "Á! Thỏ Mực!" (12.22–13.48) | Popup `Cành Khô` · tên `Thỏ Mực` · nhiệm vụ Cành Khô 2/2 ✓ |
| 07 | 13.5–15.0 | 14.35s | Vối nhặt viên đá lửa (13.92), tia lửa bật ra | "Rồi Vối thấy đá lửa." (13.55–15.12) | Popup `Đá Lửa` · nhiệm vụ Đá Lửa 1/1 ✓ (đủ 3/3, **không còn toast "Nhiệm vụ hoàn thành!"**) |
| 08 | 15.0–18.0 | 16.45s | **Trang sổ tay BÓ ĐUỐC** bung giữa màn hình (vẽ tay: ngọn lửa, 2 Cỏ Khô, 2 Cành Khô, dấu đỏ "XONG!" đóng lên lúc ~16.38); Vối đứng bên phải khoanh tay chờ, reo khi xong | "Cỏ khô, cành khô thành bó đuốc." (15.25–17.45) | Trang sổ tay (không nút bấm, **không con trỏ**) → popup `Bó Đuốc!` |
| 09 | 18.0–20.5 | 19.30s | Vối quẹt đá lửa (18.16, 18.30), giơ Bó Đuốc, lửa cam bùng lên, cười đắc ý | "Vối quẹt đá lửa." (18.05–19.35) → "Cháy rồi!" (19.40–20.30) | **Biển tên `Bó Đuốc` kèm icon ngọn lửa** (18.55–20.45) |
| 10 | 20.5–24.0 | 23.40s | Hậu cảnh ngả cam cháy (chạng vạng), Vối ngẩng nhìn trời, nụ cười tắt dần | "Nhưng chạng vắng chỉ kéo dài ba nhịp." (20.75–23.00) | Clock chuyển CHẠNG VẠNG · "3 nhịp!" + 3 vòng tick (21.3 / 22.0 / 22.7) |
| 11 | 24.0–27.0 | 26.40s | Mực đen tràn vào từ 4 mép khung, vòng sáng đuốc co lại; Vối đảo mắt lo lắng | "Đêm xuống, mực sống tràn vào từ bốn phía." (24.08–26.75) → "Tối rồi…!" (26.83–27.65) | Clock MÀN ĐÊM · vòng sáng đuốc · **Mất não** đỏ `!` (≥72% từ 26.32) |
| 12 | 27.0–31.0 | 30.30s | Trong vòng sáng đuốc giữa biển mực, **Bóng Đói** trồi lên (27.0), vươn tay bút lông về phía Vối; **Bóng Mực** bò khỏi vũng mực lao vào cắn (27.90, 28.80, 29.70, 30.60) | "Rồi từ trong mực, Bóng Đói trồi lên." (27.75–30.25) → "Bóng Mực lao tới cắn." (30.32–31.80) | Thẻ tên `Bóng Đói` (nét đỏ son) · Mất não đỏ `!` · Máu tụt 90→73% + nhịp loé đỏ |
| 13 | 31.0–34.0 | 31.80s | Vung đuốc (hit 31.68): vòng sáng lửa cam bung ra, Bóng Đói tan thành giọt mực; Bóng Mực thứ 5 cắn (31.28) rồi tan | "Tránh ra!" (31.86–32.65) | Vòng sáng + flash ấm |
| 14 | 34.0–38.0 | 37.30s | Vối hạ đuốc thở phào → đói khuỵu xuống "ọc ọc"; trong mực phía trên, **đôi mắt trắng khổng lồ** từ từ mở ra (35.65–37.25); Bóng Mực cắn (37.42) | "Bóng Mực bâu lấy chân." (36.75–38.30) | Mất não vọt đỏ `!` trở lại (≥72% trước 36.75) · Đói đỏ `!` |
| 15 | 38.0–43.0 | 41.90s | Vối lùi từng bước giữa mực, vấp đá, đuốc chập chờn; Bóng Mực đuổi theo cắn (38.55, 39.72, 41.00, 42.10); đôi mắt lớn dõi theo | "Lửa ơi, đừng tắt…!" (38.85–40.35) | Thanh lửa `Bó Đuốc 62% → 31%` (38.8 → 42.6) · Đói / Mất não đỏ `!` · Máu 57% → 43% |
| 16 | 43.0–47.0 | 46.20s | Cận cảnh Vối: ánh lửa hắt lên mặt, nhìn xuống đuốc rồi nhìn vào mực — cười gằn; Bóng Mực cắn tay cầm đuốc (43.52) rồi tan | "Chỉ cần lửa không tắt." (43.65–45.15) | HUD mờ dần; vignette ấm; Mất não rời ngưỡng đỏ |
| 17 | 47.0–51.0 | 50.20s | Vối giơ đuốc cao, bước tới trước bóng tối; đôi mắt lớn chớp chậm rồi khép lại (48.5–49.55), chìm vào mực | "Ngày mai… phải kiếm gì để ăn." (47.65–50.20) | — (Đói đỏ `!`; Mất não đã dịu) |
| 18 | 51.0–54.0 | 53.00s | Kéo lùi xa: Vối bé xíu giữa vòng sáng cam giữa biển mực; chữ mực hiện trên nền tối | — | Thẻ mực **NGÀY 2 — MIẾNG ĂN ĐẦU TIÊN** (51.10); HUD thoát (51.0–51.5) |
| 19 | 54.0–56.0 | 54.66s | Đen tuyệt đối; giọt mực trắng rơi xuống, chạm đáy (54.56) → vệt sóng trắng; **A4:** gợn sóng cuối (lt ~0.98–1.985) hoá con mắt: khép → hé mở → liếc → khép → tắt | — | — |

## Ghi chú thiết kế v2.1

1. **Bố cục HUD trên** (từ giây 4.45 đến 54.0):
   - Hàng 1 (y 0–145): khung `NGÀY 1` + chân dung Vối + đồng hồ Ngày/Chạng vạng/Đêm.
   - Hàng 2 (y 176–242): **dải 4 chỉ số sinh tồn** `Đói` (bát cơm bốc khói) · `Mất não` (vòng xoáy) · `Máu` (tim đỏ) · `Bị ướt` (mây mưa). `Đói/Mất não/Bị ướt`: thanh đầy = **xấu đi**, đỏ son + `!` nhấp nháy khi **≥ 72%**. `Máu`: thấp = xấu — vàng **≤ 60%** ("yếu"), đỏ + `!` **≤ 35%** ("NGUY HIỂM"). Làm tròn: Đói/Mất não/Bị ướt làm tròn xuống; Máu làm tròn lên. Mỗi chỉ số có 1 vòng tròn % + vạch giới hạn + chữ stage + chữ hiệu ứng khi crit.
   - Hàng 3 (y 250–300, chỉ 5.15–17.95s): dải **`Nhiệm vụ: Cỏ Khô 0/2 · Cành Khô 0/2 · Đá Lửa 0/1`** — tích dần rồi tự trượt đi.
   - Diễn biến 4 chỉ số trong tập (theo `STAT_TABLE` trong `scene.py`):
     - **Đói**: 34% lúc tỉnh dậy → 62% (20.5s) → 72% (27.0s, đỏ `!` MỆT) → 87% cuối tập (dẫn sang tập 2 "Miếng ăn đầu tiên").
     - **Mất não**: 12% → 46% (24s) → 76% (27s, đỏ `!` ẢO GIÁC) → 90% (31s) → 57% (34s) → 92% (43s) → 54% (46.4s, hết đỏ) → 36% cuối tập.
     - **Máu**: 100% @4.45 → 90% @6.23 (LẠNH 5.8%/s) → 69% @31.28 (5 nhịp cắn) → 60% @38.12 ("yếu" vàng) → 35% @47.74 (**NGUY HIỂM** đỏ `!`) → ~31% @54.0.
     - **Bị ướt**: 84% lúc tỉnh dậy (đỏ `!` LẠNH) → 71% @6.23 → 20% @20.5 → 3% cuối tập.
2. **Bỏ hoàn toàn chuột**: không còn con trỏ ở bất kỳ shot nào; thẻ chế tạo đổi thành **trang sổ tay** có dấu đỏ "XONG!" đóng lên.
3. **Popup nhặt đồ** chỉ hiện tên món (`Cỏ Khô`, `Cành Khô`, `Đá Lửa`); bỏ toast "Nhiệm vụ hoàn thành!"; shot 9 dùng **biển tên `Bó Đuốc`** kèm icon lửa.
4. **Số lượng nhiệm vụ** giữ thống nhất **2 Cỏ Khô · 2 Cành Khô · 1 Đá Lửa** (đã được duyệt) khớp trang sổ tay.
5. **Thanh lửa Bó Đuốc** giữ 62% → 31% (đã được duyệt); hiện 38.8s, tụt đều tới 42.6s, rung nhẹ 39.4–42.0s.
6. **Chữ nói v2.1**: 21 dòng phụ đề (xem `../02-kich-ban/da-duyet/tap-01-v2-ke-chuyen.md` §2), bám nhịp hình; whisper "Vối…" ở shot 1.
7. **A+**: s01 v3 (mắt mở sớm + 3 vòi mực) · A5 mắt trong chữ "Ố" (shot 2) · A4 gợn sóng hoá mắt (shot 19).
8. **Đôi mắt lớn** giữ vai trò sinh vật ẩn trong mực, khép dần ở shot 17, tàn ảnh cuối shot 19.

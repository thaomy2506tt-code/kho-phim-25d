# BẢN ĐỒ BASE CHUẨN (từ Tập 03 trở đi) — KHU NHÀ CỦA VỐI

> Luật chủ xưởng (2026-12-30): các phần sau có nhiều đoạn hoạt động tại các máy + khu vực nhà riêng.
> **Mọi shot ở nhà phải dùng đúng bản đồ này** — vật đứng cố định một chỗ, Vối di chuyển thật giữa các điểm (đi bộ/pan theo), cấm teleport/cắt cảnh vô lý. Đồ cần trạm phải chế **tại trạm**, trạm phải dựng trước trong mạch truyện.

## 1. Sơ đồ khu nhà (nhìn ngang 1080×1920, đường đất chạy trái→phải ở y≈1330)

```
[rừng thông]   (gốc đi rừng)        [bụi quả ven nhà]
     \              |
  THÔNG x2 —(đi bộ qua lối mòn)— BỤI CÂY RỪNG —(đi)— VƯỜN (gốc cành + bụi quả đã trồng)
                                        |
   TRÁI 1080 ◀──────────────────────────────────────────────▶ PHẢI
   [Rương đồ*] [Máy Khoa Học] [Lửa Trại Đá + Nồi] [Máy Giả Kim*] [Tủ Lạnh*]
        x≈210       x≈470            x≈660             x≈830        x≈950
        └──── đi bộ 260px ──┘└── quanh lửa ──┘└──── đi bộ ────┘
   (* = dựng ở tập sau khi có nguyên liệu, thêm vào đúng ô này, không xê dịch vật cũ)
```

| Vật | Vạch x chuẩn (world 1080) | y đất | Dựng từ tập | Ghi chú diễn xuất |
|---|---|---|---|---|
| Rương đồ | 180 | 1345 | Ep06 (Ngày 7) | Mở rương, cất/lấy đồ tại chỗ; sau này là điểm "ngân hàng" của base |
| **Máy Khoa Học** | 300 | 1295 | Đã có (Ep02) | Mọi đồ sci1 chế tại đây (Đá Cắt, Nồi, Xẻng, Giáp...) — bánh răng quay khi chế |
| **Lửa Trại Đá** | 620 | 1340 | (có thanh nhiên liệu hao dần theo đêm) | Ep03 | Trung tâm nhà; Nồi đặt ngay trên/kề lửa |
| **Nồi Nấu Ăn** | 810 (cạnh lửa, không đè lên lửa) | 1325 | (bảng nguyên liệu dấu ? không công thức; Vối nấu thử ngẫu nhiên) | Ep03 | Nấu/canh tại chỗ; khói + hơi sau `night_light` |
| Máy Giả Kim | 880 | 1285 | Ep08+ (khi đủ điện/bánh răng) | Đồ sci2 chế tại đây, cấm chế ở Máy Khoa Học |
| Tủ Lạnh | 990 | 1320 | Ep08+ | Mở nắp lấy đồ ăn dự trữ (đêm đông Ep sau) |
| Vườn (gốc cành + bụi quả) | 180–320, hàng trước | 1360 | Ep04 | Tưới/bón phân tại vườn; hàng rào khi có (Ep06+) |
| Bãi lửa nhỏ cũ | — | — | Ep02–03 | Sau khi có Lửa Đá thì bỏ/tàn tro tại chỗ cũ x≈548, không để song song 2 lửa |

## 2. Luật cảnh di chuyển (movement shots) — áp dụng mọi tập sau
1. **Đi thật, quay thật:** chuyển máy này → máy kia (VD Máy Khoa Học → Rương) phải có shot/pan Vối đi bộ qua đường đất ở giữa, đồ trên tay/đeo ba lô khớp thoại, tối thiểu 1 nhịp `walk_pose` (≈2–3s) — cấm cắt thẳng từ cận máy này sang cận máy kia.
2. **Đi rừng có lối:** thông → bụi cây rừng → vườn/đầm lầy dùng pan theo hướng đi (trái→phải khi đi xa nhà, phải→trái khi về), vật đánh dấu đường (cây thông nghiêng, bụi quả, gốc cây) lặp lại đúng vị trí để khán giả nhận đường về nhà.
3. **Neo tọa độ:** mọi object của nhà dùng đúng cột x ở bảng §1 trong mọi shot (kể cả shot đêm — lửa/nồi/máy vẫn đúng chỗ, chỉ đổi grade + `night_light`).
4. **Trạm trước – đồ sau:** thứ tự dựng bắt buộc trong mạch truyện: Máy Khoa Học (Ep02) → Lửa Đá+Nồi (Ep03) → Rương (Ep06) → Máy Giả Kim/Tủ Lạnh (Ep08+). Shot chế đồ sci1/sci2 luôn có trạm trong khung + hiệu ứng máy chạy.
5. **Day→Dusk→Night→Dawn tại nhà:** đêm ở nhà quay quanh Lửa Đá (x≈660) là điểm sáng chủ; các máy khác mờ dần ngoài vòng sáng đúng vị trí §1.

## 2b. Camera khu base + mặt đất đã dọn (chốt 2026-12-30, Ngày 4)
- Shot toàn cảnh base: camera KÉO XA (begin_zoom ~0.88) để thấy đủ máy/lửa/nồi tách bạch không đè nhau; phóng lại gần (~1.03) khi Vối làm việc tại một máy hoặc có đồ mới xuất hiện.
- Mặt đất quanh base đã dọn sạch cỏ (nền đất phẳng), chỉ còn rừng ở hậu cảnh xa — không tuft cây cỏ mọc lộn xộn trong trại.
- Góc sáng lửa đêm mở rộng (holes_r~540) bao trọn khu máy/vườn/máy móc chính.

## 3. Việc cần làm ngay ở các tập sau (checklist khi viết shotlist)
- [ ] Mỗi shot tại nhà ghi rõ neo tọa độ theo bảng §1 (không để hàm tự chọn vị trí ngẫu nhiên).
- [ ] Mỗi lần đổi khu vực (máy↔rương↔vườn↔rừng) có shot di chuyển/pan nối, không teleport.
- [ ] Đồ mới cần trạm: kiểm `crafting_recipes.json` tier → trạm phải có trong khung trước khi Vối chế.
- [ ] Thêm vật mới vào base (rương, hàng rào, đèn...) → bổ sung vào bảng §1 ở commit đó, không xê dịch vật cũ.

## 2c. Hệ thống KHU + CAMERA PAN (chốt 2026-12-30, sửa lỗi Tập 04 "tổ ong sau bếp" + base chật màn dọc)
Vấn đề: màn dọc 1080×1920 chứa cả khu nhà rộng → đồ đè nhau; tổ ong/rừng bị vẽ ngay cạnh bếp gây nhảy cảnh.
Phương án áp dụng (lai A+B):
- **A. Thế giới rộng theo chiều ngang, camera pan-follow như game:** base không nằm gọn 1 khung nữa mà trải dài theo trục x (máy → lửa/nồi → lối mòn → rừng/đầm). Camera `begin_zoom` trượt tâm theo Vối khi đi giữa các khu; mỗi thời điểm khung chỉ chứa 1–2 trạm đang tương tác.
- **B. Phân tầng chiều sâu trong từng khu:** hậu cảnh (máy, rương — y cao hơn, scale nhỏ hơn), trung cảnh (lửa/nồi), tiền cảnh (vườn/luống) — tận dụng chiều dọc 1920 thay vì dàn ngang chật.
- **Khu (zones) bất biến:** A=Nhà-Máy (Máy Khoa Học/Rương), B=Bếp (Lửa Trại Đá+Nồi), C=Vườn (luống+bụi quả đã trồng), D=Rừng/Lối mòn (thông, bụi dại, tổ ong hoang), E=Đầm lầy (nước, Xúc Tu, Người Cá). Chuyển khu luôn quay cảnh đi bộ + pan nối; vật của khu khác không bao giờ xuất hiện trong khung trừ khi camera đang pan qua.
- Thu nhỏ trạm khi đứng cạnh Vối tương tác (scale ~1.7–1.9 thay vì 2.1–2.3) và zoom toàn cảnh 0.88 khi giới thiệu khu mới.

## 2d. PHÂN Ô BASE THEO ẢNH MẪU GAME (Ngày 15 — đích đến khi base mở rộng, chốt 2026-12-30)
Nhìn từ ảnh base Ngày 15 trong game: mặt đất rừng tối, từng **ô đất cát đã dọn sạch** tách biệt, nối nhau bằng lối đi. Nhân vật đi bộ qua lại giữa các ô như trên mặt đất thật (camera lia theo).
- **Ô Bếp (trái-trên mẫu):** cụm nhiều Nồi Nấu Ăn + Tủ Lạnh kề nhau (giai đoạn đầu chỉ 1 nồi như hiện tại, lớn dần).
- **Ô Máy (giữa mẫu):** Máy Khoa Học/Giả Kim + Lửa trại ở trung tâm làm mốc giữa nhà.
- **Ô Ruộng (dưới-giữa mẫu):** ruộng lưới lớn có mầm cây + Lồng Chim kề bên (giai đoạn sau; hiện tại vườn nhỏ vài luống là khởi đầu của ô này).
- **Ô Kho-Chất (phải mẫu):** đống gỗ, than, đồ rơi có chủ đích theo đống — không bày bừa.
Quy tắc cho Xứ Mực (màn dọc + camera pan):
- Mỗi ô là một khoảng đất cát riêng (`_cleared_ground` vẽ ô + lối đi ngang + nền tối xen giữa), nhân vật **đi bộ qua lối đi** khi đổi ô (pan-follow, mục 26).
- Giai đoạn hiện tại (Ep03–06): ô Máy + ô Bếp + ô Vườn nhỏ; mỗi tập mở thêm đúng 1 ô/vật mới vào đúng vị trí quy hoạch, không xê dịch ô cũ.

## 2e. BẢN ĐỒ VÙNG MỞ RỘNG TỪ TRUNG TÂM (chốt 2026-12-30 theo ý chủ xưởng — áp dụng từ Tập 06)
Ý tưởng: camera quay qua từng "bức khung tranh" nối tiếp như game lia map. **Base hiện tại nằm ở GIỮA làm mốc trung tâm**, map mở rộng 2–3 vật về mỗi phía; nhân vật đi bộ qua từng vùng, camera pan-follow — không nhảy cảnh, chủ thể luôn nằm trong 70% giữa khung hình (cấm đánh nhau ngoài màn hình như lỗi preview Tập 06 đợt đầu).

Tọa độ thế giới (base trung tâm ≈ x540 trên màn khi đứng yên):
- **Trung tâm (base nhà):** Máy Khoa Học x300 · Lửa Trại Đá x620 · Nồi x810 · Rương x180 (ô kho khi có).
- **Trái — A1 Đồng cỏ/cành khô x≈180:** cỏ khô, cành khô, bụi quả dại (nơi gom cơ bản, đào bụi mang về vườn).
- **Trái — A2 Rừng thông x≈-220 (pan trái):** thông đốn gỗ, cây cháy lấy than (góc rừng ổn định).
- **Trái — A3 Bãi đá x≈-620:** đá vàng + đá thường + đá lửa sỏi (nơi đập đá, cuốc chim).
- **Trái xa — A4 Đồng cỏ bò x≈-1020:** Bò (Beefalo), phân bò (mở ở các tập sau khi cần bón ruộng).
- **Phải — B1 Đất trống sự kiện x≈950–1150:** đánh Sói Mực/mở rộng máy móc/rương/giá phơi sau này — ngay sát base, luôn trong khung khi quay rival toàn cảnh.
- **Phải — B2 Vùng đất đỏ/củi khô x≈1250:** đất đỏ, cành/gỗ khô chất đống, than (góc đốt/chặt củi).
- **Phải — B3 Tổ Nhện x≈1500:** hang nhện, bãi lửa dã chiến khi ra trận.
- **Phải xa — B4 Đầm lầy x≈1900:** nước đầm, Xúc Tu, Người Cá.
- **Trên — C1 Đồng cỏ lớn/Bò-Sa mạc Thỏ (x≈trung tâm, hậu cảnh y cao, scale nhỏ):** Bò, thỏ, sa mạc thoáng (xuất hiện khi đi xa về phía sau).
- **Dưới — D1 Di tích (tiền cảnh y thấp, scale lớn):** thành gỗ đá cũ, bia mộ, tàn tích (xuất hiện về sau khi mở map xuống).

Quy tắc khung hình:
1. Mỗi vùng là một "khung tranh" — khi Vối ở vùng nào, camera pan tới vùng đó; vật của vùng khác chỉ xuất hiện ở rìa khung khi đang pan qua (kiểu lia map game).
2. Trận chiến/sự kiện ở B1: camera mở xa thấy base trái + sân B1 phải trong cùng khung, rồi phóng cận — chủ thể luôn trong 70% giữa khung, cấm để nhân vật/quái ra ngoài màn hình.
3. Mở rộng map = thêm vùng mới ở đúng tọa độ trên; không xê dịch vùng cũ. Tọa độ tuyệt đối ghi trong shotlist từng tập.

## 2f. HỆ Ô TILE CHỮ THẬP + Ô BASE 4 GÓC (chốt 2026-12-30 theo phác thảo chủ xưởng — thay cho §2e về tọa độ)
Thế giới là lưới ô, mỗi ô ≈ 1 khung màn hình (1080 đơn vị ngang). Camera lia qua từng ô như lật tranh, nhân vật đi bộ thật qua vạch ô.

```
        [C2]
        [C1]
[A2] [A1] [Base] [B1] [B2]
        [D1]
        [D2]
```
- **Trong ô Base (1 ô):** chia 4 góc — lửa ('lò lửa trại đá') nằm **đúng tâm** nơi 4 góc giao nhau. Góc trên-trái: Máy Khoa Học. Góc trên-phải: Nồi (+ cụm bếp sau này). Góc dưới-trái: Rương/Vườn. Góc dưới-phải: chỗ Vối làm việc/chế đồ.
  Tọa độ màn hình chuẩn trong ô Base: Lửa x560 (tâm) · Máy x300 (trên-trái, y1295) · Nồi x750 (trên-phải, y1325) · Rương x330,y1400 (khi có, dưới-trái).
- **A1** (trái kề): đồng cỏ, cành khô, bụi quả dại. **A2:** rừng thông, bãi đá lửa sỏi. **A3 (xa trái):** bãi đá vàng/thường, xa nữa đồng cỏ bò.
- **B1** (phải kề): đất trống sân sự kiện — đánh quái, mở rộng rương/giá phơi/máy phụ. **B2:** đất đỏ, củi khô chất đống. **B3:** tổ nhện. **B4:** đầm lầy.
- **C1/C2** (trên): hậu cảnh xa — phía sau base: đồng cỏ bò lớn, sa mạc thỏ, tổ nhẹ (scale nhỏ, y cao hơn). **D1/D2** (dưới): tiền cảnh gần — di tích gỗ đá cũ, bia mộ (scale lớn, y thấp hơn).
- Camera: mỗi ô là 1 "khung tranh" (center ô + zoom theo ô: ô thường 1.0, ô xa zoom-out 0.9, ô gần zoom-in 1.1). Chuyển ô = pan liên tục theo nhân vật qua vạch ô; chủ thể luôn trong 70% giữa khung.
- Không cần thêm repo ngoài: pycairo `begin_zoom(cx theo ô)` đã làm được pan qua các ô trên Android/CI.

## 2g. HỆ Ô TILE 4 MÀN HÌNH + Ô BASE 4 GÓC (chốt 2026-12-30 theo phác thảo chủ xưởng — thay tọa độ §2e)
- **Mỗi ô rộng bằng 4 màn hình điện thoại ghép lại** (`TILE = 4320` đơn vị thế giới; 1 màn hình ≈ 1080). Camera mỗi lúc chỉ thấy 1 sub-frame (1 góc/khu) và lia qua các ô như lật tranh; nhân vật đi bộ thật qua từng vạch ô.
- **Ô Base chia 4 góc (1 trên-trái, 2 trên-phải, 3 dưới-trái, 4 dưới-phải):** Lửa Trại Đá nằm **đúng tâm** nơi 4 góc giao nhau (vòng tròn đỏ phác thảo) — thành một vùng lửa trung tâm của cả nhà. **Máy Khoa Học ở góc 1**, **Bếp (Nồi) đứng ở góc 2**, Rương (sau này) ở góc 3, chỗ Vối làm việc ở góc 4.
  Tọa độ chuẩn (gốc 0 = tâm lửa, mặt đất y≈1340): Lửa `(0,1340)` · Máy `(-1080,1295)` góc1 · Nồi `(+1080,1325)` góc2 · Rương tương lai `(-1080,1400)` góc3.
- **Các ô kề:** trái A1 `[-6480,-2160]` đồng cỏ/cành khô → A2 `[-10800,-6480]` rừng thông/bãi đá → A3 xa hơn bãi đá/bò. Phải B1 `[2160,6480]` đất trống sự kiện (đánh quái, mở rộng) → B2 đất đỏ/củi `[6480,10800]` → B3 tổ nhện → B4 đầm lầy. Trên C1/C2 = hậu cảnh xa (đi sâu về phía sau, scale nhỏ dần). Dưới D1/D2 = tiền cảnh gần (di tích/bia mộ, scale lớn dần).
- Vật cố định luôn nằm yên trong ô/góc của nó; vào khung khi camera tới góc đó, ra khỏi khung khi camera lia sang góc/ô khác — không mang theo khi nhân vật di chuyển.

## 2h. NỀN TUYỆT ĐỐI MỚI — BỎ NỀN CŨ (chốt 2026-12-30 theo phác thảo chủ xưởng)
- **Một nền duy nhất cho toàn map** (`zones_scenery.world_ground`): đất gradient liên tục theo trục thế giới + vòng đất trống ở Base; không còn lớp nền WORLD thứ hai.
- **Ô = 4 màn hình điện thoại (4320 đơn vị).** Base mới = 1 ô 4 màn hình tạo thành hình vuông; các ô kề cũng 4 màn hình, ghép lại thành map chữ thập:
  - Trục dọc-x (ngang): **A1 A2 A3 A4** bên trái, **B1 B2 B3 B4** bên phải (mỗi bên 4 ô).
  - Trục dọc-y (sâu/gần): **C1 C2 C3 C4** phía trên (hậu cảnh, đi lên = lan ngang ở lớp sâu), **D1 D2 D3 D4** phía dưới (tiền cảnh, đi xuống = lan ngang ở lớp gần).
  - Mỗi trục có hình ảnh map khác nhau (sinh thái riêng) nhưng **nối với nhau bằng đường chung** và kéo dài ra xa dần.
- **Trong ô Base:** lửa trại đá ở **tâm** (điểm giao 4 góc, vòng tròn đỏ phác thảo); **Máy Khoa Học ở góc 1**, **Bếp/Nồi ở góc 2** (giữ nguyên các mục đã dựng từ Tập 1–5 nằm trong ô này); **vòng tròn đất trống không cỏ** quanh tâm lửa; **cỏ/cây/cành chỉ mọc ở các góc ngoài** vòng tròn. 3 phần màn hình còn lại của ô Base tạm trống để mở rộng dần (Rương, giường, khu chế việc... chèn vào đúng góc trống, không xê dịch vật cũ).
- Ảnh mẫu từng ô: `07-render/preview_zones.py` (17 ô: Base, A1–A4, B1–B4, C1–C4, D1–D4).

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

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
| Rương đồ | 210 | 1345 | Ep06 (Ngày 7) | Mở rương, cất/lấy đồ tại chỗ; sau này là điểm "ngân hàng" của base |
| **Máy Khoa Học** | 470 | 1285 | Đã có (Ep02) | Mọi đồ sci1 chế tại đây (Đá Cắt, Nồi, Xẻng, Giáp...) — bánh răng quay khi chế |
| **Lửa Trại Đá** | 660 | 1340 | Ep03 | Trung tâm nhà; Nồi đặt ngay trên/kề lửa |
| **Nồi Nấu Ăn** | 660 (trên lửa) | 1310 | Ep03 | Nấu/canh tại chỗ; khói + hơi sau `night_light` |
| Máy Giả Kim | 830 | 1285 | Ep08+ (khi đủ điện/bánh răng) | Đồ sci2 chế tại đây, cấm chế ở Máy Khoa Học |
| Tủ Lạnh | 950 | 1320 | Ep08+ | Mở nắp lấy đồ ăn dự trữ (đêm đông Ep sau) |
| Vườn (gốc cành + bụi quả) | 180–320, hàng trước | 1360 | Ep04 | Tưới/bón phân tại vườn; hàng rào khi có (Ep06+) |
| Bãi lửa nhỏ cũ | — | — | Ep02–03 | Sau khi có Lửa Đá thì bỏ/tàn tro tại chỗ cũ x≈548, không để song song 2 lửa |

## 2. Luật cảnh di chuyển (movement shots) — áp dụng mọi tập sau
1. **Đi thật, quay thật:** chuyển máy này → máy kia (VD Máy Khoa Học → Rương) phải có shot/pan Vối đi bộ qua đường đất ở giữa, đồ trên tay/đeo ba lô khớp thoại, tối thiểu 1 nhịp `walk_pose` (≈2–3s) — cấm cắt thẳng từ cận máy này sang cận máy kia.
2. **Đi rừng có lối:** thông → bụi cây rừng → vườn/đầm lầy dùng pan theo hướng đi (trái→phải khi đi xa nhà, phải→trái khi về), vật đánh dấu đường (cây thông nghiêng, bụi quả, gốc cây) lặp lại đúng vị trí để khán giả nhận đường về nhà.
3. **Neo tọa độ:** mọi object của nhà dùng đúng cột x ở bảng §1 trong mọi shot (kể cả shot đêm — lửa/nồi/máy vẫn đúng chỗ, chỉ đổi grade + `night_light`).
4. **Trạm trước – đồ sau:** thứ tự dựng bắt buộc trong mạch truyện: Máy Khoa Học (Ep02) → Lửa Đá+Nồi (Ep03) → Rương (Ep06) → Máy Giả Kim/Tủ Lạnh (Ep08+). Shot chế đồ sci1/sci2 luôn có trạm trong khung + hiệu ứng máy chạy.
5. **Day→Dusk→Night→Dawn tại nhà:** đêm ở nhà quay quanh Lửa Đá (x≈660) là điểm sáng chủ; các máy khác mờ dần ngoài vòng sáng đúng vị trí §1.

## 3. Việc cần làm ngay ở các tập sau (checklist khi viết shotlist)
- [ ] Mỗi shot tại nhà ghi rõ neo tọa độ theo bảng §1 (không để hàm tự chọn vị trí ngẫu nhiên).
- [ ] Mỗi lần đổi khu vực (máy↔rương↔vườn↔rừng) có shot di chuyển/pan nối, không teleport.
- [ ] Đồ mới cần trạm: kiểm `crafting_recipes.json` tier → trạm phải có trong khung trước khi Vối chế.
- [ ] Thêm vật mới vào base (rương, hàng rào, đèn...) → bổ sung vào bảng §1 ở commit đó, không xê dịch vật cũ.

# TRANG BỊ, VŨ KHÍ, GIÁP & TOÁN `DURBAR` (CHO KHÂU 2 — `AGENTS.md`)

> Nguồn kiểm chứng: wiki DST + `mechanics.json` + `crafting_recipes.json`. Dùng trực tiếp khi tính **toán độ bền (`durbar`)**, **mức cách nhiệt (°C)**, **% kháng mưa**, và **mất Máu/Độ bền giáp** cho từng tập `03 => 50`.

---

## 1. Bảng Vũ khí & Công cụ (DMG + Độ bền `durbar`)

| Đạo cụ (Tên Xứ Mực) | Hàm vẽ pycairo | Sát thương | Độ bền / Hạn dùng | Ghi chú cho Vối (người mới) |
|---|---|---|---|---|
| **Rìu Đá** (`Axe`) | `props_ep02.axe` | `27.2` | `100` lần chặt | Gãy liên tục trong các tập chặt rừng => phải chế lại |
| **Cuốc Đá** (`Pickaxe`) | `props_ep02.pickaxe` | `27.2` | `33` lần đập | Gãy nhanh khi đào bãi đá/băng |
| **Xẻng** (`Shovel`) | *(icon/toast)* | `17` | `25` lần đào | Dùng bứng gốc cây/bụi quả mọng |
| **Búa** (`Hammer`) | `props_dst_gear.hammer` | `17` | `75` lần đập | Phá công trình cháy/dư hoàn lại `50%` nguyên liệu |
| **Đồ Vàng** (`Gold Axe/Pick/Shovel`) | — | như bản đá | **`4x`** (`400/132/100`) | Mở sau khi có Máy Khoa Học + Vàng |
| **Giáo Đá** (`Spear`) | `props_dst_gear.spear` | `34` | `150` phát | Vũ khí đầu tiên Sổ Tay chỉ khi gặp Chó Săn |
| **Gai Xúc Tu** (`Tentacle Spike`) | `props_dst_gear.tentacle_spike` | `51` | `100` phát | Nhặt ở đầm lầy sau trận Người Cá vs Xúc Tu |
| **Đùi Heo** (`Ham Bat`) | `props_dst_gear.hambat` | `59.5` -> `29.75` | **`10` ngày** (thối dần!) | Không tụt theo số cú đánh, tụt theo độ tươi |
| **Kiếm Bóng Tối** (`Dark Sword`) | `props_dst_gear.dark_sword` | `68` | `100` phát | Tụt Não khi cầm (`-20/phút`) => chỉ dùng đánh boss! |
| **Đuốc Cầm Tay** (`Torch`) | `props.torch_icon` | `17` (đốt cháy!) | `75s` | Nguồn sáng duy nhất Đêm 1; dùng đốt cây => **cháy rừng!** |
| **Đèn Lồng** (`Lantern`) | `props_dst_gear.lantern` | — | Nạp bằng Quả Đèn | Đặt đất sáng đều trong hang động / đánh boss đêm |
| **Mũ Thợ Mỏ** (`Miner Hat`) | `props_dst_gear.miner_hat` | — | Nạp bằng Quả Đèn / Đom đóm | Rảnh cả hai tay cầm Giáo + Chống ướt `0%` |

---

## 2. Luật Cộng dồn Giáp chuẩn DST (KHÔNG nhân dồn!)

- Trong DST, **đeo 2 món giáp KHÔNG cộng dồn % giảm sát thương** (khác bản DS solo!).
- **Chỉ lấy % cao nhất đang mặc** (vd: Mũ Bóng Bầu Dục `80%` + Giáp Gỗ `80%` = vẫn chỉ giảm **`80%`**, không phải `95%`!).
- **Lợi ích thật khi mặc cả 2:** **độ bền chia đôi theo tỉ lệ % hấp thụ**, giúp giữ món hiếm (như Mũ Sắt/Áo Đá Cẩm Thạch) lâu hỏng hơn.

| Giáp | Slot | Hấp thụ | Độ bền (`HP`) | Chống nước / Phụ |
|---|---|---|---|---|
| **Giáp Gỗ** (`log_suit`) | Thân | `80%` | `315` | `0%` |
| **Mũ Bóng Bầu Dục** (`football_helmet`) | Đầu | `80%` | `315` | `20%` |
| **Áo Đá Cẩm Thạch** (`marble_suit`) | Thân | `95%` | `735` | Chạy chậm `-30%` (`0.7x`) |
| **Giáp Vảy Rồng** (`scalemail`) | Thân | `70%` | `945` | Miễn lửa + `+3.3` Não/phút |

*Gợi ý continuity cho tập đánh nhau:* ghi rõ `đòn đánh 75 => mất 15 Máu (80% giáp), giáp trừ 60 độ bền` (hoặc chia `30/30` nếu đội cả mũ lẫn áo!).

---

## 3. Cách nhiệt mùa Đông (`Insulation`) & Kháng mưa (`Waterproofness`)

Cứ **mỗi `30` điểm cách nhiệt** giúp trì hoãn nhiệt độ cơ thể tụt `1°C` thêm gần **`+1` giây** (tối đa phối hợp mũ + áo + Đá Nhiệt!).

| Trang bị | Slot | Cách nhiệt Đông | Kháng mưa | Độ bền / Hiệu ứng phụ |
|---|---|---|---|---|
| **Mũ Len** (`Winter Hat`) | Đầu | `120` | `20%` | `5` ngày, `+1.3` Não/phút |
| **Mũ Lông Bò** (`beefalo_hat`) | Đầu | **`240`** | `20%` | `10` ngày, **bò đít đỏ không húc** |
| **Mũ Hải Cẩu** (`Tam o' Shanter`) | Đầu | `120` | `20%` | `25` ngày, **`+6.67` Não/phút** (đồ hiếm MacTusk!) |
| **Áo Phao Voi** (`Puffy Vest`) | Thân | **`240`** | `0%` | `15` ngày, `+2` Não/phút |
| **Áo Gấu Lửng** (`Hibearnation Vest`) | Thân | **`240`** | `0%` | `7` ngày, `+4.44` Não/phút, **giảm `-25%` đói** |
| **Ô Thường** (`umbrella`) | Tay | — | **`90%`** | Chiếm tay cầm (phối `football_helmet` `20%` = **`100%`** khô!) |
| **Áo Mưa** (`Rain Coat`) | Thân | `60` | **`100%`** | Miễn sét giật; để rảnh tay cầm vũ khí |
| **Ô Mắt** (`eyebrella`) | Đầu | *(mát Hè `240`!)* | **`100%`** | Rơi từ Hươu Độc Nhãn — báu vật mùa Xuân + Hè |

---

## 4. Nhịp "Chế tạo lại & Tài nguyên thiếu" theo chuỗi tập người mới

- **Ngày 1–3:** Rìu Đá gãy (`100`) + Đuốc cạn (`75s`) => học chế lại nhiều lần + Dựng Máy Khoa Học + Ba Lô Cỏ.
- **Ngày 4–10:** Chế Giáo Đá (`150`) + Giáp Gỗ (`315`) + Nồi Nấu Ăn + Tủ Lạnh + Giá Phơi Thịt.
- **Ngày 11–20:** Chế Búa (`75`), Cuốc Vàng (`132`), Đá Nhiệt, Mũ Lông Bò (`240`) chuẩn bị sang Đông.
- **Ngày 21–35 (Đông):** Săn MacTusk (Mũ Hải Cẩu + Gậy Đi Bộ), đánh Hươu Độc Nhãn (lấy Nhãn Cầu làm Ô Mắt!).
- **Ngày 36–55 (Xuân):** Ô Thường + Mũ Bóng Bầu Dục (`90%+20%=100%`) hoặc Ô Mắt, Cột Thu Lôi, Xẻng bứng bụi, Nông trại Rau Khổng Lồ.
- **Ngày 56–70 (Hè):** Lò Lửa Lạnh, Máy Ném Tuyết (`Flingomatic`), Mũ Rơm/Ô Mắt, Đá Nhiệt đóng băng trong Tủ Lạnh.

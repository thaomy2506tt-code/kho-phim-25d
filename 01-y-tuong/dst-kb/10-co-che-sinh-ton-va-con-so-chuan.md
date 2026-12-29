# CƠ CHẾ SINH TỒN & CON SỐ CHUẨN DST (ĐÃ KIỂM CHỨNG WIKI)

> **Mục đích:** Cung cấp số liệu thật cho OpenCode & biên kịch Xứ Mực (**không đoán số** khi vẽ `durbar`, đồng hồ ngày/chạng vạng/đêm, tốc độ tụt máu/não, nhịp đánh `hit-and-run` và độ bền công cụ).
> *Ghi chú chuyển thể:* Trong Xứ Mực, quy tắc **lửa còn → bóng chỉ rụt lại (`XÈO!`); lửa tắt → bóng mới cắn** luôn ưu tiên cao hơn sát thương `100` one-shot của DST để giữ nhịp phim kịch tính mà Vối vẫn còn cơ hội thoát chết.

---

## 1. Đồng hồ thế giới & Chu kỳ 4 mùa (mặc định DST)
Một ngày DST = **`480` giây (`8` phút)** = **`16` ô (`30s/ô`)**. Bảng dưới là tỷ lệ giữa mùa (ngày chuyển mùa nội suy dần giữa 2 mùa):

| Mùa | Số ngày | Sáng (`Day`) | Chạng vạng (`Dusk`) | Đêm (`Night`) | Mốc Trăng Rằm | Xu hướng nhiệt độ |
|---|---:|---:|---:|---:|---|---|
| **Thu** | `20` ngày | `8` ô | `6` ô | `2` ô | Ngày `11` | Lạnh dần về cuối mùa |
| **Đông** | `15` ngày | `5` ô | `5` ô | `6` ô | Ngày `31` | **Lạnh nhất ở giữa mùa** |
| **Xuân** | `20` ngày | `5` ô | `8` ô | `3` ô | Ngày `51` | Ấm dần, mưa & sét dày |
| **Hè** | `15` ngày | `11` ô | `1` ô | `4` ô | Ngày `71` | **Nóng nhất ở giữa mùa**, cây tự cháy |

*(Chu kỳ Trăng Rằm lặp mỗi **`20` ngày**: `11, 31, 51, 71, 91`.)*

---

## 2. Nhiệt độ, Đóng băng, Quá nhiệt & Đá Nhiệt
- **Thân nhiệt nhân vật:** `-20°C → 90°C`.
  - **Đóng băng (`< 0°C`):** mất liên tục **`1.25 HP/s`** + viền màn hình phủ băng trắng.
  - **Quá nhiệt (`> 70°C`):** mất liên tục **`1.25 HP/s`** + viền màn hình rực cam/gợn nhiệt.
- **Cách nhiệt (`Insulation`):** *Không tự tỏa nhiệt!* Chỉ **làm chậm tốc độ** thân nhiệt tiến về nhiệt độ môi trường.
- **Đá Nhiệt (`Thermal Stone`):**
  - Độ bền trong DST: **`8` lần dùng** — mất `12.5%` mỗi khi đá nguội/tan về nhiệt độ phòng (sửa bằng *Bộ Kim Chỉ / Sewing Kit*).
  - **4 trạng thái màu để vẽ `pycairo`:** **Xanh băng** *(bỏ Tủ Lạnh / cạnh Lò Lửa Lạnh)* → **Xám nguội** *(trung tính)* → **Cam/Đỏ nóng** *(nung cạnh Lửa Trại, phát sáng nhỏ cứu đêm!)* → **Trắng rực** *(nhiệt tối đa)*.
  - *Bẫy người mới:* **Đặt Đá Nhiệt trong ba lô** hoặc mang không đứng sát người đôi khi điều tiết nhiệt kém hơn cầm trong túi chính.

---

## 3. Bóng tối (`Charlie`), Não (`Sanity`) & Quái Bóng Đêm
- **Bóng tối hoàn toàn (`Charlie`):**
  - Khi tắt hết ánh sáng: nhân vật hoảng hốt + tiếng gió rít cảnh báo → **`5–10` giây sau** đòn đầu tiên giáng xuống!
  - Sát thương DST gốc: **`100 HP`** + **`−20 Não`**, lặp lại mỗi **`5–11` giây** nếu vẫn tối. *(Chuyển thể Xứ Mực: mỗi cú vồ/cắn trừ % Máu mạnh có phản hồi viền đỏ + loé `mau_pulse`.)*
- **Quái Bóng Đêm (hiện khi tụt Não sâu; hung dữ quanh `≤ 15%` Não — Xứ Mực đặt crit `Mất não ≥ 72%`):**
  - **Crawling Horror *(Bóng Mực Bò)*:** `300 HP`, `20` dmg, bị đánh tự dịch chuyển tức thời.
  - **Terrorbeak *(Bóng Mỏ Nhọn)*:** `400 HP`, `50` dmg, nhanh hơn & hung dữ hơn.
  - Hạ quái hồi **`+15` Não** + rớt **Nhiên Liệu Đen**.
- **Bàn Tay Bóng Tối (`Shadow Hand`):** Bò ra từ rìa tối khi mất não gần lửa trại, **vặn nhỏ/dập tắt lửa!** Cách đuổi: **giẫm/bước đè lên tay nó** khi còn ánh sáng.

### Bảng tụt/hồi Não chuẩn & Nấm (Raw vs Cooked!)
| Nguồn | Tác động Não | Máu / Đói kèm theo | Ghi chú |
|---|---|---|---|
| **Chui Hố Giun** | **`−15` Não** | — | Mỗi lần nhảy qua hố |
| **Đào Mộ** | **`−10` → `−20` Não** | — | Đào trộm đồ chơi đổi Vua Lợn |
| **Hào quang Hươu Độc Nhãn** | **`−400`/phút!** | — | *Tụt cực nhanh khi đứng sát boss!* |
| **Nấm Đỏ** *(ban ngày)* | Sống `0` · Nướng **`−10`** | Sống **`−20 HP`** · Nướng `+1 HP` | **Cấm ăn sống!** Chỉ dùng nấu ăn |
| **Nấm Xanh Dương** *(ban đêm)* | Sống **`−15`** · Nướng **`+10`** | Sống **`+20 HP`** · Nướng `−3 HP` | Ăn sống chữa cháy hồi máu! |
| **Nấm Xanh Lá** *(chạng vạng)* | Sống **`−50`!** · Nướng **`+15`** | `−1 HP` | **Gag DEWEY Ngày 2!** Nướng lên hồi não cực ngon |
| **Hái Hoa / Vòng Hoa** | **`+5` Não/bông** | Ăn cánh hoa `+1 HP` | Cách hồi não rẻ nhất đầu game |
| **Bị ướt / Đồ ướt** | Tụt nhanh dần | — | Độ ướt càng cao, não tụt càng mạnh |

---

## 4. Độ bền Công cụ, Vũ khí & Giáp (đã sửa đúng chuẩn DST `4×` đồ Vàng)

| Vật phẩm | Độ bền / Số lần dùng | Sát thương / Giáp | Lưu ý khi dựng phim |
|---|---:|---|---|
| **Rìu Đá / Rìu Vàng** | **`100`** / **`400`** lần | `27.2` dmg | Bậc đầu gãy cái *RẮC!* → chế lại |
| **Cuốc Chim / Cuốc Vàng** | **`33`** / **`132`** lần | `27.2` dmg | Rất nhanh gãy khi đào bãi vàng/đá! |
| **Xẻng / Xẻng Vàng** | **`25`** / **`100`** lần | `17` dmg | Đào gốc cây (`+1` gỗ), bụi cỏ/dâu |
| **Búa** | **`75`** lần | `17` dmg | Đập đồ cháy hoàn **50%** nguyên liệu |
| **Giáo Gỗ** | **`150`** phát | **`34`** dmg | Vũ khí đầu tay rẻ nhất |
| **Chày Thịt** | **`10` ngày** *(không mòn theo phát!)* | **`59.5 → ~29.75`** | **Hỏng dần theo độ thối!** |
| **Giáp Gỗ** *(thân)* | **`315` HP** | **`80%`** giảm dmg | Mặc cùng Mũ Chiến chống boss rất tốt |
| **Mũ Chiến** *(đầu)* | **`315` HP** | **`80%`** giảm dmg | Cần `1 Da Heo + 1 Dây Thừng` |
| **Giáp Cẩm Thạch** *(thân)* | **`735` HP** | **`95%`** giảm dmg | Đi **chậm `−30%`**! |

---

## 5. Nhịp Đánh & Thả Diều (`Kiting`) — Quái Thường & 8 Boss

### 5A. Quái thường
| Quái | HP | DMG | Nhịp đánh né (`hit-and-run`) | Đặc điểm hình ảnh / hành vi |
|---|---:|---:|---|---|
| **Ếch** | `100` | `10` | **2 hit** né | Quật lưỡi **móc rơi 1 món đồ trong túi!** |
| **Nhện thường** | `100` | `20` | **Đánh liên tục (stunlock)** | Dụ lẻ `1–2` con ra xa ổ |
| **Chó Săn** *(Đỏ/Xanh)* | `150` | `20` | **2 hit** né | Đỏ: nổ lửa · Xanh: đóng băng |
| **Chim Chân Dài** | `800` | `50` | **2 hit** né | Đuổi cực dai khi bị trộm trứng |
| **Bò Lông Rậm** | `500` | `34` | **2 hit** né | Đánh 1 con cả đàn hội đồng; **Đít Đỏ** tự tấn công |
| **Voi Bụi** | `500` | `35` *(Đông `40`)* | **3–4 hit** né | Chạy trốn → dồn mép biển |
| **Heo Sói** | `400` | `40` | **1 hit** né | Đêm Trăng Rằm hoặc ăn `4` Thịt Quái |
| **Xúc Tu Đầm** | `500` | `34` | **1 hit** né | Chui dưới đất đánh lén rất rát |
| **Tê Giác Máy** | `300` | `45` | **Dụ húc vật cản** | Phá cả công trình & húc chết robot con |
| **Hải Mã Thợ Săn** | `150` | `33` *(tiêu)* | Dọn chó trước → dí ép góc | Bắn phi tiêu cực đau, rớt Mũ/Răng |
| **Thần Rừng Mực** | `1500/2000/2500` | `50/60/75` | **2 hit** né | **Trồng hạt thông gần nó để làm dịu!** |

### 5B. 8 Boss lớn
| Boss | HP | DMG | Hồi chiêu | Chiến thuật / Nhịp diễn xuất |
|---|---:|---:|---:|---|
| **Hươu Độc Nhãn** *(Đông)* | `4.000` | `75` *(công trình `150`)* | `~3s` | **2 hit** né (3 nếu có Gậy); đánh liên tiếp gây **đóng băng**, hào quang `−400` Não/phút! |
| **Ngỗng Sừng** *(Xuân)* | `6.000` | `75` | `~3s` | **2 hit** né; **hú rơi vũ khí**; phải **dọn Ngỗng Con trước** kẻo hóa Lốc Xoáy! |
| **Kiến Sư Tử** *(Hè)* | `6.000` | tới `100` | Biến đổi | **1–2 hit** khi nghỉ; dựng **Tường Cát nhốt tròn** + cọc cát từ đất |
| **Gấu Lửng** *(Thu 2)* | `6.000` | `200` *(công trình `1.000`)* | `~3s` | **2 hit** né; dậm đất rơi đồ, **cào đổ cả rừng** |
| **Chuồn Chuồn Dung Nham** | `27.500` | `75` *(rồ `112.5`)* | `4s` (`3s` rồ) | **Tường đá chắn Ròi Lửa** + **Sáo Ngủ** khi hóa rồ lửa! |
| **Ong Chúa** | `22.500` | `60` *(húc `100`)* | `2s` | 3 phase gọi bầy ong đuổi; **chạy xa rồi Sáo Ngủ** |
| **Quái Vác Túi** *(Klaus)* | `10.000` *(+P2)* | `37.5` (`~103` rồ) | `~3s` (`2.1s` rồ) | Tách **2 Hươu Lửa/Băng**; P2 mọc **Miệng Bụng**! |
| **Cự Nhãn Mực** *(đôi/đơn)* | `5.000` *(đơn)* | `30–50+` | Lao húc | P2 há mồm răng nanh; né thẳng cú lao, đánh lúc đứng yên |

---

## 6. Đợt Chó Săn, Tái Mọc Cây & Phơi Thịt
- **Chó Săn:** không đánh Ngày 1. Đợt đầu thường **Ngày `3–8`** (`2–3` con); chu kỳ **thu hẹp dần từ `6–12` ngày → `3–7` ngày** quanh Ngày `100+` (kèm Chó Băng mùa Đông / Chó Lửa mùa Hè). Trước khi tới luôn có **3 lần cảnh báo âm thanh + thoại ngắn** (*"Tiếng gì thế…?"*).
- **Tái mọc tài nguyên (chết lặng trong Mùa Đông!):**
  - **Cỏ Khô:** **`3` ngày** · **Cành Khô:** **`4` ngày** · **Bụi Quả Mọng:** **`3–5` ngày**. *(Cỏ & Dâu sau khi đánh gốc trồng lại **bắt buộc bón phân**; Cành Khô thì không!)*
- **Giá Phơi Thịt (`Drying Rack`):** mất **`2` ngày tròn (`48` giờ game)** để khô thành **Thịt Khô**. *Lưu ý DST:* để quên quá lâu trên giá **vẫn bị ôi thiu!**

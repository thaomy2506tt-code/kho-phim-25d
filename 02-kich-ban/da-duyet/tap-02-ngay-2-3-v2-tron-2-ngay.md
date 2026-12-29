# KỊCH BẢN TẬP 02 (BẢN v2 — PHƯƠNG ÁN A) — XỨ MỰC
**Tên tập:** *Ngày 2–3: Rìu Gãy, Bầy Ếch Trộm Đồ & Máy Khoa Học Đầu Tiên*
**Trạng thái:** **ĐÃ DUYỆT 2026-12-29 (`02-kich-ban/da-duyet/`)** — *Chưa sửa `scene_ep02.py` cho tới khi chủ xưởng duyệt!*
**Định dạng:** Shorts dọc `1080×1920`, `30 fps`, **~`245s` (`4:05`)**, **`22` shot (`S01..S22`)**, **~`62` dòng thoại `N`/`V` xuyên suốt**, phụ đề **3–5 chữ/lần**.
**Thanh đáy chuẩn Tập 1:**
- Ngày 2 (`S01–S11`): **`LỄ HỘI ĐÈN MỰC` | `CÒN 5 NGÀY`**
- Ngày 3 (`S12–S20`): **`LỄ HỘI ĐÈN MỰC` | `CÒN 4 NGÀY`**

**Nguồn đối chiếu thật:**
- `01-dewey-100-ngay-chi-tiet.md` `[00:03:01–00:04:16]` (tìm đá lửa, chặt thông tới chiều, ba lô cỏ, đói `22` tìm đồ ăn, hồ ếch).
- `02-bronub-100-ngay-chi-tiet.md` `[00:01:20–00:03:28]` (gom cỏ/cành, đầy túi vứt bớt đồ, hồ ếch quật rơi đồ, 1 nhân sâm chết + nhân sâm sống chạy trêu ngươi, sáng hôm sau chui đất ngủ, cuốc chim đập đá vàng, Máy Khoa Học, Ba Lô Cỏ).
- `crafting_recipes.json` (100% chuẩn: Rìu `1 Cành + 1 Đá Lửa`, Bãi Lửa `3 Cỏ + 2 Gỗ`, Cuốc `2 Cành + 2 Đá Lửa`, Máy Khoa Học `1 Vàng + 4 Gỗ + 4 Đá`, Ba Lô Cỏ `4 Cỏ + 4 Cành`).
- `doc 23` (mỗi ngày đi đủ `Sáng => Trưa => Chiều => Chạng Vạng => Đêm => Bình Minh`, Đêm Thu tối thiểu `18–30s`).

**Giọng đọc xuyên suốt (`vi-VN-NamMinhNeural`, không để khoảng lặng chết `> 1.0s`):**
- **`N` (Dẫn chuyện):** `rate="+8%"`, `pitch="-3Hz"`, `volume="+5%"` — nhịp kể lôi cuốn, tả sát động tác, chen từ tượng thanh (*Cốp! Cộp! Rắc! Bốp! Xèo! Tách! Keng! Bụp!*).
- **`V` (Vối):** `rate="+10%"`, `pitch="+20Hz"`, `volume="+15%"` — phản ứng cậu bé người mới ngơ ngác, than đói, hoảng hốt, thở phào, hớn hở; **xen đều vào mọi pha Sáng/Trưa/Chiều/Tối/Đêm**.

---

## 1. BẢNG KẾ TOÁN TÚI ĐỒ (`INVENTORY CONTINUITY` — 0 đồ tự mọc!)

| Mốc | Sự kiện thay đổi túi | Cỏ | Cành | Đá Lửa | Gỗ | Đá | Vàng | Đồ ăn / Đặc biệt |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `S01` Đầu Ngày 2 | Mang từ Tập 1 | `0` | `0` | `1` | `0` | `0` | `0` | Đuốc cũ (gần cạn) |
| `S02` Nhặt sáng | Nhặt Cành, Đá Lửa, Cỏ, Dâu | `4` | `2` | `3` | `0` | `0` | `0` | `3` Dâu *(ăn `2` => còn `1` Dâu)* |
| `S03` Chế Rìu #1 | `-1 Cành, -1 Đá Lửa` | `4` | `1` | `2` | `0` | `0` | `0` | `1` Dâu, Rìu #1 (`100%`) |
| `S04` Chặt 2 cây | `+6 Gỗ, +2 Hạt Thông` | `4` | `1` | `2` | `6` | `0` | `0` | Rìu #1 tụt `100% => 25%` |
| `S05` Rìu #1 gãy → Rìu #2 | `-1 Cành, -1 Đá Lửa`, chặt cây 3 `+3 Gỗ` | `4` | `0` | `1` | `9` | `0` | `0` | Rìu #2 (`82%`), `+3 Hạt` |
| `S06` Gom cỏ/cành + đầy túi | `+5 Cỏ, +5 Cành, +1 Đá Lửa, +2 Dâu` (vứt `3` Hạt!) | `9` | `5` | `2` | `9` | `0` | `0` | `3` Dâu *(túi đầy!)* |
| `S07–S08` Hồ Ếch | Bị văng đồ rồi nhặt lại đủ + hạ `2` ếch | `9` | `5` | `2` | `9` | `0` | `0` | `3` Dâu, `2` Chân Ếch |
| `S09` Chạng Vạng 2: Bãi Lửa | `-3 Cỏ, -2 Gỗ`; nướng & ăn `2` Chân Ếch + `2` Dâu | `6` | `5` | `2` | `7` | `0` | `0` | `1` Dâu |
| `S10` Nhân Sâm | Nhổ `1` sâm chết + `1` sâm sống chạy theo | `6` | `5` | `2` | `7` | `0` | `0` | `1` Dâu, `1` Sâm chết |
| `S11` Đêm 2: tiếp lửa | Bỏ `-2 Gỗ` vào lửa cho cháy tới sáng | `6` | `5` | `2` | `5` | `0` | `0` | `1` Dâu |
| `S12` Sáng 3: sâm chui đất | Sâm sống tự ngủ; ăn `1` Dâu đỡ đói | `6` | `5` | `2` | `5` | `0` | `0` | `0` Dâu |
| `S13` Chế Cuốc Chim | `-2 Cành, -2 Đá Lửa` | `6` | `3` | `0` | `5` | `0` | `0` | Cuốc (`100%`) |
| `S14` Đập bãi đá vàng | `+5 Đá, +2 Đá Lửa, +2 Vàng` | `6` | `3` | `2` | `5` | `5` | `2` | Cuốc (`40%`) |
| `S15` Dựng Máy Khoa Học | `-1 Vàng, -4 Gỗ, -4 Đá` | `6` | `3` | `2` | `1` | `1` | `1` | Máy Khoa Học trên đất |
| `S16` Thiếu Cành → đi hái | Nhặt `+2 Cỏ, +3 Cành` *(mở khóa Ba Lô Cỏ cần `4+4`!)* | `8` | `6` | `2` | `1` | `1` | `1` | Đủ `4` Cỏ + `4` Cành! |
| `S17` Chế Ba Lô Cỏ | `-4 Cỏ, -4 Cành` | `4` | `2` | `2` | `1` | `1` | `1` | **Ba Lô Cỏ (`+8 ô`)** |
| `S18` Chiều Ngày 3: dự trữ | Chặt `+3 Gỗ` (`Rìu #2: 82%=>38%`), hái `+4 Cỏ, +3 Cành, +3 Dâu` | `8` | `5` | `2` | `4` | `1` | `1` | `3` Dâu (bỏ gọn túi mới!) |
| `S19` Chạng Vạng 3: về trại | Tiếp `-2 Gỗ` vào lửa, ăn `2` Dâu | `8` | `5` | `2` | `2` | `1` | `1` | `1` Dâu |
| `S20` Đêm 3 + cảnh báo | Giữ lửa tới hửng sáng + Sổ Tay báo Ngày 4 | `8` | `5` | `2` | `2` | `1` | `1` | Rìu #2 `38%`, Cuốc `40%` |

---

## 2. KỊCH BẢN & SHOTLIST CHI TIẾT (`S01..S22`, ~`245s`)

### PHẦN A — NGÀY 2 (`LỄ HỘI ĐÈN MỰC | CÒN 5 NGÀY`, ~`128s`)

#### **S01 — Sáng Ngày 2: Tỉnh dậy đói đỏ (`0–9s` · `day` · Cận `1.28=>1.34`)**
- **Hình & Diễn xuất:** Bình minh vàng ấm sau đêm đầu. Vối ngồi sụp cạnh que đuốc tàn, hai tay ôm bụng run (3 nhịp: cúi -> ép -> thở dốc). HUD **Đói `24%` đỏ `!`**, Máu `100%`, Mất não `30%`, Bị ướt `10%`.
- **SFX:** Gió cỏ nhẹ + tiếng bụng `ộc ộc` + `page_flip`.
- `N`: "Sáng ngày thứ hai ở Xứ Mực, cả ngày qua chưa có gì vào bụng nên thanh đói của Vối đã tụt đỏ xuống hai mươi tư phần trăm."
- `V`: "Đói quá... chân tay bủn rủn cả rồi! Hôm nay phải kiếm gì ăn mới được."

#### **S02 — Sổ Tay giao việc & Nhặt nguyên liệu làm Rìu (`9–22s` · `day` · Trung `1.12` pan phải)**
- **Hình & Diễn xuất:** Sổ Tay lật trang **`NHIỆM VỤ: Tạo Rìu Đá (1 Cành · 1 Đá Lửa) + Gom thức ăn`**. Vối cúi nhặt **`2` Cành Khô**, **`2` Đá Lửa**, **`4` Cỏ Khô** và **`3` Quả Mọng** — ăn vội `2` quả (Đói `24% => 34%`).
- **SFX:** `page_flip`, `footstep_grass`, tiếng nhặt *tách-keng*, `eat_chomp`.
- `N`: "Quyển sách tự lật trang, nhắc Vối gom cành khô và đá lửa để chế rìu. Cậu vội vơ cỏ khô, đá xám, nhặt thêm mấy quả mọng ven bụi."
- `V`: "Ăn tạm hai quả đã... vẫn đói meo à, nhưng đỡ chóng mặt rồi!"
- `N`: "Bụng nhích lên ba mươi tư phần trăm, nhưng chừng này chẳng thể cầm cự nổi tới tối."

#### **S03 — Chế Rìu Đá #1 (`22–31s` · `day` · Đặc tả `1.38` => Trung)**
- **Hình & Diễn xuất:** Vối ghép `1 Cành Khô + 1 Đá Lửa` → tia sáng lóe -> toast **`RÌU ĐÁ`**. Vối xoay thử lưỡi rìu, mắt sáng rỡ.
- **SFX:** `craft_pop`, `axe_chop` nhẹ.
- `N`: "Cốp! Chiếc rìu đá thô sơ đầu tiên đã nằm gọn trong tay Vối."
- `V`: "Làm được rồi! Giờ đi đốn thông gom củi thôi!"

#### **S04 — Chặt liên tiếp 2 cây thông, `durbar` mòn rõ (`31–44s` · `day` · Trung `1.15` rung nhẹ mỗi nhát)**
- **Hình & Diễn xuất:** Vối vung rìu đốn **cây thông thứ nhất** (ngả người -> bổ `110°` -> dội lại, lá rụng) → cây đổ văng `3 Gỗ + 1 Hạt Thông` (`durbar 100%=>62%`). Cắt nhanh sang **cây thứ hai** → đổ tiếp `+3 Gỗ` (`durbar 62%=>25%` chuyển vàng cam!).
- **SFX:** `axe_chop` ×6, `tree_fall_thud` ×2.
- `N`: "Vối đốn liên tiếp hai thân thông lớn. Cộp! Cộp! Rắc — ầm! Từng khúc gỗ tròn rơi lăn lóc khắp thảm cỏ."
- `V`: "Nặng tay quá... mà khoan, sao lưỡi rìu lại sứt mẻ hết rồi?"
- `N`: "Cả buổi sáng đã trôi qua, thanh độ bền của chiếc rìu tụt nhanh xuống mức báo động."

#### **S05 — Rìu #1 gãy đôi → Chế lại Rìu #2 (`44–56s` · `day` · Cận `1.30` => Trung)**
- **Hình & Diễn xuất:** Nhát đầu vào **cây thông thứ ba**, lưỡi rìu nứt toác bay vèo (`durbar => 0%` đỏ!). Vối đơ mặt nhìn cán gỗ cụt, rồi lôi **`1 Cành + 1 Đá Lửa`** dự trữ ghép **`Rìu Đá #2`** → đốn ngã cây thứ ba (`+3 Gỗ`, tổng `9 Gỗ`).
- **SFX:** `tool_break` (`RẮC!!`), `craft_pop`, `axe_chop`, `tree_fall_thud`.
- `N`: "Vừa bổ vào thân cây thứ ba, lưỡi rìu bỗng nứt toác — rắc! Gãy làm đôi ngay trước mặt."
- `V`: "Ối! Đồ vừa chế sáng nay mà đã hỏng rồi sao?!"
- `N`: "Ở Xứ Mực, công cụ nào cũng có hạn dùng. Hết cách, Vối đành ghép vội cây rìu thứ hai rồi hạ nốt thân thông cuối."

#### **S06 — Trưa Ngày 2: Gom Cỏ/Cành & ĐẦY TÚI (`56–68s` · `day` · Trung `1.10` pan trái)**
- **Hình & Diễn xuất:** Đồng hồ qua trưa (`BAN NGÀY` giữa cung). Vối lượm thêm **`5 Cỏ Khô + 5 Cành Khô + 1 Đá Lửa + 2 Quả Mọng`**. Bỗng icon túi rung báo **`ĐẦY TÚI!`**, Vối gãi đầu **vứt tạm `3` Hạt Thông xuống đất** (đúng gag BroNub!).
- **SFX:** `footstep_grass`, tiếng nhặt *chít*, tiếng `bộp` thả hạt.
- `N`: "Giữa trưa, cậu cặm cụi nhặt thêm cả nắm cỏ khô, cành cây và đá lửa dọc lối mòn — đến mức cái túi nhỏ căng phồng không nhét nổi nữa."
- `V`: "Chật ních rồi... đành bỏ tạm mấy hạt thông này xuống đất vậy, đừng biến mất nhé!"
- `N`: "Đủ đồ nghề dự phòng, Vối lại lao đi tìm thứ ăn cho no bụng."

#### **S07 — Chiều Ngày 2: Đồng cỏ Hồ Ếch (`68–76s` · `day` · Toàn `1.04` lia chậm)**
- **Hình & Diễn xuất:** Xa xa trên đồi có đàn **`beefalo`** (dùng `props_dst_lib.beefalo`!). Trước mặt Vối là **Hồ Nước** (`pond_edge`) và 4 con **Ếch** nhảy lộp bộp. Đói tụt lại **`22%` đỏ `!`**.
- **SFX:** `frog_croak` ×2, tiếng nước `splash`.
- `N`: "Đi dọc đồng cỏ, cậu thấy xa xa có đàn bò lông rậm, còn ngay dưới chân là cả một hồ nước đầy ếch béo."
- `V`: "Quá đã! Bữa tối đây rồi!"

#### **S08 — Cao trào Ngày 2: Bầy Ếch quật lưỡi đánh rơi đồ (`76–91s` · `day` · Trung `1.18` shake Hit)**
- **Hình & Diễn xuất:** Vối tiến lại đánh `1` con ếch → **3–4 con ếch đồng loạt quật lưỡi đỏ chót** (*BỐP! BỐP!*), **đồ trong túi (Cỏ, Cành, Gỗ) văng lả tả ra đất**, Máu tụt `100% => 62%`! Vối hoảng nhưng lùi né cú thè lưỡi, phản công hạ gọn `2` con → vội gom lại hết đồ rơi + **`2` Chân Ếch**!
- **SFX:** `frog_slap` ×3, tiếng đồ rơi *cộp*, `hit` thump.
- `N`: "Nhưng vừa chạm vào một con, cả bầy ếch đã nhảy xổ ra đánh hội đồng! Mỗi cú quật lưỡi làm đồ đạc trong túi Vối văng tung tóe đầy mặt đất."
- `V`: "Á! Đau quá! Thả cỏ với gỗ của mình ra đi!"
- `N`: "Đau điếng nhưng không bỏ chạy, Vối né gọn cú thè lưỡi, vung rìu hạ liền hai con rồi ôm sạch đồ lẫn hai cặp chân ếch chạy đi."

#### **S09 — Chạng Vạng Ngày 2: Dựng Bãi Lửa & Nướng Chân Ếch (`91–108s` · `dusk` · Trung `1.16`)**
- **Hình & Diễn xuất:** **Cầu nối `day => dusk` mượt `2s`!** Trời ngả cam tím, đồng hồ chuyển **`CHẠNG VẠNG`**, bụng còn **`18%` đỏ `!`**. Sổ Tay mở **`Tạo Bãi Lửa Nhỏ (3 Cỏ · 2 Gỗ)`**. Vối xếp `-3 Cỏ -2 Gỗ` → quẹt đá lửa `TÁCH!` bùng sáng → xiên `2` Chân Ếch + `2` Dâu nướng `XÈO!` → ăn ngấu nghiến, **Đói vọt `18% => 78%` xanh!**
- **SFX:** `page_flip`, `flint_spark`, `sizzle`, `eat_chomp` ×2.
- `N`: "Mặt trời hạ thấp, chạng vạng cam rực phủ xuống đồng cỏ. Bụng Vối chỉ còn mười tám phần trăm, sắp lả đến nơi."
- `N`: "Theo trang sách, cậu lấy ba cỏ khô cùng hai khúc gỗ vừa chặt dựng nên bãi lửa nhỏ. Tách! Lửa bùng ấm áp, Vối vội xiên chân ếch nướng xèo xèo."
- `V`: "Chà... nóng hổi thơm phức! Cuối cùng cũng được no một bữa ra trò!"

#### **S10 — Cuối Chạng Vạng 2: Hai củ Nhân Sâm (1 chết, 1 biết chạy!) (`108–118s` · `dusk` · Trung `1.14`)**
- **Hình & Diễn xuất:** Cạnh bãi lửa, Vối thấy 2 lá xanh ló lên: nhổ **củ thứ nhất** → nó **chết khô im lìm** (cất vào túi). Nhổ **củ thứ hai** → *Tưng!* **bật dậy nhảy lăng xăng chạy vòng sau lưng Vối**!
- **SFX:** tiếng bật lò xo *boing*, bước chân lí nhí.
- `N`: "Sát mép cỏ, Vối nhổ được một củ nhân sâm nằm im bất động. Tưởng vớ bở, cậu nhổ tiếp củ thứ hai — nào ngờ nó bật dậy nhảy lăng xăng trêu ngươi ngay sau lưng!"
- `V`: "Ơ kìa! Sao củ nhân sâm lại biết chạy theo mình thế này?!"

#### **S11 — Đêm 2 Trọn Vẹn: Tiếp củi, Giữ lửa & Bình minh (`118–142s` · `night => dawn` · Toàn `1.04 => 1.12` · `24s`!)**
- **Hình & Diễn xuất:** Chuyển mượt `dusk => night`, đồng hồ sang **`MÀN ĐÊM`**. Vối ôm củ sâm chạy về lửa, **bỏ thêm `-2 Gỗ` vào lửa** (lửa bùng cao; Gỗ còn `5`!). Củ sâm sống **cuộn tròn ngủ ngon** sát đống lửa. Ngoài rìa sáng, **bàn tay Bóng Đói thò vào thử → `XÈO!` rụt vội**! Vối ngáp dài, canh lửa lách tách suốt từng ô Đêm → **vòng sáng `holes_r` loang dần rộng qua 2 mép màn hình**, ánh bình minh ấm hửng lên!
- **SFX:** gió đêm êm, `sizzle` lửa lách tách, `shadow_hiss` khi bóng rụt, tiếng chim sáng sớm mờ.
- `N`: "Màn đêm thứ hai sập xuống. Vối chạy tọt về bãi lửa, nhanh tay bỏ thêm hai khúc gỗ để ngọn lửa cháy bừng tới sáng."
- `N`: "Củ nhân sâm lạ cũng chịu cuộn tròn ngủ cạnh chân. Ngoài rìa tối, bàn tay bóng đen lại lén thò vào thăm dò — xèo! Bỏng rát, nó lập tức rụt mất."
- `V`: "Phù... may quá, có lửa là đêm nay yên tâm rồi. Ngủ chợp mắt chút thôi."
- `N`: "Đồng hồ chậm rãi quay qua từng ô đêm tĩnh lặng. Lửa liu riu đến gần sáng, trời dần hửng hồng — Vối an toàn bước sang ngày thứ ba."

---

### PHẦN B — NGÀY 3 (`LỄ HỘI ĐÈN MỰC | CÒN 4 NGÀY`, ~`115s`)

#### **S12 — Sáng Ngày 3: Củ sâm chui đất & Đổi đếm ngược (`142–150s` · `day` · Trung `1.12`)**
- **Hình & Diễn xuất:** Đồng hồ nhảy sang **`NGÀY 3`** + thanh dưới đổi mượt **`CÒN 5 NGÀY => CÒN 4 NGÀY`**. Nắng sáng chiếu xuống — **củ sâm sống rùng mình chui tọt xuống đất biến mất!** Vối chớp mắt ngơ ngác, ăn nốt `1` Quả Mọng cuối.
- **SFX:** tiếng chui đất *sột*, `eat_chomp`.
- `N`: "Sáng ngày thứ ba, vừa thấy nắng lên, củ nhân sâm tối qua đã tự chui tọt xuống lòng đất ngủ mất."
- `V`: "Ủa, biến đi đâu mất rồi?! Thôi kệ, ăn nốt quả dâu rồi đi làm việc khác vậy."

#### **S13 — Sổ Tay & Chế Cuốc Chim (`150–159s` · `day` · Đặc tả `1.36`)**
- **Hình & Diễn xuất:** Sổ Tay mở **`NHIỆM VỤ: Tạo Cuốc Chim (2 Cành · 2 Đá Lửa) => Tìm Vàng`**. Vối ghép **`-2 Cành -2 Đá Lửa`** → toast **`CUỐC CHIM`**.
- **SFX:** `page_flip`, `craft_pop`.
- `N`: "Quyển sách mở sang mục mới: cần đá và vàng để dựng cỗ máy đầu tiên. Vối ghép hai cành khô cùng hai đá lửa thành chiếc cuốc chim."
- `V`: "Hết sạch đá lửa rồi... mong bãi đá kia có bù lại được!"

#### **S14 — Bãi Đá Vân Vàng (`159–171s` · `day` · Trung `1.16` shake)**
- **Hình & Diễn xuất:** Vối đi tới bãi đá: gõ vỡ **`1` tảng đá thường** + **`1` tảng đá vân vàng** (`KENG! KENG!`), **Cuốc Chim tụt `100%=>40%`**, thu **`+5 Đá, +2 Đá Lửa, +2 Vàng`** văng sáng lấp lánh!
- **SFX:** `pickaxe_clang` ×5, `rock_crumble` ×2.
- `N`: "Trước mặt cậu là bãi đá với những đường vân vàng óng ánh. Keng! Keng! Từng mảng đá vỡ tung, rơi đầy đất năm viên đá, hai đá lửa và hai thỏi vàng quý giá."
- `V`: "Vàng thật kìa! Hôm nay đổi đời rồi!"

#### **S15 — Dựng Máy Khoa Học đầu tiên (`171–182s` · `day` · Trung `1.18` zoom nhẹ)**
- **Hình & Diễn xuất:** Đủ `1 Vàng + 4 Gỗ + 4 Đá` → Sổ Tay sáng rực → Vối dựng **`Máy Khoa Học`** (`props_ep02.science_machine` chuẩn gỗ đồng!), bánh răng quay rì rầm, đèn bật sáng, bảng công thức mở ra (`Dây Thừng`, `Mũ Rơm`, `Bẫy Thú`, **`Ba Lô Cỏ: 4 Cỏ Khô + 4 Cành Khô`**)!
- **SFX:** `craft_pop`, tiếng bánh răng máy rì rầm.
- `N`: "Vối lập tức ghép một vàng, bốn gỗ và bốn đá. Rầm! Cỗ Máy Khoa Học đầu tiên mọc lên ngay giữa trại, bánh răng đồng quay rì rầm mở ra hàng loạt công thức mới."
- `V`: "Ôi, có cả ba lô cỏ nữa! Từ giờ không sợ chật túi nữa rồi!"

#### **S16 — Thiếu Cành Khô → Vối đi hái bổ sung (`182–192s` · `day` · Trung `1.12` pan trái)**
- **Hình & Diễn xuất:** Vối bấm vào công thức **`Ba Lô Cỏ (4 Cỏ · 4 Cành)`** → checklist hiện **`Cỏ 6/4 ✓ · Cành 3/4 !`** (thiếu đúng `1` cành!). Vối chạy ra bụi cành gần trại **nhặt thêm `+3 Cành Khô` + `+2 Cỏ Khô`** (hiện `+Cành`, `+Cỏ`!).
- **SFX:** `footstep_grass`, tiếng nhặt *sột* ×3.
- `N`: "Vừa định may ba lô cỏ, cậu lại khựng người: cỏ khô đã đủ, nhưng cành cây chỉ còn đúng ba nhánh. Vối lại phải chạy quanh bụi cây hái thêm cỏ và cành mang về."
- `V`: "Đủ bốn cỏ bốn cành rồi đây, chạy về máy thôi!"

#### **S17 — Bỏ nguyên liệu vào phễu & May Ba Lô Cỏ (`192–203s` · `day` · Trung `1.20`)**
- **Hình & Diễn xuất:** Vối nạp **`4 Cỏ Khô + 4 Cành Khô`** vào phễu máy (đủ `4/4` chấm tích xanh!), đèn loé sáng → **`BỤP!`** **`Ba Lô Cỏ (+8 ô)`** rơi xuống đất → Vối đeo lên lưng, nhảy vui!
- **SFX:** tiếng máy quay nhanh, `craft_pop`, `equip_clink`.
- `N`: "Bốn cỏ khô cùng bốn cành cây lần lượt rơi vào phễu. Bánh răng quay tít, đèn lóe rực — bụp! Chiếc ba lô cỏ hoàn thành, mở rộng thêm hẳn tám ô chứa đồ."
- `V`: "Nhẹ tênh mà rộng mênh mông! Giờ đi gom đồ thoải mái rồi!"

#### **S18 — Buổi Chiều Ngày 3: Dùng túi mới gom củi & đồ dự trữ (`203–215s` · `day` · Toàn `1.06` pan phải)**
- **Hình & Diễn xuất:** Nắng chiều xế nhẹ (ấm hơn trưa!). Đeo Ba Lô Cỏ mới, Vối đi gom **`+3 Gỗ`** (Rìu #2 tụt `82%=>38%`), **`+4 Cỏ Khô`, `+3 Cành Khô`, `+3 Quả Mọng`** — từng món bay gọn vào ba lô không còn đầy!
- **SFX:** `axe_chop` ×2, `tree_fall_thud`, `footstep_grass`, tiếng nhặt.
- `N`: "Còn cả buổi chiều trước mặt, Vối tận dụng chiếc ba lô mới: chặt thêm ba khúc gỗ, nhặt đầy cỏ khô, cành cây cùng mấy quả mọng tươi — mọi thứ đều xếp gọn ơ trên lưng."
- `V`: "Đeo ba lô thích thật đấy, chẳng phải vứt bỏ thứ gì nữa!"

#### **S19 — Chạng Vạng Ngày 3: Mặt trời hạ cam, về trại tiếp lửa (`215–228s` · `dusk` · Trung `1.12`)**
- **Hình & Diễn xuất:** **Cầu nối `day => dusk` rõ nét `2.5s`!** Mặt trời lặn đỏ cam sau rặng thông, đồng hồ quay rõ sang **`CHẠNG VẠNG`**, chim/đom đóm bay nhẹ. Vối ôm củi về trại, **bỏ `-2 Gỗ` vào Bãi Lửa Nhỏ** (lửa bùng cao; Gỗ còn `2`), ăn **`2` Quả Mọng** (Đói `52% => 72%`).
- **SFX:** gió chiều, `footstep_grass`, `flint_spark`/tiếng lửa bùng, `eat_chomp`.
- `N`: "Chẳng mấy chốc, ánh nắng chiều tắt dần, chạng vạng cam sẫm lại phủ xuống khu rừng. Đồng hồ chuyển sang giờ nguy hiểm."
- `N`: "Vối vội quay về bên cỗ máy khoa học, thêm hai khúc gỗ vào bãi lửa rồi nhai tạm hai quả mọng cho ấm bụng."
- `V`: "Lửa lớn lại rồi... tối nay ấm lắm đây!"

#### **S20 — Đêm 3 Trọn Vẹn: Bình yên, Luật lửa & Sổ Tay cảnh báo (`228–249s` · `night => dawn` · `21s`!)**
- **Hình & Diễn xuất:** Chuyển mượt `dusk => night`, đồng hồ sang **`MÀN ĐÊM`**. Vối ngồi tựa bên lửa ấm cạnh Máy Khoa Học quay chậm. **Bóng Đói thò tay vào rìa sáng → `XÈO!` rụt lại**. Lúc `235s`, **Sổ Tay tự mở sáng rõ** (KHÔNG bị thẻ `NGÀY 4` đè!): **`CẢNH BÁO: Ngày 4 phải dựng Lửa Trại Đá & Nồi Nấu Ăn — Đêm Trăng Rằm đang tới!`**. Sổ Tay mờ dần lúc `244s`, đồng hồ quay qua hết các ô Đêm → **vòng sáng `holes_r` loang qua 2 mép màn hình** trời hửng sáng dần!
- **SFX:** `shadow_hiss`, `page_flip`, gió đêm êm, tiếng bánh răng chậm.
- `N`: "Đêm thứ ba bình yên trôi qua bên ánh lửa ấm và cỗ máy mới. Ngoài bóng tối, cánh tay mực vẫn thò vào rồi rụt vội mỗi khi chạm hơi nóng."
- `N`: "Nhưng quyển sách bỗng tự mở trang cảnh báo đỏ: cứ ăn đồ nướng sơ thế này mãi sẽ không trụ nổi — ngày mai phải dựng Nồi Nấu Ăn trước khi quá muộn."
- `V`: "Lại còn Đêm Trăng Rằm nữa sao...? Ngày mai chắc chắn phải làm được nồi cơm đầu tiên!"
- `N`: "Ánh lửa cháy đến tận gần sáng. Từng mảng trời hửng dần, nhưng thử thách thật sự giờ mới bắt đầu."

#### **S21 — Thẻ chuyển `NGÀY 4` (`249–253s` · HUD trên trượt ra, `4s`)**
- **Hình:** HUD trên trượt ra gọn, Sổ Tay đã tắt, thẻ **`NGÀY 4 — NỒI CƠM ĐẦU TIÊN`** nổi rõ trên nền trời hửng sáng.
- *(Nhịp âm thanh chuyển sang trầm, trống tim khẽ.)*

#### **S22 — Kết mở chuẩn `stinger_eye` (`253–257s`)**
- **Hình & SFX:** Tối dần => giọt mực rơi `tõm` => con mắt trắng mở + nụ cười quỷ mị => phụ đề **`Theo dõi để xem tập tiếp nhé.`**
- `N`: "Theo dõi để xem tập tiếp nhé."

---

## 3. TỰ PHẢN BIỆN ĐỘC LẬP (KHÂU 6 — 4 RỦI RO THẬT & CÁCH XỬ LÝ)
1. **Thời lượng dài (`~257s` ≈ `4:17`):** Có thể hơi mỏi nếu cảnh đứng im lâu → **Xử lý:** mỗi shot `8–14s`, cắt cỡ cảnh xen kẽ (Toàn / Trung / Cận / Đặc tả), không lặp 1 góc máy > 2 shot liền, lời `N` + `V` chạy liên tục không dead-air. *(Đúng chỉ đạo *"phim dài cũng được miễn xuyên suốt"*.)*
2. **Đếm số lượng đồ (`Cỏ/Cành/Gỗ/Đá/Vàng`) trên hình có dễ rối?** → **Xử lý:** Không nhồi bảng inventory game; chỉ hiện **toast ngắn gọn** lúc nhặt/mòn/chế (`+2 Đá Lửa`, `Rìu #1 gãy!`, `Cành 3/4 !`) và **thanh `Nhiệm vụ` 1–2 việc cụ thể** ở trên.
3. **Chuyển `day => dusk => night => dawn` ở CẢ Ngày 2 lẫn Ngày 3:** Phải kiểm tra **`phase_at_ep02(t)` trả đủ `day` / `dusk` / `night`** cho cả 2 ngày và **`holes_r` loang `> 960px` lúc bình minh** (tránh bẫy hành lang tối & `NameError V2` như bản cũ!).
4. **Chi phí render GitHub Actions (`~7.710 frame` ở `257s`):** Gấp ~`1.6×` bản `160.45s` → đẩy lên **`chunks=12`** (workflow `render-v3.yml` đã hỗ trợ sẵn `4–12`!) để thời gian CI vẫn giữ tầm **`~10–12 phút`**. Đồng thời chia **`scene_ep02.py` + `timeline_ep02.py` + `build_audio_ep02.py` + `build_mix_ep02.py`** chạy kiểm thử cục bộ `preflight.py --smoke` & QA ảnh từng chặng `Ngày 2 / Đêm 2 / Ngày 3 / Chạng Vạng 3 / Đêm 3` trước khi render CI.

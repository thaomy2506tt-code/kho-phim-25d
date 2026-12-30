# KỊCH BẢN TẬP 03 (PHƯƠNG ÁN A — ĐÃ CHỐT 2026-12-29) — XỨ MỰC
**Tên tập:** *Ngày 4–5: Nồi Nấu Ăn Đầu Tiên & Cái Bẫy Kẹo Đắng*
**Trạng thái:** ĐÃ DUYỆT (Phương án A) — **ĐÃ CODE + TÁCH 2 TẬP theo luật 2026-12-30: Tập 03 = Ngày 4 (`172.30s`), Tập 04 = Ngày 5 (`164.21s`), mỗi tập hook đầu + stinger giọt mực/con mắt riêng.**
**Định dạng:** Shorts dọc `1080×1920`, `30 fps`, dự kiến **~280–310s**, **~22 shot (`S01..S22`)**, **~60 dòng thoại `N`/`V`**, phụ đề **3–5 chữ/lần**.
**Thanh đáy chuẩn:**
- Ngày 4 (`S01–S11`): **`LỄ HỘI ĐÈN MỰC` | `CÒN 3 NGÀY`**
- Ngày 5 (`S12–S21`): **`LỄ HỘI ĐÈN MỰC` | `CÒN 2 NGÀY`** → `S22` thẻ `NGÀY 6 — TIẾNG HÚ TRONG ĐÊM` + stinger.

**Nguồn đối chiếu thật:**
- `episodes.json` ep3: missions `Dựng Lửa Trại Đá → Thu 6 Than → Dựng Nồi Nấu Ăn → Nấu Thịt Viên`; props `Than, Kẹo Cứng, Vòng Hoa, Xẻng`; creatures `Gà Tây Ranh, Ong Hộ Vệ, Xúc Tu`; `climax_type: comic_fail`; `next_card: NGÀY 6 — TIẾNG HÚ TRONG ĐÊM`.
- `01-dewey` Ngày 4 `[00:05:10–00:06:51]`: 4 rau củ → Salad/Ratatouille; **sai lầm #1: 4 Mật Ong → Kẹo Cứng (Taffy) trừ 3 máu**.
- `01-dewey` Ngày 5: mưa nhẹ mùa Thu, hái Hoa `+5` não/bông, Xẻng đào gốc Cành/Cỏ/Quả Mọng về trồng (Cành Khô không cần phân), thoáng Đầm Lầy/Xúc Tu/Người Cá rồi quay về.
- `crafting_recipes.json` (100% chuẩn): **Nồi Nấu Ăn** `3 Đá Cắt + 6 Than + 6 Cành` (sci1); **Lửa Trại Đá** `2 Gỗ + 12 Đá` (hand); **Xẻng** `2 Cành + 2 Đá Lửa` (sci1, 25 lần dùng); **Bó Đuốc** `2 Cỏ + 2 Cành` (75s cháy). *Đá Cắt* = ghép 3 Đá thường (DST Refine) — KB chưa ghi, khi làm timeline phải ghi chú nguồn này trong Sổ Tay.
- `mechanics.json` + doc 23: Thu `8/6/2`, Đêm Thu tối thiểu `18–30s` → Ep03 lấy **mỗi Đêm 28–35s** cho đủ kì bí (chủ xưởng chốt 2026-12-29). Trăng Rằm Ngày 11 (`full_moon_days`) — Ep03 chỉ **cảnh báo chữ**, không hiện quái trăng.
- Kế thừa cuối Ep02 v2 (bảng continuity `tap-02...v2` dòng `S20`): túi `Cỏ 8 · Cành 5 · Đá Lửa 2 · Gỗ 2 · Đá 1 · Vàng 1 · Dâu 1`, Rìu #2 `38%`, Cuốc `40%`, Ba Lô Cỏ `+8 ô`, tại trại: Máy Khoa Học + Bãi Lửa Nhỏ.

**Giọng đọc:** `N` = `vi-VN-NamMinhNeural +8%/-3Hz/+5%`; `V` = `+10%/+20Hz/+15%`. Không khoảng lặng chết `>1.0s`. Mỗi pha Sáng→Trưa→Chiều→Chạng Vạng→Đêm→Bình Minh đều có cầu nối hình+âm `1.5–3s` (grade trời, lửa, mưa/gió/dế, gà cồ sáng).

---

## 1. BẢNG KẾ TOÁN TÚI ĐỒ & ĐỘ BỀN (`INVENTORY CONTINUITY` — 0 đồ tự mọc)

| Mốc | Sự kiện | Cỏ | Cành | Đá Lửa | Gỗ | Đá | Đá Cắt | Than | Vàng | Đặc biệt / Độ bền |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `S01` Đầu Ngày 4 | Kế thừa Ep02 | 8 | 5 | 2 | 2 | 1 | 0 | 0 | 1 | Dâu 1 · Rìu#2 38% · Cuốc 40% · Lửa Nhỏ ở trại |
| `S02` Đập đá | `+9 Đá, +2 Đá Lửa` (Cuốc 40→25%) | 8 | 5 | 4 | 2 | 10 | 0 | 0 | 1 | |
| `S03` Ghép Đá Cắt | `-9 Đá → +3 Đá Cắt` | 8 | 5 | 4 | 2 | 1 | 3 | 0 | 1 | |
| `S04` Đốt cây lấy Than | Đốt có kiểm soát 2 cây (`-2 Gỗ` mồi), còn đốm than | 8 | 5 | 4 | 0 | 1 | 3 | 6 | 1 | Rìu#2 38→10% (chặt mồi) — *gãy đầu Ep04* |
| `S05` Dựng Lửa Trại Đá | `-2 Gỗ` **không đủ** → chặt thêm `+3 Gỗ` rồi `-2 Gỗ, -12 Đá` ⚠️ xem ghi chú | 8 | 5 | 4 | 1 | −11* | 3 | 6 | 1 | *Continuity phải chốt lại ở khâu timeline: cần ≥12 Đá — phương án: S02 đập `+12 Đá` (2 tảng), xem §6 rủi ro 2* |
| `S06` Dựng Nồi Nấu Ăn | `-3 Đá Cắt, -6 Than, -6 Cành` (thiếu 1 Cành → hái bù `+2 Cành` ở S06) | 8 | 1 | 4 | 1 | * | 0 | 0 | 1 | Nồi ở trại, cạnh Lửa Đá |
| `S07` Nướng dâu/ếch khô | Ăn `1 Dâu` + `1 Chân Ếch khô` còn sót | 8 | 1 | 4 | 1 | * | 0 | 0 | 1 | Đói hồi vừa |
| `S08–S09` Thu mật + nấu sai | Hái tổ ong hoang `+4 Mật` (**không đánh ong hộ vệ** — lấy tổ trống bị bỏ) → nấu 4 Mật → **Kẹo Cứng, Máu −3** | 8 | 1 | 4 | 1 | * | 0 | 0 | 1 | 🍬 Kẹo Cứng ×1 (ăn rồi hết) |
| `S10` Đêm 4 ~32s | Lửa Đá cháy, bóng rụt `XÈO!`, tiếng đêm kì bí | 8 | 1 | 4 | 1 | * | 0 | 0 | 1 | Tiếp `2 Gỗ`? — *ghi chú: Gỗ chỉ còn 1 → Sổ Tay nhắc đi gom sáng mai* |
| `S12–S14` Mưa Ngày 5 | Chế Xẻng `-2 Cành` lấy từ hái bù; đào `1 gốc Cành, 1 bụi Quả` | 6 | 1 | 2 | 1 | * | 0 | 0 | 1 | Xẻng 25→21 lần · Ướt tăng khi mưa |
| `S15–S17` Hái hoa + Đầm Lầy | `+5 Hoa` (Não ↑), thoáng Xúc Tu, quay về | 6 | 1 | 2 | 1 | * | 0 | 0 | 1 | Vòng Hoa đội đầu (Não hồi chậm) |
| `S18–S20` Chạng Vạng→Đêm 5 ~32s | Trồng gốc ở trại, Lửa Đá, cảnh báo Trăng Rằm (Ngày 11) + Chó Săn Ngày 6 | 6 | 1 | 2 | 1 | * | 0 | 0 | 1 | Kết mở → Ep04 |

⚠️ **Chốt trước khi code:** bảng trên còn 1 nút thắt toán Đá/Gỗ (S02/S05). Khâu timeline phải đập thêm tảng đá hoặc chặt thêm cây *trong kịch bản* — cấm cộng đồ lén. (Đây là lỗi cố ý bóc ở cổng 6, không che.)

---

## 2. KỊCH BẢN & SHOTLIST CHI TIẾT (`S01..S22`, ~`290s` — số giây là ước lượng cổng 3, chốt bằng TTS thật ở cổng 5)

### PHẦN A — NGÀY 4 (`CÒN 3 NGÀY` · day `S01–S07`, dusk `S08–S09`, night `S10–S11`)

**S01 — Bình minh Ngày 4: trại đã có hình hài (day, toàn→trung)**
- Hình: hửng sáng, Máy Khoa Học + Lửa Nhỏ + Nồi… chưa có nồi. Vối ngáp, ôm bụng (Đói ~35% vàng, chưa đỏ).
- `N`: "Sáng ngày thứ tư, trại nhỏ của Vối đã có máy khoa học và ba lô cỏ. Nhưng bụng cậu vẫn trống không."
- `V`: "Có máy rồi mà vẫn đói... quyển sách hôm qua dặn dựng nồi nấu ăn cơ mà!"

**S02 — Sổ Tay giao việc + đập đá (day, trung, pan)**
- Sổ Tay: **`NHIỆM VỤ: Thu 6 Than · Dựng Lửa Trại Đá · Dựng Nồi Nấu Ăn`**. Vối đập tảng đá lớn cạnh trại, Cuốc `40→25%`, lạo đá văng.
- `N`: "Quyển sách lật trang mới: ngày mai phải dựng nồi nấu ăn, trước khi đói khổ kéo đến. Vối vác cuốc chim đi đập đá."
- `V`: "Đập đá à? Ừm... đá cứng thế này, đập một hồi là gãy cuốc mất thôi!"

**S03 — Ghép Đá Cắt (day, cận tay)**
- `3 Đá → 1 Đá Cắt` ×3, anh em xếp gạch sắc cạnh. (Nửa tin nửa ngờ kiểu người mới.)
- `N`: "Theo sách chỉ, ba viên đá thường ghép lại thành một viên đá cắt sắc cạnh. Cậu đếm đủ ba viên."
- `V`: "Ghép đá mà cũng ra đá xịn hơn được à? Hay thật đấy!"

**S04 — Đốt cây lấy Than (day→chiều, toàn, shake nhẹ) — CAO TRÀO NGUY**
- Vối đốt 2 cây *có khoanh đất trống quanh*, than đen rơi lốp bốp; lửa hụt suýt bén cỏ khô bại lộ → Vối dập bằng... cát. Rìu#2 `38→10%`.
- `N`: "Than chỉ có cách đốt cây thành đốm đen. Vối đốt hai cây, lửa suýt bén sang bụi cỏ khô — cậu vội vốc cát dập."
- `V`: "Cháy! Cháy lan mất! May mà dập kịp... than này khó kiếm quá đi mất!"

**S05 — Dựng Lửa Trại Đá (chiều, trung→toàn)**
- Xếp `12 Đá` vòng tròn + `2 Gỗ` giữa, lửa đá bùng lớn hơn hẳn Bãi Lửa Nhỏ, sáng hơn, lâu hơn.
- `N`: "Sách bảo dựng lửa trại đá bằng mười hai viên đá và hai khúc gỗ. Ngọn lửa mới bùng lên, ấm và sáng hơn hẳn."
- `V`: "Oa... lửa này to ghê! Tối nay không sợ bóng đen rồi!"

**S06 — Dựng Nồi Nấu Ăn (chiều→dusk, cận→trung)**
- Thiếu 1 Cành → chạy vòng hái vội → đặt `3 Đá Cắt + 6 Than + 6 Cành`. Nồi gang đen xì trên kiềng lửa đá thành hình. **Đây là "base chính thức" đầu tiên.**
- `N`: "Thiếu đúng một cành, Vối chạy vòng hái bù. Xong xuôi, cỗ nồi nấu ăn đen xì đứng vững trên lửa trại đá."
- `V`: "Nồi! Nồi nấu ăn đầu tiên của mình! Từ nay không ăn đồ sống nữa rồi!"

**S07 — Nấu đúng lần đầu: Thịt Viên… hụt thịt (dusk, trung)**
- Chỉ có Dâu + Chân Ếch khô → ra **Thịt Viên chay-lite** hồi vừa. Vối ăn ngon lành. (Mở đường cho sai lầm ngay sau.)
- `N`: "Nồi đầu tiên nấu chân ếch khô với quả mọng. Thơm nức cả trại, Đói của Vối hồi lên thấy rõ."
- `V`: "Chà... nóng hổi thơm phức! Cuối cùng cũng được ăn món nấu trong nồi rồi!"

**S08 — Tổ ong hoang & tham lam (dusk→tối, trung)**
- Thấy tổ ong **bị bỏ hoang** trên cây, lén lấy `4 Mật Ong` (Ong Hộ Vệ bay đi hết sau hoàng hôn — Vối *không* đánh tổ có ong).
- `N`: "Chiều muộn, Vối thấy tổ ong bỏ hoang còn sót mật. Cậu rón rén lấy bốn mật ong, bụng đã nghĩ đến kẹo ngọt."
- `V`: "Mật ong nè... ngọt lịm luôn! Nấu nồi mật này ăn mới đã!"

**S09 — CÁI BẪY KẸO ĐẮNG (night mở đầu, cận nồi→mặt) — CAO TRÀO HÀI**
- Bốn mật vào nồi → **BÙM nhỏ**: Kẹo Cứng đen sì, cứng như đá. Cắn một miếng: **rắc! Máu −3**, mặt nhăn. Sổ Tay hiện `KẸO CỨNG: hồi não, trừ máu — nấu sai!`.
- `N`: "Bốn mật ong bỏ vào nồi, tưởng ra kẹo ngọt. Ai ngờ thành cục kẹo cứng đen sì — cắn một cái, răng kêu rắc, máu tụt mất ba phần."
- `V`: "Á! Cứng như đá vậy! ...máu... sách ơi, sao nấu mật lại ra kẹo đắng chứ!"

**S10 — ĐÊM 4 KÌ BÍ (~32s, night, chậm)**
- Lửa trại đá cháy đều. Ngoài vòng sáng: gió rít qua kẽ đá, tiếng dế đứt quãng, **cành khô gãy "rắc" ở xa** — Vối giật mình quay lại: chỉ là sóc. Bóng đen thò tay vào vùng lửa rồi **rụt lại XÈO!** (lửa còn → không cắn, đúng luật). Vối ôm ba lô, thỉnh thoảng liếc ra bóng tối, trăng non treo.
- `N`: "Đêm xuống, lửa trại đá cháy đều. Ngoài kia gió rít, cành khô gãy rắc ở xa — một con sóc giật mình chạy trốn."
- `V`: "Ai... ai đó à? À, sóc thôi. Ngủ ngoan nhé lửa ơi, đừng tắt nhé!"
- `N`: "Bóng đen thò tay thử vào vòng sáng rồi rụt lại bỏng. Có lửa đá, đêm nay yên bình hơn hẳn."
- SFX: lửa lách tách nền, dế, gió, *XÈO!*, sóc chạy lá khô. **Muốn kì bí phải có khoảng lặng có chủ đích** (cấm nhạc lấn).

**S11 — Bình minh Ngày 4/5 (dawn cầu nối ~2.5s)**
- Trời hửng, mưa lộp bộp đầu tiên chạm lá. Sổ Tay lật: `NGÀY 5: chế Xẻng, trồng cây, hái hoa`.
- `N`: "Đêm qua bình yên trôi qua. Trời hửng sáng, mưa phùn mùa thu bắt đầu rơi lộp bộp trên tán lá."
- `V`: "Mưa rồi... ướt hết mất. Nhưng hôm nay phải làm xẻng để trồng cây mới được!"

### PHẦN B — NGÀY 5 (`CÒN 2 NGÀY` · day `S12–S17`, dusk `S18`, night `S19–S21`)

**S12 — Mưa Thu & chế Xẻng (day, trung)**
- Mưa nhẹ xuyên suốt pha ngày (Ướt `10→45%`, chưa crit 72%). Chế Xẻng `2 Cành + 2 Đá Lửa` (25 lần dùng), đào thử gốc Cành.
- `N`: "Mưa thu rơi nhẹ, không lạnh buốt. Vối chế ngay chiếc xẻng đất và đào thử một gốc cành khô lên."
- `V`: "Xẻng này! Đào gốc cây đem về trồng ở trại mới được!"

**S13 — Đào gốc về trại (day, toàn pan theo trại) — MỞ RỘNG BASE**
- Đặt nền "vườn trại": gốc Cành (không cần phân) + bụi Quả Mọng (cần phân — ghi nợ tương lai). Base từ 2 vật (Máy+Lửa Nhỏ) → 4 vật (Máy+Lửa Đá+Nồi+Vườn).
- `N`: "Cậu đào một gốc cành khô và một bụi quả mọng đem về trại. Gốc cành không cần phân, còn bụi quả thì phải đợi phân bò."
- `V`: "Trồng ở đây! Mai mốt có quả mọng ăn dài dài luôn!"

**S14 — Hái hoa trong mưa (day, cận→trung)**
- `+5 Hoa`, Não hồi, Vối bện **Vòng Hoa** đội đầu (đẹp trai hẳn). Mất não đang tụt vì đêm/mưa được kéo lên.
- `N`: "Mưa vẫn rơi, Vối hái một nắm hoa dại. Mỗi bông hoa làm đầu óc nhẹ tênh, cậu còn bện thành vòng hoa đội lên đầu."
- `V`: "Hoa thơm quá! Đội vòng hoa này chắc... não không rối nữa đâu ha!"

**S15 — Thoáng Đầm Lầy (day, toàn — CẤM đánh)**
- Đi xa khỏi trại: mặt nước đầm lầy, **Xúc Tu** chồi lên phì phò, Người Cá lấp ló xa xa. Vối tái mặt quay đầu (người mới: biết đường lui).
- `N`: "Đi xa hơn, Vối lạc vào đầm lầy. Xúc tu chồi lên phì phò, người cá lấp ló xa xa — cậu vội quay đầu chạy về."
- `V`: "Quái gì thế kia?! Không đánh đâu... về trại thôi, ở trại an toàn hơn!"

**S16 — Gà Tây Ranh qua trại (chiều, trung, hài)**
- Gà tây ranh đi qua rỉa vườn, Vối đuổi bằng... cành cây (không giết — gợi Gà Tây cho Ep sau, tránh pro-săn sớm).
- `N`: "Chiều xuống, một con gà tây ranh lảng vảng qua vườn mới trồng. Vối vẫy cành đuổi nó đi, chưa dám săn thịt."
- `V`: "Đi chỗ khác chơi! Vườn này là của tớ đấy nhé!"

**S17 — Chạng Vạng 5: chuẩn bị đêm (dusk→night cầu nối)**
- Mưa ngớt, xếp thêm đá quanh Lửa Đá, kiểm tra Nồi (nước mưa đầy nồi — chi tiết hài: nấu canh nước mưa dở dang).
- `N`: "Chạng vạng buông xuống, mưa ngớt dần. Vối xếp thêm đá quanh lửa và phát hiện nồi đã hứng đầy nước mưa."
- `V`: "Nồi hứng nước mưa luôn... thôi, để mai nấu canh rau vậy!"

**S18 — ĐÊM 5 KÌ BÍ (~32s, night — đêm "có chuyện" nhất tới nay)**
- Lửa đá cháy. Ngoài vòng sáng: tiếng **tru xa** vọng lại lúc đêm khuya (không rõ — để dành Ep04 Ngày 6), bóng đen rụt XÈO, mắt mèo rừng lóe rồi biến mất. Vối đội Vòng Hoa ngồi canh nồi.
- `N`: "Đêm thứ năm, gió lặng bất thường. Ở đâu đó xa xa vang một tiếng tru dài — rồi im bặt giữa rừng đêm."
- `V`: "Tiếng... tiếng gì kêu vậy? Chó sói à? Thôi, đừng tắt lửa nhé, làm ơn đấy..."
- `N`: "Vòng hoa trên đầu tỏa hương nhẹ. Vối ôm gối canh nồi, chờ trời hửng sáng."
- SFX: đêm tĩnh + tru xa (reverb) + dế ngừng đột ngột 1 nhịp → dế trở lại.

**S19 — Sổ Tay cảnh báo kép (night, cận sách — vẽ SAU night_light)**
- Sách lật 2 trang: **`NGÀY 6 — TIẾNG HÚ TRONG ĐÊM` (Chó Săn)** + **`ĐÊM TRĂNG RẰM: CÒN 6 NGÀY`** (Ngày 11). Lễ hội Đèn Mực `CÒN 2 NGÀY` ngoài thanh đáy.
- `N`: "Quyển sách lật hai trang cảnh báo: ngày mai có tiếng hú trong đêm, và đêm trăng rằm đã gần kề."
- `V`: "Chó săn... trăng rằm... còn có lễ hội nữa... nhiều chuyện sắp đến quá đi mất!"

**S20 — Bình minh Ngày 6 mở (dawn, toàn)**
- Hứng sáng đầu tiên rọi xuống trại-vườn-nồi đủ hình hài **base v1**. Camera lùi xa cho thấy trại nhỏ giữa rừng — cảm giác "có nhà" lần đầu.
- `N`: "Trời hửng sáng. Trại của Vối nay đã có máy, lửa đá, nồi nấu và vườn cây — một cái nhà thật sự giữa rừng."
- `V`: "Nhà mình... ấm cúng quá. Nhưng ngày mai... tiếng hú là gì vậy trời?"

**S21 — Thẻ NGÀY 6 (card) + CTA** `NGÀY 6 — TIẾNG HÚ TRONG ĐÊM` / **S22 — Stinger chuẩn:** tối dần → giọt mực → mắt+smile quỷ → *"Theo dõi để xem tập tiếp nhé."*

---

## 3. TRỤC BASE & MỞ RỘNG KHU VỰC (khóa cho Ep04+ — theo đúng game, Vối đi từng bước)

| Tập | Base tại nhà (nâng cấp tại chỗ) | Mở rộng khu vực (đi xa dần, có đường lui) | Việc mới phải học lần đầu |
|---|---|---|---|
| **Ep03 (tập này)** | Lửa Nhỏ→**Lửa Trại Đá**, có **Nồi**, vườn gốc cây đầu tiên, Xẻng | Bãi đá (gần) → **Đầm Lầy thoáng qua** (quay về) | Than, Đá Cắt, nấu ăn, trồng cây, Vòng Hoa |
| **Ep04 (Ngày 6–7)** | Rương cất đồ, hàng rào quanh vườn, thêm lửa dự phòng | Hồ ếch (đã biết) → **bò/đồng cỏ** lấy Phân Bò (bón bụi Quả) | Chó Săn đêm đầu (`XÈO`/đứng đất cao), đuốc dự phòng |
| **Ep05 (Ngày 8–9)** | Nồi thứ 2 / Tủ Lạnh (nếu có Bánh Răng từ Robot xa) | Sa mạc thoáng, làng Heo từ xa (không vào) | Bẫy thú gà tây, thịt lớn |
| **Ep06 (Ngày 10–11)** | Gia cố trại cho Đêm Trăng Rằm (lửa đá ×2, rào) | Làng Heo đêm trăng (chỉ nhìn từ xa tới khi đủ đồ) | Heo Sói — *chỉ khi đã có giáp/đồ cơ bản* |

Nguyên tắc xuyên suốt: **base luôn là điểm lui an toàn ban đêm**; mỗi tập chỉ mở thêm 1 vòng khu vực mới, Vối luôn quay về trước chạng vạng ở lần đầu tiếp xúc.

---

## 4. AUDIO CUE (khóa cổng 5)
- SFX điểm rơi: `page_flip` (S02/S12/S19), cuốc `keng` (S02), đốt cây `xèo+bùng` (S04), cát dập `phù` (S04), lửa đá `bùng` (S05), nồi sôi `sùng sục` (S06–S07), ong `vo ve` xa (S08), kẹo `BÙM+rắc` (S09), đêm: gió/dế/dế-dừng-1-nhịp (S10/S18), `XÈO!` (S10/S18), sóc lá khô (S10), mưa lộp bộp (S11–S17), xẻng `xúc` (S12–S13), tru xa reverb (S18), gà sáng (S11/S20).
- BGM duck như Ep02 (`BGM_RMS_PRE_DB=-17.5`, `DUCK=0.35`, `DYN_SEP=8.0`); master `−14 LUFS`, `TP ≤ −1 dBFS`.

## 5. HUD & ĐỘ BỀN (khóa cổng 2)
- Đói `down` <30% đỏ+`!`; Máu crit ≤35% (kẹo −3 **không** xuống crit — chỉ là vết xước hài); Mất não/Ướt crit ≥72% (mưa Ngày 5 kéo Ướt lên ~45–55%, **không crit** để tránh lặp Ep01 ướt).
- Cuốc `40→25%` (S02); Rìu#2 `38→10%` (S04, gãy đầu Ep04); Xẻng `25` lần dùng, đếm tới `21` (S12–S13); Đuốc dự phòng không dùng Ep03 (lửa đá thay thế — đúng luật lửa còn).

## 6. TỰ SOI LỖI (cổng 6 — 5 rủi ro thật, đã bóc sẵn trong bản này)
1. **Toán Đá/Gỗ S02–S05 chưa khớp** (cần 12 Đá cho Lửa Đá + 9 Đá cho 3 Đá Cắt = 21 Đá; đầu vào mới có 1). → Timeline phải đập thêm 1–2 tảng *trong thoại*, hoặc lùi: Ngày 4 chỉ dựng Nồi trên Lửa Nhỏ, Lửa Đá sang sáng Ngày 5. **Chốt khi duyệt kịch bản này.**
2. **Than bằng đốt cây** dễ thành pro-phóng-hỏa. → Đã có khoanh trống + dập cát + Sổ Tay nhắc; không đốt rừng.
3. **Kẹo −3 máu** dễ bị hiểu là bóng cắn (sai luật lửa). → Thoại + icon kẹo tách bạch; bóng đêm đó chỉ rụt XÈO.
4. **Đầm Lầy/Xúc Tu** xuất hiện Ngày 5 dễ thành đánh nhau sớm. → Chỉ thoáng qua, Vối quay đầu (đúng người mới).
5. **Đá Cắt thiếu nguồn trong KB**. → Ghi chú Refine `3 Đá→1` và đối chiếu lại trước khi vẽ Sổ Tay S03.

## 7. LỆNH KIỂM CHỨNG KHI DUYỆT XONG (chưa chạy ở bước này)
```bash
cd kho-phim-25d
python3 -c "import ast; ast.parse(open('07-render/scene_ep03.py',encoding='utf-8').read())"  # sau khi code
python3 07-render/preflight.py --scene scene_ep03 --timeline timeline_ep03 --smoke
# QA frame có overlay (KHÔNG mở PNG bằng Read) → montage + PIL kiểm tra số học
ffmpeg -hide_banner -i 08-am-thanh/master.wav -af ebur128=peak=true -f null - 2>&1 | tail -12
gh workflow run render-v3.yml -f scene=scene_ep03 -f chunks=12 -f theme=storytime
```

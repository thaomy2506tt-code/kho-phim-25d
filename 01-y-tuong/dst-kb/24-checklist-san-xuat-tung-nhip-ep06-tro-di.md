# CHECKLIST SẢN XUẤT TỪNG NHỊP — ÁP DỤNG TỪ TẬP 06 TRỞ ĐI

> Nguồn: toàn bộ lỗi chủ xưởng chỉ ra ở Ep02–Ep05 (2026-12-30) + các luật đã chốt.
> Nguyên tắc xuyên suốt: **mỗi tập đi từng nhịp một, đủ chuỗi hành động rồi mới sang nhịp sau. Không nhảy cảnh, không hiện đồ đột ngột, không chế đồ bằng tay không.**
> Tài liệu liên quan: `23-nhip-ngay-dem...` (nhịp ngày/đêm), `05-bo-canh/base-layout-ep03plus.md` (bản đồ base), `OPENCODE_HANDOFF_EP02_V2.md` (trạng thái Ep02 v2).

---

## A. ĐÁNH SỐ TẬP & ĐỊNH DẠNG (khóa cứng, không đổi nữa)
1. **Ngày N trong game = Tập N** (Ngày 1 = Tập 01, Ngày 2 = Tập 02, …). Mỗi file/timeline/scene mang đúng số ngày của nó.
2. Mỗi tập **dưới 5 phút** (mục tiêu 130–180s) để được nhận diện là Shorts; phim dài 2 ngày phải tách thành 2 tập riêng.
3. Mỗi tập có **hook mở đầu 0–2.5s** riêng (khung đầu phải kéo người xem: đói đỏ / biến cố / cảnh báo).
4. Mỗi tập kết bằng **stinger_eye riêng**: tối dần → giọt mực rơi → con mắt + nụ cười quỷ → *"Theo dõi để xem tập tiếp nhé."*
5. **Từ Tập 04 trở đi**: nối thêm **ảnh bìa dọc 1080×1920 ở đuôi (0.25s ≈ 8 frame im lặng, ngay sau stinger)** để chọn thumbnail trong app YouTube; tổng vẫn < 5 phút; không ảnh hưởng hook đầu và nhịp âm thanh.
6. Render xong **up thẳng video vào chat** cho chủ xưởng kiểm tra (không chỉ đưa link Actions).

## B. NHỊP NGÀY / ĐÊM / MÙA (theo doc 23 + games DEWEY & BroNub)
7. Mỗi ngày đi đủ chuỗi: **Sáng → Trưa → Chiều → Chạng Vạng → Đêm → Bình Minh**, đồng hồ HUD chạy mượt từng ô, mỗi lần đổi pha có cầu nối hình + âm 1.5–3s (grade trời, lửa, mưa/gió/dế, gà sáng).
8. Đêm không bao giờ lướt 3–7s: Đêm Thu ≥18–30s (biến cố 32s+), Đông 35–60s, Xuân 22–40s, Hè 25–45s. Đêm phải có chất kì bí: gió/dế (có nhịp dế dừng im bặt), tiếng động xa, bóng rụt — và khoảng lặng đắt giá.
9. **Bám từng hình/từng đoạn của 2 video DEWEY & BroNub** (`01-dewey...`, `02-bronub...`, `episodes.json`): vườn, cây cối, bãi đất, khung cảnh, hiện tượng (mưa, trăng rằm, chó săn…) — không lược cảnh, không bịa hành động trái nguyên tác.
10. Phần lớn thời lượng là **đi tìm tài nguyên liên tục** chuẩn bị cho sự kiện/mùa sắp tới (Đêm Trăng Rằm còn mấy ngày, Đông/Xuân/Hè thay nhau chỉ có bấy nhiêu ngày) — luôn có việc gom gỗ/đá/đồ ăn/thêm củi trước mỗi đêm.

## C. CHUỖI NHỊP HÀNH ĐỘNG TRONG TỪNG SHOT (lỗi hay gặp nhất — kiểm từng mục)
11. **Đi tới → làm → thành phẩm**, đủ 3 nhịp: tiếp cận (đi bộ tới vật) → hành động chính (cúi/đào/chặt/bện…) → phản lực (giật mình/thở phào/xuất hiện đồ). Cấm đồ tự biến mất/tự mọc giữa cảnh.
12. **Cầm đồ đúng cách**: cuốc/rìu/xẻng phải cầm trong tay và **quạt theo nhịp giáng**; đập đá chặt cây là **2 tay nắm cán**, thân cúi theo lực bổ.
13. **Hái/lượm**: nhân vật phải cúi xuống chạm tay vào vật rồi vật mới vào túi (kèm nhãn +nhặt), không đứng xa mà đồ tự bay.
14. **Ngồi làm đồ thủ công** (vòng hoa, may vá…): nhân vật **ngồi xổm xuống thảm** mới làm, đồ lớn dần từng phần trong tay, xong mới đội/cầm lên.
15. **Trồng cây đúng nguyên tác DST**: đào bụi/cụm dại ngoài đồng bằng xẻng → bưng cả gốc đất đi bộ về → đặt xuống luống đất vườn → lấp đất vỗ phẳng. Cấm dùng ô đất farm sai cơ chế, cấm đặt cây sát bãi lửa.
16. **Vật đã tạo phải ở lại hiện trường** theo mạch truyện: cây cháy thành **trụ than đen trụi lá còn nguyên** rồi mới chặt lấy than (cây không biến mất sau khi cháy); vòng hoa đã đội thì **đội xuyên suốt các shot sau** cho tới khi có lý do bỏ.
17. **Chạy trốn/lo lắng có hướng**: gặp nguy (Xúc Tu, Người Cá) → sững lại → quay đầu **chạy thẳng về nhà** bằng walk-cycle nhanh + bụi tung sau chân; về tới nhà phải có nhịp hụt hơi/chống gối thở trước khi sang việc mới.

## D. CHẾ TẠO — TRẠM, SÁCH & NỒI (luật cứng)
18. **Đồ cần trạm phải chế tại trạm, trạm hiện trong khung hình**: sci1 (Máy Khoa Học) cho Đá Cắt/Nồi/Xẻng/Giáp…; sci2 (Máy Giả Kim) cho đồ nâng cao. Trạm phải được dựng trước trong mạch truyện theo thứ tự: Máy Khoa Học → Lửa Đá+Nồi → Rương → Máy Giả Kim/Tủ Lạnh.
19. **Mọi đồ chế từ Sách/Máy đều có hiệu ứng nhả đồ**: vật trượt ra từ máy/máng kèm **vòng sáng lan tỏa rồi tắt** (`_eject_ring`) — không hiện đồ đột ngột tại chỗ trống.
20. **Sổ Tay ĐẠT CHUẨN TẬP 2** (chốt 2026-12-30, xem ảnh mẫu Tập 02): sách TO đặt bên phải khung hình (`bx≈688, by≈1012, scale 2.24`), Vối đứng bên TRÁI nhìn sang. Trang trái đủ 4 dòng đúng vị trí: `NHIỆM VỤ` (GOTH 42) + gạch đỏ dưới tiêu đề + tên nhiệm vụ (HAND 50) + dòng nguyên liệu (HAND2 25 mờ) + mục tiêu (HAND 44 đỏ ở đáy trang). Trang phải: **hình vật phẩm ở giữa phát sáng** (sprite thật: rìu/cuốc/xẻng/lửa đá/nồi…) + tia lấp lánh + tên vật phẩm (HAND2 30 đỏ) ở đáy trang phải. Chữ phải nằm gọn trong trang với lề rõ — cấm tràn ra ngoài sổ (lỗi lặp lại ở Ep03–05). Helper chuẩn: `_book_mission_standard()` trong `ep03_shots.py`.
21. **Nồi Nấu Ăn** (Ep04+ học dần): hiện bảng nguyên liệu như máy nhưng **chỉ ô đồ + dấu ? — không ghi công thức**. Vối nấu thử lộn xộn → ra món ngẫu nhiên/lạ → thử lại mới ra món đúng ý (Thịt Viên no bụng trước; món tăng máu, tăng não ở các tập sau khi đủ nguyên liệu).
22. **Thứ gì tạo ra cũng có thời gian sử dụng**: công cụ mòn theo `durbar` (rìu/cuốc/xẻng) và gãy phải chế lại; đuốc có giây cháy; **Lửa Trại Đá có thanh nhiên liệu hao dần theo đêm** — hết thì lụn còn than hồng, Vối phải **đi chặt cây/thêm củi** lửa mới cháy tiếp qua đêm. Không có lửa cháy vô hạn.

## E. BASE / KHU NHÀ & CAMERA (bản đồ chuẩn: `05-bo-canh/base-layout-ep03plus.md`)
23. Khu nhà là bối cảnh cố định: Rương `x≈180` | Máy Khoa Học `x≈300` | Lửa Trại Đá `x≈620` | Nồi `x≈810` | Máy Giả Kim/Tủ Lạnh ở ô phải dành sẵn. Vật mới chỉ **thêm vào ô trống, không xê dịch vật cũ**; Nồi luôn đúng một chỗ cạnh lửa (không đặt đè lên lửa, không lúc trái lúc phải).
24. Khu vực tách bạch theo nguyên tác: **vườn riêng** (luống đất, xa lửa), **kho/rương**, **khu máy**, **lối mòn vào rừng/đầm lầy** — không trồng cây sát bãi lửa, không để máy móc chồng nhau.
25. **Mặt đất quanh base đã dọn sạch cỏ** (đất trại phẳng), rừng chỉ ở hậu cảnh xa; không cây cỏ mọc lộn xộn trong trại.
26. **Camera + ĐI THẬT (chốt rõ 2026-12-30):** camera được lia/pan theo nhân vật như game, nhưng **nhân vật bắt buộc tự chạy/đi thật từ base tới vị trí cần đồ, làm việc xong tự đi về base** — cấm lia camera rồi cho nhân vật xuất hiện thẳng tại vị trí (teleport). Mỗi lần đổi khu phải thấy đủ vòng: rời khu cũ → đi qua lối mòn/khu trung gian → tới nơi → làm việc → quay về. Đồ mang theo (gỗ, mật, hạch, đuốc) phải hiện trên tay/lưng trong lúc đi. Cảnh toàn base kéo xa (≈0.88) rồi phóng gần (≈1.03) khi làm việc tại máy.
27. **Độ sáng lửa ban đêm mở rộng** (`holes_r≈540`, warm_r≈580) bao trọn khu nhà/máy móc chính; bóng chỉ thò tay rồi rụt (XÈO!) khi lửa còn — chỉ khi lửa tắt (hết nhiên liệu thật) bóng mới cắn và Máu mới tụt.

- **VẬT CỐ ĐỊNH Ở ĐÚNG KHU CỦA NÓ:** vật đã dựng nằm yên tại vị trí base của nó (Máy x300 / Lửa x620 / Nồi x810…) và **luôn hiện diện trong mọi shot thuộc khu đó** — cấm lúc có lúc mất khi đổi góc/máy trong cùng khu. Ngược lại: khi Vối đi sang khu rừng/đầm thì vật ở lại nhà, **không mang bếp/nồi/máy theo ra rừng**; mỗi khu chỉ vẽ vật của khu đó, camera pan nối giữa các khu.
## F. QUY MÔ & HÌNH ẢNH NGUYÊN TÁC
28. Tảng đá/boulder **to như DST** (gần nửa chiều cao nhân vật), vỡ xong **xác đá khối lớn còn lại**, không vụn thành sỏi biến mất.
29. Quái/vật nguyên tác vẽ đúng hình: Người Cá Merm (đầu cá dài, mắt lồi, mào vây răng cưa, vây mang quạt, gai lưng, tay có màng cầm giáo), Xúc Tu trồi khỏi nước, Gà Tây ranh… — không dùng hình tạm sai nguyên tác.
30. Độ phủ sáng ban ngày/đêm, grade `day→dusk→night` và lỗ sáng `night_light` đúng lớp vẽ (vật nổi trên bóng tối vẽ SAU lớp tối), không con trỏ chuột, không chữ/HUD đè nhân vật.

## G. THỜI TIẾT & TRẠNG THÁI CƠ THỂ
31. Mưa/lạnh phải thấy bằng hình: hạt mưa dày + **vệt ướt sẫm trên áo, nước rỏ từ vạt áo, sóng vũng quanh chân**, nhân vật **run lập cập** — kèm chỉ số HUD Ướt/Mất não tăng thật.
32. Sau khi ướt lạnh phải có đoạn **sưởi ấm bên lửa** (hơi nước bốc từ áo ướt, run giảm dần, Ướt trên HUD hạ) trước khi làm việc tiếp.

## H. ÂM THANH & NHỊP CẮT
33. TTS đo thời lượng thật (offline cache), timeline là nguồn sự thật duy nhất; không khoảng lặng chết >1s trừ khoảng lặng đêm có chủ đích.
34. SFX điểm rơi theo từng hành động (đập keng, xèo khi cháy, cắt máy rì rầm, nhả đồ, ong vo ve, tru xa…); BGM duck theo giọng (~40%); master −14 LUFS, TP ≤ −1 dBFS; giữ riêng cue sheet theo từng tập.

## I. QUY TRÌNH MỘT TẬP TỪ TẬP 06 (từng cổng, không nhảy cổng)
35. **Cổng 1 Ý tưởng**: đối chiếu `episodes.json` + DEWEY/BroNub đúng ngày đó → 2–3 phương án hook/cao trào → chủ xưởng chốt.
36. **Cổng 2 Kịch bản**: viết đủ dòng N/V + bảng continuity (túi đồ, độ bền, nhiên liệu lửa, HUD) → ghi `cho-duyet/`.
37. **Cổng 3 Preview từng đoạn (MỚI, từ Tập 06)**: dựng **mô hình/preview từng shot** (khung cảnh + diễn xuất chính) gửi chủ xưởng xác nhận từng đoạn — **duyệt xong mới được render full**.
38. **Cổng 4 Code**: shotlist chi tiết trong scene (tọa độ base theo mục E, trạm theo mục D), chạy `ast.parse` + preflight smoke.
39. **Cổng 5 Audio**: TTS thật → timeline thật → narration + mix theo nhịp từng shot (mục H).
40. **Cổng 6 Tự soi**: trả lời 5 câu AGENTS (yếu nhất là gì / có pro-play hay sai luật lửa không / chữ-HUD đè nhau không / lỗi kỹ thuật / đã QA overlay + loudness chưa) — phải có bằng chứng thật (số frame, thông số ảnh QA bằng PIL, log ebur128), **không mở PNG bằng tool Read**.
41. **Cổng 7 Render & bàn giao**: commit code + `tts_cache` → push → GitHub Actions `render-v3.yml` (encode thẳng chunk MP4) → tải MP4 **up vào chat** cho chủ xưởng kiểm tra → chỉ lưu `09-kho-phim/` sau khi duyệt. Giữ `kho-phim-25d` biệt lập với mọi thư mục khác.

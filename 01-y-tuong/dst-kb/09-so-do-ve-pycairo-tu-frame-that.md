# BẢN VẼ KỸ THUẬT `pycairo` — TRÍCH TỪ 75 FRAME YOUTUBE THẬT (`DEWEY` & `BroNub`)

> **Mục đích:** Giúp OpenCode vẽ **chuẩn dáng, chuẩn tỉ lệ, chuẩn đặc điểm nhận diện** cho MỌI đạo cụ, công trình, sinh vật, boss và quần xã trong `props_*.py` / `scene_*.py` **MÀ KHÔNG CẦN MỞ ẢNH PNG** (tránh lỗi `Provider returned error` trên OpenRouter).
> **Khóa màu hợp lệ trong `07-render/inkcore.py` `PAL`:**
> `paper`, `paper_lt`, `paper_dk`, `paper_sh`, `ink`, `ink_soft`, `ink_fade`, `ink_mist`, `umber`, `umber_dk`, `umber_lt`, `cream`, `skin`, `skin_sh`, `fire`, `fire_lt`, `fire_dk`, `red`, `red_dk`, `sage`, `sage_dk`, `dusk`, `dusk_dk`, `night`, `white`.
> *(Khi cần sắc xanh nước/băng/vàng, dùng `mix(...)` từ khóa `PAL` hoặc tuple RGB `(r,g,b)` trực tiếp — KHÔNG gọi khóa không tồn tại như `PAL["wood"]` hay `PAL["gold"]`!)*

---

## 1. Công cụ cầm tay & Vũ khí *(neo qua `RIG.draw(...)["hand_near"]`)*

| Đạo cụ | Hình dáng quan sát từ frame thật | Cách dựng `pycairo` + màu `PAL` |
|---|---|---|
| **Rìu Đá** (`Axe`) | Cán gỗ thẳng mảnh hơi vát gốc; lưỡi đá xám hình thang vát cong ở đầu cán, buộc chéo bằng sợi dây sẫm. | Cán: `umber`/`umber_dk` + gạch dọc; Lưỡi: `paper_sh`→`ink_mist` vát chéo 1 mép sáng `paper_lt`; Dây buộc: 2 nét chéo `ink`. |
| **Cuốc Chim** (`Pickaxe`) | Cán gỗ thẳng giống rìu; đầu ngang cong hình trăng khuyết nhọn 2 đầu màu đá xám/đen. | Cán `umber`; Đầu cong `ink_mist`/`ink_fade` tô highlight `cream` ở sống lưng. |
| **Bó Đuốc** (`Torch`) | Thân gỗ ngắn thô; đầu quấn búi cỏ khô vàng cam loe tròn, ngọn lửa `fire`/`fire_lt` liếm lên trên. | Neo ngọn lửa tại `anchors["torch_tip"]`; luôn vẽ `draw_flame` + `night_light` SAU `end_zoom`. |
| **Đèn Lồng Mực** (`Lantern`) | Thân chữ nhật/lồng kính đứng có quai cầm cong trên đầu; bầu thủy tinh giữa phát sáng xanh-trắng lạnh hoặc vàng ấm. | Khung: `ink_soft` + `umber_dk`; Bầu sáng: `glow` màu `cream`/`fire_lt` — **đặt được xuống đất** để Vối rảnh tay! |
| **Chày Thịt** (`Ham Bat`) | Đùi thịt hồng đỏ bầu to như quả chùy, đầu cán thò 1 khúc xương trắng tròn có 2 mấu. | Xương cán: `cream`; Thịt: `mix("red","skin",0.35)` viền `red_dk` + gạch bóng nghiêng. Khi sắp thối: pha `sage_dk`. |
| **Gậy Răng Hải Mã** (`Walking Cane`) | Gậy thẳng thanh mảnh ngả nâu-xám, tay cầm cong hình đầu gậy/móc ngà màu trắng kem. | Thân `umber_dk`; Móc ngà `cream` viền `ink` mảnh. |
| **Sáo Ngủ** (`Pan Flute`) | `5–6` ống tre xanh-vàng xếp bậc thang từ dài sang ngắn, quấn ngang 2 vòng dây nâu. | `sage` pha `umber_lt` + vạch dây `umber_dk`; khi thổi vẽ nốt/vòng sóng âm mảnh `paper_lt`. |
| **Búa / Xẻng / Chỉa** | Búa: đầu gỗ/đá trụ ngang nặng. Xẻng: lưỡi tam giác cong xúc đất. Chỉa: 3 mũi sắt song song uốn cong. | Cán `umber`; đầu `ink_mist` / `paper_sh` (chỉ có 2–3 đường gạch bóng). |

---

## 2. Công trình Căn cứ *(quan sát từ `D05`, `D11`, `D13`, `D16`, `D18`, `B07`, `B11`, `B14`)*

| Công trình | Chi tiết thị giác thật | Cách dựng `pycairo` + màu `PAL` |
|---|---|---|
| **Lửa Trại Đá** (`Fire Pit`) | Vòng **6–8 viên đá xám tròn góc cạnh** xếp khít thành elip dẹt quanh đống củi bắt chéo và ngọn lửa rực giữa. | Elip đáy bóng `ink` alpha 0.25 → vòng đá `paper_sh`/`ink_mist` (viền dày + hatch nửa dưới) → củi `umber_dk` → lửa `fire_dk`/`fire`/`fire_lt` (SAU `night_light`). |
| **Lò Lửa Lạnh** (`Endothermic Fire Pit`, `B14`) | Giống Lửa Trại Đá nhưng đế đá có tinh thể xanh xám lạnh; **ngọn lửa xanh băng trắng** tỏa sương mát. | Lửa dùng `mix("white","dusk",0.15)` lõi + `(0.45,0.82,0.95)` viền + `glow` xanh lạnh. |
| **Lò Sưởi Vĩnh Cửu** (`Scaled Furnace`, `B11`/`D18`) | Đế tròn đá xám xếp thành **vòm lò nung thấp có cửa mở mặt trước**, bên trong **bừng sáng cam vàng liên tục** không cần thêm củi. | Thân vòm `ink_soft` + gạch đá `paper_sh`; cửa lò `fire`/`fire_lt` rực sáng + khói mờ nhẹ. |
| **Máy Khoa Học** (`Science Machine`) | Tháp gỗ-sắt cao: chân đế 4 thanh xiên gỗ + thân trụ + **bánh răng tròn quay rì rầm** ở hông + **quả cầu thủy tinh / thanh ang-ten** chóp trên. | Trụ `umber`/`umber_dk`, bánh răng xoay theo `t` (`ink_mist`/`paper_sh`), quả cầu `cream` + `glow` nhẹ. |
| **Máy Giả Kim** (`Alchemy Engine`, `D16`) | Rộng và đồ sộ hơn Máy Khoa Học: **mái vòm đồng-gỗ phồng to**, hai **ống dẫn piston/ống khói** 2 bên, đồng hồ/lõi tròn sáng mặt trước. | Mái vòm `umber_lt`/`umber_dk`, ống dẫn `paper_sh` viền dày `ink`, chóp ang-ten mảnh + bánh răng xoay. |
| **Máy Ảo Thuật / Tam Giác** (`D18`) | Bậc 1: bàn/mũ chóp cao màu `night`/`ink_soft` có **thỏ thò tai** hoặc biểu tượng bài. Bậc 2: khung **kim tự tháp/tam giác tối** + **ngọc tím lơ lửng** giữa. | Ngọc tím `mix("dusk","red",0.4)` nhấp nhô `sin(t*3)`. |
| **Nồi Nấu Ăn** (`Crock Pot`, `D05`/`D13`) | **Thân nồi bầu tròn to màu xám-hồng sẫm** (bản gốm kem `cream` hoặc gang `ink_soft`), **nắp tròn có núm đỉnh**, **3–4 chân sắt cong** đỡ trên **đế gạch/than đỏ**. | Vẽ `3` chân cong `ink` → đế than `fire_dk` (nhấp nháy khi đang nấu!) → thân bầu `ink_soft` hoặc `mix("red","paper_sh",0.5)` → nắp bầu + núm tròn + làn khói trắng `paper_lt`. |
| **Tủ Lạnh** (`Ice Box`, `D16`/`B14`) | Hộp chữ nhật đứng hơi phình kiểu cổ điển màu **xanh xám lạnh**, **viền khung & tay nắm kim loại**, cửa có bóng sương lạnh nhẹ. | `mix("sage","dusk",0.35)` + khung `ink_soft` + tay nắm `cream` + sọc gạch chéo bên hông. |
| **Tủ Muối** (`Salt Box`) | Hộp vuông thấp màu trắng-kem ánh đá muối, có viền gỗ & nắp đậy trên đỉnh. | `cream`/`paper_lt` + viền `umber_dk` + ánh tinh thể trắng. |
| **Giá Phơi Thịt** (`Drying Rack`, `D13`/`D16`) | Khung **chữ A bằng 3 thanh gỗ chéo mảnh cao ngang 1.2× Vối**, trên đỉnh có móc treo **miếng thịt đỏ sẫm lủng lẳng** đung đưa theo gió. | Thanh gỗ `umber_dk` mảnh, thịt lắc nhẹ `sin(t*2)*0.08` màu `red_dk` (thịt quái: `dusk_dk`). |
| **Lồng Chim** (`Birdcage`, `D09`/`D13`/`B14`) | **Lồng nan vòm cao** đặt trên **chân cột đứng nhỏ**, bên trong có **chim đỏ hoặc đen** đứng trên thanh ngang! | Nan sắt `ink_soft` uốn cong + thanh ngang `umber` + chấm chim `red`/`ink` chớp mắt. |
| **Lều Vải** (`Tent`, `D13`/`D16`) | **Chóp tam giác cao kiểu teepee** màu xám-kem vẽ nếp vải chùng, 2–3 đầu gậy tre bắt chéo trên đỉnh, **cửa vén tam giác tối**. | Thân `paper_dk`/`sage`, gậy đỉnh `umber_dk`, cửa `night` + hatch dọc theo nếp vải. |
| **Cột Thu Lôi** (`Lightning Rod`) | Cột kim loại mảnh cắm thẳng đứng cao `~1.8× Vối`, đỉnh có **chấu chạc/quả cầu thu sét**. | Cột `ink_mist`, đỉnh tích điện lóe `white` + `(0.65,0.88,1.0)` khi có bão! |
| **Máy Ném Tuyết** (`Ice Flingomatic`, `D18`) | Trụ cơ khí xanh-xám có **phễu tròn hướng lên** + **vòng tròn phạm vi nét đứt vàng** vẽ dưới đất (`arc` dashed `fire_lt`!). | Thân `mix("paper_sh","dusk",0.35)`, phễu trên quay qua lại, vòng nét đứt lớn quanh căn cứ. |
| **Nhà Lợn** (`Pig House`, `X6`) | **Nhà gỗ hẹp CAO vút ghép ván dọc**, mái dốc nhọn hình chữ A ngược, **cửa chữ nhật tối giữa**, ống khói đá mảnh bên hông. | Ván `umber`/`umber_dk` kẻ sọc dọc + mái `paper_sh`/`ink_fade` + cửa `night`. |
| **Ô Đất Trồng Rau** (`Farm Plot`, `D11`) | Hình **vuông/chữ nhật phẳng phối cảnh xiên** màu đất nâu sẫm có **9 hốc tròn nhỏ** (nổi bật rau khổng lồ vàng kem phình to `D11`!). | Đất `umber_dk` viền `ink`, khoai khổng lồ `paper_lt`/`fire_lt` chấm lốm đốm. |
| **Tường Cỏ / Tường Đá** (`B15`/`c45`) | Tường Đá: hàng **khối đá xám vuông xếp khít** thấp ngang hông Vối, mặt trên sáng hơn mặt trước. Tường Cỏ: bó rơm vàng xộc xệch dễ rách. | Khối `paper_sh` (trên `paper_lt`, trước `ink_mist` + đường nối). |

---

## 3. Quần xã, Thuyền & Đạo cụ thiên nhiên *(từ `D01`, `D04`, `D06`, `B04`, `B12`, `B13`, `B14`, `B17`, `X6`)*

| Yếu tố | Hình dáng quan sát thật | Cách dựng `pycairo` |
|---|---|---|
| **Cây Thông** (`Evergreen`, `X3`/`D09`) | **4–5 tầng tán kim tự tháp** xếp chồng nhấp nhô răng cưa từ to (dưới) lên nhọn (đỉnh), thân gỗ thẳng tối lộ đáy; mùa Đông phủ vệt trắng tuyết từng tầng! | Tán `sage_dk`→`ink_soft` (những tầng có độ rộng `hw > 0` giảm dần lên đỉnh!), rắc `paper_lt` khi tuyết. |
| **Hồ Ếch** (`Frog Pond`) | **Elip phẳng nằm ngang trên mặt đất** (KHÔNG dựng thành máng/chậu nâu có gai!), viền đất/cỏ rủ nhẹ, mặt nước xanh xám gợn vòng sóng. | Đáy đất phẳng + mặt nước `mix("sage","dusk",0.45)` + viền cỏ xanh mảnh + gợn sóng đồng tâm. |
| **Tổ Ong** (`Beehive`, `D04`) | **Ụ tròn dẹt màu vàng rơm** có họa tiết tổ ong lục giác nhỏ, **lỗ tối hình bầu dục ở chân phải**. | `mix("fire_lt","paper_dk",0.5)` + lưới vân nhỏ + lỗ `ink`. |
| **Sân Đá Tím / Clockwork** (`D06`) | **Ô nền vuông bàn cờ tím sẫm**, cạnh đó là **trụ đá cẩm thạch nứt gãy** (`paper_lt`/`dusk`). | Rất hợp tạo tương phản màu khi gặp Tê Giác Máy! |
| **Bàn Tay Sân Khấu** (`Stagehand`, `D01`/`D05`) | Bàn tròn thấp phủ **khăn đỏ thẫm viền lượn sóng**, đặt **lọ hoa trắng nhỏ** ở giữa, bóng chân gầy phía dưới. | `red_dk` + lọ `cream` + hoa `white`. |
| **Quả Phát Sáng** (`Light Bulb`, `B04`) | Cuống cây rủ cong giữa đá xám xoáy, **đầu tròn phát sáng trắng-xanh mềm mại**. | Thân `ink_fade`, đầu `white` + `glow` xanh nhạt dịu mắt. |
| **Thuyền Buồm** (`Sailboat`, `B12`) | **Thùng gỗ TRÒN phẳng** ghép ván ngang viền vành dày màu nâu gỗ, giữa dựng **cột buồm thẳng** treo **cánh buồm cong màu kem tam giác/vuông**, neo sắt nhỏ cạnh mép. | Đáy nước xanh rêu `mix("sage","dusk",0.35)` + sóng trắng `cream` cong → thuyền elip `umber`/`umber_lt` → cột `umber_dk` → buồm `cream` phồng cong! |
| **Mỏ Muối Biển** (`Salt Formations`, `B13`) | **Cột tinh thể màu vàng kem đứng thẳng nhô khỏi mặt biển** hơi giống dáng người đá gầy. | `cream`/`paper_lt` pha chút `fire_lt` nhẹ + phản bóng dưới nước. |
| **Bão Cát & Ốc Đảo** (`B14`) | **Vệt sóng cát chéo uốn lượn dày đặc** phủ toàn khung màu vàng đất ấm, che mờ hậu cảnh. | Các dải Bezier chéo màu `mix("paper_dk","umber_lt",0.5)` di chuyển ngang theo `t`! |
| **Đảo Bà Cua** (`B17`) | Bờ cát cong + vách đá xanh + **căn nhà gỗ đổ nát**, cây nhánh sần sùi, **bè có đèn pha rọi hình nón sáng**. | Nón sáng đèn pha: tam giác alpha `cream`! |

---

## 4. Sinh vật & Boss Lớn *(quan sát trực tiếp từ `B03`, `B05`, `B10`, `B15`, `D09`, `D15`, `D17`, `X1–X5`, `X8–X9`)*

| Sinh vật / Boss | Đặc điểm nhận diện bắt buộc (không được vẽ mơ hồ!) | Cách dựng `pycairo` + `inkcore.PAL` |
|---|---|---|
| **Bò Lông Rậm** (`Beefalo`, `B03`) | Thân **to lùn phủ lông nâu xù**, lưng gù tròn, **mái tóc dài che kín mắt**, **2 sừng cong hai bên** *(mùa động dục: **mông đỏ chót!**)*. | Lông `umber_dk`/`ink_soft` + hatch rối; sừng `paper_sh`; đít đỏ `red` nhấp nháy! |
| **Hòm Sống Chester** (`B03`/`B05`) | **Khối tròn lùn lông nâu cam**, 2 sừng cụt trên đầu, 4 chân mẩu, **mở nắp thấy miệng hồng đỏ 9 ô**! | `mix("fire_dk","umber",0.45)` + sừng `cream` + viền `ink` đậm. |
| **Chim Chân Dài** (`Tallbird`, `B05`) | **Hai chân que đen dài ngoằng bất thường**, thân tròn đen bé xíu trên đỉnh, **1 con mắt trắng to chiếm nửa mặt**! | Chân `ink` nét thẳng gập khớp + thân bầu `night` + mắt tròn `white` nhìn chằm chằm. |
| **Chim Cánh Cụt** (`Pengull`, `D09`) | Thân bầu trắng-đen đứng thẳng lạch bạch, mỏ nhọn bé. | `night` lưng + `white` bụng + mỏ `fire_dk`. |
| **Hải Mã Thợ Săn** (`MacTusk`, `D15`) | Thân tròn xanh-xám mập mạp, **đội mũ len caro đỉnh chóp**, 2 ngà trắng thò xuống, cầm ống thổi tiêu. | Thân `mix("dusk","paper_sh",0.5)`, ngà `cream`, mũ sọc `red_dk`/`umber_dk`. |
| **Thần Rừng Mực** (`Treeguard`, `X3`) | Cây thông lớn bước đi bằng **rễ to bè**, **khe mắt sẫm khắc trên thân vỏ**, 2 cánh tay cành cây sần sùi. | Vỏ `umber_dk`/`ink_soft` + mắt khe tối hoặc loé `fire_dk` nhẹ. |
| **Hươu Độc Nhãn** (`Deerclops`, `c2` & `X8`) | **Cao gầy lênh khênh gấp `3×` Vối**, lông trắng xám xù, **1 mắt tròn phát sáng trắng/đỏ**, **cặp sừng hươu lớn nhánh cong**, tay dài vuốt đen. | Lông `paper_lt`/`ink_mist` + mắt `white` (viền `red` khi nổi giận) + vuốt `ink` vươn chéo. |
| **Ngỗng Sừng & Lốc Con** (`Moose/Goose`, `X9`) | Con mẹ lông xám-trắng cổ dài + **sừng nhỏ**; **đàn con tròn béo xám nhạt** có 2 mấu sừng bé, khi điên **xoay tròn tạo vòi rồng xám**! | Thân `paper_dk`/`sage`, vòng xoáy Bezier xoay liên tục quanh con con! |
| **Chuồn Chuồn Dung Nham** (`Dragonfly`, `X4`) | Thân **bò sát bọc giáp xanh rêu-xám đậm**, **mắt kép đen khổng lồ**, **cặp cánh trong mờ gân mảnh**, bốc lửa cam rực ở phase 3! | Thân `sage_dk`/`ink_soft`, cánh alpha `cream` rung tần số cao, viền lửa `fire`/`fire_lt` khi hóa rồ. |
| **Ròi Lửa Báo Thủ** (`Lavae`, `B11`) | Con sâu/ấu trùng **tròn mũm mĩm màu đỏ-cam phát sáng**, mắt ngây thơ, chạy tới đâu **để lại khói & tia lửa**! | `fire_dk`/`fire`/`fire_lt` + `glow` ấm nhỏ + đốm khói đen sau lưng. |
| **Cự Nhãn Mực** (`Eye of Terror`, `D17`/`X5`) | **Con ngươi trắng ngà khổng lồ trôi lơ lửng** có gân đỏ + **cột sáng trắng xanh bắn dọc trời**; **Phase 2 xé đôi thành cái miệng đỏ đầy răng nanh trắng!** | Quả cầu `cream` + gân `red` + răng `white` sắc nhọn *(cực đồng điệu với `stinger_eye` Xứ Mực!)*. |
| **Gấu Lửng** (`Bearger`, `X1`) | Thân **gấu lưng gù lông vàng kem xù đồ sộ**, **hai cánh tay dài giơ cao có vuốt đen cong**, mặt có sọc nâu đậm quanh mắt. | Lông `paper_dk`/`cream`, sọc mặt `umber_dk`/`ink`, vuốt `ink`. |
| **Kiến Sư Tử** (`Antlion`, `B15`) | **Đầu côn trùng/sư tử cát khổng lồ màu vàng đất** nhô giữa hố nứt, **bao quanh bởi nhiều lớp Lâu Đài / Tường Cát có cửa vòm**! | `paper_dk`/`umber_lt`, các tháp cát lặp vòng elip phía trước & sau tạo chiều sâu 2.5D! |
| **Quái Vác Túi** (`Klaus`, `B10`) | Quái **lông đỏ-nâu có sừng & xiềng xích nặng**, vai vác **chiếc túi vải trắng khâu đường chỉ**, kèm 2 hươu phép băng/lửa. | Thân `red_dk`/`umber_dk`, túi `cream` có đường chỉ đen `ink`, xích thép `ink_mist`. |
| **Ong Chúa** (`Bee Queen`, `X2`) | **Ổ mật vàng khổng lồ nhiều tầng rãnh xoắn** rỉ vũng mật cam dưới chân; Ong Chúa **mập béo đội vương miện vàng**, cánh rung mạnh! | Ổ mật `mix("fire_lt","umber_lt",0.5)` vạch tầng; vương miện `fire_lt`. |

---

## 5. Lưu ý vàng khi code `pycairo` trong xưởng `kho-phim-25d`
1. Luôn kiểm tra lớp vẽ **trước / sau `night_light(ctx, ...)`**: lửa, quầng sáng Đá Nhiệt, tia mắt Cự Nhãn, đèn lồng trên đất, Bóng Mực đang cắn → vẽ **SAU `night_light`**.
2. Dùng `night_light(..., amount=0.0, dark=..., warm=...)` cho quầng sáng tròn sạch (tránh `amount` nhỏ gây khe sáng dọc giữa đỉnh đầu).
3. Mọi công cụ cầm tay neo qua `anchors = RIG.draw(...)["hand_near"]`, đầu đuốc neo tại `anchors["torch_tip"]`.
4. Sau mỗi lần sửa `props_*.py` / `scene_*.py`, **luôn chạy `ast.parse` + kiểm tra toàn bộ lời gọi `PR.*`/`PV3.*`/`HUD.*`** trước khi đẩy GitHub Actions.

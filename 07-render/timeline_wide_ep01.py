# -*- coding: utf-8 -*-
"""timeline_wide_ep01.py — SINH TỰ ĐỘNG bởi build_timeline_wide.py. KHÔNG sửa tay.
Nguồn: 02-kich-ban/cho-duyet/tap-01-ngay1-5-ban-ngang.md + TTS đo thật (ffprobe).
Nhịp liền mạch: nghỉ câu 0.22s, đuôi shot 0.4s, chuyển shot 0.22s.
"""
TOTAL = 414.751
FPS = 30
NFRAMES = int(round(TOTAL * FPS))
SHOT_NAMES = ['w01_td_gather', 'w01_side_craft', 'w02_td_chop', 'w02_side_axe', 'w03_side_science', 'w04_td_pig', 'w04_side_firepit', 'w05_side_crock']
SHOT_DAYS = [1, 1, 2, 2, 3, 4, 4, 5]
BOUNDS = [0.0, 51.608, 94.694, 139.062, 179.219, 256.439, 291.017, 356.659, 414.751]
LINES = [
    (0.000, 10.584, 'Chuyện bắt đầu vào một buổi chiều yên tĩnh đến đáng sợ: Vối vô tình làm đổ hộp mực — và thứ mực đen ngòm ấy lập tức trườn dậy như có linh hồn, quấn chặt lấy cổ chân cậu rồi kéo thẳng xuống dòng xoáy sâu hun hút.'),
    (10.804, 22.684, 'Cậu bị nuốt chửng trong bóng tối, rồi rơi cái bụp xuống thảm cỏ dài giữa chốn hoang vu. Bên chân, quyển sách cũ tự mở ra: trước khi trời tối, gom đủ hai Cỏ Khô, hai Cành Khô và một Đá Lửa.'),
    (22.904, 28.016, 'Ơ... đây là đâu vậy? Sao người mình ướt sũng, lạnh cóng hết cả người...?!'),
    (28.236, 41.364, 'Đáp lại chỉ có tiếng gió rít qua cỏ và cảm giác như có thứ gì đó trong bóng tối đang lặng lẽ nhìn cậu. Vối rùng mình, vội lao đi nhặt Cỏ Khô ven đường — một bụi, hai bụi — tay run run mà vẫn không dám dừng lại.'),
    (41.584, 51.208, 'Cành Khô gãy răng rắc sau tán cây, viên Đá Lửa nằm im lìm trong mỏm đá xám, quẹt một cái tia lửa bật ra chói mắt — đủ bộ rồi, và mặt trời đã bắt đầu nghiêng xuống đỉnh rừng.'),
    (51.828, 61.668, 'Sổ Tay lật trang: cỏ và cành buộc thành đuốc, đá lửa quẹt xuống là lửa bùng lên — ánh sáng cam rực rỡ xé toạc màn chiều đang tối dần, ấm áp đến mức Vối suýt bật khóc.'),
    (61.888, 66.568, 'Cháy rồi! Tạ ơn trời, lần này lửa sẽ không tắt... tuyệt đối không!'),
    (66.788, 81.326, 'Nhưng niềm vui ngắn ngủi như một hơi thở: chạng vạng ở Xứ Mực chỉ kéo dài đúng ba nhịp, nhịp thứ ba vừa dứt mặt trời tắt ngấm, bóng tối ập xuống đặc như mực đổ, và từ trong bóng tối, những bàn tay đen dài ngoằng bắt đầu thò vào rìa vòng sáng.'),
    (81.546, 91.314, 'Chúng thò tay vào, xèo một tiếng rồi giật bắn ra, khói bốc khét lẹt — lửa còn, chúng không dám tới gần; lửa tắt một giây thôi, cả bầy sẽ lao vào xé nát cậu.'),
    (91.534, 94.294, 'Đừng tắt... làm ơn... đừng tắt mà...!'),
    (94.914, 108.372, 'Trời hửng sáng, đêm đầu tiên qua đi như một cơn ác mộng dài, nhưng bụng Vối đã đói tới mức báo đỏ réo rắt — Sổ Tay lật trang mới: muốn chặt gỗ phải có Rìu Đá, muốn chở đồ phải có Ba Lô, muốn có thịt phải học đặt bẫy.'),
    (108.592, 121.138, 'Lần này cậu đi như chạy trốn: nhặt Cành Khô làm cán, moi Đá Lửa ở mỏm đá, rồi đứng trước cây thông to nhất bãi bổ xuống từng nhát — bổ, lại bổ, cho tới khi cây đổ ầm và gỗ nằm la liệt dưới chân.'),
    (121.358, 132.466, 'Đang mừng rỡ thì mặt hồ ếch nổi sóng — một con Ếch trồi lên, đôi mắt trắng dã nhìn chằm chằm, nhảy vọt tới quắp mất quả mọng cậu vừa nhặt rồi biến mất vào bụi cỏ, nhanh như một bóng ma lướt qua.'),
    (132.686, 138.662, 'Ếch... ếch mà cũng biết cướp đồ ăn của người ta à?! Ở cái xứ này đến ếch cũng đáng sợ vậy sao?!'),
    (139.282, 149.842, 'Vối nuốt nước bọt quay về bãi gỗ, Sổ Tay lại mở trang Rìu Đá: cành khô, đá lửa, cỏ buộc dây — cộp một tiếng, lưỡi đá gắn vào cán, trông thô kệch mà chắc tay lạ thường.'),
    (150.062, 161.174, 'Cậu bổ thử nhát đầu, gỗ văng tung tóe — nhưng chỉ vài nhát sau, cán rìu nứt toác, lưỡi đá long ra suýt đập vào mặt: ở Xứ Mực, đồ nghề gì cũng có tuổi thọ, dùng lâu là gãy.'),
    (161.394, 173.655, 'Tim cậu đập thình thịch, ngồi xuống buộc lại dây cỏ mới, tra lại lưỡi đá bằng đôi tay run rẩy — rìu thứ hai thành hình ngay trong gang tấc, và lần này cậu may thêm Ba Lô cỏ đeo lên lưng cho chắc, tám ô đồ chất đầy như một cái kho mini.'),
    (173.875, 178.819, 'Có rìu, có ba lô rồi... nhưng sao cứ thấy như có ai đang đi theo sau lưng mình vậy nè...?'),
    (179.439, 189.591, 'Sáng ngày ba, Vối lần mò ra bãi đá vân vàng, quật cuốc chim xuống mười mấy nhát, mồ hôi hòa với bụi đá xám bay mù, mới moi đủ đá và vàng — bụng thì réo lên từng hồi như trống trận.'),
    (189.811, 199.675, 'Cậu xếp đá thành bệ, dựng khung gỗ, gắn bánh răng vàng vào giữa — cạch một tiếng cuối cùng, Máy Khoa Học đầu tiên đứng sừng sững giữa bãi cỏ, ù ù kêu như vừa sống dậy.'),
    (199.895, 213.521, 'Máy vừa dựng xong, Sổ Tay đã tự lật tiếp hai trang bằng mực đen ngòm: Lửa Trại Đá cháy cố định không tắt giữa đêm, và Nồi Nấu Ăn biến thịt sống thành bữa chín tử tế — nhưng cả hai đều đòi một thứ: than củi lấy từ cây cháy.'),
    (213.741, 218.157, 'Có máy rồi! Có máy rồi thì... thì mình sống được rồi đúng không?!'),
    (256.659, 269.877, 'Sáng ngày bốn, Vối lần theo đường mòn sâu vào rừng, sương lạnh quấn lấy cổ chân, và qua lớp tán cây tối om, Làng Heo lặng lẽ hiện ra: những căn nhà gỗ cao vút, khói bếp bay thẳng đứng trong không khí nặng trịch đến nghẹt thở.'),
    (270.097, 280.441, 'Cả ngôi làng im phăng phắc đến quái dị — không tiếng heo kêu, không một bóng người, chỉ có cửa sổ tối đen như những con mắt dõi theo. Vối nín thở đứng xa nhìn trộm.'),
    (280.661, 290.617, 'Trên đường quay về, cậu nhặt được than đen từ một cây khô bị sét đánh cháy từ hôm nào, than lạnh ngắt trong tay mà như cầm cả một cơ hội sống sót — chìa khóa mở hai công thức ở trang sau là đây.'),
    (291.237, 302.249, 'Chiều xuống, Vối xếp từng hòn đá quanh đống củi, châm Lửa Trại Đá cháy phừng phừng giữa bãi cỏ — lần đầu tiên trong đời cậu có một ngọn lửa đứng yên không cần ôm khư khư, ánh sáng tỏa ra ấm như một vòng tay.'),
    (302.469, 313.361, 'Đêm nay bóng tối dày đặc như mực, bầy bóng đen chỉ dám đứng ngoài rìa sáng, thò tay vào lại rụt ra xèo xèo, còn Vối ngồi giữa vòng lửa lần đầu tiên được thở ra một hơi dài sau bốn ngày nín thở sinh tồn.'),
    (313.581, 324.069, 'Nhưng cơn đói vẫn cồn cào từng cơn, ăn sống nuốt chửng mãi không đủ sức cầm cự — trang cuối cùng của Sổ Tay mở ra: ngày mai, dựng Nồi Nấu Ăn, nấu một nồi cho tử tế như người thật sự.'),
    (356.879, 367.435, 'Sáng ngày năm, bên cạnh Lửa Trại Đá và chiếc Máy Khoa Học ù ù kêu, Vối xếp than làm bếp, đặt nồi gang lên trên — chiếc Nồi Nấu Ăn đầu tiên trong đời chính thức thành hình trên cái bãi cỏ trống trải này.'),
    (367.655, 377.063, 'Cậu bỏ một miếng thịt thừa và ba quả mọng vào nồi, đậy nắp lại, ngồi chờ trong im lặng đến căng thẳng — lần đầu tiên cậu nấu một bữa ăn thay vì nhai sống nuốt chửng giữa rừng hoang.'),
    (377.283, 388.995, 'Nắp nồi hé mở — bát Thịt Viên nóng hổi bốc khói nghi ngút! Ăn một miếng là bụng đói dịu xuống, máu hồi lên, đầu óc tỉnh hẳn: cảm giác sống sót thật sự đầu tiên sau năm ngày sinh tồn.'),
    (389.215, 394.543, 'Ngon quá... ngon muốn khóc luôn vậy á! Từ mai khỏi phải ăn sống nữa rồi!'),
    (394.763, 406.211, 'Nhưng Sổ Tay không cho mừng lâu: mực chuyển đỏ như máu — thịt để lâu sẽ thối rữa. Hoàng hôn vừa buông, từ sâu trong rừng đã vang lên tiếng hú dài lạnh buốt: đàn chó săn đang gọi bầy...'),
    (406.431, 414.351, 'Đêm mai, cả đàn sẽ ập tới thẳng nơi này, nhanh hơn cả cái chết — theo dõi để xem Vối làm cách nào sống sót qua đàn chó đầu đời nhé!'),
]

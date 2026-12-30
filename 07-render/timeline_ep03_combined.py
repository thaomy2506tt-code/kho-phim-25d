# -*- coding: utf-8 -*-
"""timeline_ep03.py — nguồn sự thật thời gian Tập 02 v2 Phương án A (21 shot, 332.31s)."""
TOTAL = 332.31
FPS = 30
NFRAMES = 9969
SHOT_NAMES = ['day4_base_morning', 'book_mission_pot', 'smash_two_boulders', 'cut_stone_merge', 'burn_charcoal', 'fire_pit_build', 'crock_pot_build', 'first_stew_eat', 'honey_taffy_trap', 'night4_mystery', 'dawn_rain_book', 'rain_shovel_craft', 'transplant_garden', 'flower_garland', 'swamp_glimpse', 'gobbler_garden', 'dusk_prep_rainpot', 'night5_howl', 'book_warn_fullmoon', 'base_dawn_home', 'stinger_eye_ep03']
SHOT_DAYS = [4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5]
SHOT_PHASES = ['day', 'day', 'day', 'day', 'day', 'day', 'dusk', 'dusk', 'night', 'night', 'day', 'day', 'day', 'day', 'day', 'dusk', 'dusk', 'night', 'night', 'day', 'night']
BOUNDS = [0.0, 10.58, 22.72, 39.84, 51.84, 70.84, 85.84, 101.84, 115.84, 136.5, 168.5, 180.89, 195.89, 211.89, 224.89, 241.89, 254.89, 267.89, 299.89, 313.89, 328.91, 332.31]
LINES = [
    (0.30, 6.39, 'Sáng ngày thứ tư, trại nhỏ của Vối đã có máy khoa học và ba lô cỏ. Nhưng bụng cậu vẫn trống không.'),
    (6.57, 10.20, 'Có máy rồi mà vẫn đói... quyển sách hôm qua dặn dựng nồi nấu ăn cơ mà!'),
    (10.74, 19.85, 'Quyển sách lật trang mới: ngày mai phải dựng nồi nấu ăn, trước khi đói khổ kéo đến. Nhiệm vụ hôm nay: thu sáu than, dựng lửa trại đá, rồi dựng nồi.'),
    (20.03, 22.34, 'Than với đá gì nhiều thế... ừm, làm thôi!'),
    (22.88, 30.15, 'Vối vác cuốc chim đi đập hai tảng đá lớn cạnh trại. Keng! Keng! Đá xám văng ra đầy mặt đất.'),
    (30.33, 34.20, 'Đập đá à? Cứng thế này, đập một hồi là gãy cuốc mất thôi!'),
    (34.38, 39.41, 'Hai tảng đá vỡ tan, cậu gom được hẳn hai mươi mốt viên đá thường — đủ làm lửa đá và ghép đá cắt.'),
    (40.00, 46.03, 'Theo sách chỉ, ba viên đá thường ghép lại thành một viên đá cắt sắc cạnh. Cậu ghép liền ba viên như thế.'),
    (46.21, 49.74, 'Ghép đá mà cũng ra đá xịn hơn được à? Hay thật đấy!'),
    (52.00, 59.45, 'Than chỉ có cách đốt cây thành đốm đen. Vối đốt hai cây trong khoanh đất trống, lửa suýt bén sang bụi cỏ khô — cậu vội vốc cát dập.'),
    (59.63, 64.70, 'Cháy! Cháy lan mất! May mà dập kịp... than này khó kiếm quá đi mất!'),
    (64.88, 68.05, 'Than đen rơi lốp bốp xuống đất, đủ sáu viên như sách dặn.'),
    (71.00, 78.05, 'Sách bảo dựng lửa trại đá bằng mười hai viên đá và hai khúc gỗ. Vối chặt thêm gỗ, xếp đá vòng tròn quanh đống củi.'),
    (78.23, 81.84, 'Oa... lửa này to ghê! Tối nay không sợ bóng đen rồi!'),
    (86.00, 92.61, 'Thiếu đúng một cành khô, Vối chạy vòng hái bù. Xong xuôi, cỗ nồi nấu ăn đen xì đứng vững trên lửa trại đá.'),
    (92.79, 98.22, 'Nồi! Nồi nấu ăn đầu tiên của mình! Từ nay không ăn đồ sống nữa rồi!'),
    (102.00, 108.05, 'Nồi đầu tiên nấu chân ếch khô với quả mọng. Thơm nức cả trại, thanh đói của Vối hồi lên thấy rõ.'),
    (108.23, 112.26, 'Chà... nóng hổi thơm phức! Cuối cùng cũng được ăn món nấu trong nồi rồi!'),
    (116.00, 122.45, 'Chiều muộn, Vối thấy tổ ong bỏ hoang còn sót mật. Cậu rón rén lấy bốn mật ong, bụng đã nghĩ đến kẹo ngọt.'),
    (122.63, 130.70, 'Bốn mật ong bỏ vào nồi, tưởng ra kẹo ngọt. Ai ngờ thành cục kẹo cứng đen sì — cắn một cái, răng kêu rắc, máu tụt mất ba phần.'),
    (130.88, 136.07, 'Á! Cứng như đá vậy! Sách ơi, sao nấu mật lại ra kẹo đắng chứ!'),
    (136.66, 144.83, 'Đêm thứ tư phủ xuống, lửa trại đá cháy đều. Ngoài kia gió rít qua kẽ đá, cành khô gãy rắc ở xa — một con sóc giật mình chạy trốn.'),
    (145.01, 150.64, 'Ai... ai đó à? À, sóc thôi. Ngủ ngoan nhé lửa ơi, đừng tắt nhé!'),
    (150.82, 156.65, 'Bóng đen thò tay thử vào vòng sáng rồi rụt lại bỏng. Có lửa đá, đêm nay yên bình hơn hẳn.'),
    (156.83, 162.46, 'Lửa liu riu cháy qua đêm dài. Trời hửng dần sau rặng thông, một đêm nữa trôi qua an toàn.'),
    (168.66, 176.03, 'Trời hửng sáng, mưa phùn mùa thu bắt đầu rơi lộp bộp trên tán lá. Quyển sách lật trang: chế xẻng, trồng cây và hái hoa.'),
    (176.21, 180.46, 'Mưa rồi... ướt hết mất. Nhưng hôm nay phải làm xẻng để trồng cây mới được!'),
    (181.05, 187.00, 'Mưa thu rơi nhẹ, không lạnh buốt. Vối chế ngay chiếc xẻng đất, rồi đào thử một gốc cành khô lên.'),
    (187.18, 190.53, 'Xẻng này! Đào gốc cây đem về trồng ở trại mới được!'),
    (196.05, 202.56, 'Cậu đào một bụi quả mọng đem về trại trồng cạnh lửa. Gốc cành không cần phân, còn bụi quả thì phải đợi phân bò.'),
    (202.74, 206.31, 'Trồng ở đây! Mai mốt có quả mọng ăn dài dài luôn!'),
    (212.05, 219.16, 'Mưa vẫn rơi, Vối hái một nắm hoa dại. Mỗi bông hoa làm đầu óc nhẹ tênh, cậu còn bện thành vòng hoa đội lên đầu.'),
    (219.34, 223.29, 'Hoa thơm quá! Đội vòng hoa này chắc... não không rối nữa đâu ha!'),
    (225.05, 232.34, 'Đi xa hơn, Vối lạc vào đầm lầy. Xúc tu chồi lên phì phò, người cá lấp ló xa xa — cậu vội quay đầu chạy về.'),
    (232.52, 237.09, 'Quái gì thế kia?! Không đánh đâu... về trại thôi, ở trại an toàn hơn!'),
    (242.05, 248.48, 'Chiều xuống, một con gà tây ranh lảng vảng qua vườn mới trồng. Vối vẫy cành đuổi nó đi, chưa dám săn thịt.'),
    (248.66, 251.95, 'Đi chỗ khác chơi! Vườn này là của tớ đấy nhé!'),
    (255.05, 261.06, 'Chạng vạng buông xuống, mưa ngớt dần. Vối xếp thêm đá quanh lửa và phát hiện nồi đã hứng đầy nước mưa.'),
    (261.24, 264.15, 'Nồi hứng nước mưa luôn... thôi, để mai nấu canh rau vậy!'),
    (268.05, 274.46, 'Đêm thứ năm, gió lặng bất thường. Ở đâu đó xa xa vang một tiếng tru dài — rồi im bặt giữa rừng đêm.'),
    (274.64, 280.45, 'Tiếng... tiếng gì kêu vậy? Chó sói à? Thôi, đừng tắt lửa nhé, làm ơn đấy...'),
    (280.63, 288.04, 'Ngoài vòng sáng, bóng đen thò tay rồi rụt lại vì bỏng. Vòng hoa trên đầu tỏa hương nhẹ, Vối ôm gối canh nồi chờ trời sáng.'),
    (288.22, 294.31, 'Đồng hồ cát trôi qua từng mảnh đêm. Tiếng dế trở lại rỉ rả, lửa trại đá cháy đều tới gần sáng.'),
    (300.05, 306.24, 'Quyển sách lật hai trang cảnh báo: ngày mai có tiếng hú trong đêm, và đêm trăng rằm đã gần kề, chỉ còn sáu ngày nữa.'),
    (306.42, 310.03, 'Chó săn... trăng rằm... còn có lễ hội nữa... nhiều chuyện sắp đến quá đi mất!'),
    (314.05, 320.88, 'Trời hửng sáng. Trại của Vối nay đã có máy, lửa đá, nồi nấu và vườn cây — một cái nhà thật sự giữa rừng.'),
    (321.06, 325.13, 'Nhà mình... ấm cúng quá. Nhưng ngày mai... tiếng hú là gì vậy trời?'),
    (329.66, 331.31, 'Theo dõi để xem tập tiếp nhé.'),
]
LINE_ROLES = ['N', 'V', 'N', 'V', 'N', 'V', 'N', 'N', 'V', 'N', 'V', 'N', 'N', 'V', 'N', 'V', 'N', 'V', 'N', 'N', 'V', 'N', 'V', 'N', 'N', 'N', 'V', 'N', 'V', 'N', 'V', 'N', 'V', 'N', 'V', 'N', 'V', 'N', 'V', 'N', 'V', 'N', 'N', 'N', 'V', 'N', 'V', 'N']

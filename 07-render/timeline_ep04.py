# -*- coding: utf-8 -*-
"""timeline_ep03.py — Tập 03 Ngày 4 (làm lại) + bìa đuôi 0.25s (tổng <180s) (12 shot, 172.55s)."""
TOTAL = 172.55
FPS = 30
NFRAMES = 5176
SHOT_NAMES = ['day4_base_morning', 'book_mission_pot', 'smash_two_boulders', 'cut_stone_merge', 'burn_charcoal', 'fire_pit_build', 'crock_pot_build', 'first_stew_eat', 'honey_taffy_trap', 'night4_mystery', 'stinger_eye_ep04', 'cover_card_ep04']
SHOT_DAYS = [4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4]
SHOT_PHASES = ['day', 'day', 'day', 'day', 'day', 'day', 'dusk', 'dusk', 'night', 'night', 'night', 'night']
BOUNDS = [0.0, 10.58, 22.72, 39.84, 51.84, 70.84, 85.84, 101.84, 115.84, 136.5, 168.9, 172.3, 172.55]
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
    (169.65, 171.18, 'Theo dõi để xem tập tiếp nhé.'),
]
LINE_ROLES = ['N', 'V', 'N', 'V', 'N', 'V', 'N', 'N', 'V', 'N', 'V', 'N', 'N', 'V', 'N', 'V', 'N', 'V', 'N', 'N', 'V', 'N', 'V', 'N', 'N', 'N']

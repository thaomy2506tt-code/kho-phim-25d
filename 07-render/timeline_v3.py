# -*- coding: utf-8 -*-
"""timeline_v3.py — nguồn sự thật thời gian v3 (35 shot; S35 nới 137.20–143.20 + CTA "Theo dõi…")."""
TOTAL = 143.20
FPS = 30
NFRAMES = 4296
SHOT_NAMES = ['inkbox_drop', 'tendril_vortex', 'tunnel_fall', 'grass_landing', 'groping_book', 'book_mission', 'voi_wet_cold', 'rule_card', 'festival_book', 'pick_grass1', 'pick_grass2', 'twigs_reach', 'tho_muc', 'flint_pick', 'craft_card', 'ignite', 'dusk3', 'night_falls', 'bong_doi_rises', 'bong_muc_gather', 'hand_burn', 'chung_ko_dam_vao', 'rule_probe', 'tranh_ra', 'torch_drains', 'lua_oi_dung_tat', 'trip_torch_drops', 'darkness_bites', 'flint_strike', 'relight_burst', 'lan_nay', 'till_dawn', 'ngay_mai_eat', 'day2_card', 'stinger_eye']
BOUNDS = [0.0, 5.25, 9.42, 11.82, 15.09, 20.18, 24.35, 29.62, 33.41, 38.28, 40.73, 43.27, 44.86, 49.32, 54.53, 59.1, 63.88, 68.11, 72.4, 76.25, 79.57, 85.68, 86.73, 92.2, 92.75, 100.18, 101.27, 106.32, 114.13, 118.26, 123.25, 124.66, 131.33, 132.94, 137.2, 143.2]
LINES = [
    (0.00, 5.09, 'Chuyện bắt đầu vào một buổi chiều rất bình thường: Vối vô tình làm đổ hộp mực. Nhưng thứ mực ấy… không hề bình thường.'),
    (5.25, 9.26, 'Nó trườn tới, quấn chặt lấy cổ chân, rồi kéo cậu ngã nhào vào một dòng xoáy đen kịt.'),
    (9.42, 14.91, 'Vối bị hút xuyên qua bóng tối, rồi thả rơi cái bụp xuống một thảm cỏ dài. Hoa mắt, chóng mặt, trời đã ngả về chiều.'),
    (15.11, 20.02, 'Vối xoa xoa xung quanh, tay chạm phải một quyển sách cũ. Vừa mở ra, những dòng chữ tự hiện lên:'),
    (20.18, 24.13, 'Trước khi trời tối, hãy tìm đủ hai Cỏ Khô, hai Cành Khô và một Đá Lửa quanh bản đồ.'),
    (24.35, 26.46, 'Ôi, sao người mình ướt quá vậy nè… lạnh quá!'),
    (26.62, 33.19, 'Cậu ướt sũng, lạnh cóng, bụng cồn cào. Quyển sách chỉ giục một việc: gom đủ nguyên liệu, làm thành bó đuốc, trước khi mặt trời tắt hẳn.'),
    (33.41, 38.06, 'Còn sáu ngày nữa là Lễ hội Đèn Mực. Nhưng muốn tới được đó, trước tiên cậu phải sống sót qua đêm nay.'),
    (38.28, 43.11, 'Không chần chừ, cậu lao đi tìm nguyên liệu. Hai bụi Cỏ Khô nằm ngay ven lối mòn, nhặt một hồi là đủ.'),
    (43.27, 44.76, 'Vừa chạm vào Cành Khô thứ hai…'),
    (44.86, 45.49, 'Á! Thỏ Mực!'),
    (45.57, 49.14, '…thì một con Thỏ Mực nhảy vọt ra. Ở Xứ Mực, đến thỏ cũng biết hù người.'),
    (49.32, 54.33, 'Còn thiếu mỗi Đá Lửa. Vối lục quanh mỏm đá, nhặt được viên đá xám — tách! Tia lửa bật ra trong tay.'),
    (54.53, 58.90, 'Quyển sách lật trang: Cỏ Khô, Cành Khô xếp thành Bó Đuốc. Cộp! Trên tay Vối đã có một bó đuốc.'),
    (59.10, 63.17, 'Cậu quẹt đá lửa. Tách! Tách! Ngọn lửa cam bùng lên, thắp sáng cả vùng đồng cỏ.'),
    (63.31, 63.70, 'Cháy rồi!'),
    (63.88, 67.93, 'Nhưng niềm vui chẳng kéo dài được bao lâu, vì ở Xứ Mực, chạng vạng chỉ kéo dài đúng ba nhịp.'),
    (68.11, 72.22, 'Một… hai… ba. Hết nhịp thứ ba, mặt trời tắt hẳn, màn đêm ập xuống như mực đổ.'),
    (72.40, 79.39, 'Và mực thì sống dậy. Bóng Đói trồi lên từ vũng mực, cao gầy, hai tay dài như nét bút lông. Lũ Bóng Mực bò tới, tụ quanh rìa vòng sáng.'),
    (79.57, 85.54, 'Nhưng kìa! Một bàn tay đen thò vào vùng sáng. Xèo! Nó giật bắn trở ra, bốc khói. Thì ra ánh lửa làm chúng bỏng.'),
    (85.68, 86.61, 'Chúng… không dám vào?'),
    (86.73, 92.10, 'Đúng vậy. Lửa còn, bóng tối chỉ dám thò tay vào thăm dò rồi rụt lại. Chỉ khi lửa tắt, chúng mới dám lao vào.'),
    (92.20, 92.59, 'Tránh ra!'),
    (92.75, 100.04, 'Nhưng bó đuốc cháy mãi cũng cạn. Thanh lửa tụt từ sáu mươi hai phần trăm xuống còn ba mươi mốt. Vòng sáng co lại, bàn tay đen thò vào ngày một sâu hơn.'),
    (100.18, 101.11, 'Lửa ơi, đừng tắt…!'),
    (101.27, 106.14, 'Vối lùi bước, vấp phải hòn đá, bó đuốc tuột khỏi tay rơi tõm vào vũng mực. Xèo! Ngọn lửa tắt ngấm.'),
    (106.32, 113.95, 'Không còn ánh sáng, chúng lao vào như điên. Bóng Mực cắn xé tứ phía, Máu Vối tụt không phanh, Mất não vọt lên đỏ rực — hàng trăm con mắt trắng mở ra trong mực.'),
    (114.13, 118.10, 'Trong cơn hỗn loạn, tay Vối quờ trúng viên đá lửa. Cậu nghiến răng, quẹt mạnh — tách!'),
    (118.26, 123.11, 'Ngọn lửa bùng lên, vòng sáng nổ tung. Lũ bóng đen rú lên, rụt tay lại, tan thành mực loãng.'),
    (123.25, 124.50, 'Lần này… lửa sẽ không tắt!'),
    (124.66, 131.15, 'Đêm đầu tiên ở Xứ Mực, Vối học được luật số một: lửa còn, người còn. Cậu ôm chặt đuốc, đứng giữa vòng sáng cho tới khi trời hửng.'),
    (131.33, 132.80, 'Ngày mai… phải kiếm gì để ăn.'),
    (132.96, 136.75, 'Bụng cậu đã đói đến mức báo đỏ. Ngày hai — Miếng ăn đầu tiên — bắt đầu.'),
    (139.30, 141.30, 'Theo dõi để xem tập tiếp nhé'),
]
BITE_TIMES = [106.95, 107.55, 108.15, 108.75, 109.35, 109.95, 110.55, 111.15, 111.75, 112.35, 112.95, 113.55]

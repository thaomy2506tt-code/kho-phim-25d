# -*- coding: utf-8 -*-
"""timeline_ep02.py — Tập 02 = Ngày 2 (tách từ v2) + stinger riêng (15 shot, 169.76s)."""
TOTAL = 169.76
FPS = 30
NFRAMES = 5093
SHOT_NAMES = ['day2_hungry', 'book_mission_axe', 'gather_morning', 'craft_axe', 'chop_two_trees', 'chop_axe_breaks', 'gather_fullbag', 'meadow_frogs', 'frogs_ambush_drop', 'dodge_collect_legs', 'campfire_roast_eat', 'dead_mandrake', 'mandrake_chase', 'night2_rest', 'stinger_eye_ep02']
SHOT_DAYS = [2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2]
SHOT_PHASES = ['day', 'day', 'day', 'day', 'day', 'day', 'day', 'day', 'day', 'day', 'dusk', 'dusk', 'dusk', 'night', 'night']
BOUNDS = [0.0, 7.4, 13.52, 28.08, 37.37, 54.79, 69.23, 84.09, 90.26, 102.47, 107.96, 126.37, 135.75, 143.96, 166.36, 169.76]
LINES = [
    (0.30, 4.71, 'Sáng ngày thứ hai ở Xứ Mực, bụng Vối đã cạn sạch, tụt xuống dưới ba mươi phần trăm.'),
    (4.89, 7.02, 'Đói quá... chân tay bủn rủn hết rồi!'),
    (7.56, 10.77, 'Quyển sách lại lật trang: bắt buộc phải làm rìu đá để tìm thức ăn.'),
    (10.95, 13.14, 'Ừm, phải kiếm đủ đồ chế rìu đã.'),
    (13.68, 19.55, 'Vối chạy dọc lối mòn, vơ nhanh hai cành khô, hai đá lửa, bốn cụm cỏ và ba quả mọng chín đỏ.'),
    (19.73, 23.06, 'Ăn tạm hai quả đã... vẫn đói meo à, nhưng đỡ chóng mặt rồi!'),
    (23.24, 27.65, 'Thanh đói nhích nhẹ lên ba mươi tư phần trăm, nhưng chừng này chẳng thể cầm cự nổi tới tối.'),
    (28.24, 33.69, 'Cậu lượm nhanh cành khô và đá lửa ven đường. Ráp lại, một chiếc rìu đá thô sơ ra đời.'),
    (33.87, 36.94, 'Tuyệt! Có rìu rồi, đi kiếm đồ ăn thôi!'),
    (37.53, 46.40, 'Vối vung rìu đốn liên tiếp hai thân thông lớn. Cộp! Cộp! Rắc — ầm! Từng khúc gỗ tròn rơi đầy mặt cỏ.'),
    (46.58, 49.99, 'Nặng tay quá... mà khoan, sao lưỡi rìu lại sứt mẻ hết thế này?'),
    (50.17, 54.36, 'Cả buổi sáng đã trôi qua, thanh độ bền của chiếc rìu tụt nhanh xuống mức vàng báo động.'),
    (54.95, 58.84, 'Vừa bổ vào thân thông thứ ba, chiếc rìu đá đã nứt toác rồi vỡ tan tành.'),
    (59.02, 61.99, 'Ối! Vừa chế sáng nay mà đã gãy mất rồi!'),
    (62.17, 68.80, 'Ở Xứ Mực, công cụ nào cũng có hạn dùng. Hết cách, Vối đành ghép vội cây rìu thứ hai rồi hạ nốt thân cây cuối.'),
    (69.39, 76.46, 'Giữa trưa, cậu cặm cụi gom thêm năm cỏ khô, năm cành cây, một đá lửa và hai quả mọng — đến mức túi đồ căng phồng chật ních.'),
    (76.64, 80.33, 'Đầy túi mất rồi... đành bỏ tạm mấy hạt thông xuống đất vậy, đừng biến mất nhé!'),
    (80.51, 83.66, 'Xong đồ nghề dự phòng, Vối lại lao đi tìm bữa ăn thật sự.'),
    (84.25, 87.22, 'Xong xuôi gỗ củi, Vối lần xuống bãi cỏ ẩm tìm ếch.'),
    (87.40, 89.75, 'Quá đã! Bữa tối đây rồi!'),
    (90.42, 93.75, 'Vừa chạm vào một con, cả bầy ếch đã nhảy xổ ra đánh hội đồng!'),
    (93.93, 97.78, 'Từng cú quật lưỡi đánh văng luôn cỏ khô với gỗ trong túi Vối rơi lả tả xuống đất.'),
    (97.96, 102.09, 'Á! Đau quá! Nó giật hết đồ của mình rồi!'),
    (102.63, 107.32, 'Hoảng loạn nhưng không bỏ chạy, Vối né đòn vung tay hạ gọn hai con rồi gom vội chiến lợi phẩm.'),
    (108.12, 112.13, 'Chạng vạng buông xuống, bụng Vối chỉ còn mười tám phần trăm, sắp ngất đến nơi.'),
    (112.31, 116.74, 'Quyển sách mở trang mới: ghép ba cỏ khô với hai khúc gỗ vừa chặt để tạo bãi lửa nhỏ.'),
    (116.92, 122.53, 'Tách! Ngọn lửa bùng lên, Vối vội xiên hai cặp chân ếch nướng thơm. Xèo!'),
    (122.71, 125.94, 'Chà... nóng hổi thơm phức! Cuối cùng cũng no bụng rồi!'),
    (126.53, 132.24, 'Sát mép cỏ, Vối thấy một củ nhân sâm lạ nằm im. Cậu nhổ phắt lên cất gọn vào túi.'),
    (132.42, 135.37, 'Ơ... củ sâm này yên ắng quá, chắc là đồ quý đây!'),
    (135.91, 140.76, 'Thấy củ nhân sâm lạ dưới đất, Vối nhổ lên định cất... nhưng nó lại bật dậy chạy theo sau lưng trêu ngươi.'),
    (140.94, 143.53, 'Ơ kìa! Củ sâm này biết chạy à?!'),
    (144.12, 149.85, 'Vối ôm củ sâm chạy tọt về bãi lửa. Đêm thứ hai phủ xuống, chỉ còn tiếng lửa lách tách.'),
    (150.03, 155.66, 'Ngoài vòng sáng, bóng đen thò tay thử rồi rụt lại. Đồng hồ cát trôi chậm qua từng mảnh đêm.'),
    (155.84, 159.33, 'May quá... có lửa là yên rồi. Ngủ một chút thôi.'),
    (159.51, 164.48, 'Lửa liu riu đến gần sáng. Trời hửng dần, một đêm nữa trôi qua an toàn.'),
    (167.11, 168.64, 'Theo dõi để xem tập tiếp nhé.'),
]
LINE_ROLES = ['N', 'V', 'N', 'V', 'N', 'V', 'N', 'N', 'V', 'N', 'V', 'N', 'N', 'V', 'N', 'N', 'V', 'N', 'N', 'V', 'N', 'N', 'V', 'N', 'N', 'N', 'N', 'V', 'N', 'V', 'N', 'V', 'N', 'N', 'V', 'N', 'N']

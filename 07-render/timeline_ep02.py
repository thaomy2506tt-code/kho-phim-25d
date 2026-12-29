# -*- coding: utf-8 -*-
"""timeline_ep02.py — nguồn sự thật thời gian Tập 02 (14 shot, 160.45s)."""
TOTAL = 160.45
FPS = 30
NFRAMES = 4814
SHOT_NAMES = ['day2_hungry', 'book_mission_axe', 'craft_axe', 'chop_axe_breaks', 'meadow_frogs', 'frogs_ambush_drop', 'dodge_collect_legs', 'campfire_roast_eat', 'mandrake_chase', 'night2_rest', 'gold_boulder_pick', 'science_backpack', 'night3_peace_warn', 'stinger_eye_ep02']
BOUNDS = [0.0, 6.93, 11.63, 17.96, 31.25, 37.42, 48.5, 53.99, 71.49, 79.11, 100.0, 109.32, 135.32, 157.32, 160.45]
LINES = [
    (0.35, 4.67, 'Sáng ngày thứ hai ở Xứ Mực, bụng Vối đã cạn sạch, tụt xuống dưới ba mươi phần trăm.'),
    (4.87, 6.86, 'Đói quá... chân tay bủn rủn hết rồi!'),
    (7.00, 9.90, 'Quyển sách lại lật trang: bắt buộc phải làm rìu đá để tìm thức ăn.'),
    (10.14, 11.56, 'Ừm, phải kiếm cái rìu đã.'),
    (11.80, 17.79, 'Cậu lượm nhanh cành khô và đá lửa ven đường. Ráp lại, một chiếc rìu đá thô sơ ra đời.'),
    (17.96, 20.64, 'Tuyệt! Có rìu rồi, đi kiếm đồ ăn thôi!'),
    (20.94, 24.05, 'Thấy cây thông ven bờ, Vối vung rìu đốn lia lịa. Tách! Tách!'),
    (24.25, 27.14, 'Rắc! Rắc! Cây đổ ầm xuống, văng gỗ khắp nơi.'),
    (27.44, 31.18, 'Vừa đốn xong, chiếc rìu đá đã nứt toác rồi vỡ tan tành.'),
    (31.42, 34.61, 'Ối! Gãy mất rồi... mới dùng có một lần mà!'),
    (34.71, 37.34, 'Vất vưởng rìu gãy, Vối lội xuống bãi cỏ ẩm tìm ếch.'),
    (37.58, 40.79, 'Vừa chạm vào một con, cả bầy ếch đã nhảy xổ ra đánh hội đồng!'),
    (40.93, 44.24, 'Từng cú quật lưỡi đánh văng luôn đồ đạc trong túi Vối rơi lả tả xuống đất.'),
    (44.44, 48.43, 'Á! Đau quá! Nó giật hết đồ của mình rồi!'),
    (48.67, 53.92, 'Hoảng loạn nhưng không bỏ chạy, Vối né đòn vung tay hạ gọn hai con rồi gom vội chiến lợi phẩm.'),
    (54.16, 58.04, 'Chạng vạng buông xuống, bụng Vối chỉ còn mười tám phần trăm, sắp ngất đến nơi.'),
    (58.18, 62.49, 'Quyển sách mở trang mới: ghép ba cỏ khô với hai khúc gỗ vừa chặt để tạo bãi lửa nhỏ.'),
    (62.63, 68.09, 'Tách! Ngọn lửa bùng lên, Vối vội xiên hai cặp chân ếch nướng thơm. Xèo!'),
    (68.29, 71.42, 'Chà... nóng hổi thơm phức! Cuối cùng cũng no bụng rồi!'),
    (71.66, 76.38, 'Thấy củ nhân sâm lạ dưới đất, Vối nhổ lên định cất... nhưng nó lại bật dậy chạy theo sau lưng trêu ngươi.'),
    (76.58, 79.04, 'Ơ kìa! Củ sâm này biết chạy à?!'),
    (79.40, 84.20, 'Vối ôm củ sâm chạy tọt về bãi lửa. Đêm thứ hai phủ xuống, chỉ còn tiếng lửa lách tách.'),
    (84.50, 89.60, 'Ngoài vòng sáng, bóng đen thò tay thử rồi rụt lại. Đồng hồ cát trôi chậm qua từng mảnh đêm.'),
    (89.90, 93.10, 'May quá... có lửa là yên rồi. Ngủ một chút thôi.'),
    (93.40, 98.20, 'Lửa liu riu đến gần sáng. Trời hửng dần, một đêm nữa trôi qua an toàn.'),
    (100.00, 103.31, 'Sáng ngày thứ ba, Vối tìm thấy những tảng đá có vân vàng lấp lánh.'),
    (103.45, 109.08, 'Cậu chế ngay chiếc cuốc chim, gõ vang cả bãi đá. Keng! Vàng rơi ra đầy đất.'),
    (109.32, 114.43, 'Đủ nguyên liệu, Vối dựng ngay cỗ Máy Khoa Học đầu tiên. Bánh răng bắt đầu xoay rì rầm.'),
    (114.57, 121.12, 'Cỗ máy bật màn hình công thức: dây thừng, mũ rơm, bẫy thú, cả ba lô cỏ nữa. Vối chọn ngay Ba Lô Cỏ!'),
    (121.26, 126.96, 'Bốn cụm cỏ khô và bốn cành cây được bỏ vào phễu máy. Bánh răng quay tít, đèn sáng rực.'),
    (127.10, 130.80, 'Bụp! Chiếc ba lô cỏ ra lò, thêm hẳn tám ô đồ!'),
    (130.94, 133.72, 'Tuyệt vời! Giờ không sợ đầy túi nữa rồi!'),
    (135.60, 139.80, 'Đêm thứ ba phủ xuống. Vối ngồi sát bãi lửa ấm, bên cạnh cỗ máy khoa học mới.'),
    (140.10, 145.60, 'Quyển sách lật trang cảnh báo: ngày mai phải dựng Nồi Nấu Ăn, trước khi đói khổ kéo đến.'),
    (145.90, 151.20, 'Ngoài vòng sáng, gió đêm rì rào và bóng đen lại thò tay rồi rụt lại. Vối chờ lửa cháy hết đêm.'),
    (151.50, 156.60, 'Đồng hồ cát trôi qua từng mảnh đêm. Trời hửng dần, hành trình sinh tồn còn dài phía trước.'),
    (158.20, 159.73, 'Theo dõi để xem tập tiếp nhé.'),
]
LINE_ROLES = ['N', 'V', 'N', 'V', 'N', 'V', 'N', 'N', 'N', 'V', 'N', 'N', 'N', 'V', 'N', 'N', 'N', 'N', 'V', 'N', 'V', 'N', 'N', 'V', 'N', 'N', 'N', 'N', 'N', 'N', 'N', 'V', 'N', 'N', 'N', 'N', 'N']

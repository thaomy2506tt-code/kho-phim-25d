# -*- coding: utf-8 -*-
"""timeline_day3.py — Ngày 3 (tách từ Ep02 v2, làm lại) + stinger + bìa đuôi 0.25s (10 shot, 136.74s)."""
TOTAL = 136.74
FPS = 30
NFRAMES = 4102
SHOT_NAMES = ['mandrake_burrow', 'gold_boulder_pick', 'sci_unlock_shortage', 'gather_for_bag', 'science_backpack', 'day3_afternoon', 'day3_dusk', 'night3_peace_warn', 'stinger_eye_day3', 'cover_card_day3']
SHOT_DAYS = [3, 3, 3, 3, 3, 3, 3, 3, 3, 3]
SHOT_PHASES = ['day', 'day', 'day', 'day', 'day', 'day', 'dusk', 'night', 'night', 'night']
BOUNDS = [0.0, 10.01, 23.01, 35.99, 44.24, 70.24, 86.72, 101.38, 133.09, 136.49, 136.74]
LINES = [
    (0.16, 4.83, 'Sáng ngày thứ ba, vừa thấy nắng lên, củ nhân sâm tối qua đã tự chui tọt xuống đất ngủ mất.'),
    (5.01, 9.58, 'Ủa, biến đi đâu mất rồi?! Thôi kệ, ăn nốt quả dâu cuối đã.'),
    (10.17, 13.62, 'Sáng ngày thứ ba, Vối tìm thấy những tảng đá có vân vàng lấp lánh.'),
    (13.80, 19.59, 'Cậu chế ngay chiếc cuốc chim, gõ vang cả bãi đá. Keng! Vàng rơi ra đầy đất.'),
    (19.77, 22.58, 'Vàng thật kìa! Hôm nay đổi đời rồi!'),
    (23.17, 28.42, 'Đủ nguyên liệu, Vối dựng ngay cỗ Máy Khoa Học đầu tiên. Bánh răng bắt đầu xoay rì rầm.'),
    (28.60, 32.09, 'Ơ... cỏ khô thì đủ bốn rồi, sao cành khô mới có ba nhánh thế này?'),
    (32.27, 35.56, 'Thiếu đúng một cành khô, Vối lại phải quay ra bụi cây nhặt bổ sung.'),
    (36.15, 40.82, 'Cậu vơ nhanh thêm ba cành khô và hai cụm cỏ nữa quanh trại, chuẩn bị may chiếc ba lô đầu tiên.'),
    (41.00, 43.81, 'Đủ bốn cỏ bốn cành rồi đây, chạy về dựng máy thôi!'),
    (44.40, 51.67, 'Cỗ máy bật màn hình công thức: dây thừng, mũ rơm, bẫy thú, cả ba lô cỏ nữa. Vối chọn ngay Ba Lô Cỏ!'),
    (51.85, 57.34, 'Bốn cụm cỏ khô và bốn cành cây được bỏ vào phễu máy. Bánh răng quay tít, đèn sáng rực.'),
    (57.52, 61.29, 'Bụp! Chiếc ba lô cỏ ra lò, thêm hẳn tám ô đồ!'),
    (61.47, 64.44, 'Tuyệt vời! Giờ không sợ đầy túi nữa rồi!'),
    (70.40, 77.71, 'Còn cả buổi chiều trước mặt, Vối hí hửng dùng chiếc ba lô mới: chặt thêm ba khúc gỗ, nhặt thêm bốn cỏ, ba cành và mấy quả mọng tươi.'),
    (77.89, 81.86, 'Đeo ba lô thích thật đấy! Chẳng phải vứt bỏ thứ gì ra đất nữa.'),
    (82.04, 86.29, 'Mọi thứ đều xếp gọn trên lưng, chiếc rìu thứ hai cũng mòn còn hơn ba mươi phần trăm.'),
    (86.88, 93.15, 'Chẳng mấy chốc nắng chiều hạ thấp, chạng vạng cam sẫm lại phủ xuống khu rừng. Đồng hồ quay sang giờ nguy hiểm.'),
    (93.33, 98.56, 'Vối vội chạy về trại bên cỗ máy mới, bỏ thêm hai khúc gỗ vào bãi lửa rồi ăn hai quả mọng cho ấm bụng.'),
    (98.74, 100.95, 'Lửa cháy cao lại rồi... tối nay ấm lắm đây!'),
    (101.54, 106.87, 'Đêm thứ ba phủ xuống. Vối ngồi sát bãi lửa ấm, bên cạnh cỗ máy khoa học mới.'),
    (107.05, 111.62, 'Quyển sách lật trang cảnh báo: ngày mai phải dựng Nồi Nấu Ăn, trước khi đói khổ kéo đến.'),
    (111.80, 117.11, 'Lại còn Đêm Trăng Rằm đang tới nữa sao... Ngày mai chắc chắn phải nấu được nồi cơm đầu tiên!'),
    (117.29, 123.30, 'Ngoài vòng sáng, gió đêm rì rào và bóng đen lại thò tay rồi rụt lại. Vối chờ lửa cháy hết đêm.'),
    (123.48, 128.91, 'Đồng hồ cát trôi qua từng mảnh đêm. Trời hửng dần, hành trình sinh tồn còn dài phía trước.'),
    (133.84, 135.37, 'Theo dõi để xem tập tiếp nhé.'),
]
LINE_ROLES = ['N', 'V', 'N', 'N', 'V', 'N', 'V', 'N', 'N', 'V', 'N', 'N', 'N', 'V', 'N', 'V', 'N', 'N', 'N', 'V', 'N', 'N', 'V', 'N', 'N', 'N']

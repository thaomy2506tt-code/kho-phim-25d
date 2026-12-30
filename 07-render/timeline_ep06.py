# -*- coding: utf-8 -*-
"""timeline_ep06.py — nguồn sự thật thời gian Tập 02 v2 Phương án A (11 shot, 144.52s)."""
TOTAL = 144.52
FPS = 30
NFRAMES = 4336
SHOT_NAMES = ['dawn_book_warn', 'chop_logs', 'craft_spear', 'craft_logsuit', 'hound_attack', 'rest_heal', 'spider_raid', 'torch_home', 'dawn_aftermath', 'stinger_eye_ep06', 'cover_card_ep06']
SHOT_DAYS = [6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6]
SHOT_PHASES = ['day', 'day', 'day', 'day', 'dusk', 'night', 'night', 'night', 'day', 'night', 'night']
BOUNDS = [0.0, 11.0, 27.0, 40.0, 53.0, 73.0, 87.0, 111.0, 127.0, 140.86, 144.26, 144.52]
LINES = [
    (0.30, 6.31, 'Sáng ngày thứ sáu, quyến sách lật trang cảnh báo: tiếng hú sắp tới, phải chế giáp gỗ và giáo trước khi trời tối.'),
    (6.49, 10.14, 'Chó săn tối nay á? Phải làm giáp với giáo ngay mới được!'),
    (11.16, 18.01, 'Vối ra rừng chặt cành khô và đốn thông lấy gỗ. Chiếc rìu cũ mòn từ hôm qua đã nứt gãy, cậu ghép ngay cây rìu mới.'),
    (18.19, 22.30, 'Ối rìu gãy rồi!... Xong, rìu mới đây, chặt tiếp thôi!'),
    (22.48, 26.17, 'Đủ tám khúc gỗ cho giáp và cỏ khô làm dây thừng, Vối chạy về trại.'),
    (27.16, 33.75, 'Tại máy khoa học, hai cành khô, dây thừng và đá lửa được ghép lại. Cỗ máy nhả ra chiếc giáo gỗ sáng loáng.'),
    (33.93, 36.66, 'Giáo này! Đâm chó săn chắc được đấy!'),
    (40.16, 46.13, 'Tám khúc gỗ với hai dây thừng qua máy, giáp gỗ ra lò. Vối mặc thử lên người, cứng cáp hẳn.'),
    (46.31, 49.86, 'Giáp này chắc lắm! Tối nay không sợ bị cắn nữa đâu!'),
    (53.16, 58.59, 'Chạng vạng chưa tắt nắng, tiếng hú đã vang lên từ rừng. Bầy chó săn lao thẳng vào trại!'),
    (58.77, 62.48, 'Chó săn kìa! Cầm giáo lên... đánh lui chúng ra khỏi lửa!'),
    (62.66, 69.47, 'Giáp gỗ đỡ được mấy cú cắn đầu, giáo của Vối đâm đuổi được một con rơi cả răng. Con còn lại bỏ chạy vào rừng tối.'),
    (73.16, 80.49, 'Đánh đuổi được bầy sói, Vối trở về bên lửa, ăn tạm quả mọng cầm hơi. Máu còn thấp, cần hạch nhện để hồi máu.'),
    (80.67, 82.94, 'Đuối quá... phải ra hang nhện lấy hạch mới được!'),
    (87.16, 92.29, 'Đêm xuống, Vối cầm đuốc ra hang nhện ở đầm sâu, dụ lẻ từng con một rồi hạ gọn lấy hạch nhện.'),
    (92.47, 96.32, 'Một con thôi nhé... đánh nó này! Ui, nhện cắn đau quá!'),
    (96.50, 99.59, 'Nhặt được hạch nhện rồi, Vối vội quay về nhà trước khi đuốc tàn.'),
    (111.16, 116.97, 'Đuốc cháy sắp tàn, Vối chạy vội về trại thêm củi cho lửa đá. Ngọn đuốc quệt qua nồi nấu ăn...'),
    (117.15, 120.56, 'Nóng nóng nóng! Nồi cháy rồi, dập lửa mau!'),
    (127.16, 134.15, 'Trời hửng sáng, nồi nấu ăn cháy đen hỏng mất rồi. Quyển sách lật trang: ngày mai phải dựng lại nồi và tránh xa Tê Giác Máy.'),
    (134.33, 137.08, 'Nồi cháy mất rồi... mai phải dựng lại cái nồi mới thôi!'),
    (141.61, 143.26, 'Theo dõi để xem tập tiếp nhé.'),
]
LINE_ROLES = ['N', 'V', 'N', 'V', 'N', 'N', 'V', 'N', 'V', 'N', 'V', 'N', 'N', 'V', 'N', 'V', 'N', 'N', 'V', 'N', 'V', 'N']

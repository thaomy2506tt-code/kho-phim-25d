# BẢNG ĐẠO DIỄN: 30 SFX, DIỄN XUẤT 3 NHỊP & PRESET MÁY QUAY (KHÂU 3–5 — `AGENTS.md`)

> Bảng tra nhanh giúp OpenCode và Đạo diễn áp dụng ngay **`08-am-thanh/sfx_dst_lib.py` (30 SFX)**, **`05-bo-canh/bo_canh.py`**, **`07-render/episode_kit.py`** và **`04-props/props_*.py`** mà không đoán mò tên hàm hay thông số.

---

## 1. Bản đồ 30 SFX tự sinh offline (`08-am-thanh/sfx_dst_lib.py`)

Mọi hàm đều trả về `numpy.float32`, `48 kHz mono`, hữu hạn (`finite=True`), không cần mạng/SciPy.

| Nhóm | Tên hàm trong `CATALOG` | Gợi ý chữ nổ / Tình huống rơi cue |
|---|---|---|
| **Chế tạo & Khai thác** | `axe_chop`, `tree_fall_thud`, `pickaxe_clang`, `rock_crumble`, `hammer_smash`, `tool_break`, `craft_pop`, `equip_clink` | `CỘP!`, `RẮC... ẦM!`, `KENG!`, `LẠO XẠO!`, `RẦM!`, `RẮC!!`, chế xong, mặc giáp |
| **Lửa & Nấu ăn** | `flint_spark`, `sizzle`, `pot_boil_ding`, `eat_chomp` | `TÁCH => PHÙ!`, `XÈO!`, `TING!` (nồi xong), `NHAI NHAI` (hồi đói) |
| **UI & Sổ Tay** | `page_flip`, `pan_flute_lullaby` | `SOẠT` (lật trang Sổ Tay / cảnh báo mùa), ru ngủ boss |
| **Bước chân & Môi trường** | `footstep_grass`, `footstep_snow`, `wind_winter`, `rain_drizzle`, `thunder_boom`, `freeze_shiver` | Bước cỏ thu, lún tuyết đông, gió bấc, mưa rào, sét `ĐOÀNG!`, run lập cập |
| **Quái & Thế giới** | `hound_howl`, `shadow_hiss`, `bee_buzz`, `frog_slap`, `frog_croak`, `pig_oink`, `beefalo_bellow`, `bearger_roar`, `wormhole_gulp`, `ghost_wail` | Chó săn hú, bàn tay bóng rụt, ong hộ vệ, ếch quật lưỡi, lợn/bò/gấu gầm, hố giun, ma bia mộ |

*Cách dùng chuẩn trong `build_mix_epXX.py`:*
```python
import sfx_dst_lib as S
from mix_utils import place_mono, set_rms_db, duck_envelope, loudnorm_two_pass
place_mono(sfx_buf, set_rms_db(S.axe_chop(seed=3), -12.0), t_sec=12.4)
```

---

## 2. Preset Máy Quay (`begin_zoom` / `pan` / `shake`) theo Cỡ Cảnh

Dùng trong **Khâu 3 (`Shotlist`)** để không bao giờ lặp cùng 1 cỡ cảnh quá 2 shot liền nhau:

| Loại shot | `zoom` | Trọng tâm `(cx, cy)` | Rung / Chuyển động | Khi nào dùng |
|---|---|---|---|---|
| **Toàn cảnh mở màn** | `1.00 => 1.05` | `(540, 1020)` | Trôi ngang chậm `pan ±35px` | Thiết lập quần xã mới, sáng ngày mới, báo bão |
| **Trung cảnh hành động** | `1.12 => 1.18` | `(voi_x, 1060)` | Theo đà vung rìu/chạy | Chặt cây, đánh quái, nấu nồi, dựng máy |
| **Cận cảm xúc Vối** | `1.32 => 1.40` | `(voi_x, 900)` | Tĩnh + chớp mắt/giọt mồ hôi | Đói `<30%`, lạnh run, giật mình thấy boss |
| **Đặc tả đạo cụ / Sổ Tay** | `1.45 => 1.55` | `(prop_x, prop_y)` | Pop-in `0.18s` | Lật trang Sổ Tay, đồ gãy, nồi bùng cháy |
| **Cú hích va chạm (`Hit`)** | `1.22` | Điểm chạm | `shake = ±14px` giảm trong `0.22s` | Chó cắn, sét đánh, cây đổ, ếch quật rơi đồ |
| **Stinger Kết (`S35`)** | `1.00 => 1.08` | `(540, 960)` | Tối dần + giọt mực rơi + mắt cười | Mọi tập: *"Theo dõi để xem tập tiếp nhé"* |

*Lưu ý bố cục 9:16:* Giữ mặt Vối và đạo cụ chính trong vùng `y = 520..1360` để **không đè HUD trên (`y < 320`) và không đè phụ đề 3–5 chữ dưới (`y > 1460`)**.

---

## 3. Công thức `night_light` & Ánh sáng Mùa (`05-bo-canh/bo_canh.py`)

| Giai đoạn | Hàm `bo_canh.grade()` | `night_light(amount, holes_r)` | FX chồng thêm |
|---|---|---|---|
| **Ban ngày Thu** | `day` | Không dùng | Lá rụng chéo chậm |
| **Chạng vạng** | `dusk` (`0.38–0.55`) | Không dùng (hoặc ấm rất nhẹ `0.18`) | Đom đóm rìa đất |
| **Đêm lửa trại** | `night` (`0.78–0.92`) | `amount=0.88`, `holes_r=290` (Lửa Đá `360`) | Mắt trắng `glow_eyes_cluster` ngoài vòng lửa |
| **Đêm Trăng Rằm** | `full_moon` (`0.65`) | **`holes_r=900`, `amount=0.25`** (sáng xanh toàn khung!) | Tượng đá phát sáng, Heo hóa sói |
| **Mùa Đông** | `winter` (`0.55`) | Lửa/Đá Nhiệt rực cam tương phản | `draw_snow` + `draw_frost_vignette` khi `< 5°C` |
| **Mùa Xuân** | `spring` (`0.48`) | Sét flash trắng `2` frame | `draw_rain` + `draw_lightning` |
| **Mùa Hè** | `summer` (`0.45`) | Lò Lửa Lạnh phát xanh băng | `draw_heat_vignette` khi `> 60°C` |
| **Sa Mạc Bão Cát** | `sandstorm` (`0.62`) | Thu hẹp tầm nhìn còn `~420px` | `draw_sandstorm_bands` |
| **Hang Động** | `cave` (`0.75`) | `amount=0.72` quanh `lantern`/`light_bulb_plant` | Xanh lạnh nhẹ, mắt quái sâu |

---

## 4. Checklist Khâu 4 (Diễn xuất Vi mô 3 nhịp trước khi code `scene_epXX.py`)

Với **mọi câu thoại** trong kịch bản đã duyệt, ghi rõ 4 trường:
1. `pose(x, y, s, facing, ...)` + `expr` + `item` (`torch` / `axe` / `spear` / `lantern` / `umbrella`...).
2. **3 nhịp:** chuẩn bị (`20%`) => hành động chính (`35%`) => phản lực (`45%`).
3. **Thứ tự lớp `night_light`:** cái gì cần bị bóng tối che (nền, bụi, đất) vẽ **TRƯỚC** `night_light`; cái gì cần nổi (Vối khi lửa tắt cắn, tia lửa `XÈO`, mắt quái, phụ đề/HUD) vẽ **SAU** `night_light`.
4. **Kiểm tra chữ nổ & font:** dùng ASCII `=>` và `-` (không dùng `→`/`−`).

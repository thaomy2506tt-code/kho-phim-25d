# KHO DỮ LIỆU SINH TỒN DST 100 NGÀY — `dst-kb/` (Dành cho OpenCode & Đạo diễn Xứ Mực)

> **Nguồn dữ liệu DUY NHẤT (100% người chơi thật, KHÔNG dùng nguồn pro-player):**
> 1. **DEWEY (`1RuTE5HJA6w`, dài `01:07:28`)** — *100 Ngày Không Bỏ Đói*: Gồm **Lần chơi 1** (30 ngày đầu, Wilson + Woodie — **nguồn người mới nguyên sơ nhất**) và **Lần chơi 2** (101 ngày, Wolfgang + Woodie — giàu lỗi sai thực tế, trồng trọt, boss mùa, nấu ăn).
> 2. **BroNub (`q9eVMko5i_o`, dài `00:44:30`)** — *100 Ngày Lê Lết*: 100 ngày bằng Wigfrid (chơi solo, tự dò đường từ đầu, có cả đi biển, Đảo Mặt Trăng, Bà Cua, Kiến Sư Tử, Klaus, Ong Chúa, Mắt Khủng Bố, Gấu Lửng).
>
> *Đã loại bỏ hoàn toàn tài liệu người chơi pro (Cá Khô) khỏi kho dữ liệu này.*

---

## 1. Cách OpenCode đọc kho dữ liệu tiết kiệm token (QUAN TRỌNG)

OpenCode thường chạy trên quota/TPM nhỏ (`openrouter/*:free` hoặc `groq`). **KHÔNG đọc toàn bộ thư mục một lúc** và **KHÔNG mở file ảnh PNG** (dễ gây lỗi `Provider returned error` trên OpenRouter).

Khi làm **Tập `XX` (2 ngày trong game)**, chỉ đọc đúng **3 bước**:
1. Mở [episodes.json](episodes.json) → lấy đúng object `"ep": XX` (chứa mốc ngày, cảnh báo Sổ Tay, nhiệm vụ, đạo cụ, quái, `pack_file`, `dewey_ts`, `bronub_ts`).
2. Mở đúng file `pack_file` tương ứng trong `04`→`08` để lấy đầy đủ mạch chuyện 2 ngày, lỗi sai người mới, cao trào, diễn biến HUD, SFX và kết mở.
3. Mở [03-dao-cu-cong-thuc-sinh-vat.md](03-dao-cu-cong-thuc-sinh-vat.md) + [09-so-do-ve-pycairo-tu-frame-that.md](09-so-do-ve-pycairo-tu-frame-that.md) → tra **chỉ đúng mục đạo cụ/quái xuất hiện trong tập `XX`** để vẽ `pycairo` bằng khóa màu `inkcore.PAL` thật.

Khi cần tra sâu nguyên văn diễn biến một tình huống cụ thể, dùng `grep`/tìm theo mốc `[HH:MM:SS]` trong:
- [01-dewey-100-ngay-chi-tiet.md](01-dewey-100-ngay-chi-tiet.md)
- [02-bronub-100-ngay-chi-tiet.md](02-bronub-100-ngay-chi-tiet.md)

---

## 2. Bản đồ file trong `dst-kb/`

| File | Nội dung | Khi nào đọc |
|---|---|---|
| `README.md` | Hướng dẫn tra cứu & luật lọc góc nhìn người mới | Đọc đầu tiên |
| `01-dewey-100-ngay-chi-tiet.md` | Bóc tách đầy đủ từng chặng Ngày 1→30 (Run 1) & Ngày 1→101 (Run 2) của DEWEY, **đã dịch & sửa lỗi phụ đề tự động YouTube** | Khi kiểm chứng tình huống gốc DEWEY |
| `02-bronub-100-ngay-chi-tiet.md` | Bóc tách đầy đủ Ngày 1→100 của BroNub, **đã dịch & sửa lỗi phụ đề tự động YouTube** | Khi kiểm chứng tình huống gốc BroNub |
| `03-dao-cu-cong-thuc-sinh-vat.md` | Từ điển bách khoa: công cụ + độ bền, công trình, giáp/trang bị mùa, công thức Nồi Nấu Ăn, y tế/hồi sinh, sinh vật/boss, quần xã + **Bảng sửa lỗi ASR YouTube** | Khi biên kịch & thiết kế HUD/nhiệm vụ |
| `04-lo-trinh-tap-01-20-thu.md` | Hồ sơ dựng phim **Tập 01–10** (Ngày 1–20, Mùa Thu) | Làm Tập 01–10 |
| `05-lo-trinh-tap-21-35-dong.md` | Hồ sơ dựng phim **Tập 11–18** (Ngày 20–35, Mùa Đông) | Làm Tập 11–18 |
| `06-lo-trinh-tap-36-55-xuan.md` | Hồ sơ dựng phim **Tập 19–28** (Ngày 36–55, Mùa Xuân) | Làm Tập 19–28 |
| `07-lo-trinh-tap-56-70-he.md` | Hồ sơ dựng phim **Tập 29–35** (Ngày 56–70, Mùa Hè) | Làm Tập 29–35 |
| `08-lo-trinh-tap-71-100-thu2-boss.md` | Hồ sơ dựng phim **Tập 36–50** (Ngày 71–100, Thu 2 / Hang / Biển / Boss) | Làm Tập 36–50 |
| `09-so-do-ve-pycairo-tu-frame-that.md` | **Bản vẽ kỹ thuật `pycairo`** trích trực tiếp bằng mắt từ **75 frame YouTube thật** (khung dáng, tỉ lệ, lớp vẽ, gạch bóng, `inkcore.PAL`, `anchors`) | Khi code `props_*.py` / `scene_*.py` (KHÔNG cần mở ảnh PNG!) |
| `10-co-che-sinh-ton-va-con-so-chuan.md` | **Số liệu chuẩn DST (đã kiểm chứng wiki):** đồng hồ 16 ô, 4 mùa, nhiệt độ/Đá Nhiệt, Charlie bóng tối, tụt Não & Nấm, độ bền đồ Vàng `4×`, bảng kiting 11 quái + 8 boss, chó săn, tái mọc | Khi chỉnh HUD, `durbar`, tốc độ tụt máu/não, nhịp đánh |
| `11-trong-trot-ruong-rau-va-nau-an-nang-cao.md` | Trồng trọt **14 cây (dinh dưỡng + mùa)**, 5 điều kiện Rau Khổng Lồ, cỏ dại, **Ma trận 12 món Nồi Nấu Ăn + ngày hỏng + bảo quản** | Tập làm vườn, nấu ăn, tích trữ |
| `12-am-thanh-dien-xuat-va-hieu-ung-dst.md` | **Báo nguy không lời**, bản thiết kế **13 SFX `numpy/scipy`**, diễn xuất vi mô **3 nhịp**, bảng chuyển sắc **10 bối cảnh theo `inkcore.PAL`** | Khi làm `scene_*.py` & `build_mix_*.py` |
| `13-the-gioi-mo-rong-hang-dong-bien-va-lore.md` | Hang động/Tàn tích (`Nightmare Cycle`, Người Thỏ ghét thịt), Đại dương/Đảo Mặt Trăng/`Pearl` (3 tầng nhà, 10/18 nhiệm vụ), **8 bẫy/set pieces**, cầu nối lore Xứ Mực | Tập hang, biển, bẫy ngẫu nhiên, Mùa 2 |
| `14-mau-so-tay-va-50-bay-nguoi-moi.md` | **4 mẫu trang Sổ Tay**, **30 bẫy/lỗi hài người mới**, ngân hàng **thoại ngắn của Vối** (100% nguyên bản) | Khi viết kịch bản & overlay Sổ Tay |
| `15-nhien-lieu-thoi-tiet-va-cong-thuc-bo-sung.md` | **Thời lượng cháy nhiên liệu** (`Fire Pit 2×`, `Flingomatic 5×`), **% kháng mưa cộng dồn & Mưa Ếch**, **10 công thức y tế/đi biển/sửa đồ** | Tập lửa, mưa bão, sửa đồ bền, ra khơi |
| `16-san-bat-bay-thuan-hoa-va-kinh-te-vua-lon.md` | **Lần dấu chân** (`Voi`/`Cừu Nhầy Ewecus`/`Sói Chúa Varg`), **Bẫy Răng `60` dmg**, **Thuần hóa Bò & 3 Yên Cưỡi**, **bảng đổi vàng Vua Lợn**, vòng lặp **Lồng Chim** | Tập săn, bẫy chó, cưỡi bò, đổi vàng |
| `17-ma-thuat-su-kien-ngau-nhien-va-mua-2.md` | **Công thức Ma thuật** (`Sáo Ngủ`, Gậy Băng/Lửa, Bùa, Đài Cổ), **Tự cháy/Mưa Ếch/Thiên thạch/Rừng hóa đá**, **Người Gác Cổ Đại & Mùa 2** | Tập cao trào cuối & mở Mùa 2 |
| `18-biomes-tai-nguyen-va-sinh-thai.md` | **6 quần xã chính** (`Savanna`, `Deciduous`, `Mosaic`, `Marsh`, `Dragonfly Desert`, `Oasis`), màu nền `PAL`, tài nguyên & hiểm họa | Khi chuyển cảnh sang vùng đất mới |
| `19-am-thuc-hoi-phuc-nang-cao.md` | So sánh món **Bacon & Eggs, Butter Muffin, Spicy Chili, Jellybeans, Thịt Khô nhỏ/lớn** + bảng chọn món theo tình huống | Tập nấu ăn, đánh boss, đi xa |
| `20-my-thuat-chuan-tap-01-02-style-bible.md` | **Style Bible Tập 01–02** (`RadialGradient` shadow, `K.mix` ink-parchment trầm, 4 lớp nét woodcut `hatch`, quy tắc font `=>`/`-`) | Bắt buộc đọc trước khi vẽ đạo cụ mới |
| `21-trang-bi-vu-khi-va-thu-tu-che-tao.md` | **Vũ khí, giáp & toán `durbar`**: DMG/độ bền, luật giáp DST không cộng dồn %, bảng cách nhiệt Đông & kháng mưa Xuân | Khâu 2 (`AGENTS.md`): biên kịch & continuity |
| `22-bang-sfx-acting-va-camera-presets.md` | **Bảng đạo diễn**: 30 SFX offline, preset zoom/pan/shake 9:16, công thức `night_light` theo mùa & checklist diễn xuất 3 nhịp | Khâu 3–5 (`AGENTS.md`): shotlist, acting, audio |
| `episodes.json` | Chỉ mục JSON cấu trúc cho cả 50 tập (Tập 01 → 50) | Script/OpenCode tra nhanh |
| `mechanics.json` | Chỉ mục JSON **số liệu DST chuẩn** (`seasons`, `temperature`, `darkness`, `tools`, `armor`, `kiting`, `crock_pot`, `farming_crops`) | Script/OpenCode tra số `< 9 KB` |
| `crafting_recipes.json` | Chỉ mục JSON **52 công thức chế tạo chuẩn DST** (trạm chế + nguyên liệu chính xác + độ bền/hồi máu) | Tra công thức không bịa số |
| `assets_catalog.json` | Chỉ mục JSON **tự sinh bằng AST** liệt kê **toàn bộ hàm vẽ `pycairo`** trong cả 9 file `04-props/props*.py` (kèm chữ ký tham số & docstring) | Tránh đoán sai tên hàm/tham số |

---

## 3. Bộ lọc chuyển thể bắt buộc: Từ YouTube → Xứ Mực (Vối solo, người mới 100%)

Cả DEWEY và BroNub đều có những yếu tố **KHÔNG được bê nguyên** vào Vối. Dùng nhãn sau để lọc:

| Yếu tố trong video gốc | Xử lý cho Vối (Xứ Mực) |
|---|---|
| **Chế độ Co-op 2 người (DEWEY + Trường TGX)**, hồi sinh bằng Trái Tim Mách Lẻo, tank 2 đánh 1 | **Chuyển thành SOLO.** Mọi sai lầm ngáo ngơ của Trường TGX (đốt rừng, ăn cỏ, lỡ đập tổ nhện, hóa điên khi trăng tròn) biến thành **lỗi bản thân Vối** hoặc **bẫy thiên nhiên / Sổ Tay nhắc**. |
| **Mod / Bug game** (DEWEY Run 1 mod ba lô 45 ô gây xung đột & crash; BroNub "nhân bản thế giới"/rollback để thử boss nhiều lần) | **LOẠI BỎ HOÀN TOÀN.** Vối chỉ có ba lô gốc (`+8 ô` Ba Lô Cỏ, sau này `+12 ô` Ba Lô Da Heo), không có nút save/load, mỗi lần sai phải trả giá bằng Máu / mất đồ / cháy nồi thật. |
| **Nội tại siêu nhân của Wolfgang (150 dmg, đập đá 3 gõ, skill tree) / Wigfrid (giáo + mũ chiến từ phút 0, chỉ ăn thịt) / Woodie (hóa Hải Ly/Ngỗng/Nai)** | **LOẠI BỎ HOÀN TOÀN.** Vối là cậu bé gầy yếu nguyên sơ, ăn được cả rau/quả/thịt, không biến hình, không có đồ khởi đầu. Mọi công thức giáp/vũ khí phải qua **Sổ Tay → Máy Khoa Học / Giả Kim / Ảo Thuật**. |
| **Thói quen đọc wiki / xem YouTube giữa chừng** (vd DEWEY Run 2 biết xây tường chặn Dragonfly ngày 83) | **CHUYỂN QUA SỔ TAY:** Vối luôn phải **thử sai / chạy trốn lần 1**, rồi Sổ Tay mới lật trang hé lộ mẹo/công thức ở lần tái đấu. |
| **Mẹo hay nguyên bản & lỗi sai chân thật** (đốt nhầm nồi, phơi thịt quái, bị ếch trộm đồ, bò đít đỏ rượt, quên ô mùa xuân, húc con ngỗng mẹ trước đàn con, báo con dung nham đốt vườn, nhặt đá nhiệt bỏ tủ lạnh...) | **GIỮ 100%!** Đây chính là linh hồn hài hước + kịch tính khiến khán giả thích Vối. |

---

## 4. Module Code Dùng Chung Đã Dựng Sẵn Cho OpenCode (`Tập 03 → 50`)
- **`04-props/props_dst_lib.py`** — 16 đạo cụ/công trình/món ăn/sinh vật (đã nâng cấp woodcut hatch + bóng mềm `RadialGradient` chuẩn Tập 01–02).
- **`04-props/props_dst_bosses.py`** — 12 boss/sinh vật lớn & công trình cao cấp.
- **`04-props/props_dst_lib2.py`** — 14 đạo cụ/quái/bẫy/boss (`alchemy_engine` dùng chung `_gear` của Tập 02 + piston đồng + đinh tán!).
- **`04-props/props_dst_world.py`** — 10 đạo cụ/quần xã mở rộng chuẩn Tập 01–02: `wormhole`, `pig_head_spike`, `touch_stone`, `petrified_tree`, `salt_stack`, `lureplant`, `scarecrow`, `light_bulb_plant`, `grass_gecko`, `moon_statue`.
- **`04-props/props_dst_gear.py`** — 12 vũ khí, công cụ & trang bị woodcut chuẩn Tập 01–02: `spear`, `hambat`, `tentacle_spike`, `dark_sword`, `lantern`, `miner_hat`, `beefalo_hat`, `umbrella`, `chester_eyebone`, `bug_net`, `fishing_rod`, `hammer`.
- **`04-props/props_dst_world2.py`** — 12 công trình, quần xã & NPC/quái woodcut chuẩn Tập 01–02: `spider_den`, `walrus_camp`, `merm_house`, `cave_entrance`, `grave`, `mini_glacier`, `berry_bush`, `pig_man`, `bunnyman`, `mactusk`, `koalefant`, `clockwork_knight`.
- **`07-render/episode_kit.py`** — `chunk_sub_3_5`/`active_sub_chunk` (phụ đề 3–5 chữ dùng chung) + `so_tay_page(mode=task|warning|recipe|mistake)` (lưu ý dùng `=>` hoặc `-`, tránh ký tự `→`/`−` thiếu glyph trong `BeVietnamPro-Bold.ttf`).
- **`08-am-thanh/mix_utils.py`** — Tiện ích trộn âm chuẩn `-14 LUFS`, `BGM ~40%`, ducking mượt, EBU R128 2-pass & ghi `cue_sheet.json`.
- **`05-bo-canh/bo_canh.py`** — Đã mở rộng `grade()` thêm `full_moon`, `winter`, `spring`, `summer`, `sandstorm`, `cave`, `enlightenment` + 6 hàm thời tiết: `draw_snow`, `draw_rain`, `draw_lightning`, `draw_frost_vignette`, `draw_heat_vignette`, `draw_sandstorm_bands`.
- **`08-am-thanh/sfx_dst_lib.py`** — **30 SFX tự sinh offline** 48 kHz mono (`axe_chop`, `tool_break`, `pickaxe_clang`, `flint_spark`, `sizzle`, `pot_boil_ding`, `frog_slap`, `hammer_smash`, `page_flip`, `pan_flute_lullaby`, `hound_howl`, `thunder_boom`, `shadow_hiss`, `freeze_shiver`, `bee_buzz` + `rock_crumble`, `tree_fall_thud`, `eat_chomp`, `craft_pop`, `equip_clink`, `footstep_grass`, `footstep_snow`, `wind_winter`, `rain_drizzle`, `frog_croak`, `pig_oink`, `beefalo_bellow`, `bearger_roar`, `wormhole_gulp`, `ghost_wail`).
- **`07-render/preflight.py`** — Kiểm tra tự động AST + khóa `PAL` + thuộc tính module + timeline (+ `--smoke`) TRƯỚC KHI đẩy render lên GitHub Actions: `python3 07-render/preflight.py --scene scene_epXX --timeline timeline_epXX --props props_dst_lib.py --smoke`.
- **`07-render/engine.py`** — Đã hỗ trợ tự động ánh xạ `scene_epXX` → `timeline_epXX`.

---

## 5. Quy tắc gắn với `AGENTS.md` và `xu-muc-25d-production/SKILL.md`
- **2 ngày trong game = 1 tập**, thời lượng & số shot linh hoạt (không gò cứng 130s/35 shot).
- **100% original:** Dùng tên **Xứ Mực** khi xuất thoại/phụ đề/thẻ trên màn hình (xem cột *Tên Xứ Mực* trong file `03`), không nhắc tên `Don't Starve`, `Wilson`, `Wolfgang`, `Wigfrid`, `Woodie`, `Terraria`, `Klei`.
- **Luật cứng lửa & bóng tối:** lửa còn → bóng chỉ thò tay rồi rụt (`XÈO!`); chỉ khi lửa tắt bóng mới cắn & trừ Máu.
- **HUD chuẩn Tập 02+:** Đói (`dir="down"`) **< 30% đỏ + `!`**; Máu ≤ 35% đỏ `NGUY HIỂM` (làm tròn LÊN); Mất não / Bị ướt ≥ 72% đỏ + `!`.
- **Nhiệm vụ Sổ Tay:** Ghi **từng công việc cụ thể** (*"Tạo Rìu Đá"*, *"Dựng Nồi Nấu Ăn"*), không ghi chung chung theo ngày.
- **Phụ đề 3–5 chữ/lần** (`_sub_chunk`), nhạc nền ~40% (`BGM_RMS_PRE_DB=-17.5`, `DUCK_MUSIC=0.35`, `DYN_SEP_DB=8.0`), master **−14 LUFS**, peak **≤ −1 dBFS**.
- **Độ bền đạo cụ:** Rìu, cuốc, xẻng, búa, đuốc, đèn lồng, giáp, chày thịt... đều mòn/gãy/thối → **phải chế lại nhiều lần**.
- **Không con trỏ chuột** ở bất kỳ khung hình nào.

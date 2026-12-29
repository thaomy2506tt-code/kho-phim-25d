# BÀN GIAO CHO OPENCODE — TOÀN BỘ KHO DỮ LIỆU & THƯ VIỆN TỪ 14:00 ĐẾN 15:20 (2026-12-29)

> **Trạng thái Git:** Đã push sạch 8 commit (`2515e3f..2101d6a`) lên `origin/main` (repo `kho-phim-25d`).
> **Bắt buộc giữ nguyên:** `AGENTS.md`, `08-am-thanh/cue_sheet.json`, và toàn bộ file gốc Tập 01–02 (`scene_v3.py`, `scene_ep02.py`, `timeline_v3.py`, `timeline_ep02.py`, `props.py`, `props_ep02.py`).
> **Cấm tuyệt đối trong OpenCode:** **KHÔNG mở file ảnh PNG** (dễ gây lỗi `Provider returned error` trên OpenRouter) — hãy tra bản vẽ bằng text trong `09-so-do-ve-pycairo-tu-frame-that.md`, `20-my-thuat-chuan-tap-01-02-style-bible.md` và `assets_catalog.json`.

---

## 1. Tóm tắt 8 commit đã hoàn thành (`2515e3f` => `2101d6a`)

| Commit | Giờ | Nội dung chính |
|---|---|---|
| `2515e3f` | 14:44 | Kho `01-y-tuong/dst-kb/` gốc (18 file từ **DEWEY + BroNub**, bỏ hẳn Cá Khô): `01`..`15`, `README.md`, `episodes.json` (50 tập), `mechanics.json`, cập nhật `01-y-tuong/dst-100-ngay-phan-tich.md`. |
| `48c740a` | 14:46 | Thêm `16` (săn/bẫy/thuần hóa/Vua Lợn), `17` (ma thuật/sự kiện/mùa 2), `crafting_recipes.json` (52 công thức đã kiểm chứng wiki). |
| `212f05f` | 14:50 | `04-props/props_dst_lib.py`, mở rộng `05-bo-canh/bo_canh.py` (grade mùa + 6 FX thời tiết), `08-am-thanh/sfx_dst_lib.py` (15 SFX đầu), `07-render/preflight.py`, `07-render/engine.py` tự map `scene_epXX` => `timeline_epXX`. |
| `7e817df` | 14:52 | `04-props/props_dst_bosses.py` (12 boss/sinh vật lớn & công trình cao cấp). |
| `8a87c38` | 15:04 | `04-props/props_dst_lib2.py` (14 đạo cụ/quái/bẫy/boss), `07-render/episode_kit.py`, `08-am-thanh/mix_utils.py`, `.github/workflows/render-v3.yml` hỗ trợ động mọi `scene_epXX`. |
| `9a2caf3` | 15:08 | `04-props/props_dst_world.py` (10 đạo cụ quần xã woodcut), thêm `18` (6 biomes), `19` (ẩm thực nâng cao), `20` (Style Bible Ep01–02). |
| `c4d686d` | 15:15 | Nâng cấp toàn bộ `props_dst_lib.py`, `props_dst_bosses.py`, `props_dst_lib2.py` sang đúng chất **mực khắc gỗ giấy da Ep01–02** (đã QA PNG & sửa lỗi hatch/bố cục). |
| `2101d6a` | 15:20 | `04-props/props_dst_gear.py` (12 vũ khí/công cụ/trang bị), `04-props/props_dst_world2.py` (12 công trình/quần xã/NPC), +15 SFX (`sfx_dst_lib.py` => **30 SFX**), `21` (vũ khí/giáp/durbar), `22` (30 SFX/acting/camera), `assets_catalog.json` (**126 hàm / 9 module**). |

---

## 2. Bản đồ tài nguyên sẵn dùng (CHỈ đọc đúng file cần!)

### A. Dữ liệu & Luật Đạo diễn (`01-y-tuong/dst-kb/` — 27 file, ~392 KB)
- `README.md` — mục lục tổng + bộ lọc chuyển thể Vối solo.
- `episodes.json` — tra `"ep": XX` (mốc 2 ngày, nhiệm vụ, biến cố, quái, `pack_file`).
- `04`..`08` — hồ sơ lộ trình chi tiết Tập 01–50 theo mùa (Thu / Đông / Xuân / Hè / Thu 2 & Boss).
- `mechanics.json` — số liệu DST chuẩn (4 mùa, nhiệt độ, bóng tối, độ bền, kiting 11 quái + 8 boss, Nồi Nấu Ăn).
- `crafting_recipes.json` — 52 công thức chế tạo chuẩn wiki (`Booster Shot`, `Pan Flute`, `Log Suit 315 HP`, v.v. đã sửa lỗi!).
- `assets_catalog.json` — **tra tên hàm + tham số + docstring của 126 hàm vẽ** trong 9 file `04-props/props*.py` (KHÔNG đoán mò).
- `09-so-do-ve-pycairo-tu-frame-that.md` — bản vẽ chữ từ 75 frame YouTube thật.
- `20-my-thuat-chuan-tap-01-02-style-bible.md` — ADN vẽ mực khắc gỗ (`RadialGradient`, `K.mix` trầm, `hatch spacing 3.8–6.0`, **font dùng `=>` và `-` thay vì `→`/`−`**).
- `21-trang-bi-vu-khi-va-thu-tu-che-tao.md` — DMG/durbar, luật giáp DST không cộng dồn %, cách nhiệt Đông & kháng mưa Xuân.
- `22-bang-sfx-acting-va-camera-presets.md` — bản đồ 30 SFX, preset zoom/pan/shake 9:16, công thức `night_light` theo mùa, checklist diễn xuất 3 nhịp.

### B. Module Code Dùng Chung (`Tập 03 => 50`)
- **Đạo cụ & Sinh vật (đã chuẩn woodcut Ep01–02, zero lỗi `preflight.py`):**
  - `04-props/props_dst_lib.py` (fire_pit, crock_pot, ice_box, drying_rack, birdcage, tent, pig_house, beehive, thermal_stone, dish_icon, log_suit, football_helmet, eyebrella, pan_flute, lightning_rod, farm_plot, chester, beefalo, hound).
  - `04-props/props_dst_bosses.py` (werepig, tallbird, spider_mob, treeguard, deerclops, moose_goose, mosling_tornado, dragonfly, eye_of_terror, sailboat, ice_flingomatic, shadow_manipulator, scaled_furnace).
  - `04-props/props_dst_lib2.py` (stagehand, pig_king, gobbler, killer_bee, tentacle, merm, clockwork_rook, alchemy_engine, salt_box, trap_icon, bearger, antlion, klaus, bee_queen). *(Lưu ý: `alchemy_engine` import `props_ep02._gear`, giữ `04-props/` trong `sys.path`.)*
  - `04-props/props_dst_world.py` (wormhole, pig_head_spike, touch_stone, petrified_tree, salt_stack, lureplant, scarecrow, light_bulb_plant, grass_gecko, moon_statue).
  - `04-props/props_dst_gear.py` (spear, hambat, tentacle_spike, dark_sword, lantern, miner_hat, beefalo_hat, umbrella, chester_eyebone, bug_net, fishing_rod, hammer).
  - `04-props/props_dst_world2.py` (spider_den, walrus_camp, merm_house, cave_entrance, grave, mini_glacier, berry_bush, pig_man, bunnyman, mactusk, koalefant, clockwork_knight).
- **Bối cảnh & Thời tiết:** `05-bo-canh/bo_canh.py` — `grade()` thêm `full_moon`, `winter`, `spring`, `summer`, `sandstorm`, `cave`, `enlightenment`; thêm `draw_snow`, `draw_rain`, `draw_lightning`, `draw_frost_vignette`, `draw_heat_vignette`, `draw_sandstorm_bands`.
- **Phụ đề & Sổ Tay:** `07-render/episode_kit.py` — `chunk_sub_3_5`, `active_sub_chunk`, `so_tay_page(mode=task|warning|recipe|mistake)`.
- **Âm thanh (offline 100%, không cần SciPy):**
  - `08-am-thanh/sfx_dst_lib.py` — **30/30 SFX OK** (`48 kHz mono float32`, `finite=True`, peak `0.62..0.88`).
  - `08-am-thanh/mix_utils.py` — `load_pcm_mono`, `place_mono`, `set_rms_db`, `duck_envelope`, `write_wav_stereo`, `loudnorm_two_pass`, `save_cue_sheet` (chuẩn `-14 LUFS`, `BGM ~40%`).
- **Kiểm tra & Render CI:**
  - `07-render/preflight.py` — AST + khóa `inkcore.PAL` + attr + timeline (+ `--smoke`).
  - `07-render/engine.py` — tự resolve `scene_epXX` => `timeline_epXX`.
  - `.github/workflows/render-v3.yml` — nhận động mọi `scene_epXX` & `build_mix_epXX.py`.

---

## 3. Quy trình 3 bước tiết kiệm token cho OpenCode khi dựng Tập `XX`

1. **Đọc đúng file cần:** `AGENTS.md` + `skills/xu-muc-25d-production/SKILL.md` => tra `"ep": XX` trong `episodes.json` => mở đúng `pack_file` (`04`..`08`) => tra hàm vẽ trong `assets_catalog.json` + công thức trong `crafting_recipes.json` + luật số trong `21`/`22`.
2. **Viết code theo chuẩn:** dùng lại hàm trong `props_dst_*.py`, `bo_canh.py`, `episode_kit.py`, `sfx_dst_lib.py`, `mix_utils.py`; nếu vẽ mới phải theo đúng `20-my-thuat-chuan-tap-01-02-style-bible.md`. Dùng `=>` và `-` ASCII trong text trên màn hình.
3. **Kiểm tra trước khi push/render CI:**
```bash
cd /data/user/0/ai.antigem/files/home/projects/antigravity-repos/kho-phim-25d
python3 07-render/preflight.py --scene scene_epXX --timeline timeline_epXX --props props_dst_lib.py props_dst_bosses.py props_dst_lib2.py props_dst_world.py props_dst_gear.py props_dst_world2.py --smoke
python3 08-am-thanh/sfx_dst_lib.py
```
Sau khi `preflight.py` báo `PREFLIGHT OK!`, commit `tts_cache/*.mp3` + code => `git push origin main` => `gh workflow run render-v3.yml`.

---

## 4. CHUẨN RA PHIM BẮT BUỘC: NGANG TẦM TẬP 01–02 (chủ xưởng chốt 2026-12-29)

> Mọi tập `03 => 50` phải đạt đúng chuẩn Tập 01–02 (`scene_ep02.py` là mẫu tham chiếu đầy đủ nhất). Không được hạ chuẩn để "cho nhanh".

**A. Cấu trúc & kịch bản**
- Đủ vòng cung: Hook 0–2.5s => bỡ ngỡ => nguy/cao trào => Sổ Tay lật trang hướng dẫn => tự tay làm được; nhịp khác tập trước (không lặp công thức).
- `STAT_TABLE` khớp timeline từng giây: Đói < 30% đỏ + `!` (từ Tập 02), Máu ≤ 35% NGUY HIỂM / ≤ 60% yếu (làm tròn LÊN), Mất não & Bị ướt ≥ 72% đỏ + `!`.
- Luật cứng lửa/bóng tối: lửa còn => bóng chỉ thò rồi rụt (`XÈO!`); chỉ khi lửa tắt bóng mới cắn, Máu mới tụt.
- HUD `durbar` công cụ/đuốc giảm đúng lúc, gãy/cạn đúng mốc, chế lại đúng công thức trong `crafting_recipes.json`.

**B. Hình ảnh & đồ họa (bám `20-my-thuat-chuan-tap-01-02-style-bible.md`)**
- Dùng lại `props_dst_*.py` / `bo_canh.py`; vẽ mới phải cùng nét woodcut, cùng bảng màu `inkcore.PAL`, cùng tỉ lệ nhân vật/góc máy 9:16.
- Z-order chuẩn (hậu cảnh < đạo cụ < nhân vật < hiệu ứng sáng < chữ/HUD < overlay tối); `night_light` gọi SAU khi vẽ nhân vật/đạo cụ cần tối, TRƯỚC lớp glow/chữ cần sáng.
- Tay cầm công cụ khớp ngón (`_grip_fingers`/`_skewers_in_hand` kiểu Tập 02): không lơ lửng, không xuyên tay, không lệch khi nhân vật đổi pose.
- `phase_at_epXX` phải khớp bảng ngày/chạng/đêm của kịch bản; grade mùa + 6 FX thời tiết đúng nguồn `bo_canh.py`.
- Text màn hình chỉ dùng ASCII (`=>`, `-`); không mở PNG bằng tool Read (kiểm ảnh bằng Python/PIL hoặc smoke test).
- Không con trỏ chuột, không nhân vật/chữ đè nhau, chừa khoảng thở phụ đề 3–5 chữ và vùng HUD.

**C. Âm thanh & nhịp cắt**
- TTS đo thật bằng FFmpeg, timeline là nguồn sự thật duy nhất; mọi mốc SFX/foley trong `build_mix_epXX.py` khớp timeline và hành động hình.
- Dùng `sfx_dst_lib.py` (30 SFX offline) + `mix_utils.py`: master 48 kHz stereo, **−14 LUFS**, true peak ≤ −1 dBFS, BGM ~40%.
- Cue sheet đầy đủ, khoảng lặng đắt giá; không nhạc nền lấn thoại.

**D. QA & xuất phim (bắt buộc đủ các bước mới được trình duyệt)**
1. `preflight.py ... --smoke` báo `PREFLIGHT OK!` (0 lỗi AST/PAL/attr/timeline/frame).
2. Smoke-test toàn bộ timeline (hoặc tối thiểu mọi shot) ra PNG thật, đọc kích thước/độ phân giải 1080x1920, không frame đen/trùng bất thường.
3. Mix local đạt loudness chuẩn (`master.wav` −14 LUFS ±0.5).
4. Tự soi 5 câu hỏi Khâu 6 trong `AGENTS.md` trước khi trình chủ xưởng.
5. Chỉ ghi vào `09-kho-phim/` sau khi chủ xưởng duyệt (approval gate); render full đẩy GitHub Actions `render-v3.yml`.
6. Sau khi CI xong: tải MP4, kiểm 1080x1920 + thời lượng + dung lượng, rồi lưu vào `/storage/emulated/0/phim don't starve together/` (quy tắc global).

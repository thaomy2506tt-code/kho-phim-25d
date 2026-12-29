# STYLE BIBLE MỸ THUẬT — CHUẨN TẬP 01 & TẬP 02 (`WOODCUT INK & PARCHMENT`)

> **Luật cứng bắt buộc cho OpenCode khi vẽ MỌI đạo cụ/sinh vật mới:** KHÔNG vẽ hình hoạt hình phẳng 1 màu sáng bệt! Mọi vật thể trong `kho-phim-25d` phải bám đúng ADN của `04-props/props.py` và `04-props/props_ep02.py` (`science_machine`, `pine_tree`).

---

## 1. Bóng tiếp đất mềm (`RadialGradient`), KHÔNG dùng elip xám cứng
```python
def _rad_shadow(ctx, x, y, rx, ry, a=0.22):
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, ry / max(1e-3, rx))
    g = cairo.RadialGradient(0, 0, 0, 0, 0, rx)
    g.add_color_stop_rgba(0, 0.09, 0.08, 0.07, a)
    g.add_color_stop_rgba(0.68, 0.09, 0.08, 0.07, a * 0.52)
    g.add_color_stop_rgba(1, 0.09, 0.08, 0.07, 0.0)
    ctx.new_path(); ctx.arc(0, 0, rx, 0, math.tau); ctx.set_source(g); ctx.fill(); ctx.restore()
```

## 2. Quy tắc pha màu giấy da mực trầm (`Desaturated Ink-Parchment`)
Tránh dùng trực tiếp màu tươi gắt cho diện tích lớn. Luôn **pha trầm xuống** với `ink`, `ink_fade`, hoặc `paper_sh`:
- **Gỗ thân / ván:** `K.mix("umber", "umber_dk", 0.28)` · tối: `K.mix("umber_dk", "ink", 0.30)` · sáng: `K.mix("umber_lt", "paper_dk", 0.20)`
- **Sắt / đá / kim loại:** `K.mix("ink_fade", "ink", 0.38)` · sáng: `K.mix("paper_sh", "ink_fade", 0.35)`
- **Lá / rêu / rừng:** `K.mix("sage_dk", "ink", 0.42)` · sáng: `K.mix("sage", "ink", 0.35)`
- **Đồng / vàng cổ:** `K.mix("umber_lt", "fire", 0.42)` · tối: `K.mix("umber", "fire_dk", 0.34)`
- **Chỉ giữ rực đúng 2 màu nhấn:** **Cam lửa** (`fire` / `fire_lt`) và **Đỏ báo động** (`red`).

## 3. Quy tắc 4 lớp nét cho MỌI khối vật thể
1. **Nền chính (`shape`)**: viền mực `2.0–3.2px`, `amp=0.4–1.0` (chỉ tăng `3.4–4.0` cho boss khổng lồ).
2. **Mảng gạch bóng woodcut (`hatch`)**:
   - Đổ bóng mặt khuất (thường bên trái/dưới) bằng `spacing=3.8..6.8`, `width=0.9..1.4`, `alpha=0.42..0.72`!
   - Vân gỗ dọc `angle=86`, nứt vỏ `angle=-8..10`, rãnh đá `angle=42..62`.
3. **Highlight mép trên-phải (`fill_shape` / `brush` mảnh)**: dải sáng `paper_lt` / `wood_lt` / `iron_lt` dày `0.9–1.4px`, `alpha=0.55–0.85`.
4. **Chi tiết cơ khí / hữu cơ nhỏ**: đinh tán (chấm sáng `iron_lt` + chấm bóng `ink` lệch `+0.35px`), vết nứt ngắn, rễ bám đất, đường ghép ván gỗ, mắt/móng có viền mực.

## 4. Quy tắc Font tiếng Việt (tránh hở ô!)
- `BeVietnamPro-Bold.ttf` **thiếu glyph `→` và `−`**, nên luôn dùng `=>` và dấu `-` ASCII trong text vẽ trên màn hình!

# -*- coding: utf-8 -*-
"""inkcore — lõi vẽ nét mực / giấy da cho xưởng KHO PHIM 2.5D (Xứ Mực).
Toàn bộ hình ảnh vẽ bằng code: pycairo (vector) + numpy (giấy) + PIL (chữ tiếng Việt).
"""
import cairo, math, random, os, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache

W, H = 1080, 1920
FPS = 30

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT_DIR = os.path.join(HERE, "fonts")
CACHE_DIR = os.path.join(HERE, "cache")
os.makedirs(CACHE_DIR, exist_ok=True)

FONT_GOTH = os.path.join(FONT_DIR, "GrenzeGotisch.ttf")
FONT_HAND = os.path.join(FONT_DIR, "DancingScript.ttf")
FONT_HAND2 = os.path.join(FONT_DIR, "PatrickHand.ttf")
FONT_SANS = os.path.join(FONT_DIR, "BeVietnamPro-Bold.ttf")
FONT_BLACK = os.path.join(FONT_DIR, "BeVietnamPro-Black.ttf")
FONT_SERIF = os.path.join(FONT_DIR, "PlayfairDisplay.ttf")

PAL = {
    "paper":     (0.937, 0.890, 0.784),
    "paper_lt":  (0.972, 0.940, 0.860),
    "paper_dk":  (0.862, 0.800, 0.662),
    "paper_sh":  (0.780, 0.700, 0.550),
    "ink":       (0.095, 0.082, 0.070),
    "ink_soft":  (0.175, 0.150, 0.125),
    "ink_fade":  (0.350, 0.300, 0.250),
    "ink_mist":  (0.520, 0.470, 0.400),
    "umber":     (0.510, 0.385, 0.245),
    "umber_dk":  (0.345, 0.255, 0.170),
    "umber_lt":  (0.670, 0.540, 0.365),
    "cream":     (0.950, 0.910, 0.820),
    "skin":      (0.925, 0.850, 0.720),
    "skin_sh":   (0.800, 0.690, 0.540),
    "fire":      (0.975, 0.560, 0.150),
    "fire_lt":   (1.000, 0.790, 0.330),
    "fire_dk":   (0.840, 0.310, 0.095),
    "red":       (0.740, 0.215, 0.150),
    "red_dk":    (0.520, 0.140, 0.095),
    "sage":      (0.640, 0.630, 0.490),
    "sage_dk":   (0.470, 0.470, 0.350),
    "dusk":      (0.360, 0.300, 0.420),
    "dusk_dk":   (0.200, 0.170, 0.270),
    "night":     (0.095, 0.085, 0.130),
    "white":     (0.985, 0.965, 0.920),
}

def col(name_or_tuple, a=1.0):
    c = PAL[name_or_tuple] if isinstance(name_or_tuple, str) else name_or_tuple
    return (c[0], c[1], c[2], a)

def mix(c1, c2, t):
    c1 = PAL[c1] if isinstance(c1, str) else c1
    c2 = PAL[c2] if isinstance(c2, str) else c2
    return (c1[0] + (c2[0] - c1[0]) * t, c1[1] + (c2[1] - c1[1]) * t, c1[2] + (c2[2] - c1[2]) * t)

# ---------------------------------------------------------------- noise helpers
def h01(*args):
    """deterministic hash -> [0,1)"""
    s = "|".join(str(a) for a in args).encode()
    h = hashlib.md5(s).digest()
    return int.from_bytes(h[:4], "big") / 4294967296.0

def noise1d(n, seed=0, smooth=2):
    r = random.Random(seed)
    v = [r.uniform(-1, 1) for _ in range(n)]
    for _ in range(smooth):
        v = [v[0]] + [(v[i - 1] + 2 * v[i] + v[i + 1]) * 0.25 for i in range(1, n - 1)] + [v[-1]]
    return v

def _lerp(a, b, t):
    return a + (b - a) * t

# ---------------------------------------------------------------- geometry
def dist(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])

def resample(pts, spacing=4.0, closed=False):
    if closed:
        pts = list(pts) + [pts[0]]
    out = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        d = dist(a, b)
        n = max(1, int(d / spacing))
        for k in range(n):
            t = k / n
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    if closed:
        out.append(out[0])
    else:
        out.append(pts[-1])
    return out

def rotate_pts(pts, ang, origin=(0, 0)):
    c, s = math.cos(ang), math.sin(ang)
    ox, oy = origin
    return [(ox + (x - ox) * c - (y - oy) * s, oy + (x - ox) * s + (y - oy) * c) for x, y in pts]

def wobbly(pts, amp=1.2, seed=0, spacing=5.0, closed=False, smooth=2):
    """Hand-drawn jitter: resample then displace along normals with smooth noise."""
    rs = resample(pts, spacing, closed)
    n = len(rs)
    if n < 3 or amp <= 0:
        return rs
    nx = noise1d(n, seed * 7919 + 13, smooth)
    ny = noise1d(n, seed * 7919 + 57, smooth)
    out = []
    for i, (x, y) in enumerate(rs):
        w = 1.0
        if not closed and (i == 0 or i == n - 1):
            w = 0.35
        out.append((x + nx[i] * amp * w, y + ny[i] * amp * w))
    if closed:
        out[-1] = out[0]
    return out

def catmull_path(ctx, pts, closed=False, tension=0.5):
    """Smooth path through points (Catmull-Rom -> cubic bezier)."""
    n = len(pts)
    if n < 3:
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        return
    def pt(i):
        if closed:
            return pts[i % n]
        return pts[max(0, min(n - 1, i))]
    ctx.move_to(*pts[0])
    segs = n if closed else n - 1
    for i in range(segs):
        p0, p1, p2, p3 = pt(i - 1), pt(i), pt(i + 1), pt(i + 2)
        k = tension / 3.0 * 2.0
        c1 = (p1[0] + (p2[0] - p0[0]) * k / 2, p1[1] + (p2[1] - p0[1]) * k / 2)
        c2 = (p2[0] - (p3[0] - p1[0]) * k / 2, p2[1] - (p3[1] - p1[1]) * k / 2)
        ctx.curve_to(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])
    if closed:
        ctx.close_path()

def poly_path(ctx, pts, closed=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if closed:
        ctx.close_path()

# ---------------------------------------------------------------- ink primitives
def fill_shape(ctx, pts, color, seed=0, amp=0.9, closed=True, alpha=1.0, smooth=True, spacing=6.0):
    """Fill a hand-drawn closed shape."""
    wp = wobbly(pts, amp, seed, spacing, closed=True)
    ctx.new_path()
    if smooth:
        catmull_path(ctx, wp, closed=True)
    else:
        poly_path(ctx, wp, closed=True)
    ctx.set_source_rgba(*col(color, alpha))
    ctx.fill()

def brush(ctx, pts, width=3.0, color="ink", seed=0, amp=0.9, closed=False,
          overlap=0.0, alpha=1.0, taper_start=0.55, taper_end=0.55, var=0.30, spacing=None, pass2=True):
    """Hand-inked brush stroke with variable width & tapered ends (filled outline)."""
    if spacing is None:
        spacing = max(2.5, min(6.0, width * 1.1))
    wp = wobbly(pts, amp, seed, spacing, closed=closed)
    n = len(wp)
    if n < 2:
        return
    # width noise
    wn = noise1d(n, seed * 131 + 7, 1)
    widths = []
    for i in range(n):
        t = i / (n - 1)
        tp = 1.0
        if not closed:
            if taper_start > 0:
                tp *= taper_start + (1 - taper_start) * min(1.0, t / 0.14) ** 0.7
            if taper_end > 0:
                tp *= taper_end + (1 - taper_end) * min(1.0, (1 - t) / 0.14) ** 0.7
        widths.append(width * tp * (1.0 + var * wn[i]))
    # normals
    left, right = [], []
    for i in range(n):
        if closed:
            a, b = wp[(i - 1) % (n - 1)], wp[(i + 1) % (n - 1)]
        else:
            a, b = wp[max(0, i - 1)], wp[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        hw = widths[i] * 0.5
        left.append((wp[i][0] + nx * hw, wp[i][1] + ny * hw))
        right.append((wp[i][0] - nx * hw, wp[i][1] - ny * hw))
    ctx.new_path()
    if closed:
        poly_path(ctx, left + right[::-1], closed=True)
    else:
        poly_path(ctx, left + right[::-1], closed=True)
    ctx.set_source_rgba(*col(color, alpha))
    ctx.fill()
    # round caps
    if not closed:
        for p, w in ((wp[0], widths[0]), (wp[-1], widths[-1])):
            ctx.new_path()
            ctx.arc(p[0], p[1], w * 0.5, 0, math.tau)
            ctx.fill()
    if pass2 and width >= 2.2:
        # second lighter pass — dry brush texture line
        ctx.new_path()
        catmull_path(ctx, wobbly(pts, amp * 1.5, seed + 91, spacing * 1.3, closed=closed), closed=closed)
        ctx.set_source_rgba(*col(color, alpha * 0.55))
        ctx.set_line_width(width * 0.28)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()

def outline(ctx, pts, width=3.0, color="ink", seed=0, amp=0.8, closed=True, alpha=1.0, smooth=True, double=True, spacing=6.0):
    """Hand-inked outline of a shape (filled with brush, no fill)."""
    if double:
        brush(ctx, pts, width=width, color=color, seed=seed, amp=amp, closed=closed, alpha=alpha,
              taper_start=0.0 if closed else 0.55, taper_end=0.0 if closed else 0.55, pass2=False, spacing=spacing)
        if closed and smooth:
            # slight inner second pass for sketchy look
            brush(ctx, pts, width=width * 0.45, color=color, seed=seed + 31, amp=amp * 1.6, closed=closed, alpha=alpha * 0.7,
                  taper_start=0.0, taper_end=0.0, pass2=False, spacing=spacing)
    else:
        wp = wobbly(pts, amp, seed, spacing, closed=closed)
        ctx.new_path()
        if smooth:
            catmull_path(ctx, wp, closed=closed)
        else:
            poly_path(ctx, wp, closed=closed)
        ctx.set_source_rgba(*col(color, alpha))
        ctx.set_line_width(width)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()

def shape(ctx, pts, fill_color, line_color="ink", line_w=3.0, seed=0, amp=0.9, alpha=1.0,
          fill_alpha=1.0, line_alpha=1.0, smooth=True):
    """Fill + hand-drawn outline."""
    if fill_color is not None:
        fill_shape(ctx, pts, fill_color, seed=seed, amp=amp, alpha=fill_alpha, smooth=smooth)
    if line_color is not None and line_w > 0:
        outline(ctx, pts, line_w, line_color, seed=seed + 17, amp=amp, closed=True, alpha=line_alpha, smooth=smooth)

def hatch(ctx, clip_pts, angle=45, spacing=7.0, width=1.8, color="ink", seed=0, alpha=0.8, amp=0.6, smooth=True, margin=30.0, cross=False):
    """Hatching lines clipped inside clip_pts (hand-drawn feel)."""
    ctx.save()
    ctx.new_path()
    wp = wobbly(clip_pts, amp * 0.5, seed + 5, 7.0, closed=True)
    if smooth:
        catmull_path(ctx, wp, closed=True)
    else:
        poly_path(ctx, wp, closed=True)
    ctx.clip()
    xs = [p[0] for p in clip_pts]; ys = [p[1] for p in clip_pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    R = math.hypot(max(xs) - min(xs), max(ys) - min(ys)) / 2 + margin
    for pass_i in range(2 if cross else 1):
        a = math.radians(angle + (75 if pass_i else 0) + (h01(seed, pass_i, "ha") - 0.5) * 8)
        dx, dy = math.cos(a), math.sin(a)
        nx, ny = -dy, dx
        n_lines = int(2 * R / spacing) + 1
        for k in range(n_lines):
            off = -R + k * spacing + (h01(seed, k, pass_i, "o") - 0.5) * spacing * 0.5
            j1 = (h01(seed, k, pass_i, "j1") - 0.5) * 5
            j2 = (h01(seed, k, pass_i, "j2") - 0.5) * 5
            L = R + (h01(seed, k, pass_i, "l") - 0.5) * 30
            p1 = (cx + nx * off - dx * L + nx * j1, cy + ny * off - dy * L + ny * j1)
            p2 = (cx + nx * off + dx * L + nx * j2, cy + ny * off + dy * L + ny * j2)
            brush(ctx, [p1, p2], width=width * (0.7 + 0.5 * h01(seed, k, "w")), color=color, seed=seed * 3 + k + pass_i * 100,
                  amp=amp, alpha=alpha * (0.65 + 0.35 * h01(seed, k, "a")), taper_start=0.3, taper_end=0.3, pass2=False, spacing=10)
    ctx.restore()

def blob(ctx, cx, cy, r, color, seed=0, amp=None, points=10, alpha=1.0, sx=1.0, sy=1.0):
    """Irregular ink blob / circle-ish shape."""
    if amp is None:
        amp = r * 0.10
    pts = []
    for i in range(points):
        a = i / points * math.tau
        rr = r * (1 + (h01(seed, i, "b") - 0.5) * 0.22)
        pts.append((cx + math.cos(a) * rr * sx, cy + math.sin(a) * rr * sy))
    wp = wobbly(pts, amp, seed, spacing=max(2.0, r * 0.15), closed=True, smooth=1)
    ctx.new_path()
    catmull_path(ctx, wp, closed=True)
    ctx.set_source_rgba(*col(color, alpha))
    ctx.fill()

def splatter(ctx, cx, cy, r, color="ink", seed=0, n=12, alpha=1.0, rmin=0.15, rmax=0.6):
    for i in range(n):
        a = h01(seed, i, "sa") * math.tau
        d = r * (0.3 + 0.7 * h01(seed, i, "sd"))
        rr = r * _lerp(rmin, rmax, h01(seed, i, "sr")) * (0.6 + 0.4 * (1 - d / (r + 1e-6)))
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
        blob(ctx, x, y, max(0.6, rr), color, seed=seed * 13 + i, points=7, alpha=alpha)

def glow(ctx, cx, cy, r, color="fire_lt", alpha=0.55, additive=True):
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, max(1.0, r))
    c = PAL[color] if isinstance(color, str) else color
    g.add_color_stop_rgba(0.0, c[0], c[1], c[2], alpha)
    g.add_color_stop_rgba(0.45, c[0], c[1], c[2], alpha * 0.42)
    g.add_color_stop_rgba(1.0, c[0], c[1], c[2], 0.0)
    ctx.save()
    if additive:
        ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.set_source(g)
    ctx.new_path()
    ctx.arc(cx, cy, max(1.0, r), 0, math.tau)
    ctx.fill()
    ctx.restore()

_KEEP_BUFS = []
# ---------------------------------------------------------------- text (PIL masks)
@lru_cache(maxsize=1024)
def _text_mask(text, font_path, size, wght, spacing, stroke):
    font = ImageFont.truetype(font_path, int(round(size)))
    if wght:
        try:
            font.set_variation_by_axes([wght])
        except Exception:
            pass
    pad = int(size * 0.35) + stroke + 4
    # measure
    if spacing:
        widths = []
        for ch in text:
            bb = font.getbbox(ch)
            widths.append(font.getlength(ch))
        tw = int(sum(widths) + spacing * max(0, len(text) - 1)) + 2
        bb = font.getbbox(text)
        asc, desc = bb[1], bb[3]
        th = asc + desc
        img = Image.new("L", (tw + pad * 2, th + pad * 2 + stroke * 2), 0)
        d = ImageDraw.Draw(img)
        x = pad
        for ch, w in zip(text, widths):
            d.text((x, pad - asc + stroke), ch, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
            x += w + spacing
    else:
        bb = font.getbbox(text, stroke_width=stroke)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        img = Image.new("L", (tw + pad * 2, th + pad * 2), 0)
        d = ImageDraw.Draw(img)
        d.text((pad - bb[0], pad - bb[1]), text, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
    w, h = img.size
    data = img.tobytes()
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, w)
    buf = bytearray(stride * h)
    for y in range(h):
        buf[y * stride:y * stride + w] = data[y * w:(y + 1) * w]
    surf = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_A8, w, h, stride)
    _KEEP_BUFS.append(buf)
    # metrics: baseline offset from top of bbox
    bb = font.getbbox(text)
    return surf, w, h, pad, bb

def text_width(text, font_path, size, wght=None, spacing=0):
    surf, w, h, pad, bb = _text_mask(text, font_path, size, wght, spacing, 0)
    return w - pad * 2

def draw_text(ctx, text, x, y, font=FONT_HAND, size=48, color="ink", anchor="lt", alpha=1.0,
              wght=None, spacing=0, rot=0.0, stroke=0, scale=1.0, jitter=0.0, seed=0):
    """Draw text using PIL-rendered mask. anchor: l/c/r + t/m/b (bbox based)."""
    if not text:
        return 0
    surf, w, h, pad, bb = _text_mask(text, font, int(round(size)), wght, spacing, stroke)
    tw, th = w - pad * 2, h - pad * 2
    ax = {"l": 0.0, "c": 0.5, "r": 1.0}[anchor[0]]
    ay = {"t": 0.0, "m": 0.5, "b": 1.0}[anchor[1]]
    ox, oy = -tw * ax, -th * ay
    ctx.save()
    ctx.translate(x, y)
    if rot:
        ctx.rotate(rot)
    if scale != 1.0:
        ctx.scale(scale, scale)
    ctx.set_source_rgba(*col(color, alpha))
    if jitter > 0:
        # per-glyph wobble
        cx = ox
        for i, ch in enumerate(text):
            s2, w2, h2, p2, bb2 = _text_mask(ch, font, int(round(size)), wght, 0, stroke)
            cw = font_glyph_adv(ch, font, size, wght)
            dx = (h01(seed, i, "tx") - 0.5) * jitter * 2
            dy = (h01(seed, i, "ty") - 0.5) * jitter * 2
            ctx.set_source_rgba(*col(color, alpha))
            ctx.mask_surface(s2, cx - p2 + dx, -th * ay - p2 + dy)
            cx += cw + spacing
    else:
        ctx.mask_surface(surf, ox - pad, oy - pad)
    ctx.restore()
    return tw

@lru_cache(maxsize=4096)
def font_glyph_adv(ch, font_path, size, wght=None):
    f = ImageFont.truetype(font_path, int(round(size)))
    if wght:
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f.getlength(ch)

def draw_text_outline(ctx, text, x, y, font=FONT_HAND, size=48, color="ink", outline_color="paper_lt", outline_w=6,
                      anchor="lt", alpha=1.0, wght=None, spacing=0, rot=0.0, scale=1.0, jitter=0.0, seed=0):
    draw_text(ctx, text, x, y, font, size, outline_color, anchor, alpha, wght, spacing, rot, stroke=int(outline_w), scale=scale, jitter=0, seed=seed)
    draw_text(ctx, text, x, y, font, size, color, anchor, alpha, wght, spacing, rot, stroke=0, scale=scale, jitter=jitter, seed=seed)

# ---------------------------------------------------------------- paper texture
@lru_cache(maxsize=4)
def paper_texture(w=W, h=H, seed=7, strength=1.0):
    """Returns cairo RGB24 surface with multiply map (paper grain, fibers, stains, vignette)."""
    path = os.path.join(CACHE_DIR, f"paper_{w}x{h}_{seed}_{strength}.png")
    if os.path.exists(path):
        img = Image.open(path).convert("RGB")
    else:
        rng = np.random.default_rng(seed)
        # fine grain
        g = rng.normal(0, 1, (h // 2, w // 2)).astype(np.float32)
        g = np.asarray(Image.fromarray(((g - g.min()) / (g.max() - g.min()) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), dtype=np.float32) / 255.0 - 0.5
        # blotches (low frequency)
        low = rng.normal(0, 1, (h // 96, w // 96)).astype(np.float32)
        low = np.asarray(Image.fromarray(((low - low.min()) / (low.max() - low.min()) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), dtype=np.float32) / 255.0 - 0.5
        mid = rng.normal(0, 1, (h // 20, w // 20)).astype(np.float32)
        mid = np.asarray(Image.fromarray(((mid - mid.min()) / (mid.max() - mid.min()) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), dtype=np.float32) / 255.0 - 0.5
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx = (xx / w - 0.5) * 2; ny = (yy / h - 0.5) * 2
        vig = 1.0 - 0.10 * np.clip((nx * nx * 0.55 + ny * ny * 0.45), 0, 1.5) ** 1.3
        m = 0.955 + (g * 0.055 + low * 0.07 + mid * 0.035) * strength
        m = np.clip(m * vig, 0.55, 1.0)
        rgb = np.stack([m * 1.0, m * 0.985, m * 0.955], axis=-1)
        arr = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
        img = Image.fromarray(arr, "RGB")
        # fibers
        d = ImageDraw.Draw(img)
        r = random.Random(seed)
        for _ in range(int(140 * strength)):
            x0, y0 = r.uniform(0, w), r.uniform(0, h)
            a = r.uniform(0, math.tau); L = r.uniform(10, 46)
            v = int(r.uniform(205, 240))
            d.line([(x0, y0), (x0 + math.cos(a) * L, y0 + math.sin(a) * L)], fill=(v, int(v * 0.97), int(v * 0.9)), width=1)
        img.save(path)
    arr = np.asarray(img.convert("RGB"), dtype=np.uint8)
    # cairo RGB24 = BGRX in memory (4 bytes/pixel)
    bgrx = np.empty((h, w, 4), dtype=np.uint8)
    bgrx[:, :, 0] = arr[:, :, 2]; bgrx[:, :, 1] = arr[:, :, 1]; bgrx[:, :, 2] = arr[:, :, 0]; bgrx[:, :, 3] = 255
    buf = bytearray(bgrx.tobytes())
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_RGB24, w)
    surf = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_RGB24, w, h, stride)
    _KEEP_BUFS.append(buf)
    return surf

def apply_paper(ctx, alpha=0.85, w=W, h=H, seed=7):
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_MULTIPLY)
    ctx.set_source_surface(paper_texture(w, h, seed), 0, 0)
    ctx.paint_with_alpha(alpha)
    ctx.restore()

def new_frame(bg="paper_lt"):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*PAL[bg])
    ctx.paint()
    ctx.set_antialias(cairo.ANTIALIAS_GOOD)
    return surf, ctx

def save_png(surf, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    surf.write_to_png(path)

def frame_to_rgb(surf):
    surf.flush()
    w, h = surf.get_width(), surf.get_height()
    buf = bytes(surf.get_data())
    arr = np.frombuffer(buf, dtype=np.uint8).reshape(h, surf.get_stride() // 4, 4)[:, :w, :3][:, :, ::-1]
    return arr.copy()

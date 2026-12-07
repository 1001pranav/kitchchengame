"""Draws the app icon: a brass cloche on a warm dark ground. Writes the Godot
project icon and the Android launcher layers (legacy and adaptive)."""
import math, os
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(__file__), '../assets/icon')
S = 2048  # supersampled canvas
BRASS = (214, 176, 101)
BRASS_DARK = (150, 112, 52)

def ground(size):
    img = Image.new('RGB', (size, size))
    px = img.load()
    c = size / 2
    for y in range(size):
        for x in range(size):
            d = math.hypot(x - c, y - c * 0.82) / (size * 0.75)
            t = min(1.0, d)
            px[x, y] = tuple(int(a + (b - a) * t) for a, b in zip((52, 36, 24), (12, 10, 8)))
    return img

def cloche(size, scale=1.0):
    """The emblem on a transparent layer, centred, [scale] of the canvas."""
    lay = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    u = size * scale / 1000.0
    cx, cy = size / 2, size / 2 + 150 * u
    w = 30 * u
    # Dome.
    r = 300 * u
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=BRASS, width=int(w))
    # Highlight inside the dome.
    r2 = 220 * u
    d.arc([cx - r2, cy - r2, cx + r2, cy + r2], 205, 245, fill=(240, 214, 160), width=int(w * 0.55))
    # Plate rim.
    d.rounded_rectangle([cx - 380 * u, cy + 10 * u, cx + 380 * u, cy + 10 * u + w * 1.3], radius=int(w * 0.6), fill=BRASS)
    d.rounded_rectangle([cx - 300 * u, cy + 70 * u, cx + 300 * u, cy + 70 * u + w * 0.8], radius=int(w * 0.4), fill=BRASS_DARK)
    # Knob.
    k = 46 * u
    d.ellipse([cx - k, cy - r - k * 1.7, cx + k, cy - r + k * 0.2], fill=BRASS)
    # Three thin steam lines, rising.
    for i, dx in enumerate((-120, 0, 120)):
        pts = []
        for j in range(40):
            t = j / 39
            y = cy - r - 110 * u - t * 150 * u
            x = cx + dx * 0.8 * u + math.sin(t * 4.5 + i) * 18 * u
            pts.append((x, y))
        d.line(pts, fill=(BRASS[0], BRASS[1], BRASS[2], 150), width=int(w * 0.38), joint='curve')
    return lay

def frame(img):
    d = ImageDraw.Draw(img)
    m = S * 0.07
    d.rounded_rectangle([m, m, S - m, S - m], radius=int(S * 0.16), outline=(110, 84, 42), width=int(S * 0.006))
    return img

base = ground(S // 4).resize((S, S), Image.BICUBIC).convert('RGBA')
icon = Image.alpha_composite(base, cloche(S, 0.92))
glow = cloche(S, 0.92).filter(ImageFilter.GaussianBlur(S * 0.02))
icon = Image.alpha_composite(Image.alpha_composite(base, Image.eval(glow, lambda v: int(v * 0.35))), cloche(S, 0.92))
icon.convert('RGB').resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, 'icon_1024.png'))
icon.convert('RGB').resize((192, 192), Image.LANCZOS).save(os.path.join(OUT, 'icon_192.png'))
icon.convert('RGB').resize((256, 256), Image.LANCZOS).save(os.path.join(OUT, '../../icon.png'))
# Adaptive icon: the emblem inside the 66% safe zone, on its own layer.
fg = cloche(S, 0.7)
fg.resize((432, 432), Image.LANCZOS).save(os.path.join(OUT, 'icon_fg_432.png'))
ground(432).save(os.path.join(OUT, 'icon_bg_432.png'))
print('ok')

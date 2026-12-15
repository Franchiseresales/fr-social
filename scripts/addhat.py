import math, sys
import numpy as np, cairocffi as cairo
from PIL import Image, ImageFilter
S = 1080
def cairo_layer(fn):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    fn(cairo.Context(surf))
    a = np.frombuffer(bytes(surf.get_data()), np.uint8).reshape(S, S, 4).astype(np.float32)
    al = a[..., 3:4]
    rgb = np.where(al > 0, a[..., :3] * 255 / np.maximum(al, 1), 0)
    return Image.fromarray(np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], al[..., 0]]).clip(0, 255).astype(np.uint8), "RGBA")
def add_hat(src, dst, LX, LY, lh, outline=False):
    img = Image.open(src).convert("RGBA")
    icon_d = lh
    cx, top = LX + icon_d * 0.505, LY
    def hat(ctx):
        ctx.translate(cx - icon_d * 0.2, top + icon_d * 0.1)
        ctx.rotate(math.radians(-30))
        W = icon_d * 0.98
        ctx.move_to(-W / 2 + 8 * W / 170, 0)
        ctx.curve_to(-W * 0.32, -W * 0.55, W * 0.05, -W * 0.78, W * 0.62, -W * 0.52)
        ctx.curve_to(W * 0.3, -W * 0.5, W * 0.33, -W * 0.25, W / 2 - 4 * W / 170, 0)
        ctx.close_path()
        g = cairo.LinearGradient(-W / 2, 0, W / 2, -W * 0.6)
        g.add_color_stop_rgb(0, 0.86, 0.10, 0.16); g.add_color_stop_rgb(1, 0.68, 0.05, 0.10)
        ctx.set_source(g); ctx.fill()
        h = W * 0.2; x0, x1 = -W / 2 - 6 * W / 170, W / 2 + 6 * W / 170
        ctx.move_to(x0 + h / 2, -h / 2); ctx.line_to(x1 - h / 2, -h / 2)
        ctx.arc(x1 - h / 2, 0, h / 2, -math.pi / 2, math.pi / 2)
        ctx.line_to(x0 + h / 2, h / 2)
        ctx.arc(x0 + h / 2, 0, h / 2, math.pi / 2, 3 * math.pi / 2)
        ctx.close_path(); ctx.set_source_rgb(1, 1, 1)
        if outline:
            ctx.fill_preserve(); ctx.set_source_rgb(0.78, 0.78, 0.78); ctx.set_line_width(2.5); ctx.stroke(); ctx.set_source_rgb(1, 1, 1)
        else:
            ctx.fill()
        ctx.arc(W * 0.64, -W * 0.5, W * 0.11, 0, 2 * math.pi)
        if outline:
            ctx.fill_preserve(); ctx.set_source_rgb(0.78, 0.78, 0.78); ctx.stroke()
        else:
            ctx.fill()
    hl = cairo_layer(hat)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)); sh.putalpha(hl.split()[3].point(lambda a: a * 0.3))
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    img.alpha_composite(sh, (3, 4)); img.alpha_composite(hl)
    img.convert("RGB").save(dst)
lh = int(1087 * 330 / 3507)
LX = 1080 - 96 - 330
jobs = [("fr-fresh-start.png", "hat-1-mon-fresh-start.png", 930),
        ("fr-buyers-checked.png", "hat-2-tue-buyers-checked.png", 930),
        ("fr-sold-aberdeen-review-tp.png", "hat-3-wed-sold-bluebird-aberdeen.png", 914),
        ("fr-merry-christmas.png", "hat-5-fri-merry-christmas.png", 930)]
for s, d, ly in jobs:
    add_hat(s, d, LX, ly, lh, outline=("aberdeen" in d or "christmas" in d))
print(lh)

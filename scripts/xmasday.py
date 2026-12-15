import math
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S, PAD = 1080, 96
BLUE, WHITE = (255, 255, 255), (26, 26, 26)
GREEN = (163, 192, 56)
BAUBLES = [(0, 112, (196, 30, 112)), (-44, 192, (238, 194, 45)), (46, 182, (108, 168, 239)), (-70, 268, (108, 168, 239)), (2, 296, (196, 30, 112)), (72, 262, (238, 194, 45))]
BR = 22
GOLD = (255, 196, 40)
F = "/home/claude/fonts/Montserrat-"


def cairo_layer(fn):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    fn(cairo.Context(surf))
    a = np.frombuffer(bytes(surf.get_data()), np.uint8).reshape(S, S, 4).astype(np.float32)
    al = a[..., 3:4]
    rgb = np.where(al > 0, a[..., :3] * 255 / np.maximum(al, 1), 0)
    out = np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], al[..., 0]]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


img = Image.new("RGB", (S, S), BLUE)
grad = Image.linear_gradient("L").resize((S, S))
img = Image.composite(Image.new("RGB", (S, S), (255, 255, 255)), img, grad.point(lambda v: int(v * 0.55))).convert("RGBA")

C = S / 2
KY = 378  # key centre line


def icon(ctx):
    g = [v / 255 for v in GREEN]
    top = KY - 185
    tiers = [(180, top + 45, 125), (250, top + 120, 130), (320, top + 195, 140)]
    ctx.set_source_rgb(*g)
    ctx.rectangle(C - 24, top + 330, 48, 40)
    ctx.fill()

    def tree_path():
        for w, y0, h in tiers:
            yb = y0 + h
            ctx.move_to(C, y0)
            ctx.line_to(C + w / 2, yb - 8)
            ctx.curve_to(C + w * 0.3, yb + 10, C - w * 0.3, yb + 10, C - w / 2, yb - 8)
            ctx.close_path()

    tree_path()
    ctx.fill()
    # decorations clipped inside the tree so nothing spills over the edge
    ctx.save()
    tree_path()
    ctx.clip()
    ctx.set_source_rgb(1, 1, 1)
    ctx.set_line_width(6)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, y0, h in tiers:
        ya = y0 + h * 0.45
        ctx.move_to(C - w * 0.32, ya - 6)
        ctx.curve_to(C - w * 0.1, ya + 30, C + w * 0.1, ya + 30, C + w * 0.32, ya - 6)
        ctx.stroke()
    ctx.restore()
    # star
    R, r = 34, 14
    cy = top + 14
    ctx.set_source_rgb(*g)
    ctx.move_to(C, cy - R)
    for k in range(1, 10):
        rad = R if k % 2 == 0 else r
        a = -math.pi / 2 + k * math.pi / 5
        ctx.line_to(C + rad * math.cos(a), cy + rad * math.sin(a))
    ctx.close_path()
    ctx.fill()



# ---- fairy lights hanging along the top edge, brand-colour bulbs
TOPCOLS = [(196, 30, 112), (238, 194, 45), (108, 168, 239), (163, 192, 56)]
def _tb(p0, p1, p2, p3, t):
    return tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))
_segs, _w = 3, (S + 40) / 3
_tpts = []
for i in range(_segs):
    x0 = -20 + i * _w
    for t in [0.12, 0.3, 0.5, 0.7, 0.88]:
        _tpts.append(_tb((x0, 30), (x0 + _w * .3, 135), (x0 + _w * .7, 135), (x0 + _w, 30), t))
_m = Image.new("L", (S, S), 0)
_md = ImageDraw.Draw(_m)
_gl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
for k, (x, y) in enumerate(_tpts):
    col = TOPCOLS[(k + 1) % 4]
    m1 = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m1).ellipse([x - 26, y + 2, x + 26, y + 54], fill=120)
    m1 = m1.filter(ImageFilter.GaussianBlur(14))
    lay = Image.new("RGBA", (S, S), col + (0,))
    lay.putalpha(m1)
    _gl.alpha_composite(lay)
img.alpha_composite(_gl)
def toplights(ctx):
    ctx.set_source_rgb(0.15, 0.22, 0.12)
    ctx.set_line_width(4)
    ctx.move_to(-20, 30)
    for i in range(_segs):
        x0 = -20 + i * _w
        ctx.curve_to(x0 + _w * 0.3, 135, x0 + _w * 0.7, 135, x0 + _w, 30)
    ctx.stroke()
    for k, (x, y) in enumerate(_tpts):
        c = [v / 255 for v in TOPCOLS[(k + 1) % 4]]
        ctx.save()
        ctx.translate(x, y)
        ctx.set_source_rgb(0.15, 0.22, 0.12)
        ctx.rectangle(-8, -2, 16, 14)
        ctx.fill()
        ctx.translate(0, 30)
        ctx.scale(1, 1.45)
        ctx.arc(0, 0, 14, 0, 2 * math.pi)
        ctx.set_source_rgb(*c)
        ctx.fill()
        ctx.arc(-5, -5, 4, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.75)
        ctx.fill()
        ctx.restore()
img.alpha_composite(cairo_layer(toplights))
img.alpha_composite(cairo_layer(icon))

def baubles(ctx):
    top = KY - 185
    for dx, dy, col in BAUBLES:
        cx, cy = C + dx, top + dy
        ctx.set_source_rgb(1, 1, 1)
        ctx.rectangle(cx - 5, cy - BR - 6, 10, 8)
        ctx.fill()
        ctx.arc(cx, cy, BR, 0, 2 * math.pi)
        ctx.set_source_rgb(*[v / 255 for v in col])
        ctx.fill()

# fairy lights: a second swag of warm bulbs low on each tier, with a soft glow
from PIL import ImageFilter
_top = KY - 185
_tiers = [(180, _top + 45, 125), (250, _top + 120, 130), (320, _top + 195, 140)]
def _bez(p0, p1, p2, p3, t):
    return tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))
LIGHTS = []
for w, y0, h in _tiers:
    yl = y0 + h * 0.78
    p = [(C - w * 0.40, yl - 8), (C - w * 0.12, yl + 22), (C + w * 0.12, yl + 22), (C + w * 0.40, yl - 8)]
    for t in [0.08, 0.3, 0.52, 0.74, 0.94]:
        LIGHTS.append((_bez(*p, t), p))
WARM = (255, 214, 90)
_mask = Image.new("L", (S, S), 0)
_gd = ImageDraw.Draw(_mask)
for (x, y), _ in LIGHTS:
    _gd.ellipse([x - 13, y - 13, x + 13, y + 13], fill=170)
_mask = _mask.filter(ImageFilter.GaussianBlur(7))
_glow = Image.new("RGBA", (S, S), (255, 240, 170, 0))
_glow.putalpha(_mask)
img.alpha_composite(_glow)
def lights(ctx):
    done = set()
    ctx.set_source_rgba(0.35, 0.45, 0.15, 1)
    ctx.set_line_width(2.5)
    for _, p in LIGHTS:
        if id(p) in done:
            continue
        done.add(id(p))
        ctx.move_to(*p[0]); ctx.curve_to(*p[1], *p[2], *p[3]); ctx.stroke()
    for (x, y), _ in LIGHTS:
        ctx.arc(x, y, 6.5, 0, 2 * math.pi)
        ctx.set_source_rgb(*[v / 255 for v in WARM])
        ctx.fill()
        ctx.arc(x - 2, y - 2, 2.2, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.9)
        ctx.fill()
img.alpha_composite(cairo_layer(lights))

# presents under the tree, one colour each, white ribbons
def presents(ctx):
    base = _top + 372
    for x, w, h, col in [(C - 128, 70, 52, (196, 30, 112)), (C - 62, 44, 36, (238, 194, 45)), (C + 52, 60, 46, (108, 168, 239)), (C + 108, 40, 30, (196, 30, 112))]:
        x0, y0 = x - w / 2, base - h
        ctx.set_source_rgb(*[v / 255 for v in col])
        ctx.rectangle(x0, y0, w, h)
        ctx.fill()
        ctx.set_source_rgb(1, 1, 1)
        ctx.rectangle(x - 4, y0, 8, h)
        ctx.fill()
        ctx.rectangle(x0, y0 + h * 0.38, w, 7)
        ctx.fill()
        ctx.set_line_width(4)
        for sgn in (-1, 1):
            ctx.move_to(x, y0)
            ctx.curve_to(x + sgn * 14, y0 - 16, x + sgn * 20, y0 - 2, x, y0)
            ctx.stroke()
img.alpha_composite(cairo_layer(presents))
img.alpha_composite(cairo_layer(baubles))
_icon = Image.open("/home/claude/logos/icon-white.png").convert("RGBA")
_icon = _icon.crop(_icon.getbbox())
_isz = int(BR * 2 * 0.78)
_icon = _icon.resize((_isz, int(_icon.height * _isz / _icon.width)), Image.LANCZOS)
for dx, dy, col in BAUBLES:
    img.alpha_composite(_icon, (int(C + dx - _icon.width / 2), int(KY - 185 + dy - _icon.height / 2)))

d = ImageDraw.Draw(img)
hf = ImageFont.truetype(F + "Bold.ttf", 98)
base = 692
for l in ["Merry", "Christmas."]:
    d.text((C, base), l, font=hf, fill=WHITE, anchor="ms")
    base += 104
d.rectangle([C - 60, base - 52, C + 60, base - 42], fill=GREEN)

# footer: contact left, logo right, text lines matching the logo's two lines
logo = Image.open("/home/claude/logos/colour.png").convert("RGBA")
logo = logo.crop(logo.getbbox())
LW = 330
lh = int(logo.height * LW / logo.width)
logo = logo.resize((LW, lh), Image.LANCZOS)
LX, LY = S - PAD - LW, S - 150
img.alpha_composite(logo, (LX, LY))
ff = ImageFont.truetype(F + "SemiBold.ttf", 32)
d.text((PAD, LY + lh * 0.48), "franchiseresales.co.uk", font=ff, fill=WHITE, anchor="ls")
d.text((PAD, LY + lh * 0.89), "01522 246811", font=ff, fill=WHITE, anchor="ls")

img.convert("RGB").save("/home/claude/w21/fr-merry-christmas.png")
print("done")

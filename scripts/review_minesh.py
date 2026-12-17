import math
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

S, PAD = 1080, 96
BLUE, WHITE = (255, 255, 255), (26, 26, 26)
BBC = (196, 30, 112)  # FR pink (from logo)
GREEN = BBC
PINK = (255, 255, 255)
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
KY = 280  # key centre line


def icon(ctx):
    # white sale tag, tilted, with a hole and string
    ctx.save()
    ctx.translate(C, KY - 10)
    ctx.rotate(math.radians(-12))
    w, h, nose = 330, 150, 70
    x0 = -w / 2 + nose / 2
    ctx.move_to(x0, -h / 2)
    ctx.line_to(x0 + w - nose, -h / 2)
    ctx.line_to(x0 + w - nose + 0, -h / 2)
    ctx.line_to(w / 2 + nose / 2 - nose, -h / 2)
    ctx.restore()
    ctx.save()
    ctx.translate(C + 10, KY - 10)
    ctx.rotate(math.radians(-12))
    ctx.scale(0.95, 0.95)
    L, R_ = -190, 150
    ctx.move_to(L + 60, -75)
    ctx.line_to(R_, -75)
    ctx.line_to(R_, 75)
    ctx.line_to(L + 60, 75)
    ctx.line_to(L, 0)
    ctx.close_path()
    ctx.set_source_rgb(*[v / 255 for v in BBC])
    ctx.fill()
    ctx.arc(L + 48, 0, 13, 0, 2 * math.pi)
    ctx.set_source_rgb(*[v / 255 for v in PINK])
    ctx.fill()
    ctx.restore()


img.alpha_composite(cairo_layer(icon))

_t = Image.new("RGBA", (420, 220), (0, 0, 0, 0))
_td = ImageDraw.Draw(_t)
_td.text((228, 110), "SOLD", font=ImageFont.truetype(F + "Bold.ttf", 72), fill=PINK, anchor="mm")
_t = _t.rotate(12, resample=Image.BICUBIC, center=(210, 110))
img.alpha_composite(_t, (int(C - 210 + 10), int(KY - 10 - 110)))

d = ImageDraw.Draw(img)
hf = ImageFont.truetype(F + "Bold.ttf", 72)
base = 520
for l in ["\u201cFive-star service,", "with a personal touch.\u201d"]:
    d.text((C, base), l, font=hf, fill=WHITE, anchor="ms")
    base += 88
# five stars in accent colour
def stars(ctx):
    R, r, gap = 22, 9.5, 54
    cy = base - 20
    for i in range(5):
        cx = C + (i - 2) * gap
        ctx.move_to(cx, cy - R)
        for k in range(1, 10):
            rad = R if k % 2 == 0 else r
            a = -math.pi / 2 + k * math.pi / 5
            ctx.line_to(cx + rad * math.cos(a), cy + rad * math.sin(a))
        ctx.close_path()
    ctx.set_source_rgb(*[v / 255 for v in BBC])
    ctx.fill()
img.alpha_composite(cairo_layer(stars))
d = ImageDraw.Draw(img)
af = ImageFont.truetype(F + "SemiBold.ttf", 32)
d.text((C, base + 62), "Minesh, former owner of Bluebird Care Aberdeen", font=af, fill=(90, 90, 90), anchor="ms")
d.text((C, base + 112), "5-star review on Trustpilot", font=ImageFont.truetype(F + "SemiBold.ttf", 30), fill=(140, 140, 140), anchor="ms")

# footer: contact left, logo right, text lines matching the logo's two lines
logo = Image.open("/home/claude/logos/colour.png").convert("RGBA")
logo = logo.crop(logo.getbbox())
LW = 330
lh = int(logo.height * LW / logo.width)
logo = logo.resize((LW, lh), Image.LANCZOS)
LX, LY = S - PAD - LW, S - 166
img.alpha_composite(logo, (LX, LY))
ff = ImageFont.truetype(F + "SemiBold.ttf", 32)
d.text((PAD, LY + lh * 0.48), "franchiseresales.co.uk", font=ff, fill=WHITE, anchor="ls")
d.text((PAD, LY + lh * 0.89), "01522 246811", font=ff, fill=WHITE, anchor="ls")


def keyline(ctx):
    m, r = 30, 28
    x0, y0, x1, y1 = m, m, S - m, S - m
    ctx.new_sub_path()
    ctx.arc(x1 - r, y0 + r, r, -math.pi / 2, 0)
    ctx.arc(x1 - r, y1 - r, r, 0, math.pi / 2)
    ctx.arc(x0 + r, y1 - r, r, math.pi / 2, math.pi)
    ctx.arc(x0 + r, y0 + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()
    ctx.set_source_rgb(*[v / 255 for v in BBC])
    ctx.set_line_width(4)
    ctx.stroke()
img.alpha_composite(cairo_layer(keyline))
img.convert("RGB").save("/home/claude/fr-social/2026-12-28/2-tue-sold-bluebird-aberdeen-minesh.png")
print("done")

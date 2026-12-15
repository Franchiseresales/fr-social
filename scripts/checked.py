import math
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

S, PAD = 1080, 96
BLUE, WHITE = (26, 26, 26), (255, 255, 255)
GREEN = (163, 192, 56)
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
img = Image.composite(Image.new("RGB", (S, S), (10, 10, 10)), img, grad.point(lambda v: int(v * 0.55))).convert("RGBA")

C = S / 2
KY = 290  # key centre line


def icon(ctx):
    # shield
    w, top, h = 220, KY - 140, 265
    ctx.move_to(C, top)
    ctx.curve_to(C + w * 0.35, top + 40, C + w * 0.5, top + 30, C + w / 2, top + 30)
    ctx.line_to(C + w / 2, top + h * 0.45)
    ctx.curve_to(C + w / 2, top + h * 0.78, C + w * 0.2, top + h * 0.92, C, top + h)
    ctx.curve_to(C - w * 0.2, top + h * 0.92, C - w / 2, top + h * 0.78, C - w / 2, top + h * 0.45)
    ctx.line_to(C - w / 2, top + 30)
    ctx.curve_to(C - w * 0.5, top + 30, C - w * 0.35, top + 40, C, top)
    ctx.close_path()
    ctx.set_source_rgb(1, 1, 1)
    ctx.fill()
    # tick
    g = [v / 255 for v in GREEN]
    ctx.set_source_rgb(*g)
    ctx.set_line_width(30)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(C - 55, top + 132)
    ctx.line_to(C - 14, top + 173)
    ctx.line_to(C + 60, top + 92)
    ctx.stroke()


img.alpha_composite(cairo_layer(icon))

d = ImageDraw.Draw(img)
hf = ImageFont.truetype(F + "Bold.ttf", 92)
base = 560
for l in ["Buyers checked", "before they", "reach you."]:
    d.text((C, base), l, font=hf, fill=WHITE, anchor="ms")
    base += 104
d.rectangle([C - 60, base - 52, C + 60, base - 42], fill=GREEN)

# footer: contact left, logo right, text lines matching the logo's two lines
logo = Image.open("/home/claude/logos/white.png").convert("RGBA")
logo = logo.crop(logo.getbbox())
LW = 330
lh = int(logo.height * LW / logo.width)
logo = logo.resize((LW, lh), Image.LANCZOS)
LX, LY = S - PAD - LW, S - 150
img.alpha_composite(logo, (LX, LY))
ff = ImageFont.truetype(F + "SemiBold.ttf", 32)
d.text((PAD, LY + lh * 0.48), "franchiseresales.co.uk", font=ff, fill=WHITE, anchor="ls")
d.text((PAD, LY + lh * 0.89), "01522 246811", font=ff, fill=WHITE, anchor="ls")

img.convert("RGB").save("/home/claude/w21/fr-buyers-checked.png")
print("done")

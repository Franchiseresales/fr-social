import math
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

S, PAD = 1080, 96
BLUE, WHITE = (163, 192, 56), (26, 26, 26)
GREEN = (255, 255, 255)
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
img = Image.composite(Image.new("RGB", (S, S), (140, 168, 40)), img, grad.point(lambda v: int(v * 0.55))).convert("RGBA")

C = S / 2
KY = 330  # key centre line


def icon(ctx):
    w, h, r = 320, 160, 28
    x, y = (S - w - 30) / 2, KY - h / 2
    def rr(x, y, w, h, r):
        ctx.new_sub_path()
        ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
        ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
        ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
        ctx.close_path()
    rr(x, y, w, h, r)
    ctx.set_source_rgb(26 / 255, 26 / 255, 26 / 255)
    ctx.set_line_width(16)
    ctx.stroke()
    rr(x + w + 10, y + h * 0.3, 28, h * 0.4, 8)
    ctx.fill()
    # four full bars in green
    ctx.set_source_rgb(*[v / 255 for v in GREEN])
    pad, gap = 28, 14
    bw = (w - 2 * pad - 3 * gap) / 4
    for i in range(4):
        rr(x + pad + i * (bw + gap), y + pad, bw, h - 2 * pad, 8)
        ctx.fill()


img.alpha_composite(cairo_layer(icon))

d = ImageDraw.Draw(img)
hf = ImageFont.truetype(F + "Bold.ttf", 104)
base = 610
for l in ["Fully charged.", "Back to work."]:
    d.text((C, base), l, font=hf, fill=WHITE, anchor="ms")
    base += 122
d.rectangle([C - 60, base - 52, C + 60, base - 42], fill=WHITE)

# footer: contact left, logo right, text lines matching the logo's two lines
logo = Image.open("/home/claude/logos/black.png").convert("RGBA")
logo = logo.crop(logo.getbbox())
LW = 330
lh = int(logo.height * LW / logo.width)
logo = logo.resize((LW, lh), Image.LANCZOS)
LX, LY = S - PAD - LW, S - 150
img.alpha_composite(logo, (LX, LY))
ff = ImageFont.truetype(F + "SemiBold.ttf", 32)
d.text((PAD, LY + lh * 0.48), "franchiseresales.co.uk", font=ff, fill=WHITE, anchor="ls")
d.text((PAD, LY + lh * 0.89), "01522 246811", font=ff, fill=WHITE, anchor="ls")

img.convert("RGB").save("/home/claude/w21/fr-back-to-work.png")
print("done")

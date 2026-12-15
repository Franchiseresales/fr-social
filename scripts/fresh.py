import math
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

S, PAD = 1080, 96
BLUE, WHITE = (0, 142, 214), (255, 255, 255)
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
img = Image.composite(Image.new("RGB", (S, S), (0, 104, 170)), img, grad.point(lambda v: int(v * 0.55))).convert("RGBA")

C = S / 2
KY = 330  # key centre line


def icon(ctx):
    # key, centred on the canvas
    ctx.set_source_rgb(1, 1, 1)
    bow_r, bow_cx = 70, C - 150
    ctx.set_line_width(30)
    ctx.arc(bow_cx, KY, bow_r, 0, 2 * math.pi)
    ctx.stroke()
    # shaft
    x0, x1, h = bow_cx + bow_r + 4, C + 250, 30
    ctx.rectangle(x0, KY - h / 2, x1 - x0, h)
    ctx.fill()
    # teeth
    for tx, tw, th in [(x1 - 34, 34, 70), (x1 - 104, 30, 52)]:
        ctx.rectangle(tx, KY + h / 2 - 2, tw, th)
        ctx.fill()
    # gold arc arrow over the key: the handover
    gc = [v / 255 for v in GOLD]
    ctx.set_source_rgb(*gc)
    ctx.set_line_width(16)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ar, acy = 300, KY + 105
    a0, a1 = math.radians(232), math.radians(308)
    ctx.arc(C, acy, ar, a0, a1)
    ctx.stroke()
    # arrow head at the right end
    ex, ey = C + ar * math.cos(a1), acy + ar * math.sin(a1)
    tang = a1 + math.pi / 2
    L = 44
    for side in (-1, 1):
        ang = tang + math.pi + side * math.radians(32)
        ctx.move_to(ex, ey)
        ctx.line_to(ex + L * math.cos(ang), ey + L * math.sin(ang))
    ctx.stroke()


img.alpha_composite(cairo_layer(icon))

d = ImageDraw.Draw(img)
hf = ImageFont.truetype(F + "Bold.ttf", 104)
base = 590
for l in ["Every resale,", "a fresh start."]:
    d.text((C, base), l, font=hf, fill=WHITE, anchor="ms")
    base += 122
d.rectangle([C - 60, base - 52, C + 60, base - 42], fill=GOLD)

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

img.convert("RGB").save("/home/claude/w21/fr-fresh-start.png")
print("done")

import math
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

S, PAD = 1080, 96
BLUE, WHITE = (238, 194, 45), (26, 26, 26)
GREEN = (26, 26, 26)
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
img = Image.composite(Image.new("RGB", (S, S), (226, 176, 30)), img, grad.point(lambda v: int(v * 0.55))).convert("RGBA")

C = S / 2
KY = 330  # key centre line


def icon(ctx):
    # three firework bursts in white
    ctx.set_source_rgb(1, 1, 1)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for cx, cy, R, n, lw in [(C, KY - 30, 120, 16, 9), (C - 250, KY + 40, 70, 12, 6), (C + 250, KY + 40, 70, 12, 6)]:
        ctx.set_line_width(lw)
        for k in range(n):
            a = 2 * math.pi * k / n
            r0 = R * 0.38
            ctx.move_to(cx + r0 * math.cos(a), cy + r0 * math.sin(a))
            ctx.line_to(cx + R * math.cos(a), cy + R * math.sin(a))
            ctx.stroke()
            ctx.arc(cx + (R + lw * 1.8) * math.cos(a), cy + (R + lw * 1.8) * math.sin(a), lw * 0.7, 0, 2 * math.pi)
            ctx.fill()
        ctx.arc(cx, cy, lw * 1.3, 0, 2 * math.pi)
        ctx.fill()


img.alpha_composite(cairo_layer(icon))

d = ImageDraw.Draw(img)
sf = ImageFont.truetype(F + "SemiBold.ttf", 48)
d.text((C, 600), "Happy New Year.", font=sf, fill=WHITE, anchor="ms")
hf = ImageFont.truetype(F + "Bold.ttf", 112)
base = 730
for l in ["Here\u2019s to 2027."]:
    d.text((C, base), l, font=hf, fill=WHITE, anchor="ms")
    base += 104
d.rectangle([C - 60, base - 52, C + 60, base - 42], fill=GREEN)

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

img.convert("RGB").save("/home/claude/w21/fr-new-year.png")
print("done")

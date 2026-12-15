import math, random
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S, PAD = 1080, 96
BLUE, WHITE = (0, 142, 214), (255, 255, 255)
F = "/home/claude/fonts/Montserrat-"


def cairo_layer(draw_fn):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    ctx = cairo.Context(surf)
    draw_fn(ctx)
    import numpy as np
    a = np.frombuffer(bytes(surf.get_data()), np.uint8).reshape(S, S, 4).astype(np.float32)
    al = a[..., 3:4]
    rgb = np.where(al > 0, a[..., :3] * 255 / np.maximum(al, 1), 0)
    out = np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], al[..., 0]]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


# background: FR blue with a soft darker bottom
img = Image.new("RGB", (S, S), BLUE)
grad = Image.linear_gradient("L").resize((S, S))
dark = Image.new("RGB", (S, S), (0, 104, 170))
img = Image.composite(dark, img, grad.point(lambda v: int(v * 0.55)))
img = img.convert("RGBA")

# a few faint snow dots
random.seed(7)
snow = Image.new("RGBA", (S, S))
sd = ImageDraw.Draw(snow)
for _ in range(70):
    x, y, r = random.randint(0, S), random.randint(170, S - 170), random.choice([2, 3, 3, 4])
    sd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, random.randint(50, 110)))
img.alpha_composite(snow)

# ---- fairy lights along the top
COLS = [(232, 48, 58), (255, 196, 40), (46, 190, 96), (255, 255, 255), (255, 120, 200)]
pts = []
def wire(ctx):
    ctx.set_source_rgba(0.08, 0.2, 0.15, 1)
    ctx.set_line_width(4)
    # two scallops across the top
    ctx.move_to(-20, 40)
    segs = 3
    w = (S + 40) / segs
    for i in range(segs):
        x0 = -20 + i * w
        ctx.curve_to(x0 + w * 0.3, 150, x0 + w * 0.7, 150, x0 + w, 40)
    ctx.stroke()
wl = cairo_layer(wire)

def bezier(p0, p1, p2, p3, t):
    return tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))

segs, w = 3, (S + 40) / 3
for i in range(segs):
    x0 = -20 + i * w
    for t in [0.12, 0.3, 0.5, 0.7, 0.88]:
        pts.append(bezier((x0, 40), (x0 + w * .3, 150), (x0 + w * .7, 150), (x0 + w, 40), t))

glow = Image.new("RGBA", (S, S))
gd = ImageDraw.Draw(glow)
for k, (x, y) in enumerate(pts):
    c = COLS[k % len(COLS)]
    gd.ellipse([x - 34, y - 14, x + 34, y + 58], fill=c + (150,))
glow = glow.filter(ImageFilter.GaussianBlur(22))
img.alpha_composite(glow)
img.alpha_composite(wl)

def bulbs(ctx):
    for k, (x, y) in enumerate(pts):
        c = [v / 255 for v in COLS[k % len(COLS)]]
        ctx.save()
        ctx.translate(x, y)
        # cap
        ctx.set_source_rgb(0.12, 0.25, 0.18)
        ctx.rectangle(-8, -2, 16, 14)
        ctx.fill()
        # bulb
        ctx.translate(0, 30)
        ctx.scale(1, 1.45)
        ctx.arc(0, 0, 14, 0, 2 * math.pi)
        ctx.set_source_rgb(*c)
        ctx.fill()
        ctx.arc(-5, -5, 4, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.75)
        ctx.fill()
        ctx.restore()
img.alpha_composite(cairo_layer(bulbs))

# ---- logo
logo = Image.open("/home/claude/logos/white.png").convert("RGBA")
logo = logo.crop(logo.getbbox())
LW = 330
lh = int(logo.height * LW / logo.width)
logo = logo.resize((LW, lh), Image.LANCZOS)
LX, LY = S - PAD - LW, S - 150
img.alpha_composite(logo, (LX, LY))
icon_d = lh  # ring is roughly as tall as the logo
cx, top = LX + icon_d * 0.505, LY

# ---- santa hat sitting on the ring, tilted
def hat(ctx):
    ctx.translate(cx - icon_d * 0.2, top + icon_d * 0.1)
    ctx.rotate(math.radians(-30))
    W = icon_d * 0.98
    # cone
    ctx.move_to(-W / 2 + 8, 0)
    ctx.curve_to(-W * 0.32, -W * 0.55, W * 0.05, -W * 0.78, W * 0.62, -W * 0.52)
    ctx.curve_to(W * 0.3, -W * 0.5, W * 0.33, -W * 0.25, W / 2 - 4, 0)
    ctx.close_path()
    g = cairo.LinearGradient(-W / 2, 0, W / 2, -W * 0.6)
    g.add_color_stop_rgb(0, 0.86, 0.10, 0.16)
    g.add_color_stop_rgb(1, 0.68, 0.05, 0.10)
    ctx.set_source(g)
    ctx.fill()
    # fur band
    h = W * 0.2
    x0, x1 = -W / 2 - 6, W / 2 + 6
    ctx.move_to(x0 + h / 2, -h / 2)
    ctx.line_to(x1 - h / 2, -h / 2)
    ctx.arc(x1 - h / 2, 0, h / 2, -math.pi / 2, math.pi / 2)
    ctx.line_to(x0 + h / 2, h / 2)
    ctx.arc(x0 + h / 2, 0, h / 2, math.pi / 2, 3 * math.pi / 2)
    ctx.close_path()
    ctx.set_source_rgb(1, 1, 1)
    ctx.fill()
    # bobble
    ctx.arc(W * 0.64, -W * 0.5, W * 0.11, 0, 2 * math.pi)
    ctx.fill()
hl = cairo_layer(hat)
sh = hl.split()[3].point(lambda a: a * 0.35)
shadow = Image.new("RGBA", (S, S), (0, 40, 80, 0))
shadow.putalpha(sh)
shadow = shadow.filter(ImageFilter.GaussianBlur(6))
img.alpha_composite(shadow, (4, 6))
img.alpha_composite(hl)


# ---- nearly empty battery
def battery(ctx):
    w, h, r = 300, 150, 26
    x, y = (S - w - 28) / 2, 245
    def rr(x, y, w, h, r):
        ctx.new_sub_path()
        ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
        ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
        ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
        ctx.close_path()
    rr(x, y, w, h, r)
    ctx.set_source_rgb(1, 1, 1)
    ctx.set_line_width(15)
    ctx.stroke()
    # terminal nub
    rr(x + w + 10, y + h * 0.3, 26, h * 0.4, 8)
    ctx.fill()
    # one low red bar
    ctx.set_source_rgb(232 / 255, 48 / 255, 58 / 255)
    rr(x + 26, y + 26, 46, h - 52, 8)
    ctx.fill()
    # charging bolt, centred in the battery body
    cx, cy, k = x + w / 2, y + h / 2, h * 0.36
    pts = [(0.15, -1), (-0.55, 0.12), (-0.05, 0.12), (-0.2, 1), (0.55, -0.15), (0.05, -0.15)]
    ctx.move_to(cx + pts[0][0] * k, cy + pts[0][1] * k)
    for px, py in pts[1:]:
        ctx.line_to(cx + px * k, cy + py * k)
    ctx.close_path()
    ctx.set_source_rgb(1, 196 / 255, 40 / 255)
    ctx.fill()
img.alpha_composite(cairo_layer(battery))

# ---- headline, all centred
d = ImageDraw.Draw(img)
C = S / 2
sf = ImageFont.truetype(F + "SemiBold.ttf", 46)
d.text((C, 478), "After a busy 2026,", font=sf, fill=WHITE, anchor="ms")
hf = ImageFont.truetype(F + "Bold.ttf", 88)
base = 578
for l in ["we're recharging", "our batteries.", "Back 4th January."]:
    d.text((C, base), l, font=hf, fill=WHITE, anchor="ms")
    base += 102
# accent bar in festive red, centred
d.rectangle([C - 60, base - 46, C + 60, base - 36], fill=(232, 48, 58))

# footer: contact left, lines matching the logo's two lines on the right
ff = ImageFont.truetype(F + "SemiBold.ttf", 32)
d.text((PAD, LY + lh * 0.48), "franchiseresales.co.uk", font=ff, fill=WHITE, anchor="ls")
d.text((PAD, LY + lh * 0.89), "01522 246811", font=ff, fill=WHITE, anchor="ls")
# WhatsApp-style glyph after the number, centred on the number's cap height
nb = d.textbbox((PAD, LY + lh * 0.89), "01522 246811", font=ff, anchor="ls")
gx, gy, R = nb[2] + 16 + 18, (nb[1] + nb[3]) / 2, 18
def wa(ctx):
    ctx.set_source_rgb(1, 1, 1)
    ctx.set_line_width(3.6)
    # bubble ring with a tail bottom left
    ctx.arc(gx, gy, R - 2, math.radians(128), math.radians(128 + 340))
    ctx.stroke()
    ctx.move_to(gx - R * 0.68, gy + R * 0.66)
    ctx.line_to(gx - R * 0.98, gy + R * 1.02)
    ctx.line_to(gx - R * 0.36, gy + R * 0.86)
    ctx.close_path()
    ctx.fill()
    # handset
    ctx.save()
    ctx.translate(gx, gy)
    ctx.rotate(math.radians(-45))
    ctx.set_line_width(4.4)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.arc(0, -R * 0.15, R * 0.42, math.radians(20), math.radians(160))
    ctx.stroke()
    for sgn in (-1, 1):
        a = math.radians(90 - 70 * sgn)
        ex, ey = R * 0.42 * math.cos(a), -R * 0.15 + R * 0.42 * math.sin(a)
        ctx.arc(ex, ey, 3.6, 0, 2 * math.pi)
        ctx.fill()
    ctx.restore()
# WhatsApp glyph removed (Michael, 15 Dec: no new enquiries via WhatsApp)

img.convert("RGB").save("/home/claude/cal/fr-christmas-closing.png")
print("done")

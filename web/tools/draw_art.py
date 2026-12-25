"""Draw replacements for the HD images whose ATTRIBUTION.txt entry has a custom, unknown or no licence.

python3 tools/draw_art.py <content/addons/mm-hd> <content/base> <output folder>

Frames and titles of the icons, and the wreck itself, stay MegaMod's own. The pictures in the frames are drawn here, the
lava flames come from the original game's small ones. Needs Pillow, numpy and Inkscape.
"""
import io
import math
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HD, SD, OUT = (Path(p) for p in sys.argv[1:4])
X, Y, W, H, CUT = 13, 53, 195, 183, 28  # The window in an icon's frame, and its cut corners
OCTAGON = [(CUT, 0), (W - CUT, 0), (W, CUT), (W, H - CUT), (W - CUT, H), (CUT, H), (0, H - CUT), (0, CUT)]


def save(name, image):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)


def svg(body, width=W, height=H):
    text = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><defs>
<linearGradient id="gold" x2="0" y2="1"><stop offset="0" stop-color="#ffe680"/><stop offset=".5" stop-color="#e0a010"/><stop offset="1" stop-color="#7a4800"/></linearGradient>
<linearGradient id="steel" x2="1" y2="1"><stop offset="0" stop-color="#e8edf5"/><stop offset=".5" stop-color="#8d97a8"/><stop offset="1" stop-color="#3d4452"/></linearGradient>
<linearGradient id="blue" x2="1" y2="1"><stop offset="0" stop-color="#000430"/><stop offset="1" stop-color="#0010f0"/></linearGradient>
<linearGradient id="page" x2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#aab"/></linearGradient>
<linearGradient id="egap" x2="1"><stop offset="0" stop-color="#99a"/><stop offset="1" stop-color="#fff"/></linearGradient>
<radialGradient id="red" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#ff6a50"/><stop offset=".45" stop-color="#b01010"/><stop offset="1" stop-color="#200000"/></radialGradient>
<radialGradient id="green" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#c8ffb0"/><stop offset=".45" stop-color="#18a018"/><stop offset="1" stop-color="#002800"/></radialGradient>
<radialGradient id="amber" cx=".4" cy=".3" r=".8"><stop offset="0" stop-color="#fff0a0"/><stop offset=".5" stop-color="#ff9000"/><stop offset="1" stop-color="#702000"/></radialGradient>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>{body}</svg>"""
    png = subprocess.run(["inkscape", "--pipe", "--export-type=png", "--export-filename=-"], input=text.encode(), capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGBA")


def poly(points, fill, extra=""):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in points)}" fill="{fill}" {extra}/>'


def shade(color, k):
    return "#" + "".join(f"{max(0, min(255, int(int(color[i:i + 2], 16) * k))):02x}" for i in (1, 3, 5))


BLUE = f'<rect width="{W}" height="{H}" fill="url(#blue)"/>'
BLACK = f'<rect width="{W}" height="{H}" fill="#04040a"/>'
GEMS = ["#f07818", "#a8a8b0", "#7020d0", "#187878", "#d01828"]


def crystal(x, base, width, height, color, lean=0):
    tip, shoulder, h = (x + lean, base - height), base - height * .72, width / 2
    left, right, ridge = (x - h + lean * .7, shoulder), (x + h + lean * .7, shoulder), (x - h * .25 + lean * .7, shoulder + width * .22)
    foot = (x - h * .25, base + width * .1)
    return (poly([(x - h, base), left, ridge, foot], shade(color, 1.25)) + poly([foot, ridge, right, (x + h, base)], shade(color, .6))
            + poly([left, tip, ridge], shade(color, 1.6)) + poly([ridge, tip, right], shade(color, .9)))


def gem(x, y, r, color):
    p = [(x + r * math.cos(a), y + r * .8 * math.sin(a)) for a in (math.pi * k / 3 for k in range(6))]
    inner = [(x + (px - x) * .5, y + (py - y) * .5) for px, py in p]
    light = [.7, .5, .8, 1.5, 1.7, 1.1]
    return "".join(poly([p[k], p[(k + 1) % 6], inner[(k + 1) % 6], inner[k]], shade(color, light[k])) for k in range(6)) + poly(inner, shade(color, 1.25))


def scan(color):
    lines = "".join(f'<path d="M{k} 0V{H}M0 {k}H{W}" stroke="#0a6a1a" stroke-width="2.5"/>' for k in range(16, W, 27))
    return BLACK + lines + f'<circle cx="98" cy="92" r="55" fill="url(#{color})"/>'


def arrow(x, y, up, k=1.0):
    p = [(-12, 0), (12, 0), (12, 38), (27, 38), (0, 70), (-27, 38), (-12, 38)]
    return poly([(x + a * k, y + ((70 - b) if up else b) * k) for a, b in p], "url(#gold)", 'stroke="#402000" stroke-width="1.5"')


def cartridge(x, y, k=1.0):
    """A data cartridge, seen from the front."""
    return f"""<g transform="translate({x} {y}) scale({k})"><path d="M0 8L8 0H92L100 8V62H0Z" fill="#20242e" stroke="#687088" stroke-width="2"/>
<rect x="12" y="10" width="76" height="26" rx="3" fill="#0b5c68"/><path d="M18 18H70M18 24H82M18 30H56" stroke="#50e0f0" stroke-width="2"/>
<circle cx="86" cy="46" r="4" fill="#40ff60"/>{"".join(f'<rect x="{12 + 9 * n}" y="46" width="5" height="16" fill="url(#gold)"/>' for n in range(8))}</g>"""


def devices():
    rng = random.Random(3)
    stars = "".join(f'<circle cx="{rng.randrange(W)}" cy="{rng.randrange(H)}" r="{rng.choice([.7, 1, 1.4])}" fill="#8890c0"/>' for _ in range(40))
    trident = """<g fill="none" stroke-linecap="round" filter="url(#glow)"><path d="M98 160V48M72 30V52Q72 78 98 78Q124 78 124 52V30M98 60V20" stroke="#5a10b0" stroke-width="10"/>
<path d="M97 160V48M71 32V52Q72 75 98 76Q122 76 123 52V32M97 60V22" stroke="#d090ff" stroke-width="3"/></g>"""
    orb = f'<circle cx="42" cy="128" r="28" fill="url(#steel)"/><circle cx="42" cy="128" r="22" fill="url(#green)"/>{poly([(42, 110), (46, 124), (60, 128), (46, 132), (42, 146), (38, 132), (24, 128), (38, 124)], "#f0fff0")}'
    lamp = '<path d="M134 142V118A20 24 0 0 1 174 118V142Z" fill="url(#amber)" filter="url(#glow)"/><rect x="126" y="142" width="56" height="14" rx="4" fill="url(#steel)"/>'
    return BLACK + stars + trident + orb + lamp


def cargo():
    back = "".join(crystal(26 + 24 * n, 128, 25, h, GEMS[c], lean) for n, (h, c, lean) in enumerate([(70, 2, -8), (98, 0, -5), (84, 3, -3), (112, 4, 0), (90, 1, 4), (104, 2, 6), (66, 0, 9)]))
    front = "".join(crystal(38 + 30 * n, 136, 22, h, GEMS[c], lean) for n, (h, c, lean) in enumerate([(52, 1, -5), (62, 4, -2), (48, 2, 0), (66, 3, 3), (50, 0, 6)]))
    ribs = "".join(f'<path d="M{x} 124V183" stroke="#2a3040" stroke-width="5"/>' for x in (45, 98, 150))
    crate = f'<path d="M8 118H187L178 183H17Z" fill="url(#steel)"/><path d="M8 118H187V128H9Z" fill="#c8d0dc"/>{ribs}<path d="M14 150H181" stroke="#e0a010" stroke-width="6" stroke-dasharray="12 8"/>'
    return BLACK + back + front + crate


def roster():
    ship = lambda x, y: poly([(x, y - 9), (x + 34, y - 3), (x + 40, y), (x + 34, y + 3), (x, y + 9), (x + 8, y)], "#60d8f0")
    rows = "".join(f'<rect x="38" y="{y - 15}" width="120" height="30" rx="4" fill="#0a2038"/>{ship(46, y)}<path d="M96 {y - 5}H124M96 {y + 5}H116" stroke="#3a90a8" stroke-width="3"/>'
                   + (f'<path d="M134 {y}L141 {y + 7}L153 {y - 8}" fill="none" stroke="#40ff60" stroke-width="5"/>' if n < 3 else f'<circle cx="143" cy="{y}" r="5" fill="none" stroke="#c03030" stroke-width="3"/>')
                   for n, y in enumerate((38, 73, 108, 143)))
    return BLACK + f'<rect x="22" y="9" width="152" height="165" rx="12" fill="url(#steel)"/><rect x="31" y="17" width="134" height="149" rx="6" fill="#030a14"/>{rows}'


def dna():
    def at(t, side):
        x, y, off = 8 + 179 * t, 175 - 167 * t, side * 17 * math.sin(t * math.pi * 4)
        return x + off * .68, y + off * .73
    ts = [n / 60 for n in range(61)]
    rungs = "".join('<path d="M{:.1f} {:.1f}L{:.1f} {:.1f}" stroke="{}" stroke-width="4"/>'.format(*at(t, 1), *at(t, -1), c)
                    for t, c in ((n / 24, ["#f0e050", "#50f0a0"][n % 2]) for n in range(1, 24)))
    strand = lambda side, c: f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in (at(t, side) for t in ts))}" fill="none" stroke="{c}" stroke-width="8" stroke-linecap="round"/>'
    return rungs + strand(1, "#ff5040") + strand(-1, "#4080ff")


def fight():
    burst = lambda r, c, turn: poly([(98 + (r if n % 2 else r * .55) * math.cos(turn + n * math.pi / 11), 92 + (r if n % 2 else r * .55) * math.sin(turn + n * math.pi / 11)) for n in range(22)], c)
    missile = """<path d="M-9 -62Q0 -88 9 -62V46H-9Z" fill="url(#steel)" stroke="#303848"/><path d="M-9 -62Q0 -88 9 -62Z" fill="#e02020"/><path d="M-9 22L-24 50V56H24V50L9 22Z" fill="#c01818"/><path d="M-7 56L0 84L7 56Z" fill="#ffd040"/>"""
    return (f'<rect width="{W}" height="{H}" fill="#180428"/>' + burst(88, "#a81808", .1) + burst(70, "#f07010", .25) + burst(48, "#ffe060", 0)
            + f'<g transform="translate(98 92) rotate(45)">{missile}</g><g transform="translate(98 92) rotate(-45)">{missile}</g>')


def human():
    return BLUE + """<path d="M34 183Q36 138 78 132H118Q160 138 162 183Z" fill="#3a4a68" stroke="#18202c" stroke-width="2"/><path d="M80 132L98 160L116 132Z" fill="#c8d0dc"/>
<path d="M50 150H72M50 157H72" stroke="url(#gold)" stroke-width="4"/><rect x="85" y="112" width="26" height="26" fill="#a06a48"/><ellipse cx="98" cy="92" rx="26" ry="31" fill="#c08a60"/>
<path d="M70 86Q68 56 98 56Q128 56 126 86Q112 74 98 76Q84 74 70 86Z" fill="#302018"/><path d="M66 84A32 32 0 0 1 130 84" fill="none" stroke="#20242e" stroke-width="7"/><rect x="61" y="82" width="12" height="22" rx="5" fill="#20242e"/>
<path d="M68 102Q72 116 88 114" fill="none" stroke="#20242e" stroke-width="3"/><path d="M83 92H92M104 92H113" stroke="#201010" stroke-width="4"/><path d="M89 110H107" stroke="#7a4030" stroke-width="3"/>"""


def reading(speed):
    eye = lambda x: f'<ellipse cx="{x}" cy="33" rx="17" ry="13" fill="#f4f6ff" stroke="#8890a8" stroke-width="1.5"/><circle cx="{x}" cy="37" r="7.5" fill="#208838"/><circle cx="{x}" cy="38" r="3.6" fill="#000"/>'
    lines = "".join(f'<path d="M34 {y}Q62 {y - 9} 88 {y + 3}M108 {y + 3}Q134 {y - 9} 162 {y}" fill="none" stroke="#667" stroke-width="2.5"/>' for y in range(86, 142, 11))
    book = f'<path d="M16 72H180V166H16Z" fill="#7a1818"/><path d="M22 68Q62 52 98 72V160Q62 142 22 156Z" fill="url(#page)"/><path d="M174 68Q134 52 98 72V160Q134 142 174 156Z" fill="url(#egap)"/>{lines}'
    sign = lambda x: f'<rect x="{x - 13}" y="{29}" width="26" height="8" fill="url(#gold)"/>' + (f'<rect x="{x - 4}" y="20" width="8" height="26" fill="url(#gold)"/>' if speed > 0 else "")
    return BLUE + eye(46) + eye(84) + book + "".join(sign(x) for x in (124, 156)[:abs(speed)])


def icon(number, body, frame=None, over=None, keep_red=False):
    name = f"ui/playmenu/playmenu-{number:03}.png"
    old = Image.open(HD / name).convert("RGBA")
    new = old.copy()
    if frame:  # The old picture runs over its frame, so take the frame of another icon.
        new.paste(Image.open(HD / f"ui/playmenu/playmenu-{frame:03}.png").convert("RGBA").crop((0, 42, 224, 252)), (0, 42))
    picture = svg(body)
    if over:
        picture.alpha_composite(svg(over))
    big = Image.new("L", (W * 4, H * 4))
    ImageDraw.Draw(big).polygon([(x * 4, y * 4) for x, y in OCTAGON], fill=255)
    mask = big.resize((W, H), Image.LANCZOS)
    dark = np.asarray(mask.filter(ImageFilter.GaussianBlur(5)), float)[..., None] / 255  # The frame's shadow
    pixels = np.asarray(picture, float).copy()
    pixels[..., :3] *= np.clip(dark * 1.6 - .6, 0, 1)
    new.paste(Image.fromarray(pixels.astype("uint8")), (X, Y), mask)
    if keep_red:  # The word in the picture
        a = np.asarray(old).copy()
        a[..., 3] = np.where((a[..., 0] > 110) & (a[..., 1] < 60) & (a[..., 2] < 90), 255, 0)
        a[:58] = a[104:] = 0
        new.alpha_composite(Image.fromarray(a))
    save(name, new)


def bubble(size, frame):
    c, r = size * 4, size * 4 * .92
    image = Image.new("RGBA", (size * 8, size * 8))
    draw = ImageDraw.Draw(image)
    if frame < 2:
        y, x = np.mgrid[:size * 8, :size * 8]
        d = np.hypot(x - c, y - c) / r
        edge = np.where(d < 1, .12 + .88 * d ** 6, 0)
        a = np.dstack([40 + 80 * edge, 70 + 90 * edge, np.full_like(d, 255), 255 * edge]).clip(0, 255)
        image = Image.fromarray(a.astype("uint8"), "RGBA")
        draw = ImageDraw.Draw(image)
        turn = -2.3 + .5 * frame
        for angle, far, s, color in ((turn, .55, .2, "#dff0ff"), (turn + math.pi, .62, .11, "#80a8ff")):
            hx, hy = c + r * far * math.cos(angle), c + r * far * math.sin(angle)
            draw.ellipse([hx - r * s, hy - r * s, hx + r * s, hy + r * s], fill=color)
    else:  # Bursting: drops flying off
        rng = random.Random(7)
        for n in range(14):
            angle, far, s = n * math.tau / 14 + rng.uniform(-.1, .1), rng.uniform(.68, .88), rng.uniform(.06, .12)
            hx, hy = c + r * far * math.cos(angle), c + r * far * math.sin(angle)
            draw.ellipse([hx - r * s, hy - r * s, hx + r * s, hy + r * s], fill="#4a78ff")
    return image.resize((size, size), Image.LANCZOS)


def flame(number):
    name = f"lander/hazard/lavaspot-{number:03}.png"
    size = Image.open(HD / name).size
    small = Image.open(SD / name).convert("RGBA")
    a = np.asarray(small, float).copy()
    a[..., :3] *= a[..., 3:] / 255
    big = Image.fromarray(a.astype("uint8"), "RGBa").resize((size[0] * 4, size[1] * 4), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2.5))
    a = np.asarray(big, float)
    rng = np.random.default_rng(number)  # Licks of flame in the edge
    noise = np.asarray(Image.fromarray(rng.integers(0, 256, (5, 7), "uint8")).resize(big.size, Image.BICUBIC), float) / 255 - .5
    heat = np.clip(a[..., 3] / 255 + noise * .35, 0, 1)
    alpha = np.clip((heat - .3) / .25, 0, 1)
    rgb = a[..., :3] / np.maximum(a[..., 3:], 1) * 255 + noise[..., None] * np.array([20, 110, 60])
    out = np.dstack([rgb, alpha * 255]).clip(0, 255).astype("uint8")
    save(name, Image.fromarray(out, "RGBA").resize(size, Image.LANCZOS))


def wreck():
    names = [f"lander/energy/urquanwreck-{n:03}.png" for n in range(4)]
    frames = np.stack([np.asarray(Image.open(HD / n).convert("RGBA")) for n in names])
    body = np.median(frames, axis=0)
    body[frames[..., 3].min(axis=0) < 200] = 0  # What is not solid in every frame is smoke.
    h, w = body.shape[:2]
    y, x = np.mgrid[:h, :w]
    for n, name in enumerate(names):
        smoke = np.zeros((h, w))
        for start, foot, drift in ((0, (w * .62, h * .3), 7), (.33, (w * .3, h * .55), -5), (.66, (w * .5, h * .35), 4)):
            for k in range(3):
                age = (start + n / 4 + k / 3) % 1
                cx, cy, r = foot[0] + drift * age * 2, foot[1] - age * h * .3, 3 + 9 * age
                smoke += .5 * (1 - age) * min(1, age * 5) * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / r ** 2)
        smoke *= np.minimum(1, np.minimum.reduce([x, y, w - 1 - x]) / 6)
        image = Image.fromarray(np.dstack([np.full((h, w), v) for v in (170, 170, 180)] + [np.clip(smoke, 0, .7) * 255]).astype("uint8"), "RGBA")
        image.alpha_composite(Image.fromarray(body.astype("uint8"), "RGBA"))
        save(name, image)


icon(2, devices())
icon(3, cargo())
icon(4, roster())
icon(5, BLUE + arrow(66, 12, True, .7) + arrow(130, 12, False, .7) + cartridge(56, 66, .84)
     + '<path d="M36 128H86V172H36ZM112 126L160 150L112 174Z" fill="#2040e0" stroke="#8098ff" stroke-width="3"/>')
icon(7, scan("red"), 1, "".join(gem(24 + 30 * n, 158 - 27 * n, 17, GEMS[c]) for n, c in enumerate((0, 2, 1, 3, 4, 0))))
icon(9, scan("green"), 1, dna())
icon(13, BLUE + cartridge(30, 92, 1.35) + arrow(98, 14, False, 1.2))
icon(14, BLUE + cartridge(30, 92, 1.35) + arrow(98, 10, True, 1.2))
icon(18, fight())
icon(26, human(), keep_red=True)
for number, speed in zip(range(38, 43), (-2, -1, 0, 1, 2)):
    icon(number, reading(speed))
for scale in ("big", "med", "sml"):
    for number in range(3):
        name = f"ships/androsynth/bubble-{scale}-{number:03}.png"
        save(name, bubble(Image.open(HD / name).size[0], number))
for number in range(13):
    flame(number)
wreck()

lines = (HD / "ATTRIBUTION.txt").read_text(encoding="utf-8").splitlines()
kept = [line for line in lines if not any(f"- {licence} " in line for licence in ("Custom", "Unknown", "None?"))]
# The wreck's smoke, a 14th, is only on the list of later versions: Kalponic Studio, custom licence.
assert len(lines) - len(kept) == 13, "the list has changed, so look for new images to replace"
note = "The browser build replaces the images whose entries had a custom, unknown or no licence with its own, under CC BY-NC-SA 2.5\nlike the rest: see web/tools/draw_art.py. Their entries are left out here."
(OUT / "ATTRIBUTION.txt").write_text("\n".join([*kept, "", note, ""]), encoding="utf-8")

"""Draws the two synthetic layout drawings used by the browser tests.

Both drawings are made up for testing. They show no real project, customer or survey data.
  fixtures/layout-clean.png   a clean drawing
  fixtures/layout-scan.jpg    the same drawing made to look like a scan: tilted, blurred, grainy, on grey paper

Plots in a row share their side walls, with a road above and below each row, as on a real layout.
Each plot is drawn to scale (0.8 px per sq.yd of width, 110 px deep), so a size that does not fit its
outline can be told apart from one that does. The lettering is kept small, as on a real layout sheet:
the reader treats large closed shapes as plots, so very large lettering would be mistaken for outlines.

Run:  python3 tests/make_layouts.py
"""
import os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "fixtures")

def font(size, bold=False):
    for name in (["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"] if bold else ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"]):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()

# (plot number, lines printed under the number, width in px)
ROWS = [
    [(10, ["100 SY"], 80), (12, ["900 SFT"], 80), (11, ["999 SY"], 240), (13, ["167 SY"], 134), (14, ["350 SY"], 160)],
    [(15, ["250"], 186), (16, ["200 SQ"], 214), (17, ["100 SY", "950 SFT"], 240), (18, ["15 SY"], 120), (19, ["180 SY"], 144)],
    [(31, ["100 SY"], 80), (32, ["900 SFT"], 80), (33, [], 128), (34, ["2000 SFT"], 178), (35, ["400 SY"], 80)],
]

def draw():
    W, H, D = 1150, 660, 110
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    d.rectangle([15, 15, W - 15, H - 15], outline="black", width=2)
    d.text((W // 2, 40), "SAMPLE LAYOUT PLAN - FOR TESTING ONLY", font=font(15, True), fill="black", anchor="mm")
    y = 85
    for row in ROWS:
        x = 70
        for no, lines, w in row:
            d.rectangle([x, y, x + w, y + D], outline="black", width=2)
            d.text((x + w // 2, y + 32), str(no), font=font(21, True), fill="black", anchor="mm")
            for i, t in enumerate(lines):
                d.text((x + w // 2, y + 66 + i * 20), t, font=font(13), fill="black", anchor="mm")
            x += w
        d.text((W // 2, y + D + 31), "40'-0\" WIDE ROAD", font=font(12), fill="black", anchor="mm")
        y += D + 70
    return im

def scan(im):
    random.seed(7)
    g = im.convert("L").rotate(0.5, resample=Image.BICUBIC, expand=False, fillcolor=255)
    g = g.filter(ImageFilter.GaussianBlur(0.6))
    px = g.load()
    for _ in range(g.width * g.height // 40):  # grain
        x, y = random.randrange(g.width), random.randrange(g.height)
        px[x, y] = max(0, min(255, px[x, y] + random.randint(-70, 40)))
    g = g.point(lambda v: int(38 + v * 0.80))  # grey paper, weaker ink
    return g.convert("RGB")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    im = draw()
    im.save(os.path.join(OUT, "layout-clean.png"))
    scan(im).save(os.path.join(OUT, "layout-scan.jpg"), quality=62)
    print("written", sorted(os.listdir(OUT)))

"""Lav delingsbilleder (og:image, 1200x627) til blogindlæg.

Læser og:title fra hvert blog/*.html og skriver img/og/<slug>.png.
Kør fra repo-roden:  python scripts/make-og-images.py
"""
import html
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "scripts" / "fonts"
OUT = ROOT / "img" / "og"
W, H = 1200, 627
PAD = 80

GREEN_DARK = "#1a3a2e"
GREEN_LIGHT = "#5a9e7e"
CREAM = "#f5f2ec"
CREAM_MUTED = (245, 242, 236, 170)


def font(name, size, weight, opsz=None):
    f = ImageFont.truetype(str(FONTS / name), size)
    axes = [a["name"] for a in f.get_variation_axes()]
    values = []
    for a in axes:
        a = a.decode() if isinstance(a, bytes) else a
        if a.lower().startswith("optical"):
            values.append(opsz or min(size, 144))
        elif a == "Weight":
            values.append(weight)
        elif a == "Softness":
            values.append(0)
        elif a == "Wonky":
            values.append(0)
    f.set_variation_by_axes(values)
    return f


def wrap(draw, text, f, max_w):
    lines, line = [], ""
    for word in text.split():
        test = f"{line} {word}".strip()
        if draw.textlength(test, font=f) <= max_w:
            line = test
        else:
            lines.append(line)
            line = word
    lines.append(line)
    return lines


def parse_title(raw):
    t = html.unescape(raw).replace(" | Enlevia", "").strip()
    t = re.sub(r"'([^']*)'", "\u2018\\1\u2019", t)
    m = re.match(r'^(Del \d+):\s*"?(.*?)"?$', t)
    if m:
        return f"Indsigter · {m.group(1)}", m.group(2)
    return "Indsigter", t


def render(eyebrow, title, out):
    img = Image.new("RGB", (W, H), GREEN_DARK)
    d = ImageDraw.Draw(img, "RGBA")

    # accentstreg i venstre side
    d.rectangle([0, 0, 12, H], fill=GREEN_LIGHT)

    eb = font("DMSans.ttf", 26, 500)
    d.text((PAD, PAD), eyebrow.upper(), font=eb, fill=GREEN_LIGHT)

    max_w = W - 2 * PAD
    for size in (76, 68, 60, 54, 48):
        tf = font("Fraunces.ttf", size, 400)
        lines = wrap(d, title, tf, max_w)
        if len(lines) <= 4:
            break
    line_h = int(size * 1.18)
    y = PAD + 70
    for line in lines:
        d.text((PAD, y), line, font=tf, fill=CREAM)
        y += line_h

    ff = font("DMSans.ttf", 26, 400)
    fb = font("Fraunces.ttf", 34, 600)
    fy = H - PAD - 30
    d.line([PAD, fy - 28, W - PAD, fy - 28], fill=(245, 242, 236, 60), width=1)
    d.text((PAD, fy), "Enlevia", font=fb, fill=CREAM)
    url = "enlevia.com/blog"
    d.text((W - PAD - d.textlength(url, font=ff), fy + 6), url, font=ff, fill=CREAM_MUTED)

    img.save(out, optimize=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for page in sorted((ROOT / "blog").glob("*.html")):
        m = re.search(r'<meta property="og:title" content="([^"]*)"', page.read_text(encoding="utf-8"))
        if not m:
            print(f"springer over (ingen og:title): {page.name}")
            continue
        eyebrow, title = parse_title(m.group(1))
        out = OUT / f"{page.stem}.png"
        render(eyebrow, title, out)
        print(f"{out.relative_to(ROOT)}  <-  {title}")


if __name__ == "__main__":
    main()

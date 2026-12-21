#!/usr/bin/env python3
"""Build one 1000x1500 Pinterest pin (JPEG, <= 300 KB) per eligible page at pins/<slug>.jpg.

Text-forward cards in the site palette (css/style.css) and fonts (Playfair Display
headings, Inter body, files in scripts/fonts/). Text on a card is only the page type
kicker, the page H1, one sub line taken from the page's own meta description, and the
site name. A card may carry a chart the site's own generate_*_chart.py scripts made for
that page (a /images/blog/ chart already on the page). No photos, covers or logos.

Run:  python3 scripts/build_pins.py            (all pages)
      python3 scripts/build_pins.py --url https://musicofthe70s.net/blog/songs/...
"""
import re
import sys
import zlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pinterest_common as pc  # noqa: E402

W, H = 1000, 1500
MARGIN = 80
CONTENT_W = W - 2 * MARGIN
MAX_BYTES = 300 * 1024
FONTS = pc.ROOT / "scripts" / "fonts"

# Site palette (css/style.css :root). Four colour variants.
VARIANTS = [
    dict(name="navy", bg="#1a1a2e", title="#f0e6d3", accent="#f5a623", sub="#d9cfbd", ring="#23234a", panel="#1a1a2e"),
    dict(name="blue", bg="#0f3460", title="#f0e6d3", accent="#f5a623", sub="#e3d9c6", ring="#1b4a80", panel="#1a1a2e"),
    dict(name="gold", bg="#f5a623", title="#1a1a2e", accent="#1a1a2e", sub="#16213e", ring="#f8b94f", panel="#1a1a2e"),
    dict(name="warm", bg="#e8956d", title="#1a1a2e", accent="#1a1a2e", sub="#16213e", ring="#efab8a", panel="#1a1a2e"),
]


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def luminance(rgb):
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = luminance(hex_rgb(a)), luminance(hex_rgb(b))
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


for _v in VARIANTS:  # weak contrast is a build error, not a review finding
    for _k in ("title", "accent", "sub"):
        assert contrast(_v[_k], _v["bg"]) >= 4.5, (_v["name"], _k, contrast(_v[_k], _v["bg"]))


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, fname, sizes, width, max_lines):
    """Largest size from `sizes` (descending) whose wrapped text fits width and max_lines."""
    for s in sizes:
        f = font(fname, s)
        lines = wrap(draw, text, f, width)
        if len(lines) <= max_lines and all(draw.textlength(l, font=f) <= width for l in lines):
            return f, lines, s
    f = font(fname, sizes[-1])
    return f, wrap(draw, text, f, width), sizes[-1]


ABBR = {"no", "u.s", "st", "mr", "mrs", "dr", "vs", "jr", "sr", "ft"}


def first_sentence(text):
    for m in re.finditer(r"([.!?])\s+(?=[A-Z0-9\"'])", text):
        head = text[:m.start() + 1]
        last = head.split()[-1].rstrip(".!?").lower()
        if len(last) == 1 or last in ABBR:
            continue
        return head
    return text


def sub_line(desc, limit=170):
    s = first_sentence(desc).strip()
    if len(s) <= limit:
        return s
    best = None
    for m in re.finditer(r"[,;:]| - | – ", s):
        if 60 <= m.start() <= limit:
            best = m.start()
    if best:
        return s[:best].rstrip(" ,;:") + "."
    cut = s[:limit].rsplit(" ", 1)[0].rstrip(" ,;:")
    return cut + "…"


def spaced(draw, xy, text, fnt, fill, tracking):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x


def spaced_width(draw, text, fnt, tracking):
    return sum(draw.textlength(c, font=fnt) + tracking for c in text) - tracking


def rings(draw, cx, cy, radii, color, width=3):
    for r in radii:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=width)


def render(url, info, out_path):
    key = pc.last_segment(url)
    var = VARIANTS[zlib.crc32(key.encode()) % len(VARIANTS)]
    img = Image.new("RGB", (W, H), var["bg"])
    d = ImageDraw.Draw(img)
    kicker = pc.kicker_for(url)
    title = info["title"]
    sub = sub_line(info["description"])
    chart = Image.open(pc.ROOT / info["chart"]).convert("RGB") if info.get("chart") else None

    # decoration: vinyl rings, kept low contrast so text stays clear
    if chart:
        rings(d, W, 0, range(160, 900, 80), var["ring"])
    else:
        rings(d, W - 40, H - 120, range(140, 1000, 90), var["ring"])
        d.ellipse([W - 40 - 36, H - 120 - 36, W - 40 + 36, H - 120 + 36], fill=var["accent"])
        d.ellipse([W - 40 - 8, H - 120 - 8, W - 40 + 8, H - 120 + 8], fill=var["bg"])

    year = re.search(r"\b(19[67]\d)\b", title)
    if year and kicker == "YEAR" and not chart:
        gf = font("PlayfairDisplay-Black.ttf", 330)
        gw = d.textlength(year.group(1), font=gf)
        d.text((MARGIN - 8, 980), year.group(1), font=gf, fill=var["ring"])
        del gw

    # kicker pill
    kf = font("Inter-Bold.ttf", 30)
    kw = spaced_width(d, kicker, kf, 5)
    d.rounded_rectangle([MARGIN, 90, MARGIN + kw + 56, 90 + 58], radius=29, fill=var["accent"])
    spaced(d, (MARGIN + 28, 90 + 11), kicker, kf, var["bg"], 5)

    # title + sub
    if chart:
        t_sizes, t_lines, t_bottom = list(range(104, 55, -4)), 4, 600
        s_sizes, s_lines, s_bottom = list(range(40, 29, -2)), 4, 825
    else:
        t_sizes, t_lines, t_bottom = list(range(124, 63, -4)), 6, 860
        s_sizes, s_lines, s_bottom = list(range(44, 31, -2)), 5, 1230
    y = 215
    for s in t_sizes:
        tf, tl, ts = fit(d, title, "PlayfairDisplay-Black.ttf", [s], CONTENT_W, t_lines)
        if len(tl) <= t_lines and y + int(len(tl) * ts * 1.16) <= t_bottom:
            break
    lh = int(ts * 1.16)
    for s in s_sizes:
        sf, sl, ss = fit(d, sub, "Inter-Regular.ttf", [s], CONTENT_W, s_lines)
        if len(sl) <= s_lines and y + len(tl) * lh + 86 + int(len(sl) * ss * 1.45) <= s_bottom:
            break
    if not chart and not (year and kicker == "YEAR"):
        block = len(tl) * lh + 86 + int(len(sl) * ss * 1.45)
        y = max(215, (200 + 1320 - block) // 2)
    for line in tl:
        d.text((MARGIN, y), line, font=tf, fill=var["title"])
        y += lh
    d.rectangle([MARGIN, y + 36, MARGIN + 120, y + 42], fill=var["accent"])
    y += 86
    for line in sl:
        d.text((MARGIN, y), line, font=sf, fill=var["sub"])
        y += int(ss * 1.45)
    text_bottom = y

    if chart:
        cw = CONTENT_W
        ch = round(chart.height * cw / chart.width)
        cy = 860
        assert text_bottom <= cy - 10, (url, text_bottom)
        d.rounded_rectangle([MARGIN - 6, cy - 6, MARGIN + cw + 6, cy + ch + 6], radius=14, fill=var["accent"])
        img.paste(chart.resize((cw, ch), Image.LANCZOS), (MARGIN, cy))
        # round the chart corners by re-masking the corner pixels is overkill; square panel is fine

    # footer
    d.rectangle([MARGIN, 1398, W - MARGIN, 1401], fill=var["accent"])
    ff = font("Inter-Bold.ttf", 36)
    d.text((MARGIN, 1418), "musicofthe70s.net", font=ff, fill=var["title"])

    for q in (88, 82, 76, 70, 64, 58, 52):
        img.save(out_path, "JPEG", quality=q, optimize=True, subsampling=0 if q >= 76 else 2)
        if out_path.stat().st_size <= MAX_BYTES - 8 * 1024:
            break
    assert out_path.stat().st_size <= MAX_BYTES, (out_path, out_path.stat().st_size)
    return len(tl), len(sl)


def main():
    only = None
    if "--url" in sys.argv:
        only = sys.argv[sys.argv.index("--url") + 1]
    urls = pc.eligible_urls()
    slugs = pc.pin_slug_map(urls)
    pc.PINS_DIR.mkdir(exist_ok=True)
    n = 0
    for u in urls:
        if only and u != only:
            continue
        info = pc.read_page(u)
        if not info["title"] or not info["description"]:
            sys.exit(f"missing H1 or meta description: {u}")
        render(u, info, pc.PINS_DIR / f"{slugs[u]}.jpg")
        n += 1
    if not only:
        keep = {f"{s}.jpg" for s in slugs.values()}
        for f in pc.PINS_DIR.glob("*.jpg"):
            if f.name not in keep:
                f.unlink()
                print(f"removed stale pin {f.name}")
    print(f"built {n} pins in {pc.PINS_DIR}")


if __name__ == "__main__":
    main()

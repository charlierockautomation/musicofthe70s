#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/steve-miller-band-songs/.
1. steve-miller-band-single-peaks: US Hot 100 peaks of the nine Steve Miller Band singles that entered the Hot 100 from 1970 to 1977.
2. steve-miller-band-album-peaks: US Billboard 200 peaks of the six studio albums of 1970-77.
Numbers from the Wikipedia Steve Miller Band discography tables and the album and song pages (opened 2026-12-20, raw text in .base/step-5.43/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_steve_miller_band_chart.py
"""
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images/blog"
SRCSET = OUT / "srcset"
BG, GOLD, TEXT, MUTED, BORDER = "#1a1a2e", "#f5a623", "#f0e6d3", "#9ca3af", "#2d3561"
plt.rcParams["font.family"] = "DejaVu Sans"

SINGLES = [("The Joker (1973)", 1), ("Rock'n Me (1976)", 1), ("Fly Like an Eagle (1976)", 2),
           ("Jet Airliner (1977)", 8), ("Take the Money and Run (1976)", 11), ("Swingtown (1977)", 17),
           ("Jungle Love (1977)", 23), ("Your Cash Ain't Nothin' but Trash (1974)", 51),
           ("Going to the Country (1970)", 69)]
ALBUMS = [("The Joker (1973)", 2), ("Book of Dreams (1977)", 2), ("Fly Like an Eagle (1976)", 3),
          ("Number 5 (1970)", 23), ("Rock Love (1971)", 82), ("Recall the Beginning (1972)", 109)]


def save(fig, stub, w):
    jpg = OUT / f"{stub}-{w}w.jpg" if w == 1200 else SRCSET / f"{stub}-{w}w.jpg"
    fig.savefig(jpg, format="jpg", facecolor=BG)
    fig.savefig(SRCSET / f"{stub}-{w}w.webp", format="webp", facecolor=BG)
    plt.close(fig)


def chart(w, rows, xmax, ticks, xlabel, title_long, title_short, stub):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(rows))
    fs = max(7, w / 100)
    for y, (name, us) in enumerate(rows):
        ax.hlines(y, xmax, us, color=BORDER, linewidth=max(2, w / 300), zorder=2)
        ax.plot(us, y, "o", color=GOLD, markersize=5 if w < 800 else max(7, w / 100), zorder=4)
        ax.text(us - xmax * 0.02, y, f"No. {us}" if w >= 800 else f"{us}", va="center", ha="left",
                color=GOLD, fontsize=fs if w >= 800 else 6.5, fontweight="bold")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(6.5, w / 100))
    ax.set_ylim(-0.7, len(rows) - 0.3)
    ax.set_xlim(xmax, -xmax * 0.14)
    ax.set_xticks(ticks)
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 110))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel(xlabel, color=MUTED, fontsize=max(8, w / 115))
    ax.set_title(title_long if w >= 800 else title_short, color=TEXT, fontsize=max(11, w / 80),
                 fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, stub, w)


STUBS = ("steve-miller-band-single-peaks", "steve-miller-band-album-peaks")
for w in (1200, 800, 400):
    chart(w, SINGLES, 75, [75, 50, 25, 10, 1], "Hot 100 peak (right is higher)",
          "Steve Miller Band 70s Single Peaks in the US", "Steve Miller Band Singles", STUBS[0])
    chart(w, ALBUMS, 115, [115, 75, 50, 25, 10, 2], "Billboard 200 peak (right is higher)",
          "Steve Miller Band 70s Album Peaks in the US", "Steve Miller Band Albums", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

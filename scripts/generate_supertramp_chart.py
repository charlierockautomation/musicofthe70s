#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/supertramp-songs/.
1. supertramp-hot100-peaks: US Hot 100 peaks of the five Supertramp singles that reached the Hot 100.
2. supertramp-uk-peaks: UK Singles Chart peaks of the five Supertramp singles that charted in the UK in the decade.
Numbers from the Wikipedia Supertramp discography singles table (UK and US columns) and the Bloody Well Right,
Dreamer, Give a Little Bit, The Logical Song and Breakfast in America album and song pages
(opened 2026-12-23, raw text in .base/step-5.48/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_supertramp_chart.py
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

US = [("The Logical Song", 6), ("Take the Long Way Home", 10), ("Give a Little Bit (1977)", 15),
      ("Goodbye Stranger", 15), ("Bloody Well Right (1975)", 35)]
UK = [("The Logical Song", 7), ("Breakfast in America", 9), ("Dreamer (1974)", 13),
      ("Give a Little Bit (1977)", 29), ("Goodbye Stranger", 57)]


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
    for y, (name, pk) in enumerate(rows):
        ax.hlines(y, xmax, pk, color=BORDER, linewidth=max(2, w / 300), zorder=2)
        ax.plot(pk, y, "o", color=GOLD, markersize=5 if w < 800 else max(7, w / 100), zorder=4)
        ax.text(pk - xmax * 0.02, y, f"No. {pk}" if w >= 800 else f"{pk}", va="center", ha="left",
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


STUBS = ("supertramp-hot100-peaks", "supertramp-uk-peaks")
for w in (1200, 800, 400):
    chart(w, US, 40, [40, 30, 20, 10, 1], "Hot 100 peak (right is higher)",
          "Supertramp 70s Singles on the US Hot 100", "Supertramp US Singles", STUBS[0])
    chart(w, UK, 60, [60, 50, 40, 30, 20, 10, 1], "UK Singles Chart peak (right is higher)",
          "Supertramp 70s Singles on the UK Chart", "Supertramp UK Singles", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

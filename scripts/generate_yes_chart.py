#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/yes-songs/.
1. yes-hot100-peaks: US Hot 100 peaks of the 4 Yes singles of 1970-79 that reached the Hot 100.
2. yes-album-peaks: Billboard 200 peaks of the seven 1971-78 studio albums that charted in the US.
Numbers from the Wikipedia Yes discography page (opened 2026-12-27).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_yes_chart.py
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

HOT = [("Roundabout (1972 single)", 13), ("Your Move (1971 single)", 40), ("And You and I (1972 single)", 42),
       ("America (1972 single)", 46)]
HOT.sort(key=lambda r: r[1])
ALB = [("Close to the Edge (1972)", 3), ("Fragile (1971)", 4), ("Relayer (1974)", 5), ("Tales from Topographic Oceans (1973)", 6),
       ("Going for the One (1977)", 8), ("Tormato (1978)", 10), ("The Yes Album (1971)", 40)]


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


STUBS = ("yes-hot100-peaks", "yes-album-peaks")
for w in (1200, 800, 400):
    chart(w, HOT, 50, [50, 45, 40, 35, 30, 25, 20, 15, 10, 5, 1], "Hot 100 peak (right is higher)",
          "Yes Singles on the US Hot 100, 1971 to 1972", "Yes US Singles", STUBS[0])
    chart(w, ALB, 50, [50, 45, 40, 35, 30, 25, 20, 15, 10, 5, 1], "Billboard 200 peak (right is higher)",
          "Yes 70s Studio Albums on the Billboard 200", "Yes US Albums", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

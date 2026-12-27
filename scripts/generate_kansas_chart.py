#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/kansas-songs/.
1. kansas-hot100-peaks: US Hot 100 peaks of the 6 singles from the 1974-79 studio albums.
2. kansas-album-peaks: Billboard 200 peaks of the six 1974-79 studio albums.
Numbers from the Wikipedia Kansas discography page (opened 2026-12-26).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_kansas_chart.py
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

HOT = [("Dust in the Wind (1977)", 6), ("Carry On Wayward Son (1976)", 11), ("People of the South Wind (1979)", 23),
       ("Point of Know Return (1977)", 28), ("Reason to Be (1979)", 52), ("Portrait (He Knew) (1977)", 64)]
HOT.sort(key=lambda r: r[1])
ALB = [("Point of Know Return (1977)", 4), ("Leftoverture (1976)", 5), ("Monolith (1979)", 10),
       ("Song for America (1975)", 57), ("Masque (1975)", 70), ("Kansas (1974)", 174)]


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


STUBS = ("kansas-hot100-peaks", "kansas-album-peaks")
for w in (1200, 800, 400):
    chart(w, HOT, 100, [100, 90, 80, 70, 60, 50, 40, 30, 20, 10, 1], "Hot 100 peak (right is higher)",
          "Kansas Singles on the US Hot 100, 1976 to 1979", "Kansas US Singles", STUBS[0])
    chart(w, ALB, 180, [180, 160, 140, 120, 100, 80, 60, 40, 20, 1], "Billboard 200 peak (right is higher)",
          "Kansas 70s Studio Albums on the Billboard 200", "Kansas US Albums", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

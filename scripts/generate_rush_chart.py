#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/rush-songs/.
1. rush-album-peaks: Billboard 200 peaks of the 7 studio and live albums of 1974-78.
2. rush-canada-peaks: Canadian Albums Chart peaks of the same 7 albums.
Numbers from the Wikipedia Rush discography (opened 2026-12-09, raw text in .base/step-5.30/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_rush_chart.py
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

# (label, Billboard 200 peak)
US = [("All the World's a Stage (1976)", 40), ("A Farewell to Kings (1977)", 33), ("Hemispheres (1978)", 47),
      ("2112 (1976)", 61), ("Rush (1974)", 105), ("Fly by Night (1975)", 113), ("Caress of Steel (1975)", 148)]
US.sort(key=lambda r: r[1])
# (label, Canadian Albums Chart peak)
CAN = [("2112 (1976)", 5), ("All the World's a Stage (1976)", 6), ("Fly by Night (1975)", 9),
       ("A Farewell to Kings (1977)", 11), ("Hemispheres (1978)", 14), ("Caress of Steel (1975)", 60),
       ("Rush (1974)", 86)]
CAN.sort(key=lambda r: r[1])


def save(fig, stub, w):
    jpg = OUT / f"{stub}-{w}w.jpg" if w == 1200 else SRCSET / f"{stub}-{w}w.jpg"
    fig.savefig(jpg, format="jpg", facecolor=BG)
    fig.savefig(SRCSET / f"{stub}-{w}w.webp", format="webp", facecolor=BG)
    plt.close(fig)


def style(ax, w, xlabel, title):
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 110))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel(xlabel, color=MUTED, fontsize=max(8, w / 115))
    ax.set_title(title, color=TEXT, fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")


def dumbbell(w, rows, xmax, ticks, xlabel, title_long, title_short, stub):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(rows))
    ys = range(len(rows))
    for y, (name, pk) in zip(ys, rows):
        ax.hlines(y, xmax, pk, color=GOLD, linewidth=max(2, w / 300), zorder=3)
        ax.plot(pk, y, "o", color=GOLD, markersize=max(6, w / 120), zorder=4)
        ax.text(pk - xmax * 0.02, y, f"No. {pk}", va="center", ha="left", color=TEXT,
                fontsize=max(7, w / 100), fontweight="bold")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(6.0, w / 115))
    ax.set_xlim(xmax, -xmax * 0.12)
    ax.set_xticks(ticks)
    style(ax, w, xlabel, title_long if w >= 800 else title_short)
    fig.tight_layout(pad=1.4)
    save(fig, stub, w)


STUBS = ("rush-album-peaks", "rush-canada-peaks")
for w in (1200, 800, 400):
    dumbbell(w, US, 150, [150, 120, 90, 60, 30, 1], "Billboard 200 peak (right is higher)",
             "Rush in the 70s: US Album Peaks", "Rush US Albums", STUBS[0])
    dumbbell(w, CAN, 90, [90, 75, 60, 45, 30, 15, 1], "Canadian Albums Chart peak (right is higher)",
             "Rush in the 70s: Canadian Album Peaks", "Rush Canada Albums", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/simon-and-garfunkel-songs/.
1. simon-garfunkel-hot100-peaks: Billboard Hot 100 peaks of the six Simon & Garfunkel singles that charted 1970-1975.
2. simon-garfunkel-album-peaks: US and UK album peaks of the two albums released 1970-1979.
Numbers from Wikipedia's "Simon & Garfunkel discography" singles and albums tables (checked 2026-11-28).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_simon_garfunkel_chart.py
"""
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images/blog"
SRCSET = OUT / "srcset"
BG, GOLD, WARM, TEXT, MUTED, BORDER = "#1a1a2e", "#f5a623", "#e8956d", "#f0e6d3", "#9ca3af", "#2d3561"
plt.rcParams["font.family"] = "DejaVu Sans"

HOT = [("Bridge Over Troubled Water (1970)", 1), ("Cecilia (1970)", 4), ("My Little Town (1975)", 9),
       ("El Condor Pasa (1970)", 18), ("For Emily, Whenever I May Find Her, live (1972)", 53),
       ("America, single mix (1972)", 97)]
ALBUMS = [("Bridge Over\nTroubled Water\n1970", 1, 1), ("Greatest Hits\n1972", 5, 2)]


def save(fig, stub, w):
    jpg = OUT / f"{stub}-{w}w.jpg" if w == 1200 else SRCSET / f"{stub}-{w}w.jpg"
    fig.savefig(jpg, format="jpg", facecolor=BG)
    fig.savefig(SRCSET / f"{stub}-{w}w.webp", format="webp", facecolor=BG)
    plt.close(fig)


def hot(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(HOT))
    ys = range(len(rows))
    for y, (name, pk) in zip(ys, rows):
        c = GOLD if pk <= 10 else WARM
        ax.hlines(y, 101, pk, color=c, linewidth=max(2, w / 300), zorder=3)
        ax.plot(pk, y, "o", color=c, markersize=max(6, w / 110), zorder=4)
        ax.text(pk - 2.5, y, f"No. {pk}", va="center", ha="left", color=TEXT, fontsize=max(8, w / 100), fontweight="bold")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(6, w / 120))
    ax.set_xlim(101, -10)
    ax.set_xticks([100, 75, 50, 25, 10, 1])
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 110))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel("Billboard Hot 100 peak (right is higher)", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Simon & Garfunkel 70s Singles: Hot 100 Peaks" if w >= 800 else "S&G 70s Hot 100 Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "simon-garfunkel-hot100-peaks", w)


def albums(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    bw = 0.34
    for i, (name, us, uk) in enumerate(ALBUMS):
        for dx, pk, c, lab in ((-bw / 2, us, GOLD, "US"), (bw / 2, uk, WARM, "UK")):
            h = 11 - pk
            ax.bar(i + dx, h, width=bw, color=c, zorder=3, label=lab if i == 0 else None)
            ax.text(i + dx, h + 0.2, f"No. {pk}", ha="center", va="bottom", color=TEXT,
                    fontsize=max(8, w / 95), fontweight="bold")
    ax.set_xticks(range(len(ALBUMS)))
    ax.set_xticklabels([a[0] for a in ALBUMS], color=TEXT, fontsize=max(7, w / 105))
    ax.set_ylim(0, 12.5)
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.set_ylabel("Taller bar = higher peak", color=MUTED, fontsize=max(8, w / 115))
    ax.legend(facecolor=BG, edgecolor=BORDER, labelcolor=TEXT, fontsize=max(8, w / 110), loc="upper right")
    ax.set_title("Simon & Garfunkel 70s Albums: US and UK Peaks" if w >= 800 else "S&G 70s Album Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "simon-garfunkel-album-peaks", w)


for w in (1200, 800, 400):
    hot(w)
    albums(w)
for stub in ("simon-garfunkel-hot100-peaks", "simon-garfunkel-album-peaks"):
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

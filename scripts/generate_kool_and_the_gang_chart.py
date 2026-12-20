#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/kool-and-the-gang-songs/.
1. kool-and-the-gang-single-peaks: US Hot 100 peaks of the eleven Kool & the Gang singles that entered the Hot 100 from 1970 to early 1980.
2. kool-and-the-gang-album-peaks: US Billboard 200 peaks of the eight albums of 1972-79 that reached it.
Numbers from the Wikipedia Kool & the Gang discography tables (opened 2026-12-20, raw text in .base/step-5.41/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_kool_and_the_gang_chart.py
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

SINGLES = [("Jungle Boogie (1973)", 4), ("Too Hot (1979)", 5), ("Hollywood Swinging (1974)", 6),
           ("Ladies' Night (1979)", 8), ("Funky Stuff (1973)", 29), ("Spirit of the Boogie (1975)", 35),
           ("Higher Plane (1974)", 37), ("Caribbean Festival (1975)", 55), ("Rhyme Tyme People (1974)", 63),
           ("Love & Understanding (1976)", 77), ("Funky Man (1970)", 87)]
ALBUMS = [("Ladies' Night (1979)", 13), ("Wild and Peaceful (1973)", 33), ("Spirit of the Boogie (1975)", 48),
          ("Light of Worlds (1974)", 63), ("Love & Understanding (1976)", 68), ("Open Sesame (1976)", 110),
          ("Good Times (1972)", 142), ("The Force (1977)", 142)]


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


STUBS = ("kool-and-the-gang-single-peaks", "kool-and-the-gang-album-peaks")
for w in (1200, 800, 400):
    chart(w, SINGLES, 100, [100, 75, 50, 25, 4], "Hot 100 peak (right is higher)",
          "Kool & the Gang 70s Single Peaks in the US", "Kool & the Gang Singles", STUBS[0])
    chart(w, ALBUMS, 150, [150, 100, 50, 13], "Billboard 200 peak (right is higher)",
          "Kool & the Gang 70s Album Peaks in the US", "Kool & the Gang Albums", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/bruce-springsteen-songs/.
1. springsteen-album-peaks: Billboard 200 peaks of four Springsteen albums released 1973 to 1978.
2. springsteen-hot100-peaks: Billboard Hot 100 peaks of eight 1970s singles of songs Springsteen wrote,
   his own four singles plus the Manfred Mann's Earth Band, Pointer Sisters and Patti Smith Group hits.
Numbers from Wikipedia's "Bruce Springsteen discography" and the song pages (checked 2026-11-30).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_springsteen_chart.py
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

ALBUMS = [("Greetings from\nAsbury Park\n1973", 60), ("The Wild, the\nInnocent\n1973", 59),
          ("Born to Run\n1975", 3), ("Darkness on the\nEdge of Town\n1978", 5)]
# (label, peak, own recording?)
HOT100 = [("Blinded by the Light, Manfred Mann (1977)", 1, False), ("Fire, Pointer Sisters (1979)", 2, False),
          ("Because the Night, Patti Smith Group (1978)", 13, False), ("Born to Run (1975)", 23, True),
          ("Prove It All Night (1978)", 33, True), ("Spirit in the Night, Manfred Mann (1977)", 40, False),
          ("Badlands (1978)", 42, True), ("Tenth Avenue Freeze-Out (1975)", 83, True)]


def save(fig, stub, w):
    jpg = OUT / f"{stub}-{w}w.jpg" if w == 1200 else SRCSET / f"{stub}-{w}w.jpg"
    fig.savefig(jpg, format="jpg", facecolor=BG)
    fig.savefig(SRCSET / f"{stub}-{w}w.webp", format="webp", facecolor=BG)
    plt.close(fig)


def albums(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    xs = range(len(ALBUMS))
    heights = [64 - pk for _, pk in ALBUMS]
    colors = [GOLD if pk <= 5 else WARM for _, pk in ALBUMS]
    ax.bar(xs, heights, color=colors, zorder=3, width=0.5)
    for x, (_, pk), h in zip(xs, ALBUMS, heights):
        ax.text(x, h + 1, f"No. {pk}", ha="center", va="bottom", color=TEXT, fontsize=max(9, w / 80), fontweight="bold")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([a[0] for a in ALBUMS], color=TEXT, fontsize=max(6, w / 120))
    ax.set_ylim(0, 70)
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.set_ylabel("Taller bar = higher peak", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Springsteen in the 70s: US Album Peaks" if w >= 800 else "Springsteen US Album Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "springsteen-album-peaks", w)


def hot100(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(HOT100))
    ys = range(len(rows))
    for y, (name, pk, own) in zip(ys, rows):
        c = GOLD if own else WARM
        ax.hlines(y, 90, pk, color=c, linewidth=max(2, w / 300), zorder=3)
        ax.plot(pk, y, "o", color=c, markersize=max(6, w / 110), zorder=4)
        ax.text(pk - 1.5, y, f"No. {pk}", va="center", ha="left", color=TEXT, fontsize=max(7, w / 105), fontweight="bold")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(6, w / 125))
    ax.set_xlim(90, -12)
    ax.set_xticks([80, 60, 40, 20, 1])
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 110))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel("Billboard Hot 100 peak (right is higher). Gold = Springsteen's own single", color=MUTED,
                  fontsize=max(8, w / 115))
    ax.set_title("Springsteen Songs: Hot 100 Peaks" if w >= 800 else "Springsteen Hot 100 Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "springsteen-hot100-peaks", w)


for w in (1200, 800, 400):
    albums(w)
    hot100(w)
for stub in ("springsteen-album-peaks", "springsteen-hot100-peaks"):
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

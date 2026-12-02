#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/lynyrd-skynyrd-songs/.
1. lynyrd-skynyrd-album-peaks: Billboard 200 peaks of the six albums released 1973 to 1977.
2. lynyrd-skynyrd-hot100-peaks: Billboard Hot 100 peaks of the seven Lynyrd Skynyrd singles that charted 1974 to 1978.
Numbers from Wikipedia's "Lynyrd Skynyrd discography" (opened 2026-12-01, raw text in .base/step-5.18/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_lynyrd_skynyrd_chart.py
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

ALBUMS = [("Pronounced\n1973", 27), ("Second\nHelping\n1974", 12), ("Nuthin'\nFancy\n1975", 9),
          ("Gimme Back\nMy Bullets\n1976", 20), ("One More\nfrom the Road\n1976 (live)", 9),
          ("Street\nSurvivors\n1977", 5)]
# (label, peak, studio single?)
HOT100 = [("Sweet Home Alabama (1974)", 8, True), ("What's Your Name (1977)", 13, True),
          ("Free Bird (1974)", 19, True), ("Saturday Night Special (1975)", 27, True),
          ("Free Bird, live (1976)", 38, False), ("You Got That Right (1978)", 69, True),
          ("Double Trouble (1976)", 80, True)]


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
    heights = [34 - pk for _, pk in ALBUMS]
    colors = [GOLD if pk <= 9 else WARM for _, pk in ALBUMS]
    ax.bar(xs, heights, color=colors, zorder=3, width=0.55)
    for x, (_, pk), h in zip(xs, ALBUMS, heights):
        ax.text(x, h + 0.6, f"No. {pk}", ha="center", va="bottom", color=TEXT, fontsize=max(9, w / 80), fontweight="bold")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([a[0] for a in ALBUMS], color=TEXT, fontsize=max(5.5, w / 140))
    ax.set_ylim(0, 38)
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.set_ylabel("Taller bar = higher peak", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Lynyrd Skynyrd in the 70s: US Album Peaks" if w >= 800 else "Skynyrd US Album Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "lynyrd-skynyrd-album-peaks", w)


def hot100(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(HOT100))
    ys = range(len(rows))
    for y, (name, pk, studio) in zip(ys, rows):
        c = GOLD if studio else WARM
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
    ax.set_xlabel("Billboard Hot 100 peak (right is higher). Gold = studio single, orange = live single", color=MUTED,
                  fontsize=max(8, w / 115))
    ax.set_title("Lynyrd Skynyrd Songs: Hot 100 Peaks" if w >= 800 else "Skynyrd Hot 100 Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "lynyrd-skynyrd-hot100-peaks", w)


for w in (1200, 800, 400):
    albums(w)
    hot100(w)
for stub in ("lynyrd-skynyrd-album-peaks", "lynyrd-skynyrd-hot100-peaks"):
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

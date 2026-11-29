#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/creedence-clearwater-revival-songs/.
1. ccr-album-peaks: Billboard 200 peaks of the three CCR studio albums released 1970 to 1972.
2. ccr-hot100-peaks: Billboard Hot 100 peaks of the 1970 to 1972 singles that reached the top 40.
Numbers from Wikipedia's "Creedence Clearwater Revival discography" albums and singles tables (checked 2026-11-29).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_ccr_chart.py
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

ALBUMS = [("Cosmo's\nFactory\n1970", 1), ("Pendulum\n1970", 5), ("Mardi Gras\n1972", 12)]
HOT100 = [("Travelin' Band (1970)", 2), ("Lookin' Out My Back Door (1970)", 2), ("Up Around the Bend (1970)", 4),
          ("Sweet Hitch-Hiker (1971)", 6), ("Have You Ever Seen the Rain (1971)", 8), ("Someday Never Comes (1972)", 25)]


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
    heights = [21 - pk for _, pk in ALBUMS]
    colors = [GOLD if pk <= 5 else WARM for _, pk in ALBUMS]
    ax.bar(xs, heights, color=colors, zorder=3, width=0.5)
    for x, (_, pk), h in zip(xs, ALBUMS, heights):
        ax.text(x, h + 0.4, f"No. {pk}", ha="center", va="bottom", color=TEXT, fontsize=max(9, w / 80), fontweight="bold")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([a[0] for a in ALBUMS], color=TEXT, fontsize=max(7, w / 100))
    ax.set_ylim(0, 23.5)
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.set_ylabel("Taller bar = higher peak", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("CCR Songs of the 70s: US Album Peaks" if w >= 800 else "CCR US Album Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "ccr-album-peaks", w)


def hot100(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(HOT100))
    ys = range(len(rows))
    for y, (name, pk) in zip(ys, rows):
        c = GOLD if pk <= 5 else WARM
        ax.hlines(y, 41, pk, color=c, linewidth=max(2, w / 300), zorder=3)
        ax.plot(pk, y, "o", color=c, markersize=max(6, w / 110), zorder=4)
        ax.text(pk - 1, y, f"No. {pk}", va="center", ha="left", color=TEXT, fontsize=max(8, w / 100), fontweight="bold")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(7, w / 105))
    ax.set_xlim(41, -5)
    ax.set_xticks([40, 30, 20, 10, 5, 1])
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 110))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel("Billboard Hot 100 peak (right is higher)", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("CCR 70s Singles: Hot 100 Peaks" if w >= 800 else "CCR Hot 100 Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "ccr-hot100-peaks", w)


for w in (1200, 800, 400):
    albums(w)
    hot100(w)
for stub in ("ccr-album-peaks", "ccr-hot100-peaks"):
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

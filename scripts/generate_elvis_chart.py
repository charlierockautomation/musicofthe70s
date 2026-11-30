#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/elvis-presley-songs/.
1. elvis-album-peaks: Billboard 200 peaks of six Elvis Presley albums released 1970 to 1977.
2. elvis-hot100-peaks: Billboard Hot 100 peaks of ten 1970 to 1977 singles that reached the top 20.
Numbers from Wikipedia's "Elvis Presley singles discography" and "Elvis Presley albums discography" (checked 2026-11-30).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_elvis_chart.py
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

ALBUMS = [("On Stage\n1970", 13), ("Elvis Country\n1971", 12), ("Madison Sq.\nGarden 1972", 11),
          ("Aloha From\nHawaii 1973", 1), ("Promised\nLand 1975", 47), ("Moody Blue\n1977", 3)]
HOT100 = [("Burning Love (1972)", 2), ("The Wonder of You (1970)", 9), ("You Don't Have to Say You Love Me (1970)", 11),
          ("Promised Land (1974)", 14), ("Kentucky Rain (1970)", 16), ("Steamroller Blues (1973)", 17),
          ("If You Talk in Your Sleep (1974)", 17), ("Way Down (1977)", 18), ("My Boy (1975)", 20),
          ("Separate Ways (1972)", 20)]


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
    heights = [51 - pk for _, pk in ALBUMS]
    colors = [GOLD if pk <= 5 else WARM for _, pk in ALBUMS]
    ax.bar(xs, heights, color=colors, zorder=3, width=0.55)
    for x, (_, pk), h in zip(xs, ALBUMS, heights):
        ax.text(x, h + 1, f"No. {pk}", ha="center", va="bottom", color=TEXT, fontsize=max(9, w / 80), fontweight="bold")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([a[0] for a in ALBUMS], color=TEXT, fontsize=max(6, w / 120))
    ax.set_ylim(0, 56)
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.set_ylabel("Taller bar = higher peak", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Elvis in the 70s: US Album Peaks" if w >= 800 else "Elvis US Album Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "elvis-album-peaks", w)


def hot100(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(HOT100))
    ys = range(len(rows))
    for y, (name, pk) in zip(ys, rows):
        c = GOLD if pk <= 10 else WARM
        ax.hlines(y, 26, pk, color=c, linewidth=max(2, w / 300), zorder=3)
        ax.plot(pk, y, "o", color=c, markersize=max(6, w / 110), zorder=4)
        ax.text(pk - 0.6, y, f"No. {pk}", va="center", ha="left", color=TEXT, fontsize=max(7, w / 105), fontweight="bold")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(6, w / 120))
    ax.set_xlim(26, -3)
    ax.set_xticks([25, 20, 15, 10, 5, 1])
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 110))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel("Billboard Hot 100 peak (right is higher)", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Elvis 70s Singles: Hot 100 Peaks" if w >= 800 else "Elvis Hot 100 Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "elvis-hot100-peaks", w)


for w in (1200, 800, 400):
    albums(w)
    hot100(w)
for stub in ("elvis-album-peaks", "elvis-hot100-peaks"):
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

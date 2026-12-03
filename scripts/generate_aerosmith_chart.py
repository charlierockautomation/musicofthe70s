#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/aerosmith-songs/.
1. aerosmith-album-peaks: Billboard 200 peaks of six Aerosmith albums released 1974 to 1979 (debut left out, its 1973 peak is unclear).
2. aerosmith-hot100-peaks: Billboard Hot 100 peaks of the Aerosmith singles that charted 1973 to 1979.
Numbers from Wikipedia's "Aerosmith discography" (opened 2026-12-02, raw text in .base/step-5.19/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_aerosmith_chart.py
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

ALBUMS = [("Get Your\nWings\n1974", 14), ("Toys in\nthe Attic\n1975", 11), ("Rocks\n1976", 3),
          ("Draw\nthe Line\n1977", 11), ("Live!\nBootleg\n1978 (live)", 13),
          ("Night in\nthe Ruts\n1979", 14)]
# (label, peak, original release?)
HOT100 = [("Dream On (1976 re-release)", 6, False), ("Walk This Way (1976 re-release)", 10, False),
          ("Last Child (1976)", 21, True), ("Come Together (1978)", 23, True),
          ("Sweet Emotion (1975)", 36, True), ("Back in the Saddle (1977)", 38, True),
          ("Draw the Line (1977)", 42, True), ("Dream On (1973)", 59, True),
          ("Remember (Walking in the Sand) (1979)", 67, True), ("Kings and Queens (1978)", 70, True),
          ("Home Tonight (1976)", 71, True), ("Chip Away the Stone (1978)", 77, True)]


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
    heights = [18 - pk for _, pk in ALBUMS]
    colors = [GOLD if pk <= 5 else WARM for _, pk in ALBUMS]
    ax.bar(xs, heights, color=colors, zorder=3, width=0.55)
    for x, (_, pk), h in zip(xs, ALBUMS, heights):
        ax.text(x, h + 0.3, f"No. {pk}", ha="center", va="bottom", color=TEXT, fontsize=max(9, w / 80), fontweight="bold")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([a[0] for a in ALBUMS], color=TEXT, fontsize=max(5.5, w / 140))
    ax.set_ylim(0, 19.5)
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.set_ylabel("Taller bar = higher peak", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Aerosmith in the 70s: US Album Peaks" if w >= 800 else "Aerosmith US Album Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "aerosmith-album-peaks", w)


def hot100(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(HOT100))
    ys = range(len(rows))
    for y, (name, pk, orig) in zip(ys, rows):
        c = GOLD if orig else WARM
        ax.hlines(y, 90, pk, color=c, linewidth=max(2, w / 300), zorder=3)
        ax.plot(pk, y, "o", color=c, markersize=max(6, w / 110), zorder=4)
        ax.text(pk - 1.5, y, f"No. {pk}", va="center", ha="left", color=TEXT, fontsize=max(7, w / 105), fontweight="bold")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(5.5, w / 130))
    ax.set_xlim(90, -12)
    ax.set_xticks([80, 60, 40, 20, 1])
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 110))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel("Billboard Hot 100 peak (right is higher). Gold = first release, orange = re-release", color=MUTED,
                  fontsize=max(8, w / 115))
    ax.set_title("Aerosmith Songs: Hot 100 Peaks" if w >= 800 else "Aerosmith Hot 100 Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "aerosmith-hot100-peaks", w)


for w in (1200, 800, 400):
    albums(w)
    hot100(w)
for stub in ("aerosmith-album-peaks", "aerosmith-hot100-peaks"):
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

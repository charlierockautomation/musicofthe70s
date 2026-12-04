#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/styx-songs/.
1. styx-album-peaks: Billboard 200 / Top LPs peaks of the six Styx albums of 1973 to 1979 that charted in the top 70.
2. styx-hot100-peaks: Billboard Hot 100 peaks of the 11 Styx singles of 1972 to 1979 that reached the Hot 100.
Numbers from the Wikipedia discography, album and song pages (opened 2026-12-03, raw text in .base/step-5.22/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_styx_chart.py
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

# (label, Billboard album chart peak)
ALBUMS = [("Styx II\n1973", 20), ("Equinox\n1975", 58), ("Crystal\nBall\n1976", 66),
          ("The Grand\nIllusion\n1977", 6), ("Pieces\nof Eight\n1978", 6), ("Cornerstone\n1979", 2)]
# (label, Hot 100 peak)
HOT100 = [("Babe (1979)", 1), ("Lady (1973)", 6), ("Come Sail Away (1977)", 8), ("Renegade (1978)", 16),
          ("Blue Collar Man (1978)", 21), ("Lorelei (1975)", 27), ("Fooling Yourself (1977)", 29),
          ("Mademoiselle (1976)", 36), ("Sing for the Day (1978)", 41), ("Best Thing (1972)", 82),
          ("You Need Love (1973)", 88)]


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
    top = 70
    heights = [top - pk for _, pk in ALBUMS]
    ax.bar(xs, heights, color=GOLD, zorder=3, width=0.55)
    for x, (_, pk), h in zip(xs, ALBUMS, heights):
        ax.text(x, h + 0.8, f"No. {pk}", ha="center", va="bottom", color=TEXT, fontsize=max(9, w / 75), fontweight="bold")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([a[0] for a in ALBUMS], color=TEXT, fontsize=max(6, w / 115))
    ax.set_ylim(0, top + 6)
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.set_ylabel("Taller bar = higher peak", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Styx in the 70s: US Album Peaks" if w >= 800 else "Styx US Album Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "styx-album-peaks", w)


def hot100(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(HOT100))
    ys = range(len(rows))
    for y, (name, pk) in zip(ys, rows):
        ax.hlines(y, 100, pk, color=GOLD, linewidth=max(2, w / 300), zorder=3)
        ax.plot(pk, y, "o", color=GOLD, markersize=max(5, w / 130), zorder=4)
        ax.text(pk - 2, y, f"No. {pk}", va="center", ha="left", color=TEXT, fontsize=max(6, w / 120), fontweight="bold")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(5.5, w / 135))
    ax.set_xlim(100, -12)
    ax.set_xticks([90, 70, 50, 30, 10, 1])
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 110))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel("Billboard Hot 100 peak (right is higher)", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Styx Songs: Hot 100 Peaks" if w >= 800 else "Styx Hot 100 Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "styx-hot100-peaks", w)


for stub in ("styx-album-peaks", "styx-hot100-peaks"):
    if (OUT / f"{stub}-1200w.jpg").exists():
        raise SystemExit(f"{stub} already exists, refusing to overwrite")
for w in (1200, 800, 400):
    albums(w)
    hot100(w)
for stub in ("styx-album-peaks", "styx-hot100-peaks"):
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/foreigner-songs/.
1. foreigner-album-peaks: Billboard 200 peaks and US certifications of the three Foreigner albums of 1977 to 1979.
2. foreigner-hot100-peaks: Billboard Hot 100 peaks of the nine Foreigner singles that charted from those albums.
Numbers from Wikipedia's "Foreigner discography" (opened 2026-12-02, raw text in .base/step-5.20/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_foreigner_chart.py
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

# (label, Billboard 200 peak, US certification)
ALBUMS = [("Foreigner\n1977", 4, "5x platinum"), ("Double Vision\n1978", 3, "7x platinum"),
          ("Head Games\n1979", 5, "5x platinum")]
# (label, Hot 100 peak)
HOT100 = [("Double Vision (1978)", 2), ("Hot Blooded (1978)", 3), ("Feels Like the First Time (1977)", 4),
          ("Cold as Ice (1977)", 6), ("Dirty White Boy (1979)", 12), ("Head Games (1979)", 14),
          ("Blue Morning, Blue Day (1978)", 15), ("Long, Long Way from Home (1977)", 20), ("Women (1980)", 41)]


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
    heights = [8 - pk for _, pk, _ in ALBUMS]
    ax.bar(xs, heights, color=GOLD, zorder=3, width=0.5)
    for x, (_, pk, cert), h in zip(xs, ALBUMS, heights):
        ax.text(x, h + 0.15, f"No. {pk}", ha="center", va="bottom", color=TEXT, fontsize=max(10, w / 70), fontweight="bold")
        ax.text(x, h / 2, cert, ha="center", va="center", color=BG, fontsize=max(7, w / 100), fontweight="bold")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([a[0] for a in ALBUMS], color=TEXT, fontsize=max(7, w / 100))
    ax.set_ylim(0, 8)
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.set_ylabel("Taller bar = higher peak", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Foreigner in the 70s: US Album Peaks" if w >= 800 else "Foreigner US Album Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "foreigner-album-peaks", w)


def hot100(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(HOT100))
    ys = range(len(rows))
    for y, (name, pk) in zip(ys, rows):
        ax.hlines(y, 50, pk, color=GOLD, linewidth=max(2, w / 300), zorder=3)
        ax.plot(pk, y, "o", color=GOLD, markersize=max(6, w / 110), zorder=4)
        ax.text(pk - 1.2, y, f"No. {pk}", va="center", ha="left", color=TEXT, fontsize=max(7, w / 105), fontweight="bold")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(6, w / 120))
    ax.set_xlim(50, -6)
    ax.set_xticks([40, 30, 20, 10, 1])
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 110))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel("Billboard Hot 100 peak (right is higher)", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Foreigner Songs: Hot 100 Peaks" if w >= 800 else "Foreigner Hot 100 Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "foreigner-hot100-peaks", w)


for stub in ("foreigner-album-peaks", "foreigner-hot100-peaks"):
    if (OUT / f"{stub}-1200w.jpg").exists():
        raise SystemExit(f"{stub} already exists, refusing to overwrite")
for w in (1200, 800, 400):
    albums(w)
    hot100(w)
for stub in ("foreigner-album-peaks", "foreigner-hot100-peaks"):
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

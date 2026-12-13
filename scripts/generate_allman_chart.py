#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/allman-brothers-songs/.
1. allman-album-peaks: Billboard 200 peaks of the 7 studio and live albums of 1970-79.
2. allman-hot100-peaks: Hot 100 peaks of the 8 singles with a settled peak (Melissa left out, sources disagree).
Numbers from the Wikipedia Allman Brothers Band discography (opened 2026-12-13, raw text in .base/step-5.31/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_allman_chart.py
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
US = [("Brothers and Sisters (1973)", 1), ("Eat a Peach (1972)", 4), ("Win, Lose or Draw (1975)", 5),
      ("Enlightened Rogues (1979)", 9), ("At Fillmore East (1971)", 13), ("Idlewild South (1970)", 38),
      ("Wipe the Windows (1976)", 75)]
US.sort(key=lambda r: r[1])
# (label, Hot 100 peak)
HOT = [("Ramblin' Man (1973)", 2), ("Crazy Love (1979)", 29), ("Jessica (1973)", 65),
       ("Nevertheless (1975)", 67), ("Ain't Wastin' Time No More (1972)", 77),
       ("Louisiana Lou... (1975)", 78), ("One Way Out (1972)", 86), ("Revival (1970)", 92)]
HOT.sort(key=lambda r: r[1])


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


STUBS = ("allman-album-peaks", "allman-hot100-peaks")
for w in (1200, 800, 400):
    dumbbell(w, US, 80, [80, 60, 40, 20, 1], "Billboard 200 peak (right is higher)",
             "Allman Brothers Band in the 70s: US Album Peaks", "Allman US Albums", STUBS[0])
    dumbbell(w, HOT, 100, [100, 80, 60, 40, 20, 1], "Billboard Hot 100 peak (right is higher)",
             "Allman Brothers Band in the 70s: Hot 100 Peaks", "Allman Hot 100", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

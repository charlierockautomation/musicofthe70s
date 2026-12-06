#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/boston-songs/.
1. boston-hot100-peaks: Billboard Hot 100 peaks of the 6 Boston singles from the two 1970s albums.
2. boston-album-platinum: RIAA platinum multiples of the two 70s albums (US).
Numbers from the Wikipedia discography page (opened 2026-12-06, raw text in .base/step-5.25/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_boston_chart.py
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

# (label, Hot 100 peak)
HOT100 = [("Don't Look Back (1978)", 4), ("More Than a Feeling (1976)", 5), ("Long Time (1977)", 22),
          ("A Man I'll Never Be (1978)", 31), ("Peace of Mind (1977)", 38), ("Feelin' Satisfied (1979)", 46)]
# (label, US platinum multiples)
PLAT = [("Boston (1976)", 17), ("Don't Look Back (1978)", 7)]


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
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(6.5, w / 105))
    ax.set_xlim(xmax, -xmax * 0.12)
    ax.set_xticks(ticks)
    style(ax, w, xlabel, title_long if w >= 800 else title_short)
    fig.tight_layout(pad=1.4)
    save(fig, stub, w)


def bars(w, rows, xmax, ticks, xlabel, title_long, title_short, stub):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(rows))
    ys = range(len(rows))
    for y, (name, n) in zip(ys, rows):
        ax.barh(y, n, color=GOLD, height=0.5, zorder=3)
        ax.text(n + xmax * 0.015, y, f"{n}x Platinum", va="center", ha="left", color=TEXT,
                fontsize=max(7, w / 100), fontweight="bold")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(6.5, w / 105))
    ax.set_xlim(0, xmax)
    ax.set_xticks(ticks)
    style(ax, w, xlabel, title_long if w >= 800 else title_short)
    fig.tight_layout(pad=1.4)
    save(fig, stub, w)


STUBS = ("boston-hot100-peaks", "boston-album-platinum")
for stub in STUBS:
    if (OUT / f"{stub}-1200w.jpg").exists():
        raise SystemExit(f"{stub} already exists, refusing to overwrite")
for w in (1200, 800, 400):
    dumbbell(w, HOT100, 50, [45, 35, 25, 15, 5, 1], "Billboard Hot 100 peak (right is higher)",
             "Boston Songs: Hot 100 Peaks", "Boston Hot 100 Peaks", STUBS[0])
    bars(w, PLAT, 22, [0, 5, 10, 15, 20], "RIAA US certification, platinum multiples",
         "Boston in the 70s: Album Certifications", "Boston Albums", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

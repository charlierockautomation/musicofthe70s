#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/kiss-songs/.
1. kiss-hot100-peaks: Billboard Hot 100 peaks of the 13 Kiss single releases on the page that charted (1975-79).
2. kiss-album-peaks: Billboard 200 peaks of the 9 studio and live albums of 1974-79.
Numbers from the Wikipedia Kiss discography (opened 2026-12-09, raw text in .base/step-5.29/raw/).
Kissin' Time is left out: the discography says No. 83 and the Rock and Roll All Nite page says No. 89.
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_kiss_chart.py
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
HOT100 = [("Beth (1976)", 7), ("I Was Made for Lovin' You (1979)", 11), ("Rock and Roll All Nite, live (1975)", 12),
          ("Hard Luck Woman (1976)", 15), ("Calling Dr. Love (1977)", 16), ("Christine Sixteen (1977)", 25),
          ("Shout It Out Loud (1976)", 31), ("Rocket Ride (1978)", 39), ("Sure Know Something (1979)", 47),
          ("Shout It Out Loud, live (1977)", 54), ("Love Gun (1977)", 61),
          ("Rock and Roll All Nite, studio (1975)", 68), ("Flaming Youth (1976)", 74)]
HOT100.sort(key=lambda r: r[1])
# (label, Billboard 200 peak)
ALBUMS = [("Love Gun (1977)", 4), ("Alive II (1977)", 7), ("Alive! (1975)", 9), ("Dynasty (1979)", 9),
          ("Destroyer (1976)", 11), ("Rock and Roll Over (1976)", 11), ("Dressed to Kill (1975)", 32),
          ("Kiss (1974)", 87), ("Hotter Than Hell (1974)", 100)]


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


STUBS = ("kiss-hot100-peaks", "kiss-album-peaks")
for w in (1200, 800, 400):
    dumbbell(w, HOT100, 80, [75, 60, 45, 30, 15, 1], "Billboard Hot 100 peak (right is higher)",
             "Kiss Songs: Hot 100 Peaks", "Kiss Hot 100", STUBS[0])
    dumbbell(w, ALBUMS, 105, [100, 75, 50, 25, 1], "Billboard 200 peak (right is higher)",
             "Kiss in the 70s: Album Peaks", "Kiss Albums", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

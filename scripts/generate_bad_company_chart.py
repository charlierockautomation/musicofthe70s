#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/bad-company-songs/.
1. bad-company-album-peaks: Billboard 200 peaks of the 5 studio albums of 1974-79.
2. bad-company-hot100-peaks: Hot 100 peaks of the 9 singles that charted in 1974-79.
Numbers from the Wikipedia Bad Company discography (opened 2026-12-13, raw text in .base/step-5.32/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_bad_company_chart.py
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
US = [("Bad Company (1974)", 1), ("Straight Shooter (1975)", 3), ("Desolation Angels (1979)", 3),
      ("Run with the Pack (1976)", 5), ("Burnin' Sky (1977)", 15)]
US.sort(key=lambda r: r[1])
# (label, Hot 100 peak)
HOT = [("Can't Get Enough (1974)", 5), ("Feel Like Makin' Love (1975)", 10), ("Rock 'n' Roll Fantasy (1979)", 13),
       ("Movin' On (1975)", 19), ("Young Blood (1976)", 20), ("Good Lovin' Gone Bad (1975)", 36),
       ("Gone, Gone, Gone (1979)", 56), ("Honey Child (1976)", 59), ("Burnin' Sky (1977)", 78)]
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


STUBS = ("bad-company-album-peaks", "bad-company-hot100-peaks")
for w in (1200, 800, 400):
    dumbbell(w, US, 20, [20, 15, 10, 5, 1], "Billboard 200 peak (right is higher)",
             "Bad Company in the 70s: US Album Peaks", "Bad Company US Albums", STUBS[0])
    dumbbell(w, HOT, 100, [100, 80, 60, 40, 20, 1], "Billboard Hot 100 peak (right is higher)",
             "Bad Company in the 70s: Hot 100 Peaks", "Bad Company Hot 100", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

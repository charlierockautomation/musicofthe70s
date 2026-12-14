#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/dire-straits-songs/.
1. dire-straits-album-peaks: US (Billboard 200) and UK album peaks of the 2 studio albums of 1978-79.
2. dire-straits-single-peaks: US (Hot 100) and UK singles peaks of the 2 singles that reached both charts.
Numbers from the Wikipedia Dire Straits discography (opened 2026-12-14, raw text in .base/step-5.33/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_dire_straits_chart.py
"""
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images/blog"
SRCSET = OUT / "srcset"
BG, GOLD, TEXT, MUTED, BORDER, ICE = "#1a1a2e", "#f5a623", "#f0e6d3", "#9ca3af", "#2d3561", "#7fb3ff"
plt.rcParams["font.family"] = "DejaVu Sans"

# (label, US peak, UK peak)
ALBUMS = [("Dire Straits (1978)", 2, 5), ("Communiqué (1979)", 11, 5)]
SINGLES = [("Sultans of Swing (1978)", 4, 8), ("Lady Writer (1979)", 45, 51)]


def save(fig, stub, w):
    jpg = OUT / f"{stub}-{w}w.jpg" if w == 1200 else SRCSET / f"{stub}-{w}w.jpg"
    fig.savefig(jpg, format="jpg", facecolor=BG)
    fig.savefig(SRCSET / f"{stub}-{w}w.webp", format="webp", facecolor=BG)
    plt.close(fig)


def chart(w, rows, xmax, ticks, xlabel, title_long, title_short, stub):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(rows))
    fs = max(7, w / 100)
    for y, (name, us, uk) in enumerate(rows):
        ax.hlines(y, xmax, min(us, uk), color=BORDER, linewidth=max(2, w / 300), zorder=2)
        ax.plot(us, y, "o", color=GOLD, markersize=max(7, w / 100), zorder=4, label="US" if y == 0 else None)
        ax.plot(uk, y, "o", color=ICE, markersize=max(7, w / 100), zorder=4, label="UK" if y == 0 else None)
        for val, col, dy in ((us, GOLD, 0.18), (uk, ICE, -0.18)):
            ax.text(val - xmax * 0.02, y + dy, f"No. {val}", va="center", ha="left", color=col, fontsize=fs, fontweight="bold")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(6.5, w / 100))
    ax.set_ylim(-0.7, len(rows) - 0.3)
    ax.set_xlim(xmax, -xmax * 0.14)
    ax.set_xticks(ticks)
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 110))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel(xlabel, color=MUTED, fontsize=max(8, w / 115))
    ax.set_title(title_long if w >= 800 else title_short, color=TEXT, fontsize=max(11, w / 80),
                 fontweight="bold", pad=14, loc="left")
    leg = ax.legend(loc="lower left", frameon=False, fontsize=max(7, w / 110))
    for t in leg.get_texts():
        t.set_color(TEXT)
    fig.tight_layout(pad=1.4)
    save(fig, stub, w)


STUBS = ("dire-straits-album-peaks", "dire-straits-single-peaks")
for w in (1200, 800, 400):
    chart(w, ALBUMS, 20, [20, 15, 10, 5, 1], "Album chart peak (right is higher)",
          "Dire Straits in the 70s: US and UK Album Peaks", "Dire Straits Albums", STUBS[0])
    chart(w, SINGLES, 60, [60, 45, 30, 15, 1], "Singles chart peak (right is higher)",
          "Dire Straits in the 70s: US and UK Single Peaks", "Dire Straits Singles", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

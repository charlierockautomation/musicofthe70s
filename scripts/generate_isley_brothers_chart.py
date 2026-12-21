#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/isley-brothers-songs/.
1. isley-brothers-hot100-peaks: US Hot 100 peaks of the eight best-placed Isley Brothers singles of the 1970s.
2. isley-brothers-rb-peaks: US R&B chart peaks of eight singles, four of them No. 1.
Numbers from the Wikipedia Isley Brothers discography singles table (US Pop and US R&B columns) and the That Lady,
Fight the Power, Livin' in the Life, Love the One You're With and Take Me to the Next Phase song pages
(opened 2026-12-21, raw text in .base/step-5.47/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_isley_brothers_chart.py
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

US = [("Fight the Power (1975)", 4), ("That Lady (1973)", 6), ("Love the One You're With (1971)", 18),
      ("For the Love of You (1975)", 22), ("Pop That Thang (1972)", 24), ("Livin' in the Life (1977)", 40),
      ("Who Loves You Better (1976)", 47), ("Spill the Wine (1971)", 49)]
RB = [("Fight the Power (1975)", 1), ("The Pride (1977)", 1), ("Take Me to the Next Phase (1978)", 1),
      ("I Wanna Be with You (1979)", 1), ("That Lady (1973)", 2), ("Love the One You're With (1971)", 3),
      ("Pop That Thang (1972)", 3), ("Who Loves You Better (1976)", 3)]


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
    for y, (name, pk) in enumerate(rows):
        ax.hlines(y, xmax, pk, color=BORDER, linewidth=max(2, w / 300), zorder=2)
        ax.plot(pk, y, "o", color=GOLD, markersize=5 if w < 800 else max(7, w / 100), zorder=4)
        ax.text(pk - xmax * 0.02, y, f"No. {pk}" if w >= 800 else f"{pk}", va="center", ha="left",
                color=GOLD, fontsize=fs if w >= 800 else 6.5, fontweight="bold")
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
    fig.tight_layout(pad=1.4)
    save(fig, stub, w)


STUBS = ("isley-brothers-hot100-peaks", "isley-brothers-rb-peaks")
for w in (1200, 800, 400):
    chart(w, US, 50, [50, 40, 30, 20, 10, 4, 1], "Hot 100 peak (right is higher)",
          "Isley Brothers 70s Singles on the US Hot 100", "Isley Brothers US Singles", STUBS[0])
    chart(w, RB, 4, [4, 3, 2, 1], "US R&B chart peak (right is higher)",
          "Isley Brothers 70s Singles on the US R&B Chart", "Isley Brothers R&B Singles", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

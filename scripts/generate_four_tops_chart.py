#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/four-tops-songs/.
1. four-tops-hot100-peaks: US Hot 100 peaks of the 17 Four Tops singles of 1970-75 and 1976 that reached the Hot 100.
2. four-tops-rnb-peaks: US R&B chart peaks of the 11 singles that reached the R&B top 10, 1970-76.
Numbers from the Wikipedia Four Tops discography singles tables (opened 2027-01-01).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_four_tops_chart.py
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

HOT = [("Ain't No Woman (Like the One I've Got) (1973)", 4), ("Keeper of the Castle (1972)", 10),
       ("Still Water (Love) (1970)", 11), ("Are You Man Enough (1973)", 15), ("It's All in the Game (1970)", 24),
       ("Sweet Understanding Love (1973)", 33), ("MacArthur Park (Part II) (1971)", 38),
       ("Just Seven Numbers (1971)", 40), ("One Chain Don't Make No Prison (1974)", 42),
       ("(It's the Way) Nature Planned It (1972)", 53), ("Midnight Flower (1974)", 55),
       ("I Just Can't Get You Out of My Mind (1974)", 62), ("In These Changing Times (1971)", 70),
       ("Seven Lonely Nights (1975)", 71), ("Catfish (1976)", 71), ("A Simple Game (1971)", 90),
       ("We All Gotta Stick Together (1975)", 97)]
HOT.sort(key=lambda r: r[1])
RNB = [("Ain't No Woman (Like the One I've Got) (1973)", 2), ("Are You Man Enough (1973)", 2),
       ("One Chain Don't Make No Prison (1974)", 3), ("Still Water (Love) (1970)", 4),
       ("Midnight Flower (1974)", 5), ("It's All in the Game (1970)", 6), ("Keeper of the Castle (1972)", 7),
       ("Catfish (1976)", 7), ("(It's the Way) Nature Planned It (1972)", 8),
       ("Just Seven Numbers (1971)", 9), ("Sweet Understanding Love (1973)", 10)]
RNB.sort(key=lambda r: r[1])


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
    dense = len(rows) > 12
    fs = max(7, w / 100) * (0.8 if dense else 1)
    for y, (name, pk) in enumerate(rows):
        ax.hlines(y, xmax, pk, color=BORDER, linewidth=max(2, w / 300), zorder=2)
        ax.plot(pk, y, "o", color=GOLD, markersize=(4 if dense else 5) if w < 800 else max(6 if dense else 7, w / 110), zorder=4)
        ax.text(pk - xmax * 0.02, y, f"No. {pk}" if w >= 800 else f"{pk}", va="center", ha="left",
                color=GOLD, fontsize=fs if w >= 800 else 5.5 if dense else 6.5, fontweight="bold")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(5.5 if dense else 6.5, w / 100 * (0.8 if dense else 1)))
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


STUBS = ("four-tops-hot100-peaks", "four-tops-rnb-peaks")
for w in (1200, 800, 400):
    chart(w, HOT, 100, [100, 90, 80, 70, 60, 50, 40, 30, 20, 10, 1], "Hot 100 peak (right is higher)",
          "Four Tops Singles on the US Hot 100, 1970 to 1976", "Four Tops Hot 100", STUBS[0])
    chart(w, RNB, 12, [12, 10, 8, 6, 4, 2, 1], "US R&B chart peak (right is higher)",
          "Four Tops Singles in the US R&B Top 10, 1970 to 1976", "Four Tops R&B top 10", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

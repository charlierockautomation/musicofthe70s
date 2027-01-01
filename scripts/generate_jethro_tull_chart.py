#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/jethro-tull-songs/.
1. jethro-tull-hot100-peaks: US Hot 100 peaks of the six Jethro Tull singles in the list that reached the Hot 100.
2. jethro-tull-album-peaks: US Billboard 200 peaks of the ten 1970-79 studio albums.
Numbers from the Wikipedia Jethro Tull discography singles and studio albums tables (opened 2027-01-01).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_jethro_tull_chart.py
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

HOT = [("Living in the Past (1972 US re-release)", 11), ("Bungle in the Jungle (1974)", 12),
       ("The Whistler (1977)", 59), ("Locomotive Breath (1971)", 62),
       ("Minstrel in the Gallery (1975)", 79), ("Hymn 43 (1971)", 91)]
HOT.sort(key=lambda r: r[1])
ALB = [("Thick as a Brick (1972)", 1), ("A Passion Play (1973)", 1), ("War Child (1974)", 2),
       ("Aqualung (1971)", 7), ("Minstrel in the Gallery (1975)", 7), ("Songs from the Wood (1977)", 8),
       ("Benefit (1970)", 11), ("Too Old to Rock 'n' Roll (1976)", 14), ("Heavy Horses (1978)", 19),
       ("Stormwatch (1979)", 22)]
ALB.sort(key=lambda r: r[1])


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


STUBS = ("jethro-tull-hot100-peaks", "jethro-tull-album-peaks")
for w in (1200, 800, 400):
    chart(w, HOT, 100, [100, 90, 80, 70, 60, 50, 40, 30, 20, 10, 1], "Hot 100 peak (right is higher)",
          "Jethro Tull Singles on the US Hot 100, 1971 to 1977", "Jethro Tull Hot 100", STUBS[0])
    chart(w, ALB, 25, [25, 20, 15, 10, 5, 1], "US Billboard 200 peak (right is higher)",
          "Jethro Tull Studio Albums on the US Billboard 200, 1970 to 1979", "Jethro Tull albums", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/grand-funk-railroad-songs/.
1. grand-funk-railroad-hot100-peaks: US Hot 100 peaks of the 19 singles from 1969-76 albums that reached the Hot 100.
2. grand-funk-railroad-album-peaks: Billboard 200 peaks of the eleven 1969-76 studio albums.
Numbers from the Wikipedia Grand Funk Railroad discography page (opened 2026-12-26).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_grand_funk_chart.py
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

HOT = [("We're an American Band (1973)", 1), ("The Loco-Motion (1974)", 1), ("Some Kind of Wonderful (1974)", 3),
       ("Bad Time (1975)", 4), ("Shinin' On (1974)", 11), ("Walk Like a Man (1973)", 19),
       ("I'm Your Captain (1970)", 22), ("Footstompin' Music (1971)", 29), ("Rock 'n Roll Soul (1972)", 29),
       ("Can You Do It (1976)", 45), ("Mean Mistreater (1970)", 47), ("Time Machine (1969)", 48),
       ("Take Me (1975)", 53), ("Feelin' Alright (1971)", 54), ("Gimme Shelter (1971)", 61),
       ("Sally (1976)", 69), ("Heartbreaker (1970)", 72), ("Upsetter (1971)", 73),
       ("Mr. Limousine Driver (1969)", 97)]
ALB = [("We're an American Band (1973)", 2), ("E Pluribus Funk (1971)", 5), ("Shinin' On (1974)", 5),
       ("Closer to Home (1970)", 6), ("Survival (1971)", 6), ("Phoenix (1972)", 7),
       ("All the Girls in the World Beware!!! (1974)", 10), ("Grand Funk (1969)", 11),
       ("On Time (1969)", 27), ("Born to Die (1976)", 47), ("Good Singin', Good Playin' (1976)", 52)]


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


STUBS = ("grand-funk-railroad-hot100-peaks", "grand-funk-railroad-album-peaks")
for w in (1200, 800, 400):
    chart(w, HOT, 100, [100, 90, 80, 70, 60, 50, 40, 30, 20, 10, 1], "Hot 100 peak (right is higher)",
          "Grand Funk Railroad Singles on the US Hot 100, 1969 to 1976", "Grand Funk US Singles", STUBS[0])
    chart(w, ALB, 55, [55, 50, 40, 30, 20, 10, 1], "Billboard 200 peak (right is higher)",
          "Grand Funk Railroad 70s Studio Albums on the Billboard 200", "Grand Funk US Albums", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

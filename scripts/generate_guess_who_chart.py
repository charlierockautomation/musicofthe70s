#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/the-guess-who-songs/.
1. the-guess-who-hot100-peaks: US Hot 100 peaks of the 15 singles from the 1970-75 albums and non-album singles.
2. the-guess-who-album-peaks: Billboard 200 peaks of the nine 1970-75 studio albums.
Numbers from the Wikipedia The Guess Who discography page (opened 2026-12-26).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_guess_who_chart.py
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

HOT = [("American Woman (1970)", 1), ("Clap for the Wolfman (1974)", 6), ("No Time (1969)", 5),
       ("Share the Land (1970)", 10), ("Hand Me Down World (1970)", 17), ("Rain Dance (1971)", 19),
       ("Dancin' Fool (1975)", 28), ("Albert Flasher (1971)", 29), ("Star Baby (1974)", 39),
       ("Hang On to Your Life (1971)", 43), ("Heartbroken Bopper (1972)", 47), ("Sour Suite (1971)", 50),
       ("Broken (1971)", 55), ("Follow Your Daughter Home (1973)", 61), ("Guns, Guns, Guns (1972)", 70)]
HOT.sort(key=lambda r: r[1])
ALB = [("American Woman (1970)", 9), ("Share the Land (1970)", 14), ("Flavours (1974)", 48),
       ("So Long, Bannatyne (1971)", 52), ("Road Food (1974)", 60), ("Rockin' (1972)", 79),
       ("Power in the Music (1975)", 87), ("Artificial Paradise (1973)", 110), ("#10 (1973)", 155)]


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


STUBS = ("the-guess-who-hot100-peaks", "the-guess-who-album-peaks")
for w in (1200, 800, 400):
    chart(w, HOT, 100, [100, 90, 80, 70, 60, 50, 40, 30, 20, 10, 1], "Hot 100 peak (right is higher)",
          "The Guess Who Singles on the US Hot 100, 1969 to 1975", "Guess Who US Singles", STUBS[0])
    chart(w, ALB, 160, [160, 140, 120, 100, 80, 60, 40, 20, 1], "Billboard 200 peak (right is higher)",
          "The Guess Who 70s Studio Albums on the Billboard 200", "Guess Who US Albums", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

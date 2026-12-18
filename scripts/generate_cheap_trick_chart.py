#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/cheap-trick-songs/.
1. cheap-trick-album-peaks: US Billboard 200 peaks of the four Cheap Trick albums that charted in 1977-79 (the self-titled debut only bubbled under at No. 207).
2. cheap-trick-single-peaks: US Hot 100 peaks of the five Hot 100 singles of 1978-79.
Numbers from the Wikipedia Cheap Trick discography tables (opened 2026-12-18, raw text in .base/step-5.40/raw/).
Canadian peaks are left off because the discography table and the song pages disagree for Dream Police and Voices.
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_cheap_trick_chart.py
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

ALBUMS = [("Budokan (1979)", 4), ("Dream Police (1979)", 6), ("Heaven Tonight (1978)", 48), ("In Color (1977)", 73)]
SINGLES = [("I Want You to Want Me, live (1979)", 7), ("Dream Police (1979)", 26), ("Voices (1979)", 32),
           ("Ain't That a Shame, live (1979)", 35), ("Surrender (1978)", 62)]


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
    for y, (name, us) in enumerate(rows):
        ax.hlines(y, xmax, us, color=BORDER, linewidth=max(2, w / 300), zorder=2)
        ax.plot(us, y, "o", color=GOLD, markersize=5 if w < 800 else max(7, w / 100), zorder=4)
        ax.text(us - xmax * 0.02, y, f"No. {us}" if w >= 800 else f"{us}", va="center", ha="left",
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


STUBS = ("cheap-trick-album-peaks", "cheap-trick-single-peaks")
for w in (1200, 800, 400):
    chart(w, ALBUMS, 80, [80, 60, 40, 20, 4], "Billboard 200 peak (right is higher)",
          "Cheap Trick 70s Album Peaks in the US", "Cheap Trick Albums", STUBS[0])
    chart(w, SINGLES, 70, [70, 50, 30, 10, 1], "Hot 100 peak (right is higher)",
          "Cheap Trick 70s Single Peaks in the US", "Cheap Trick Singles", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

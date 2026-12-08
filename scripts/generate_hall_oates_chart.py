#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/hall-and-oates-songs/.
1. hall-oates-hot100-peaks: Billboard Hot 100 peaks of the 9 Hall & Oates singles that charted in the 1970s.
2. hall-oates-album-peaks: Billboard 200 peaks of the 7 studio albums of the decade.
Numbers from the Wikipedia discography page (opened 2026-12-08, raw text in .base/step-5.26/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_hall_oates_chart.py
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
HOT100 = [("Rich Girl (1977)", 1), ("Sara Smile (1976)", 4), ("She's Gone (1976)", 7),
          ("Wait for Me (1979)", 18), ("It's a Laugh (1978)", 20), ("Back Together Again (1977)", 28),
          ("Do What You Want, Be What You Are (1976)", 39), ("I Don't Wanna Lose You (1978)", 42),
          ("Why Do Lovers Break Each Other's Heart? (1977)", 73)]
# (label, Billboard 200 peak)
ALBUMS = [("Bigger Than Both of Us (1976)", 13), ("Daryl Hall & John Oates (1975)", 17),
          ("Along the Red Ledge (1978)", 27), ("Beauty on a Back Street (1977)", 30),
          ("Abandoned Luncheonette (1973)", 33), ("X-Static (1979)", 33), ("War Babies (1974)", 86)]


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


STUBS = ("hall-oates-hot100-peaks", "hall-oates-album-peaks")
for stub in STUBS:
    if (OUT / f"{stub}-1200w.jpg").exists():
        raise SystemExit(f"{stub} already exists, refusing to overwrite")
for w in (1200, 800, 400):
    dumbbell(w, HOT100, 80, [70, 50, 30, 10, 1], "Billboard Hot 100 peak (right is higher)",
             "Hall & Oates Songs: Hot 100 Peaks", "Hall & Oates Hot 100", STUBS[0])
    dumbbell(w, ALBUMS, 90, [80, 60, 40, 20, 1], "Billboard 200 peak (right is higher)",
             "Hall & Oates in the 70s: Album Peaks", "Hall & Oates Albums", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

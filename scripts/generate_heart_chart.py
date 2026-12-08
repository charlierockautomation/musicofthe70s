#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/heart-songs/.
1. heart-hot100-peaks: Billboard Hot 100 peaks of the 9 Heart songs that charted in the 1970s.
2. heart-album-peaks: Billboard 200 peaks of the 4 studio albums of the decade.
Numbers from the Wikipedia discography page (opened 2026-12-08, raw text in .base/step-5.27/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_heart_chart.py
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
HOT100 = [("Magic Man (1976)", 9), ("Barracuda (1977)", 11), ("Straight On (1978)", 15),
          ("Heartless (1978)", 24), ("Dog & Butterfly (1979)", 34), ("Crazy on You (1976)", 35),
          ("Dreamboat Annie (1976)", 42), ("Little Queen (1977)", 62), ("Kick It Out (1977)", 79)]
# (label, Billboard 200 peak)
ALBUMS = [("Dreamboat Annie (1975)", 7), ("Little Queen (1977)", 9),
          ("Magazine (1978)", 17), ("Dog & Butterfly (1978)", 17)]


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


STUBS = ("heart-hot100-peaks", "heart-album-peaks")
for w in (1200, 800, 400):
    dumbbell(w, HOT100, 90, [80, 60, 40, 20, 1], "Billboard Hot 100 peak (right is higher)",
             "Heart Songs: Hot 100 Peaks", "Heart Hot 100", STUBS[0])
    dumbbell(w, ALBUMS, 30, [25, 20, 15, 10, 5, 1], "Billboard 200 peak (right is higher)",
             "Heart in the 70s: Album Peaks", "Heart Albums", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/zz-top-songs/.
1. zz-top-hot100-peaks: Billboard Hot 100 peaks of the 7 ZZ Top singles from the 1970s albums that reached the Hot 100.
2. zz-top-album-peaks: Billboard 200 peaks of the five 70s albums that charted on it (the 1971 debut only reached Bubbling Under).
Numbers from the Wikipedia discography and album pages (opened 2026-12-06, raw text in .base/step-5.24/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_zz_top_chart.py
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
HOT100 = [("Tush (1975)", 20), ("I Thank You (1980)", 34), ("La Grange (1974)", 41),
          ("It's Only Love (1976)", 44), ("Francine (1972)", 69), ("Cheap Sunglasses (1980)", 89),
          ("Arrested for Driving While Blind (1977)", 91)]
# (label, Billboard 200 peak)
ALBUMS = [("Tres Hombres (1973)", 8), ("Fandango! (1975)", 10), ("Tejas (1976)", 17),
          ("Degüello (1979)", 24), ("Rio Grande Mud (1972)", 104)]


def save(fig, stub, w):
    jpg = OUT / f"{stub}-{w}w.jpg" if w == 1200 else SRCSET / f"{stub}-{w}w.jpg"
    fig.savefig(jpg, format="jpg", facecolor=BG)
    fig.savefig(SRCSET / f"{stub}-{w}w.webp", format="webp", facecolor=BG)
    plt.close(fig)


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
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(6.5, w / 105))
    ax.set_xlim(xmax, -xmax * 0.12)
    ax.set_xticks(ticks)
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 110))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel(xlabel, color=MUTED, fontsize=max(8, w / 115))
    ax.set_title(title_long if w >= 800 else title_short, color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, stub, w)


STUBS = ("zz-top-hot100-peaks", "zz-top-album-peaks")
for stub in STUBS:
    if (OUT / f"{stub}-1200w.jpg").exists():
        raise SystemExit(f"{stub} already exists, refusing to overwrite")
for w in (1200, 800, 400):
    dumbbell(w, HOT100, 100, [90, 70, 50, 30, 10, 1], "Billboard Hot 100 peak (right is higher)",
             "ZZ Top Songs: Hot 100 Peaks", "ZZ Top Hot 100 Peaks", STUBS[0])
    dumbbell(w, ALBUMS, 110, [100, 80, 60, 40, 20, 1], "Billboard 200 peak (right is higher)",
             "ZZ Top in the 70s: Album Peaks", "ZZ Top Album Peaks", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

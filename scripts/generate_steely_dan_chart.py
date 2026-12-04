#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/steely-dan-songs/.
1. steely-dan-album-peaks: Billboard Top LPs & Tape peaks of the six Steely Dan albums of 1972 to 1977.
2. steely-dan-hot100-peaks: Billboard Hot 100 peaks of the 13 Steely Dan singles that charted from those albums and FM.
Numbers from the Wikipedia album and song pages (opened 2026-12-03, raw text in .base/step-5.21/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_steely_dan_chart.py
"""
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images/blog"
SRCSET = OUT / "srcset"
BG, GOLD, WARM, TEXT, MUTED, BORDER = "#1a1a2e", "#f5a623", "#e8956d", "#f0e6d3", "#9ca3af", "#2d3561"
plt.rcParams["font.family"] = "DejaVu Sans"

# (label, Billboard Top LPs & Tape peak)
ALBUMS = [("Can't Buy\na Thrill\n1972", 17), ("Countdown\nto Ecstasy\n1973", 35), ("Pretzel\nLogic\n1974", 8),
          ("Katy Lied\n1975", 13), ("The Royal\nScam\n1976", 15), ("Aja\n1977", 3)]
# (label, Hot 100 peak)
HOT100 = [("Rikki Don't Lose That Number (1974)", 4), ("Do It Again (1972)", 6), ("Reelin' in the Years (1973)", 11),
          ("Peg (1977)", 11), ("Deacon Blues (1977)", 19), ("FM (No Static at All) (1978)", 22), ("Josie (1977)", 26),
          ("Black Friday (1975)", 37), ("Pretzel Logic (1974)", 57), ("The Fez (1976)", 59),
          ("Show Biz Kids (1973)", 61), ("My Old School (1973)", 63), ("Kid Charlemagne (1976)", 82)]


def save(fig, stub, w):
    jpg = OUT / f"{stub}-{w}w.jpg" if w == 1200 else SRCSET / f"{stub}-{w}w.jpg"
    fig.savefig(jpg, format="jpg", facecolor=BG)
    fig.savefig(SRCSET / f"{stub}-{w}w.webp", format="webp", facecolor=BG)
    plt.close(fig)


def albums(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    xs = range(len(ALBUMS))
    top = 40
    heights = [top - pk for _, pk in ALBUMS]
    ax.bar(xs, heights, color=GOLD, zorder=3, width=0.55)
    for x, (_, pk), h in zip(xs, ALBUMS, heights):
        ax.text(x, h + 0.6, f"No. {pk}", ha="center", va="bottom", color=TEXT, fontsize=max(9, w / 75), fontweight="bold")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([a[0] for a in ALBUMS], color=TEXT, fontsize=max(6, w / 115))
    ax.set_ylim(0, top + 5)
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.set_ylabel("Taller bar = higher peak", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Steely Dan in the 70s: US Album Peaks" if w >= 800 else "Steely Dan US Album Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "steely-dan-album-peaks", w)


def hot100(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(HOT100))
    ys = range(len(rows))
    for y, (name, pk) in zip(ys, rows):
        ax.hlines(y, 90, pk, color=GOLD, linewidth=max(2, w / 300), zorder=3)
        ax.plot(pk, y, "o", color=GOLD, markersize=max(5, w / 130), zorder=4)
        ax.text(pk - 2, y, f"No. {pk}", va="center", ha="left", color=TEXT, fontsize=max(6, w / 120), fontweight="bold")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(5.5, w / 135))
    ax.set_xlim(90, -12)
    ax.set_xticks([80, 60, 40, 20, 1])
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 110))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel("Billboard Hot 100 peak (right is higher)", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Steely Dan Songs: Hot 100 Peaks" if w >= 800 else "Steely Dan Hot 100 Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "steely-dan-hot100-peaks", w)


for stub in ("steely-dan-album-peaks", "steely-dan-hot100-peaks"):
    if (OUT / f"{stub}-1200w.jpg").exists():
        raise SystemExit(f"{stub} already exists, refusing to overwrite")
for w in (1200, 800, 400):
    albums(w)
    hot100(w)
for stub in ("steely-dan-album-peaks", "steely-dan-hot100-peaks"):
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/van-halen-songs/.
1. van-halen-hot100-peaks: Billboard Hot 100 peaks of the 4 Van Halen singles of 1978 and 1979 that reached the Hot 100.
2. van-halen-album-sales: US sales of the two 70s albums (Van Halen 10 million, Diamond 1996; Van Halen II about 5.09 million, 5x Platinum 2004).
Numbers from the Wikipedia discography, album pages (opened 2026-12-04, raw text in .base/step-5.23/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_van_halen_chart.py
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
HOT100 = [("Dance the Night Away (1979)", 15), ("You Really Got Me (1978)", 36),
          ("Runnin' with the Devil (1978)", 84), ("Beautiful Girls (1979)", 84)]
# (label, US sales in millions)
SALES = [("Van Halen\n1978\n(Diamond)", 10.0), ("Van Halen II\n1979\n(5x Platinum)", 5.09)]


def save(fig, stub, w):
    jpg = OUT / f"{stub}-{w}w.jpg" if w == 1200 else SRCSET / f"{stub}-{w}w.jpg"
    fig.savefig(jpg, format="jpg", facecolor=BG)
    fig.savefig(SRCSET / f"{stub}-{w}w.webp", format="webp", facecolor=BG)
    plt.close(fig)


def sales(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    xs = range(len(SALES))
    ax.bar(xs, [s for _, s in SALES], color=GOLD, zorder=3, width=0.45)
    for x, (_, s) in zip(xs, SALES):
        txt = "10 million" if s >= 10 else "about 5.1 million"
        ax.text(x, s + 0.2, txt, ha="center", va="bottom", color=TEXT, fontsize=max(9, w / 70), fontweight="bold")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([a[0] for a in SALES], color=TEXT, fontsize=max(7, w / 90))
    ax.set_ylim(0, 12)
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.set_ylabel("US copies sold", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Van Halen in the 70s: US Album Sales" if w >= 800 else "Van Halen US Album Sales", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "van-halen-album-sales", w)


def hot100(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(HOT100))
    ys = range(len(rows))
    for y, (name, pk) in zip(ys, rows):
        ax.hlines(y, 100, pk, color=GOLD, linewidth=max(2, w / 300), zorder=3)
        ax.plot(pk, y, "o", color=GOLD, markersize=max(6, w / 120), zorder=4)
        ax.text(pk - 2, y, f"No. {pk}", va="center", ha="left", color=TEXT, fontsize=max(7, w / 100), fontweight="bold")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(6.5, w / 105))
    ax.set_xlim(100, -12)
    ax.set_xticks([90, 70, 50, 30, 10, 1])
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 110))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel("Billboard Hot 100 peak (right is higher)", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Van Halen Songs: Hot 100 Peaks" if w >= 800 else "Van Halen Hot 100 Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "van-halen-hot100-peaks", w)


for stub in ("van-halen-album-sales", "van-halen-hot100-peaks"):
    if (OUT / f"{stub}-1200w.jpg").exists():
        raise SystemExit(f"{stub} already exists, refusing to overwrite")
for w in (1200, 800, 400):
    sales(w)
    hot100(w)
for stub in ("van-halen-album-sales", "van-halen-hot100-peaks"):
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

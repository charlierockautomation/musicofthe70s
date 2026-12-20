#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/blondie-songs/.
1. blondie-single-peaks: US Hot 100 peaks of the five Blondie singles from the four 1977-79 studio albums that entered the Hot 100.
2. blondie-uk-peaks: UK Singles Chart peaks of the nine singles from those albums that charted there in 1978-80.
Numbers from the Wikipedia Blondie discography singles table and the song pages (opened 2026-12-20, raw text in .base/step-5.44/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_blondie_chart.py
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

US = [("Heart of Glass (1979)", 1), ("One Way or Another (1979)", 24), ("Dreaming (1979)", 27),
      ("Atomic (1980)", 39), ("The Hardest Part (1979)", 84)]
UK = [("Heart of Glass (1979)", 1), ("Sunday Girl (1979)", 1), ("Atomic (1980)", 1), ("Denis (1978)", 2),
      ("Dreaming (1979)", 2), ("Hanging on the Telephone (1978)", 5), ("(I'm Always Touched by Your) Presence, Dear (1978)", 10),
      ("Picture This (1978)", 12), ("Union City Blue (1979)", 13)]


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


STUBS = ("blondie-single-peaks", "blondie-uk-peaks")
for w in (1200, 800, 400):
    chart(w, US, 90, [90, 75, 50, 25, 10, 1], "Hot 100 peak (right is higher)",
          "Blondie 70s Album Singles on the US Hot 100", "Blondie US Singles", STUBS[0])
    chart(w, UK, 15, [15, 10, 5, 2, 1], "UK Singles Chart peak (right is higher)",
          "Blondie 70s Album Singles on the UK Chart", "Blondie UK Singles", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

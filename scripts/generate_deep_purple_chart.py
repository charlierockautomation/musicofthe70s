#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/deep-purple-songs/.
1. deep-purple-single-peaks: US Hot 100 peaks of the three Deep Purple singles of the 1970s with a confirmed Hot 100 peak
   (Might Just Take Your Life also entered, but the sources disagree on its peak, so it is left off).
2. deep-purple-canada-peaks: Canada RPM singles peaks of the four singles that charted there.
Numbers from the Wikipedia Deep Purple discography singles table and the Smoke on the Water, Black Night and
Woman from Tokyo song pages (opened 2026-12-21, raw text in .base/step-5.46/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_deep_purple_chart.py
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

US = [("Smoke on the Water (1973)", 4), ("Woman from Tokyo (1973)", 60), ("Black Night (1970)", 66)]
CA = [("Smoke on the Water (1973)", 2), ("Woman from Tokyo (1973)", 55), ("Black Night (1970)", 67),
      ("Might Just Take Your Life (1974)", 84)]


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


STUBS = ("deep-purple-single-peaks", "deep-purple-canada-peaks")
for w in (1200, 800, 400):
    chart(w, US, 70, [70, 50, 30, 10, 4, 1], "Hot 100 peak (right is higher)",
          "Deep Purple 70s Singles on the US Hot 100", "Deep Purple US Singles", STUBS[0])
    chart(w, CA, 90, [90, 70, 50, 30, 10, 2, 1], "Canada RPM singles peak (right is higher)",
          "Deep Purple 70s Singles in Canada", "Deep Purple Canada Singles", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

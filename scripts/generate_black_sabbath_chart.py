#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/black-sabbath-songs/.
1. black-sabbath-album-peaks: US (Billboard 200) and UK album peaks of the 8 studio albums of 1970-78.
2. black-sabbath-single-peaks: US (Hot 100) and UK singles peaks of the 4 singles that charted in the 70s.
Numbers from the Wikipedia Black Sabbath discography (opened 2026-12-14, raw text in .base/step-5.34/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_black_sabbath_chart.py
"""
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images/blog"
SRCSET = OUT / "srcset"
BG, GOLD, TEXT, MUTED, BORDER, ICE = "#1a1a2e", "#f5a623", "#f0e6d3", "#9ca3af", "#2d3561", "#7fb3ff"
plt.rcParams["font.family"] = "DejaVu Sans"

# (label, US peak or None, UK peak or None)
ALBUMS = [("Black Sabbath (1970)", 23, 8), ("Paranoid (1970)", 12, 1), ("Master of Reality (1971)", 8, 5),
          ("Vol. 4 (1972)", 13, 8), ("Sabbath Bloody Sabbath (1973)", 11, 4), ("Sabotage (1975)", 28, 7),
          ("Technical Ecstasy (1976)", 51, 13), ("Never Say Die! (1978)", 69, 12)]
SINGLES = [("Paranoid (1970)", 61, 4), ("Iron Man (1972)", 52, None),
           ("Never Say Die (1978)", None, 21), ("A Hard Road (1978)", None, 33)]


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
    first_us = first_uk = True
    for y, (name, us, uk) in enumerate(rows):
        have = [v for v in (us, uk) if v is not None]
        if len(have) == 2:
            ax.hlines(y, xmax, min(have), color=BORDER, linewidth=max(2, w / 300), zorder=2)
        d = 0.18 if w >= 800 else 0.3
        for val, col, dy, lab in ((us, GOLD, d, "US"), (uk, ICE, -d, "UK")):
            if val is None:
                continue
            first = first_us if lab == "US" else first_uk
            ax.plot(val, y, "o", color=col, markersize=5 if w < 800 else max(7, w / 100), zorder=4, label=lab if first else None)
            if lab == "US":
                first_us = False
            else:
                first_uk = False
            ax.text(val - xmax * 0.02, y + (dy if len(have) == 2 else 0), f"No. {val}" if w >= 800 else f"{val}", va="center", ha="left",
                    color=col, fontsize=fs if w >= 800 else 6.5, fontweight="bold")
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
    leg = ax.legend(loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=2, frameon=False, fontsize=max(7, w / 110))
    for t in leg.get_texts():
        t.set_color(TEXT)
    fig.tight_layout(pad=1.4)
    save(fig, stub, w)


STUBS = ("black-sabbath-album-peaks", "black-sabbath-single-peaks")
for w in (1200, 800, 400):
    chart(w, ALBUMS, 75, [75, 60, 45, 30, 15, 1], "Album chart peak (right is higher)",
          "Black Sabbath in the 70s: US and UK Album Peaks", "Black Sabbath Albums", STUBS[0])
    chart(w, SINGLES, 70, [70, 55, 40, 25, 10, 1], "Singles chart peak (right is higher)",
          "Black Sabbath in the 70s: US and UK Single Peaks", "Black Sabbath Singles", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

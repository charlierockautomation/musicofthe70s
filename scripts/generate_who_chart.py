#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/the-who-songs/.
1. the-who-album-peaks: US (Billboard 200) and Canadian (RPM) album peaks of the six Who albums of 1970-79.
2. the-who-single-peaks: US (Hot 100) and Canadian (RPM) peaks of the ten biggest Hot 100 singles of 1970-79.
Numbers from the Wikipedia The Who discography tables (opened 2026-12-18, raw text in .base/step-5.38/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_who_chart.py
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

# (label, US peak or None, Canada peak or None)
ALBUMS = [("Live at Leeds (1970)", 4, 2), ("Who's Next (1971)", 4, 5),
          ("Quadrophenia (1973)", 2, 2), ("The Who by Numbers (1975)", 8, 9),
          ("Who Are You (1978)", 2, 2)]
SINGLES = [("See Me, Feel Me (1970)", 12, 4), ("Who Are You (1978)", 14, 7),
           ("Won't Get Fooled Again (1971)", 15, 7), ("Squeeze Box (1975)", 16, 1),
           ("Join Together (1972)", 17, 18), ("Summertime Blues (1970)", 27, 8),
           ("Behind Blue Eyes (1971)", 34, 23), ("Relay (1972)", 39, 50),
           ("The Seeker (1970)", 44, 21), ("5:15 (1979)", 45, None)]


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
    first_us = first_ca = True
    for y, (name, us, ca) in enumerate(rows):
        have = [v for v in (us, ca) if v is not None]
        if len(have) == 2:
            ax.hlines(y, xmax, min(have), color=BORDER, linewidth=max(2, w / 300), zorder=2)
        d = 0.18 if w >= 800 else 0.3
        for val, col, dy, lab in ((us, GOLD, d, "US"), (ca, ICE, -d, "Canada")):
            if val is None:
                continue
            first = first_us if lab == "US" else first_ca
            ax.plot(val, y, "o", color=col, markersize=5 if w < 800 else max(7, w / 100), zorder=4, label=lab if first else None)
            if lab == "US":
                first_us = False
            else:
                first_ca = False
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


STUBS = ("the-who-album-peaks", "the-who-single-peaks")
for w in (1200, 800, 400):
    chart(w, ALBUMS, 12, [12, 10, 8, 6, 4, 2, 1], "Album chart peak (right is higher)",
          "The Who 70s Album Peaks: US, Canada", "Who Albums", STUBS[0])
    chart(w, SINGLES, 55, [55, 45, 35, 25, 15, 5, 1], "Singles chart peak (right is higher)",
          "The Who 70s Single Peaks: US, Canada", "Who Singles", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/marshall-tucker-band-songs/.
1. marshall-tucker-album-peaks: US (Billboard 200) and Canadian album peaks of the 8 studio albums of 1973-79.
2. marshall-tucker-single-peaks: US (Hot 100) and Canadian (RPM) peaks of the 6 singles that reached the Hot 100 in 1973-79.
Numbers from the Wikipedia band page discography tables (opened 2026-12-16, raw text in .base/step-5.35/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_marshall_tucker_chart.py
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
ALBUMS = [("The Marshall Tucker Band (1973)", 29, None), ("A New Life (1974)", 37, 35),
          ("Where We All Belong (1974)", 54, 91), ("Searchin' for a Rainbow (1975)", 15, None),
          ("Long Hard Ride (1976)", 32, 64), ("Carolina Dreams (1977)", 23, 7),
          ("Together Forever (1978)", 22, 24), ("Running Like the Wind (1979)", 30, None)]
SINGLES = [("This Ol' Cowboy (1975)", 78, None), ("Fire on the Mountain (1975)", 38, 81),
           ("Heard It in a Love Song (1977)", 14, 5), ("Can't You See, re-release (1977)", 75, 57),
           ("Dream Lover (1978)", 75, 80), ("Last of the Singing Cowboys (1979)", 42, 97)]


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


STUBS = ("marshall-tucker-album-peaks", "marshall-tucker-single-peaks")
for w in (1200, 800, 400):
    chart(w, ALBUMS, 100, [100, 80, 60, 40, 20, 1], "Album chart peak (right is higher)",
          "Marshall Tucker 70s Album Peaks: US, Canada", "Marshall Tucker Albums", STUBS[0])
    chart(w, SINGLES, 100, [100, 80, 60, 40, 20, 1], "Singles chart peak (right is higher)",
          "Marshall Tucker 70s Single Peaks: US, Canada", "Marshall Tucker Singles", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

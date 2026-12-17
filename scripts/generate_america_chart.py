#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/america-songs/.
1. america-album-peaks: US (Billboard 200) and Canadian (RPM) album peaks of the 8 studio albums of 1972-79.
2. america-single-peaks: US (Hot 100) and Canadian (RPM) peaks of the ten biggest Hot 100 singles of 1972-76.
Numbers from the Wikipedia America discography tables (opened 2026-12-16, raw text in .base/step-5.37/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_america_chart.py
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
ALBUMS = [("America (1972)", 1, 1), ("Homecoming (1972)", 9, 6),
          ("Hat Trick (1973)", 28, 44), ("Holiday (1974)", 3, 3),
          ("Hearts (1975)", 4, 3), ("Hideaway (1976)", 11, 10),
          ("Harbor (1977)", 21, 16), ("Silent Letter (1979)", 110, 80)]
SINGLES = [("A Horse with No Name (1972)", 1, 1), ("Sister Golden Hair (1975)", 1, 11),
           ("Tin Man (1974)", 4, 7), ("Lonely People (1974)", 5, 16),
           ("Ventura Highway (1972)", 8, 5), ("I Need You (1972)", 9, 5),
           ("Daisy Jane (1975)", 20, 16), ("Today's the Day (1976)", 23, 16),
           ("Don't Cross the River (1973)", 35, 49), ("Woman Tonight (1975)", 44, 69)]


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


STUBS = ("america-album-peaks", "america-single-peaks")
for w in (1200, 800, 400):
    chart(w, ALBUMS, 120, [120, 100, 80, 60, 40, 20, 1], "Album chart peak (right is higher)",
          "America 70s Album Peaks: US, Canada", "America Albums", STUBS[0])
    chart(w, SINGLES, 100, [100, 80, 60, 40, 20, 1], "Singles chart peak (right is higher)",
          "America 70s Single Peaks: US, Canada", "America Singles", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/crosby-stills-nash-songs/.
1. crosby-stills-nash-album-peaks: US (Billboard 200) and Canadian (RPM) peaks of the four Crosby, Stills & Nash albums of 1970-79.
2. crosby-stills-nash-single-peaks: US (Hot 100) and Canadian (RPM) peaks of the six Hot 100 singles of 1970-79.
Numbers from the Wikipedia Crosby, Stills, Nash & Young discography tables (opened 2026-12-18, raw text in .base/step-5.39/raw/).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_csn_chart.py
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
ALBUMS = [("Déjà Vu (1970)", 1, 1), ("4 Way Street (1971)", 1, 2),
          ("So Far (1974)", 1, 1), ("CSN (1977)", 2, 9)]
SINGLES = [("Just a Song Before I Go (1977)", 7, 10), ("Woodstock (1970)", 11, 3),
           ("Ohio (1970)", 14, 16), ("Teach Your Children (1970)", 16, 8),
           ("Our House (1970)", 30, 13), ("Fair Game (1977)", 43, 42)]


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


STUBS = ("crosby-stills-nash-album-peaks", "crosby-stills-nash-single-peaks")
for w in (1200, 800, 400):
    chart(w, ALBUMS, 12, [12, 10, 8, 6, 4, 2, 1], "Album chart peak (right is higher)",
          "CSN and CSNY 70s Album Peaks: US, Canada", "CSN Albums", STUBS[0])
    chart(w, SINGLES, 50, [50, 40, 30, 20, 10, 1], "Singles chart peak (right is higher)",
          "CSN and CSNY 70s Single Peaks: US, Canada", "CSN Singles", STUBS[1])
for stub in STUBS:
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

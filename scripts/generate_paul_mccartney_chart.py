#!/usr/bin/env python3
"""One-off: render two charts for /blog/artists/paul-mccartney-songs/.
1. paul-mccartney-hot100-peaks: Billboard Hot 100 peaks of the McCartney / Wings singles on the page.
2. paul-mccartney-album-peaks: US and UK peaks of the 1970s studio and live albums.
Numbers from Wikipedia's "Wings discography" and "Paul McCartney discography" (checked 2026-11-29).
Outputs 1200w/800w/400w JPG + WebP like the other artist charts.
Run once, by hand: python3 scripts/generate_paul_mccartney_chart.py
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

HOT = [("Uncle Albert/Admiral Halsey (1971)", 1), ("My Love (1973)", 1), ("Band on the Run (1974)", 1),
       ("Listen to What the Man Said (1975)", 1), ("Silly Love Songs (1976)", 1), ("With a Little Luck (1978)", 1),
       ("Live and Let Die (1973)", 2), ("Let 'Em In (1976)", 3), ("Junior's Farm (1974)", 3),
       ("Another Day (1971)", 5), ("Goodnight Tonight (1979)", 5), ("Jet (1974)", 7),
       ("Hi, Hi, Hi (1972)", 10), ("Maybe I'm Amazed, live (1977)", 10)]
ALBUMS = [("McCartney\n1970", 1, 2), ("Ram\n1971", 2, 1), ("Wild Life\n1971", 10, 11), ("Red Rose\nSpeedway\n1973", 1, 5),
          ("Band on\nthe Run\n1973", 1, 1), ("Venus and\nMars\n1975", 1, 1), ("Speed of\nSound\n1976", 1, 2),
          ("London\nTown\n1978", 2, 4), ("Back to\nthe Egg\n1979", 8, 6)]


def save(fig, stub, w):
    jpg = OUT / f"{stub}-{w}w.jpg" if w == 1200 else SRCSET / f"{stub}-{w}w.jpg"
    fig.savefig(jpg, format="jpg", facecolor=BG)
    fig.savefig(SRCSET / f"{stub}-{w}w.webp", format="webp", facecolor=BG)
    plt.close(fig)


def hot(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(HOT))
    ys = range(len(rows))
    for y, (name, pk) in zip(ys, rows):
        c = GOLD if pk == 1 else WARM
        ax.hlines(y, 13, pk, color=c, linewidth=max(2, w / 300), zorder=3)
        ax.plot(pk, y, "o", color=c, markersize=max(5, w / 130), zorder=4)
        ax.text(pk - 0.4, y, f"No. {pk}", va="center", ha="left", color=TEXT, fontsize=max(7, w / 110), fontweight="bold")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(6, w / 115))
    ax.set_xlim(13, -3)
    ax.set_xticks([10, 7, 5, 3, 1])
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 110))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel("Billboard Hot 100 peak (right is higher)", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("McCartney and Wings 70s Singles: Hot 100 Peaks" if w >= 800 else "McCartney 70s Hot 100 Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "paul-mccartney-hot100-peaks", w)


def albums(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    bw = 0.36
    for i, (name, us, uk) in enumerate(ALBUMS):
        for dx, pk, c, lab in ((-bw / 2, us, GOLD, "US"), (bw / 2, uk, WARM, "UK")):
            h = 12 - pk
            ax.bar(i + dx, h, width=bw, color=c, zorder=3, label=lab if i == 0 else None)
            ax.text(i + dx, h + 0.2, f"{pk}", ha="center", va="bottom", color=TEXT,
                    fontsize=max(8, w / 95), fontweight="bold")
    ax.set_xticks(range(len(ALBUMS)))
    ax.set_xticklabels([a[0] for a in ALBUMS], color=TEXT, fontsize=max(6, w / 125))
    ax.set_ylim(0, 12.5)
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.set_ylabel("Taller bar = higher peak", color=MUTED, fontsize=max(8, w / 115))
    ax.legend(facecolor=BG, edgecolor=BORDER, labelcolor=TEXT, fontsize=max(8, w / 110), loc="upper right")
    ax.set_title("McCartney and Wings 70s Studio Albums: US and UK Peaks" if w >= 800 else "McCartney 70s Album Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "paul-mccartney-album-peaks", w)


for w in (1200, 800, 400):
    hot(w)
    albums(w)
for stub in ("paul-mccartney-hot100-peaks", "paul-mccartney-album-peaks"):
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")

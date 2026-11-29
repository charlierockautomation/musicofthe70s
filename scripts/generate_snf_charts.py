#!/usr/bin/env python3
"""One-off: render two charts for /blog/albums/saturday-night-fever-soundtrack/ (slot 5.3).
1. snf-hot100-peaks: Billboard Hot 100 peaks of the 10 soundtrack tracks that charted as singles in the US.
   Seven No. 1 weeks come from data/billboard/hot100_weekly.json; Disco Inferno 11, More Than a Woman (Tavares) 32 and
   Boogie Shoes 35 from the Wikipedia song pages (opened 2026-11-29).
2. snf-track-lengths: running time of all 17 tracks, from Wikipedia's track listing of the album.
Outputs 1200w/800w/400w JPG + WebP like the other charts. Run once, by hand: python3 scripts/generate_snf_charts.py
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

HOT = [("Jive Talkin' (1975)", 1), ("You Should Be Dancing (1976)", 1), ("A Fifth of Beethoven (1976)", 1),
       ("How Deep Is Your Love (1977)", 1), ("Stayin' Alive (1978)", 1), ("Night Fever (1978)", 1),
       ("If I Can't Have You (1978)", 1), ("Disco Inferno (1978)", 11), ("More Than a Woman, Tavares (1978)", 32),
       ("Boogie Shoes (1978)", 35)]
LENGTHS = [("Stayin' Alive", 4 + 45 / 60), ("How Deep Is Your Love", 4 + 3 / 60), ("Night Fever", 3 + 33 / 60),
           ("More Than a Woman (Bee Gees)", 3 + 17 / 60), ("If I Can't Have You", 3.0), ("A Fifth of Beethoven", 3 + 2 / 60),
           ("More Than a Woman (Tavares)", 3 + 16 / 60), ("Manhattan Skyline", 4 + 44 / 60), ("Calypso Breakdown", 7 + 50 / 60),
           ("Night on Disco Mountain", 5 + 12 / 60), ("Open Sesame", 4 + 1 / 60), ("Jive Talkin'", 3 + 45 / 60),
           ("You Should Be Dancing", 4 + 17 / 60), ("Boogie Shoes", 2 + 16 / 60), ("Salsation", 3 + 50 / 60),
           ("K-Jee", 4 + 12 / 60), ("Disco Inferno", 10 + 52 / 60)]


def save(fig, stub, w):
    jpg = OUT / f"{stub}-{w}w.jpg" if w == 1200 else SRCSET / f"{stub}-{w}w.jpg"
    fig.savefig(jpg, format="jpg", facecolor=BG)
    fig.savefig(SRCSET / f"{stub}-{w}w.webp", format="webp", facecolor=BG)
    plt.close(fig)


def mmss(x):
    m = int(x)
    s = round((x - m) * 60)
    return f"{m}:{s:02d}"


def hot(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(HOT))
    ys = range(len(rows))
    for y, (name, pk) in zip(ys, rows):
        c = GOLD if pk == 1 else WARM
        ax.hlines(y, 40, pk, color=c, linewidth=max(2, w / 300), zorder=3)
        ax.plot(pk, y, "o", color=c, markersize=max(5, w / 130), zorder=4)
        ax.text(pk - 0.8, y, f"No. {pk}", va="center", ha="left", color=TEXT, fontsize=max(7, w / 110), fontweight="bold")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(6, w / 115))
    ax.set_xlim(40, -8)
    ax.set_xticks([35, 30, 20, 10, 1])
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 110))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel("Billboard Hot 100 peak (right is higher)", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Saturday Night Fever Soundtrack: Hot 100 Peaks" if w >= 800 else "SNF Hot 100 Peaks", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "snf-hot100-peaks", w)


def lengths(w):
    dpi = 100
    fig, ax = plt.subplots(figsize=(w / dpi, w * 0.5625 / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    rows = list(reversed(LENGTHS))
    ys = range(len(rows))
    for y, (name, mins) in zip(ys, rows):
        c = GOLD if mins > 7 else WARM
        ax.barh(y, mins, color=c, height=0.66, zorder=3)
        ax.text(mins + 0.15, y, mmss(mins), va="center", ha="left", color=TEXT, fontsize=max(6, w / 125), fontweight="bold")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([r[0] for r in rows], color=TEXT, fontsize=max(6, w / 130))
    ax.set_xlim(0, 12.5)
    ax.tick_params(colors=TEXT, labelsize=max(7, w / 120))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(axis="x", color=BORDER, linewidth=0.6, zorder=0)
    ax.set_xlabel("Minutes per track, in album order", color=MUTED, fontsize=max(8, w / 115))
    ax.set_title("Saturday Night Fever Soundtrack: How Long Each Track Runs" if w >= 800 else "SNF Track Lengths", color=TEXT,
                 fontsize=max(11, w / 80), fontweight="bold", pad=14, loc="left")
    fig.tight_layout(pad=1.4)
    save(fig, "snf-track-lengths", w)


for w in (1200, 800, 400):
    hot(w)
    lengths(w)
for stub in ("snf-hot100-peaks", "snf-track-lengths"):
    shutil.copy(OUT / f"{stub}-1200w.jpg", SRCSET / f"{stub}-1200w.jpg")
print("charts done")

#!/usr/bin/env python3
"""Shared helpers for the Pinterest pipeline (build_pins.py, pinterest_schedule.py,
check_pinterest.py). Page discovery, feed routing, text extraction.

Eligible pages = every sitemap.xml URL except the exclusions below. Each eligible
URL belongs to exactly one of three feeds (see feed_for).
"""
import datetime
import html
import json
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://musicofthe70s.net"
PINS_DIR = ROOT / "pins"
SCHEDULE_PATH = ROOT / "scripts" / "pinterest_schedule.json"
FEEDS = ["70s-songs", "70s-artists", "70s-music"]
DAILY_CAP = 3

EXCLUDED_PATHS = {
    "/", "/blog/",
    "/blog/songs/", "/blog/artists/", "/blog/genres/", "/blog/years/", "/blog/trivia/",
    "/pages/about", "/pages/contact", "/pages/privacy-policy", "/pages/terms-of-use",
    "/about/author/", "/about/methodology/",
}

MONTHS = ["january", "february", "march", "april", "may", "june", "july",
          "august", "september", "october", "november", "december"]
DATE_SLUG = re.compile(
    r"^(?P<m>%s)-(?P<d>\d{1,2})-in-music-history$|^this-week-in-music-history-(?P<m2>%s)-(?P<d2>\d{1,2})$"
    % ("|".join(MONTHS), "|".join(MONTHS)))
CHART_IMG = re.compile(r"(peaks|-runs-|weeks|-years-|year-end|platinum|album-sales|track-lengths)", re.I)


def path_of(url: str) -> str:
    return url[len(SITE):] if url.startswith(SITE) else url


def sitemap_urls():
    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    return re.findall(r"<loc>(.*?)</loc>", sm)


def eligible_urls():
    return [u for u in sitemap_urls() if path_of(u) not in EXCLUDED_PATHS]


def page_file(url: str) -> Path:
    p = path_of(url)
    if p.endswith("/"):
        return ROOT / p.strip("/") / "index.html"
    return ROOT / (p.strip("/") + ".html")


def last_segment(url: str) -> str:
    return path_of(url).strip("/").split("/")[-1]


def category(url: str) -> str:
    parts = path_of(url).strip("/").split("/")
    if parts[0] == "blog" and len(parts) > 1:
        return parts[1]
    return parts[0]


def pin_slug_map(urls):
    """url -> pin slug (last path segment; category-prefixed on collision)."""
    seen = {}
    for u in urls:
        seen.setdefault(last_segment(u), []).append(u)
    out = {}
    for slug, group in seen.items():
        for u in group:
            out[u] = slug if len(group) == 1 else f"{category(u)}-{slug}"
    return out


def feed_for(url: str) -> str:
    p = path_of(url)
    if p.startswith("/blog/songs/") or p.startswith("/blog/years/"):
        return "70s-songs"
    if p.startswith("/blog/artists/"):
        return "70s-artists"
    if p.startswith(("/blog/genres/", "/blog/trivia/", "/pages/")) or p == "/radio/":
        return "70s-music"
    raise ValueError(f"no feed for {url}")


def date_page(url: str):
    """(month, day) for an 'in music history' date page, else None."""
    m = DATE_SLUG.match(last_segment(url))
    if not m:
        return None
    mon = m.group("m") or m.group("m2")
    day = m.group("d") or m.group("d2")
    return MONTHS.index(mon) + 1, int(day)


def kicker_for(url: str) -> str:
    p = path_of(url)
    if date_page(url):
        return "THIS DAY IN MUSIC"
    if p.startswith("/blog/songs/"):
        return "SONGS"
    if p.startswith("/blog/artists/"):
        return "ARTIST"
    if p.startswith("/blog/genres/"):
        return "GENRE"
    if p.startswith("/blog/years/"):
        return "YEAR"
    if p.startswith("/blog/trivia/"):
        return "TRIVIA"
    if p.startswith("/pages/"):
        return "TOOL"
    if p == "/radio/":
        return "RADIO"
    raise ValueError(url)


def clean_text(s: str) -> str:
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def read_page(url: str):
    """Return dict(title, description, date, chart) pulled from the page source."""
    t = page_file(url).read_text(encoding="utf-8", errors="ignore")
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S)
    md = re.search(r'<meta name="description" content="(.*?)"', t, re.S)
    dp = re.search(r'"datePublished":\s*"([^"]+)"', t)
    chart = None
    for src in re.findall(r'<img[^>]+src="([^"]+)"', t):
        if CHART_IMG.search(src) and "infographic" not in src:
            f = ROOT / src.lstrip("/")
            if src.startswith("/") and f.is_file():
                chart = str(f.relative_to(ROOT))
                break
    return {
        "title": clean_text(h1.group(1)) if h1 else "",
        "description": clean_text(md.group(1)) if md else "",
        "date": dp.group(1)[:10] if dp else None,
        "chart": chart,
    }


def git_first_add(path: Path):
    """ISO date a file was first committed, or None (uncommitted / no history)."""
    try:
        out = subprocess.run(
            ["git", "log", "--diff-filter=A", "--follow", "--format=%as", "--", str(path)],
            cwd=ROOT, capture_output=True, text=True, check=True, timeout=30,
            env={"PATH": os.environ.get("PATH") or "/usr/bin:/bin",
                 "HOME": os.environ.get("HOME") or "/tmp", "LC_ALL": "C"}).stdout.split()
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return None
    return out[-1] if out else None


def published_date(url: str, info=None):
    """Publish date: JSON-LD datePublished, else first git add, else today (UTC)."""
    info = info or read_page(url)
    return (info["date"] or git_first_add(page_file(url))
            or datetime.datetime.now(datetime.timezone.utc).date().isoformat())


def today_utc() -> datetime.date:
    return datetime.datetime.now(datetime.timezone.utc).date()


def load_schedule():
    if SCHEDULE_PATH.exists():
        return json.loads(SCHEDULE_PATH.read_text(encoding="utf-8"))
    return None

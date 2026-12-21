#!/usr/bin/env python3
"""Slow-release schedule for the Pinterest RSS feeds -> scripts/pinterest_schedule.json.

The Pages Function (functions/feeds/[name].js) serves only items whose release date is
today (UTC) or earlier, so a feed grows by a few pins a day instead of dumping the site.

Rules (Charlie, 2026-12-20):
  * Day one = the deploy date: exactly one item in each of the three feeds (newest first).
  * NEW PAGES GO FIRST: a page that appears after the deploy releases the day after it is
    first scheduled (= the day it goes live), ahead of everything else, however many there
    are that day.
  * "In music history" date pages that were already live release 14 days before their
    calendar date (the next time it comes round).
  * Backlog (every other page live at deploy): fills what is left of 3 items a day in
    total, one per feed per day, newest first. A day already at 3 releases no backlog.
  * A release date that has passed (<= today) is never changed.

Run after build_pins.py, in the same commit that puts a page live:
    python3 scripts/build_pins.py && python3 scripts/pinterest_schedule.py
"""
import datetime
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pinterest_common as pc  # noqa: E402

ONE_DAY = datetime.timedelta(days=1)
TITLE_MAX, DESC_MAX = 100, 500


def clip(s: str, limit: int) -> str:
    if len(s) <= limit:
        return s
    return s[:limit - 1].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"


def date_release(month: int, day: int, after: datetime.date) -> datetime.date:
    """Release = 14 days before the next calendar occurrence, strictly after `after`."""
    for year in range(after.year, after.year + 3):
        try:
            occurrence = datetime.date(year, month, day)
        except ValueError:
            continue
        release = occurrence - datetime.timedelta(days=14)
        if release > after:
            return release
    raise ValueError((month, day))


def build_schedule(pages: dict, existing, today: datetime.date, cap: int = pc.DAILY_CAP):
    """Pure function. pages: url -> dict(feed, title, description, image, bytes,
    published (iso), md ((month, day) or None)).  existing: previous schedule dict or None.
    Returns the new schedule dict."""
    initial = existing is None
    deploy = today if initial else datetime.date.fromisoformat(existing["meta"]["deploy_date"])
    old = {} if initial else {i["url"]: i for i in existing["items"]}
    out = {}

    def entry(url, release, kind, published):
        p = pages[url]
        return {"url": url, "feed": p["feed"], "title": clip(p["title"], TITLE_MAX),
                "description": clip(p["description"], DESC_MAX), "image": p["image"],
                "bytes": p["bytes"], "release": release.isoformat(), "kind": kind,
                "published": published}

    pending = []  # urls still to place
    for url in pages:
        o = old.get(url)
        if o and datetime.date.fromisoformat(o["release"]) <= today:
            out[url] = entry(url, datetime.date.fromisoformat(o["release"]), o["kind"], o["published"])
        elif o and o["kind"] == "new":
            out[url] = entry(url, datetime.date.fromisoformat(o["release"]), "new", o["published"])
        elif not initial and url not in old:
            out[url] = entry(url, today + ONE_DAY, "new", today.isoformat())
        else:
            pending.append(url)

    by_newest = sorted(pending, key=lambda u: (pages[u]["published"], u), reverse=True)

    if initial:  # day one: the newest ordinary page of each feed
        for feed in pc.FEEDS:
            for u in by_newest:
                if pages[u]["feed"] == feed and not pages[u]["md"]:
                    out[u] = entry(u, today, "backlog", pages[u]["published"])
                    break
        pending = [u for u in pending if u not in out]

    backlog = []
    for u in pending:
        if pages[u]["md"]:
            m, d = pages[u]["md"]
            out[u] = entry(u, date_release(m, d, today), "date", pages[u]["published"])
        else:
            backlog.append(u)
    backlog.sort(key=lambda u: (pages[u]["published"], u), reverse=True)

    counts, day_feeds = {}, {}
    for e in out.values():
        r = datetime.date.fromisoformat(e["release"])
        counts[r] = counts.get(r, 0) + 1
        day_feeds.setdefault(r, set()).add(e["feed"])

    day = today + ONE_DAY
    while backlog:
        slots = max(0, cap - counts.get(day, 0))
        picked = []
        for avoid in (day_feeds.get(day, set()), set()):  # prefer feeds not already on that day
            for u in list(backlog):
                if len(picked) >= slots:
                    break
                f = pages[u]["feed"]
                if f in avoid or any(pages[p]["feed"] == f for p in picked):
                    continue
                picked.append(u)
                backlog.remove(u)
            if len(picked) >= slots:
                break
        for u in picked:
            out[u] = entry(u, day, "backlog", pages[u]["published"])
        counts[day] = counts.get(day, 0) + len(picked)
        day_feeds.setdefault(day, set()).update(pages[u]["feed"] for u in picked)
        day += ONE_DAY

    items = sorted(out.values(), key=lambda e: (e["release"], e["feed"], e["url"]))
    return {"meta": {"deploy_date": deploy.isoformat(), "daily_cap": cap,
                     "feeds": pc.FEEDS}, "items": items}


def collect_pages():
    urls = pc.eligible_urls()
    slugs = pc.pin_slug_map(urls)
    pages = {}
    for u in urls:
        info = pc.read_page(u)
        pin = pc.PINS_DIR / f"{slugs[u]}.jpg"
        if not pin.is_file():
            sys.exit(f"no pin for {u}: run scripts/build_pins.py first")
        pages[u] = {"feed": pc.feed_for(u), "title": info["title"],
                    "description": info["description"],
                    "image": f"{pc.SITE}/pins/{slugs[u]}.jpg", "bytes": pin.stat().st_size,
                    "published": pc.published_date(u, info), "md": pc.date_page(u)}
    return pages


def main():
    today = pc.today_utc()
    if "--today" in sys.argv:
        today = datetime.date.fromisoformat(sys.argv[sys.argv.index("--today") + 1])
    existing = pc.load_schedule()
    sched = build_schedule(collect_pages(), existing, today)
    pc.SCHEDULE_PATH.write_text(json.dumps(sched, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    per_feed = {f: sum(1 for i in sched["items"] if i["feed"] == f) for f in pc.FEEDS}
    last_backlog = max((i["release"] for i in sched["items"] if i["kind"] == "backlog"), default="none")
    print(f"schedule: {len(sched['items'])} items {per_feed}; last backlog release {last_backlog}")


if __name__ == "__main__":
    main()

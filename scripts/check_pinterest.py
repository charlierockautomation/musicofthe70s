#!/usr/bin/env python3
"""PUBLISH GATE: Pinterest pins, schedule and feeds. Prints PASS or the failures (exit 1).

Run after build_pins.py and pinterest_schedule.py, before every commit that adds or
changes a page:   python3 scripts/check_pinterest.py

Fails if: the home page lacks the p:domain_verify claim tag; an eligible sitemap URL has no
schedule entry or no pin; a page published after the deploy is scheduled later than the day
after it went live; a pin is not 1000x1500 (JPEG) or is over 300 KB; an item link is not in
sitemap.xml; a URL is in two feeds; a feed item has anything other than exactly one
<enclosure>; more than 3 items share a release date after day one (unless the extras are
newly published pages); a passed release date changed since HEAD; a feed or pin URL leaked
into sitemap.xml or llms.txt.
"""
import datetime
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pinterest_common as pc  # noqa: E402
from PIL import Image  # noqa: E402

CLAIM = '<meta name="p:domain_verify" content="c1414cd16e5e65540efd40a8e54f0460"/>'
ENV = {"PATH": os.environ.get("PATH") or "/usr/bin:/bin", "HOME": os.environ.get("HOME") or "/tmp",
       "LC_ALL": "C"}
fails = []


def fail(msg):
    fails.append(msg)


def run(cmd, timeout=60):
    return subprocess.run(cmd, cwd=pc.ROOT, capture_output=True, text=True, timeout=timeout, env=ENV)


def git_first_add_map():
    # --no-renames: a page that git sees as renamed is otherwise not an "A" entry, its add date is lost
    # and the lookup falls back to today, which flags an old page as newly added after the deploy
    r = run(["git", "log", "--no-renames", "--diff-filter=A", "--name-only", "--format=@%as"], timeout=120)
    m, cur = {}, None
    for line in r.stdout.splitlines():
        if line.startswith("@"):
            cur = line[1:]
        elif line:
            m[line] = cur  # log is newest first, so the last write is the earliest add
    return m


def main():
    today = pc.today_utc()

    # 1. claim tag, home page only
    home = (pc.ROOT / "index.html").read_text(encoding="utf-8")
    if CLAIM not in home:
        fail("home page lacks the p:domain_verify claim tag")
    for u in pc.sitemap_urls():
        if pc.path_of(u) != "/" and "p:domain_verify" in pc.page_file(u).read_text(encoding="utf-8", errors="ignore"):
            fail(f"claim tag outside the home page: {u}")

    sched = pc.load_schedule()
    if not sched:
        fail("scripts/pinterest_schedule.json missing: run scripts/pinterest_schedule.py")
        return report()
    items = sched["items"]
    deploy = datetime.date.fromisoformat(sched["meta"]["deploy_date"])
    sitemap = set(pc.sitemap_urls())
    eligible = pc.eligible_urls()
    slugs = pc.pin_slug_map(eligible)
    by_url = {}
    for i in items:
        if i["url"] in by_url:
            fail(f"URL scheduled twice: {i['url']}")
        by_url[i["url"]] = i

    # 2. every eligible URL has an entry and a pin
    for u in eligible:
        if u not in by_url:
            fail(f"no schedule entry: {u}")
        pin = pc.PINS_DIR / f"{slugs[u]}.jpg"
        if not pin.is_file():
            fail(f"no pin image: {pin.relative_to(pc.ROOT)}")

    # 3-4. per item checks
    for i in items:
        u = i["url"]
        if u not in sitemap:
            fail(f"item link not in sitemap.xml: {u}")
            continue
        if u not in slugs:
            fail(f"item is not an eligible page: {u}")
            continue
        if u.endswith(".html"):
            fail(f"item link ends in .html: {u}")
        if pc.feed_for(u) != i["feed"]:
            fail(f"wrong feed for {u}: {i['feed']}")
        if not 0 < len(i["title"]) <= 100:
            fail(f"title length {len(i['title'])}: {u}")
        if not 0 < len(i["description"]) <= 500:
            fail(f"description length {len(i['description'])}: {u}")
        pin = pc.PINS_DIR / f"{slugs[u]}.jpg"
        if i["image"] != f"{pc.SITE}/pins/{slugs[u]}.jpg":
            fail(f"image URL does not match the pin for {u}")
        if pin.is_file():
            size = pin.stat().st_size
            if size > 300 * 1024:
                fail(f"pin over 300 KB ({size}): {pin.name}")
            if size != i["bytes"]:
                fail(f"schedule bytes {i['bytes']} != file size {size}: {pin.name}")
            with Image.open(pin) as im:
                if im.size != (1000, 1500) or im.format != "JPEG":
                    fail(f"pin not 1000x1500 JPEG ({im.size} {im.format}): {pin.name}")

    # 5. rendered feeds: exactly one enclosure per item, valid RSS 2.0, date filter
    def render(date):
        r = run(["node", "scripts/pinterest_render.mjs", date])
        if r.returncode != 0:
            fail(f"feed render failed: {r.stderr.strip()[:300]}")
            return {}
        return json.loads(r.stdout)

    def parse_items(xml, feed, label):
        try:
            root = ET.fromstring(xml)
        except ET.ParseError as e:
            fail(f"{label} {feed}: not well-formed XML ({e})")
            return []
        if root.tag != "rss" or root.get("version") != "2.0":
            fail(f"{label} {feed}: not RSS 2.0")
        if root.findall(".//{*}image") or root.findall(".//{http://search.yahoo.com/mrss/}content"):
            fail(f"{label} {feed}: <image> or media:content present")
        out = root.findall("./channel/item")
        for it in out:
            enc = it.findall("enclosure")
            if len(enc) != 1 or len(list(it)) != 6:
                fail(f"{label} {feed}: item has {len(enc)} enclosures / {len(list(it))} children")
                continue
            e = enc[0]
            if e.get("type") != "image/jpeg" or not (e.get("url") or "").startswith(pc.SITE + "/pins/"):
                fail(f"{label} {feed}: bad enclosure {e.attrib}")
            link, guid = it.findtext("link"), it.findtext("guid")
            if link != guid:
                fail(f"{label} {feed}: guid != link for {link}")
            if len(it.findtext("title") or "") > 100 or len(it.findtext("description") or "") > 500:
                fail(f"{label} {feed}: title/description too long for {link}")
            if (link or "").endswith(".html"):
                fail(f"{label} {feed}: link ends in .html: {link}")
            if by_url.get(link, {}).get("bytes") != int(e.get("length") or -1):
                fail(f"{label} {feed}: enclosure length wrong for {link}")
        return out

    full = render("2099-01-01")
    seen = {}
    for feed in pc.FEEDS:
        got = parse_items(full.get(feed, "<x/>"), feed, "full")
        want = sum(1 for i in items if i["feed"] == feed)
        if len(got) != want:
            fail(f"{feed}: feed has {len(got)} items, schedule has {want}")
        for it in got:
            link = it.findtext("link")
            if link in seen and seen[link] != feed:
                fail(f"URL in two feeds: {link}")
            seen[link] = feed
    day1 = render(deploy.isoformat())
    for feed in pc.FEEDS:
        n = len(parse_items(day1.get(feed, "<x/>"), feed, "day one"))
        if n != 1:
            fail(f"day one {feed}: {n} items, must be exactly 1")
    now_feeds = render(today.isoformat())
    for feed in pc.FEEDS:
        for it in parse_items(now_feeds.get(feed, "<x/>"), feed, "today"):
            rel = by_url.get(it.findtext("link"), {}).get("release", "9999")
            if rel > today.isoformat():
                fail(f"future-dated item served today: {it.findtext('link')} ({rel})")

    # 6. new pages release the day after they go live
    first_add = git_first_add_map()
    for i in items:
        u = i["url"]
        rel = datetime.date.fromisoformat(i["release"])
        if i["kind"] == "new":
            if rel > datetime.date.fromisoformat(i["published"]) + datetime.timedelta(days=1):
                fail(f"new page scheduled later than the day after it went live: {u}")
        if u in slugs:
            rel_path = str(pc.page_file(u).relative_to(pc.ROOT))
            added = datetime.date.fromisoformat(first_add.get(rel_path) or today.isoformat())
            if added > deploy and rel > added + datetime.timedelta(days=1):
                fail(f"page added {added} is scheduled {rel}, later than the day after it went live: {u}")
            if added > deploy and i["kind"] != "new" and rel > today + datetime.timedelta(days=1):
                fail(f"page added after the deploy is not flagged new: {u}")

    # 7. daily cap after day one
    per_day = {}
    for i in items:
        per_day.setdefault(i["release"], []).append(i)
    for d, group in sorted(per_day.items()):
        if d <= deploy.isoformat():
            continue
        extras = len(group) - sum(1 for i in group if i["kind"] == "new")
        if len(group) > 3 and extras > 3:
            fail(f"{d}: {len(group)} items release (max 3 unless extras are new pages)")

    # 8. passed release dates unchanged since HEAD
    prev = run(["git", "show", "HEAD:scripts/pinterest_schedule.json"])
    if prev.returncode == 0:
        old = {i["url"]: i["release"] for i in json.loads(prev.stdout)["items"]}
        for u, rel in old.items():
            if rel <= today.isoformat() and u in by_url and by_url[u]["release"] != rel:
                fail(f"passed release date changed for {u}: {rel} -> {by_url[u]['release']}")

    # 9. feeds and pins stay out of the sitemap and llms.txt; no static feed files
    for name in ("sitemap.xml", "llms.txt"):
        t = (pc.ROOT / name).read_text(encoding="utf-8", errors="ignore")
        if "/feeds/" in t or "/pins/" in t:
            fail(f"{name} mentions /feeds/ or /pins/")
    if (pc.ROOT / "feeds").exists():
        fail("static feeds/ folder exists: feeds come only from functions/feeds/[name].js")
    return report()


def report():
    if fails:
        print(f"check_pinterest: FAIL ({len(fails)})")
        for f in fails[:60]:
            print("  -", f)
        if len(fails) > 60:
            print(f"  ... and {len(fails) - 60} more")
        sys.exit(1)
    print("PASS")


if __name__ == "__main__":
    main()

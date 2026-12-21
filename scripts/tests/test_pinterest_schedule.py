"""Unit tests for the Pinterest schedule rules.  Run: python3 -m unittest discover scripts/tests"""
import datetime
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pinterest_schedule as ps  # noqa: E402

D = datetime.date
FEEDS = ["70s-songs", "70s-artists", "70s-music"]


def page(feed, published, md=None):
    return {"feed": feed, "title": "T", "description": "D", "image": "https://x/p.jpg",
            "bytes": 1000, "published": published, "md": md}


def make_pages(n_each=10):
    pages = {}
    for f in FEEDS:
        for i in range(n_each):
            pages[f"https://x/{f}/{i}"] = page(f, f"2026-10-{i + 1:02d}")
    return pages


def by_day(sched):
    out = {}
    for i in sched["items"]:
        out.setdefault(i["release"], []).append(i)
    return out


class Schedule(unittest.TestCase):
    TODAY = D(2026, 12, 20)

    def test_day_one_is_one_per_feed_and_cap_holds(self):
        s = ps.build_schedule(make_pages(), None, self.TODAY)
        days = by_day(s)
        first = days["2026-12-20"]
        self.assertEqual(sorted(i["feed"] for i in first), sorted(FEEDS))
        for d, items in days.items():
            self.assertLessEqual(len(items), 3, d)
        # newest first: the day-one song is the newest song page
        self.assertTrue(any(i["url"].endswith("songs/9") for i in first))

    def test_date_pages_release_14_days_before_next_occurrence(self):
        pages = make_pages()
        pages["https://x/70s-music/date"] = page("70s-music", "2026-10-26", md=(1, 9))
        pages["https://x/70s-music/date2"] = page("70s-music", "2026-10-26", md=(12, 12))
        s = ps.build_schedule(pages, None, self.TODAY)
        rel = {i["url"]: i["release"] for i in s["items"]}
        self.assertEqual(rel["https://x/70s-music/date"], "2026-12-26")  # Jan 9 2027 - 14
        self.assertEqual(rel["https://x/70s-music/date2"], "2027-11-28")  # Dec 12 2027 - 14

    def test_new_pages_go_first_whatever_the_count(self):
        pages = make_pages()
        s1 = ps.build_schedule(pages, None, self.TODAY)
        nxt = self.TODAY + datetime.timedelta(days=1)
        for k in range(5):
            pages[f"https://x/70s-songs/new{k}"] = page("70s-songs", nxt.isoformat())
        s2 = ps.build_schedule(pages, s1, nxt)  # script runs the day the pages go live
        tomorrow = (nxt + datetime.timedelta(days=1)).isoformat()
        items = by_day(s2)[tomorrow]
        new = [i for i in items if i["kind"] == "new"]
        self.assertEqual(len(new), 5)
        self.assertEqual(len(items), 5)  # new pages already exceed 3: no backlog that day
        for i in new:
            self.assertEqual(i["published"], nxt.isoformat())

    def test_two_new_pages_leave_one_backlog_slot(self):
        pages = make_pages()
        s1 = ps.build_schedule(pages, None, self.TODAY)
        for k in range(2):
            pages[f"https://x/70s-artists/new{k}"] = page("70s-artists", "2026-12-21")
        nxt = self.TODAY + datetime.timedelta(days=1)
        s2 = ps.build_schedule(pages, s1, nxt)
        items = by_day(s2)[(nxt + datetime.timedelta(days=1)).isoformat()]
        self.assertEqual(len(items), 3)
        self.assertEqual(sum(1 for i in items if i["kind"] == "new"), 2)

    def test_passed_release_dates_never_change(self):
        pages = make_pages()
        s1 = ps.build_schedule(pages, None, self.TODAY)
        later = self.TODAY + datetime.timedelta(days=6)
        pages["https://x/70s-songs/zzz"] = page("70s-songs", later.isoformat())
        s2 = ps.build_schedule(pages, s1, later)
        before = {i["url"]: i["release"] for i in s1["items"] if i["release"] <= later.isoformat()}
        after = {i["url"]: i["release"] for i in s2["items"]}
        for url, rel in before.items():
            self.assertEqual(after[url], rel)

    def test_idempotent_rerun(self):
        pages = make_pages()
        s1 = ps.build_schedule(pages, None, self.TODAY)
        s2 = ps.build_schedule(pages, s1, self.TODAY)
        self.assertEqual(s1["items"], s2["items"])

    def test_backlog_one_per_feed_per_day(self):
        s = ps.build_schedule(make_pages(), None, self.TODAY)
        for d, items in by_day(s).items():
            feeds = [i["feed"] for i in items]
            self.assertEqual(len(feeds), len(set(feeds)), d)


if __name__ == "__main__":
    unittest.main()

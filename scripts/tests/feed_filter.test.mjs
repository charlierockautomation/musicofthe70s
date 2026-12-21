// Unit tests for the feed date filter. Run: node --test scripts/tests/
import test from "node:test";
import assert from "node:assert/strict";
import { parseName, releasedItems, renderFeed } from "../../functions/_lib/feed.mjs";

const item = (url, release, feed = "70s-songs") => ({
  url, feed, release, title: "T " + url, description: "D", image: "https://x/pins/a.jpg", bytes: 123,
});
const ITEMS = [
  item("https://x/a", "2026-12-20"),
  item("https://x/b", "2026-12-21"),
  item("https://x/c", "2026-12-22"),
  item("https://x/d", "2027-01-30"),
  item("https://x/e", "2026-12-20", "70s-artists"),
];
const at = (d) => new Date(`${d}T00:00:00Z`);

test("nothing future-dated appears", () => {
  const got = releasedItems(ITEMS, "70s-songs", at("2026-12-21"));
  assert.deepEqual(got.map((i) => i.url).sort(), ["https://x/a", "https://x/b"]);
  for (const i of got) assert.ok(i.release <= "2026-12-21");
});

test("release day itself is included, one second before UTC midnight is not", () => {
  assert.equal(releasedItems(ITEMS, "70s-songs", new Date("2026-12-21T00:00:00Z")).length, 2);
  assert.equal(releasedItems(ITEMS, "70s-songs", new Date("2026-12-20T23:59:59Z")).length, 1);
});

test("an item stays once released", () => {
  const later = releasedItems(ITEMS, "70s-songs", at("2027-02-01")).map((i) => i.url);
  assert.ok(later.includes("https://x/a") && later.includes("https://x/d"));
});

test("only the requested feed", () => {
  assert.deepEqual(releasedItems(ITEMS, "70s-artists", at("2026-12-25")).map((i) => i.url), ["https://x/e"]);
});

test("rendered feed has no future item and exactly one enclosure per item", () => {
  const now = at("2026-12-21");
  const xml = renderFeed("70s-songs", releasedItems(ITEMS, "70s-songs", now), now);
  assert.equal((xml.match(/<item>/g) || []).length, 2);
  assert.equal((xml.match(/<enclosure /g) || []).length, 2);
  assert.ok(!xml.includes("https://x/c") && !xml.includes("https://x/d"));
  assert.ok(!xml.includes("<image") && !xml.includes("media:content"));
});

test("feed name parsing: unknown names are rejected", () => {
  assert.equal(parseName("pinterest-70s-songs.xml"), "70s-songs");
  assert.equal(parseName("pinterest-70s-artists.xml"), "70s-artists");
  assert.equal(parseName("pinterest-70s-music.xml"), "70s-music");
  assert.equal(parseName("pinterest-other.xml"), null);
  assert.equal(parseName("pinterest-70s-songs.xml.bak"), null);
  assert.equal(parseName(undefined), null);
});

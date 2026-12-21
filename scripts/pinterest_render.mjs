// Renders the three feeds exactly as the Pages Function would, for a given UTC date.
// Used by scripts/check_pinterest.py:  node scripts/pinterest_render.mjs 2099-01-01
import { readFileSync } from "node:fs";
import { FEEDS, releasedItems, renderFeed } from "../functions/_lib/feed.mjs";

const schedule = JSON.parse(readFileSync(new URL("./pinterest_schedule.json", import.meta.url), "utf8"));
const when = process.argv[2] ? new Date(`${process.argv[2]}T12:00:00Z`) : new Date();
const out = {};
for (const feed of Object.keys(FEEDS)) {
  out[feed] = renderFeed(feed, releasedItems(schedule.items, feed, when), when);
}
process.stdout.write(JSON.stringify(out));

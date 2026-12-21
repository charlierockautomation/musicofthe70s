// Pinterest RSS feeds: /feeds/pinterest-70s-songs.xml, -70s-artists.xml, -70s-music.xml
// Built from the slow-release schedule bundled below (kept in scripts/, never in dist/).
// Only /feeds/* runs this function (see _routes.json); every other URL stays static.
import schedule from "../../scripts/pinterest_schedule.json";
import { FEED_HEADERS, parseName, releasedItems, renderFeed } from "../_lib/feed.mjs";

export async function onRequest({ request, params }) {
  if (request.method !== "GET" && request.method !== "HEAD") {
    return new Response("Method not allowed", { status: 405, headers: { Allow: "GET, HEAD" } });
  }
  const feed = parseName(params.name);
  if (!feed) {
    return new Response("Not found", {
      status: 404,
      headers: { "Content-Type": "text/plain; charset=utf-8", "X-Robots-Tag": "noindex" },
    });
  }
  const now = new Date();
  const body = renderFeed(feed, releasedItems(schedule.items, feed, now), now);
  return new Response(request.method === "HEAD" ? null : body, { status: 200, headers: FEED_HEADERS });
}

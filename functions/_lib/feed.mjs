// Pure helpers for the Pinterest RSS feeds. No Pages route comes from this file
// (it exports no onRequest handler); functions/feeds/[name].js is the only route.

const SITE = "https://musicofthe70s.net";

export const FEEDS = {
  "70s-songs": {
    title: "Music of the 70s: Songs and Years",
    description: "Song stories and top songs of every year of the 1970s from musicofthe70s.net.",
  },
  "70s-artists": {
    title: "Music of the 70s: Artists",
    description: "Artist and band pages from musicofthe70s.net.",
  },
  "70s-music": {
    title: "Music of the 70s: Genres, Trivia and Tools",
    description: "Genre pages, 70s music trivia, tools and radio from musicofthe70s.net.",
  },
};

// "pinterest-70s-songs.xml" -> "70s-songs"; anything else -> null (the route answers 404).
export function parseName(name) {
  const m = /^pinterest-(70s-songs|70s-artists|70s-music)\.xml$/.exec(name || "");
  return m ? m[1] : null;
}

export function todayUtc(now = new Date()) {
  return now.toISOString().slice(0, 10);
}

// Slow release: only items whose release date is today (UTC) or earlier. An item
// stays once released, so the feed only ever grows. Newest release first.
export function releasedItems(items, feed, now = new Date()) {
  const today = todayUtc(now);
  return items
    .filter((i) => i.feed === feed && i.release <= today)
    .sort((a, b) => (a.release === b.release ? (a.url < b.url ? -1 : 1) : a.release < b.release ? 1 : -1));
}

export function xmlEscape(s) {
  return String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");
}

export function rfc822(isoDate) {
  const [y, m, d] = isoDate.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, d)).toUTCString();
}

export function renderFeed(feed, items, now = new Date()) {
  const meta = FEEDS[feed];
  const out = [];
  out.push('<?xml version="1.0" encoding="UTF-8"?>');
  out.push('<rss version="2.0">');
  out.push("<channel>");
  out.push(`<title>${xmlEscape(meta.title)}</title>`);
  out.push(`<link>${SITE}/</link>`);
  out.push(`<description>${xmlEscape(meta.description)}</description>`);
  out.push("<language>en-us</language>");
  out.push(`<lastBuildDate>${now.toUTCString()}</lastBuildDate>`);
  for (const i of items) {
    out.push("<item>");
    out.push(`<title>${xmlEscape(i.title)}</title>`);
    out.push(`<description>${xmlEscape(i.description)}</description>`);
    out.push(`<link>${xmlEscape(i.url)}</link>`);
    out.push(`<guid isPermaLink="true">${xmlEscape(i.url)}</guid>`);
    out.push(`<pubDate>${rfc822(i.release)}</pubDate>`);
    out.push(`<enclosure url="${xmlEscape(i.image)}" length="${i.bytes}" type="image/jpeg"/>`);
    out.push("</item>");
  }
  out.push("</channel>");
  out.push("</rss>");
  return out.join("\n") + "\n";
}

export const FEED_HEADERS = {
  "Content-Type": "application/rss+xml; charset=utf-8",
  "X-Robots-Tag": "noindex",
  "Cache-Control": "public, max-age=3600",
};

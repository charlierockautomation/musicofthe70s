---
name: publishing-workflow
description: Step-by-step publish sequence (verify_post.py, preview, SEO checklist, mobile check, commit/push, live verify), Blog Hub "Latest Posts" auto-rotation mechanics, and the tool-to-blog linking tier plan. Use when about to publish or update a post, when regenerating blog/index.html cards, or when discussing linking tools to blog content.
---

# Publishing Workflow — Full Detail

> **Article Standard gate (2026-11-08):** before step 2, register the page in `scripts/article_standard_pages.json` and run `python3 scripts/check_standard.py <page>` to PASS; `verify_post.py` and the git pre-commit hook enforce it, and `python3 scripts/check_standard.py --registered` plus `--site` join the pre-commit gate list. See the article-standard skill.

## Blog Hub "Latest Posts" Rotation
The Blog Hub's "Latest Posts" row is capped at 9 cards, newest first by
`datePublished`. Once a 10th post exists, the oldest drops off
automatically to make room, so the row never grows past 9 and never
needs manual pruning.

This is generated, not hand-edited. `scripts/generate_blog_hub_cards.py`
scans every `blog/<category>/<slug>/index.html` on disk, reads each
post's Article schema headline/datePublished, meta description, and
featured image, and rewrites the block between the
`<!-- LATEST-POSTS-START -->` / `<!-- LATEST-POSTS-END -->` markers in
`blog/index.html`. Never hand-edit cards inside those markers, the next
run will overwrite them.

The card excerpt is the post's own meta description, reused as-is, not
a separately hand-written blurb. Keep that in mind when writing a
post's meta description: it now doubles as visible hub-page prose, so
it must follow the same prose rules as body content (no em-dashes, no
banned words) even though it's typed into a `<meta>` tag.

Wired into `.github/workflows/update-generated-files.yml` alongside the
sitemap generator, same automatic-on-push mechanism, same standing
blocker: NOT YET PUSHED as of 2026-07-30, the deploy PAT lacks
`workflow` scope. Until that's resolved, run
`python3 scripts/generate_blog_hub_cards.py` manually and commit
`blog/index.html` after publishing or removing a post.

Category pages (`/blog/years/index.html` etc.) are NOT covered by this
rotation, they still get cards added by hand per the Publishing
Workflow below. Only the Blog Hub's "Latest Posts" row rotates.

## Mobile Check (required before any post ships)
Verify in Chrome DevTools responsive mode at 375px (iPhone SE) and 390px (iPhone 14) width:
- No horizontal scroll
- TOC block stacks correctly
- FAQ block stacks correctly
- Related-posts cards stack to single column
- Images scale correctly, no overflow
- Nav collapses to hamburger correctly
Report pass/fail explicitly before a post is considered ready to push.

## Publishing Workflow
1. Write/generate post content following the full template (post-template skill)
2. Run `python3 scripts/verify_post.py <path/to/post/index.html> "<focus keyword>"` — checks word count, keyword density, sentence-length distribution, em-dash count (correctly distinguishing the list-item numeric-separator exception from prose), banned words, FAQ schema/visible match, heading hierarchy, and keyword placement in one pass. Built 2026-07-31 after the same checks were re-derived by hand on four straight posts; use it instead of re-deriving them manually.
3. Preview locally (see repo-deploy skill)
4. Run through the full SEO checklist — every box checked (seo-rules skill)
5. Run the mobile check
6. Run `python3 scripts/check_clean_urls.py` — PUBLISH GATE pre-commit check (CLAUDE.md). Must print PASS (no internal href/canonical/og:url/JSON-LD field ending in ".html" or "index.html") before anything is committed.
6b. Run `python3 scripts/check_list_players.py` — must print PASS: every playable song list is a `data-inline-player` table loading /js/table-player.js, so it plays continuously until Stop.
6a. Run `python3 scripts/check_placeholders.py` — fails if any page shows filler text ("Placeholder intro", Lorem, TBD, TODO, coming soon). Must print PASS.
6b. Run `python3 scripts/check_chart_claims.py` — fails if a year-end rank is written as a peak/"reached #N", or year-end data is credited for a peak or weeks at #1. Must print PASS. Rule detail: data-sources skill, "Sourcing rule".
6c. Pinterest pin + slow release (added 2026-12-21). Every eligible sitemap page needs a pin and a schedule entry, in the SAME commit that puts the page live. Order matters because both scripts read sitemap.xml: (1) run `python3 scripts/generate_sitemap.py` (step 10 scripts) so the new URL is in sitemap.xml, (2) `python3 scripts/build_pins.py`, (3) `python3 scripts/pinterest_schedule.py`, (4) `python3 scripts/check_pinterest.py` must print PASS, (5) commit `pins/`, `scripts/pinterest_schedule.json` and `sitemap.xml` with the page. Rules the scripts enforce: new pages release the day after they go live, ahead of everything (however many); already-live "in music history" date pages release 14 days before their calendar date; backlog fills what is left of 3 items a day, one per feed, newest first; a release date that has passed never changes. Feeds `/feeds/pinterest-70s-{songs,artists,music}.xml` come from the Pages Function `functions/feeds/[name].js` (only `/feeds/*` runs it, see `_routes.json`); pins live at `/pins/<slug>.jpg` (`_headers`: noindex, 1 day cache); feeds and pins stay out of sitemap.xml and llms.txt. Pin text is only the page kicker, H1, first sentence of the meta description and the site name, so changing an H1 or meta description means rerunning build_pins.py. Unit tests: `python3 -m unittest discover scripts/tests` and `node --test scripts/tests/feed_filter.test.mjs`. Pages excluded from pins: home, /blog/, the five category listing pages, about, contact, privacy-policy, terms-of-use, /about/author/, /about/methodology/. Charlie's review of a pin is on the live Pinterest pin, not on the site.
7. Report checklist + mobile results before asking for approval to commit
8. Once approved: `git add -A && git commit -m "[description]" && git push`
9. Verify live site post-deploy (~60s wait, then hard refresh and check)
10. Regenerate site-wide derived files so the new post actually surfaces (CI workflow that would auto-run this on push stays unpushed by design, see repo-deploy skill): `python3 scripts/generate_blog_hub_cards.py && python3 scripts/generate_category_cards.py && python3 scripts/generate_sitemap.py && python3 scripts/generate_llms_txt.py && python3 scripts/generate_homepage_latest.py`. Then `git add -A && git commit -m "Regenerate blog hub, category cards, homepage latest, sitemap and llms.txt after [post] publish" && git push`. Do this every time without being asked, per standing instruction — a published post won't show on the Blog Hub, its category hub, or the homepage until this runs.
11. IndexNow ping (added 2026-11-15): once the pages are live (200), `python3 scripts/indexnow_ping.py <each new or changed URL>` (Bing and other IndexNow engines). Key file `b3ca876f32163268cb5539c55ce6d651.txt` sits at the site root; never change the key without the file. `--sitemap` resubmits every URL (use rarely).

## Tool-to-Blog Linking (Tier 1/2/3) — Tier 1 parked
Charlie proposed linking the site's interactive tools (Random 70s Song Generator, Random Artist Picker, Trivia Quiz, Decade Wheel) directly to on-site content instead of sending users to YouTube search results, to keep visitors on-domain. Scoped into three tiers 2026-08-06:
- **Tier 1**: swap each tool's "Search on YouTube" link for a real inline video embed. Blocked on a real data gap: none of the tools' JSON records store an actual video ID, only a `youtube_search` query string. A real embed needs either a live YouTube Data API lookup (new infrastructure, API key/quota/cost, this site is static with no backend) or a one-time verified-video-ID enrichment pass across up to 1,619 records. **Parked, not proceeding**, per explicit instruction.
- **Tier 2**: link tool results to matching blog posts about that specific song/artist, when one exists.
- **Tier 3**: lightweight auto-generated song/artist profile pages built from existing JSON data, for everything that doesn't get full blog-post treatment.

Tier 2 and Tier 3 are correctly gated on Artists/Songs posts actually existing first. Neither is scoped or started; there's no backlog of individual posts to link to yet.

# Asset Rama — Site Improvement Log

Backlog written by the hourly news task and the weekly review. Format:
`- [DD/MM/YYYY] area: suggestion`. The weekly review implements the best 1–3,
marks them DONE, and prunes this file below 100 lines. Pure "audit passed,
nothing to fix" notes belong in the weekly report, not here — they were
removed on 30/11/2026.

## Done — week of 30/11/2026

- [25/11/2026] index: meta description ran to 196 characters and was truncated mid-sentence in results. DONE 30/11 — trimmed to 159 characters, a complete sentence. `og:description` and `twitter:description` left long, as intended.
- [18/11/2026] index: the `WebSite` node carried no `potentialAction` `SearchAction`, so the site was not eligible for a sitelinks search box. DONE 30/11 — added, pointing at `search.html?q={search_term_string}`; search.html already reads `?q=`.
- [17/11/2026] index: the JSON-LD `Person` node was named "Asset Rama", identical to the `Organization` node, so the home page declared two entities under one name. DONE 30/11 — `Person` is now "Rama", matching the byline on about.html.
- [01/12/2026] video v2.5: the first figure in each point card is now drawn at 34 px against the 29 px body on the same baseline (falling back to 29 px when the line would not fit), and negative figures in the points and the chart's `display` use the true minus U+2212 — the hero figure now carries weight, not only tone colour, and a minus can no longer read as a stray hyphen on a dark plate.
- Content, not from the log: two new lessons built to the existing article template and wired into lessons.html (42 cards), search.html (54 cards) and sitemap.xml (56 URLs) — `what-is-a-recurring-deposit` (Basics) and `what-is-a-gold-etf` (Gold & Silver). Inbound links added from `what-is-fd.html` and `how-to-buy-gold.html`.

## Open — build-step items (these gate everything below)

- [30/10] articles: every lesson inlines its own identical ~31 KB `<style>` and ~8 KB JS block — roughly 1.4 MB of duplicated payload across the library, and any design fix means 42 edits. Extract one `article.css` + `article.js`. No visual change. Still the biggest single win in the repo.
- [28/10] calculators: `calc.js` extraction (~6.5 KB of identical chart/formatter JS on each of the 9 calculators) is the gate for a shared nav partial, a visible "Assumptions" line under each result, a "last reviewed" date, and a reverse mode on the CAGR page.
- [14/10] lessons/search: card lists are still hand-maintained. Counts and the ItemList are asserted by `scripts/site_qc.py`, so drift fails the run instead of shipping — but generating the cards from the article files at build time is still the end state.
- [17/11/2026] sitemap: `lastmod` values are hand-typed and keep drifting (news.html has gone stale three times). Generate `lastmod` from each file's last git commit date at build time.

## Open — content and SEO

- [27/10] articles: no lesson shows a "last reviewed" date, so neither a reader nor the weekly task can tell whether the tax and rate figures were checked against the current year. Add one visible `Reviewed: <Month YYYY>` line under the byline, plus a rotation check flagging anything older than two quarters. Now 42 files, so do it with the CSS extraction.
- [16/11/2026] lessons: the ItemList JSON-LD carries no `dateModified` and no lesson shows a review date, so the library hub gives crawlers no freshness signal.
- [27/10] articles: sibling lessons are linked as `../articles/x.html` from inside `articles/` — correct but redundant. Normalise to `x.html` across the library.
- [15/11] calculators: the SIP and CAGR pages hand-type their no-JS sample figures into the static HTML while the script recomputes them on load, so a defaults change silently desynchronises the pre-JS render. Derive them from the shared defaults object or assert equality in `site_qc.py`.
- [16/11] calculators: the FAQPage block and the visible `<details>` copy are in sync today but nothing asserts it. Extend `site_qc.py` to compare the question strings (the two new lessons already match 5-for-5).
- [15/11/2026] index: FAQPage JSON-LD — still deferred. The home page carries no visible Q&A copy, and Google requires the FAQ text to be visible. Add a short visible FAQ block using the existing `.faq` component first, then the schema in the same commit.
- [10/11] index: the home page's lesson cards carry `data-cat="basics"` and `data-cat="market"`, which are not in the category set that lessons.html and news.html filter on.
- [16/11/2026] index: the three featured lesson cards are fixed evergreen starters, so the home page never surfaces the newest lesson. Add a fourth "latest lesson" card driven from `content_ledger.json`.
- [12/11] lessons: the library is still lopsided — 12 Mutual Funds cards against 5 Gold & Silver and 3 Commodities. Two of the seven filter chips open a thin shelf. Commission commodity and gold lessons before more MF pieces.
- [27/11/2026] lessons: the page is ~159 KB of HTML for 42 cards, painted up front. Past roughly 60 lessons it should split by category or lazy-load.

- [02/12/2026] sitemap: `site_qc.py` checks that every URL in `sitemap.xml` exists as a file, but not the reverse — a new top-level page or lesson can ship without a sitemap entry and nothing fails. Add a files-on-disk → URLs check with an explicit ignore list (`404.html`, `google*.html`).

## Open — news page (hourly cycle, needs the generator not a hand edit)

- [30/11/2026] news: the snapshot note, the hero wrap and the count text are three hand-typed strings that must agree with the table on every run. Generate all three from one source (row dates + card list).
- [30/11/2026] news: the SP Group card cited a domain off the approved outlet list. Worth a build-time guard asserting each card's href domain is on the allowlist — extends the [20/10] outlet-label-vs-domain check.
- [20/10] news: build-time checks that (a) each card's outlet label matches its href domain, (b) no card href contains `live-updates` or `/live/`, (c) every card's SVG gradient id and href is unique.
- [28/11/2026] news: a Brent snapshot row quoted "about 3%" while ET, BusinessLine and Business Standard all said about 5% for the same week. Extend the card-vs-row guard to the narrative text inside each snapshot row.
- [27/11/2026] news: no visible freshness stamp outside the `tbl-note`, so a reader at 9 am cannot tell a 6 am update from yesterday's page. Add an "Updated HH:MM IST" chip in the hero driven by the same value as the note.
- [27/11/2026] news: the day's wrap sits in one ~1,100-character `<h2>` directly above the snapshot table. Split into a two-line standfirst plus three or four short bullets, or move the figures into the table.
- [16/11/2026] news: the intro paragraph under the table has grown into a ~1,500-character running narrative carrying a full week of events. Split into a two-sentence summary plus a "what to watch today" list.
- [15/11/2026] news: the snapshot narrative is marked up as a single `<h2>` holding ~200 words, so the page ships a heading longer than any search snippet. Split into `<h2>` + `<p>`.
- [02/11] news: the CollectionPage JSON-LD carries no `dateModified`, so nothing tells a crawler the page was rewritten in the last hour.
- [03/12/2026] news: the Fed rate-poll card linked to investing.com, off the approved outlet list. DONE 05/12 — the card was retired in the 4 Dec refresh; the build-time domain allowlist check from [30/11] is still open.
- [19/10] news: a per-category floor and a soft per-category cap (~4). The Mutual Funds chip has repeatedly dropped to one card.
- [18/10] news: the 20-card cap forces same-day retirement on most runs; raise to ~24 or set per-category caps.
- [12/10] news: drive the snapshot heading and its "as of" note from one variable; add a per-row `live`/`close` status tag so an intraday print cannot be read as a close.
- [16/10] news: label non-trading days explicitly ("previous session — market holiday"), show the weekly move on those days, and record each source article's publish date on its card so the 72-hour cleanup keys off it.
- [27/10] news: derive the visible "N stories" count from the rendered card count and assert `count == cards` before commit.
- [03/11] news: add a build-time check that no card's headline figure contradicts the snapshot row for the same instrument.
- [28/09] news cron: pre-commit guard on payload size (~100 KB) and presence of "Market snapshot".
- [30/11/2026] articles: state the audit order explicitly in a repo note (alphabetical, first 8 vs remaining) so the hourly "area 4 / area 5" split is reproducible and not re-derived each run.
- [30/11/2026] articles: add a pre-commit check that every article's internal href resolves to a real file; the area-5 slice of 34 articles is clean today but nothing enforces it.
- [30/11/2026] calculators: the ₹ formatting and input-clamping code is copy-pasted across sip, cagr, swp, lumpsum, emi, fd and ppf pages. Move it into one shared JS file so a rounding or validation fix lands in one place instead of seven.
- [30/11/2026] calculators: sip-calculator.html and cagr-calculator.html each ship an inline FAQPage JSON-LD block alongside a visible FAQ. Add a build check that the two stay in sync, so an edited on-page answer cannot leave stale structured data behind.
- [30/11/2026] seo: 29 of 56 sitemap entries still carry lastmod 2026-09-28 and search.html shows 2026-11-09 even though both have been edited since; generate lastmod from each file's last git commit date at build time instead of maintaining it by hand.
- [01/12/2026] index: the home-page calculator runs the shared calculator script but ships no `#calcChart`, `#yearBody` or step-up controls, so the chart draw and the year-wise table are dead code paths on the front page — the visitor sees numbers and a bar but no growth curve. Either add a compact chart to the hero calculator or split the shared script so index carries only what it renders.
- [01/12/2026] news: the gold and silver snapshot rows still quote IBJA's morning (AM) benchmark even on runs that publish after 11 pm, when the PM benchmark is out. Switch the rows to the PM benchmark once it is published, and state AM or PM explicitly in the row.
- [02/12/2026] news: the 72-hour cleanup plus the 20-card cap pushed "Stocks & Results" down to a single card; reserve two result slots per cycle and pull verified earnings or auto-sales stories first so every filter chip stays populated.
- [02/12/2026] articles: three of the first eight lessons carry meta descriptions longer than 160 characters (fd-vs-debt-funds 172, emergency-fund 163, capital-gains-tax 160) and will truncate mid-sentence in results; trim each to a complete sentence under 160. DONE 05/12 — fd-vs-debt-funds trimmed to 143, emergency-fund to 134; capital-gains-tax was already exactly 160.
- [02/12/2026] v2 slide: the first figure of every point card now draws in SemiBold at 34 px (body stays Medium 29 px), so the hero number carries type weight and not just the tone colour — 2026 finance-card practice is "the number in the bold face, the change in the accent", and the beat card's figure was already Bold a full weight step above the point heroes; Poppins digits are the same advance width in Medium and SemiBold (+0.0% on 537.94, +0.6% on 25,893.25), so no line can reflow and the existing fit test still guards every row.
- [02/12/2026] lessons: the lesson total lives in three places — the "42 lessons" count text, the ItemList `numberOfItems`, and the actual card count — and nothing checks they agree; derive the count text from the rendered cards and assert all three match before commit, the same guard the news page needs for "N stories".
- [03/12/2026] index: the nine calculator tiles are bare links with no line saying what each one computes, and nothing checks that a tile label still matches the page it opens; add a build-time assertion that each tile resolves to a calculator page whose H1 carries the tile name, and consider a one-line "what it works out" under each tile.
- [03/12/2026] v2 chart panel: bar value labels now Bold 22 px (row label 20 px), vertically centred on their bar, clamped to a 26 px inset and capped by row height — the chart's own numbers were the smallest type on the card and long displays could crowd the glass edge.
- [03/12/2026] news: the snapshot table carries no single "as of" line — the date sits inside each row's change cell, so a reader must scan seven cells to know how fresh the page is; add one dated line above the table, generated from the same run timestamp as the row labels.
- [03/12/2026] news: Moneycontrol published two different Nifty closes on 3 Dec (25,648.50 −21.50 in its Taking Stock piece, 25,613.65 −56.35 in a live-blog entry). Add a cross-source check that requires the same index level from two authorised outlets before a row is written, and log the rejected figure when they disagree.
- [03/12/2026] search: search.html's "54 pages" count is hand-written and its card list is maintained separately from sitemap.xml (56 URLs, all resolving today); derive both the count and the card set from sitemap.xml at build time and assert count == cards, so a newly added page cannot be indexed but unsearchable.
- [03/12/2026] news: an hourly page can carry a stale row when a figure was taken from a mid-session print (Brent showed a 2:34 pm IST quote at 20:00 IST today); before commit, re-quote any snapshot row whose timestamp is more than three hours old, or tag it explicitly "intraday HH:MM IST" so it is not read as a close.
- [04/12/2026] news: the 200-word market summary that opens the page is wrapped in an `<h2>` (the snapshot section has no real heading), so screen readers and search engines read a paragraph as a heading; move the summary to a `<p class="lede">` and give the section a short `<h2>` such as "Today at a glance".
- [04/12/2026] v2 hook card: the accent marker now underlines the accent phrase's own line (shared hook_plan/hook_marker helpers, composited under the words so a descender crosses it) instead of a fixed 300 px rule under the last line — on a 3-line hook the card was marking two different things at once, the tone-coloured phrase at the top and a nameless rule at the bottom, and the hook is the frame 0 thumbnail; geometry, wrap and line-height are unchanged, a hook with no accent match keeps the old rule, and kinetic_hook.py uses the same helpers so the settle still ends on the still (verified pixel-identical below the header on 4 hook shapes; 8 s film slice 8.00 s, 1080x1350, peak -1.2 dB no clip, 9:16 slice 4.00 s 1080x1920).
- [04/12/2026] news: the gold and silver snapshot rows now quote different bases (retail 24K for gold, MCX March futures for silver) because retail and futures quotes disagreed across authorised outlets intraday; give each bullion row an explicit basis label so a reader cannot compare two different prices as one series.
- [04/12/2026] calculators: sip-calculator.html and cagr-calculator.html both ship WebApplication JSON-LD with a hand-written `dateModified` of 2026-11-09 while both files have been edited since; generate it from each file's last git commit date at build time and assert it, so structured data cannot drift from the page.
- [04/12/2026] calculators: the area-2 audit (tag balance, internal links, inline JS syntax, JSON-LD validity) is clean on both pages, but nothing in the repo enforces it; add a pre-commit script that runs node --check on every calculator's inline script and asserts each internal href resolves, so the guarantee does not depend on a manual hourly pass.

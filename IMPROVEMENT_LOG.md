# Asset Rama — Site Improvement Log
Backlog written by the hourly news task and the weekly review. Format:
`- [DD/MM/YYYY] area: suggestion`. The weekly review implements the best 1–3,
marks them DONE, and prunes this file below 100 lines. Pure "audit passed,
nothing to fix" notes belong in the weekly report, not here — they were removed
on 30/11/2026 and pruned again on 07/12, 14/12 and 21/12/2026.

## Done — week of 28/12/2026 (weekly review)
- [27/12/2026] lessons.html: a chip click now writes the URL hash with history.replaceState, so a filtered view such as lessons.html#commodity can be bookmarked and shared. DONE
- [27/12/2026] search.html: Market News has its own "Market News" chip and colour; the news.html card moved from the Tools chip to it. DONE
- [16/11/2026] lessons: the ItemList JSON-LD now carries "dateModified": "2026-12-28". DONE
- [15/12/2026] search: site_qc.py now asserts every sitemap URL except search.html has exactly one search card pointing at it. DONE
- [22/12/2026] articles: site_qc.py now asserts every file in articles/ has exactly one card on lessons.html and exactly one on search.html. DONE
- Also fixed this week: what-is-inflation.html and what-is-an-etf.html shipped without the <article class="prose"> wrapper, so their prose rendered unstyled. Wrapper restored. DONE
- v2 renderer notes (shipped, LinkedIn pipeline) were pruned from this log — they live in scripts/v2/README.md.

## Open — build-step items (these gate everything below)
- [19/12/2026] news: the intro summary sentence and the `tbl-note` are hand-typed copies of the snapshot table, so one bad quote lands in three places at once. Generate both from the same row data as the table and assert each row's level and change appear verbatim in the source it cites.
- [03/12/2026] search: the "N pages" count and the card grid are hand-maintained (63 cards as of 28/12) and separate from sitemap.xml. Derive both from the sitemap at build time and assert count == cards.
- [05/12/2026] lessons: the "N lessons" count text, the cards and the ItemList JSON-LD are hand-maintained in three places. Derive the count from the card count and assert it matches the ItemList length.
- [15/11] calculators: the SIP and CAGR pages hand-type their no-JS sample figures while the script recomputes them on load. Derive them from the shared defaults object or assert equality in `site_qc.py`.
- [16/11] calculators: the FAQPage block and the visible `<details>` copy are in sync but nothing asserts it. Extend `site_qc.py` to compare question strings.
- [30/11/2026] calculators: the ₹ formatting and input-clamping code is copy-pasted across every calculator. Extract one shared helper.
- [30/11/2026] articles: add a pre-commit check that every article's internal href resolves to a real file (site_qc already does this — wire it to a pre-commit hook).
- [09/12/2026] scripts: add a check that every `$('id')` in a page's inline script matches an element in that page.
- [22/12/2026] index: that check must whitelist null-guarded lookups first — the home page's inline calculator script still references six ids that live only on the calculator pages (`calcChart`, `pbar`, `step`, `stepField`, `stepOut`, `yearBody`) and every one is wrapped in an `if`, so a naive id-vs-DOM check would fail on every audit.

## Open — content and SEO
- [22/12/2026] search: the page is ~210 KB of HTML with all 63 cards painted up front — the same up-front-paint problem already logged for lessons.html, but larger because each card carries inline SVG. Past ~80 cards it should split by category or lazy-load.
- [27/10] articles: sibling lessons are linked as `../articles/x.html` from inside `articles/` — correct but redundant. Normalise to `x.html` across the library.
- [15/11/2026] index: FAQPage JSON-LD is still deferred. Add a short visible `.faq` block first, then the schema in the same commit.
- [30/12/2026] index: the home page JSON-LD `@graph` holds WebSite, Organization and Person but no WebPage node, so the page itself has no structured-data entry with its own dateModified and isPartOf link. Add a WebPage node pointing at #site.
- [10/11] index: the home-page lesson cards carry `data-cat="basics"` and `data-cat="market"`, which are not in the category set lessons.html and news.html filter on.
- [16/11/2026] index: the three featured lesson cards are fixed evergreen starters, so the home page never surfaces the newest lesson. Add a fourth "latest lesson" card driven from `content_ledger.json`.
- [12/11] lessons: the library is lopsided — 14 Mutual Funds cards against 5 Gold & Silver and 3 Commodities, so two filter chips open a thin shelf. Commission commodity and gold lessons before more MF pieces.
- [27/11/2026] lessons: the page is ~180 KB of HTML for 49 cards, painted up front. Past roughly 60 lessons it should split by category or lazy-load.
- [19/12/2026] calculators: the nine older calculators still print a headline number with no worked example and no dated assumptions line. The new income tax page ships both — backfill the other nine and assert an 'as of' line in `site_qc.py`.
- [14/12/2026] articles: each lesson's two-card "More lessons" block is hand-written inside the file, so adding a lesson means copying card markup and rewriting SVG gradient ids by hand. Drive it from a two-slug list per article.
- [19/12/2026] articles: keep one dated SBI-card fragment that every lesson and the FD calculator read from, and fail the build when any bank-card rate is older than 30 days.
- [20/12/2026] articles: capital-gains-tax-mutual-funds and fd-vs-debt-funds state the debt-fund slab rule three times each (body, FAQ, JSON-LD answer) in slightly different wording. Keep one canonical sentence.
- [20/12/2026] articles: eight lessons quote a live number a reader will act on (PPF 7.1%, SSY 8.2%, the SBI card, EPF 8.25%, worked examples) with no "as of" line beside it. Ship one dated fragment per rate and print the date beside it.
- [30/11/2026] articles: state the audit order explicitly in a repo note — the hourly "area 4 / area 5" split was read two different ways on 17/12 and 19/12.

- [22/12/2026] scripts: `build_dates.py`'s fallback date was a hardcoded `TODAY = '2026-12-21'`, so any page missing from `lastmod.json` was stamped with a stale date — now derived from the real date. The news cron still never runs the script, so `news.html`'s `lastmod` sat a day behind every hourly run; wire `build_dates.py` into the news commit so the sitemap date follows the page.
- [22/12/2026] 404.html (area 6 audit): confirmed clean — `noindex` present, no canonical needed, no broken links. The 21/12 entry asking `site_qc.py` to record that exception is still open, so this cycle re-confirmed it by hand instead of asserting it.
- [26/12/2026] search.html (area 6 audit): 63 cards match the "63 pages" count text, every card link resolves and all 49 articles are indexed. The commodity chip now holds 4 of 63 cards after the 28/12 commodity lessons (crude-oil-and-the-rupee, gold-vs-silver) and their search cards were added; gold 4, tools 13, mf 12, basics 11, market 10, tax 9. Still the thinnest chip — keep adding commodity lessons with their search cards in the same edit.
## Open — news page (hourly cycle, needs the generator not a hand edit)
- [20/10] news: build-time checks that each card's outlet label matches its href domain and that no card href 404s.
- [28/11/2026] news: snapshot rows have quoted a rounded "about 3%" against sources printing an exact move. Assert each row against its citation.
- [27/11/2026] news: no visible freshness stamp outside the `tbl-note`, so a reader at 9 am cannot tell a 6 am figure from a 6 pm one.
- [16/10] news: label non-trading days explicitly ("previous session — market holiday") and show the weekly move.
- [27/10] news: derive the visible "N stories" count from the rendered card count and assert count == cards.
- [03/11] news: add a build-time check that no card's headline figure contradicts the snapshot row for the same thing.
- [28/09] news cron: pre-commit guard on payload size (~100 KB) and presence of "Market snapshot".
- [06/12/2026] news: two commodity cards carried the same bullion move with different numbers.
- [11/12/2026] news: the CollectionPage JSON-LD carries no dateModified/datePublished on the one page that changes every hour. Stamp it each run.
- [13/12/2026] news: give every card a machine-readable `data-date` attribute and sweep the 72-hour window from it.
- [13/12/2026] news: the category label inside each card's meta line has drifted into nine spellings for seven categories.
- [18/12/2026] news: the snapshot table has no single "as of" line, so each row carries its own intraday timestamp and the page sits on mixed-time figures for hours.
- [19/12/2026] news: hand-copied SVG art captions keep drifting — two more cards shipped a neighbour's caption. Generate the caption from the card's own title and figures.
- [19/12/2026] news: the USD/INR row shipped a level that disagreed with both sources it cites. Assert row == citation before commit.
- [20/12/2026] news: the 20-card cap now forces deletions of cards still inside 72 hours, and category balance has drifted (markets 5, results 1, global 2).
- [20/12/2026] news: the MCX gold close is three different numbers across authorised sources for the same session. Pick one citation and name it.
- [21/12/2026] news: India's November trade gap exists as three published numbers (goods+services $33.54 bn, merchandise $49.63 bn). Name which measure any card uses.
- [21/12/2026] news: the results chip has no Indian story until the Q3 FY27 season opens on 13 January. Generate a results-calendar card from exchange board-meeting intimations.
- [20/12/2026] news: add a `site_qc.py` assertion that no snapshot row repeats an 8-word span (a duplicated fragment shipped on 20/12).
- [21/12/2026] news: the whole market wrap (300+ words) lives inside one `<h2>`, so the page has no real heading outline above the table; move it to a `<p>`/lede and keep the h2 short.
- [21/12/2026] news: intraday cards link to publisher live blogs, whose URL later recycles to a different session, so "Read the source" stops matching the card within a day. Prefer settled article URLs, or re-point the card once the session closes.

- [22/12/2026] news: a card's meta date is the date the card was written, not the date of the event it describes, so a 21 December session can be labelled 22 Dec 2026 and the 72-hour sweep cannot tell freshness from labelling. Store the event date separately and sweep on it.
- [21/12/2026] news: the Nifty snapshot row shipped an intraday low of 25,540.90 against 25,532.85 in NSE's own `ind_close_all_<ddmmyyyy>.csv`. Pull the index levels straight from that NSE file and assert each row equals it.
- [21/12/2026] 404.html is the only page in the tree with no `rel="canonical"` — correct for a 404, but nothing records that exception, so the area 6 rotation flags it as a defect every cycle. Teach `site_qc.py` to skip 404.html and assert the rest still carry one.
- [28/12/2026] articles: the area 4 / area 5 rotation split is still not written down anywhere in the repo. This run took area 4 = the first 8 files alphabetically in articles/ (capital-gains-tax-mutual-funds.html to how-to-buy-gold.html) and area 5 = the other 41. Put that definition in the repo README so every cycle audits the same 8 and the full library is covered three times a day.
- [28/12/2026] news: IBJA publishes its AM benchmark around noon and nothing on holidays, so at 12:05 pm the gold and silver snapshot rows had to keep 24 December's benchmark and explain the gap inside the row text. Give each snapshot row an explicit "as of" date field so a reader can see at a glance that the level is from an earlier session.
- [29/12/2026] news: site_qc.py never reads news.html — add checks that the "N stories" count text equals the card count, that each card's outlet label matches its href domain, and that every card date is inside the 72-hour window.
- [29/12/2026] video: the v2 50 s slide hold is a frozen frame - v80's read-along spotlight (12/12/2026) only ever reached the v9 fallback. Added read_along_v2.py (band boxes from the renderer, measured 3.5:1 dim, cycles) + build_film_v2.py --spotlight (off by default). Sample delivered for Ram's approval.
- [29/12/2026] articles: the area 4 / area 5 rotation runs scripts/audit_articles.py over all 49 files at once, so the "area 5 = the other 41" half of the cycle re-checks the same files area 4 just cleared. Give the script an --area N argument (8 first alphabetically / rest) so each cycle audits and reports only its own slice.
- [30/12/2026] video: the v2 hook card matched its accent word by exact token, so a number-led hook written "0.80x: biggest IPO still unfilled" with accent "0.80x" drew ALL WHITE on frame 0 - the cover - and the marker fell back to a nameless 300 px rule (shipped 29/12 money story). The match now strips .,:;?! the way the slide headline's does (v2.29, hook_plan only; hook with an already-matching accent, and the slide/beat/send cards, are md5-identical).
- [30/12/2026] lessons: the ItemList `dateModified` in lessons.html is a hand-set literal (2026-12-28) with no link to the newest article's datePublished, so it goes stale the moment a lesson is added. Generate it from the newest datePublished in articles/ at build time.
- [30/12/2026] lessons: lesson cards show only a read time ("6 min read") and no published date, so a reader cannot see which of the 49 lessons are new. Add a published date to the card meta (needs a design decision, so logged rather than done).
- [30/12/2026] news: the filter script guards `$('empty')`, but news.html has no element with id="empty", so a chip that matches no card (e.g. a category whose last story just aged past 72 hours) leaves a blank grid with no message. Add an empty-state element with copy.
- [30/12/2026] news (area 6 run): the snapshot's "as of" sentence hardcodes both a clock time and a session state ("the US session has not opened yet"), so it went stale inside the hour — the US session opened at 8:00 pm IST while the page still said it had not. Generate that sentence from the commit timestamp instead of typing it.
- [30/12/2026] news: the Brent row's trailing note ("down 1.1% at $88.35 in early Asian trade") is a morning intraday figure that reads as current by evening (Brent was about $85.50 by 8 pm IST). Give each snapshot row one explicit as-of time, or drop the intraday note once the session settles.
- [31/12/2026] video: the beat card - the one frame whose whole job is a single number - arrived at 52.5 s in silence, since only the hook had sound. scripts/hook_sfx.py now lays a low impact (no riser) at the beat cut by default (--beat-at 52.5, 0 disables): cue peak -17 dBFS, ~3 dB under the hook cue, the 52.5 s window moves < 0.1 dB, beds shorter than 52.7 s skip it, and --beat-at 0 is md5-identical to the old file (v2.30).
- [31/12/2026] news: at the 4 pm IST run neither IBJA's PM benchmark, the rupee's official close nor the US close exists yet, so the snapshot shipped the 31 Dec AM gold/silver rate, the 11:30 am rupee level and the 30 Dec Nasdaq close in one table. Add a post-close refresh (after ~6 pm IST) or make every row show only the last completed session and label the gap.
- [31/12/2026] search: the "All lessons" card carried a hand-typed "47 lessons" while lessons.html has 49 lesson cards (corrected to 49 today). The grid also holds 50 lesson-category cards because index.html is tagged data-cat="basics" — drop the home-page card from the lesson set and derive the count text from the grid or from lessons.html.
- [31/12/2026] news: the IndiGo Navi Mumbai international-flights card (30 Dec) links to Business Standard's "stocks to watch" roundup, not a standalone story — the story is inside the roundup so the link is valid, but it is not a dedicated article. The companion SBI ₹10,000 crore bond card was removed from news.html on 1 Jan 2027 (same roundup link) — resolved.
- [01/01/2027] news: the 20-card cap makes the hourly run drop the oldest cards even when none has aged past 72 hours (two 30 Dec cards dropped today to make room for two new ones), so those stories vanish from the site. Add an archive page, or an "older stories" link, so trimmed cards stay reachable.
- [01/01/2027] video: the hook card's accent figure was the last flat accent fill in the v2 template - the beat figure (v2.3) and the point-card hero (v2.9) are lit (tone ramp + quiet halo), so the same number looked lit on the slide and on the beat and flat on the cover, the one frame that is also the thumbnail. render_slide_v2.lit_words/draw_hook_words now draw the accent phrase lit (one halo per phrase, ramp per line, 45 % stop, 0.26 halo, ramp-end contrast 5.1:1 bearish / 8.9:1 caution / 9.1:1 bullish) and scripts/kinetic_hook.py calls the same helper so the kinetic settle is pixel-identical to the still (0 px differ); slide/beat/send md5-unchanged, no-accent-match hook md5-unchanged, full film 60.5 s, -14.1 LUFS, peak -2.8 dB, 9:16 slice builds (v2.31).
- [01/01/2027] articles: the area 4 split was set alphabetically (28/12 entry) but this area 5 run took "remaining" as lessons.html order positions 9-49, and the two orderings disagree (gold-vs-silver.html, the newest lesson, is 49th in lessons.html but mid-alphabetically), so some files get audited twice and others never. Freeze one canonical split (alphabetical) in the README and in the audit script.

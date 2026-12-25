# Asset Rama — Site Improvement Log
Backlog written by the hourly news task and the weekly review. Format:
`- [DD/MM/YYYY] area: suggestion`. The weekly review implements the best 1–3,
marks them DONE, and prunes this file below 100 lines. Pure "audit passed,
nothing to fix" notes belong in the weekly report, not here — they were removed
on 30/11/2026 and pruned again on 07/12, 14/12 and 21/12/2026.

## Done — implemented and closed
- [17/11/2026] sitemap: `lastmod` values were hand-typed and kept drifting. DONE 21/12 — `scripts/build_dates.py` reads one date per page from `scripts/lastmod.json` (refreshed from git), rewrites every `lastmod`, and appends any page missing from the sitemap.
- [18/12/2026] articles: `dateModified` always equalled `datePublished` and no article showed a review date. DONE 21/12 — same script stamps `dateModified` from the page's last-change date and prints "Updated D Mon YYYY" under the byline when it is later than the publish date (46 articles stamped; 2 new pages carry publish = modified = 21/12).
- [27/10] articles: no lesson showed a "last reviewed" date. DONE 21/12 — closed by the same visible "Updated" line.
- [04/12/2026] calculators: WebApplication `dateModified` was hand-written and drifted. DONE 21/12 — refreshed by `scripts/build_dates.py` on the three pages that carry the key.
- [14/12/2026] calculators: there was no income tax calculator. DONE 21/12 — `income-tax-calculator.html` built on the emi-calculator shell: FY 2026-27 new vs old regime, section 156 rebate, marginal relief, surcharge, 4% cess, slab tables, a worked example and a dated assumptions line. Linked from old-vs-new-tax-regime.html, lessons.html, search.html, the sitemap and the footer Explore list on 58 pages; the home page has no calculator tile grid (only the SIP panel), so no tile was added.
- [23/12/2026] index.html: the inline SIP calculator's three result figures (#rInv, #rGain, #rTot) updated with no `aria-live`, so a screen-reader user got no announcement when a slider moved. DONE 25/12 — `aria-live="polite"` now sits on the `.results` block that wraps all three (verified in the 25/12 area 0 audit).
- [18/12] repo: `scripts/site_qc.py`'s CARD regex required `class="card "` with a trailing space, so after that space was removed on 18/12 the lessons.html card, count and ItemList checks matched zero cards and passed silently. DONE 21/12 — regex now accepts both forms (47 cards verified).

## Open — build-step items (these gate everything below)
- [19/12/2026] news: the intro summary sentence and the `tbl-note` are hand-typed copies of the snapshot table, so one bad quote lands in three places at once. Generate both from the same row data as the table and assert each row's level and change appear verbatim in the source it cites.
- [03/12/2026] search: the "N pages" count and the card grid are hand-maintained (61 cards as of 21/12) and separate from sitemap.xml. Derive both from the sitemap at build time and assert count == cards.
- [05/12/2026] lessons: the "N lessons" count text, the cards and the ItemList JSON-LD are hand-maintained in three places. Derive the count from the card count and assert it matches the ItemList length.
- [15/11] calculators: the SIP and CAGR pages hand-type their no-JS sample figures while the script recomputes them on load. Derive them from the shared defaults object or assert equality in `site_qc.py`.
- [16/11] calculators: the FAQPage block and the visible `<details>` copy are in sync but nothing asserts it. Extend `site_qc.py` to compare question strings.
- [30/11/2026] calculators: the ₹ formatting and input-clamping code is copy-pasted across every calculator. Extract one shared helper.
- [30/11/2026] articles: add a pre-commit check that every article's internal href resolves to a real file (site_qc already does this — wire it to a pre-commit hook).
- [09/12/2026] scripts: add a check that every `$('id')` in a page's inline script matches an element in that page.
- [22/12/2026] index: that check must whitelist null-guarded lookups first — the home page's inline calculator script still references six ids that live only on the calculator pages (`calcChart`, `pbar`, `step`, `stepField`, `stepOut`, `yearBody`) and every one is wrapped in an `if`, so a naive id-vs-DOM check would fail on every audit.
- [15/12/2026] search: add a `site_qc.py` check that every sitemap URL except search.html has exactly one search card pointing at it.

## Open — content and SEO
- [22/12/2026] search: the page is ~197 KB of HTML with all 61 cards painted up front — the same up-front-paint problem already logged for lessons.html, but larger because each card carries inline SVG. Past ~80 cards it should split by category or lazy-load.
- [16/11/2026] lessons: the ItemList JSON-LD still carries no `dateModified`. Add one from the newest card's date.
- [27/10] articles: sibling lessons are linked as `../articles/x.html` from inside `articles/` — correct but redundant. Normalise to `x.html` across the library.
- [15/11/2026] index: FAQPage JSON-LD is still deferred. Add a short visible `.faq` block first, then the schema in the same commit.
- [10/11] index: the home-page lesson cards carry `data-cat="basics"` and `data-cat="market"`, which are not in the category set lessons.html and news.html filter on.
- [16/11/2026] index: the three featured lesson cards are fixed evergreen starters, so the home page never surfaces the newest lesson. Add a fourth "latest lesson" card driven from `content_ledger.json`.
- [12/11] lessons: the library is lopsided — 14 Mutual Funds cards against 5 Gold & Silver and 3 Commodities, so two filter chips open a thin shelf. Commission commodity and gold lessons before more MF pieces.
- [27/11/2026] lessons: the page is ~170 KB of HTML for 47 cards, painted up front. Past roughly 60 lessons it should split by category or lazy-load.
- [19/12/2026] calculators: the nine older calculators still print a headline number with no worked example and no dated assumptions line. The new income tax page ships both — backfill the other nine and assert an 'as of' line in `site_qc.py`.
- [14/12/2026] articles: each lesson's two-card "More lessons" block is hand-written inside the file, so adding a lesson means copying card markup and rewriting SVG gradient ids by hand. Drive it from a two-slug list per article.
- [19/12/2026] articles: keep one dated SBI-card fragment that every lesson and the FD calculator read from, and fail the build when any bank-card rate is older than 30 days.
- [20/12/2026] articles: capital-gains-tax-mutual-funds and fd-vs-debt-funds state the debt-fund slab rule three times each (body, FAQ, JSON-LD answer) in slightly different wording. Keep one canonical sentence.
- [20/12/2026] articles: eight lessons quote a live number a reader will act on (PPF 7.1%, SSY 8.2%, the SBI card, EPF 8.25%, worked examples) with no "as of" line beside it. Ship one dated fragment per rate and print the date beside it.
- [22/12/2026] articles: nothing asserts that every file in `articles/` has a card on lessons.html and a sitemap entry. The area 4 audit only proves the eight pages it opens are structurally sound; an orphan article would sit unpublished and unflagged.
- [30/11/2026] articles: state the audit order explicitly in a repo note — the hourly "area 4 / area 5" split was read two different ways on 17/12 and 19/12.

- [22/12/2026] scripts: `build_dates.py`'s fallback date was a hardcoded `TODAY = '2026-12-21'`, so any page missing from `lastmod.json` was stamped with a stale date — now derived from the real date. The news cron still never runs the script, so `news.html`'s `lastmod` sat a day behind every hourly run; wire `build_dates.py` into the news commit so the sitemap date follows the page.
- [22/12/2026] 404.html (area 6 audit): confirmed clean — `noindex` present, no canonical needed, no broken links. The 21/12 entry asking `site_qc.py` to record that exception is still open, so this cycle re-confirmed it by hand instead of asserting it.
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

## Open — v2 renderer (LinkedIn pipeline, not part of the website review)
- [02/12]–[21/12] v2.13–v2.21 renderer notes: point-card figures, chart bar direction for negatives, focal-point bars, row-label column measured from its own labels, OUTSIDE-bar value tone, hook underline, Christmas fir and New Year fireworks motifs — all shipped and logged in the renderer commits; keep new motif work documented in `scripts/v2/README.md` rather than here.
- [10/12] pipeline: the kinetic hook is one import away from silently degrading on a fresh sandbox.
- [22/12/2026] v2 renderer: the `up`/`down` icons were a wide open chevron with a thin accent shaft meeting it at the apex, so the only solid stroke split the head and the glyph read as a "V" with a line in it - on the two icons every gain and every fall uses. Both are now one solid white arrow (5 px shaft into a filled 22x13 head); badge, tone ring, hook, beat and send cards unchanged. Why: direction has to read at a glance at 78 px.
- [22/12/2026] lessons.html: the lesson total is maintained by hand in three places (the "47 lessons" count text, the ItemList JSON-LD, and the card blocks) and only stays in sync because each run re-counts it. Add one assertion to `site_qc.py` that all three agree, so drift fails the run instead of shipping.
- [22/12/2026] articles (area 5 audit): the 39 articles past the first eight are structurally clean, but several carry rate and scheme figures dated 2023-2025 (sovereign-gold-bonds, sukanya-samriddhi 8.2%, what-is-a-gold-etf, what-is-recurring-deposit). Add a quarterly rate-refresh pass with a source stamp per figure so a stale number cannot sit in an evergreen explainer for a year.
- [22/12/2026] calculators (area 2 audit): sip-calculator.html and cagr-calculator.html build the headline result and the whole year-by-year table only in JavaScript and ship no `<noscript>` fallback, so crawlers and no-JS readers get an empty table under a populated heading. Print a static first-year line in the markup and let the script replace it.
- [22/12/2026] calculators (area 2 audit): each page's default scenario (SIP ₹5,000 / 10% step-up / 12% / 20 yrs; CAGR ₹1,00,000 to ₹1,80,000 / 12% / 5 yrs) is hand-typed five times in the same file - input `value` attributes, the no-JS sample copy and the JSON-LD description. Move them into one defaults object and assert every mention agrees in `site_qc.py`.
- [23/12/2026] news: the snapshot table carries one "as of" line for all seven rows, but Brent and gold move sharply inside a session ($90.26 in the morning, $93.30 by 8.14 pm IST on 22 December), so an hourly run can publish an afternoon print as the close. Give each row its own timestamp and re-verify commodity rows after 8 pm IST.
- [23/12/2026] v2 renderer: the three point cards were the last block still wrapped greedily, so a two-line point ended on a one-word stub ("Gold Rs 1,23,698 per 10 g, down Rs 889 on the / day.", "Silver ... record / close.", "Bullion ... in the last four / weeks."); they now re-break through wrap_balanced(), only when nothing is being cut and only at a legal currency/figure/unit boundary. Why: same defect v2.10 fixed on the captions and v2.15 on the headline, on the largest text the viewer reads for 50 s.
- [23/12/2026] lessons.html (area 1 audit): all checks pass, but the commodity filter holds only 2 of 47 lessons (gold 4, basics 10, mf 12, tax 9, market 10), so one of seven chips opens a near-empty page. The weekly task should add 3-4 commodity lessons (crude and the rupee, gold vs silver, commodity ETFs) to balance the library.
- [23/12/2026] sitemap.xml (area 6 audit): all 62 listed URLs resolve to real files and robots.txt carries the Sitemap line, but 61 of 62 <lastmod> values still read 2026-12-21 and one 2026-12-22, so the file never reflects the hourly news edits. Generate lastmod from each file's last git commit date in the build step.
- [24/12/2026] index.html (area 0 audit): tags balance, all 47 internal links resolve, JSON-LD parses and every meta tag is present, but the homepage SIP calculator builds its chart, the rInv/rGain/rTot results and the whole year-by-year table only in JavaScript and ships no `<noscript>` (same gap already logged for sip-calculator.html and cagr-calculator.html). Print a static first-year line in the markup and let the script replace it.
- [24/12/2026] news: the hand-typed "as of" line said "Indian markets are shut on Friday 25 December for Christmas, so the next session is Monday 28 December" - wrong for a Thursday-morning update, since Thursday 24 December is a normal trading day. Derive the next-session sentence from the NSE holiday list (or assert it against the current IST date) so the note cannot name the wrong day.
- [24/12/2026] v2 renderer: a hyphen between two figures took the real minus sign, so a range printed as a subtraction - "25,100-25,000" and the Fed's "4.00-4.25%" read as signed numbers. numdash() now gives a hyphen with a digit on both sides an en dash (U+2013) and keeps U+2212 for a leading sign (negative figures, the beat card's sign, negative chart values). Why: a range is not a minus, and the wider minus made two numbers look like one figure; widths only, verified by render diff.

- [24/12/2026] pre-market slide: the Asia cues were mixing the 9:00 JST opening prints with the 7:30 am IST GIFT Nifty quote, so the Nikkei line said 60,687 (+0.82%) while the index was already 60,584 (+0.6%) by the time the film went out. All three overnight cues now come from one 7:30 am IST snapshot (Nikkei, Hang Seng, GIFT Nifty), so the slide cannot contradict itself.
- [25/12/2026] v2 renderer: a chart value that landed on its own bar was unreadable - on a 4-bar two-way panel the key bar fills its whole half of the track, so the outside-the-tip slot clamped to the label column edge and the value drew 4 px INSIDE its own bar in the bar's own colour ("-1.9%" red on red). It now takes the normal inside-the-bar treatment (14 px inset, on-bar ink) when the row is tall enough, and a 5-6 bar row keeps its position and only swaps ink. Why: the value on the key bar is the one figure the panel exists to show. Every other panel renders byte-identical; 60.5 s film rebuilt, mean -14.6 dB, max -2.0 dB.
- [25/12/2026] articles: the rate lessons (PPF 7.1%, Sukanya Samriddhi 8.2%, FD and RD pages) quote interest rates with no dated "as of" line, so the quarterly small-savings review cannot be checked against the page - show the rate quarter next to each figure (area 5 audit, 25/12).

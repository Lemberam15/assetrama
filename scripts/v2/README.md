# Asset Rama renderer v2 (approved by Ram, 24/11/2026)

Two files do everything:

| File | What it does |
|---|---|
| `render_slide_v2.py` | 1080x1350 slide + hook / beat / send cards, glass template, tone colours, content-aware icons |
| `build_film_v2.py` | assembles the MP4 with the live header (3D-style logo + pulsing FOLLOW chip) and the music bed |

Both download their own Poppins fonts and the logo mark on first run, so a fresh
sandbox needs only `pip install pillow imageio-ffmpeg numpy`.

## Usage

```
python scripts/v2/render_slide_v2.py spec.json slide.png --cards
python scripts/v2/build_film_v2.py spec.json post.mp4 --music bed.wav \
    --hook 2.5 --hold 34.5 --beat 4.5 --send 3.5
```

`bed.wav` comes from `scripts/music_lib.py <mood> <seconds> bed.wav`.

## CONTENT RULES - change the content wisely, not just the colours

1. **Tone comes from the meaning, never the series.** bullish = gains, buying,
   rallies; bearish = falls, selling, crashes; caution = warnings, delays,
   volatility, mixed signals; neutral = plain education; festival = greetings.
   The tone drives the tag, highlight, chips, icons, swipe, CTA gradient and the
   plate glow.
2. **Headline <= ~55 characters, one accent phrase.** The renderer auto-fits two
   lines and breaks at the accent phrase, so a long headline shrinks - keep it
   short instead of letting it shrink.
   **No stub line (09/12/2026):** the accent split is kept only when the shorter
   of the two lines is at least 55 % of the longer one. Otherwise the headline
   re-breaks at the SAME font size at the word boundary that makes the two lines
   closest in width - the accent split alone used to put one short word on a
   line of its own ("A / flat close, but the money moved" when the accent is
   word 2, or a one-word tail when the accent closes the sentence), and the
   headline is the largest type on the card. The marker swipe now follows the
   accent run's real x, so an accent phrase that ends up mid-line is underlined
   where it actually sits. A headline whose accent split was already balanced
   renders byte-identical, and no size or line count can change, so nothing
   below the headline moves. Write the headline normally; the break is
   automatic.
3. **Three points, <= ~95 characters each.** That is two lines at 29 px. Longer
   text either wraps to a third line or forces a smaller font. Numbers, dates and
   rupee figures are coloured automatically - never hand-colour them. Only the
   FIRST number in a point takes the tone accent; later numbers in the same point
   render in a neutral grey (26/11/2026), so write each point with the figure you
   want remembered first - a point carrying three bright figures has no hero.
   A point that needs MORE lines than fit (one line with a chart, two without)
   is still cut to fit the layout, but it now prints
   `WARN: point N needs X lines, Y fit - CUT: ...` on stderr (28/11/2026) -
   shorten the point instead of shipping a cut sentence.
   **Hero figure size + weight (01/12/2026, weight 02/12/2026):** the first
   figure of each point is drawn at 34 px against the 29 px body, on the same
   baseline, in **SemiBold** while the body stays Medium, so the hero carries
   weight and not just the tone colour (the beat card's figure is Bold, one
   step above, so the two never compete). The bump is applied only when that
   line still fits the card width - otherwise the point falls back to 29 px, so
   no line can reflow or reach the card edge. **Lit hero (05/12/2026):** the
   hero figure is now drawn through the same tone ramp the beat card's figure
   has carried since v2.3 (accent at the top, 45 % toward the tone's deep shade
   at the baseline) with a quiet accent halo at 0.26 alpha - the beat uses 0.32,
   but at 29-34 px a brighter glow smears the glyph. It is drawn at the same
   (x, baseline) and the same advance width as the flat fill it replaced, so no
   layout can move; measured 5.7-6.7:1 against the card plate (AA is 4.5:1).
   Negative figures in the points and
   in the chart's `display` now use the true minus (U+2212), matching the beat
   card.
   **Small currency, small unit (26/12/2026, v2.25):** the hero figure's own
   currency token (`Rs`, `$`) and its own unit (`crore`, `lakh`, `bps`, ...)
   now step down to 22 px SemiBold in a quiet grey, so the digits are the big
   thing - the same relationship the beat card has drawn since v2.2 (currency
   and unit at 0.4x white beside a huge figure). Before this, "Rs 10,766
   crore" shipped as three equal 29 px words and only the colour separated the
   number. Only the HERO's prefix and suffix are affected: a supporting figure
   keeps its full-size prefix and unit, and a point with no unit word renders
   byte-identical. Smaller type is narrower and the line breaks are already
   fixed at 29 px, so no line can reflow, no line count can change and no card
   can move.
   **Quiet currency, quiet unit on the beat card too (27/12/2026, v2.26):** the
   beat card's own currency word and unit word were the last pure `#FFFFFF`
   text left on it, so on the one card whose whole job is a single number the
   two words that are NOT the number were the brightest things on it - measured
   on the shipped card, "Rs" at 19.6:1 and "crore" at 19.2:1 against the plate,
   while the lit accent digits they belong to measure 5.1-6.5:1 (bearish). Same
   defect v2.17 fixed for the point body copy and v2.25 fixed for the point
   hero's currency and unit. Both words now take the template's quiet grey
   (184, 192, 206) - the exact token v2.25 gives the point hero's prefix and
   suffix - measured 10.2-10.7:1 on the plate, far above AA. Colour only: same
   font, size, x, y and advance width, so nothing on the card can move. A beat
   figure with no currency and no unit (`13,805`) renders byte-identical, and
   the slide, hook and send cards are untouched (md5-identical).
4. **Icons are chosen from the point's own words** (chart, cal-x,
   cal-tick, up, down, rupee, percent, shield, piggy, coins, bank, warn).
   Override with `"icons": ["chart","shield","percent"]` when the words mislead.
   Never let an icon claim something the text does not say. `cal-x` and `cal-tick`
are the real keys (fixed 26/11/2026) - `calendar-cross`/`calendar-tick` silently
draw an EMPTY circle.
   **First signal wins (06/12/2026):** on a score tie the icon whose keyword
   appears EARLIEST in the point wins, a specific glyph beats the generic
   `chart`, and an explicit closure phrase ("holiday", "market closed",
   "closed for", "no trading") takes `cal-x` outright unless the same point
   says "reopen/resume/opens". The bare word "closed" no longer picks
   `cal-x` - every market close ("Sensex closed 429.57 pts higher") used to
   draw a calendar with a cross - and "rupee"/"paise" now pick `rupee`.
   **Solid arrows (22/12/2026):** `up` and `down` are the two glyphs v2 ships
   most - one on every gain, one on every fall - and both drew as a WIDE open
   chevron (32 px of wings over a 24 px head) plus a 4 px shaft in the tone
   accent that met the chevron exactly at its apex, so the only solid stroke in
   the glyph landed where the head joins and split it: at badge size the mark
   read as a "V" with a coloured line stuck in it, on the icons that carry the
   direction of the whole post. Each is now one arrow - a 5 px white shaft
   running into a filled white triangular head (22 x 13 px, the head-to-shaft
   ratio of a stock icon set), all white like the bell and the handset, so the
   accent stays on the badge ring and its wash and nothing is split. Measured
   on a bearish chart slide and a bullish no-chart slide: every changed pixel
   inside the one badge box (x 191-225 / y 662-703, 0.031 % of the frame), and
   the hook, beat and send cards byte-identical. A slide using any other icon
   renders byte-identical.
5. **Question = the caption's question**, 1-5 words, <= ~55 characters, rendered
   on the marker swipe. Answerable in one line, opinion-based.
6. **CTA is content-matched and FOLLOW-framed** (see the slot table in SKILL.md).
7. **Hold time follows the word count.** ~100 words on the slide = 45-50 s hold
   (two full reads plus a look at the figures). An alert with 30 words = 20 s.
   Never shorten the hold below a full read.
8. **Film length: 60 s for the 7:30 term slot** (Ram's rule, 24/11/2026:
   hook 2.5 s + slide 50 s + beat 4 s + send 3.5 s). The Instagram 9:16 reel
   runs the SAME 60 s film - same beats, same animated header - never a shorter
   cut. Event alerts stay at 20-25 s.
9. **Two-line captions never leave an orphan** (08/12/2026). The beat card's
   `label`, the send card's `to` line and the slide's `subheadline` are wrapped
   by `wrap_balanced()`, not the greedy `wrap()`: when a caption needs exactly
   two lines and the second one comes out narrower than 55 % of the first, it
   re-breaks at the word boundary that makes the two lines closest in width.
   The sample that prompted it shipped "points on 07/12/2026, the second
   straight up / day" - one word alone on line 2, on the frame the viewer sits
   on for 4 s. Line COUNT never changes (a one-line or a three-line caption is
   returned untouched), both lines must still fit the same width, and the font,
   size and start y are unchanged, so no block can move. Write the caption
   normally; the break is automatic.
10. **A figure keeps its currency and its unit (12/12/2026).** No line break may
   fall between a currency token and its figure ("Rs / 1,57,647") or between a
   figure and its unit word ("1,57,647 / crore"), because the reader has to stop
   and re-attach them at the moment the card wants the figure noticed - the
   greedy wrap shipped "…and silver at Rs / 1,57,647 a kilogram". Points,
   subheadline, beat label, send line, the hook AND the headline all wrap
   through one shared rule; if honouring it would need an extra line the greedy
   break is returned instead, so the line COUNT never rises and no block can
   move or start being cut differently. Write the figure normally; the glue is
   automatic.
   **The headline is glued too (15/12/2026).** The headline has its own break
   logic (`fit_lines`, the accent split, the stub rebalance) and it was the one
   block the 12/12 rule never reached, so a wrap spec shipped "A flat close,
   but Rs / 2,554 crore came in" - the rupee token closing line 1, its amount
   opening line 2, on the LARGEST type on the card and on the figure the post
   is about (and "FIIs sold Rs 10,230 / crore in one session" stranded the
   unit). All three headline passes now break only on a `_groups()` boundary:
   an accent split that would cut a currency/figure/unit pair is dropped, and
   the stub rebalance only considers legal cuts. A headline whose break was
   already legal keeps its exact break, size and pixels; if no legal two-line
   split fits at any size the old result is kept, so nothing can move on its
   own. Measured on 7 headline shapes: 5 byte-identical, 2 differ only inside
   the headline band (y 196-337), nothing below y 460 moves.
11. **The point's body words are soft white, not pure white (17/12/2026).**
   The three point cards drew their ordinary words at `#FFFFFF` while the hero
   figure - the one number the point exists to make you remember - is the tone
   accent, which is DARKER on the glass plate: measured against it, the body sat
   at 18.4:1 and the hero at 6.1:1 (bearish) to 10.8:1 (bullish), so the
   plainest words in every card out-shouted its own figure. 2026 dark-theme
   practice is the opposite: reserve the brightest treatment for the one number
   you want remembered, and keep body copy off pure white because it glares and
   halates on a dark plate. The body now uses the template's OWN soft white
   `#E6EAF2` (the token the question strip has carried since v2), measured
   15.3:1 on the plate - far above WCAG AA's 4.5:1 at 29 px, and 2.5x the
   hero's floor - so nothing gets harder to read. Colour only: same font, size,
   baseline and advance width, so no line can reflow and no block can move.
   Measured on a bearish chart slide and a bullish no-chart slide: max channel
   delta 25 (= 255 -> 230), every changed pixel inside x 288-987 / y 449-769
   (the point-card text only), 0.84-0.97 % of the frame, and the hook, beat and
   send cards byte-identical. The headline, beat figure, send card and every
   number keep their exact colours.

12. **A point never ends on a stub line (23/12/2026).** The three point cards
   are the largest text block on the slide after the headline and were the one
   block still wrapped GREEDILY: a two-line point broke wherever the last word
   landed, so a single 29 px word sat alone on line 2 - measured on shipped
   shapes, "Gold Rs 1,23,698 per 10 g, down Rs 889 on the / day." (63 px tail
   against a 649 px line), "Silver Rs 1,47,008 a kg, its third straight
   record / close." (84 vs 660) and "Bullion funds took in Rs 2,140 crore in
   the last four / weeks." (98 vs 712) - on cards the viewer reads for 50 s.
   The same defect was fixed for the beat label, the send line and the
   subheadline in v2.10 and for the headline in v2.15; the point cards never
   got it. They now re-break through `wrap_balanced()`: only when the tail is
   narrower than 55 % of the widest line, only at a legal currency/figure/unit
   boundary, and only when both lines still fit - and only when nothing is
   being cut, so a point that overruns its allowed lines keeps the exact greedy
   text and the same CUT warning. Same font, size, start y and line COUNT: only
   the break point moves, so no card can move and no line can start being cut
   differently. Measured on a bullish no-chart slide: every changed pixel inside
   x 288-998 / y 481-834 (the point-card text only), 1.65 % of the frame, hook,
   beat and send cards byte-identical. A chart slide (one-line points) and a
   slide whose point is CUT render byte-identical.

13. **The hook's accent match ignores trailing punctuation (v2.29, 30/12/2026).**
   The slide headline has always matched its `highlight` after stripping
   `.,:;?!` from each word; `hook_plan()` compared the bare token, so on a
   NUMBER-LED hook - the shape the baseline (v63) requires - a spec whose
   accent names the figure ("0.80x") while the line reads "0.80x: biggest IPO
   still unfilled" matched NOTHING: the whole hook card drew plain white with
   no accent phrase, and `hook_marker()` fell back to its nameless 300 px rule
   (the defect v2.8 fixed for the split-accent case) on frame 0, which is the
   cover of both the film and the reel. Shipped evidence: frame 0 of
   `videos/291226-moneystory.mp4` is entirely white. Both sides are now
   normalised, so a spec that wrote the accent WITH the colon matches too.
   Colour only: no word, font, wrap, line or marker geometry moves, a hook
   whose accent already matched renders byte-identical (md5-checked on the
   29/12 wrap hook), and `kinetic_hook.py` imports `hook_plan`, so the kinetic
   settle stays pixel-identical with the still. Slide, beat and send cards are
   byte-identical (md5-checked on three specs).

## Charts

`"chart": {"title": ..., "baseline": <optional>, "bars": [{"label","value","display"}]}`
draws the branded bar panel between the points and the question. Points drop to
ONE line each (~45 chars) when a chart is present, so the fonts never shrink.

- `value` is the raw number used only to size the bar; `display` is what the
  reader sees (put the sign in it: `+436`, `-576`). Negative values render red.
  **Value label (03/12/2026):** the `display` is drawn Bold at 22 px against the
  20 px row label - the same one-step weight hierarchy the point cards use for
  their hero figure - centred on its bar and clamped to a 26 px inset inside the
  glass, so a long display (`-1,29,579`) shrinks instead of touching the edge.
  Size is capped by the row height, so a 6-bar panel can never let one value
  spill into the next row.
  **Value on its bar (11/12/2026):** the panel's own numbers get one more step
  up and stop shrinking out of sight. On a 2-3 bar panel (row >= 34 px) the
  `display` now prints at 24 px instead of being capped at 22; 4-6 bar panels
  keep the old cap and render byte-identical. And when a display is wider than
  the room right of a FULL-length bar (`+1,29,579` on the longest bar), it used
  to shrink all the way to 17 px to stay outside the bar - it is now drawn
  INSIDE its own bar at full size, right-aligned with a 14 px inset, in the
  bar's on-colour (the tone's `on` on the accent, white on the loss red), which
  is the ranked-bar rule "print each value on its bar". Measured 5.78:1
  (bearish) to 9.75:1 (bullish) on the accent and 3.64:1 on the loss red - AA
  for bold 24 px. No bar, label column, row pitch or outside position moves, so
  a panel without a long display keeps every element where it was.
- Add `baseline` when the bars are deltas - index closes measured from a round
  level, flows measured from zero. Without it, three near-identical index
  closes all render as full bars and the chart says nothing.
  **Printed origin (10/12/2026):** a non-zero `baseline` is now written on the
  card as a quiet right-aligned caption on the chart title row (`from 85,000`),
  because with a baseline every bar is sized `|value - baseline|` and the panel
  otherwise shows a stub and two full bars without ever naming the level they
  are measured from. The number uses Indian grouping (`85,00,000`) and the true
  minus; override the wording with `"baseline_label"` (e.g. `"Rs 85 lakh
  crore"`). A baseline of 0 draws nothing (a flow from zero needs no caption),
  and a title too long to share the row skips the caption rather than shrinking
  the title - so any chart without a non-zero baseline renders byte-identical.
- **Two-way panel (14/12/2026):** a bar carrying a minus now POINTS the other
  way. Every bar used to be sized |value - baseline| and grown to the right of
  one origin, so on the FII/DII panel - the chart we ship most often - a
  -10,230 crore outflow drew as a full bar heading the same way as a +14,879
  crore inflow and only the colour and the printed minus told them apart: the
  panel read backwards. When the rows sit on BOTH sides of a zero baseline the
  plot now carries a zero axis at its midpoint, drawn over the bars so it is
  never covered: positives grow right, negatives grow left, both scaled off the
  same |delta| maximum, and each value prints at the TIP of its own bar (inside
  the bar when the bar can hold the type, otherwise just outside that tip -
  right of a positive bar, left of a negative one). On a 4-6 bar panel the rows
  are too short for type inside a bar, so those values stay outside the tip.
  **A value that lands on its own bar (25/12/2026):** on a 4-bar two-way panel
  the key bar fills its whole half of the track, so there is no room outside
  its tip - the outside slot clamped to the label column's right edge and the
  value was drawn 4 px INSIDE the bar in the bar's own colour ("-1.9%" red on
  red, unreadable). A value whose outside slot does not exist now takes the
  normal inside-the-bar treatment (14 px inset, on-bar ink) when the bar can
  hold the type and the row is at least 28 px tall; a 5-6 bar panel (22 px rows,
  12 px bars) keeps its shipped position and only swaps to the on-bar ink when
  the text lands on the bar. Every row with room outside, and every 2-3 bar,
  one-way and baseline panel, renders byte-identical.
  A one-way panel (all positive, or all negative - every index-close chart)
  keeps the shipped geometry and renders byte-identical, and so does a panel
  with a non-zero `baseline`. Nothing to set in a spec: write the signs.
- **Gray-first bars (16/12/2026):** the panel now has a focal point. Every bar
  used to draw at full accent saturation, so a 3-bar chart read as three equally
  heavy bricks and the reader had to compare lengths to find the story - 2026
  data-slide practice is "start in gray, highlight only the key data point", and
  v9's renderer has shipped it since v34. The KEY row (largest |value -
  baseline|) keeps the full tone gradient; every supporting bar is blended 62 %
  toward the panel's own track colour (same hue, stepped back by LIGHTNESS,
  lightened until it still clears WCAG 2.2's 3:1 against the track) so it can
  never fade away. A loss stays red, a gain stays green - only the fill steps
  back, no bar, label, value, row or geometry moves, and a single-bar chart
  (its only bar is the key bar) renders byte-identical. On a panel where the
  largest flow is not the story (FII/DII), mark the story row with `"key": true`
  on that bar.
- **Measured label column (18/12/2026):** the row labels now get the width they
  need instead of a fixed 86 px. At 86 px the labels that name the row had to
  shrink to 17-18 px ("Bank Nifty" 101 px, "Dow Jones" 109, "Midcap 100" 113,
  "Smallcap" 96, "DII 16 Dec" 94) or be ellipsized ("Nifty PSU Bank" 144 px
  shipped as "Nifty PSU..."), so on the sector panel and every pre-market panel
  the row was identified by the smallest type on the card - and since the value
  is already printed on its bar, the label is the only thing saying which row
  it is. 2026 data-slide practice: a label that carries meaning is content, not
  decoration. The column is now measured from the panel's own longest label at
  its full size, capped at 118 px, and the track gives up exactly that many
  pixels off its right end (panel edge, 92 px value room and row pitch do not
  move); a label still too wide shrinks and ellipsizes as before. A 5-6 bar
  panel (22 px rows) keeps its 16 px labels so a bigger label cannot collide
  with the row beneath it. A panel whose labels already fit 86 px computes a
  0 px shift and renders byte-identical (FII/DII, Nov/Oct, Sensex/Nifty).
- **Muted supporting values (19/12/2026):** v2.16 muted the supporting BARS but
  left their numbers at full accent, so a 3-bar index panel still shipped one
  bright bar and three equally bright figures ("+1,057 / +971 / +222"), and a
  FII/DII panel shipped a full-strength red "-151" beside its key bar - the
  panel had no single figure to look at, which is the one thing gray-first was
  meant to give it. A value that prints OUTSIDE a supporting bar now steps back
  with that bar: `mute_ink()` blends the tone colour toward the plate the value
  sits on (same hue, so a loss stays red and a gain stays amber/green) and stops
  at the last step that still clears 3.5:1 against that plate - AA is 3:1 for
  bold 22-24 px, measured 3.41-3.53 on the rendered plates. The key row keeps
  the full accent, an inside-bar value keeps the v2.16 on-colour logic, and a
  single-bar panel (its only row IS the key row) renders byte-identical. Only
  the ink changes: font, size, x, anchor, every bar, label, row and panel edge
  stay where they were.
- **Chart source note (28/12/2026, v2.28):** the panel now draws an optional
  `chart["note"]` — the source + date, e.g. `"note": "Source: NSDL,
  27/12/2026"` — as one quiet line at the foot of the same panel, left-aligned
  with the title, 17 px in the baseline caption's grey (168,176,190, measured
  7.2:1 on the panel plate). v9's chart has carried this since v40 and 2026
  data-slide guidance calls the small on-screen source line the credibility
  cue; the v2 glass panel never drew it. The note appears only when the panel
  has room: a 2-3 bar panel (or a one-way 4-bar) tightens its rows to make
  space (never below 24 px, which keeps the 20 px label tier, and never below
  28 px on a two-way panel, where the value-placement thresholds live); a
  two-way 4-bar, a 5-6 bar panel or a panel the stack fit has already
  shortened keeps its shipped rows and prints
  `WARN: chart note not drawn (no room on a N-bar panel)` on stderr — shorten
  the note or use 3 bars. A chart with no `note` key renders byte-identical,
  and the hook, beat and send cards are untouched. Use it on every chart:
  name the source and the date the figure is as of.
- Use a chart only when the spread is meaningful, roughly every second or third
  post. Never invent a value to fill a bar.

## Festival posts (Ram's rule, 24/11/2026)

Festival posts use their own imagery, not the generic plate. Set BOTH
`"tone": "festival"` and a `"festival"` key:

| key | motif drawn behind the cards |
|---|---|
| `gurpurb` | gurudwara dome + side domes + finial, warm rays |
| `diwali` | three diyas with flames |
| `eid` | crescent, stars and hanging lanterns |
| `christmas` | layered fir: four branch tiers with a light string, five-point star, tapered trunk, warm bokeh |
| `holi` | soft colour clouds |
| `ganesh` | diya row (override with a plate) |
| `newyear` | firework bursts |

The motif is drawn in code at low alpha BEHIND the glass cards, so it reads as a
watermark through the glass and never fights the text. A photo plate at
`assets_v2/plates/<festival>.png` (Ram's ChatGPT Go batch) wins over the drawn
motif automatically. Never put festival imagery behind the disclaimer strip.

**Christmas fir (v2.20, 20/12/2026):** the `christmas` motif was three stacked
triangles at ONE alpha plus a plain rectangle trunk and three specks for stars,
so it blended into a single pale grey wedge that read as a placeholder and
fought the point cards (one star landed inside point card 1). It is now drawn
the way the diya and gurudwara motifs are: a warm bloom, four fir tiers whose
bottom edge zigzags into branch tips, a string of gold/red lights on each tier's
own edge, a real five-point star with a tight halo, a tapered trunk and a few
soft bokeh blobs - all low-alpha and behind the glass, ending above y ~1060 so
it can never reach the disclaimer strip. Nothing else changed: a non-festival
slide and the diwali / gurpurb / newyear motifs render byte-identical.

**New Year fireworks (v2.21, 21/12/2026):** the `newyear` motif was three sets of
12 straight spokes at ONE alpha each, with no burst head, no core and no trail,
so it read as three pale wire stars behind the cards - the same placeholder
problem the Christmas fir had before v2.20. Each burst is now a chrysanthemum:
its spokes fade along their own length and end in a lit head, a soft bloom sits
behind it and a bright core at its centre; two rocket trails rise into the frame
and a few sparks fall between the bursts. Everything stays low-alpha and behind
the glass, every burst ends above y ~1060 so nothing can reach the disclaimer
strip, and a non-festival slide plus the diwali / christmas / gurpurb motifs
render byte-identical.

## Instagram 9:16 reel (v2)

```
python scripts/v2/build_film_v2.py spec.json ig.mp4 --size 9:16 --music bed.wav \
    --hook 2.5 --hold 50 --beat 4 --send 3.5      # native 9:16, same 60 s film
```
(`--size 9:16` wraps each card on its own blurred plate and pastes the SAME
animated header, so the reel matches the LinkedIn film beat for beat.)

Manual equivalent:
```
python scripts/v2/reel_916_v2.py slide.png  reel_slide.png     # each 4:5 card
python scripts/v2/reel_916_v2.py hook.png   reel_hook.png
python scripts/v2/reel_916_v2.py beat.png   reel_beat.png
python scripts/v2/reel_916_v2.py send.png   reel_send.png
python <skill>/scripts/reel_916_encode.py reel_slide.png ig.mp4 30 <mood> reel_beat.png reel_send.png reel_hook.png
```

The wrapper blurs and darkens the card's own plate into the top and bottom of
the 1080x1920 frame and centres the card - it adds NO second header and no
second FOLLOW chip, because the v2 card already carries both. The reel is the
SAME 60 s film as LinkedIn (Ram's rule, 24/11/2026: hook 2.5 + slide 50 + beat 4
+ send 3.5, identical beats and the same animated header) - never a shorter cut.
Do not use the old `reel_916_slide.py` on a v2 card - it stamps the series
accent (blue) and a duplicate header.

## Read-along spotlight for the hold (proposal 29/12/2026 - awaiting Ram's approval)

The 50 s slide hold is one frozen frame under the animated header. v80 built a
read-along for the v9 film on 12/12/2026 (`scripts/read_along.py`) and v2 - live
since 24/11/2026 - never got it.

`read_along_v2.py` is the v2 edition. The v9 module finds text bands from a row
ink profile; on a v2 slide the glass cards, their icon badges and their borders
connect every row of type into one ink block (measured: the v9 detector returned
4 bands - headline+subheadline, all three points, the chart, question+CTA), so
the v2 edition takes the band boxes from the renderer itself:
`render_slide_v2.render(spec, out, bands=log)` appends one `{label, top, bottom}`
box per block it draws (headline, subheadline, point 1-3, chart panel, question
chip).

```
python scripts/v2/build_film_v2.py spec.json post.mp4 --music bed_sfx.wav \
    --hook 2.5 --hold 50 --beat 4 --send 3.5 --kinetic kin/ --spotlight
```

- One band at a time sits at full brightness; the rest of the body steps back to
  a MEASURED dim - the search starts at the darkest candidate (0.50) and takes
  the first dim that still keeps the dimmed text >= 3.5:1 against its own plate
  (measured on the sample: dim 0.54, lit 10.30:1 / dim 3.61:1).
- The header, CTA pill, contact boxes and disclaimer are NEVER dimmed.
- The pass starts 1.0 s after the slide appears (frame 0 is the full-brightness
  slide - thumbnail rule) and CYCLES with a 1.5 s all-lit breath, so a 50 s hold
  keeps reading (sample: 7 bands, pass 14.5 s, cycle 16.0 s).
- The lit band wipes in left -> right over 0.28 s.
- Works for `--size 9:16` too (band boxes are offset by the card's own y).

Guardrails: `--spotlight` is OFF by default, `render()` draws the exact same
pixels when `bands` is None (md5-identical slide before and after the change),
and a `Spotlight(...).ok == False` (fewer than 2 bands, no safe dim) leaves the
film exactly as it is today. Sample: `Sample_readalong_v2.mp4` (28.5 s, hook
2.5 + hold 20 + beat 3 + send 2.5, 1080x1350, -13.6 LUFS, peak -2.0 dBFS).

## What still needs a human eye

- Icon meaning: auto-pick is keyword scoring, so check each slide once.
- ~~The phone glyph in the contact box is the weakest drawing~~ - fixed 27/11/2026 (a real handset, see IMPROVEMENT_LOG).
- Backgrounds are still code-generated. AI plates (Ram's ChatGPT Go batch) drop
  into `assets_v2/plates/<tone>.png` and are picked by tone when present.

## Kinetic hook + hook sound design (v70, 28/11/2026)

The hook beat is no longer a still. `scripts/kinetic_hook.py` renders a 30-frame
sequence for the same 2.5 s window and `build_film_v2.py --kinetic <dir>` plays it:

```
python scripts/kinetic_hook.py spec.json kin/
python scripts/music_lib.py <mood> 62 bed.wav
python scripts/hook_sfx.py bed.wav bed_sfx.wav        # hook riser + impact
python scripts/v2/build_film_v2.py spec.json post.mp4 --music bed_sfx.wav \
    --hook 2.5 --hold 50 --beat 4 --send 3.5 --kinetic kin/
```

Frame 0 is still the complete hook line (thumbnail/cover safe). The hook's `sub`
line wraps inside the same 66 px inset as the hook line and shrinks 40 -> 30 px
only if it needs a third line (07/12/2026) - a long sub used to be drawn as one
unwrapped string and was clipped at the right edge of the cover frame.
No `--kinetic` and no `--slice` gives byte-for-byte the pre-v70 film.

`--slice START:END` renders only one window of the timeline (the header animation
stays continuous across the cut) so a 60 s film, or the slower 9:16 reel, can be
built in two commands and concatenated with `-c copy`. Only the last slice carries
the fade-out.

- 29/12/2026: `kinetic_hook.py` now passes `spec["disclaimer"]` to `R.footer`,
  so the 2.5 s kinetic hook frames carry the same no-employer disclaimer as the
  still hook / beat / send cards (v2.27 fixed the still cards; the kinetic
  frames still drew the module DISC).

- 01/01/2027 (v2.31): the hook card's accent phrase - usually the figure the
  whole post is about - was the last FLAT accent fill in the template, while
  the beat figure (v2.3) and the point-card hero (v2.9) are LIT (tone ramp to
  45 % of deep + quiet 0.26 halo). The cover's number now carries the same
  treatment: `render_slide_v2.lit_words()` / `draw_hook_words()` draw the
  accent words lit (one halo for the whole phrase, ramp restarting per line),
  and `scripts/kinetic_hook.py` calls the SAME helper so the settle still
  lands on exactly the still cover (measured: 0 px differ in the text area).
  Same font, size, xy and advance - a hook whose accent already matched
  renders byte-identical except the accent glyphs, and a hook with NO accent
  match is md5-identical to before. Slide, beat and send cards unchanged.

- 02/01/2027 (v2.32): the HEADLINE's accent phrase - the largest type on the
  slide and usually the figure the post is about - was the last flat accent
  fill in the template. The beat figure (v2.3), the point-card hero (v2.9)
  and the hook accent (v2.31) are all lit, so on the 01/01 caution slide the
  same "$126 billion" read lit on the cover and flat on the slide. The accent
  words are now collected and drawn in ONE `lit_words()` call (same ramp to
  45 % of deep, same quiet 0.26 halo, one halo for the whole phrase, ramp
  restarting per line). Colour only: same font, size, (x, y) and advance
  width, so no word can move and no line can reflow. Measured on 5 tone
  shapes: every changed pixel inside the headline band (max 4.7 % of the
  frame), hook/beat/send cards md5-identical, a headline with no accent match
  md5-identical; ramp-end contrast vs the local background 8.05 (caution),
  7.79 (bullish), 4.68 (bearish), 5.70 (neutral), 6.34 (festival) - all above
  AA at 68 px Bold (3:1). Full film 60.5 s, -14.1 LUFS, peak -2.6 dBFS, 9:16
  + spotlight path builds.

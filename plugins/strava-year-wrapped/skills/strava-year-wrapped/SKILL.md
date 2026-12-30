---
name: strava-year-wrapped
description: Build a person's Strava year-in-sport story from the Strava connector, in a design style of their choosing, as a tap-through animated web page and Instagram Story videos. Use when someone asks for a Strava wrapped, year in review or year in sport.
---

# Strava year wrapped

Make a better year-in-sport story than Strava's own: one that reads the person's captions, finds the plot of their year, keeps their humor, and looks like their taste rather than a template. The result is a tap-through web page (an artifact) with animated frames, plus one MP4 per frame for Instagram Stories when the environment can render video.

What makes these good, in order: the story pulled from captions and real numbers, honest framing of every stat, legible frames, and then the visual style. Spend effort in that order.

## Before you start

- **Connector:** the Strava connector must be connected. Call its `eligibility` (or `health`) tool first. It needs an active Strava subscription; if it refuses, say so plainly and stop.
- **Code:** the scripts need code execution with Python. Video needs `playwright`, a Chromium and `ffmpeg`; check with `python3 -c "import playwright"` and `which ffmpeg`. Without them, deliver the web page and the stills only, and say videos weren't possible here.
- **Scripts** live in this skill's `scripts/` folder. Run them with the skill folder's absolute path. Work in a fresh folder, e.g. `work/`.

## 1. Ask a few things (one short round)

Ask together, with choices where you can:
1. Which year, and through what date (default: this year, through today).
2. Miles or kilometers.
3. Who will see it: just them, their followers, or anyone with a link. This decides the privacy pass in step 7.
4. **Design direction.** Ask for two or three references they like: a brand, magazine, poster, race, kit, album cover, place or era. If they have none, offer the starter directions in `references/design-directions.md` and let them pick or mix. Don't proceed on "you choose" alone: pick one, show the one-paragraph spec from step 4, and let them react.
5. Outputs: web page, Instagram videos, or both (default both).

## 2. Get the data

- `get_athlete_profile` for their first name. `get_active_streak` for the weekly streak.
- `list_activities` for the year with `include_polyline: true` and **without** `use_preferred_units` (the script converts units). Page with the cursor until there are no more pages; a busy year is 3 to 5 pages of 100.
- Save each page's raw result to a file. If your environment already saves large tool results to files, use those paths.

Then run:

```bash
python3 SKILL_DIR/scripts/prep.py PAGE1 PAGE2 ... --out work --year 2026 --until 2026-12-31 --units imperial
```

It writes `work/acts.json` (clean activities with decoded routes), `work/stats.json` (totals, monthly, by sport, trail vs road, start hours, places, weather ("wet" counts rain, drizzle, showers, snow, sleet and storms; use `conditions` for rain alone), biggest days, PRs, kudos, emoji) and `work/captions.md` (every activity on one line with its caption).

## 3. Find the story

Read `work/captions.md` in full, every line. The captions are where the humor, the setbacks and the specifics are. Then write `work/notes.md`:
- **The plot:** the arc of the year in the monthly numbers (a dip and why, a build to a race, a peak month). Use caption text to explain dips; never guess at causes the captions don't state.
- **Big days:** races, long days, firsts, DNFs, with the caption detail that makes each one theirs.
- **Recurring jokes and motifs:** animals, weather complaints, emoji habits, named routes, friends' running jokes.
- **Surprising numbers:** things they wouldn't guess (trail is a third of the miles but most of the climbing; the rain rate in their rainy city).
- **15 to 20 candidate frames,** each with its one idea and its numbers.

Follow `references/craft.md` for frame order, honesty rules and writing. Every percentage gets its denominator checked: `stats.json` gives `n` and `of` for each share, including how many activities lack a location or weather.

## 4. Write the design spec

From their references, write a short spec in `work/design.md` and show it to them in a few lines before building:
- **Palette:** frame backgrounds (2 to 4), ink, one accent, and map colors by activity type (road, trail and hike, ski, other). Every text color passes 4.5:1 contrast on its background, and map colors must stand out on the map frame's background.
- **Type:** one Google Fonts family (two at most) with the weights you'll use.
- **Signature device:** the one recurring graphic idea (flat color fields, a ruled grid, a bib number, stamps, pictograms).
- **Motion language:** three words and which animation kinds fit (see step 5). Geometric styles draw and grow; playful ones pop and bounce.
- **Avoid:** what would break the style.

The legibility rules in `references/craft.md` override the style when they conflict. Take inspiration from a brand or era, but never reproduce a logo, wordmark, mascot or an existing poster.

## 5. Build the frames

Write `work/slides.html` (the frames, in order) and `work/head.html` (Google Fonts `<link>`, a `<meta name="claude:search">` describing the page, and a `<style>` with `:root` tokens and shared classes). Make the map grid with:

```bash
python3 SKILL_DIR/scripts/mapgrid.py work/acts.json --colors '{"Run":"#9CC3D8","Walk":"#9CC3D8","TrailRun":"#F26B4E","Hike":"#F26B4E","AlpineSki":"#F3F5F6","default":"#9CC3D8"}' --out work/map.svg
```

and paste the SVG into its frame. Then build:

```bash
python3 SKILL_DIR/scripts/build.py --slides work/slides.html --head work/head.html --title "Name’s 2026" --out work/site/index.html
```

### Frame markup

```html
<section class="slide" data-title="intro" style="background:#F3F5F6;color:#0F2B3D">
  <div class="frame">
    <div class="chip" data-a="up" data-t=".1">the year</div>   <!-- optional label; .chip comes from your head.html -->
    <div class="mid">                                           <!-- vertically centered content -->
      <h1 data-a="up" data-t=".35">…</h1>
      …
    </div>
  </div>
</section>
```

`.frame` is 1080×1920 with padding that keeps content out of Instagram's top 250 px and bottom 340 px. Use inline styles or classes from `head.html`; size everything in px for the 1080-wide frame.

### Animation markup

Times are seconds from the start of the frame's content.
- `data-a="up|fade|pop|barX|barY|grow|wipe|draw|count"` with `data-t` (start), optional `data-d` (duration) and `data-e` (`out`, `inout`, `back`, `lin`). Several kinds can share an element: `data-a="count fade"`.
  - `up` rises and fades in; `pop` scales in; `barX`/`barY` grow a bar from its left or bottom; `grow` scales an SVG shape from its bottom-left; `wipe` reveals left to right (charts, split bars); `draw` traces an SVG path; `count` counts the element's number up from zero, keeping commas, decimals and any text around it.
  - `count` with `data-labels='[[0,"ok"],[90,"getting serious"],[209,"four years"]]'` shows a line above the number that changes as it counts. Style it with `.count-label`.
- `data-stagger="up 1.0 .25; count 1.0 .25 1.0 > .num"` on a parent animates each child in turn: kind, start, step, optional duration, optional `> selector` to target something inside each child.
- `data-sequence="1.0 6"` on an SVG fades its children in one after another over 6 seconds. Use it on the map grid.
- **Tease** (a setup line before the reveal): `data-tease="Every good year needs a plot twist." data-tease-sub="…" data-tease-d="2.5"` on the section.
- **Quiz:** `data-quiz='{"q":"How often did it rain on your Seattle runs?","options":["70%","40%","13%"],"answer":"13%","right":"Correct.","wrong":"Nope, only 13%.","auto":"Only 13%. 18 of 138."}'` on the section. The web page waits for a tap; the video answers itself (`auto`).
- `data-dur` on a section overrides its length. Otherwise videos hold for the reading time of the text that appeared last (3 to 12 s), and the web page holds long enough to read everything (up to 16 s).

Use teases on two to four frames and one quiz at most; more slows the story. The last state of every frame must work as a still image.

## 6. Check, then deliver

```bash
python3 SKILL_DIR/scripts/stills.py work/site/index.html work/sheet.jpg all
```

Open the sheet and look at it: mid-build and end state of every frame. Check for text overflow, contrast, numbers matching `stats.json`, and anything inside the top 250 or bottom 340 px. Fix and re-run until it's clean. If the font looks like a fallback, Google Fonts may be blocked here; say so, since the published page will load it.

- **Web page:** publish `work/site/index.html` as an artifact (a hand-built page). If no artifact tool exists, send the file.
- **Videos:** `python3 SKILL_DIR/scripts/render.py work/site/index.html work/videos` writes `01 title.mp4` and so on, plus `all frames.mp4`. Send the joined preview first, then the individual files. Re-render single frames by number after a fix.

## 7. Privacy pass

Before anything leaves the person's own followers, go through `references/craft.md` → "Privacy". Start times plus a named home loop tell a stranger where and when someone is alone; injuries and other people's names in captions are theirs to share or not. Offer a public version with those removed. If they host it themselves, GitHub Pages, Netlify or Cloudflare Pages serve the `site/` folder as is; add Open Graph tags and a 1200×630 preview image so links unfurl.

## 8. Feedback

Ask what feels off. Fix it, and when they correct the quality of something, say the one-line rule you'll follow from now on. Expect a round on the story (what's missing or wrong) and a round on the look.

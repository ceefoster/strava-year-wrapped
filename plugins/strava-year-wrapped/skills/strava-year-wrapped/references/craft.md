# Craft rules

Learned building one of these end to end, including the versions that got worse before they got better.

## Structure

Follow the wrapped structure people know, then make each frame theirs:
1. **Title.** Name and year, no stats. Sets the look.
2. **Intro.** About five headline numbers and a nod to the captions ("read the way Strava won't"). The overview, not the story.
3. **The plot.** Monthly distance or activity as a chart, with the year's arc in a few short beats.
4. **Setbacks and recoveries.** Pace or volume dipping and coming back, with the person's own words for why.
5. **Big days.** The race, the longest day, the DNF, the biggest climb, each with caption detail.
6. **Comparisons that surprise.** Trail vs road (share of distance vs share of climbing), home turf vs travel, weekday habits.
7. **Places.** Regions and cities with counts; the map grid of every route.
8. **Seasonal or sport-specific frames.** Ski days, swims, lifting, climbing: whatever they actually did.
9. **Caption-mined frames.** The wildlife log, weather complaints, emoji habits, recurring friends or routes. These are usually the funniest.
10. **Awards.** Four to six tongue-in-cheek awards grounded in specific activities.
11. **Streak.** The weekly streak from `get_active_streak`.
12. **Summary card.** One frame with the year's highlights, built to be shared on its own.

About 15 to 20 frames. Fewer if the year was quiet; don't pad.

## Content first

- Decide what each frame says before deciding how it looks. Don't impose one layout (say, a giant number on every frame): that drops detail and makes bad numbers look like wins.
- **Keep the person's words.** Short caption quotes, their emoji, their nicknames for routes. That's where the humor and the "this is mine" feeling come from.
- **Humor stays dry and specific:** a real detail, a deadpan label, the gap between a number and its context ("65% of the ski day was lifts, lunch and après"). No puns on sport words, no generic hype.
- **Never invent.** No causes, feelings or events the captions and data don't show. A dip without a caption is "a quieter stretch", not "an injury".
- **Frame bad numbers honestly.** A slow month is a dip with its reason, never a hero stat.

## Numbers

- **Every percentage has a denominator, and you check what it leaves out.** Activities without a location (often indoor lifting) or without weather change shares a lot. Say "53% of activities with a location", or give "x of y".
- Round sensibly: "4.56 Everests", "1,129 miles", "12:45 per mile" (match the data; don't round paces).
- Pull every number from `stats.json` or a computation you ran, never from memory or estimation. After building, check the frames against `stats.json`.
- Name the date range if the year isn't over ("Jan 1 to Dec 11").

## Legibility (overrides style)

- Body text at least 44 px on the 1080-wide frame; headlines about 88 to 110 px; labels at least 32 px. Phones show the frame at about a third of that.
- One idea per frame. More than about 80 words means two frames, or fewer words.
- Text contrast at least 4.5:1. Accent colors that pass on dark often fail on light; darken them for light backgrounds.
- Keep text and key marks out of the top 250 px and bottom 340 px, where Instagram puts the name, progress bar and reply box.
- Map colors encode meaning (road, trail and hike, ski), not places, and must stand out against the map frame's background. Repetition shows frequency on its own: the same shape 119 times needs no extra color.

## Charts

- Simple and labeled in place: bars, a line, a split bar, small multiples. Sentence-case labels, no legend boxes; a one-line key in words if needed ("January starts top left. Road in blue, trail in orange, ski in white.").
- The map grid scales each route to its own tile, so it shows shape and repetition, not distance. Date order lets the year draw itself.

## Motion

- Two beats where it helps: a setup line (tease) or a quiz, then the reveal. Spotify Wrapped's rhythm; Strava's quiz used once.
- Motion shows the data: counters count, bars grow from the baseline, lines draw, the map grid fills in date order. Skip decoration that fights the style.
- The final state of every frame is the still people screenshot; make it complete.
- Video length: the build, then a hold long enough to read what appeared last (3 to 12 s). Viewers hold to pause; a frame that sits too long gets tapped away.

## Checking

- Render stills at the busiest moments and at the end of every frame, and look at them before any video render or publish. Most faults (overflow, clipped labels, a chart off its baseline, contrast) only show in the picture.
- Check every number on the frames against `stats.json`.

## Privacy

Go through this before a link or post reaches people beyond the person's own followers:
- **Time-of-day patterns:** start-time charts, "earliest start", "favorite hour". Together with a named home loop, these say where and when someone is usually alone. Remove for public versions.
- **Home and named loops:** route shapes without a basemap reveal little; place names do. Offer to drop or generalize them.
- **Captions:** injuries, health, other people's names and anything about someone else are theirs to share or not. Ask.
- **Raw data never ships:** the page holds only drawn shapes and the text on the frames. Never publish `acts.json` or the scripts' working files alongside the page.
- If their Strava is already public, say what the page adds beyond it (usually time of day and the caption digest), and let them decide.

# Strava year wrapped

A Claude skill that turns your Strava year into an animated, tap-through story, like Spotify Wrapped but built from your own captions, and in a design style you pick. It also renders each frame as a video for Instagram Stories.

**Example:** [ceefoster.github.io/2026-wrapped](https://ceefoster.github.io/2026-wrapped/)

Strava's own Year in Sport gives everyone the same template. This skill reads every caption you wrote, finds the plot of your year (the injury, the race, the DNF, the bear), checks every percentage against what it leaves out, and builds the frames in a look based on references you give it.

## What you need

- **Claude** with code execution turned on: Settings → Capabilities → Code execution and file creation.
- **The Strava connector** connected in Claude. It needs a paid Strava subscription.
- **For the Instagram videos:** a headless browser and ffmpeg. The Claude app's sandbox has had both; elsewhere, the skill delivers the web page alone and tells you.

## Install

**In the Claude app (web, desktop or mobile):**
1. Download [`strava-year-wrapped.zip`](https://github.com/ceefoster/strava-year-wrapped/raw/main/strava-year-wrapped.zip).
2. In Claude, go to Customize → Skills, click **+**, then **Create skill → Upload a skill**, and choose the zip. (In some layouts this lives under Plugins → Add → Upload plugin.)
3. Make sure the skill is toggled on.

**In Claude Code:**
```
/plugin marketplace add ceefoster/strava-year-wrapped
/plugin install strava-year-wrapped@ceefoster
```

## Use it

Ask Claude: *"Make my Strava year wrapped."* It will ask which year, miles or kilometers, who will see it, and for two or three design references you like (a brand, poster, magazine, race, era). No references? It offers starter directions: Nordic technical with the Munich '72 Olympics system, 70s running magazine, Swiss poster, trail zine, race bib, après-ski poster, night-run neon.

You get a private web page you can tap through, and one MP4 per frame plus a joined preview.

## Privacy

The skill works from your own Strava data inside your Claude session. Before anything goes public, it walks you through what the frames reveal: start times plus a named home loop say where and when you're usually out alone, and captions can mention injuries or other people. It offers a public version with those removed. The published page holds only drawn route shapes, never coordinates.

## What's inside

- `plugins/strava-year-wrapped/skills/strava-year-wrapped/SKILL.md`: the workflow
- `references/`: craft rules (story structure, honest numbers, legibility on a phone) and design directions
- `scripts/`: data prep, the route grid, page build, stills and video rendering
- `assets/player.html`: the animation player

## License

MIT

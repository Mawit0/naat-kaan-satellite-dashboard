# 04 · Visual and narrative design

**Version:** 3.1 (10-Dec-2026) · Na'at Ka'an console (see §12). Version 2.1 was called "UPY STAR"; version 1.0 (07-Dec) used a dark theme with a red accent and Inter, and was replaced after prototyping in Figma (see §11).

## 1. Narrative structure
The dashboard is **a single scrolling page** (no tabs): tabs break the order of the story. A fixed bar lets users jump between sections. Each section opens with its **one-sentence takeaway**, told by a narrator mascot, followed by the evidence.

| # | Section | Story beat | Question | Narrator |
|---|---|---|---|---|
| — | Home (hero) | Big idea | *"The sky over the UPY changes every minute"* + live globe | — |
| 1 | **Now** | Context | What is above us right now? | Xook |
| 2 | **Windows** | Tension: opportunities are short | When is my next opportunity? | Xook |
| 3 | **Get ready** | Resolution / call to action | Where do I point and how long does it last? | Ek' |
| 4 | **Learn** | Closure / going deeper | Why does it pass when it does? | Lu'um |

## 2. Identity: Na'at Ka'an
- **Name:** Na'at Ka'an ("understanding the sky" in Yucatec Maya) · Satellite observatory of the UPY Radio Astronomy Club. It replaces "UPY STAR" to tie the brand to the Maya logo and the mascots; the UPY is named as the institution, not in the name. A Maya speaker should confirm the spelling.
- **Logo:** El Caracol at Chichén Itzá, a Maya astronomical observatory, inside a night-sky circle with a modern orbit and a satellite. It links Maya astronomy with the club's satellite observation; it works as a badge (in the style of the NASA emblem) and as a 16 px favicon.
- **Mascots** (names in Yucatec Maya):
  - **Xook** ("to count, read, study"): a CubeSat; narrates Now and Windows.
  - **Ek'** ("star"): an astronaut; narrates Get ready.
  - **Lu'um** ("earth"): a planet; narrates Learn.

## 3. Wireframe (version 3.0, console)
The dashboard text is in English (§12). Charts take the centre of each section; text is reduced to the narrator's sentence and short readouts.

```
┌──────────────────────────────────────────────────────────────────────────┐
│ [Caracol] NA'AT KA'AN       Now · Windows · Get ready · Learn  [Replay tour] (( Live 21:24 │
├──────────────────────────────────────────────────────────────────────────┤
│ NA'AT KA'AN · "UNDERSTANDING THE SKY" IN MAYA · UPY   [sat] SO-50        │
│ The sky                         ╭──────────────╮      [sat] ISS          │
│ over the UPY                   ╱  live Earth    ╲                        │
│ changes every                 │  (( UPY · 21.03° N · 89.75° W ))         │
│ minute.                        ╲ orbits + trails ╱        NEXT: RS-44    │
│                                 ╰──────────────╯          in 43 min      │
├──────────────────────────────────────────────────────────────────────────┤
│ 01 · NOW   (Xook) «Right now 53 amateur-radio satellites are over…»      │
│ ┌ UPY RADAR · LIVE SKY ───────────────┐ ┌ 53 above the horizon ┐         │
│ │  polar radar: N/E/S/W, zenith in    │ │ ISS −31° · sunlit    │         │
│ │  the centre, outer ring = arrivals  │ │ in 43 min · RS-44    │         │
│ │  + animated sweep                   │ │ Orbit regime (bars)  │         │
│ └─────────────────────────────────────┘ └──────────────────────┘         │
│ [Oldest object overhead: 61 years] [Tracked satellites in sunlight: 6/6] │
├──────────────────────────────────────────────────────────────────────────┤
│ 02 · WINDOWS (Xook) «Next 48 h: 23 radio windows and 8 photo windows…»   │
│ [✓ Radio] [✓ Photo] [All satellites ▾]                                   │
│ ┌ WINDOWS · NEXT 48 H: passes per hour (bars) above a 48 h Gantt ──────┐ │
├──────────────────────────────────────────────────────────────────────────┤
│ 03 · GET READY (Ek') «Best pass in the next 24 h: …»                     │
│ [Pick a pass ▾]   RS-44 · radio pass · 22:07 → 22:16 → 22:26   00:41:40 │
│ [Where to look NNW→SSW] [How high 33° ≈ 3 fists] [What you'll hear MHz] │
│ ┌ Your sky · seen from below ┐ ┌ Elevation · minute by minute ────────┐ │
├──────────────────────────────────────────────────────────────────────────┤
│ 04 · LEARN (Lu'um) «The ISS flies at 417 km…»                            │
│ ┌ Higher = slower · Kepler's law ┐ ┌ Who can pass over the UPY? ──────┐ │
│ [live km travelled] [sunrises per day] [orbital speed]                  │
│ ▸ Glossary and full explanation                                          │
└──────────────────────────────────────────────────────────────────────────┘
```

## 4. Hero: live Earth globe
- **What it says:** where each of the six study satellites is **right now relative to the UPY**. The dotted green circle is the UPY's coverage: a satellite inside it can be heard or seen. If one is above the horizon, it is painted amber with a line to the UPY and its elevation is shown large; otherwise the next pass is shown.
- **Data:** positions computed with `skyfield` from the stored TLE (15 min back and 95 min ahead, every 30 s). It uses no API calls. The browser interpolates between samples, so movement is continuous.
- **Elements:** real coastlines (Natural Earth 110 m), night shadow based on the real time, satellites as icons oriented along their direction of flight, a bright trail for the past and a dimmed future orbit. It can be rotated by dragging.
- **Exaggerated height:** orbit height is exaggerated (×1.2 + margin) so it can be read; the real ISS flies almost on the surface.

**On the "map with dots" exclusion:** the globe is not a dot map. It doesn't show thousands of loose objects, but six satellites with an identity, track, direction and status. Its question is **who is within reach of the UPY**, and it answers it with the coverage circle, the line of sight and the figure. The detailed pass analysis (azimuth and elevation) stays in observer coordinates, in Get ready.

## 5. "Night" palette
Validated with the *dataviz* skill's checker in dark mode: radio vs. photo ΔE 30.6 with normal vision and 26.3 with protanopia (target ≥ 8). The original proposal's tones (`#38BDF8`, `#F59E0B`) failed the lightness band and were adjusted.

| Use | Colour | Note |
|---|---|---|
| Background (space) | `#06080D` | Near black, with animated stars |
| Surface (console) | `#0E131F` | Cards |
| Grid and borders | `#1E293B` | Recessive |
| Main text (signal) | `#F1F5F9` | |
| Secondary text (echo) | `#94A3B8` | |
| **Series: Radio** | `#0EA5E9` | Always the same colour for radio |
| **Series: Photo / visible** | `#D97706` | Always the same colour for photo; also "satellite over the UPY" on the globe |
| **Live / now** | `#10B981` | "Now" line, "Live" pill, the UPY on the globe. Never a data series |
| Stale data | `#F43F5E` | Only the stale-data warning |

## 6. Typography
| Use | Font | Reason |
|---|---|---|
| "Na'at Ka'an" brand | **Michroma** | Extended and geometric, with an aerospace feel |
| Headlines and large figures | **Syne** ExtraBold | Lots of personality at large sizes |
| Body text | **Space Grotesk** | Readable, with a technical touch |
| Figures, frequencies, times | **JetBrains Mono** | Tabular figures don't "dance" when they update every minute |

## 7. Visual language
- **Custom glyphs instead of emoji** (`app/glyphs.py`). They all share the same stroke and are drawn with orbits, horizons and phases:
  - sunlit and in shadow, replacing ☀ and ☾;
  - above and below the horizon, replacing ▲ and ▼;
  - live, replacing ●;
  - stale data, replacing ⚠.

  They always come with text; meaning never depends on colour alone.
- **Mascot fun facts:** readouts with a large figure; the sentence that translates it into something everyday appears on hover (see §8 and §12).
- **Less text:** one sentence per section (the narrator's). Long explanations are collapsed ("LEO, MEO, GEO, HEO?", "Glossary and full explanation").
- **Activity tags:** pills outlined in the series colour.

## 8. Fun facts (insights)
Each figure comes from the real data and is recomputed on every refresh (`app/insights.py`, pure functions with a self-check). Their role in the story is to translate technical data into an experience: years, fists, sunrises, kilometres.

| Section | Mascot | Fact | How it is computed | What it is for |
|---|---|---|---|---|
| Now | Xook | Age of the oldest object over the UPY (e.g. OSCAR 6, 54 years) | Earliest launch date in `above_snapshot` | Wonder: satellites from 1972 still pass overhead |
| Now | Xook | How many of the six study satellites are in sunlight | `eclipsed` from the latest position | Links illumination with visibility and with the AO-91 inference |
| Windows | Xook | ISS passes visible to the naked eye vs. total | `visual` passes / all ISS passes | Explains why photo opportunities are few |
| Windows | Xook | Satellite with the most windows in 48 h | Pass count per satellite | Recommendation for beginners |
| Get ready | Ek' | Maximum elevation in "fists" | elevation ÷ 10° | Turns degrees into a gesture for pointing without instruments |
| Get ready | Ek' | Maximum Doppler shift (kHz) | f · v / c, with v = √(μ / (R + h)) | Practical tuning tip for radio |
| Learn | Lu'um | Km travelled since the page opened (live counter) | Orbital speed × time | Makes orbital speed tangible |
| Learn | Lu'um | Sunrises per day | 1,440 ÷ period | An everyday consequence of the orbital period |

## 9. Motion
| Element | What it does | Accessibility |
|---|---|---|
| Intro animation (`intro.js`) | ~6 s: three orbits are drawn around El Caracol and "NA'AT KA'AN" appears | On every page load; skipped with a click or Esc; disabled with "reduce motion" |
| Guided tour (`tour.js`) | 6 steps narrated by the mascots on the first visit | "Skip tour", Esc, → arrow; "Replay tour" button |
| Starfield background (`starfield.js`) | 3 layers of stars at 8/16/32 px per minute with twinkling | Static with "reduce motion" |
| Globe (`globe.js`) | Real-time satellites, UPY pulse | Redraws once per second with "reduce motion" |
| Mascots (`motion.js`) | Float gently; when their sentence changes, the avatar gestures and the bubble appears | No animation with "reduce motion" |
| Reveal on scroll | Each block rises and fades in the first time it enters the screen | Everything visible immediately with "reduce motion" |
| Smooth refresh | Shiny's dimming is disabled; only what changed makes a short transition, and figures count from the old value to the new one | Direct change with "reduce motion" |

**Why the smooth refresh:** with data that changes every minute, a full-page flicker draws attention to the mechanism rather than the data. The transition shows *what* changed without interrupting reading.

## 10. Chart rules
- Identities (radio/photo) always have a **legend or direct label**, not just colour.
- Tooltip on hover in every chart.
- One axis per chart; different magnitudes go in separate charts.
- Recessive grid and axes; labels use text colours, not the series colour.
- Times are always shown in Mérida local time.

## 11. Process
The redesign was prototyped in Figma: foundations (variables, styles, components), the main dashboard, a card for each chart, the guided tour and a contrast check against the requirements. Five logo directions and four hero directions were compared (sky dome, orbital clock, radio waterfall and live globe). El Caracol and the live globe were chosen.

## 12. Na'at Ka'an console (v3.0)
**Why:** version 2.1 had too much text; the review asked for charts to take centre stage, "like an astronaut's console".

| Section | Lead chart | Support |
|---|---|---|
| Now | **Sky radar**: each satellite at its real azimuth and elevation; centre = zenith, outer ring = below the horizon with its next arrival; filled = sunlit | Column with 3 readouts (above the horizon, ISS, next pass) and orbit-regime bars |
| Windows | **Hourly strip** (passes per hour, stacked radio/photo) aligned above the 48 h Gantt | Filters in one bar |
| Get ready | **Sky seen from below** + **minute-by-minute elevation** | Pass bar with countdown and 3 readouts (where, how high, what you'll see/hear) |
| Learn | **Kepler curve** (altitude vs. period, T² ∝ a³) + **latitude bands** (who reaches the UPY's 21° N) | Both reference lines in orange so they stand out against the blue data |

- **Readouts instead of paragraphs:** each fun fact is a readout with a large number; the mascot's explanation appears on hover or keyboard focus.
- **Collapsed detail:** catalog, glossary, technical sheet and long explanation sit in expandable blocks.
- **Language:** the UI is in English; catalog values stored in Spanish in the database are translated on display (`config.en`).
- **Wording:** the club owns no satellites; the dashboard talks about *the six satellites the club studies*.
- **Globe:** UPY label with coordinates (21.03° N · 89.75° W).
- **Mobile (≤ 900 px):** everything in one column, no horizontal scrolling; the menu becomes a swipeable row; the mascot's message sits below the avatar; the tour button and the radar sweep are hidden.

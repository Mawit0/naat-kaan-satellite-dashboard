# 05 · Project retrospective

**Version:** 1.0 (10-Dec-2026)

## 1. Summary
In four days we built Na'at Ka'an ("understanding the sky" in Maya), an online dashboard for the UPY Radio Astronomy and Satellite Observation Club. An ingestion pipeline orchestrated by Airflow queries the N2YO API every minute and every hour, cleans the data and stores it in PostgreSQL. A Shiny for Python dashboard presents it as a four-step story (Now → Windows → Get ready → Learn) and refreshes every 60 seconds. It is published from a Docker host through a Cloudflare tunnel.

## 2. Timeline
| Date | Phase | Outcome |
|---|---|---|
| 07-Dec | 0–1 | Repository structure, requirements and objectives |
| 07-Dec | 2 | Exploration of the 5 N2YO endpoints and transmitter status check in SatNOGS |
| 07-Dec | 3 | Data architecture and visual design (colour-blind-safe palette) |
| 08-Dec | 4 | Pipeline: Docker Compose, SQL schema, tested ingestion package and 3 DAGs |
| 08-Dec | 5 | Shiny dashboard: shared skeleton and four sections built in parallel |
| 08–09-Dec | 5b | Redesign (then "UPY STAR") prototyped in Figma: El Caracol logo, narrator mascots, live globe, intro and guided tour |
| 09-Dec | 6 | Published online through a Cloudflare tunnel from the local Docker host |
| 09-Dec | 6b | Na'at Ka'an console: charts take centre stage (radar, hourly strip, Kepler, latitude bands), English UI and mobile layout |
| 10-Dec | 7 | Wrap-up and delivery |

## 3. Key decisions and how they turned out

| # | Decision | Discarded alternative | Was it right? |
|---|---|---|---|
| D1 | Explore the API **before** designing | Design from the documentation | **Yes.** Exploration showed that `above` gives no azimuth/elevation, that `mag = 100000` means "unknown" and that the `passes` key disappears when there are no passes. With an upfront design, three visualizations would have failed. |
| D2 | The app **only reads the database**; it never calls the API | Shiny queries N2YO directly | **Yes.** API usage is fixed (~420 calls/h) no matter how many people open the dashboard, and the API key lives only in Airflow. |
| D3 | Shiny **for Python** | Shiny in R | **Yes.** One language for ingestion, cleaning and presentation. The brief asks for "Shiny" without naming a language. |
| D4 | Compute tracks with `skyfield` from the TLE | Use only the 3 points from `radiopasses` | **Yes.** The automated test showed a 0.01° difference in maximum elevation versus N2YO, and the full curve is what you need to point an antenna. |
| D5 | Use category 18 (amateur radio) in `above` | Category 0 (all objects) | **Yes.** Category 0 returns more than 3,000 objects, mostly space debris, irrelevant to the club. |
| D6 | Keep AO-91 with an **operability inference** (sunlit / in shadow) | Remove it from the catalog | **Yes.** It turns a limitation (N2YO doesn't know whether a satellite transmits) into educational content. It is clearly presented as an inference. |
| D7 | A single scrolling page | Tabs | **Yes.** It respects the order of the story; tabs break it up. |
| D8 | Local development first, cloud at the end | Deploy from day one | **Partly.** It let us move forward while hosting was being arranged, but it concentrated deployment risk near the deadline: three providers failed (see §4) and we fell back to a tunnel. |
| D9 | Full redesign one day before delivery, prototyped in Figma | Keep design 1.0 and just polish it | **Yes, at a cost.** The prototype let us compare 5 logos and 4 heroes before coding, and the result communicates much more with less text. The cost was time taken from deployment. |
| D10 | Hero with a live Earth globe computed from the TLE | ASCII planet; sky dome; orbital clock | **Yes.** It is the most engaging part of the dashboard and uses no API calls. It comes close to the "map with dots" exclusion, so it was designed to answer a question (who is within reach of the UPY) and is justified in `04_diseno.md`. |
| D11 | Publish through a Cloudflare tunnel | Cloud VM (AWS, Google Cloud, Azure, DigitalOcean) | **Good enough for delivery.** Free, no account and no code changes, but it depends on the local machine staying on, and the URL changes if the tunnel restarts. |
| D12 | Charts take centre stage; text as short readouts | Paragraphs narrated by the mascots (v2.1) | **Yes.** Members get the answer at a glance; the explanation is still available on hover. |

## 4. Changes of course (what the plan didn't anticipate)

1. **The TLE moved from daily to hourly.** The plan downloaded it once a day in a separate DAG. During implementation a race condition appeared: on startup, tracks couldn't be computed until the daily DAG had run. Moving it to the hourly DAG removed the race at a marginal cost (6 of 1,000 calls per hour).
2. **Passes are replaced instead of upserted.** N2YO may shift the predicted start time by a few seconds between queries. An upsert on `start_ts` would have duplicated passes, so passes that haven't started yet are replaced and passes in progress are kept.
3. **A silent filter in SatNOGS.** The first verification query used a parameter the API ignores without raising an error, and it returned observations of any satellite. We caught it because all four dates were identical. **Lesson:** check that a filter was actually applied before trusting a result.
4. **Hosting.** Azure for Students didn't recognize the university, AWS failed account verification and the Google Cloud trial credit had already been used. Amplify was ruled out because it only hosts websites, not a Shiny server with Airflow and Postgres. We published through a Cloudflare tunnel from the local machine. Thanks to Docker Compose, no provider change touched the code: the same `docker compose up -d --build` works on any machine.
5. **Dashboard image on ARM.** `libsass` (a Shiny dependency) has no prebuilt binary for Linux ARM, so a compiler had to be added to the Docker image.
6. **The empty dashboard.** Docker Desktop closed and the dashboard was left without data. The API was working; the database and Airflow had stopped. **Lesson:** the dashboard's "Live / Stale" indicator is the first thing to check, and Docker should start with the system.
7. **Three design iterations.** The plan expected a single design. There were three: a dark theme with a red accent (v1.0); an identity with El Caracol and mascots, prototyped in Figma (v2.1); and a console where charts take centre stage (v3.0), because v2.1 had too much text. In v3.0 the UI switched to English, the name changed from "UPY STAR" to Na'at Ka'an, and an ambiguous wording was fixed: the dashboard said "club satellites", but the club owns no satellites. **Lesson:** review the design in a real browser, with real data, from the first section.

## 5. Data quality issues found
| Issue | Handling |
|---|---|
| `mag = 100000` as a sentinel value | Stored as null |
| `passes` key missing when there are no passes | Treated as an empty list |
| Visual-pass `duration` ≠ end − start | The API value is kept (it measures only the visible stretch) |
| Radio passes without a duration | Computed as end − start |
| `transactionscount` is per endpoint and taken before the call | Documented and used only as an indicator |

## 6. What we would do differently
- **More sources and APIs.** N2YO was the only source; cross-checking it with others (for example SatNOGS, CelesTrak or Space-Track) would make the analysis more robust and let the sources validate each other.
- **An interactive workshop with the characters.** Use Xook, Ek' and Lu'um as guides for a workshop that teaches, step by step, everything needed for the club's radio-frequency activities: find a pass, point the antenna, tune in and log the contact.

## 7. Use of AI
See `06_anexo_ia.md`.

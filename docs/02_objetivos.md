# 02 · Objectives

**Version:** 1.2 (10-Dec-2026) · section names match the English UI

## 1. General objective
Give the UPY Radio Astronomy and Satellite Observation Club an online dashboard, updated every minute, that turns N2YO API data into concrete observing decisions: **what is in the sky, when to make the most of it and how to get ready**.

## 2. Big idea
> *The sky over the UPY changes every minute; this dashboard tells you when and where to look so you never miss the next opportunity.*

## 3. Specific objectives
| ID | Objective | Success indicator | Dashboard section |
|---|---|---|---|
| SO-1 | Give an immediate view of satellite activity over the UPY. | Radar with the six study satellites, count above the horizon and ISS status, refreshed every 60 s. | 1 · Now |
| SO-2 | Identify the next observing windows by activity type. | Radio and visible passes for the next 48 h on a timeline, with passes per hour. | 2 · Windows |
| SO-3 | Cut the time needed to prepare a session. | The details of the next pass (direction, elevation, duration, countdown) can be read at a glance. | 3 · Get ready |
| SO-4 | Support learning about orbital mechanics. | Altitude, period and inclination of the six satellites, compared with Kepler's law and the UPY's latitude. | 4 · Learn |
| SO-5 | Guarantee reliable, current data. | Pipeline orchestrated in Airflow, running without failures, with the last update time visible. | Cross-cutting |

## 4. Communication objectives
- **What members should know:** whether an opportunity is coming and of what type.
- **What they should feel:** urgency (the window is short) and trust in the data.
- **What they should do:** get the equipment ready (antenna or camera) and point it in the indicated direction.

## 5. Traceability
Each specific objective is met by the requirements in `01_requerimientos.md`:

| Objective | Requirements |
|---|---|
| SO-1 | FR-01, FR-02, FR-09 |
| SO-2 | FR-03, FR-04 |
| SO-3 | FR-05, FR-06, FR-07 |
| SO-4 | FR-08, FR-12 |
| SO-5 | FR-10, DR-01 to DR-09, QA-01, QA-02 |

## 6. Out of scope
- Replacing specialized tracking software (Gpredict, Orbitron).
- Forecasting weather or cloud cover.

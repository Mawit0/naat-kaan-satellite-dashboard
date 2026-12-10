# 01 · Software Requirements Specification (SRS)

**Product:** Na'at Ka'an, satellite observatory of the UPY Radio Astronomy and Satellite Observation Club
**Format:** IEEE 830-1998 (*Recommended Practice for Software Requirements Specifications*)
**Version:** 2.1 (10-Dec-2026). Version 1.0 (07-Dec) was a preliminary analysis written before exploring the API.
**Source of the requirements:** the Unit 3 make-up exam brief (hereafter, *the brief*).

| Version | Date | Change |
|---|---|---|
| 1.0 | 07-Dec-2026 | Audience, questions and initial requirements |
| 2.0 | 09-Dec-2026 | Rewritten in IEEE 830 format: use cases, diagrams, interfaces, quality attributes and traceability matrix against the brief |
| 2.1 | 10-Dec-2026 | Translated to English |

---

## 1. Introduction

### 1.1 Purpose
This document specifies what the Na'at Ka'an dashboard must do and under which constraints. It serves:
- the development team, as the basis for design and testing;
- the professor, to check that every point of the brief is covered (see the traceability matrix in §6).

### 1.2 Scope
Na'at Ka'an is an **online web dashboard**, refreshed every 60 seconds, that turns N2YO API data into observing decisions for the club: **what is in the sky, when to make the most of it and how to get ready**.

The system:
- retrieves positions, passes and orbital elements (TLE) for six study satellites, plus the count of amateur-radio objects over the UPY;
- cleans the data and stores it in a database, with ingestion orchestrated by Apache Airflow;
- presents it on a four-section narrative page (Now, Windows, Get ready, Learn) plus a live globe.

The system does **not** control antennas or rotators, manage user accounts or forecast the weather (see §2.6).

### 1.3 Definitions, acronyms and abbreviations
| Term | Definition |
|---|---|
| **N2YO** | Satellite-tracking web service; its REST API v1 is the only data source |
| **NORAD ID** | Catalog number that identifies each object in orbit |
| **TLE** | *Two-Line Element set*: two lines of text with a satellite's orbital parameters |
| **Pass** | Interval during which a satellite is above the observer's horizon |
| **Radio pass** | Pass with a maximum elevation ≥ 10°, useful for receiving signals |
| **Visible pass** | Pass during which the satellite is sunlit and the observer's sky is dark; it can be photographed |
| **Azimuth** | Direction along the horizon (0° = north, 90° = east) |
| **Elevation** | Height above the horizon (0° = horizon, 90° = zenith) |
| **Magnitude** | Apparent brightness; more negative = brighter |
| **LEO / MEO / GEO / HEO** | Low, medium, geostationary and highly elliptical orbit |
| **DAG** | *Directed Acyclic Graph*: a scheduled task workflow in Airflow |
| **Study catalog** | The six satellites the club follows (§3 of `03_arquitectura.md`). The club owns no satellites |
| **Member** | Club member, the dashboard's end user |

### 1.4 References
1. Make-up exam brief, Unit 3 (Data Visualization, UPY).
2. IEEE Std 830-1998, *Recommended Practice for Software Requirements Specifications*.
3. N2YO API documentation: https://www.n2yo.com/api/
4. Project documents: `02_objetivos.md`, `03_arquitectura.md`, `04_diseno.md`, `05_memoria.md`, `06_anexo_ia.md`.

### 1.5 Document overview
- §2 describes the product, its users and its constraints.
- §3 lists the specific requirements: interfaces, functions and quality attributes.
- §4 models the use cases.
- §5 shows the main flows.
- §6 maps each point of the brief to a requirement and its evidence.
- §7 defines the acceptance criteria.

---

## 2. Overall description

### 2.1 Product perspective
It is a new, standalone product. Today members check pass predictions on scattered sites (N2YO, Heavens-Above, Gpredict) and plan sessions by hand. Na'at Ka'an brings that information together in one place, for one observer: the UPY (Ucú, Yucatán; 21.03° N, 89.75° W).

```mermaid
flowchart LR
    N2YO[(N2YO API)] --> ING[Ingestion<br/>Apache Airflow]
    ING --> DB[(PostgreSQL)]
    DB --> WEB[Web dashboard<br/>Shiny for Python]
    WEB --> S([Club member])
    WEB --> P([Professor / evaluator])
```

### 2.2 Product functions
| Section | Question it answers | Main functions |
|---|---|---|
| Home (globe) | Where are the satellites relative to the UPY? | Live globe, UPY coverage, next pass |
| 1 · Now | What is above us right now? | Sky radar, count above the horizon, ISS status, orbit regime |
| 2 · Windows | When is my next opportunity? | 48 h timeline, passes per hour, filters |
| 3 · Get ready | Where do I point, how high and with what? | Pass selection, sky track, minute-by-minute elevation, countdown, frequencies |
| 4 · Learn | Why do they pass when they do? | Kepler's law, latitude bands, glossary |

### 2.3 User characteristics
| Profile | Experience | Main need | Deciding data |
|---|---|---|---|
| **Radio amateur** | Medium to high in radio; knows frequencies and modes | Receive signals or make contacts | Pass window, maximum elevation, rise and set azimuth, frequency, Doppler |
| **Sky photographer** | Medium in photography; low in orbital mechanics | Capture the ISS or other bright satellites | Visible passes, magnitude, duration, direction |
| **Learner / new member** | Low | Understand what they see and why | Altitude, period, inclination, glossary |
| **Professor (evaluator)** | High | Browse the dashboard from home and check the requirements | Public URL, current data |

Typical use is **at night, outdoors and on a phone**, right before an observing session.

### 2.4 Constraints
| ID | Constraint | Origin |
|---|---|---|
| C-01 | The dashboard is built with **Shiny** (Posit's Shiny for Python is used) | Brief |
| C-02 | Workflow orchestration uses **Apache Airflow** | Brief |
| C-03 | Visualizations refresh **every 60 seconds** | Brief |
| C-04 | A map with dots is **not** used as a visualization | Brief |
| C-05 | Single data source: the N2YO API, with a free licence (registration required) and hourly call limits | Brief and N2YO |
| C-06 | The dashboard must be reachable **online**, not only locally | Brief (Development criterion) |
| C-07 | Delivery: 10-Dec-2026, 17:00. Presentation: 11-Dec-2026, 14:00 (Teams) | Brief |
| C-08 | The API key must not be in the repository | Security best practice |

### 2.5 Assumptions and dependencies
- The N2YO API is available and keeps its response format.
- The server hosting the system (currently a Docker machine published through a Cloudflare tunnel) stays on during the evaluation.
- N2YO doesn't report each satellite's operational status (whether it transmits); this was checked separately in SatNOGS on 07-Dec-2026.
- N2YO's predictions are taken as ground truth; the system doesn't correct them.

### 2.6 Out of scope
- Antenna or rotator control.
- User accounts or per-member personalization.
- Long-term history and trend analysis.
- Weather or cloud-cover forecasting.
- Replacing specialized tracking software (Gpredict, Orbitron).

---

## 3. Specific requirements

Priority: **H** = mandatory (required by the brief, or a key question can't be answered without it), **M** = important, **L** = nice to have.

### 3.1 External interfaces

| ID | Type | Requirement |
|---|---|---|
| EI-01 | User | Single scrolling web page, usable from a modern desktop or mobile browser, with nothing to install |
| EI-02 | User | Dark theme suitable for night use outdoors (no glare, doesn't ruin the eye's dark adaptation) |
| EI-03 | Software | Uses the N2YO REST API v1 over HTTPS, with the `tle`, `positions`, `above`, `radiopasses` and `visualpasses` endpoints |
| EI-04 | Software | PostgreSQL database shared by ingestion (read and write) and the dashboard (read only) |
| EI-05 | Communications | The dashboard is served over HTTP on a single public port; Airflow and PostgreSQL are not reachable from outside the server |
| EI-06 | Hardware | No special hardware; members use their own radio or camera equipment outside the system |

### 3.2 Functional requirements

| ID | Requirement | Priority | Section |
|---|---|---|---|
| FR-01 | Show how many amateur-radio objects (N2YO category 18) are above the UPY's horizon | H | Now |
| FR-02 | Show the current position (azimuth and elevation) of the six study satellites on a sky radar, marking the ones that are sunlit | H | Now |
| FR-03 | List radio and visible passes for the next 48 h on a timeline, with a different colour per activity | H | Windows |
| FR-04 | Let users filter passes by activity (radio / photo) and by satellite | M | Windows |
| FR-05 | For the pass the member chooses, show: rise direction, highest point and set; maximum elevation; duration and countdown | H | Get ready |
| FR-06 | Show the pass's track across the sky and its minute-by-minute elevation, with the useful 10° threshold | H | Get ready |
| FR-07 | Show the downlink frequency, mode and maximum Doppler shift (radio), or the brightness and an exposure tip (photo) | M | Get ready |
| FR-08 | Show the orbital parameters derived from the TLE (altitude, period, inclination) in a comparative format | H | Learn |
| FR-09 | Show on a live globe the position and orbit of the six satellites relative to the UPY, with the UPY's coordinates | M | Home |
| FR-10 | Always show the time of the data and warn if it is more than 2 minutes old | H | Top bar |
| FR-11 | Open each section with a one-sentence takeaway, told by a mascot | M | All |
| FR-12 | Show fun facts computed from the real data (e.g. elevation in "fists", sunrises per day) | L | All |
| FR-13 | Offer a guided tour on the first visit, repeatable from the top bar | L | All |
| FR-14 | Infer whether AO-91 is probably operating (sunlit = probably yes) and present it as an inference | L | Now, Get ready |

### 3.3 Data ingestion requirements

| ID | Requirement | Priority |
|---|---|---|
| DR-01 | Query positions and objects over the UPY **every minute** | H |
| DR-02 | Query TLEs and radio and visible passes **every hour** | H |
| DR-03 | Convert Unix times to UTC when storing and to Mérida time when displaying | H |
| DR-04 | Handle the API's special values (`mag = 100000` → null; missing `passes` key → empty list) | H |
| DR-05 | Compute the duration of radio passes (`end − start`), which the API doesn't include | H |
| DR-06 | Compute each pass's track every 10 s from the TLE | M |
| DR-07 | Store each load in a single transaction, so a failure never leaves half-written data | H |
| DR-08 | Log every API call and its transaction counter | M |
| DR-09 | Delete data past its retention period (daily) | M |

### 3.4 Performance requirements

| ID | Requirement |
|---|---|
| PR-01 | Visualizations refresh every **60 s** without reloading the page |
| PR-02 | API usage stays within N2YO's limits and **does not depend on the number of visitors** (the dashboard never calls the API) |
| PR-03 | Displayed data is less than 2 minutes old during normal operation |
| PR-04 | Refreshes cause no full-page flicker: only what changed is updated |

### 3.5 Design constraints
| ID | Constraint |
|---|---|
| DC-01 | Palette, typography and charts consistent with the audience (space and radio hobbyists) and with night use (`04_diseno.md` §5–§6) |
| DC-02 | Radio and photo colours distinguishable with colour blindness (ΔE ≥ 8, validated) |
| DC-03 | Storytelling structure: context → opportunity → action → learning |
| DC-04 | Settings that may be requested during the presentation (refresh, colours, horizon, catalog) are centralized in `app/config.py` and the `satellites` table |

### 3.6 Quality attributes

| ID | Attribute | Requirement |
|---|---|---|
| QA-01 | Availability | The dashboard is online during the evaluation period; containers restart on their own if they fail (`restart: always`) |
| QA-02 | Reliability | Airflow tasks retry automatically; an API failure doesn't erase the last valid data |
| QA-03 | Security | The API key and passwords live only in `.env` (outside the repository); the dashboard uses a read-only database user |
| QA-04 | Maintainability | Modular code (one Shiny module per section), with docstrings and automated tests for data cleaning |
| QA-05 | Portability | The whole system starts with a single command (`docker compose up -d --build`) on any machine with Docker |
| QA-06 | Usability | Responsive design: readable on a phone (≤ 900 px) without horizontal scrolling |
| QA-07 | Accessibility | Meaning never depends on colour alone; animations are disabled with "reduce motion" |

---

## 4. Use cases

### 4.1 Use case diagram

```mermaid
flowchart LR
    R(["👤 Radio amateur"])
    F(["👤 Photographer"])
    A(["👤 Learner"])
    T(["⏱ Airflow<br/>(system actor)"])

    subgraph SYS["Na'at Ka'an system"]
        UC1((UC-01<br/>Check the current sky))
        UC2((UC-02<br/>Find the next window))
        UC3((UC-03<br/>Prepare for a pass))
        UC4((UC-04<br/>Learn orbital mechanics))
        UC5((UC-05<br/>Update the data))
    end

    R --- UC1
    R --- UC2
    R --- UC3
    F --- UC1
    F --- UC2
    F --- UC3
    A --- UC1
    A --- UC4
    T --- UC5
    UC2 -. «include» .-> UC1
    UC3 -. «extend» .-> UC2
```

### 4.2 Use case specifications

**UC-01 · Check the current sky**
| Field | Description |
|---|---|
| Actors | Radio amateur, photographer, learner |
| Precondition | Ingestion ran within the last 2 minutes |
| Main flow | 1. The member opens the URL. 2. They see the globe with the six satellites and the UPY's coverage. 3. They scroll to *Now*. 4. The radar shows which satellites are above the horizon and when each of the others arrives |
| Alternate flow | 2a. If the data is more than 2 min old, the top bar shows "Stale" with the time of the last data |
| Postcondition | The member knows whether anything is over the UPY and what their next opportunity is |
| Requirements | FR-01, FR-02, FR-09, FR-10 |

**UC-02 · Find the next window**
| Field | Description |
|---|---|
| Actors | Radio amateur, photographer |
| Main flow | 1. The member goes to *Windows*. 2. They filter by activity (radio or photo) and, optionally, by satellite. 3. The timeline and the narrator's sentence update with the filtered passes |
| Alternate flow | 2a. If no passes match the filters, a message is shown instead of an empty chart |
| Postcondition | The member chooses which pass to use |
| Requirements | FR-03, FR-04, FR-11 |

**UC-03 · Prepare for a pass**
| Field | Description |
|---|---|
| Actors | Radio amateur, photographer |
| Precondition | There is at least one upcoming pass |
| Main flow | 1. The member goes to *Get ready* and picks a pass. 2. They see where to look, how high it will rise (in degrees and in "fists") and what they will hear or see. 3. They check the track and the minute-by-minute elevation. 4. They use the countdown to head out on time |
| Alternate flow | 1a. If the 10 s track hasn't been computed yet, an approximate 3-point track is drawn and a notice is shown |
| Postcondition | The member knows where to point the antenna or camera and how much time they have |
| Requirements | FR-05, FR-06, FR-07, FR-14 |

**UC-04 · Learn orbital mechanics**
| Field | Description |
|---|---|
| Actors | Learner |
| Main flow | 1. The learner goes to *Learn*. 2. They see that the six satellites fall on Kepler's curve (higher = slower). 3. They see which satellites reach the UPY's latitude given their inclination. 4. They open the glossary if they need a term |
| Requirements | FR-08, FR-12 |

**UC-05 · Update the data** (system actor)
| Field | Description |
|---|---|
| Actor | Airflow (task scheduler) |
| Main flow | Every minute: positions and objects over the UPY. Every hour: TLEs, passes and tracks. Every day: purge of old data |
| Alternate flow | If the API returns an error, the task fails without writing and Airflow retries it |
| Requirements | DR-01 to DR-09, PR-02 |

---

## 5. Main flows

### 5.1 Data ingestion (UC-05)

```mermaid
flowchart TD
    A([Airflow triggers the DAG]) --> B{Which DAG?}
    B -->|every minute| C[positions × 6 satellites<br/>+ above category 18]
    B -->|every hour| D[TLE × 6<br/>+ radiopasses + visualpasses]
    B -->|every day| M[Purge expired data]
    C --> E{Did the API respond<br/>without error?}
    D --> E
    E -->|no| F[The task fails<br/>without writing anything] --> G[Airflow retries]
    G --> E
    E -->|yes| H[Clean: Unix → UTC,<br/>sentinels → null,<br/>radio duration]
    H --> I[(Store in PostgreSQL<br/>in a single transaction)]
    I --> J[Log the call<br/>in api_log]
    D -.-> K[Compute tracks<br/>every 10 s with skyfield] --> I
```

### 5.2 Dashboard refresh (PR-01)

```mermaid
sequenceDiagram
    autonumber
    participant S as Member (browser)
    participant P as Shiny dashboard
    participant DB as PostgreSQL
    S->>P: Opens the URL
    P->>DB: Read-only queries
    DB-->>P: Clean data
    P-->>S: Page with charts
    loop every 60 s
        P->>P: The timer invalidates the outputs
        P->>DB: Queries again
        DB-->>P: New data
        P-->>S: Only the outputs that changed (smooth transition)
    end
```

### 5.3 Member journey (storytelling)

```mermaid
flowchart LR
    H["Home<br/>The sky over the UPY<br/>changes every minute"] --> N["1 · Now<br/>Context:<br/>what's up there now?"]
    N --> W["2 · Windows<br/>Tension:<br/>windows are short"]
    W --> G["3 · Get ready<br/>Action:<br/>point here, at this time"]
    G --> L["4 · Learn<br/>Closure:<br/>why it passes when it does"]
```

---

## 6. Traceability matrix against the brief

| # | Point of the brief | Requirement | How it is met | Evidence | Status |
|---|---|---|---|---|---|
| B-01 | Dynamic **Shiny** dashboard with N2YO API data | C-01, EI-03 | Shiny for Python; ingestion uses 5 N2YO endpoints | `app/`, `airflow/dags/satpanel/n2yo.py` | ✅ |
| B-02 | Audience: UPY Radio Astronomy and Satellite Observation Club (radio, photography, tracking, learning) | §2.3 | One user profile and one section per club activity | This document, §2.2–2.3 | ✅ |
| B-03 | Narrative structure following **storytelling** best practices | DC-03, FR-11 | Big idea + four acts; each section opens with its takeaway, told by a mascot | `04_diseno.md` §1; §5.3 of this document | ✅ |
| B-04 | Charts, palette and fonts **consistent with the audience** | DC-01, DC-02 | Night-time space-console theme, colour-blind-safe palette, technical typefaces | `04_diseno.md` §5–§7, §12 | ✅ |
| B-05 | Refresh **every 60 s** | C-03, PR-01, DR-01 | `REFRESH_S = 60` in the dashboard and the `n2yo_realtime` DAG every minute | `app/config.py`, `airflow/dags/dag_realtime.py` | ✅ |
| B-06 | Architecture with **Airflow** | C-02 | 3 DAGs (every minute, hourly, daily) | `airflow/dags/`; `03_arquitectura.md` §6 | ✅ |
| B-07 | Documentation: requirements analysis | — | This document | `01_requerimientos.md` | ✅ |
| B-08 | Documentation: objectives | — | General objective, big idea, specific objectives with indicators | `02_objetivos.md` | ✅ |
| B-09 | Documentation: data handling and architecture | — | Components, data model, cleaning, DAGs, call budget, deployment | `03_arquitectura.md` | ✅ |
| B-10 | Documentation: retrospective | — | Timeline, evaluated decisions, changes of course, data issues, what we would do differently | `05_memoria.md` | ✅ |
| B-11 | **Not** a map with dots | C-04 | Positions are shown in observer coordinates (radar, polar sky). The globe shows six satellites with their tracks and answers a specific question | `04_diseno.md` §4 | ✅ (the globe is explicitly justified) |
| B-12 | AI used only in the allowed phases | — | AI use is documented in the appendix | `06_anexo_ia.md` | ⚠️ see appendix |
| B-13 | Screenshot or link of the AI conversation, prompts and how it helped | — | Appendix with the real prompts and screenshots of the changes they produced | `06_anexo_ia.md` | ✅ |
| B-14 | **Code** delivery | — | GitHub repository | README | ✅ |
| B-15 | **Online** access, not local | C-06, QA-01 | Docker server published through a Cloudflare tunnel | URL in the README | ✅ (depends on the server staying on) |
| B-16 | Presentation: content, architecture and a **live change** | DC-04, QA-04 | Settings centralized in `app/config.py` | `05_memoria.md` | ⏳ rehearsal pending |

---

## 7. Acceptance criteria
1. The professor opens the public URL from home and sees data less than 2 minutes old (FR-10, PR-03).
2. Each question in §2.2 is answered in an identifiable section of the dashboard.
3. The three Airflow DAGs run without failures during the evaluation period.
4. The automated tests pass: `uv run pytest`.
5. The dashboard reads without horizontal scrolling on a phone (QA-06).
6. No visualization is a map with dots (C-04).

# 03 · Data handling and architecture

**Version:** 2.1 (10-Dec-2026) · based on the API exploration (`scripts/explore_api.py`). Version 2.0 documents the real production architecture (§10) and the Na'at Ka'an dashboard.

## 1. Overview

```mermaid
flowchart LR
    N2YO[(N2YO API)] -->|HTTPS + API key| AF
    subgraph HOST["Server · Docker Compose"]
        AF[Airflow 3<br/>3 DAGs] -->|extract → clean → load| PG[(PostgreSQL 16)]
        PG -->|read only, every 60 s| SH[Shiny for Python dashboard<br/>:8000]
        CF[cloudflared] -->|localhost:8000| SH
    end
    CF <-->|encrypted outbound tunnel| EDGE[Cloudflare network<br/>public HTTPS URL]
    EDGE -->|HTTPS| U[Club members / professor]
```

| Component | Role | Technology |
|---|---|---|
| Source | Orbital predictions, positions and TLEs | N2YO REST API v1 |
| Orchestration | Schedules, retries and logs ingestion | Apache Airflow 3 (LocalExecutor) |
| Storage | Clean data ready to chart; also Airflow's metadata database | PostgreSQL 16 |
| Presentation | Narrative dashboard with a 60 s refresh | Shiny for Python + Plotly; live globe with d3 (browser) and positions computed with skyfield |
| Deployment | The whole system with one command | Docker Compose (`docker compose up -d --build`) |
| Publishing | Public URL for the dashboard only | Cloudflare tunnel (`cloudflared`) to port 8000 |

**Principle:** the Shiny app **never calls the API**. It only reads the database. API usage is therefore fixed and predictable, no matter how many people open the dashboard, and the key exists only in the Airflow container.

## 2. API exploration findings

| Endpoint | What it returns | Implication |
|---|---|---|
| `tle/{id}` | Two TLE lines | Basis for computing orbital parameters and tracks |
| `positions/{id}/{obs}/{s}` | One point per second (max. 300): azimuth, elevation, lat/lng, altitude, `eclipsed` | Current position and illumination state |
| `above/{obs}/{radius}/{cat}` | List of objects with lat/lng/altitude (**no azimuth or elevation**) | Altitude is used to classify the orbit regime, not for a map |
| `radiopasses/...` | Start, maximum and end (UTC, azimuth, max. elevation) | Duration = `endUTC − startUTC` (not in the response) |
| `visualpasses/...` | The same + `mag` (brightness) and `duration` | Key data for photography |

Other observations:
- All times come as **Unix UTC** and are converted to `America/Merida` only in the presentation layer.
- `transactionscount` is **per endpoint** and counts the calls made before the current one.
- Category 0 ("all") returns more than 3,000 objects, mostly space debris. **Category 18 (amateur radio)** is used.
- **N2YO doesn't report whether a satellite transmits.** Operational status was checked separately in SatNOGS (section 3).

## 3. Study catalog
The club **owns no** satellites: these are the six it studies and follows, chosen because they are active (or photographable) and pass over the UPY.

| NORAD | Satellite | Activity | Downlink (MHz) | Uplink (MHz) | Mode | Level | Status |
|---|---|---|---|---|---|---|---|
| 25544 | ISS | Radio + Photo | 145.800 | 145.200 / 144.490 | FM voice, SSTV | Basic | Active |
| 27607 | SO-50 | Radio | 436.795 | 145.850 (67 Hz tone) | FM voice | Basic | Active |
| 43017 | AO-91 | Radio | 145.960 | 435.250 | FM voice | Basic | Intermittent: only in sunlight |
| 44909 | RS-44 | Radio | 435.610 | 145.935 | Linear transponder USB/CW | Advanced | Active |
| 48274 | Tiangong | Photo | — | — | — | — | — |
| 20580 | Hubble | Photo | — | — | — | — | — |

**Source of status and frequencies:** SatNOGS DB and SatNOGS Network (observations with a confirmed signal), checked on 07-Dec-2026.

**AO-91 rule:** if `eclipsed = false` in its latest position, the dashboard shows *"sunlit: probably operating"*; if `true`, it shows *"in shadow: probably off"*. It is an inference and is presented as such.

## 4. Data model

All timestamps are stored as `timestamptz` in UTC.

| Table | Primary key | Main columns | Retention |
|---|---|---|---|
| `satellites` | `norad_id` | `name`, `activities`, `downlink_mhz`, `uplink_mhz`, `mode`, `level`, `status_note` | Permanent |
| `positions` | `norad_id, ts` | `azimuth`, `elevation`, `sat_alt_km`, `eclipsed` | 24 h |
| `above_snapshot` | `fetched_at, norad_id` | `name`, `launch_date`, `sat_alt_km`, `orbit_class` | 24 h |
| `passes` | `norad_id, kind, start_ts` | `max_ts`, `end_ts`, `start_az`, `max_az`, `end_az`, `max_el`, `mag`, `duration_s` | Until 1 day after it ends |
| `pass_track` | `norad_id, kind, start_ts, ts` | `azimuth`, `elevation` | Same as `passes` |
| `tle` | `norad_id, fetched_at` | `line1`, `line2`, `inclination_deg`, `period_min`, `mean_alt_km` | Latest per satellite |
| `api_log` | `id` | `called_at`, `endpoint`, `norad_id`, `transactions_count` | 7 days |

`kind` ∈ {`radio`, `visual`}. `orbit_class` ∈ {`LEO`, `MEO`, `GEO`, `HEO`}, by altitude.

## 5. Transformations (cleaning)

| Step | Rule | Reason |
|---|---|---|
| Times | Unix → `timestamptz` UTC | Correct comparison and time zone |
| Radio pass duration | `end_ts − start_ts` | The endpoint doesn't include it |
| Duplicates | Each query **replaces passes that haven't started yet**; passes in progress are kept | N2YO may shift the start time by a few seconds between queries: an upsert on `start_ts` would duplicate passes |
| Unknown brightness | `mag = 100000` → null | It is N2YO's sentinel value; charting it would distort the scale |
| No passes | Missing `passes` key → empty list | The API omits the key instead of sending an empty list |
| Visible pass duration | The API's `duration` is kept | It measures only the visible stretch, not `end − start` |
| Orbit regime | LEO < 2,000 km ≤ MEO < 35,586 ≤ GEO ≤ 35,986 < HEO | Lets us use `above` without drawing a map |
| Orbital parameters | Inclination and mean motion read from the TLE; period = 1440 / n; mean altitude from Kepler's 3rd law | "Learn" section |
| Track of each pass | TLE propagation (SGP4, `skyfield` library) every 10 s between start and end | `radiopasses` gives only 3 points; pointing an antenna needs the full curve |
| Positions | A 60 s window is requested per call | Covers exactly one DAG cycle without piling up extra rows |
| Response with `error` | The task fails and Airflow retries it | No partial data is stored |

**Track validation:** for a real ISS pass (07-Dec-2026), `skyfield` gave a maximum elevation of 82.77° versus N2YO's 82.76°, and rise and set azimuths within 0.01° (automated test in `tests/test_transform.py`).

## 6. Airflow DAGs

| DAG | Schedule | Tasks | Policy |
|---|---|---|---|
| `n2yo_realtime` | Every minute (`* * * * *`) | `ingest_positions`, `ingest_above` (in parallel) | `max_active_runs=1`, `catchup=False`, 1 retry after 10 s, 40 s timeout per task |
| `n2yo_passes` | Hourly (minute 5) | [`ingest_tle`, `ingest_passes`] → `compute_tracks` | 2 retries after 2 min |
| `satpanel_maintenance` | Daily, 06:00 UTC | `purge_old_rows` | 2 retries after 5 min |

- Each task runs *extract → clean → load* for its source inside **a single transaction**: if a call fails, nothing is left half-written and the retry is safe.
- Every task logs each call in `api_log`.
- The TLE is downloaded **every hour, right before computing the tracks**. That way `compute_tracks` always has a recent TLE, even on first start. It was originally planned once a day, which left the first day without tracks.

## 7. Call budget (6 satellites)

| Endpoint | Calls per hour | Hourly limit | Usage |
|---|---|---|---|
| `positions` | 6 × 60 = 360 | 1000 | 36 % |
| `above` | 60 | 100 | 60 % |
| `radiopasses` | 4 (radio satellites) | 100 | 4 % |
| `visualpasses` | 3 (photo satellites) | 100 | 3 % |
| `tle` | 6 | 1000 | < 1 % |

The headroom allows up to 10 more satellites in `positions`. `above` is the bottleneck: more than one category per minute **cannot** be queried.

## 8. Security and operations
- The API key exists only in `.env`, outside version control, and is injected only into the Airflow container.
- The app connects to the database with a **read-only** user.
- The Airflow UI and PostgreSQL listen only on the server's `127.0.0.1`: they are not reachable from the internet. The tunnel publishes only the dashboard's port 8000.
- The Cloudflare tunnel is an **outbound** connection: no router ports are opened, the server's IP is not exposed, and Cloudflare terminates HTTPS.
- `api_log` makes it possible to show that usage stays within the limits.

## 9. Decisions and discarded alternatives
| Decision | Discarded alternative | Reason |
|---|---|---|
| The whole system in a single Docker Compose | Local Airflow + Shiny on shinyapps.io | The dashboard and ingestion must live together; shinyapps.io can't reach the local database |
| Own server + Cloudflare tunnel | VM on AWS, Google Cloud or Azure | All three accounts failed verification (see `05_memoria.md` §4). The same Compose runs on a VM unchanged (§10.3) |
| Shiny reads from the database | Shiny calls the API | Usage would grow with every user and exhaust the limit |
| Tracks with `skyfield` | Only the 3 points from `radiopasses` | A 3-point curve is useless for pointing an antenna |
| Category 18 in `above` | Category 0 | Category 0 is mostly space debris and adds nothing for the club |

## 10. Production architecture

### 10.1 Running components
| Container | Image | Role | Port |
|---|---|---|---|
| `postgres` | `postgres:16` | Dashboard data (`satpanel`) and Airflow metadata (`airflow`) | `127.0.0.1:5433` (server only) |
| `airflow-init` | `satpanel-airflow:3.4.0` | Migrates the Airflow database and creates the admin user; exits after startup | — |
| `airflow-apiserver` | `satpanel-airflow:3.4.0` | Airflow UI and execution API | `127.0.0.1:8080` (server only) |
| `airflow-scheduler` | `satpanel-airflow:3.4.0` | Triggers the DAGs and runs the tasks (LocalExecutor) | — |
| `airflow-dag-processor` | `satpanel-airflow:3.4.0` | Parses and validates the DAG files | — |
| `dashboard` | `python:3.12-slim` + uv | Shiny dashboard (`shiny run app/app.py`) | `8000` (published by the tunnel) |
| `cloudflared` (outside Compose) | Cloudflare binary | Outbound tunnel to the Cloudflare network | — |

Database roles (`sql/00_roles.sh`): `airflow` writes; `dashboard` **only reads**.

### 10.2 Request flow
1. The professor opens the URL `https://…trycloudflare.com`.
2. Cloudflare receives the HTTPS request and forwards it through the tunnel the server already opened.
3. `cloudflared` delivers it to `localhost:8000`, where Shiny responds.
4. Shiny opens a WebSocket through the same tunnel and, every 60 s, queries PostgreSQL again and sends only what changed. Charts travel as plain Plotly HTML; the plotly.js library loads once from a CDN.

### 10.3 Deploying on another machine or in the cloud
The system doesn't depend on this machine: any server with Docker works (Linux VM on AWS EC2, Google Compute Engine, Azure VM, DigitalOcean).
1. Install Docker and clone the repository.
2. Create `.env` from `.env.example`.
3. `docker compose up -d --build`.
4. Publish port 8000 in one of two ways: the same Cloudflare tunnel, or by opening port 8000 in the VM's firewall (ideally behind an HTTPS proxy).

### 10.4 Known limitations
| Limitation | Impact | Mitigation |
|---|---|---|
| The current server is a personal computer | If it shuts down or sleeps, the dashboard stops responding | `caffeinate` prevents idle sleep; keep the lid open and plugged in; set Docker Desktop to open at login |
| The quick-tunnel URL is temporary | It changes if `cloudflared` restarts or Cloudflare drops the tunnel after a network outage | It is updated in the README; a named tunnel with its own domain would make it permanent |
| A single instance | No high availability | Enough for the club and the evaluation; containers restart on their own |

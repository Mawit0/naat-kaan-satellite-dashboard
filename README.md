<div align="center">

<img src="app/www/img/logo-caracol.svg" alt="Na'at Ka'an logo: El Caracol at Chichén Itzá with an orbit and a satellite" width="140">

# Na'at Ka'an

**Satellite observatory of the UPY Radio Astronomy and Satellite Observation Club**

*Na'at Ka'an* means "understanding the sky" in Yucatec Maya.

[![Live dashboard](https://img.shields.io/badge/dashboard-live-10B981)](https://lauren-habits-cds-trigger.trycloudflare.com)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Shiny](https://img.shields.io/badge/Shiny%20for%20Python-1.9-75AADB)
![Airflow](https://img.shields.io/badge/Apache%20Airflow-3.4-017CEE?logo=apacheairflow&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker%20Compose-2496ED?logo=docker&logoColor=white)

**[Open the live dashboard →](https://lauren-habits-cds-trigger.trycloudflare.com)**

<img src="docs/img/hero.jpg" alt="Dashboard home: live Earth globe with the six study satellites and the UPY marked in Yucatán" width="900">

</div>

---

## Contents
- [What it is](#what-it-is)
- [Who it is for](#who-it-is-for)
- [What it does](#what-it-does)
- [Requirements](#requirements)
- [Technologies](#technologies)
- [Architecture](#architecture)
- [Repository structure](#repository-structure)
- [Local deployment](#local-deployment)
- [Cloud deployment](#cloud-deployment)
- [Configuration](#configuration)
- [Tests](#tests)
- [Documentation](#documentation)
- [Credits](#credits)

## What it is
Na'at Ka'an is a web dashboard that refreshes every 60 seconds. It turns data from the [N2YO](https://www.n2yo.com/api/) API into concrete observing decisions from the UPY (Ucú, Yucatán; 21.03° N, 89.75° W): **what is in the sky, when to make the most of it and how to get ready**.

> *The sky over the UPY changes every minute; this dashboard tells you when and where to look so you never miss the next opportunity.*

The dashboard follows six satellites the club studies: ISS, SO-50, AO-91, RS-44, Tiangong and Hubble. The club owns none of them.

## Who it is for
For the members of the **UPY Radio Astronomy and Satellite Observation Club**, who combine radio, photography and learning about space:

| Profile | What they look for in the dashboard |
|---|---|
| Radio amateur | When a satellite passes, where to point the antenna, which frequency to listen on and how much Doppler shift to expect |
| Sky photographer | Which passes are visible to the naked eye, how bright they are and how long they last |
| Learner | Why satellites pass when they do: altitude, period and inclination |

It is designed to be used **at night and on a phone**: dark theme and responsive layout.

## What it does
The page tells a story in four acts, and each one opens with its takeaway told by a narrator mascot with a Maya name: Xook, Ek' and Lu'um.

| Section | Question | Visualizations |
|---|---|---|
| **Home** | Where are they relative to the UPY? | Live globe with orbits, UPY coverage and next pass |
| **01 · Now** | What is above us right now? | Sky radar (real azimuth and elevation), ISS status, orbit regime |
| **02 · Windows** | When is my next opportunity? | Passes per hour and a 48 h timeline, with filters by activity and satellite |
| **03 · Get ready** | Where do I point, how high and with what? | Sky track, minute-by-minute elevation, countdown, frequencies and Doppler |
| **04 · Learn** | Why do they pass when they do? | Kepler's law (altitude vs. period), latitude bands, glossary |

<div align="center"><img src="docs/img/now.jpg" alt="Now section: sky radar with the six satellites and status readouts" width="900"></div>

The dashboard also:
- warns when the data is more than 2 minutes old ("Live" or "Stale");
- refreshes without flicker: only what changed is updated, and figures count up to their new value;
- includes a guided tour on the first visit and animations that respect the system's "reduce motion" setting.

## Requirements
The full IEEE 830 specification is in [`docs/01_requerimientos.md`](docs/01_requerimientos.md) and, together with all the evidence, in the [PDF dossier](docs/latex/naat_kaan_srs.pdf). The brief's main requirements:

| Requirement | How it is met |
|---|---|
| Dynamic Shiny dashboard with the N2YO API | Shiny for Python; ingestion uses 5 N2YO endpoints |
| Narrative structure (storytelling) | Big idea and four acts: context → opportunity → action → learning |
| Design consistent with the audience | Night-time console, colour-blind-safe palette and technical typefaces |
| Refresh every 60 s | Dashboard refresh and an Airflow DAG every minute |
| Orchestration with Airflow | 3 DAGs: every minute, hourly and daily |
| No map with dots | Positions in observer coordinates (radar and polar sky) |
| Online access | Docker server published through a Cloudflare tunnel |

**To run it you need:**
- Docker and Docker Compose
- A free N2YO API key (sign up at [n2yo.com](https://www.n2yo.com/login/register/))
- [uv](https://docs.astral.sh/uv/), only for local development and tests

## Technologies
| Layer | Technology | Purpose |
|---|---|---|
| Data source | N2YO REST API v1 | TLEs, positions, objects over the UPY and radio and visible passes |
| Orchestration | Apache Airflow 3.4 (LocalExecutor) | Schedules, retries and logs ingestion |
| Storage | PostgreSQL 16 | Clean data and Airflow metadata |
| Orbital computation | skyfield (SGP4) | Each pass's track and the globe's positions from the TLE |
| Data | pandas, psycopg 3 | Transformation and database access |
| Dashboard | Shiny for Python | Reactive UI with a 60 s refresh |
| Charts | Plotly | Radar, timeline, polar sky, Kepler and latitude bands |
| Globe and motion | d3-geo, Canvas, JavaScript, CSS | Live globe, intro, tour and scroll animations |
| Typography | Michroma, Syne, Space Grotesk, JetBrains Mono | Brand, headlines, body text and figures |
| Containers | Docker Compose | The whole system with one command |
| Publishing | Cloudflare Tunnel (`cloudflared`) | Public HTTPS URL without opening ports |
| Tooling | uv, pytest | Reproducible dependencies and tests |

## Architecture

```mermaid
flowchart LR
    N2YO[(N2YO API)] -->|HTTPS + API key| AF
    subgraph HOST["Server · Docker Compose"]
        AF[Airflow 3<br/>3 DAGs] -->|extract → clean → load| PG[(PostgreSQL 16)]
        PG -->|read only, every 60 s| SH[Shiny dashboard<br/>:8000]
        CF[cloudflared] --> SH
    end
    CF <-->|encrypted outbound tunnel| EDGE[Cloudflare<br/>public HTTPS URL]
    EDGE --> U([Members and professor])
```

- **The dashboard never calls the API.** It only reads the database, so API usage is fixed (~430 calls per hour) no matter how many people open it, and the API key exists only in Airflow.
- **Least privilege:** Airflow writes to the database and the dashboard only reads. Airflow and PostgreSQL listen only on the server itself; the tunnel publishes only port 8000.

| DAG | Schedule | What it does |
|---|---|---|
| `n2yo_realtime` | Every minute | Positions of the 6 satellites and amateur-radio objects over the UPY |
| `n2yo_passes` | Hourly | TLEs, radio and visible passes, and each pass's track every 10 s |
| `satpanel_maintenance` | Daily | Purges data past its retention period |

Details (data model, cleaning, call budget and production) are in [`docs/03_arquitectura.md`](docs/03_arquitectura.md).

## Repository structure
```
.
├── airflow/
│   ├── Dockerfile              # Airflow 3.4 image + skyfield
│   └── dags/
│       ├── dag_realtime.py     # Every minute: positions and objects over the UPY
│       ├── dag_passes.py       # Hourly: TLEs, passes and tracks
│       ├── dag_maintenance.py  # Daily: data retention
│       └── satpanel/           # Ingestion library
│           ├── n2yo.py         #   API client
│           ├── transform.py    #   cleaning (pure functions, tested)
│           └── db.py           #   writes to PostgreSQL
├── app/
│   ├── Dockerfile              # Dashboard image (Python 3.12 + uv)
│   ├── app.py                  # Entry point: layout, top bar and refresh
│   ├── config.py               # Settings in one place: refresh, colours, fonts
│   ├── db.py                   # Read-only database access
│   ├── insights.py             # Fun facts (pure functions with a self-check)
│   ├── glyphs.py               # Custom icons
│   ├── sections/               # One Shiny module per section
│   │   └── globe.py · now.py · windows.py · prepare.py · learn.py
│   └── www/                    # Static files: CSS, JS (globe, intro, tour, motion), logo and mascots
├── sql/
│   ├── 00_roles.sh             # Roles (airflow writes, dashboard reads) and the Airflow database
│   └── 01_schema.sql           # satpanel database schema
├── scripts/
│   ├── explore_api.py          # Initial exploration of the 5 endpoints
│   └── run_app_local.sh        # Dashboard with auto-reload for development
├── tests/test_transform.py     # Cleaning tests against real N2YO responses
├── docs/                       # Project documentation (see below)
├── docker-compose.yml          # Postgres + Airflow + dashboard
├── pyproject.toml · uv.lock    # Python dependencies
└── .env.example                # Environment variable template
```

## Local deployment
```bash
# 1. Clone
git clone git@github.com:Mawit0/naat-kaan-satellite-dashboard.git
cd naat-kaan-satellite-dashboard

# 2. Configure secrets (never versioned)
cp .env.example .env
#    Fill in N2YO_API_KEY and generate each password with: openssl rand -hex 16

# 3. Start the whole system
docker compose up -d --build
```

| Service | Address | Access |
|---|---|---|
| Dashboard | http://localhost:8000 | Public only if published (see below) |
| Airflow | http://localhost:8080 (user `admin`) | This machine only |
| PostgreSQL | `localhost:5433` | This machine only |

Live data appears within a minute or two, when the first DAG runs. Passes and tracks arrive with the hourly DAG (minute 5 of every hour).

**Dashboard development** with auto-reload against the container's database:
```bash
uv sync
scripts/run_app_local.sh 8002   # http://localhost:8002
```
After changing the dashboard code, run `docker compose up -d --build dashboard` again; without `--build` the old image keeps running.

## Cloud deployment

### Current production: own server + Cloudflare Tunnel
The tunnel opens an **outbound** connection to Cloudflare: no router ports are opened, and Cloudflare serves the dashboard over HTTPS.
```bash
brew install cloudflared            # macOS; on Linux: the cloudflared package
caffeinate -dimsu cloudflared tunnel --no-autoupdate --url http://localhost:8000
# Prints the public URL https://<name>.trycloudflare.com
```
`caffeinate` (macOS) keeps the machine from sleeping. The machine must stay on, with the lid open and Docker running. If the tunnel restarts, the URL changes and must be updated in this README.

### On a VM (AWS, Google Cloud, Azure, DigitalOcean)
The same Compose runs unchanged on any Linux VM with Docker:
1. Create the VM (at least 4 GB of RAM, for Airflow) and install Docker.
2. Clone the repository, create `.env` and run `docker compose up -d --build`.
3. Publish port 8000 with the same Cloudflare tunnel, or open it in the firewall behind an HTTPS proxy.
4. For a permanent URL, use a named Cloudflare tunnel and your own domain.

## Configuration
| Variable (`.env`) | Description |
|---|---|
| `N2YO_API_KEY` | Free N2YO licence; only Airflow receives it |
| `OBSERVER_LAT`, `OBSERVER_LNG`, `OBSERVER_ALT` | Observer location (the UPY by default) |
| `POSTGRES_PASSWORD`, `AIRFLOW_DB_PASSWORD`, `DASHBOARD_DB_PASSWORD` | Database passwords |
| `AIRFLOW_ADMIN_PASSWORD`, `AIRFLOW_JWT_SECRET`, `AIRFLOW_UID` | Airflow configuration |

All dashboard settings are in [`app/config.py`](app/config.py): refresh interval (`REFRESH_S`), time zone, pass horizon (`PASS_HORIZON_H`), palette and fonts. The satellite catalog lives in the `satellites` table (`sql/01_schema.sql`).

## Tests
```bash
uv run pytest                  # data cleaning against real N2YO responses
uv run python app/insights.py  # self-check of the fun-fact calculations
```
The tests include track validation: for a real ISS pass, skyfield gave a maximum elevation of 82.77° versus N2YO's 82.76°.

## Documentation
| Document | Contents |
|---|---|
| **[Full dossier (PDF)](docs/latex/naat_kaan_srs.pdf)** | IEEE 830 SRS that condenses the whole project and its evidence; LaTeX source in `docs/latex/` |
| [01 · Requirements (IEEE 830)](docs/01_requerimientos.md) | Users, requirements, use cases, diagrams and traceability against the brief |
| [02 · Objectives](docs/02_objetivos.md) | General objective, big idea and specific objectives with indicators |
| [03 · Data architecture](docs/03_arquitectura.md) | Components, API, data model, cleaning, DAGs, budget and production |
| [04 · Design](docs/04_diseno.md) | Narrative, identity, console, palette, typography and motion |
| [05 · Retrospective](docs/05_memoria.md) | Retrospective analysis of decisions |
| [06 · AI appendix](docs/06_anexo_ia.md) | Use of AI assistants |

## Credits
- Academic project: Unit 3 make-up exam, Universidad Politécnica de Yucatán (UPY).
- Satellite data: [N2YO.com](https://www.n2yo.com/). Transmitter status: [SatNOGS](https://satnogs.org/).
- Globe coastlines: [Natural Earth](https://www.naturalearthdata.com/) (public domain).
- AI use documented in the [appendix](docs/06_anexo_ia.md).

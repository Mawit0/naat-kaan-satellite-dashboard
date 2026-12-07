-- Schema for the satpanel database. All timestamps are stored in UTC.

CREATE TABLE satellites (
    norad_id          integer PRIMARY KEY,
    name              text    NOT NULL,
    activities        text[]  NOT NULL,  -- subset of {radio, visual}
    downlink_mhz      numeric(8, 3),
    uplink_mhz        numeric(8, 3),
    mode              text,
    ctcss_hz          numeric(4, 1),
    level             text CHECK (level IN ('basico', 'avanzado')),
    status_note       text,
    status_checked_on date
);

CREATE TABLE positions (
    norad_id   integer     NOT NULL REFERENCES satellites ON DELETE CASCADE,
    ts         timestamptz NOT NULL,
    azimuth    real        NOT NULL,
    elevation  real        NOT NULL,
    sat_alt_km real        NOT NULL,
    eclipsed   boolean     NOT NULL,
    PRIMARY KEY (norad_id, ts)
);

CREATE TABLE above_snapshot (
    fetched_at  timestamptz NOT NULL,
    norad_id    integer     NOT NULL,  -- any object overhead, not only the club catalog
    name        text        NOT NULL,
    launch_date date,
    sat_alt_km  real        NOT NULL,
    orbit_class text        NOT NULL CHECK (orbit_class IN ('LEO', 'MEO', 'GEO', 'HEO')),
    PRIMARY KEY (fetched_at, norad_id)
);

CREATE TABLE passes (
    norad_id   integer     NOT NULL REFERENCES satellites ON DELETE CASCADE,
    kind       text        NOT NULL CHECK (kind IN ('radio', 'visual')),
    start_ts   timestamptz NOT NULL,
    max_ts     timestamptz NOT NULL,
    end_ts     timestamptz NOT NULL,
    start_az   real        NOT NULL,
    max_az     real        NOT NULL,
    end_az     real        NOT NULL,
    max_el     real        NOT NULL,
    mag        real,                   -- visual passes only
    duration_s integer     NOT NULL,
    fetched_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (norad_id, kind, start_ts)
);
CREATE INDEX passes_start_ts_idx ON passes (start_ts);

CREATE TABLE pass_track (
    norad_id  integer     NOT NULL,
    kind      text        NOT NULL,
    start_ts  timestamptz NOT NULL,
    ts        timestamptz NOT NULL,
    azimuth   real        NOT NULL,
    elevation real        NOT NULL,
    PRIMARY KEY (norad_id, kind, start_ts, ts),
    FOREIGN KEY (norad_id, kind, start_ts) REFERENCES passes ON DELETE CASCADE
);

CREATE TABLE tle (
    norad_id        integer     NOT NULL REFERENCES satellites ON DELETE CASCADE,
    fetched_at      timestamptz NOT NULL DEFAULT now(),
    line1           text        NOT NULL,
    line2           text        NOT NULL,
    inclination_deg real        NOT NULL,
    period_min      real        NOT NULL,
    mean_alt_km     real        NOT NULL,
    PRIMARY KEY (norad_id, fetched_at)
);

CREATE TABLE api_log (
    id                 bigserial PRIMARY KEY,
    called_at          timestamptz NOT NULL DEFAULT now(),
    endpoint           text        NOT NULL,
    norad_id           integer,
    transactions_count integer     NOT NULL
);

-- Club catalog. Status verified on SatNOGS DB/Network, 2026-12-07.
-- ISS uplink 144.490 MHz is the ARISS frequency for ITU Region 2 (Americas).
INSERT INTO satellites VALUES
    (25544, 'ISS',      '{radio,visual}', 145.800, 144.490, 'FM voz / SSTV',             NULL, 'basico',   'Activo',                                 '2026-12-07'),
    (27607, 'SO-50',    '{radio}',        436.795, 145.850, 'FM voz',                    67.0, 'basico',   'Activo',                                 '2026-12-07'),
    (43017, 'AO-91',    '{radio}',        145.960, 435.250, 'FM voz',                    NULL, 'basico',   'Intermitente: solo opera con luz solar', '2026-12-07'),
    (44909, 'RS-44',    '{radio}',        435.610, 145.935, 'Transpondedor lineal USB/CW', NULL, 'avanzado', 'Activo',                                 '2026-12-07'),
    (48274, 'Tiangong', '{visual}',       NULL,    NULL,    NULL,                        NULL, NULL,       NULL,                                     NULL),
    (20580, 'Hubble',   '{visual}',       NULL,    NULL,    NULL,                        NULL, NULL,       NULL,                                     NULL);

-- Least privilege: Airflow writes, the dashboard only reads.
GRANT CONNECT ON DATABASE satpanel TO airflow, dashboard;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO airflow;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO airflow;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO dashboard;

# 03 · Manipulación y arquitectura de datos

**Versión:** 2.0 (09-dic-2026) · basada en la exploración de la API (`scripts/explore_api.py`). La 2.0 documenta la arquitectura de producción real (§10) y el panel de la versión Na'at Ka'an.

## 1. Vista general

```mermaid
flowchart LR
    N2YO[(API N2YO)] -->|HTTPS + API key| AF
    subgraph HOST["Servidor · Docker Compose"]
        AF[Airflow 3<br/>3 DAGs] -->|extract → clean → load| PG[(PostgreSQL 16)]
        PG -->|solo lectura, cada 60 s| SH[Panel Shiny for Python<br/>:8000]
        CF[cloudflared] -->|localhost:8000| SH
    end
    CF <-->|túnel saliente cifrado| EDGE[Red de Cloudflare<br/>URL pública HTTPS]
    EDGE -->|HTTPS| U[Socios del club / profesor]
```

| Componente | Rol | Tecnología |
|---|---|---|
| Fuente | Predicciones orbitales, posiciones y TLE | API REST N2YO v1 |
| Orquestación | Programa, reintenta y registra la ingesta | Apache Airflow 3 (LocalExecutor) |
| Almacenamiento | Datos limpios listos para graficar; también es la base de metadatos de Airflow | PostgreSQL 16 |
| Presentación | Panel narrativo con refresco de 60 s | Shiny for Python + Plotly; globo en vivo con d3 (navegador) y posiciones calculadas con skyfield |
| Despliegue | Todo el sistema con un comando | Docker Compose (`docker compose up -d --build`) |
| Publicación | URL pública solo para el panel | Túnel de Cloudflare (`cloudflared`) hacia el puerto 8000 |

**Principio:** la app Shiny **nunca llama a la API**. Solo lee la base. Así el consumo de la API es fijo y predecible, sin importar cuántas personas abran el panel, y la key solo existe en el contenedor de Airflow.

## 2. Hallazgos de la exploración de la API

| Endpoint | Qué devuelve | Implicación |
|---|---|---|
| `tle/{id}` | Dos líneas TLE | Base para calcular parámetros orbitales y trayectorias |
| `positions/{id}/{obs}/{s}` | Un punto por segundo (máx. 300): azimut, elevación, lat/lng, altitud, `eclipsed` | Posición actual y estado de iluminación |
| `above/{obs}/{radio}/{cat}` | Lista de objetos con lat/lng/altitud (**sin azimut ni elevación**) | Se usa la altitud para clasificar el régimen orbital, no para un mapa |
| `radiopasses/...` | Inicio, máximo y fin (UTC, azimut, elevación máx.) | Duración = `endUTC − startUTC` (no viene en la respuesta) |
| `visualpasses/...` | Lo mismo + `mag` (brillo) y `duration` | Datos clave para fotografía |

Otras observaciones:
- Todos los tiempos vienen en **Unix UTC** y se convierten a `America/Merida` solo en la capa de presentación.
- `transactionscount` es **por endpoint** y cuenta las llamadas previas a la actual.
- La categoría 0 ("todos") devuelve más de 3000 objetos, en su mayoría basura espacial. Se usa la **categoría 18 (radioaficionado)**.
- **N2YO no informa si un satélite transmite.** El estado operativo se verificó por separado en SatNOGS (sección 3).

## 3. Catálogo de estudio
El club **no es dueño** de ningún satélite: estos son los seis que estudia y sigue, elegidos por estar activos (o ser fotografiables) y pasar sobre la UPY.


| NORAD | Satélite | Actividad | Bajada (MHz) | Subida (MHz) | Modo | Nivel | Estado |
|---|---|---|---|---|---|---|---|
| 25544 | ISS | Radio + Foto | 145.800 | 145.200 / 144.490 | FM voz, SSTV | Básico | Activo |
| 27607 | SO-50 | Radio | 436.795 | 145.850 (tono 67 Hz) | FM voz | Básico | Activo |
| 43017 | AO-91 | Radio | 145.960 | 435.250 | FM voz | Básico | Intermitente: solo con luz solar |
| 44909 | RS-44 | Radio | 435.610 | 145.935 | Transpondedor lineal USB/CW | Avanzado | Activo |
| 48274 | Tiangong | Foto | — | — | — | — | — |
| 20580 | Hubble | Foto | — | — | — | — | — |

**Fuente del estado y las frecuencias:** SatNOGS DB y SatNOGS Network (observaciones con señal confirmada), consultados el 07-dic-2026.

**Regla para AO-91:** si `eclipsed = false` en su posición más reciente, el panel muestra *"iluminado: probablemente operable"*; si es `true`, muestra *"en sombra: probablemente apagado"*. Es una inferencia y se presenta como tal.

## 4. Modelo de datos

Todas las marcas de tiempo se guardan como `timestamptz` en UTC.

| Tabla | Clave primaria | Columnas principales | Retención |
|---|---|---|---|
| `satellites` | `norad_id` | `name`, `activities`, `downlink_mhz`, `uplink_mhz`, `mode`, `level`, `status_note` | Permanente |
| `positions` | `norad_id, ts` | `azimuth`, `elevation`, `sat_alt_km`, `eclipsed` | 24 h |
| `above_snapshot` | `fetched_at, norad_id` | `name`, `launch_date`, `sat_alt_km`, `orbit_class` | 24 h |
| `passes` | `norad_id, kind, start_ts` | `max_ts`, `end_ts`, `start_az`, `max_az`, `end_az`, `max_el`, `mag`, `duration_s` | Hasta 1 día después de terminado |
| `pass_track` | `norad_id, kind, start_ts, ts` | `azimuth`, `elevation` | Igual que `passes` |
| `tle` | `norad_id, fetched_at` | `line1`, `line2`, `inclination_deg`, `period_min`, `mean_alt_km` | Último por satélite |
| `api_log` | `id` | `called_at`, `endpoint`, `norad_id`, `transactions_count` | 7 días |

`kind` ∈ {`radio`, `visual`}. `orbit_class` ∈ {`LEO`, `MEO`, `GEO`, `HEO`}, según la altitud.

## 5. Transformaciones (limpieza)

| Paso | Regla | Motivo |
|---|---|---|
| Tiempos | Unix → `timestamptz` UTC | Comparación y zona horaria correctas |
| Duración de pasos de radio | `end_ts − start_ts` | El endpoint no la incluye |
| Duplicados | En cada consulta se **reemplazan los pasos que aún no empiezan**; los pasos en curso se conservan | N2YO puede mover la hora de inicio unos segundos entre consultas: un *upsert* por `start_ts` duplicaría pasos |
| Brillo desconocido | `mag = 100000` → nulo | Es el valor centinela de N2YO; graficado distorsionaría la escala |
| Sin pasos | Llave `passes` ausente → lista vacía | La API omite la llave en lugar de enviar una lista vacía |
| Duración de pasos visibles | Se conserva `duration` de la API | Mide solo el tramo visible, no `end − start` |
| Régimen orbital | LEO < 2 000 km ≤ MEO < 35 586 ≤ GEO ≤ 35 986 < HEO | Permite usar `above` sin pintar un mapa |
| Parámetros orbitales | Inclinación y movimiento medio leídos del TLE; periodo = 1440 / n; altitud media por la 3.ª ley de Kepler | Sección "Aprende" |
| Trayectoria de cada paso | Propagación del TLE (SGP4, librería `skyfield`) cada 10 s entre inicio y fin | `radiopasses` solo da 3 puntos; para apuntar la antena se necesita la curva completa |
| Positions | Se pide una ventana de 60 s por llamada | Cubre exactamente un ciclo del DAG sin acumular filas de más |
| Respuesta con `error` | La tarea falla y Airflow la reintenta | No se guardan datos parciales |

**Validación de las trayectorias:** para un paso real de la ISS (07-dic-2026), `skyfield` dio una elevación máxima de 82.77° contra 82.76° de N2YO, y azimuts de entrada y salida con menos de 0.01° de diferencia (prueba automatizada en `tests/test_transform.py`).

## 6. DAGs de Airflow

| DAG | Programación | Tareas | Política |
|---|---|---|---|
| `n2yo_realtime` | Cada minuto (`* * * * *`) | `ingest_positions`, `ingest_above` (en paralelo) | `max_active_runs=1`, `catchup=False`, 1 reintento a los 10 s, timeout de 40 s por tarea |
| `n2yo_passes` | Cada hora (minuto 5) | [`ingest_tle`, `ingest_passes`] → `compute_tracks` | 2 reintentos a los 2 min |
| `satpanel_maintenance` | Diario, 06:00 UTC | `purge_old_rows` | 2 reintentos a los 5 min |

- Cada tarea ejecuta *extract → clean → load* para su fuente dentro de **una sola transacción**: si una llamada falla, no queda nada a medias y el reintento es seguro.
- Todas las tareas registran cada llamada en `api_log`.
- El TLE se descarga **cada hora, justo antes de calcular las trayectorias**. Así `compute_tracks` siempre tiene un TLE reciente, incluso en el primer arranque. Antes estaba planeado una vez al día, y eso dejaba el primer día sin trayectorias.

## 7. Presupuesto de llamadas (6 satélites)

| Endpoint | Llamadas por hora | Límite por hora | Uso |
|---|---|---|---|
| `positions` | 6 × 60 = 360 | 1000 | 36 % |
| `above` | 60 | 100 | 60 % |
| `radiopasses` | 4 (satélites de radio) | 100 | 4 % |
| `visualpasses` | 3 (satélites de foto) | 100 | 3 % |
| `tle` | 6 | 1000 | < 1 % |

El margen permite agregar hasta 10 satélites más a `positions`. `above` es el cuello de botella: **no** se puede consultar más de una categoría por minuto.

## 8. Seguridad y operación
- La API key solo existe en `.env`, fuera del control de versiones, y se inyecta únicamente al contenedor de Airflow.
- La app se conecta a la base con un usuario de **solo lectura**.
- La UI de Airflow y PostgreSQL escuchan solo en `127.0.0.1` del servidor: no son accesibles desde internet. El túnel publica únicamente el puerto 8000 del panel.
- El túnel de Cloudflare es una conexión **saliente**: no se abren puertos en el router ni se expone la IP del servidor, y Cloudflare termina el HTTPS.
- `api_log` permite demostrar que el consumo respeta los límites.

## 9. Decisiones y alternativas descartadas
| Decisión | Alternativa descartada | Razón |
|---|---|---|
| Todo el sistema en un solo Docker Compose | Airflow local + Shiny en shinyapps.io | El panel y la ingesta deben vivir juntos; shinyapps.io no alcanza la base local |
| Servidor propio + túnel de Cloudflare | VM en AWS, Google Cloud o Azure | Las tres cuentas fallaron en la verificación (ver `05_memoria.md` §4). El mismo Compose corre en una VM sin cambios (§10.3) |
| Shiny lee de la base | Shiny llama a la API | El consumo crecería con cada usuario y se agotaría el límite |
| Trayectorias con `skyfield` | Solo los 3 puntos de `radiopasses` | La curva de 3 puntos no sirve para apuntar una antena |
| Categoría 18 en `above` | Categoría 0 | La 0 es mayormente basura espacial y no aporta al club |

## 10. Arquitectura de producción

### 10.1 Componentes en ejecución
| Contenedor | Imagen | Función | Puerto |
|---|---|---|---|
| `postgres` | `postgres:16` | Datos del panel (`satpanel`) y metadatos de Airflow (`airflow`) | `127.0.0.1:5433` (solo el servidor) |
| `airflow-init` | `satpanel-airflow:3.4.0` | Migra la base de Airflow y crea el usuario admin; termina al arrancar | — |
| `airflow-apiserver` | `satpanel-airflow:3.4.0` | UI y API de ejecución de Airflow | `127.0.0.1:8080` (solo el servidor) |
| `airflow-scheduler` | `satpanel-airflow:3.4.0` | Dispara los DAGs y ejecuta las tareas (LocalExecutor) | — |
| `airflow-dag-processor` | `satpanel-airflow:3.4.0` | Lee y valida los archivos de DAG | — |
| `dashboard` | `python:3.12-slim` + uv | Panel Shiny (`shiny run app/app.py`) | `8000` (publicado por el túnel) |
| `cloudflared` (fuera de Compose) | binario de Cloudflare | Túnel saliente hacia la red de Cloudflare | — |

Roles de base de datos (`sql/00_roles.sh`): `airflow` escribe; `dashboard` **solo lee**.

### 10.2 Flujo de una petición
1. El profesor abre la URL `https://…trycloudflare.com`.
2. Cloudflare recibe la petición HTTPS y la envía por el túnel ya abierto desde el servidor.
3. `cloudflared` la entrega a `localhost:8000`, donde responde Shiny.
4. Shiny abre un WebSocket por el mismo túnel y, cada 60 s, vuelve a consultar PostgreSQL y envía solo lo que cambió.

### 10.3 Despliegue en otra máquina o en la nube
El sistema no depende del equipo: cualquier servidor con Docker sirve (VM Linux en AWS EC2, Google Compute Engine, Azure VM, DigitalOcean).
1. Instalar Docker y clonar el repositorio.
2. Crear `.env` a partir de `.env.example`.
3. `docker compose up -d --build`.
4. Publicar el puerto 8000 con una de dos opciones: el mismo túnel de Cloudflare, o abrir el puerto 8000 en el firewall de la VM (de preferencia detrás de un proxy con HTTPS).

### 10.4 Limitaciones conocidas
| Limitación | Impacto | Mitigación |
|---|---|---|
| El servidor actual es un equipo personal | Si se apaga o se suspende, el panel deja de responder | `caffeinate` evita la suspensión; conviene configurar Docker Desktop para abrir al iniciar sesión |
| La URL del túnel rápido es temporal | Cambia si `cloudflared` se reinicia | Se actualiza en el README; un túnel con nombre y dominio propio la haría fija |
| Una sola instancia | Sin alta disponibilidad | Suficiente para el club y la evaluación; los contenedores se reinician solos |


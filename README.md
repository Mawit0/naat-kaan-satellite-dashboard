<div align="center">

<img src="app/www/img/logo-caracol.svg" alt="Logo de Na'at Ka'an: El Caracol de Chichén Itzá con una órbita y un satélite" width="140">

# Na'at Ka'an

**Observatorio satelital del Club de Radioastronomía y Observación Satelital de la UPY**

*Na'at Ka'an* significa "entender el cielo" en maya yucateco.

[![Panel en línea](https://img.shields.io/badge/panel-en%20l%C3%ADnea-10B981)](https://designers-agreed-consultation-lesson.trycloudflare.com)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Shiny](https://img.shields.io/badge/Shiny%20for%20Python-1.9-75AADB)
![Airflow](https://img.shields.io/badge/Apache%20Airflow-3.4-017CEE?logo=apacheairflow&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker%20Compose-2496ED?logo=docker&logoColor=white)

**[Abrir el panel en línea →](https://designers-agreed-consultation-lesson.trycloudflare.com)**

<img src="docs/img/hero.jpg" alt="Inicio del panel: globo terrestre en vivo con los seis satélites de estudio y la UPY marcada en Yucatán" width="900">

</div>

---

## Contenido
- [Qué es](#qué-es)
- [Para quién es](#para-quién-es)
- [Qué hace](#qué-hace)
- [Requerimientos](#requerimientos)
- [Tecnologías](#tecnologías)
- [Arquitectura](#arquitectura)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Despliegue local](#despliegue-local)
- [Despliegue en la nube](#despliegue-en-la-nube)
- [Configuración](#configuración)
- [Pruebas](#pruebas)
- [Documentación](#documentación)
- [Créditos](#créditos)

## Qué es
Na'at Ka'an es un panel web que se actualiza cada 60 segundos. Convierte los datos de la API de [N2YO](https://www.n2yo.com/api/) en decisiones concretas de observación desde la UPY (Ucú, Yucatán; 21.03° N, 89.75° O): **qué hay en el cielo, cuándo aprovecharlo y cómo prepararse**.

> *El cielo sobre la UPY cambia cada minuto; este panel te dice cuándo y hacia dónde mirar para no perder la siguiente oportunidad.*

El panel sigue seis satélites que el club estudia: ISS, SO-50, AO-91, RS-44, Tiangong y Hubble. El club no es dueño de ninguno.

## Para quién es
Para los integrantes del **Club de Radioastronomía y Observación Satelital de la UPY**, que combinan radio, fotografía y aprendizaje del espacio:

| Perfil | Qué busca en el panel |
|---|---|
| Radioaficionado | Cuándo pasa un satélite, hacia dónde apuntar la antena, en qué frecuencia escuchar y cuánto corrimiento Doppler esperar |
| Fotógrafo del cielo | Qué pasos se ven a simple vista, qué tan brillantes son y cuánto duran |
| Aprendiz | Por qué los satélites pasan cuando pasan: altitud, periodo e inclinación |

Está pensado para usarse **de noche y desde el celular**: tema oscuro y diseño adaptable.

## Qué hace
La página cuenta una historia en cuatro actos, y cada uno abre con su conclusión dicha por una mascota narradora con nombre maya: Xook, Ek' y Lu'um.

| Sección | Pregunta | Visualizaciones |
|---|---|---|
| **Inicio** | ¿Dónde están respecto a la UPY? | Globo en vivo con órbitas, alcance de la UPY y próximo paso |
| **01 · Now** | ¿Qué hay sobre nosotros ahora? | Radar del cielo (azimut y elevación reales), estado de la ISS, régimen orbital |
| **02 · Windows** | ¿Cuándo es mi próxima oportunidad? | Pasos por hora y línea de tiempo de 48 h, con filtros por actividad y satélite |
| **03 · Get ready** | ¿Hacia dónde apunto, a qué altura y con qué? | Trayectoria en el cielo, elevación minuto a minuto, cuenta regresiva, frecuencias y Doppler |
| **04 · Learn** | ¿Por qué pasan cuando pasan? | Ley de Kepler (altitud vs periodo), bandas de latitud, glosario |

<div align="center"><img src="docs/img/now.jpg" alt="Sección Now: radar del cielo con los seis satélites y lecturas de estado" width="900"></div>

Además, el panel:
- avisa si los datos tienen más de 2 minutos ("Live" o "Stale");
- refresca sin parpadeos: solo cambia lo que cambió, y las cifras cuentan hasta su nuevo valor;
- incluye un tour guiado en la primera visita y animaciones que respetan la opción del sistema "reducir movimiento".

## Requerimientos
La especificación completa, en formato IEEE 830, está en [`docs/01_requerimientos.md`](docs/01_requerimientos.md) y, junto con todas las evidencias, en el [expediente en PDF](docs/latex/naat_kaan_srs.pdf). Los requisitos principales del enunciado:

| Requisito | Cómo se cumple |
|---|---|
| Panel dinámico en Shiny con la API de N2YO | Shiny for Python; la ingesta consume 5 endpoints de N2YO |
| Estructura narrativa (storytelling) | Idea central y cuatro actos: contexto → oportunidad → acción → aprendizaje |
| Diseño consistente con el público | Consola nocturna, paleta validada para daltonismo y tipografías técnicas |
| Actualización cada 60 s | Refresco del panel y DAG de Airflow cada minuto |
| Orquestación con Airflow | 3 DAGs: cada minuto, cada hora y diario |
| Sin mapa con puntos | Posiciones en coordenadas del observador (radar y cielo polar) |
| Acceso en línea | Servidor con Docker publicado por un túnel de Cloudflare |

**Para ejecutarlo necesitas:**
- Docker y Docker Compose
- Una API key gratuita de N2YO (registro en [n2yo.com](https://www.n2yo.com/login/register/))
- [uv](https://docs.astral.sh/uv/), solo para desarrollo local y pruebas

## Tecnologías
| Capa | Tecnología | Para qué |
|---|---|---|
| Fuente de datos | API REST de N2YO v1 | TLE, posiciones, objetos sobre la UPY y pasos de radio y visibles |
| Orquestación | Apache Airflow 3.4 (LocalExecutor) | Programa, reintenta y registra la ingesta |
| Almacenamiento | PostgreSQL 16 | Datos limpios y metadatos de Airflow |
| Cálculo orbital | skyfield (SGP4) | Trayectorias de cada paso y posiciones del globo a partir del TLE |
| Datos | pandas, psycopg 3 | Transformación y acceso a la base |
| Panel | Shiny for Python, shinywidgets | Interfaz reactiva con refresco de 60 s |
| Gráficas | Plotly | Radar, línea de tiempo, cielo polar, Kepler y bandas de latitud |
| Globo y animación | d3-geo, Canvas, JavaScript, CSS | Globo en vivo, intro, tour y animaciones al hacer scroll |
| Tipografía | Michroma, Syne, Space Grotesk, JetBrains Mono | Marca, titulares, texto y cifras |
| Contenedores | Docker Compose | Todo el sistema con un comando |
| Publicación | Cloudflare Tunnel (`cloudflared`) | URL pública HTTPS sin abrir puertos |
| Herramientas | uv, pytest | Dependencias reproducibles y pruebas |

## Arquitectura

```mermaid
flowchart LR
    N2YO[(API N2YO)] -->|HTTPS + API key| AF
    subgraph HOST["Servidor · Docker Compose"]
        AF[Airflow 3<br/>3 DAGs] -->|extract → clean → load| PG[(PostgreSQL 16)]
        PG -->|solo lectura, cada 60 s| SH[Panel Shiny<br/>:8000]
        CF[cloudflared] --> SH
    end
    CF <-->|túnel saliente cifrado| EDGE[Cloudflare<br/>URL pública HTTPS]
    EDGE --> U([Socios y profesor])
```

- **El panel nunca llama a la API.** Solo lee la base, así que el consumo de la API es fijo (~430 llamadas por hora) sin importar cuántas personas lo abran, y la API key solo existe en Airflow.
- **Mínimo privilegio:** Airflow escribe en la base y el panel solo lee. Airflow y PostgreSQL escuchan únicamente en el propio servidor; el túnel publica solo el puerto 8000.

| DAG | Programación | Qué hace |
|---|---|---|
| `n2yo_realtime` | Cada minuto | Posiciones de los 6 satélites y objetos de radioaficionado sobre la UPY |
| `n2yo_passes` | Cada hora | TLE, pasos de radio y visibles, y trayectoria de cada paso cada 10 s |
| `satpanel_maintenance` | Diario | Purga los datos que superan su periodo de retención |

Los detalles (modelo de datos, limpieza, presupuesto de llamadas y producción) están en [`docs/03_arquitectura.md`](docs/03_arquitectura.md).

## Estructura del repositorio
```
.
├── airflow/
│   ├── Dockerfile              # Imagen de Airflow 3.4 + skyfield
│   └── dags/
│       ├── dag_realtime.py     # Cada minuto: posiciones y objetos sobre la UPY
│       ├── dag_passes.py       # Cada hora: TLE, pasos y trayectorias
│       ├── dag_maintenance.py  # Diario: retención de datos
│       └── satpanel/           # Librería de ingesta
│           ├── n2yo.py         #   cliente de la API
│           ├── transform.py    #   limpieza (funciones puras, con pruebas)
│           └── db.py           #   escritura en PostgreSQL
├── app/
│   ├── Dockerfile              # Imagen del panel (Python 3.12 + uv)
│   ├── app.py                  # Punto de entrada: layout, barra superior y refresco
│   ├── config.py               # Ajustes en un solo lugar: refresco, colores, fuentes
│   ├── db.py                   # Acceso de solo lectura a la base
│   ├── insights.py             # Datos curiosos (funciones puras con autoverificación)
│   ├── glyphs.py               # Íconos propios
│   ├── sections/               # Un módulo de Shiny por sección
│   │   └── globe.py · now.py · windows.py · prepare.py · learn.py
│   └── www/                    # Estáticos: CSS, JS (globo, intro, tour, animación), logo y mascotas
├── sql/
│   ├── 00_roles.sh             # Roles (airflow escribe, dashboard lee) y base de Airflow
│   └── 01_schema.sql           # Esquema de la base satpanel
├── scripts/
│   ├── explore_api.py          # Exploración inicial de los 5 endpoints
│   └── run_app_local.sh        # Panel con recarga automática para desarrollo
├── tests/test_transform.py     # Pruebas de la limpieza con respuestas reales de N2YO
├── docs/                       # Documentación del proyecto (ver abajo)
├── docker-compose.yml          # Postgres + Airflow + panel
├── pyproject.toml · uv.lock    # Dependencias de Python
└── .env.example                # Plantilla de variables de entorno
```

## Despliegue local
```bash
# 1. Clonar
git clone git@github.com:Mawit0/naat-kaan-satellite-dashboard.git
cd naat-kaan-satellite-dashboard

# 2. Configurar secretos (nunca se versionan)
cp .env.example .env
#    Completa N2YO_API_KEY y genera cada contraseña con: openssl rand -hex 16

# 3. Levantar todo el sistema
docker compose up -d --build
```

| Servicio | Dirección | Acceso |
|---|---|---|
| Panel | http://localhost:8000 | Público solo si se publica (ver abajo) |
| Airflow | http://localhost:8080 (usuario `admin`) | Solo el propio equipo |
| PostgreSQL | `localhost:5433` | Solo el propio equipo |

Los datos en vivo aparecen en uno o dos minutos, cuando corre el primer DAG. Los pasos y las trayectorias llegan con el DAG horario (minuto 5 de cada hora).

**Desarrollo del panel** con recarga automática contra la base del contenedor:
```bash
uv sync
scripts/run_app_local.sh 8002   # http://localhost:8002
```
Después de cambiar el código del panel, vuelve a correr `docker compose up -d --build dashboard`; sin `--build` sigue corriendo la imagen anterior.

## Despliegue en la nube

### Producción actual: servidor propio + Cloudflare Tunnel
El túnel abre una conexión **saliente** hacia Cloudflare: no se abren puertos en el router y Cloudflare entrega el panel por HTTPS.
```bash
brew install cloudflared            # macOS; en Linux: paquete cloudflared
caffeinate -dimsu cloudflared tunnel --no-autoupdate --url http://localhost:8000
# Imprime la URL pública https://<nombre>.trycloudflare.com
```
`caffeinate` (macOS) evita que el equipo se suspenda. El equipo debe seguir encendido y con Docker abierto. Si el túnel se reinicia, la URL cambia y hay que actualizarla en este README.

### En una VM (AWS, Google Cloud, Azure, DigitalOcean)
El mismo Compose corre sin cambios en cualquier VM Linux con Docker:
1. Crea la VM (4 GB de RAM como mínimo, por Airflow) e instala Docker.
2. Clona el repositorio, crea `.env` y ejecuta `docker compose up -d --build`.
3. Publica el puerto 8000 con el mismo túnel de Cloudflare, o ábrelo en el firewall detrás de un proxy con HTTPS.
4. Para una URL fija, usa un túnel con nombre de Cloudflare y un dominio propio.

## Configuración
| Variable (`.env`) | Descripción |
|---|---|
| `N2YO_API_KEY` | Licencia gratuita de N2YO; solo la recibe Airflow |
| `OBSERVER_LAT`, `OBSERVER_LNG`, `OBSERVER_ALT` | Ubicación del observador (por defecto, la UPY) |
| `POSTGRES_PASSWORD`, `AIRFLOW_DB_PASSWORD`, `DASHBOARD_DB_PASSWORD` | Contraseñas de la base |
| `AIRFLOW_ADMIN_PASSWORD`, `AIRFLOW_JWT_SECRET`, `AIRFLOW_UID` | Configuración de Airflow |

Los ajustes del panel están todos en [`app/config.py`](app/config.py): intervalo de refresco (`REFRESH_S`), zona horaria, horizonte de pasos (`PASS_HORIZON_H`), paleta y fuentes. El catálogo de satélites vive en la tabla `satellites` (`sql/01_schema.sql`).

## Pruebas
```bash
uv run pytest                  # limpieza de datos contra respuestas reales de N2YO
uv run python app/insights.py  # autoverificación de los cálculos de los datos curiosos
```
Entre las pruebas está la validación de las trayectorias: para un paso real de la ISS, skyfield dio 82.77° de elevación máxima contra 82.76° de N2YO.

## Documentación
| Documento | Contenido |
|---|---|
| **[Expediente completo (PDF)](docs/latex/naat_kaan_srs.pdf)** | SRS en formato IEEE 830 que condensa todo el proyecto y sus evidencias; fuente LaTeX en `docs/latex/` |
| [01 · Requerimientos (IEEE 830)](docs/01_requerimientos.md) | Usuarios, requerimientos, casos de uso, diagramas y trazabilidad contra el enunciado |
| [02 · Objetivos](docs/02_objetivos.md) | Objetivo general, idea central y objetivos específicos con indicadores |
| [03 · Arquitectura de datos](docs/03_arquitectura.md) | Componentes, API, modelo de datos, limpieza, DAGs, presupuesto y producción |
| [04 · Diseño](docs/04_diseno.md) | Narrativa, identidad, consola, paleta, tipografía y movimiento |
| [05 · Memoria](docs/05_memoria.md) | Análisis retrospectivo de decisiones |
| [06 · Anexo IA](docs/06_anexo_ia.md) | Uso de asistentes de IA |

El texto del panel está en inglés; la documentación, en español.

## Créditos
- Proyecto académico: examen extemporáneo de la Unidad 3, Universidad Politécnica de Yucatán (UPY).
- Datos de satélites: [N2YO.com](https://www.n2yo.com/). Estado de los transmisores: [SatNOGS](https://satnogs.org/).
- Costas del globo: [Natural Earth](https://www.naturalearthdata.com/) (dominio público).
- Uso de IA documentado en el [anexo](docs/06_anexo_ia.md).

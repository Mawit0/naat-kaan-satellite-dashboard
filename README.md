# Na'at Ka'an — Observatorio satelital del Club de Radioastronomía UPY

*Na'at Ka'an* significa "entender el cielo" en maya yucateco. El texto del panel está en inglés; la documentación, en español.

Panel dinámico en Shiny for Python que usa la API de [N2YO](https://www.n2yo.com/api/) para planear sesiones de radio-recepción y fotografía satelital. Airflow orquesta la ingesta y los datos se actualizan cada 60 segundos.

## Panel en línea
**https://designers-agreed-consultation-lesson.trycloudflare.com**

Se publica desde un servidor con Docker mediante un túnel de Cloudflare (ver [Publicación](#publicación)). La dirección es temporal: si el túnel se reinicia, cambia y se actualiza aquí.

## Requisitos
- Docker + Docker Compose
- [uv](https://docs.astral.sh/uv/) (Python 3.12), solo para desarrollo local
- API key de N2YO

## Configuración
```bash
cp .env.example .env   # y colocar N2YO_API_KEY y las contraseñas
uv sync
```

## Ejecución
```bash
docker compose up -d --build     # Postgres + Airflow + panel en http://localhost:8000
scripts/run_app_local.sh 8002    # opcional: panel con recarga automática para desarrollo
```
Después de cambiar código del panel hay que volver a correr `docker compose up -d --build`; sin `--build` sigue corriendo la imagen anterior. La interfaz de Airflow queda en `http://localhost:8080`, accesible solo desde el propio equipo.

## Publicación
El túnel expone únicamente el puerto del panel; Airflow y Postgres no son accesibles desde fuera.
```bash
brew install cloudflared
caffeinate -dimsu cloudflared tunnel --url http://localhost:8000   # imprime la URL pública
```
`caffeinate` evita que el equipo se suspenda. Requisitos mientras el panel deba estar en línea: equipo encendido y conectado a la corriente, y Docker Desktop abierto.

## Documentación
| Documento | Contenido |
|---|---|
| [01 · Requerimientos](docs/01_requerimientos.md) | Público, preguntas y requerimientos |
| [02 · Objetivos](docs/02_objetivos.md) | Objetivo general y específicos |
| [03 · Arquitectura](docs/03_arquitectura.md) | Componentes, modelo de datos y DAGs |
| [04 · Diseño](docs/04_diseno.md) | Narrativa, identidad Na'at Ka'an, consola, paleta y movimiento |
| [05 · Memoria](docs/05_memoria.md) | Análisis retrospectivo de decisiones |
| [06 · Anexo IA](docs/06_anexo_ia.md) | Uso de inteligencia artificial |

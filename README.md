# Panel de Observación Satelital — Club de Radioastronomía UPY

Panel dinámico en Shiny for Python que usa la API de [N2YO](https://www.n2yo.com/api/) para planear sesiones de radio-recepción y fotografía satelital. Airflow orquesta la ingesta y los datos se actualizan cada 60 segundos.

## Requisitos
- Docker + Docker Compose
- [uv](https://docs.astral.sh/uv/) (Python 3.12)
- API key de N2YO

## Configuración
```bash
cp .env.example .env   # y colocar N2YO_API_KEY
uv sync
```

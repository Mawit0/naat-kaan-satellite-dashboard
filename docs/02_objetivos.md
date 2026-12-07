# 02 · Identificación de objetivos

**Versión:** 1.0 (07-dic-2026)

## 1. Objetivo general
Brindar al Club de Radioastronomía y Observación Satelital de la UPY un panel en línea, actualizado cada minuto, que convierta los datos de la API de N2YO en decisiones concretas de observación: **qué hay en el cielo, cuándo aprovecharlo y cómo prepararse**.

## 2. Idea central (big idea)
> *El cielo sobre la UPY cambia cada minuto; este panel te dice cuándo y hacia dónde mirar para no perder la siguiente oportunidad.*

## 3. Objetivos específicos
| ID | Objetivo | Indicador de cumplimiento | Sección del panel |
|---|---|---|---|
| OE-1 | Dar una vista inmediata de la actividad satelital sobre la UPY. | Conteo de satélites sobre el horizonte y posición de la ISS, actualizados cada 60 s. | 1 · Ahora |
| OE-2 | Identificar las próximas ventanas de observación por tipo de actividad. | Pasos de radio y visibles de las próximas 48 h, ordenados en una línea de tiempo. | 2 · Ventanas |
| OE-3 | Reducir el tiempo de preparación de una sesión. | El detalle del siguiente paso (dirección, elevación, duración, cuenta regresiva) se encuentra en un solo vistazo. | 3 · Prepárate |
| OE-4 | Apoyar el aprendizaje de mecánica orbital. | Altitud, periodo e inclinación de cada satélite del catálogo, en un formato comparativo. | 4 · Aprende |
| OE-5 | Garantizar datos confiables y vigentes. | Pipeline orquestado en Airflow, sin fallos, con la hora de la última actualización visible. | Transversal |

## 4. Objetivos de comunicación
- **Qué debe saber** el socio: si hay una oportunidad próxima y de qué tipo.
- **Qué debe sentir:** urgencia (la ventana es corta) y confianza en el dato.
- **Qué debe hacer:** preparar el equipo (antena o cámara) y apuntar en la dirección indicada.

## 5. Fuera de objetivo
- Sustituir software especializado de seguimiento (Gpredict, Orbitron).
- Predecir condiciones meteorológicas o de nubosidad.

# 02 · Identificación de objetivos

**Versión:** 1.1 (09-dic-2026) · nombres de sección actualizados a la interfaz en inglés

## 1. Objetivo general
Brindar al Club de Radioastronomía y Observación Satelital de la UPY un panel en línea, actualizado cada minuto, que convierta los datos de la API de N2YO en decisiones concretas de observación: **qué hay en el cielo, cuándo aprovecharlo y cómo prepararse**.

## 2. Idea central (big idea)
> *El cielo sobre la UPY cambia cada minuto; este panel te dice cuándo y hacia dónde mirar para no perder la siguiente oportunidad.*

## 3. Objetivos específicos
| ID | Objetivo | Indicador de cumplimiento | Sección del panel |
|---|---|---|---|
| OE-1 | Dar una vista inmediata de la actividad satelital sobre la UPY. | Radar con los seis satélites de estudio, conteo sobre el horizonte y estado de la ISS, actualizados cada 60 s. | 1 · Now |
| OE-2 | Identificar las próximas ventanas de observación por tipo de actividad. | Pasos de radio y visibles de las próximas 48 h en una línea de tiempo, con pasos por hora. | 2 · Windows |
| OE-3 | Reducir el tiempo de preparación de una sesión. | El detalle del siguiente paso (dirección, elevación, duración, cuenta regresiva) se encuentra en un solo vistazo. | 3 · Get ready |
| OE-4 | Apoyar el aprendizaje de mecánica orbital. | Altitud, periodo e inclinación de los seis satélites, comparados con la ley de Kepler y con la latitud de la UPY. | 4 · Learn |
| OE-5 | Garantizar datos confiables y vigentes. | Pipeline orquestado en Airflow, sin fallos, con la hora de la última actualización visible. | Transversal |

## 4. Objetivos de comunicación
- **Qué debe saber** el socio: si hay una oportunidad próxima y de qué tipo.
- **Qué debe sentir:** urgencia (la ventana es corta) y confianza en el dato.
- **Qué debe hacer:** preparar el equipo (antena o cámara) y apuntar en la dirección indicada.

## 5. Trazabilidad
Cada objetivo específico se cumple con los requerimientos de `01_requerimientos.md`:

| Objetivo | Requerimientos |
|---|---|
| OE-1 | RF-01, RF-02, RF-09 |
| OE-2 | RF-03, RF-04 |
| OE-3 | RF-05, RF-06, RF-07 |
| OE-4 | RF-08, RF-12 |
| OE-5 | RF-10, RD-01 a RD-09, RC-01, RC-02 |

## 6. Fuera de objetivo
- Sustituir software especializado de seguimiento (Gpredict, Orbitron).
- Predecir condiciones meteorológicas o de nubosidad.

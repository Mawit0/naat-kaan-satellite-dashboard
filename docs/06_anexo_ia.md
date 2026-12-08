# 06 · Anexo: uso de asistentes de IA

> Por limitaciones de tiempo, el profesor autorizó el uso de IA sin restricciones en este proyecto. *(Adjuntar aquí la evidencia: captura del mensaje o correo.)*

## Herramienta
Claude Code (Anthropic), usado como asistente de desarrollo en terminal.

## Evidencia
- *(Enlaces o capturas de las conversaciones.)*

## Cómo se usó
| Fase | Qué se pidió | Cómo ayudó | Qué revisé o decidí yo |
|---|---|---|---|
| Planeación | Plan de trabajo por fases, flujo de trabajo y convenciones (commits, docstrings) | Estructuró el proyecto en 8 fases con verificación por fase | Aprobé cada fase; definí las reglas de trabajo (aprobación paso a paso, commits propios) |
| Exploración de la API | Script para consultar los 5 endpoints y análisis de las respuestas | Detectó las particularidades de los datos (ver memoria §5) | Elegí el catálogo; decidí la opción de AO-91 |
| Arquitectura y diseño | Documentos 03 y 04, paleta validada | Propuso el modelo de datos, el presupuesto de llamadas y la paleta | Aprobé `skyfield` y el diseño |
| Pipeline | Docker Compose, SQL, paquete de ingesta, DAGs, pruebas | Escribió el código y lo verificó contra la base real | Revisé el código; ejecuté los commits |
| Panel | Esqueleto y 4 secciones (desarrolladas en paralelo por varios agentes) | Construyó las visualizaciones y los textos | *(Completar)* |
| Documentación | Borradores de todos los documentos | Redacción inicial | *(Completar: qué ajusté)* |

## Prompts representativos
- "Necesito que hagamos la planeación del siguiente proyecto y definamos el workflow…"
- "Dame propuestas de qué podemos hacer con AO-91 y por qué ahorita no podemos conseguir la información…"
- "Levanta tú el stack y revisa los logs, conecta todo lo necesario para que funcione."
- "Utilizando el plan de trabajo que tenemos, orquesta los diferentes agentes…"

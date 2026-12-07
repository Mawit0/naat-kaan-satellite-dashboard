# 01 · Análisis de requerimientos

**Proyecto:** Panel de Observación Satelital — Club de Radioastronomía y Observación Satelital UPY
**Versión:** 1.0 (07-dic-2026) · se refina tras la exploración de la API (Fase 2)

## 1. Contexto
El club combina radiocomunicación, fotografía del cielo, seguimiento satelital y aprendizaje espacial. Hoy sus integrantes consultan predicciones de paso en sitios dispersos y planifican las sesiones manualmente. El panel concentra esa información en un solo lugar, actualizada en tiempo casi real y pensada para decidir **cuándo, hacia dónde y con qué** observar desde la UPY (Ucú, Yucatán; 21.03 N, −89.75 O).

## 2. Usuarios
| Perfil | Necesidad principal | Dato decisivo |
|---|---|---|
| **Radioaficionado** | Recibir señales o hacer contacto con un satélite | Ventana de paso, elevación máxima, azimut de entrada/salida, frecuencia |
| **Fotógrafo** | Capturar la ISS u otros satélites brillantes | Pasos visibles, brillo (magnitud), duración, dirección |
| **Aprendiz / nuevo integrante** | Entender qué ve y por qué | Contexto orbital: altitud, periodo, inclinación |

## 3. Preguntas que el panel debe responder
1. ¿Qué satélites están sobre la UPY en este momento?
2. ¿Cuándo es la próxima oportunidad de recepción por radio o de fotografía?
3. Para la siguiente oportunidad: ¿hacia dónde apunto, a qué altura y cuánto dura?
4. ¿Por qué ese satélite pasa cuando pasa? (contexto orbital)

## 4. Requerimientos funcionales
| ID | Requerimiento |
|---|---|
| RF-01 | Mostrar el número y tipo de satélites sobre el horizonte del observador. |
| RF-02 | Mostrar la posición actual (azimut, elevación) de los satélites del catálogo del club. |
| RF-03 | Listar los próximos pasos de radio y visibles, distinguiéndolos claramente. |
| RF-04 | Mostrar el detalle del siguiente paso: cuenta regresiva, trayectoria en el cielo y duración. |
| RF-05 | Mostrar parámetros orbitales básicos derivados del TLE. |
| RF-06 | Permitir filtrar por satélite y por tipo de actividad (radio / fotografía). |
| RF-07 | Indicar en pantalla la hora de la última actualización de los datos. |

## 5. Requerimientos no funcionales
| ID | Requerimiento |
|---|---|
| RNF-01 | Las visualizaciones se actualizan cada **60 segundos**. |
| RNF-02 | La ingesta de datos se orquesta con **Apache Airflow**. |
| RNF-03 | El panel está **accesible en línea** desde cualquier red, sin instalar nada. |
| RNF-04 | El consumo de la API respeta los límites por hora de N2YO. |
| RNF-05 | La API key no se expone en el código ni en el repositorio. |
| RNF-06 | El diseño (paleta, tipografía, gráficos) responde al público y al uso nocturno. |
| RNF-07 | La narrativa sigue una estructura de storytelling: contexto → oportunidad → acción → aprendizaje. |
| RNF-08 | El despliegue es reproducible con un solo comando (`docker compose up`). |

## 6. Restricciones
- **Fuente única:** API REST de N2YO, con límites por hora y por endpoint (se confirman en la Fase 2).
- **Exclusión explícita:** no se usa un mapa mundial con puntos como visualización.
- **Plazo:** entrega el 10-dic-2026, 17:00; presentación el 11-dic-2026, 14:00.
- **Tecnología:** Shiny (Python) para el panel y Airflow para la orquestación.

## 7. Fuera de alcance
- Control de antenas o rotores.
- Cuentas de usuario o personalización por integrante.
- Histórico de largo plazo y análisis de tendencias.

## 8. Criterios de aceptación
- El profesor abre la URL pública desde su casa y ve datos con menos de 2 minutos de antigüedad.
- Cada pregunta de la sección 3 se responde en una sección identificable del panel.
- Los DAGs de Airflow corren sin fallos durante el periodo de evaluación.

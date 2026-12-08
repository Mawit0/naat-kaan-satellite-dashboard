# 05 · Memoria del proyecto (análisis retrospectivo)

**Versión:** borrador 0.1 (08-dic-2026) · se completa al cierre del proyecto

## 1. Resumen
En cuatro días se construyó un panel en línea para el Club de Radioastronomía y Observación Satelital de la UPY. Una ingesta orquestada con Airflow consulta la API de N2YO cada minuto y cada hora, limpia los datos y los guarda en PostgreSQL. Un panel en Shiny for Python los presenta con una narrativa de cuatro pasos (Ahora → Ventanas → Prepárate → Aprende) y se refresca cada 60 segundos.

## 2. Cronología
| Fecha | Fase | Resultado |
|---|---|---|
| 07-dic | 0–1 | Estructura del repositorio, requerimientos y objetivos |
| 07-dic | 2 | Exploración de los 5 endpoints de N2YO y verificación del estado de los transmisores en SatNOGS |
| 07-dic | 3 | Arquitectura de datos y diseño visual (paleta validada para daltonismo) |
| 08-dic | 4 | Pipeline: Docker Compose, esquema SQL, paquete de ingesta con pruebas y 3 DAGs |
| 08-dic | 5 | Panel Shiny: esqueleto común y cuatro secciones desarrolladas en paralelo |
| 09-dic | 6 | Despliegue en la nube *(pendiente)* |
| 10-dic | 7 | Cierre y entrega *(pendiente)* |

## 3. Decisiones clave y su evaluación

| # | Decisión | Alternativa descartada | ¿Fue acertada? |
|---|---|---|---|
| D1 | Explorar la API **antes** de diseñar | Diseñar con base en la documentación | **Sí.** La exploración reveló que `above` no da azimut/elevación, que `mag = 100000` significa "desconocido" y que la llave `passes` desaparece cuando no hay pasos. Con un diseño previo, tres visualizaciones habrían fallado. |
| D2 | La app **solo lee la base**; nunca llama a la API | Shiny consulta N2YO directamente | **Sí.** El consumo es fijo (~420 llamadas/h) sin importar cuántas personas abran el panel, y la API key solo vive en Airflow. |
| D3 | Shiny **for Python** | Shiny en R | **Sí.** Un solo lenguaje para ingesta, limpieza y presentación. El enunciado pide "Shiny" sin especificar el lenguaje. |
| D4 | Calcular las trayectorias con `skyfield` a partir del TLE | Usar solo los 3 puntos de `radiopasses` | **Sí.** La prueba automatizada mostró una diferencia de 0.01° en la elevación máxima frente a N2YO, y la curva completa es la que sirve para apuntar una antena. |
| D5 | Usar la categoría 18 (radioaficionado) en `above` | Categoría 0 (todos los objetos) | **Sí.** La categoría 0 devuelve más de 3 000 objetos, en su mayoría basura espacial, irrelevante para el club. |
| D6 | Mantener AO-91 con una **inferencia de operabilidad** (iluminado / en sombra) | Quitarlo del catálogo | **Sí.** Convierte una limitación (N2YO no sabe si un satélite transmite) en contenido educativo. Se presenta explícitamente como inferencia. |
| D7 | Una sola página con scroll | Pestañas | **Sí.** Respeta el orden del relato; las pestañas lo fragmentan. |
| D8 | Desarrollo local primero y nube al final | Desplegar desde el inicio | **Parcial.** Permitió avanzar mientras se tramitaba el hosting, pero concentra el riesgo del despliegue cerca de la entrega. |

## 4. Cambios de rumbo (lo que el plan no anticipó)

1. **El TLE pasó de diario a cada hora.** El plan lo descargaba una vez al día en un DAG aparte. Al implementar, apareció una condición de carrera: al arrancar el sistema, las trayectorias no podían calcularse hasta que corriera el DAG diario. Moverlo al DAG horario la eliminó por un costo marginal (6 de 1 000 llamadas por hora).
2. **Los pasos se reemplazan en lugar de hacer *upsert*.** N2YO puede mover la hora predicha de inicio unos segundos entre consultas. Un *upsert* por `start_ts` habría duplicado pasos, así que se reemplazan los pasos que aún no empiezan y se conservan los que están en curso.
3. **Un filtro silencioso en SatNOGS.** La primera consulta de verificación usó un parámetro que la API ignora sin dar error y devolvió observaciones de cualquier satélite. Se detectó porque las cuatro fechas eran idénticas. **Lección:** verificar que un filtro realmente se aplicó antes de confiar en un resultado.
4. **Hosting.** Azure for Students no reconoció a la universidad, así que se optó por DigitalOcean con el GitHub Student Pack. La arquitectura con Docker Compose hizo que el cambio de proveedor no afectara el código.
5. **Imagen del panel en ARM.** `libsass` (dependencia de Shiny) no tiene binario precompilado para Linux ARM; hubo que agregar un compilador a la imagen Docker.

## 5. Problemas de calidad de datos encontrados
| Problema | Tratamiento |
|---|---|
| `mag = 100000` como valor centinela | Se guarda como nulo |
| Llave `passes` ausente cuando no hay pasos | Se trata como lista vacía |
| `duration` de los pasos visuales ≠ fin − inicio | Se conserva el valor de la API (mide solo el tramo visible) |
| Pasos de radio sin duración | Se calcula como fin − inicio |
| `transactionscount` por endpoint y previo a la llamada | Se documenta y se usa solo como indicador |

## 6. Qué haríamos distinto
- *(Completar al cierre.)* Candidatos: desplegar un "hola mundo" en la nube desde el primer día; dejar escritas desde el inicio las pruebas de integración contra la base.

## 7. Uso de IA
Ver `06_anexo_ia.md`.

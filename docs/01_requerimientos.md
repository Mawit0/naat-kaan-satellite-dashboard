# 01 · Especificación de requerimientos de software (SRS)

**Producto:** Na'at Ka'an, observatorio satelital del Club de Radioastronomía y Observación Satelital de la UPY
**Formato:** IEEE 830-1998 (*Recommended Practice for Software Requirements Specifications*)
**Versión:** 2.0 (09-dic-2026). La 1.0 (07-dic) era un análisis preliminar previo a la exploración de la API.
**Fuente de los requerimientos:** enunciado del examen extemporáneo de la Unidad 3 (en adelante, *el enunciado*).

| Versión | Fecha | Cambio |
|---|---|---|
| 1.0 | 07-dic-2026 | Público, preguntas y requerimientos iniciales |
| 2.0 | 09-dic-2026 | Reescritura en formato IEEE 830: casos de uso, diagramas, interfaces, atributos de calidad y matriz de trazabilidad contra el enunciado |

---

## 1. Introducción

### 1.1 Propósito
Este documento especifica qué debe hacer el panel Na'at Ka'an y con qué restricciones. Sirve para:
- el equipo de desarrollo, como base del diseño y de las pruebas;
- el profesor, para verificar que cada punto del enunciado está cubierto (ver la matriz de trazabilidad en §6).

### 1.2 Alcance
Na'at Ka'an es un **panel web en línea**, actualizado cada 60 segundos, que convierte los datos de la API de N2YO en decisiones de observación para el club: **qué hay en el cielo, cuándo aprovecharlo y cómo prepararse**.

El sistema:
- obtiene posiciones, pasos y elementos orbitales (TLE) de seis satélites de estudio y el conteo de objetos de radioaficionado sobre la UPY;
- limpia los datos y los guarda en una base de datos, con la ingesta orquestada por Apache Airflow;
- los presenta en una página narrativa de cuatro secciones (Now, Windows, Get ready, Learn) más un globo en vivo.

El sistema **no** controla antenas ni rotores, no gestiona cuentas de usuario y no predice el clima (ver §2.6).

### 1.3 Definiciones, acrónimos y abreviaturas
| Término | Definición |
|---|---|
| **N2YO** | Servicio web de seguimiento satelital; su API REST v1 es la única fuente de datos |
| **NORAD ID** | Número de catálogo que identifica a cada objeto en órbita |
| **TLE** | *Two-Line Element set*: dos líneas de texto con los parámetros orbitales de un satélite |
| **Paso** | Intervalo en que un satélite está sobre el horizonte del observador |
| **Paso de radio** | Paso con elevación máxima ≥ 10°, útil para recibir señales |
| **Paso visible** | Paso en que el satélite está iluminado por el Sol y el cielo del observador está oscuro; se puede fotografiar |
| **Azimut** | Dirección sobre el horizonte (0° = norte, 90° = este) |
| **Elevación** | Altura sobre el horizonte (0° = horizonte, 90° = cenit) |
| **Magnitud** | Brillo aparente; más negativa = más brillante |
| **LEO / MEO / GEO / HEO** | Órbita baja, media, geoestacionaria y altamente elíptica |
| **DAG** | *Directed Acyclic Graph*: flujo de tareas programado en Airflow |
| **Catálogo de estudio** | Los seis satélites que el club sigue (§3 de `03_arquitectura.md`). El club no es dueño de ningún satélite |
| **Socio** | Integrante del club, usuario final del panel |

### 1.4 Referencias
1. Enunciado del examen extemporáneo, Unidad 3 (Visualización de datos, UPY).
2. IEEE Std 830-1998, *Recommended Practice for Software Requirements Specifications*.
3. Documentación de la API de N2YO: https://www.n2yo.com/api/
4. Documentos del proyecto: `02_objetivos.md`, `03_arquitectura.md`, `04_diseno.md`, `05_memoria.md`, `06_anexo_ia.md`.

### 1.5 Visión general del documento
- §2 describe el producto, sus usuarios y sus restricciones.
- §3 lista los requerimientos específicos: interfaces, funciones y atributos de calidad.
- §4 modela los casos de uso.
- §5 muestra los flujos principales.
- §6 relaciona cada punto del enunciado con un requerimiento y con su evidencia.
- §7 define los criterios de aceptación.

---

## 2. Descripción general

### 2.1 Perspectiva del producto
Es un producto nuevo e independiente. Hoy los socios consultan predicciones de paso en sitios dispersos (N2YO, Heavens-Above, Gpredict) y planean las sesiones a mano. Na'at Ka'an reúne esa información en un solo lugar, para un solo observador: la UPY (Ucú, Yucatán; 21.03° N, 89.75° O).

```mermaid
flowchart LR
    N2YO[(API N2YO)] --> ING[Ingesta<br/>Apache Airflow]
    ING --> DB[(PostgreSQL)]
    DB --> WEB[Panel web<br/>Shiny for Python]
    WEB --> S([Socio del club])
    WEB --> P([Profesor / evaluador])
```

### 2.2 Funciones del producto
| Sección | Pregunta que responde | Funciones principales |
|---|---|---|
| Inicio (globo) | ¿Dónde están los satélites respecto a la UPY? | Globo en vivo, alcance de la UPY, próximo paso |
| 1 · Now | ¿Qué hay sobre nosotros ahora? | Radar del cielo, conteo sobre el horizonte, estado de la ISS, régimen orbital |
| 2 · Windows | ¿Cuándo es mi próxima oportunidad? | Línea de tiempo de 48 h, pasos por hora, filtros |
| 3 · Get ready | ¿Hacia dónde apunto, a qué altura y con qué? | Selección de paso, trayectoria en el cielo, elevación minuto a minuto, cuenta regresiva, frecuencias |
| 4 · Learn | ¿Por qué pasan cuando pasan? | Ley de Kepler, bandas de latitud, glosario |

### 2.3 Características de los usuarios
| Perfil | Experiencia | Necesidad principal | Dato decisivo |
|---|---|---|---|
| **Radioaficionado** | Media o alta en radio; conoce frecuencias y modos | Recibir señales o hacer contactos | Ventana de paso, elevación máxima, azimut de entrada y salida, frecuencia, Doppler |
| **Fotógrafo del cielo** | Media en fotografía; baja en mecánica orbital | Capturar la ISS u otros satélites brillantes | Pasos visibles, magnitud, duración, dirección |
| **Aprendiz / nuevo integrante** | Baja | Entender qué ve y por qué | Altitud, periodo, inclinación, glosario |
| **Profesor (evaluador)** | Alta | Navegar el panel desde su casa y verificar los requisitos | URL pública, datos vigentes |

El uso típico es **de noche, al aire libre y desde el celular**, justo antes de una sesión de observación.

### 2.4 Restricciones
| ID | Restricción | Origen |
|---|---|---|
| R-01 | El panel se construye con **Shiny** (se usa Shiny for Python, de Posit) | Enunciado |
| R-02 | La orquestación de los workflows usa **Apache Airflow** | Enunciado |
| R-03 | Las visualizaciones se actualizan **cada 60 segundos** | Enunciado |
| R-04 | **No** se usa un mapa con puntos como visualización | Enunciado |
| R-05 | Única fuente de datos: API de N2YO, con licencia gratuita (requiere registro) y límites de llamadas por hora | Enunciado y N2YO |
| R-06 | El panel debe ser accesible **en línea**, no solo en local | Enunciado (criterio Desarrollo) |
| R-07 | Entrega: 10-dic-2026, 17:00. Presentación: 11-dic-2026, 14:00 (Teams) | Enunciado |
| R-08 | La API key no puede estar en el repositorio | Buenas prácticas de seguridad |

### 2.5 Suposiciones y dependencias
- La API de N2YO está disponible y mantiene su formato de respuesta.
- El servidor que aloja el sistema (hoy, un equipo con Docker publicado mediante un túnel de Cloudflare) está encendido durante la evaluación.
- El estado operativo de cada satélite (si transmite o no) no lo da N2YO; se verificó por separado en SatNOGS el 07-dic-2026.
- Las predicciones de N2YO se aceptan como verdad; el sistema no las corrige.

### 2.6 Fuera de alcance
- Control de antenas o rotores.
- Cuentas de usuario o personalización por socio.
- Histórico de largo plazo y análisis de tendencias.
- Predicción meteorológica o de nubosidad.
- Sustituir software especializado de seguimiento (Gpredict, Orbitron).

---

## 3. Requerimientos específicos

Prioridad: **A** = obligatorio (lo exige el enunciado o sin él no se responde una pregunta clave), **M** = importante, **B** = deseable.

### 3.1 Interfaces externas

| ID | Tipo | Requerimiento |
|---|---|---|
| IE-01 | Usuario | Interfaz web de una sola página con scroll, navegable desde un navegador moderno de escritorio o de celular, sin instalar nada |
| IE-02 | Usuario | Tema oscuro, apto para uso nocturno al aire libre (no deslumbra ni arruina la adaptación del ojo a la oscuridad) |
| IE-03 | Software | Consumo de la API REST de N2YO v1 por HTTPS, con los endpoints `tle`, `positions`, `above`, `radiopasses` y `visualpasses` |
| IE-04 | Software | Base de datos PostgreSQL compartida entre la ingesta (lectura y escritura) y el panel (solo lectura) |
| IE-05 | Comunicaciones | El panel se sirve por HTTP en un solo puerto público; Airflow y PostgreSQL no son accesibles desde fuera del servidor |
| IE-06 | Hardware | No requiere hardware especial; el socio usa sus propios equipos de radio o cámara fuera del sistema |

### 3.2 Requerimientos funcionales

| ID | Requerimiento | Prioridad | Sección |
|---|---|---|---|
| RF-01 | Mostrar cuántos objetos de radioaficionado (categoría 18 de N2YO) hay sobre el horizonte de la UPY | A | Now |
| RF-02 | Mostrar la posición actual (azimut y elevación) de los seis satélites de estudio en un radar del cielo, distinguiendo los que están iluminados por el Sol | A | Now |
| RF-03 | Listar los pasos de radio y visibles de las próximas 48 h en una línea de tiempo, con un color distinto para cada actividad | A | Windows |
| RF-04 | Permitir filtrar los pasos por actividad (radio / foto) y por satélite | M | Windows |
| RF-05 | Para el paso que el socio elija, mostrar: dirección de entrada, punto más alto y salida; elevación máxima; duración y cuenta regresiva | A | Get ready |
| RF-06 | Mostrar la trayectoria del paso en el cielo y su elevación minuto a minuto, con el umbral útil de 10° | A | Get ready |
| RF-07 | Mostrar la frecuencia de bajada, el modo y el corrimiento Doppler máximo (radio), o el brillo y un consejo de exposición (foto) | M | Get ready |
| RF-08 | Mostrar los parámetros orbitales derivados del TLE (altitud, periodo, inclinación) en formato comparativo | A | Learn |
| RF-09 | Mostrar en un globo en vivo la posición y la órbita de los seis satélites respecto a la UPY, con las coordenadas de la UPY | M | Inicio |
| RF-10 | Indicar en todo momento la hora de los datos y avisar si tienen más de 2 minutos de antigüedad | A | Barra superior |
| RF-11 | Abrir cada sección con una conclusión en una frase, narrada por una mascota | M | Todas |
| RF-12 | Mostrar datos curiosos calculados a partir de los datos reales (p. ej. elevación en "puños", amaneceres por día) | B | Todas |
| RF-13 | Ofrecer un tour guiado en la primera visita, repetible desde la barra superior | B | Todas |
| RF-14 | Inferir si AO-91 probablemente está operando (iluminado = probablemente sí) y presentarlo como inferencia | B | Now, Get ready |

### 3.3 Requerimientos de la ingesta de datos

| ID | Requerimiento | Prioridad |
|---|---|---|
| RD-01 | Consultar posiciones y objetos sobre la UPY **cada minuto** | A |
| RD-02 | Consultar TLE y pasos de radio y visibles **cada hora** | A |
| RD-03 | Convertir los tiempos Unix a UTC al guardar y a hora de Mérida al mostrar | A |
| RD-04 | Tratar los valores especiales de la API (`mag = 100000` → nulo; llave `passes` ausente → lista vacía) | A |
| RD-05 | Calcular la duración de los pasos de radio (`fin − inicio`), que la API no incluye | A |
| RD-06 | Calcular la trayectoria de cada paso cada 10 s a partir del TLE | M |
| RD-07 | Guardar cada carga en una sola transacción, para que un fallo no deje datos a medias | A |
| RD-08 | Registrar cada llamada a la API y su contador de transacciones | M |
| RD-09 | Borrar los datos que superen su periodo de retención (diariamente) | M |

### 3.4 Requerimientos de rendimiento

| ID | Requerimiento |
|---|---|
| RR-01 | Las visualizaciones se refrescan cada **60 s** sin recargar la página |
| RR-02 | El consumo de la API respeta los límites de N2YO y **no depende del número de visitantes** (el panel nunca llama a la API) |
| RR-03 | Los datos mostrados tienen menos de 2 minutos de antigüedad en operación normal |
| RR-04 | El refresco no provoca parpadeos de página completa: solo cambia lo que cambió |

### 3.5 Restricciones de diseño
| ID | Restricción |
|---|---|
| RDi-01 | Paleta, tipografía y gráficos coherentes con el público (aficionados al espacio y la radio) y con el uso nocturno (`04_diseno.md` §5–§6) |
| RDi-02 | Colores de radio y foto distinguibles con daltonismo (ΔE ≥ 8, validado) |
| RDi-03 | Estructura narrativa de storytelling: contexto → oportunidad → acción → aprendizaje |
| RDi-04 | Los ajustes que pueden pedirse en la presentación (refresco, colores, horizonte, catálogo) están centralizados en `app/config.py` y en la tabla `satellites` |

### 3.6 Atributos de calidad

| ID | Atributo | Requerimiento |
|---|---|---|
| RC-01 | Disponibilidad | El panel está en línea durante el periodo de evaluación; los contenedores se reinician solos si fallan (`restart: always`) |
| RC-02 | Confiabilidad | Las tareas de Airflow se reintentan automáticamente; un fallo de la API no borra los últimos datos válidos |
| RC-03 | Seguridad | La API key y las contraseñas viven solo en `.env` (fuera del repositorio); el panel usa un usuario de base de datos de solo lectura |
| RC-04 | Mantenibilidad | Código modular (un módulo de Shiny por sección), con docstrings y pruebas automatizadas de la limpieza de datos |
| RC-05 | Portabilidad | Todo el sistema se levanta con un solo comando (`docker compose up -d --build`) en cualquier equipo con Docker |
| RC-06 | Usabilidad | Diseño adaptable: legible en celular (≤ 900 px) sin desplazamiento horizontal |
| RC-07 | Accesibilidad | El significado nunca depende solo del color; las animaciones se desactivan con "reducir movimiento" |

---

## 4. Casos de uso

### 4.1 Diagrama de casos de uso

```mermaid
flowchart LR
    R(["👤 Radioaficionado"])
    F(["👤 Fotógrafo"])
    A(["👤 Aprendiz"])
    T(["⏱ Airflow<br/>(actor de sistema)"])

    subgraph SYS["Sistema Na'at Ka'an"]
        UC1((CU-01<br/>Consultar el cielo actual))
        UC2((CU-02<br/>Buscar la próxima ventana))
        UC3((CU-03<br/>Preparar un paso))
        UC4((CU-04<br/>Aprender mecánica orbital))
        UC5((CU-05<br/>Actualizar los datos))
    end

    R --- UC1
    R --- UC2
    R --- UC3
    F --- UC1
    F --- UC2
    F --- UC3
    A --- UC1
    A --- UC4
    T --- UC5
    UC2 -. «include» .-> UC1
    UC3 -. «extend» .-> UC2
```

### 4.2 Especificación de casos de uso

**CU-01 · Consultar el cielo actual**
| Campo | Descripción |
|---|---|
| Actores | Radioaficionado, fotógrafo, aprendiz |
| Precondición | La ingesta corrió en los últimos 2 minutos |
| Flujo principal | 1. El socio abre la URL. 2. Ve el globo con los seis satélites y el alcance de la UPY. 3. Baja a *Now*. 4. El radar muestra qué satélites están sobre el horizonte y cuándo llega cada uno de los demás |
| Flujo alterno | 2a. Si los datos tienen más de 2 min, la barra superior muestra "Stale" con la hora del último dato |
| Postcondición | El socio sabe si hay algo sobre la UPY y cuál es su próxima oportunidad |
| Requerimientos | RF-01, RF-02, RF-09, RF-10 |

**CU-02 · Buscar la próxima ventana**
| Campo | Descripción |
|---|---|
| Actores | Radioaficionado, fotógrafo |
| Flujo principal | 1. El socio va a *Windows*. 2. Filtra por actividad (radio o foto) y, si quiere, por satélite. 3. La línea de tiempo y la frase del narrador se actualizan con los pasos filtrados |
| Flujo alterno | 2a. Si no hay pasos con esos filtros, se muestra un mensaje en lugar de un gráfico vacío |
| Postcondición | El socio elige qué paso aprovechar |
| Requerimientos | RF-03, RF-04, RF-11 |

**CU-03 · Preparar un paso**
| Campo | Descripción |
|---|---|
| Actores | Radioaficionado, fotógrafo |
| Precondición | Existe al menos un paso futuro |
| Flujo principal | 1. El socio va a *Get ready* y elige un paso. 2. Ve hacia dónde mirar, qué tan alto subirá (en grados y en "puños") y qué escuchará o verá. 3. Revisa la trayectoria y la elevación minuto a minuto. 4. Usa la cuenta regresiva para salir a tiempo |
| Flujo alterno | 1a. Si aún no está calculada la trayectoria de 10 s, se dibuja una aproximada de 3 puntos y se avisa |
| Postcondición | El socio sabe hacia dónde apuntar la antena o la cámara y cuánto tiempo tiene |
| Requerimientos | RF-05, RF-06, RF-07, RF-14 |

**CU-04 · Aprender mecánica orbital**
| Campo | Descripción |
|---|---|
| Actores | Aprendiz |
| Flujo principal | 1. El aprendiz va a *Learn*. 2. Ve que los seis satélites caen sobre la curva de Kepler (más alto = más lento). 3. Ve qué satélites alcanzan la latitud de la UPY según su inclinación. 4. Abre el glosario si necesita un término |
| Requerimientos | RF-08, RF-12 |

**CU-05 · Actualizar los datos** (actor de sistema)
| Campo | Descripción |
|---|---|
| Actor | Airflow (programador de tareas) |
| Flujo principal | Cada minuto: posiciones y objetos sobre la UPY. Cada hora: TLE, pasos y trayectorias. Cada día: purga de datos viejos |
| Flujo alterno | Si la API responde con error, la tarea falla sin escribir y Airflow la reintenta |
| Requerimientos | RD-01 a RD-09, RR-02 |

---

## 5. Flujos principales

### 5.1 Ingesta de datos (CU-05)

```mermaid
flowchart TD
    A([Airflow dispara el DAG]) --> B{¿Qué DAG?}
    B -->|cada minuto| C[positions × 6 satélites<br/>+ above categoría 18]
    B -->|cada hora| D[TLE × 6<br/>+ radiopasses + visualpasses]
    B -->|cada día| M[Purgar datos vencidos]
    C --> E{¿La API respondió<br/>sin error?}
    D --> E
    E -->|no| F[La tarea falla<br/>sin escribir nada] --> G[Airflow reintenta]
    G --> E
    E -->|sí| H[Limpiar: Unix → UTC,<br/>centinelas → nulo,<br/>duración de radio]
    H --> I[(Guardar en PostgreSQL<br/>en una sola transacción)]
    I --> J[Registrar la llamada<br/>en api_log]
    D -.-> K[Calcular trayectorias<br/>cada 10 s con skyfield] --> I
```

### 5.2 Refresco del panel (RR-01)

```mermaid
sequenceDiagram
    autonumber
    participant S as Socio (navegador)
    participant P as Panel Shiny
    participant DB as PostgreSQL
    S->>P: Abre la URL
    P->>DB: Consultas de solo lectura
    DB-->>P: Datos limpios
    P-->>S: Página con gráficas
    loop cada 60 s
        P->>P: El temporizador invalida las salidas
        P->>DB: Vuelve a consultar
        DB-->>P: Datos nuevos
        P-->>S: Solo las salidas que cambiaron (transición suave)
    end
```

### 5.3 Recorrido del socio (storytelling)

```mermaid
flowchart LR
    H["Inicio<br/>El cielo sobre la UPY<br/>cambia cada minuto"] --> N["1 · Now<br/>Contexto:<br/>¿qué hay ahora?"]
    N --> W["2 · Windows<br/>Tensión:<br/>las ventanas son cortas"]
    W --> G["3 · Get ready<br/>Acción:<br/>apunta aquí, a esta hora"]
    G --> L["4 · Learn<br/>Cierre:<br/>por qué pasa cuando pasa"]
```

---

## 6. Matriz de trazabilidad contra el enunciado

| # | Punto del enunciado | Requerimiento | Cómo se cumple | Evidencia | Estado |
|---|---|---|---|---|---|
| E-01 | Panel dinámico en **Shiny** con datos de la API de N2YO | R-01, IE-03 | Shiny for Python; la ingesta consume 5 endpoints de N2YO | `app/`, `airflow/dags/satpanel/n2yo.py` | ✅ |
| E-02 | Público: Club de Radioastronomía y Observación Satelital UPY (radio, fotografía, seguimiento, aprendizaje) | §2.3 | Un perfil de usuario y una sección por cada actividad del club | Este documento, §2.2–2.3 | ✅ |
| E-03 | Estructura narrativa con buenas prácticas de **storytelling** | RDi-03, RF-11 | Idea central + cuatro actos; cada sección abre con su conclusión, narrada por una mascota | `04_diseno.md` §1; §5.3 de este documento | ✅ |
| E-04 | Gráficos, paleta y fuentes **consistentes con el público** | RDi-01, RDi-02 | Tema nocturno de consola espacial, paleta validada para daltonismo, tipografías técnicas | `04_diseno.md` §5–§7, §12 | ✅ |
| E-05 | Actualización **cada 60 s** | R-03, RR-01, RD-01 | `REFRESH_S = 60` en el panel y DAG `n2yo_realtime` cada minuto | `app/config.py`, `airflow/dags/dag_realtime.py` | ✅ |
| E-06 | Arquitectura con **Airflow** | R-02 | 3 DAGs (cada minuto, cada hora, diario) | `airflow/dags/`; `03_arquitectura.md` §6 | ✅ |
| E-07 | Documentación: análisis de requerimientos | — | Este documento | `01_requerimientos.md` | ✅ |
| E-08 | Documentación: identificación de objetivos | — | Objetivo general, idea central, objetivos específicos con indicadores | `02_objetivos.md` | ✅ |
| E-09 | Documentación: manipulación y arquitectura de datos | — | Componentes, modelo de datos, limpieza, DAGs, presupuesto de llamadas, despliegue | `03_arquitectura.md` | ✅ |
| E-10 | Documentación: memoria con análisis retrospectivo | — | Cronología, decisiones evaluadas, cambios de rumbo, problemas de datos | `05_memoria.md` | ⚠️ falta completar §6 "Qué haríamos distinto" |
| E-11 | **No** un mapa con puntos | R-04 | Las posiciones se muestran en coordenadas del observador (radar, cielo polar). El globo muestra seis satélites con trayectoria y responde una pregunta concreta | `04_diseno.md` §4 | ✅ (el globo se justifica explícitamente) |
| E-12 | Uso de IA solo en las fases permitidas | — | El profesor autorizó el uso de IA sin restricciones por el plazo | `06_anexo_ia.md` | ⚠️ falta adjuntar la evidencia de esa autorización |
| E-13 | Captura o enlace de la conversación con la IA, prompts y cómo ayudó | — | Anexo con los prompts reales y su explicación | `06_anexo_ia.md` | ⚠️ faltan las capturas o enlaces |
| E-14 | Entrega del **código** | — | Repositorio en GitHub | README | ✅ |
| E-15 | Acceso **en línea**, no en local | R-06, RC-01 | Servidor con Docker publicado con un túnel de Cloudflare | URL en el README | ✅ (depende de que el servidor esté encendido) |
| E-16 | Presentación: contenido, arquitectura y una **modificación en vivo** | RDi-04, RC-04 | Ajustes centralizados en `app/config.py` | `05_memoria.md` | ⏳ ensayo pendiente |

---

## 7. Criterios de aceptación
1. El profesor abre la URL pública desde su casa y ve datos con menos de 2 minutos de antigüedad (RF-10, RR-03).
2. Cada pregunta de §2.2 se responde en una sección identificable del panel.
3. Los tres DAGs de Airflow corren sin fallos durante el periodo de evaluación.
4. Las pruebas automatizadas pasan: `uv run pytest`.
5. El panel se lee sin desplazamiento horizontal en un celular (RC-06).
6. Ninguna visualización es un mapa con puntos (R-04).

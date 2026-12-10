# 04 · Diseño visual y narrativo

**Versión:** 3.0 (09-dic-2026) · consola Na'at Ka'an (ver §12). La versión 2.1 se llamaba "UPY STAR"; la versión 1.0 (07-dic) usaba un tema oscuro con acento rojo e Inter; se reemplazó tras prototipar en Figma (ver §11).

## 1. Estructura narrativa
El panel es **una sola página con scroll** (no pestañas): las pestañas rompen el orden del relato. Una barra fija permite saltar entre secciones. En la documentación las secciones se nombran en español y, entre paréntesis, con su nombre en la interfaz (inglés). Cada sección abre con su **conclusión en una frase**, dicha por una mascota narradora, y después muestra la evidencia.

| # | Sección | Momento del relato | Pregunta | Narrador |
|---|---|---|---|---|
| — | Inicio (hero) | Idea central | *"El cielo sobre la UPY cambia cada minuto"* + globo en vivo | — |
| 1 | **Ahora** (*Now*) | Contexto | ¿Qué hay sobre nosotros en este momento? | Xook |
| 2 | **Ventanas** (*Windows*) | Tensión: las oportunidades son cortas | ¿Cuándo es mi próxima oportunidad? | Xook |
| 3 | **Prepárate** (*Get ready*) | Resolución / llamada a la acción | ¿Hacia dónde apunto y cuánto dura? | Ek' |
| 4 | **Aprende** (*Learn*) | Cierre / profundización | ¿Por qué pasa cuando pasa? | Lu'um |

## 2. Identidad: Na'at Ka'an
- **Nombre:** Na'at Ka'an ("entender el cielo" en maya yucateco) · Observatorio satelital del Club de Radioastronomía UPY. Sustituye a "UPY STAR" para ligar la marca al logo maya y a las mascotas; la UPY se menciona como institución, no en el nombre. Conviene que un hablante de maya confirme la escritura.
- **Logo:** El Caracol de Chichén Itzá, observatorio astronómico maya, dentro de un círculo nocturno con una órbita moderna y un satélite. Une la astronomía maya con la observación satelital que hace el club; funciona como insignia (al estilo del emblema de la NASA) y a 16 px como favicon.
- **Mascotas** (nombres en maya yucateco):
  - **Xook** ("contar, leer, estudiar"): un CubeSat; narra Ahora y Ventanas.
  - **Ek'** ("estrella"): un astronauta; narra Prepárate.
  - **Lu'um** ("tierra"): un planeta; narra Aprende.

## 3. Wireframe (versión 3.0, consola)
Los textos del panel están en inglés (§12). Las gráficas ocupan el centro de cada sección; el texto se reduce a la frase del narrador y a lecturas cortas.

```
┌──────────────────────────────────────────────────────────────────────────┐
│ [Caracol] NA'AT KA'AN       Now · Windows · Get ready · Learn  [Replay tour] (( Live 21:24 │
├──────────────────────────────────────────────────────────────────────────┤
│ NA'AT KA'AN · "UNDERSTANDING THE SKY" IN MAYA · UPY   [sat] SO-50        │
│ The sky                         ╭──────────────╮      [sat] ISS          │
│ over the UPY                   ╱ Tierra en vivo ╲                        │
│ changes every                 │  (( UPY · 21.03° N · 89.75° W ))         │
│ minute.                        ╲ órbitas + estelas ╱      NEXT: RS-44    │
│                                 ╰──────────────╯          in 43 min      │
├──────────────────────────────────────────────────────────────────────────┤
│ 01 · NOW   (Xook) «Right now 53 amateur-radio satellites are over…»      │
│ ┌ UPY RADAR · LIVE SKY ───────────────┐ ┌ 53 above the horizon ┐         │
│ │  radar polar: N/E/S/W, cenit al     │ │ ISS −31° · sunlit    │         │
│ │  centro, anillo exterior = llegadas │ │ in 43 min · RS-44    │         │
│ │  + barrido animado                  │ │ Orbit regime (barras)│         │
│ └─────────────────────────────────────┘ └──────────────────────┘         │
│ [Oldest object overhead: 61 years] [Tracked satellites in sunlight: 6/6] │
├──────────────────────────────────────────────────────────────────────────┤
│ 02 · WINDOWS (Xook) «Next 48 h: 23 radio windows and 8 photo windows…»   │
│ [✓ Radio] [✓ Photo] [All satellites ▾]                                   │
│ ┌ WINDOWS · NEXT 48 H: pasos por hora (barras) sobre Gantt de 48 h ─────┐│
├──────────────────────────────────────────────────────────────────────────┤
│ 03 · GET READY (Ek') «Best pass in the next 24 h: …»                     │
│ [Pick a pass ▾]   RS-44 · radio pass · 22:07 → 22:16 → 22:26   00:41:40 │
│ [Where to look NNW→SSW] [How high 33° ≈ 3 fists] [What you'll hear MHz] │
│ ┌ Your sky · seen from below ┐ ┌ Elevation · minute by minute ────────┐ │
├──────────────────────────────────────────────────────────────────────────┤
│ 04 · LEARN (Lu'um) «The ISS flies at 417 km…»                            │
│ ┌ Higher = slower · Kepler's law ┐ ┌ Who can pass over the UPY? ──────┐ │
│ [km recorridos en vivo] [sunrises per day] [orbital speed]              │
│ ▸ Glossary and full explanation                                          │
└──────────────────────────────────────────────────────────────────────────┘
```

## 4. Hero: globo terrestre en vivo
- **Qué dice:** dónde está cada uno de los seis satélites de estudio **ahora mismo respecto a la UPY**. El círculo verde punteado es el alcance de la UPY: el satélite que entra en él se puede escuchar o ver. Si alguno está sobre el horizonte, se pinta en ámbar con una línea hacia la UPY y su elevación aparece en grande; si no, se muestra la próxima pasada.
- **Datos:** posiciones calculadas con `skyfield` a partir del TLE guardado (15 min atrás y 95 min adelante, cada 30 s). No gasta llamadas a la API. El navegador interpola entre muestras, así que el movimiento es continuo.
- **Elementos:** costas reales (Natural Earth 110 m), sombra de la noche según la hora real, satélites como íconos orientados en su dirección de vuelo, estela brillante del pasado y órbita futura atenuada. Se puede girar arrastrando.
- **Altura exagerada:** la altura de las órbitas se exagera (×1.2 + margen) para que se lean; la ISS real va casi pegada a la superficie.

**Sobre la exclusión "mapa con puntos":** el globo no es un mapa de puntos. No muestra miles de objetos sueltos, sino seis satélites con identidad, trayectoria, dirección y estado. Su pregunta es **quién está al alcance de la UPY**, y la responde con el círculo de alcance, la línea de visión y la cifra. El análisis detallado del paso (azimut y elevación) sigue en coordenadas del observador, en Prepárate.

## 5. Paleta "Noche"
Validada con el verificador del skill *dataviz* en modo oscuro: radio vs foto ΔE 30.6 con visión normal y 26.3 con protanopia (meta ≥ 8). Los tonos de la propuesta original (`#38BDF8`, `#F59E0B`) fallaban la banda de luminosidad y se ajustaron.

| Uso | Color | Nota |
|---|---|---|
| Fondo (espacio) | `#06080D` | Casi negro, con estrellas animadas |
| Superficie (consola) | `#0E131F` | Tarjetas |
| Rejilla y bordes | `#1E293B` | Recesivos |
| Texto principal (señal) | `#F1F5F9` | |
| Texto secundario (eco) | `#94A3B8` | |
| **Serie: Radio** | `#0EA5E9` | Siempre el mismo color para radio |
| **Serie: Foto / visible** | `#D97706` | Siempre el mismo color para foto; también "satélite sobre la UPY" en el globo |
| **En vivo / ahora** | `#10B981` | Línea "now", pastilla "Live", la UPY en el globo. Nunca es serie de datos |
| Datos atrasados | `#F43F5E` | Solo el aviso de datos viejos |

## 6. Tipografía
| Uso | Fuente | Razón |
|---|---|---|
| Marca "Na'at Ka'an" | **Michroma** | Extendida y geométrica, de aire aeroespacial |
| Titulares y cifras grandes | **Syne** ExtraBold | Mucha personalidad en tamaños grandes |
| Texto | **Space Grotesk** | Legible, con un toque técnico |
| Cifras, frecuencias, horas | **JetBrains Mono** | Las cifras tabulares no "bailan" al actualizarse cada minuto |

## 7. Lenguaje visual
- **Glifos propios en lugar de emojis** (`app/glyphs.py`). Todos usan el mismo trazo y se dibujan con órbitas, horizontes y fases:
  - iluminado y en sombra, que reemplazan a ☀ y ☾;
  - sobre y bajo el horizonte, que reemplazan a ▲ y ▼;
  - en vivo, que reemplaza a ●;
  - datos atrasados, que reemplaza a ⚠.

  Siempre van con texto; el significado nunca depende solo del color.
- **Datos curiosos de las mascotas:** lecturas con una cifra grande; la frase que la traduce a algo cotidiano aparece al pasar el cursor (ver §8 y §12).
- **Menos texto:** una frase por sección (la del narrador). Las explicaciones largas se pliegan ("LEO, MEO, GEO, HEO?", "Glossary and full explanation").
- **Etiquetas de actividad:** pastillas con contorno del color de la serie.

## 8. Datos curiosos (hallazgos)
Cada cifra sale de los datos reales y se recalcula con cada refresco (`app/insights.py`, funciones puras con autoverificación). Su papel en el relato es traducir el dato técnico a una experiencia: años, puños, amaneceres, kilómetros.

| Sección | Mascota | Dato | Cómo se calcula | Para qué sirve |
|---|---|---|---|---|
| Ahora | Xook | Edad del objeto más antiguo sobre la UPY (p. ej. OSCAR 6, 54 años) | Fecha de lanzamiento mínima en `above_snapshot` | Asombro: hay satélites de 1972 que siguen pasando |
| Ahora | Xook | Cuántos de los seis satélites de estudio reciben luz del Sol | `eclipsed` de la última posición | Liga iluminación con visibilidad y con la inferencia de AO-91 |
| Ventanas | Xook | Pasadas de la ISS visibles a simple vista vs. totales | Pasos `visual` / todos los de la ISS | Explica por qué hay pocas oportunidades de foto |
| Ventanas | Xook | Satélite con más ventanas en 48 h | Conteo de pasos por satélite | Recomendación para principiantes |
| Prepárate | Ek' | Elevación máxima en "puños" | elevación ÷ 10° | Convierte grados en un gesto para apuntar sin instrumentos |
| Prepárate | Ek' | Corrimiento Doppler máximo (kHz) | f · v / c, con v = √(μ / (R + h)) | Consejo práctico de sintonía para radio |
| Aprende | Lu'um | Km recorridos desde que se abrió la página (contador en vivo) | Velocidad orbital × tiempo | Hace tangible la velocidad orbital |
| Aprende | Lu'um | Amaneceres al día | 1 440 ÷ periodo | Consecuencia cotidiana del periodo orbital |

## 9. Movimiento
| Elemento | Qué hace | Accesibilidad |
|---|---|---|
| Animación de entrada (`intro.js`) | ~6 s: tres órbitas se dibujan alrededor del Caracol y aparece "NA'AT KA'AN" | En cada carga de la página; se salta con clic o Esc; desactivada con "reducir movimiento" |
| Tour guiado (`tour.js`) | 6 pasos narrados por las mascotas la primera visita | "Skip tour", Esc, flecha →; botón "Replay tour" |
| Fondo estrellado (`starfield.js`) | 3 capas de estrellas a 8/16/32 px por minuto con titileo | Estático con "reducir movimiento" |
| Globo (`globe.js`) | Satélites en tiempo real, pulso de la UPY | Redibuja 1 vez por segundo con "reducir movimiento" |
| Mascotas (`motion.js`) | Flotan suavemente; cuando cambia su frase, el avatar hace un gesto y la burbuja aparece | Sin animación con "reducir movimiento" |
| Entrada al hacer scroll | Cada bloque sube y aparece la primera vez que entra en pantalla | Todo visible de inmediato con "reducir movimiento" |
| Refresco suave | Se desactiva el atenuado de Shiny; solo lo que cambió hace una transición corta y las cifras cuentan del valor anterior al nuevo | Cambio directo con "reducir movimiento" |

**Por qué el refresco suave:** con datos que cambian cada minuto, un parpadeo de toda la página llama la atención sobre el mecanismo y no sobre el dato. La transición indica *qué* cambió sin interrumpir la lectura.

## 10. Reglas de los gráficos
- Las identidades (radio/foto) llevan siempre **leyenda o etiqueta directa**, no solo color.
- Tooltip al pasar el cursor en todos los gráficos.
- Un eje por gráfico; magnitudes distintas van en gráficos separados.
- Rejilla y ejes recesivos; las etiquetas usan los colores de texto, no el de la serie.
- Las horas siempre se muestran en hora local de Mérida.

## 11. Proceso
El rediseño se prototipó en Figma: fundamentos (variables, estilos, componentes), panel principal, ficha de cada gráfica, tour guiado y contraste contra los requisitos. Se compararon cinco direcciones de logo y cuatro de hero (cúpula del cielo, reloj orbital, cascada de radio y globo en vivo). Se eligieron El Caracol y el globo en vivo.

## 12. Consola Na'at Ka'an (v3.0)
**Por qué:** la versión 2.1 tenía demasiado texto; la revisión pidió que las gráficas fueran las protagonistas, "como el panel de un astronauta".

| Sección | Gráfica protagonista | Apoyo |
|---|---|---|
| Ahora | **Radar del cielo**: cada satélite en su azimut y elevación reales; centro = cenit, anillo exterior = bajo el horizonte con su próxima llegada; relleno = iluminado | Columna con 3 lecturas (sobre el horizonte, ISS, próximo paso) y barras de régimen orbital |
| Ventanas | **Franja por hora** (pasos por hora, apilados radio/foto) alineada sobre el Gantt de 48 h | Filtros en una barra |
| Prepárate | **Cielo visto desde abajo** + **elevación minuto a minuto** | Barra del paso con cuenta regresiva y 3 lecturas (dónde, qué tan alto, qué verás/escucharás) |
| Aprende | **Curva de Kepler** (altitud vs periodo, T² ∝ a³) + **bandas de latitud** (quién alcanza los 21° N de la UPY) | Ambas líneas de referencia en naranja para destacar sobre los datos azules |

- **Lecturas en lugar de párrafos:** cada dato curioso es una lectura con número grande; la explicación de la mascota aparece al pasar el cursor o con el teclado (foco).
- **Detalle plegado:** catálogo, glosario, ficha técnica y explicación larga van en bloques desplegables.
- **Idioma:** la interfaz está en inglés; los valores del catálogo que vienen en español de la base se traducen al mostrarse (`config.en`).
- **Redacción:** el club no tiene satélites propios; el panel habla de *los seis satélites que estudia el club*.
- **Globo:** etiqueta de la UPY con coordenadas (21.03° N · 89.75° W).
- **Móvil (≤ 900 px):** todo en una columna, sin scroll horizontal; menú como fila deslizable; mensaje de la mascota bajo el avatar; se ocultan el botón del tour y el barrido del radar.

# 06 · Anexo: uso de asistentes de IA

**Versión:** 1.0 (09-dic-2026)

> **Autorización.** El enunciado limita la IA a depurar código, acelerar sintaxis repetitiva y ayudar en la publicación. Por limitaciones de tiempo, el profesor autorizó usarla sin restricciones en este proyecto.
> *(Adjuntar aquí la evidencia: captura del mensaje o correo del profesor.)*

## 1. Herramientas
| Herramienta | Uso |
|---|---|
| **Claude Code** (Anthropic), en terminal | Planeación, código, documentación, verificación en el navegador |
| Subagentes de Claude Code | Desarrollo en paralelo de las cuatro secciones del panel (fase 5) |
| Figma (conectado a Claude Code) | Prototipo del rediseño: fundamentos, logo, hero y fichas de gráficas |

## 2. Evidencia
- *(Capturas o enlaces de las conversaciones: planeación, pipeline, panel y diseño.)*
- Historial de commits del repositorio: cada cambio quedó registrado y fue aprobado antes de hacer el commit.

## 3. Cómo se usó por fase
| Fase | Qué se pidió | Cómo ayudó | Qué revisé o decidí yo |
|---|---|---|---|
| Planeación | Plan por fases, flujo de trabajo y convenciones (commits, docstrings) | Estructuró el proyecto en 8 fases, con una verificación por fase | Aprobé cada fase; definí las reglas de trabajo (aprobación paso a paso, commits propios) |
| Exploración de la API | Script para consultar los 5 endpoints y análisis de las respuestas | Detectó las particularidades de los datos (ver memoria §5) | Elegí el catálogo; decidí qué hacer con AO-91 |
| Arquitectura | Documento 03, modelo de datos y presupuesto de llamadas | Propuso el modelo y validó el presupuesto contra los límites | Aprobé `skyfield` y la arquitectura |
| Pipeline | Docker Compose, SQL, paquete de ingesta, DAGs y pruebas | Escribió el código y lo verificó contra la base real | Revisé el código; aprobé los commits |
| Panel | Esqueleto y cuatro secciones | Varios subagentes construyeron las secciones en paralelo a partir del mismo plan; luego se integraron y verificaron | *(Completar)* |
| Diseño (v2.1 → v3.0) | Rediseño, animaciones, consola, idioma, nombre y vista móvil | Ver §4 | Elegí la identidad, el logo, el nombre Na'at Ka'an y qué gráficas conservar; pedí cada corrección viendo el panel |
| Publicación | Opciones de hosting y túnel | Propuso el túnel de Cloudflare tras fallar las cuentas de nube | Elegí el túnel; lo dejo encendido para la evaluación |
| Documentación | Borradores de todos los documentos | Redacción inicial y revisión de consistencia | *(Completar: qué ajusté)* |

## 4. Prompts de diseño
Son los prompts reales de la etapa de diseño, en orden. El original está en español; la versión en inglés es una traducción hecha para este anexo.

| # | Prompt original | English translation | Resultado |
|---|---|---|---|
| D-1 | "…hay que ver el contenido de la pagina, esta un poco vacia… podemos utilizar los personajes que creamos para que den datos curiosos o informacion de insights… recuerda que debe tener storytelling, igual faltan las animaciones, de los personajes y del movimiento de la pagina… que cada ves que se refrescan los datos que no sea tan brusco…" | "…let's look at the page content, it feels a bit empty… we can use the characters we created to share fun facts or insights from the data… remember it needs storytelling; the characters and the page also need animation… and data refreshes shouldn't feel so abrupt…" | Datos curiosos calculados (`app/insights.py`), animaciones al hacer scroll y refresco suave |
| D-2 | "checa la distribucion de espacios para optimizar el espacio y has que los personajes se muevan con las animaciones que te habia compartido…" | "Review the spacing to make better use of space, and make the characters move with the animations I shared…" | Mascotas en SVG animado y distribución más compacta |
| D-3 | "cuando este en pantalla completa quiero que el planeta cubra todo el espacio… checa las graficas no se ven ahora… quiero animaciones que desplieguen los datos… revisa como teniamos anteriormente los datos y los insights en el figma… que el globo terraquio gire…" | "In full screen I want the planet to fill the whole tab… the charts aren't showing… I want scroll animations that unfold the data… check how we had the data and insights in Figma… and make the globe rotate…" | Globo a pantalla completa con giro suave; corrección de las gráficas ocultas; datos que se despliegan al hacer scroll |
| D-4 | "creo que tiene mucho texto, me gustaria que lo que predomine sean las graficas, que se vea como el panel de un astronauta… si tienes mas sugerencias de visualizaciones igual las podemos usar" | "It has too much text. I'd like the charts to dominate, like an astronaut's console… if you have more visualization ideas, we can use them" | Consola v3.0: radar del cielo, franja por hora, curva de Kepler y bandas de latitud |
| D-5 | "…ponle las cordenadas de la upy y hay que cambiar todo el texto de explicaciones al ingles, igual la animacion me gustaria verla cada ves que recargo la pagina y hacerla un poco mas lenta… dame propuestas para cambiar el nombre con algo en maya" | "…add the UPY coordinates, switch all explanatory text to English, play the intro on every reload and a bit slower… and give me Maya-language name ideas" | Coordenadas en el globo, interfaz en inglés, intro más lenta, cinco propuestas de nombre |
| D-6 | "estas lineas las puedes hacer naranja… el upy radar hazlo un poco mas largo… hay que hacer la pagina compatible con la vista mobil… vamos a ponerle de nombre Na'at Ka'an… el club no tiene ningun satelite propio…" | "Make these lines orange… make the UPY radar a bit taller… make the page mobile-friendly… let's name it Na'at Ka'an… the club doesn't own any satellite, so reword it…" | Líneas de referencia en naranja, radar más alto, vista móvil, nombre nuevo y redacción corregida |

## 5. Cómo se trabajó con varios agentes
En la fase 5 se usó un flujo con varios agentes:
1. La sesión principal escribió el plan del panel: secciones, datos de cada gráfica y convenciones.
2. Cada sección (Ahora, Ventanas, Prepárate, Aprende) se asignó a un subagente distinto, que trabajó en paralelo sobre su propio módulo de `app/sections/`.
3. La sesión principal integró los módulos, corrió las pruebas y revisó el resultado en el navegador.

El prompt que lanzó ese flujo fue: *"Utilizando el plan de trabajo que tenemos, orquesta los diferentes agentes…"* (*"Using the work plan we have, orchestrate the different agents…"*).

## 6. Otros prompts representativos
- "Necesito que hagamos la planeación del siguiente proyecto y definamos el workflow…"
- "Dame propuestas de qué podemos hacer con AO-91 y por qué ahorita no podemos conseguir la información…"
- "Levanta tú el stack y revisa los logs, conecta todo lo necesario para que funcione."

## 7. Controles que se aplicaron
- Ningún archivo ni commit se hizo sin aprobación previa.
- La IA no hizo push al repositorio ni aparece como coautora de los commits.
- La API key y las contraseñas no se versionaron (`.env` está en `.gitignore`). La API key quedó visible una vez en la conversación, así que se regenera antes de la entrega.
- Las cifras del panel se verificaron contra la base real y contra N2YO (p. ej. elevación máxima de un paso de la ISS: 82.77° calculada contra 82.76° de N2YO).

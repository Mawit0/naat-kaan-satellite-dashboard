# 06 · Appendix: use of AI assistants

**Version:** 1.2 (10-Dec-2026)

## 1. Tools
| Tool | Use |
|---|---|
| **Claude Code** (Anthropic), in the terminal | Planning, code, documentation, browser checks |
| Claude Code subagents | Parallel development of the dashboard's four sections (phase 5) |
| Figma (connected to Claude Code) | Redesign prototype: foundations, logo, hero and chart cards |

## 2. Evidence
![D-1](img/ia/d1_insights.jpg)

![D-1](img/ia/d1_motion.jpg)

![D-2](img/ia/d2_xook.jpg)

![D-2](img/ia/d2_styles.jpg)

![D-3](img/ia/d3_globe.jpg)

![D-4](img/ia/d4_now.jpg)

![D-5](img/ia/d5_globe.jpg)

![D-6](img/ia/d6_learn.jpg)

## 3. Design prompts
These are the real prompts from the design stage, in order. The original is in Spanish; the English version is a translation made for this appendix.

| # | Original prompt | English translation | Result |
|---|---|---|---|
| D-1 | "…hay que ver el contenido de la pagina, esta un poco vacia… podemos utilizar los personajes que creamos para que den datos curiosos o informacion de insights… recuerda que debe tener storytelling, igual faltan las animaciones, de los personajes y del movimiento de la pagina… que cada ves que se refrescan los datos que no sea tan brusco…" | "…let's look at the page content, it feels a bit empty… we can use the characters we created to share fun facts or insights from the data… remember it needs storytelling; the characters and the page also need animation… and data refreshes shouldn't feel so abrupt…" | Computed fun facts (`app/insights.py`), scroll animations and a smooth refresh |
| D-2 | "checa la distribucion de espacios para optimizar el espacio y has que los personajes se muevan con las animaciones que te habia compartido…" | "Review the spacing to make better use of space, and make the characters move with the animations I shared…" | Animated SVG mascots and a more compact layout |
| D-3 | "cuando este en pantalla completa quiero que el planeta cubra todo el espacio… checa las graficas no se ven ahora… quiero animaciones que desplieguen los datos… revisa como teniamos anteriormente los datos y los insights en el figma… que el globo terraquio gire…" | "In full screen I want the planet to fill the whole tab… the charts aren't showing… I want scroll animations that unfold the data… check how we had the data and insights in Figma… and make the globe rotate…" | Full-screen globe with a gentle spin; hidden charts fixed; data that unfolds on scroll |
| D-4 | "creo que tiene mucho texto, me gustaria que lo que predomine sean las graficas, que se vea como el panel de un astronauta… si tienes mas sugerencias de visualizaciones igual las podemos usar" | "It has too much text. I'd like the charts to dominate, like an astronaut's console… if you have more visualization ideas, we can use them" | v3.0 console: sky radar, hourly strip, Kepler curve and latitude bands |
| D-5 | "…ponle las cordenadas de la upy y hay que cambiar todo el texto de explicaciones al ingles, igual la animacion me gustaria verla cada ves que recargo la pagina y hacerla un poco mas lenta… dame propuestas para cambiar el nombre con algo en maya" | "…add the UPY coordinates, switch all explanatory text to English, play the intro on every reload and a bit slower… and give me Maya-language name ideas" | Coordinates on the globe, English UI, slower intro, five name proposals |
| D-6 | "estas lineas las puedes hacer naranja… el upy radar hazlo un poco mas largo… hay que hacer la pagina compatible con la vista mobil… vamos a ponerle de nombre Na'at Ka'an… el club no tiene ningun satelite propio…" | "Make these lines orange… make the UPY radar a bit taller… make the page mobile-friendly… let's name it Na'at Ka'an… the club doesn't own any satellite, so reword it…" | Orange reference lines, taller radar, mobile layout, new name and corrected wording |

## 4. Controls applied
- No file or commit was made without prior approval.
- The AI did not push to the repository and is not listed as a co-author of any commit.
- The API key and passwords were never versioned (`.env` is in `.gitignore`).
- The dashboard's figures were checked against the real database and against N2YO (e.g. maximum elevation of an ISS pass: 82.77° computed vs. 82.76° from N2YO).

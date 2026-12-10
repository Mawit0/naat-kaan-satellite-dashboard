# 05 · Memoria del proyecto (análisis retrospectivo)

**Versión:** borrador 0.3 (09-dic-2026) · se completa al cierre del proyecto

## 1. Resumen
En cuatro días se construyó Na'at Ka'an ("entender el cielo" en maya), un panel en línea para el Club de Radioastronomía y Observación Satelital de la UPY. Una ingesta orquestada con Airflow consulta la API de N2YO cada minuto y cada hora, limpia los datos y los guarda en PostgreSQL. Un panel en Shiny for Python los presenta con una narrativa de cuatro pasos (Ahora → Ventanas → Prepárate → Aprende) y se refresca cada 60 segundos. Se publica desde un servidor con Docker mediante un túnel de Cloudflare.

## 2. Cronología
| Fecha | Fase | Resultado |
|---|---|---|
| 07-dic | 0–1 | Estructura del repositorio, requerimientos y objetivos |
| 07-dic | 2 | Exploración de los 5 endpoints de N2YO y verificación del estado de los transmisores en SatNOGS |
| 07-dic | 3 | Arquitectura de datos y diseño visual (paleta validada para daltonismo) |
| 08-dic | 4 | Pipeline: Docker Compose, esquema SQL, paquete de ingesta con pruebas y 3 DAGs |
| 08-dic | 5 | Panel Shiny: esqueleto común y cuatro secciones desarrolladas en paralelo |
| 08–09-dic | 5b | Rediseño (entonces "UPY STAR") prototipado en Figma: logo El Caracol, mascotas narradoras, globo en vivo, intro y tour guiado |
| 09-dic | 6 | Publicación en línea con un túnel de Cloudflare desde el servidor local con Docker |
| 09-dic | 6b | Consola Na'at Ka'an: gráficas protagonistas (radar, franja por hora, Kepler, bandas de latitud), interfaz en inglés y vista móvil |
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
| D8 | Desarrollo local primero y nube al final | Desplegar desde el inicio | **Parcial.** Permitió avanzar mientras se tramitaba el hosting, pero concentró el riesgo del despliegue cerca de la entrega: tres proveedores fallaron (ver §4) y hubo que recurrir a un túnel. |
| D9 | Rediseño completo a un día de la entrega, prototipado en Figma | Mantener el diseño 1.0 y solo pulir | **Sí, con costo.** El prototipo permitió comparar 5 logos y 4 héroes antes de programar, y el resultado comunica mucho más con menos texto. El costo fue tiempo que se restó al despliegue. |
| D10 | Hero con globo terrestre en vivo calculado desde el TLE | Planeta ASCII; cúpula del cielo; reloj orbital | **Sí.** Es lo más atractivo del panel y no gasta llamadas a la API. Roza la exclusión "mapa con puntos", así que se diseñó para responder una pregunta (quién está al alcance de la UPY) y se justifica en `04_diseno.md`. |
| D11 | Publicar con un túnel de Cloudflare | VM en la nube (AWS, Google Cloud, Azure, DigitalOcean) | **Suficiente para la entrega.** Gratis, sin cuenta y sin cambiar código, pero depende de que el equipo local esté encendido y la URL cambia si el túnel se reinicia. |
| D12 | Gráficas protagonistas y texto en lecturas cortas | Párrafos narrados por las mascotas (v2.1) | **Sí.** El socio responde de un vistazo; la explicación sigue disponible al pasar el cursor. |

## 4. Cambios de rumbo (lo que el plan no anticipó)

1. **El TLE pasó de diario a cada hora.** El plan lo descargaba una vez al día en un DAG aparte. Al implementar, apareció una condición de carrera: al arrancar el sistema, las trayectorias no podían calcularse hasta que corriera el DAG diario. Moverlo al DAG horario la eliminó por un costo marginal (6 de 1 000 llamadas por hora).
2. **Los pasos se reemplazan en lugar de hacer *upsert*.** N2YO puede mover la hora predicha de inicio unos segundos entre consultas. Un *upsert* por `start_ts` habría duplicado pasos, así que se reemplazan los pasos que aún no empiezan y se conservan los que están en curso.
3. **Un filtro silencioso en SatNOGS.** La primera consulta de verificación usó un parámetro que la API ignora sin dar error y devolvió observaciones de cualquier satélite. Se detectó porque las cuatro fechas eran idénticas. **Lección:** verificar que un filtro realmente se aplicó antes de confiar en un resultado.
4. **Hosting.** Azure for Students no reconoció a la universidad, AWS falló en la verificación de la cuenta y el crédito de prueba de Google Cloud ya se había usado. Amplify se descartó porque solo hospeda sitios web, no un servidor Shiny con Airflow y Postgres. Se publicó con un túnel de Cloudflare desde el equipo local. Gracias a Docker Compose, ningún cambio de proveedor tocó el código: el mismo `docker compose up -d --build` sirve en cualquier máquina.
5. **Imagen del panel en ARM.** `libsass` (dependencia de Shiny) no tiene binario precompilado para Linux ARM; hubo que agregar un compilador a la imagen Docker.
6. **El panel vacío.** Docker Desktop se cerró y el panel quedó sin datos. La API funcionaba; la causa era que la base y Airflow estaban detenidos. **Lección:** el indicador "En vivo / Atrasado" del panel es lo primero que hay que mirar, y Docker debe arrancar con el sistema.
7. **Tres iteraciones de diseño.** El plan preveía un solo diseño. Hubo tres: tema oscuro con acento rojo (v1.0); identidad con El Caracol y mascotas, prototipada en Figma (v2.1); y consola con gráficas protagonistas (v3.0), porque la v2.1 tenía demasiado texto. En la v3.0 la interfaz pasó al inglés, el nombre cambió de "UPY STAR" a Na'at Ka'an y se corrigió una redacción ambigua: el panel decía "satélites del club", y el club no tiene satélites propios. **Lección:** revisar el diseño en el navegador real, con datos reales, desde la primera sección.

## 5. Problemas de calidad de datos encontrados
| Problema | Tratamiento |
|---|---|
| `mag = 100000` como valor centinela | Se guarda como nulo |
| Llave `passes` ausente cuando no hay pasos | Se trata como lista vacía |
| `duration` de los pasos visuales ≠ fin − inicio | Se conserva el valor de la API (mide solo el tramo visible) |
| Pasos de radio sin duración | Se calcula como fin − inicio |
| `transactionscount` por endpoint y previo a la llamada | Se documenta y se usa solo como indicador |

## 6. Qué haríamos distinto
- *(Completar al cierre.)* Candidatos: desplegar un "hola mundo" en la nube desde el primer día, con la cuenta del proveedor verificada antes de empezar; prototipar el diseño final antes de programar las secciones, no después; dejar escritas desde el inicio las pruebas de integración contra la base.

## 7. Uso de IA
Ver `06_anexo_ia.md`.

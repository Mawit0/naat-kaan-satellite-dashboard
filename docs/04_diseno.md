# 04 · Diseño visual y narrativo

**Versión:** 1.0 (07-dic-2026)

## 1. Estructura narrativa
El panel es **una sola página con scroll** (no pestañas): las pestañas rompen el orden del relato. Una barra de navegación fija permite saltar entre secciones.

| # | Sección | Momento del relato | Pregunta |
|---|---|---|---|
| — | Encabezado | Idea central | *"El cielo sobre la UPY cambia cada minuto"* + hora de la última actualización |
| 1 | **Ahora** | Contexto | ¿Qué hay sobre nosotros en este momento? |
| 2 | **Ventanas** | Tensión: las oportunidades son cortas | ¿Cuándo es mi oportunidad? |
| 3 | **Prepárate** | Resolución / llamada a la acción | ¿Hacia dónde apunto y cuánto dura? |
| 4 | **Aprende** | Cierre / profundización | ¿Por qué pasa cuando pasa? |

## 2. Wireframe (baja fidelidad)

```
┌──────────────────────────────────────────────────────────────────────┐
│ ◉ CLUB DE RADIOASTRONOMÍA UPY        Ahora · Ventanas · Prepárate · Aprende │
│ El cielo sobre la UPY cambia cada minuto.     Actualizado 18:42 (hace 12 s) │
├──────────────────────────────────────────────────────────────────────┤
│ 1 · AHORA                                                            │
│ ┌─────────────┐ ┌─────────────┐ ┌──────────────────────────────────┐ │
│ │ 50          │ │ ISS  −18°   │ │ Próximo paso                     │ │
│ │ satélites de│ │ bajo el     │ │ SO-50 · radio · en 00:23:41      │ │
│ │ radioafic.  │ │ horizonte   │ │                                  │ │
│ └─────────────┘ └─────────────┘ └──────────────────────────────────┘ │
│ Régimen orbital de lo que está encima (barras horizontales)          │
│ LEO ████████████████████ 38                                          │
│ MEO ████ 7                                                           │
│ HEO ██ 5                                                             │
│ Catálogo del club ahora: tabla (satélite, elevación, ¿iluminado?)    │
├──────────────────────────────────────────────────────────────────────┤
│ 2 · VENTANAS (48 h)          [Radio ✓] [Foto ✓]  [Satélite ▾]        │
│        hoy 18h   21h   00h   03h   06h   09h ...                     │
│ ISS      ▬radio 83°        ▬foto 21°                                 │
│ SO-50         ▬ 45°              ▬ 12°                               │
│ Hubble   ▬ ▬     ▬   ▬ ...                                           │
│ (Gantt: color = actividad, etiqueta = elevación máxima)              │
├──────────────────────────────────────────────────────────────────────┤
│ 3 · PREPÁRATE   [Paso seleccionado ▾]                                │
│ ┌──────── cielo polar ────────┐ ┌──── elevación vs tiempo ────────┐  │
│ │        N                    │ │  °  ╭──╮                        │  │
│ │   O    ●→→→╮    E           │ │    ╱    ╲                       │  │
│ │            ╰→ S             │ │ ──╯      ╰──  min              │  │
│ └─────────────────────────────┘ └─────────────────────────────────┘  │
│ Entra por NO 319° · máx 83° al SO · sale por SE 143° · dura 10 min   │
│ Escucha 145.800 MHz FM · cuenta regresiva 00:23:41                   │
├──────────────────────────────────────────────────────────────────────┤
│ 4 · APRENDE                                                          │
│ Altitud (km) │ Periodo (min) │ Inclinación (°)  ← 3 gráficos de      │
│ barras por satélite, cada uno con su propio eje (sin doble eje)      │
│ + texto breve: por qué Hubble (28.5°) pasa tanto sobre Yucatán (21°) │
└──────────────────────────────────────────────────────────────────────┘
```

**Exclusión cumplida:** ninguna vista es un mapa mundial con puntos. La posición se muestra en coordenadas del **observador** (azimut/elevación), que es como la usa el club.

## 3. Paleta (tema oscuro)
Validada con el verificador de accesibilidad del skill *dataviz*: separación para daltonismo ΔE 17.2 (meta ≥ 8), contraste ≥ 3:1 sobre el fondo.

| Uso | Color | Nota |
|---|---|---|
| Fondo | `#0B0D12` | Casi negro: no deslumbra de noche |
| Superficie de tarjetas | `#141821` | |
| Bordes / rejilla | `#232937` | Recesivos |
| Texto principal | `#E6E8EE` | |
| Texto secundario | `#9AA1B2` | |
| **Acento UI (rojo)** | `#E5484D` | Solo navegación, cuenta regresiva y énfasis. El rojo es la luz que usan los observadores para no perder la adaptación a la oscuridad |
| **Serie: Radio** | `#2FA3B0` (teal) | Siempre el mismo color para radio en todo el panel |
| **Serie: Foto** | `#D68A1E` (ámbar) | Siempre el mismo color para foto en todo el panel |
| Estado "en sombra" | `#7A8194` + ícono ☾ + texto | Nunca solo color |
| Estado "iluminado" | Texto principal + ícono ☀ + texto | Nunca solo color |

El rojo **no** se usa como serie de datos, para no competir con el acento.

## 4. Tipografía
| Uso | Fuente | Razón |
|---|---|---|
| Títulos y texto | **Inter** | Muy legible en pantalla y en tamaños pequeños |
| Cifras, frecuencias, horas, coordenadas | **JetBrains Mono** | Las cifras tabulares no "bailan" al actualizarse cada minuto y tienen un aire técnico, de radio |

## 5. Reglas de los gráficos
- Las identidades (radio/foto) llevan siempre **leyenda o etiqueta directa**, no solo color.
- Tooltip al pasar el cursor en todos los gráficos.
- Un eje por gráfico; magnitudes distintas van en gráficos separados.
- Rejilla y ejes recesivos; las etiquetas usan los colores de texto, no el de la serie.
- Las horas siempre se muestran en hora local de Mérida.

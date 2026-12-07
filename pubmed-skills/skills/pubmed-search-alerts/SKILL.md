---
name: pubmed-search-alerts
description: "Mantiene el seguimiento de una búsqueda guardada de PubMed: lista solo los artículos nuevos desde la última revisión, con estado local en state.json, o explica cómo crear la alerta por correo en My NCBI. Usar cuando pidan alertas, novedades, artículos nuevos desde la última vez, vigilar un tema o repetir una búsqueda periódicamente (PubMed alert, saved search, new articles since). No usar para una búsqueda puntual sin seguimiento, para enviar correos o mensajes, ni para programar tareas en el sistema."
license: Complete terms in LICENSE.txt
---

# Alertas de búsqueda

Dos rutas; dile al usuario cuál estás usando.

## A. Manual (My NCBI)
Requiere cuenta NCBI y la hace el usuario en el navegador: buscar en PubMed → "Create alert" → frecuencia y correo. No se automatiza desde aquí. Pasos: `references/my-ncbi.md`.

## B. Programática (local, sin correo)
1. Primera vez: `python3 scripts/alert_state.py next --state state.json --query '<consulta>'` → crea `state.json` y devuelve `mindate`/`maxdate` (por defecto, últimos 30 días por fecha de entrada `edat`).
2. Busca la ventana: `python3 ../pubmed-eutils-client/scripts/eutils.py --out nuevos.json esearch --term '<consulta>' --datetype edat --mindate <mindate> --maxdate <maxdate> --retmax 500`
3. Actualiza: `python3 scripts/alert_state.py update --state state.json --results nuevos.json` → imprime solo los PMIDs no vistos y guarda la fecha.
4. Siguiente vez: `next` arranca en la última fecha ejecutada.

Alternativa sin estado: `esearch --datetype edat --reldate 30` (últimos N días). La traducción será `AAAA/MM/DD:AAAA/MM/DD[Date - Entry]`.

## Reglas duras
- La consulta guardada no se modifica entre ejecuciones; si cambia, crea otro `state.json` (el script rechaza resultados de otra consulta).
- La skill no envía correos ni programa tareas. Si el usuario quiere periodicidad, que la programe él.
- `alert_state.py` no usa red; escribe solo en `--state`.

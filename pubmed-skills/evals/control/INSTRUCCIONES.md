---
name: pubmed-instrucciones
description: "Instrucciones de PubMed."
---
# Instrucciones (control de un solo documento)
Nota: en este control no hay scripts; escribe tus propias llamadas a E-utilities.


## pubmed-abstract-extractor

# Extractor de abstracts con PMIDs verificables

Lo que suele salir mal: citar un PMID de memoria, atribuir a un abstract algo que no dice o resumir un artículo cuyo abstract no se recuperó.

## Flujo

1. Recupera: `python3 ../pubmed-eutils-client/scripts/eutils.py efetch --ids <PMIDs> --rettype abstract --out abstracts.txt`.
   Necesitas campos (tipo de publicación, MeSH)? usa `--rettype xml`.
2. Redacta. Cada afirmación termina con `(PMID: N)`. En la lista de referencias escribe `PMID: N — "Título exacto"` (una cita por línea; el título entre comillas permite comprobarlo).
3. Si un PMID no tiene abstract, escribe "sin abstract en PubMed" y no lo resumas.
4. Verifica antes de entregar:
   `python3 scripts/verify_pmids.py salida.md --json-out informe.json`
   Código 0 = todo existe y los títulos coinciden. Código 1 = corrige y repite. No entregues con código 1.
5. Cierra con: "Resumen automático de abstracts; verificar en la fuente."

## Reglas duras

- Solo lo que está en el abstract recuperado: cifras, direcciones del efecto y conclusiones copiadas del texto. Si citas literal, usa comillas.
- Ningún PMID que no haya salido de una búsqueda o del usuario en esta sesión.
- No conviertas "asociado con" en "causa", ni "no significativo" en "sin diferencia".

## Script

`scripts/verify_pmids.py --help`. Host único: `eutils.ncbi.nlm.nih.gov` (esummary), 3 peticiones/s; escribe solo en `--json-out`. Detalle del formato en «references/verify-format.md».


### pubmed-abstract-extractor/references/verify-format.md
# Formato que reconoce verify_pmids.py

- Cita: `PMID: 12345678` o `PMID 12345678`, en cualquier parte de la línea.
- Título: entre `"..."`, `“...”` o `«...»` en la **misma línea**, **después** del PMID (`PMID: N — "Título"`) y con un solo PMID en esa línea. Las comillas antes del PMID (citas literales del abstract) no se toman como título. Si hay varios PMIDs en una línea, solo se comprueba que existan.
- Normalización: minúsculas, sin tildes, solo letras y números (el punto final y la puntuación no cuentan).
- Estados: `ok`, `inexistente` (esummary no devuelve registro), `titulo_discordante`.
- Salida: líneas `FALLO ...` + un JSON con `citas`, `pmids_unicos`, `inexistentes`, `titulos_discordantes`, `titulos_comprobados`.


## pubmed-citation-export

# Exportación de citas

## Formatos

| Pide | Ejecuta | Origen |
|---|---|---|
| RIS | `scripts/ctxp_export.py --format ris --ids ... --out citas.ris` | NCBI |
| NBIB / MEDLINE | `--format medline` | NCBI |
| CSL-JSON | `--format csl` | NCBI |
| Cita formateada (AMA, APA, MLA, NLM) | `--format citation` | NCBI |
| BibTeX | `--format csl` y luego `scripts/csl_to_bibtex.py citas.json --out citas.bib` | **Conversión local** |

NCBI no ofrece BibTeX (`format=bibtex` → HTTP 400 "is not a valid choice", comprobado 2026-12-06). Cuando entregues BibTeX, dilo: "generado localmente desde CSL-JSON de NCBI".

## Reglas duras

- Una petición por PMID, en serie: el servicio pide máx. 3 peticiones/s y **ninguna concurrente**. No lances el script en paralelo.
- Host único: `api.ncbi.nlm.nih.gov`. Escribe solo en `--out`.
- Si un PMID falla (código de salida 1), informa cuál; no rellenes la referencia a mano.
- Política de uso de datos de NLM y enlace al servicio: «references/policy.md».


### pubmed-citation-export/references/policy.md
# Servicio y política

- Literature Citation Exporter (enlace a la página del servicio): https://api.ncbi.nlm.nih.gov/lit/ctxp/ — formatos "Formatted citation", "CSL", "RIS", "PubMed (NBIB)"; pide limitar a 3 peticiones/s y no hacer peticiones concurrentes.
- Probado el 2026-12-06 con PMID 36611462: `ris`, `medline`, `csl`, `citation` → HTTP 200; `bibtex` → HTTP 400.
- Los registros de PubMed son datos de NLM; citar PubMed/NLM como fuente. Política de datos de NLM (enlace): https://www.nlm.nih.gov/databases/download/terms_and_conditions.html
- Algunos abstracts tienen copyright del editor (aparece al final del abstract). Exportar la referencia no da derechos sobre el texto.


## pubmed-eutils-client

# Cliente E-utilities

Usa «scripts/eutils.py» como caja negra: ejecuta primero `python3 scripts/eutils.py --help` y `python3 scripts/eutils.py <subcomando> --help`. No leas ni reescribas el código; no escribas tus propias llamadas HTTP.

## Qué ejecuta y con qué privilegios

- Host único: `eutils.ncbi.nlm.nih.gov` (HTTPS). Sin otros hosts, sin subprocesos, sin instalar nada.
- Lee `NCBI_API_KEY`, `NCBI_TOOL`, `NCBI_EMAIL` del entorno. La clave nunca se imprime ni se guarda.
- Escribe solo en la ruta de `--out`; sin `--out`, imprime en stdout.

## Subcomandos

| Necesidad | Comando |
|---|---|
| Recuento + PMIDs + traducción | `eutils.py esearch --term '...' --retmax 20` |
| Metadatos (título, autores, revista, DOI) | `eutils.py esummary --ids 1,2,3` |
| Abstracts en texto | `eutils.py efetch --ids 1,2 --rettype abstract` |
| XML (campos estructurados) | `eutils.py efetch --ids 1,2 --rettype xml` |
| Quién cita a un artículo | `eutils.py elink --ids N --linkname pubmed_pubmed_citedin` |
| Artículos similares, por artículo | `eutils.py elink --ids 1,2 --linkname pubmed_pubmed --per-id` |
| ¿Existe este MeSH? | `eutils.py mesh "Kidney Calculi"` |
| Estado de la base | `eutils.py einfo` |

## Cuándo leer más

- Si vas a pedir más de 500 registros, paginar o usar `--usehistory`, lee «references/limits.md» antes (PubMed corta en 9 999).
- Si `elink` con varios IDs da un resultado raro, lee la sección elink de «references/limits.md» (sin `--per-id` NCBI une los resultados).

## Reglas duras

- No lances varias instancias del script en paralelo: el límite (3/s sin clave, 10/s con clave) es por usuario, no por proceso.
- Código de salida 2 = error de NCBI o de parámetros; el mensaje sale por stderr. No lo ocultes ni inventes el resultado.
- `--sort relevance` (Best Match) **no es estable** entre llamadas idénticas: en evals del 2026-12-06 el top-5 cambió en 3 de 15 búsquedas con el mismo recuento. Si el resultado debe ser reproducible, usa `--sort pub_date` o guarda la lista completa de PMIDs con la fecha.
- No inventes una clave de API. Si no hay `NCBI_API_KEY`, el script trabaja a 3/s.


### pubmed-eutils-client/references/limits.md
# Límites de E-utilities (verificados 2026-12-06)

Registro completo de comandos y respuestas: `notas/VERIFICACION.md` del proyecto (fuera de este repo). Resumen:

## Tasa
- Documentación oficial (enlace): https://www.ncbi.nlm.nih.gov/books/NBK25497/ — 3 peticiones/s sin clave, 10/s con `api_key`.
- Observado: todas las respuestas traen `x-ratelimit-limit: 3` y `x-ratelimit-remaining` (sin clave).
- Al exceder: **HTTP 429**, cabecera `retry-after: 2`, `x-ratelimit-remaining: 0` y cuerpo JSON `{"error":"API rate limit exceeded","api-key":"<IP del cliente>","count":"4","limit":"3"}`. Se provocó con 20 peticiones simultáneas: 1 de 20 recibió 429 (el contador no se comporta como un límite global estricto; no confíes en "colarse").
- El script respeta `Retry-After`; si falta, espera 2, 4, 8, 16 s (máx. 4 reintentos).

## Ventana de PubMed: 9 999, no 10 000
- `esearch` con `retstart=10000` → HTTP 200 con `ERROR`: "'retstart' cannot be larger than 9998. For PubMed, ESearch can only retrieve the first 9,999 records matching the query."
- `efetch` por historial con `retmax=10000` → 9 999 registros (HTTP 200). Con `retmax=10001` → el mismo resultado, sin aviso (tope silencioso).
- `efetch` por historial con `retstart=12000` → **HTTP 400** con `<ERROR>` XML con el mismo texto.
- `efetch rettype=medline retmax=10000` → 9 999 registros, 42,5 MB, 60 s en una sola petición. Para lotes grandes usa lotes de 500 y fines de semana o 9 pm–5 am hora del Este (recomendación de NCBI).
- Para más de 9 999: divide la búsqueda por fechas (`[dp]` o `--mindate/--maxdate`) hasta que cada trozo quede por debajo. El script rechaza `retstart + retmax > 9999` en PubMed.

## elink
- Mismo límite de tasa y mismas cabeceras que el resto (no se observó cuota propia).
- Con `id=1,2,3` (una sola lista) NCBI devuelve **un único conjunto con la unión** de enlaces. Para enlaces por artículo usa `--per-id` (`id=1&id=2&id=3`).
- 200 IDs por GET y 500 o 2 000 IDs por POST respondieron HTTP 200 (0,8 s, 1,3 s y 1,2 s).
- `pubmed_pubmed` (similares): por artículo se observaron como máximo 100 enlaces (dos artículos con exactamente 100). No hay documentación consultada que lo confirme: trátalo como tope probable, no garantizado.
- No se encontró documentación oficial de una cuota específica de elink.

## POST
- Documentación: usar POST con más de 200 UIDs. El script lo hace solo.

## Orden por relevancia
- `sort=relevance` (Best Match) devolvió órdenes y top-5 distintos en llamadas consecutivas idénticas (mismo `count`) en 3–4 de 15 búsquedas (evals del 2026-12-06). `sort=pub_date` se usa cuando hace falta reproducibilidad.


## pubmed-query-builder

# Constructor de consultas PubMed

Lo que el modelo suele hacer mal aquí: escribir MeSH de memoria, mezclar etiquetas que no existen y no mirar cómo PubMed tradujo la consulta. Este flujo lo evita.

## Flujo

1. **PICO** en una línea cada uno (P, I, C, O). Si falta C u O, no lo inventes: busca solo con P + I.
2. **Sinónimos** por concepto: término MeSH candidato + 2–5 variantes de texto libre (singular/plural, siglas, ortografía británica/estadounidense, truncamiento con `*`).
3. **Verifica cada MeSH** antes de usarlo (obligatorio, nunca de memoria):
   `python3 ../pubmed-eutils-client/scripts/eutils.py mesh "Ureteral Calculi" "Ureteroscopy"`
   Si `exists` es `false`, usa el encabezado que aparezca en `headings` o pasa el concepto solo a `[tiab]`.
4. **Combina**: `(MeSH OR tiab OR tiab)` por concepto, conceptos unidos con `AND`. `NOT` solo si el usuario lo pide.
5. **Ejecuta y lee la traducción**:
   `python3 ../pubmed-eutils-client/scripts/eutils.py esearch --term '<consulta>' --retmax 0`
   Revisa `querytranslation`, `count`, `warnings` y `errors`. Si un término aparece en `warnings` (frase no encontrada, cita ignorada), corrígelo antes de seguir.
6. **Entrega**: la consulta final, el `querytranslation`, el recuento y la fecha. No listes artículos que no haya devuelto la búsqueda.

## Cuándo leer más

- Si necesitas una etiqueta de campo que no sea `[tiab]` o `[MeSH Terms]`, lee «references/field-tags.md» (solo etiquetas verificadas en vivo).
- Si el usuario pide un tipo de estudio (ECA, revisión sistemática, guía), pasa a la skill `pubmed-study-type-filter`.
- Si la búsqueda devuelve más de 9 999 resultados y hay que recuperarlos todos, lee «references/limits.md».

## Reglas duras

- Un MeSH sin verificar no entra en la consulta.
- Los recuentos se informan con fecha: cambian a diario.
- `[MeSH Terms]` explota el árbol por defecto; usa `[MeSH:noexp]` solo si el usuario quiere excluir los términos hijos.


### pubmed-query-builder/references/field-tags.md
# Etiquetas de campo verificadas

Cada etiqueta se probó con `eutils.py esearch --retmax 0` el 2026-12-06 (hora Bogotá). Columna "Traducción" = `querytranslation` devuelto por NCBI. Los recuentos son de ese día y solo sirven para mostrar que la etiqueta funciona.

| Etiqueta | Prueba | Recuento | Traducción |
|---|---|---|---|
| `[tiab]` | `ureteroscopy[tiab]` | 6286 | `"ureteroscopy"[Title/Abstract]` |
| `[ti]` | `ureteroscopy[ti]` | 2221 | `"ureteroscopy"[Title]` |
| `[MeSH Terms]` (`[mh]`) | `"Ureteroscopy"[MeSH Terms]` | 5775 | `"Ureteroscopy"[MeSH Terms]` |
| `[MeSH:noexp]` | `"Ureteroscopy"[MeSH:noexp]` | 5775 | `"Ureteroscopy"[MeSH Terms:noexp]` |
| `[majr]` | `"Kidney Calculi"[majr]` | 19438 | `"Kidney Calculi"[MeSH Major Topic]` |
| `[pt]` | `randomized controlled trial[pt]` | 676406 | `"randomized controlled trial"[Publication Type]` |
| `[sb]` | `systematic[sb]` | 436521 | `"systematic"[Filter]` |
| `[dp]` | `2024[dp]` | 1740258 | `2024/01/01:2024/12/31[Date - Publication]` |
| `[la]` | `spanish[la]` | 397282 | `"spanish"[Language]` |
| `[au]` | `Daudon M[au]` | 401 | `daudon m[Author]` |

Notas:
- `Ureteroscopy` no tiene términos hijos en MeSH, por eso `[mh]` y `[MeSH:noexp]` dan el mismo recuento. Con un encabezado que sí tenga hijos el recuento cambia.
- El truncamiento `*` dentro de comillas funciona (`"ureteral stone*"[Title/Abstract]` en la traducción del caso de litiasis).
- Lista completa de campos de la base: `eutils.py einfo` (campo `fields`).
- Ayuda oficial de PubMed (enlace, no petición): https://pubmed.ncbi.nlm.nih.gov/help/


## pubmed-search-alerts

# Alertas de búsqueda

Dos rutas; dile al usuario cuál estás usando.

## A. Manual (My NCBI)
Requiere cuenta NCBI y la hace el usuario en el navegador: buscar en PubMed → "Create alert" → frecuencia y correo. No se automatiza desde aquí. Pasos: «references/my-ncbi.md».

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


### pubmed-search-alerts/references/my-ncbi.md
# Alerta por correo en My NCBI (ruta manual)

1. Inicia sesión en NCBI desde PubMed (enlace): https://pubmed.ncbi.nlm.nih.gov/
2. Ejecuta la búsqueda.
3. Bajo la caja de búsqueda, "Create alert".
4. Elige nombre, frecuencia (diaria, semanal, mensual), formato y número de resultados por correo.
5. Gestiona alertas en "Saved Searches" de My NCBI.

Ayuda oficial (enlace): https://pubmed.ncbi.nlm.nih.gov/help/ (sección sobre alertas por correo).
No se verificó la interfaz con una cuenta real en esta versión.


## pubmed-study-type-filter

# Filtros por tipo de estudio

Lo que suele salir mal: creer que no existe la etiqueta de revisión sistemática, o al revés, usar solo `systematic review[pt]` y perder lo no indexado; y no informar cuánto cambia el recuento.

## Tabla de cadenas (verificadas 2026-12-06)

| Tipo | Cadena | Nota |
|---|---|---|
| Ensayo aleatorizado | `randomized controlled trial[pt]` | Depende de la indexación MEDLINE; lo reciente puede faltar. |
| Metanálisis | `meta-analysis[pt]` | |
| Revisión sistemática (sensible) | `systematic[sb]` | Filtro de NLM: incluye `systematic review[pt]` + estrategia por título para lo no indexado. Es lo que usa la barra lateral. |
| Revisión sistemática (específica) | `systematic review[pt]` | Tipo de publicación desde MeSH 2019 (aplicado retrospectivamente). Más estrecho que `[sb]`. |
| Guía de práctica | `practice guideline[pt]` | Considera también `guideline[pt]` si el usuario quiere guías de cualquier tipo. |

Fuentes y recuentos de prueba: «references/sources.md».

## Flujo

1. Recibe la consulta temática (de `pubmed-query-builder`).
2. Ejecuta `eutils.py esearch --retmax 0` **sin** filtro y **con** filtro; informa ambos recuentos.
3. Si se piden varios tipos, únelos con `OR` dentro de paréntesis y con `AND` a la consulta temática.
4. Declara qué se pierde: los filtros `[pt]` dependen de la indexación y excluyen registros recientes aún no indexados.

## No hacer

- No juzgar la calidad del estudio por su tipo de publicación.
- No prometer exhaustividad: un filtro de PubMed no sustituye una búsqueda sistemática en varias bases.


### pubmed-study-type-filter/references/sources.md
# Fuentes de los filtros

Enlaces de documentación (no peticiones):
- Ayuda de PubMed, sección "Systematic reviews": https://pubmed.ncbi.nlm.nih.gov/help/ — `systematic[sb]` usa una estrategia además de `systematic review[pt]`; `[pt]` puede excluir citas no indexadas.
- Estrategia del filtro: https://www.nlm.nih.gov/bsd/pubmed_subsets/sysreviews_strategy.html
- Nuevo tipo de publicación Systematic Review (MeSH 2019): https://www.nlm.nih.gov/pubs/techbull/nd18/nd18_medline_data_changes_2019.html
- Actualización de PubMed de febrero 2019: https://www.nlm.nih.gov/pubs/techbull/jf19/jf19_february_pubmed_updates.html

Recuentos de prueba (esearch, 2026-12-06):
- `systematic[sb]` → 436521; `systematic review[pt]` → 354692.
- `"Kidney Calculi"[MeSH] AND systematic[sb]` → 394; `"Kidney Calculi"[MeSH] AND systematic review[pt]` → 394 (en este tema coinciden ese día).
- `meta-analysis[pt]` → 248842; `practice guideline[pt]` → 37427; `randomized controlled trial[pt]` → 676406.

Corrección respecto al brief original: el brief decía que "Systematic Review no es tipo de publicación". Eso fue cierto hasta 2018 (boletín técnico de 2002); desde MeSH 2019 sí lo es. Ambas cadenas funcionan; difieren en sensibilidad.


## pubmed-urolithiasis-case

# Caso: litotricia láser con ureteroscopia en cálculos ureterales

Pregunta: ¿la litotricia láser con ureteroscopia es eficaz frente a otras opciones en cálculos ureterales?

Este caso muestra el orden de uso de las skills. Los resultados reales (fecha, `querytranslation`, PMIDs, títulos) están en «references/caso-resultados.md»; **no copies PMIDs de ahí para otra pregunta**: rehaz la búsqueda.

## Pasos

1. **PICO** (`pubmed-query-builder`): P cálculos ureterales; I ureteroscopia + láser; C otras modalidades o láseres; O tasa libre de cálculos, complicaciones.
2. **MeSH verificados**: `eutils.py mesh "Ureteral Calculi" "Ureteroscopy" "Lithotripsy, Laser"` → los tres existen (D014514, D018666, D017602).
3. **Filtro** (`pubmed-study-type-filter`): `(randomized controlled trial[pt] OR systematic[sb])`.
4. **Recuento** (`pubmed-eutils-client`): `esearch --sort relevance --retmax 10`.
5. **Abstracts** (`pubmed-abstract-extractor`): `efetch --rettype abstract` de los seleccionados.
6. **Resumen con PMIDs** y verificación con `verify_pmids.py` (debe dar código 0).
7. **Exportación** (`pubmed-citation-export`): RIS de los citados.
8. **Alerta mensual** (`pubmed-search-alerts`): `alert_state.py` + `esearch --datetype edat`.

## Cuándo leer más

- Para ver la consulta exacta, el recuento y el resumen verificado: «references/caso-resultados.md».

Cierre obligatorio de cualquier resumen clínico: "Resumen automático; verificar en la fuente."


### pubmed-urolithiasis-case/references/caso-resultados.md
# Resultados del caso (ejecutado 2026-12-06, 15:20 hora Bogotá)

Todo lo de esta página salió de ejecutar los scripts ese día. Los recuentos y el orden por relevancia cambian con el tiempo.

## Consulta

```
("Ureteral Calculi"[MeSH Terms] OR ureteral stone*[tiab] OR ureteral calculi[tiab]) AND ("Ureteroscopy"[MeSH Terms] OR ureteroscop*[tiab]) AND ("Lithotripsy, Laser"[MeSH Terms] OR laser lithotripsy[tiab] OR holmium[tiab] OR thulium[tiab]) AND (randomized controlled trial[pt] OR systematic[sb])
```

`querytranslation` devuelto:

```
("Ureteral Calculi"[MeSH Terms] OR "ureteral stone*"[Title/Abstract] OR "Ureteral Calculi"[Title/Abstract]) AND ("Ureteroscopy"[MeSH Terms] OR "ureteroscop*"[Title/Abstract]) AND ("lithotripsy, laser"[MeSH Terms] OR "laser lithotripsy"[Title/Abstract] OR "holmium"[Title/Abstract] OR "thulium"[Title/Abstract]) AND ("randomized controlled trial"[Publication Type] OR "systematic"[Filter])
```

Recuento: **74**. Primeros 10 por relevancia (esummary). El orden por relevancia no es estable entre llamadas; el conjunto completo de 74 sí depende solo de la consulta y la fecha.

| PMID | Año | Revista | Tipo | Título |
|---|---|---|---|---|
| 38290963 | 2024 | Eur Urol | SR + MA | Thulium Fiber Laser Versus Holmium:Yttrium Aluminum Garnet for Lithotripsy: A Systematic Review and Meta-analysis. |
| 33769013 | 2022 | Minerva Urol Nephrol | ECA | "VirtualBasket" ureteroscopic holmium laser lithotripsy: intraoperative and early postoperative outcomes. |
| 33677987 | 2021 | J Endourol | SR + MA | High- and Low-Power Laser Lithotripsy Achieves Similar Results: A Systematic Review and Meta-Analysis of Available Clinical Series. |
| 39348719 | 2025 | J Urol | SR + MA | Impact of Either Trendelenburg or Reverse Trendelenburg Positioning for Ureteroscopy Lithotripsy Procedures: A Systematic Review and Meta-Analysis. |
| 12437255 | 2002 | J Am Coll Surg | ECA | Assessment of basic endoscopic performance using a virtual reality simulator. |
| 39585286 | 2024 | J Ayub Med Coll Abbottabad | SR + MA | (título en mayúsculas en PubMed; ver esummary) |
| 35300888 | 2022 | Eur Urol | ECA | Thulium Fibre Laser versus Holmium:YAG for Ureteroscopic Lithotripsy: Outcomes from a Prospective Randomised Clinical Trial. |
| 42771215 | 2026 | World J Urol | SR | Rethinking high-frequency lithotripsy: a review by EAU endourology group. |
| 36637458 | 2023 | Minerva Urol Nephrol | ECA | Treatment of ureteral stones with LithoEVO device and Vapor Tunnel tool. |
| 42159199 | 2026 | J Endourol | ECA | Comparing Thulium Fiber Laser vs Holmium:Yttrium-Aluminum-Garnet Laser for Ureteric Stone Lithotripsy: A Prospective, Randomized Controlled Trial. |

Observación de pertinencia: 12437255 (simulador de realidad virtual, 2002) entra por el texto libre; un humano lo descartaría. La búsqueda no filtra pertinencia por sí sola.

## Resumen de 3 abstracts (solo lo que dicen los abstracts recuperados)

- Metanálisis de 11 estudios: el láser de fibra de tulio (TFL) se asoció con mayor tasa libre de cálculos que Ho:YAG en cálculos renales (OR 3.14), pero no en ureterales (p = 0.8); los autores concluyen: "TFL is a promising laser for the treatment of urinary stones with some advantages over Ho:YAG." (PMID: 38290963)
- ECA de 120 pacientes con cálculos ureterales y/o renales: en cálculos ureterales la tasa libre de cálculos fue 100 % en ambos grupos; en renales, 49 % (Ho:YAG) frente a 86 % (TFL). (PMID: 35300888)
- ECA de 35 pacientes con cálculos ureterales: tasa de ablación comparable; los autores concluyen: "The thulium fiber laser results in a higher stone-free rate while keeping complication rates similar." (PMID: 42159199)

Lectura para la pregunta: en estos tres abstracts la comparación es entre láseres durante la ureteroscopia, no frente a otras modalidades (p. ej., ondas de choque). Para esa comparación hay que rehacer la búsqueda con el comparador explícito.

Referencias:
- PMID: 38290963 — "Thulium Fiber Laser Versus Holmium:Yttrium Aluminum Garnet for Lithotripsy: A Systematic Review and Meta-analysis."
- PMID: 35300888 — "Thulium Fibre Laser versus Holmium:YAG for Ureteroscopic Lithotripsy: Outcomes from a Prospective Randomised Clinical Trial."
- PMID: 42159199 — "Comparing Thulium Fiber Laser vs Holmium:Yttrium-Aluminum-Garnet Laser for Ureteric Stone Lithotripsy: A Prospective, Randomized Controlled Trial."

Resumen automático; verificar en la fuente.

## Exportación y alerta

- `ctxp_export.py --format ris --ids 38290963,35300888,42159199` → código 0 (3 registros RIS). BibTeX por conversión local desde CSL-JSON: 3 entradas.
- Alerta: consulta `("Ureteral Calculi"[MeSH Terms] OR ureteroscop*[tiab]) AND ("Lithotripsy, Laser"[MeSH Terms] OR laser lithotripsy[tiab])`, ventana `edat` 2026/11/06–2026/12/06 → 8 PMIDs nuevos en la primera ejecución: 43138032, 43130789, 43116751, 43096891, 43070495, 43049780, 43028653, 43024294.

## Formato de ejemplo ya verificado por el Deconstructor

- PMID: 36611462 — "Description of Stone Morphology and Crystalluria Improve Diagnosis and Care of Kidney Stone Formers."

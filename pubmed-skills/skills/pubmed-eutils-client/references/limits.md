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

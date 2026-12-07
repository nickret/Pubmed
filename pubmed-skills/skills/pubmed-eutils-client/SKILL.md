---
name: pubmed-eutils-client
description: "Ejecuta llamadas a NCBI E-utilities para PubMed (esearch, esummary, efetch, elink, einfo y verificación de MeSH) con un script que respeta los límites de tasa, reintenta ante HTTP 429 y devuelve JSON con count, querytranslation y PMIDs. Usar cuando haya que obtener PMIDs, recuentos, metadatos, abstracts, qué artículos citan un PMID (cited by) o artículos similares, o paginar resultados de PubMed por programa (E-utilities, esearch, efetch, elink, API de PubMed). No usar para buscar en Google Scholar, Embase o la web general, ni para descargar texto completo de PMC."
license: Complete terms in LICENSE.txt
---

# Cliente E-utilities

Usa `scripts/eutils.py` como caja negra: ejecuta primero `python3 scripts/eutils.py --help` y `python3 scripts/eutils.py <subcomando> --help`. No leas ni reescribas el código; no escribas tus propias llamadas HTTP.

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

- Si vas a pedir más de 500 registros, paginar o usar `--usehistory`, lee `references/limits.md` antes (PubMed corta en 9 999).
- Si `elink` con varios IDs da un resultado raro, lee la sección elink de `references/limits.md` (sin `--per-id` NCBI une los resultados).

## Reglas duras

- No lances varias instancias del script en paralelo: el límite (3/s sin clave, 10/s con clave) es por usuario, no por proceso.
- Código de salida 2 = error de NCBI o de parámetros; el mensaje sale por stderr. No lo ocultes ni inventes el resultado.
- `--sort relevance` (Best Match) **no es estable** entre llamadas idénticas: en evals del 2026-12-06 el top-5 cambió en 3 de 15 búsquedas con el mismo recuento. Si el resultado debe ser reproducible, usa `--sort pub_date` o guarda la lista completa de PMIDs con la fecha.
- No inventes una clave de API. Si no hay `NCBI_API_KEY`, el script trabaja a 3/s.

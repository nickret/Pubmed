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

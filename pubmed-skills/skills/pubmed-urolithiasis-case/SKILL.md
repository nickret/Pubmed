---
name: pubmed-urolithiasis-case
description: "Caso trabajado de punta a punta en litiasis urinaria (ureteroscopia con litotricia láser en cálculos ureterales): PICO, MeSH verificados, filtro ECA y revisiones sistemáticas, recuento, abstracts, resumen con PMIDs, exportación RIS y alerta mensual. Usar cuando pidan un ejemplo completo de búsqueda en PubMed sobre cálculos renales o ureterales, litotricia láser, ureteroscopia o urolitiasis, o quieran ver cómo encadenar las demás skills pubmed-*. No usar como fuente de recomendaciones clínicas ni para responder preguntas de otros temas sin rehacer la búsqueda."
license: Complete terms in LICENSE.txt
---

# Caso: litotricia láser con ureteroscopia en cálculos ureterales

Pregunta: ¿la litotricia láser con ureteroscopia es eficaz frente a otras opciones en cálculos ureterales?

Este caso muestra el orden de uso de las skills. Los resultados reales (fecha, `querytranslation`, PMIDs, títulos) están en `references/caso-resultados.md`; **no copies PMIDs de ahí para otra pregunta**: rehaz la búsqueda.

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

- Para ver la consulta exacta, el recuento y el resumen verificado: `references/caso-resultados.md`.

Cierre obligatorio de cualquier resumen clínico: "Resumen automático; verificar en la fuente."

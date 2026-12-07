---
name: pubmed-abstract-extractor
description: "Recupera abstracts de PubMed por PMID y redacta un resumen en el que cada afirmación lleva su PMID y sale solo del abstract recuperado; después verifica con un script que todos los PMIDs existen y que los títulos citados coinciden. Usar cuando pidan resumir, sintetizar o comparar lo que dicen artículos de PubMed, extraer resultados o conclusiones de abstracts, o citar evidencia con PMID (summarize abstracts, evidence summary with PMIDs). No usar para resumir un PDF o texto que el usuario ya pegó sin PMID, para valorar calidad metodológica, ni para leer texto completo de PMC."
license: Complete terms in LICENSE.txt
---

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

`scripts/verify_pmids.py --help`. Host único: `eutils.ncbi.nlm.nih.gov` (esummary), 3 peticiones/s; escribe solo en `--json-out`. Detalle del formato en `references/verify-format.md`.

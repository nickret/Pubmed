---
name: pubmed-query-builder
description: "Convierte una pregunta clínica en una estrategia de búsqueda de PubMed (PICO, sinónimos, MeSH verificados, [tiab], operadores booleanos) y la comprueba con el querytranslation que devuelve esearch. Usar cuando pidan buscar en PubMed, armar o mejorar una estrategia de búsqueda, elegir términos MeSH o etiquetas de campo, o traducir una pregunta PICO a una consulta (search PubMed, find studies or trials in PubMed, search strategy, MeSH terms, PICO). No usar para resumir un PDF o un abstract que el usuario ya pegó, para traducir textos, para opinar sobre una guía clínica sin buscar, ni para buscar fuera de PubMed (Embase, Google Scholar)."
license: Complete terms in LICENSE.txt
---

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

- Si necesitas una etiqueta de campo que no sea `[tiab]` o `[MeSH Terms]`, lee `references/field-tags.md` (solo etiquetas verificadas en vivo).
- Si el usuario pide un tipo de estudio (ECA, revisión sistemática, guía), pasa a la skill `pubmed-study-type-filter`.
- Si la búsqueda devuelve más de 9 999 resultados y hay que recuperarlos todos, lee `../pubmed-eutils-client/references/limits.md`.

## Reglas duras

- Un MeSH sin verificar no entra en la consulta.
- Los recuentos se informan con fecha: cambian a diario.
- `[MeSH Terms]` explota el árbol por defecto; usa `[MeSH:noexp]` solo si el usuario quiere excluir los términos hijos.

---
name: pubmed-study-type-filter
description: "Añade a una búsqueda de PubMed el filtro por tipo de estudio correcto (ensayos aleatorizados, metanálisis, revisiones sistemáticas, guías de práctica) y explica la diferencia entre etiqueta [pt] y filtro [sb]. Usar cuando pidan limitar o filtrar resultados de PubMed a ECA, RCT, meta-analysis, revisiones sistemáticas, systematic reviews o guidelines, o cuando pregunten por qué cambia el recuento al filtrar. No usar para valorar la calidad o el riesgo de sesgo de un estudio, para hacer una revisión sistemática completa, ni para clasificar un artículo que el usuario ya tiene."
license: Complete terms in LICENSE.txt
---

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

Fuentes y recuentos de prueba: `references/sources.md`.

## Flujo

1. Recibe la consulta temática (de `pubmed-query-builder`).
2. Ejecuta `eutils.py esearch --retmax 0` **sin** filtro y **con** filtro; informa ambos recuentos.
3. Si se piden varios tipos, únelos con `OR` dentro de paréntesis y con `AND` a la consulta temática.
4. Declara qué se pierde: los filtros `[pt]` dependen de la indexación y excluyen registros recientes aún no indexados.

## No hacer

- No juzgar la calidad del estudio por su tipo de publicación.
- No prometer exhaustividad: un filtro de PubMed no sustituye una búsqueda sistemática en varias bases.

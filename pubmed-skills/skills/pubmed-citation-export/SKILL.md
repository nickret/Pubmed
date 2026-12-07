---
name: pubmed-citation-export
description: "Exporta referencias de PubMed por PMID en RIS, NBIB (MEDLINE), CSL-JSON o cita formateada con el Literature Citation Exporter de NCBI, y genera BibTeX por conversión local desde CSL-JSON. Usar cuando pidan exportar, descargar o pasar citas de PubMed a Zotero, EndNote, Mendeley o LaTeX, o pidan referencias en RIS, nbib, BibTeX o CSL. No usar para buscar artículos (primero hay que tener los PMIDs), para dar formato a referencias que no vienen de PubMed, ni para gestionar la biblioteca del usuario."
license: Complete terms in LICENSE.txt
---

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
- Política de uso de datos de NLM y enlace al servicio: `references/policy.md`.

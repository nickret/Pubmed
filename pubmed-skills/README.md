# pubmed-skills

Skills en formato Agent Skills (una carpeta + `SKILL.md`) para buscar, recuperar, resumir y citar literatura de PubMed **sin inventar un solo PMID**. Mismo contrato que el repo de referencia anthropics/skills: índice de marketplace, plantilla, licencia por skill y auditoría estática reproducible.

> **Aviso de uso clínico.** Estas skills automatizan búsquedas y resúmenes de abstracts. No sustituyen el juicio clínico, no valoran la calidad de los estudios y no garantizan exhaustividad. Todo resumen termina con "Resumen automático; verificar en la fuente."

Estado: v0.1.0, **privado y local** (sin remoto). No publicar sin aprobación escrita del dueño.

## Skills

| Skill | Para qué | Código |
|---|---|---|
| [pubmed-query-builder](skills/pubmed-query-builder/SKILL.md) | Pregunta clínica (PICO) → consulta con MeSH verificados + `[tiab]` | — |
| [pubmed-eutils-client](skills/pubmed-eutils-client/SKILL.md) | esearch / esummary / efetch / elink / einfo / verificación MeSH con límites de tasa | `eutils.py` (red) |
| [pubmed-study-type-filter](skills/pubmed-study-type-filter/SKILL.md) | Filtros ECA, metanálisis, revisión sistemática (`[sb]` y `[pt]`), guías | — |
| [pubmed-abstract-extractor](skills/pubmed-abstract-extractor/SKILL.md) | Abstracts + resumen con PMIDs verificados | `verify_pmids.py` (red) |
| [pubmed-citation-export](skills/pubmed-citation-export/SKILL.md) | RIS / NBIB / CSL-JSON / cita (NCBI) y BibTeX local | `ctxp_export.py` (red), `csl_to_bibtex.py` |
| [pubmed-search-alerts](skills/pubmed-search-alerts/SKILL.md) | Artículos nuevos de una búsqueda guardada (My NCBI o `state.json` local) | `alert_state.py` |
| [pubmed-urolithiasis-case](skills/pubmed-urolithiasis-case/SKILL.md) | Caso trabajado de punta a punta: litiasis ureteral | — |

Agrupación en [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json): `pubmed-search` (4), `pubmed-evidence` (2), `pubmed-examples` (1). Plantilla: [template/SKILL.md](template/SKILL.md).

## Instalación (local)

Copia la carpeta de la skill que quieras a la carpeta de skills de tu agente, o añade este repo como marketplace local apuntando a `.claude-plugin/marketplace.json`. Los scripts necesitan solo Python 3 (biblioteca estándar). Variables opcionales: `NCBI_API_KEY` (sube el límite a 10/s; la clave es personal de cada usuario y nunca se escribe en archivos), `NCBI_TOOL`, `NCBI_EMAIL`.

## Qué ejecuta cada script y qué hosts toca (R-A4b)

| Script | Hosts | Escribe en | Privilegios |
|---|---|---|---|
| `skills/pubmed-eutils-client/scripts/eutils.py` | `eutils.ncbi.nlm.nih.gov` | solo `--out` | lee `NCBI_API_KEY`, `NCBI_TOOL`, `NCBI_EMAIL` |
| `skills/pubmed-abstract-extractor/scripts/verify_pmids.py` | `eutils.ncbi.nlm.nih.gov` (esummary) | solo `--json-out` | lee las mismas variables |
| `skills/pubmed-citation-export/scripts/ctxp_export.py` | `api.ncbi.nlm.nih.gov` (Literature Citation Exporter; justificación: es el servicio oficial de NCBI para RIS/NBIB/CSL) | solo `--out` | ninguno |
| `skills/pubmed-citation-export/scripts/csl_to_bibtex.py` | ninguno | solo `--out` | ninguno |
| `skills/pubmed-search-alerts/scripts/alert_state.py` | ninguno | solo `--state` | ninguno |
| `tools/*.py`, `evals/*.py` | ninguno, salvo `evals/run_integrity.py` (usa `eutils.py` y `verify_pmids.py`) | carpeta de salida indicada | ninguno |

Ningún script usa subprocesos, `eval`/`exec`, `shell=True` ni instala paquetes. Límites: 3 peticiones/s sin clave, 10/s con clave; el exportador de citas va en serie (sin concurrencia). Revisión línea a línea de los patrones de riesgo: ver notas del proyecto (`CODIGO_RIESGO_REVISION.md`, fuera del repo).

## Lo que este repo NO verifica

- **Cobertura**: PubMed no es toda la literatura (faltan Embase, CENTRAL, literatura gris). Un filtro de PubMed no es una búsqueda sistemática.
- **Sesgo de búsqueda**: el orden por relevancia (Best Match) no es estable entre llamadas; la selección de términos y filtros cambia lo que se encuentra.
- **Calidad del estudio**: el tipo de publicación no dice nada del riesgo de sesgo.
- **Contenido**: el resumen se limita al abstract; no se lee texto completo.
- `verify_pmids.py` comprueba existencia y título, no que la afirmación sea fiel al abstract.

## Datos de PubMed / NLM

Los registros provienen de PubMed (National Library of Medicine). Cita PubMed/NLM como fuente y respeta sus condiciones: https://www.nlm.nih.gov/databases/download/terms_and_conditions.html. Política de uso de E-utilities: https://www.ncbi.nlm.nih.gov/books/NBK25497/. Algunos abstracts tienen copyright del editor.

## Comprobaciones reproducibles

```
python3 tools/check_marketplace.py .        # índice == carpetas, frontmatter y LICENSE.txt
python3 tools/check_links.py .              # 0 enlaces relativos rotos
python3 tools/test_scripts.py               # tasa con reloj simulado, 429, POST, verificador (sin red)
python3 tools/audit.py . SALIDA/            # inventario.json/.csv, hosts.csv, codigo_riesgo.csv
python3 evals/run_activation.py --out SALIDA/   # activación (proxy léxico), A/B
python3 evals/run_integrity.py --out SALIDA/    # integridad de citas (usa red, ~1 min)
```

## Auditoría

Commit auditado: ver sección "Registro de auditoría" al final de este archivo.

## Licencia

Apache-2.0 ([LICENSE](LICENSE)); cada skill lleva su `LICENSE.txt` (Apache-2.0) para que viaje con la carpeta. No incluye código ni datos de terceros (por eso no hay `THIRD_PARTY_NOTICES.md`).

## Registro de auditoría

- Commit auditado: `234f0121ae3f2f4db73c8aa8670e93d01d9adb30` (2026-12-06, hora Bogotá). 42 archivos versionados, 7 skills + plantilla, 41 URLs (3 `peticion_probable`: `eutils.ncbi.nlm.nih.gov` ×2, `api.ncbi.nlm.nih.gov` ×1, todas en los scripts declarados arriba), 39 líneas en `codigo_riesgo.csv` (revisadas una a una: ninguna llamada a subprocesos, `eval`, `exec` ni `shell=True`; solo `urllib`, lectura de variables `NCBI_*` y escritura en la salida indicada; en `tools/audit.py` los patrones son texto de expresiones regulares).
- `tools/audit.py` (solo biblioteca estándar) y el `audit.py` original de Deconstructor (usa PyYAML y `git ls-files`) producen salidas idénticas sobre ese commit.
- El commit siguiente solo añade esta sección del README.

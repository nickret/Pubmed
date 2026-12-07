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

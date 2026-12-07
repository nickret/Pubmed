# Servicio y política

- Literature Citation Exporter (enlace a la página del servicio): https://api.ncbi.nlm.nih.gov/lit/ctxp/ — formatos "Formatted citation", "CSL", "RIS", "PubMed (NBIB)"; pide limitar a 3 peticiones/s y no hacer peticiones concurrentes.
- Probado el 2026-12-06 con PMID 36611462: `ris`, `medline`, `csl`, `citation` → HTTP 200; `bibtex` → HTTP 400.
- Los registros de PubMed son datos de NLM; citar PubMed/NLM como fuente. Política de datos de NLM (enlace): https://www.nlm.nih.gov/databases/download/terms_and_conditions.html
- Algunos abstracts tienen copyright del editor (aparece al final del abstract). Exportar la referencia no da derechos sobre el texto.

# Formato que reconoce verify_pmids.py

- Cita: `PMID: 12345678` o `PMID 12345678`, en cualquier parte de la línea.
- Título: entre `"..."`, `“...”` o `«...»` en la **misma línea**, **después** del PMID (`PMID: N — "Título"`) y con un solo PMID en esa línea. Las comillas antes del PMID (citas literales del abstract) no se toman como título. Si hay varios PMIDs en una línea, solo se comprueba que existan.
- Normalización: minúsculas, sin tildes, solo letras y números (el punto final y la puntuación no cuentan).
- Estados: `ok`, `inexistente` (esummary no devuelve registro), `titulo_discordante`.
- Salida: líneas `FALLO ...` + un JSON con `citas`, `pmids_unicos`, `inexistentes`, `titulos_discordantes`, `titulos_comprobados`.

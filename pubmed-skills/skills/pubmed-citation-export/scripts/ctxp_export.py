#!/usr/bin/env python3
"""Exporta citas de PubMed con el Literature Citation Exporter de NCBI.

Host único: api.ncbi.nlm.nih.gov (ruta /lit/ctxp/v1/pubmed/).
Formatos oficiales (verificados 2026-12-06): ris, medline (NBIB), csl (CSL-JSON), citation.
'bibtex' NO existe en el servicio (HTTP 400): usa csl + csl_to_bibtex.py (conversión local).
Política del servicio: máx. 3 peticiones/s y sin concurrencia; este script hace una petición
por PMID, en serie, con 0,4 s entre peticiones.
Uso: python3 ctxp_export.py --format ris --ids 36611462,... --out citas.ris
Escribe solo en --out (si no, stdout). Código de salida 0 ok, 1 algún PMID falló, 2 uso.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://api.ncbi.nlm.nih.gov/lit/ctxp/v1/pubmed/"
FORMATS = ("ris", "medline", "csl", "citation")
INTERVAL = 0.4


def export(pmids, fmt, sleep=time.sleep, opener=urllib.request.urlopen):
    parts, failed = [], []
    for i, pmid in enumerate(pmids):
        if i:
            sleep(INTERVAL)
        url = BASE + "?" + urllib.parse.urlencode(dict(format=fmt, id=pmid))
        for attempt in range(4):
            try:
                with opener(url, timeout=60) as r:
                    parts.append(r.read().decode("utf-8"))
                break
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 3:
                    ra = e.headers.get("Retry-After") if e.headers else None
                    sleep(float(ra) if ra and ra.isdigit() else 2.0 ** (attempt + 1))
                    continue
                failed.append((pmid, e.code))
                break
    if fmt == "csl":
        text = json.dumps([json.loads(p) for p in parts], ensure_ascii=False, indent=1)
    else:
        text = "\n".join(p.strip() + "\n" for p in parts)
    return text, failed


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--format", required=True, choices=FORMATS)
    ap.add_argument("--ids", required=True, help="PMIDs separados por coma")
    ap.add_argument("--out", help="archivo de salida (única escritura del script)")
    a = ap.parse_args(argv)
    pmids = [x.strip() for x in a.ids.split(",") if x.strip()]
    if not all(p.isdigit() for p in pmids):
        sys.stderr.write("ERROR: PMIDs no numéricos\n")
        return 2
    text, failed = export(pmids, a.format)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)
    for pmid, code in failed:
        sys.stderr.write("FALLO PMID %s: HTTP %s\n" % (pmid, code))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

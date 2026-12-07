#!/usr/bin/env python3
"""Verifica que cada PMID citado en un texto exista en PubMed y que su título coincida.

Uso: python3 verify_pmids.py SALIDA.md [--json-out INFORME.json]
Formato reconocido en el texto: `PMID: 12345678` (o `PMID 12345678`). Si en la MISMA
línea y DESPUÉS del PMID hay un título entre comillas ("...", “...” o «...»), se compara con
el título de esummary (normalizado: minúsculas, solo letras y números).
Código de salida: 0 todo verificado; 1 hay PMIDs inexistentes o títulos discordantes;
2 error de red o de uso.
Host único: eutils.ncbi.nlm.nih.gov (esummary). 3 peticiones/s sin clave (NCBI_API_KEY: 10/s).
Escribe solo en --json-out si se indica.
"""
import argparse
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

ESUMMARY = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
PMID_RE = re.compile(r"PMID:?\s*(\d{1,9})\b")
PAIRS = {'"': '"', "“": "”", "«": "»"}


def title_after(line, pos):
    """Título entre comillas después de `pos`; cierra en la ÚLTIMA comilla de cierre de la línea,
    así un título que contiene comillas (p. ej. '"VirtualBasket" ureteroscopic...') no se corta."""
    opens = [(line.find(o, pos), o) for o in PAIRS if line.find(o, pos) >= 0]
    if not opens:
        return None
    start, o = min(opens)
    end = line.rfind(PAIRS[o])
    if end <= start + 1:
        return None
    t = line[start + 1:end]
    return t if len(t) >= 8 else None


def norm(t):
    t = unicodedata.normalize("NFKD", t or "")
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "", t.lower())


def extract(text):
    cites = []
    for n, line in enumerate(text.splitlines(), 1):
        ms = list(PMID_RE.finditer(line))
        for m in ms:
            t = title_after(line, m.end()) if len(ms) == 1 else None
            cites.append(dict(line=n, pmid=m.group(1), claimed_title=t))
    return cites


def fetch_titles(pmids, sleep=time.sleep, opener=urllib.request.urlopen):
    key = os.environ.get("NCBI_API_KEY")
    interval = 1.1 / (10 if key else 3)
    out = {}
    pmids = sorted(set(pmids), key=int)
    for i in range(0, len(pmids), 200):
        chunk = pmids[i:i + 200]
        params = dict(db="pubmed", id=",".join(chunk), retmode="json",
                      tool=os.environ.get("NCBI_TOOL", "pubmed-skills"),
                      email=os.environ.get("NCBI_EMAIL", "pubmed-skills-user@example.com"))
        if key:
            params["api_key"] = key
        data = urllib.parse.urlencode(params).encode()
        for attempt in range(5):
            sleep(interval)
            try:
                with opener(urllib.request.Request(ESUMMARY, data=data, method="POST"), timeout=60) as r:
                    res = json.loads(r.read().decode("utf-8"))
                if "error" in res and "rate limit" in str(res["error"]).lower():
                    raise urllib.error.HTTPError(ESUMMARY, 429, "rate", None, None)
                break
            except urllib.error.HTTPError as e:
                if e.code in (429, 502, 503, 504) and attempt < 4:
                    ra = e.headers.get("Retry-After") if e.headers else None
                    sleep(float(ra) if ra and ra.isdigit() else 2.0 ** (attempt + 1))
                    continue
                raise
        result = res.get("result", {})
        for p in chunk:
            rec = result.get(p)
            out[p] = None if (rec is None or "error" in rec or not rec.get("title")) else rec["title"]
    return out


def verify(text, titles_lookup=fetch_titles):
    cites = extract(text)
    titles = titles_lookup([c["pmid"] for c in cites]) if cites else {}
    rows = []
    for c in cites:
        real = titles.get(c["pmid"])
        status = "ok"
        if real is None:
            status = "inexistente"
        elif c["claimed_title"] and norm(c["claimed_title"]) != norm(real):
            status = "titulo_discordante"
        rows.append(dict(c, real_title=real, status=status))
    summary = dict(citas=len(rows), pmids_unicos=len({r["pmid"] for r in rows}),
                   inexistentes=sum(r["status"] == "inexistente" for r in rows),
                   titulos_discordantes=sum(r["status"] == "titulo_discordante" for r in rows),
                   titulos_comprobados=sum(1 for r in rows if r["claimed_title"]))
    return summary, rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("archivo", help="texto o markdown con citas 'PMID: N'")
    ap.add_argument("--json-out", help="informe JSON (única escritura del script)")
    a = ap.parse_args(argv)
    with open(a.archivo, encoding="utf-8") as fh:
        text = fh.read()
    try:
        summary, rows = verify(text)
    except (urllib.error.URLError, ValueError) as e:
        sys.stderr.write("ERROR: %s\n" % e)
        return 2
    report = dict(archivo=a.archivo, resumen=summary, citas=rows)
    if a.json_out:
        with open(a.json_out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=1)
    for r in rows:
        if r["status"] != "ok":
            print("FALLO linea %d PMID %s: %s" % (r["line"], r["pmid"], r["status"]))
    print(json.dumps(summary, ensure_ascii=False))
    ok = summary["inexistentes"] == 0 and summary["titulos_discordantes"] == 0
    if summary["citas"] == 0:
        print("AVISO: no se encontraron citas 'PMID: N'")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

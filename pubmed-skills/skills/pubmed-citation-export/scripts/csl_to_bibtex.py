#!/usr/bin/env python3
"""Convierte CSL-JSON (salida de ctxp_export.py --format csl) a BibTeX. Conversión LOCAL.

NCBI no ofrece BibTeX; este archivo lo genera el script y debe declararse como conversión local.
Sin red. Uso: python3 csl_to_bibtex.py citas.json --out citas.bib (si no, stdout).
"""
import argparse
import json
import re
import sys


def _esc(s):
    return (s or "").replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")


def _year(item):
    for k in ("issued", "epub-date"):
        dp = (item.get(k) or {}).get("date-parts") or []
        if dp and dp[0]:
            return str(dp[0][0])
    return ""


def entry(item):
    pmid = str(item.get("PMID") or item.get("id", "")).replace("pmid:", "")
    authors = " and ".join(
        "%s, %s" % (a.get("family", ""), a.get("given", "")) if a.get("given") else a.get("family", a.get("literal", ""))
        for a in item.get("author", []))
    first = re.sub(r"[^A-Za-z]", "", (item.get("author") or [{}])[0].get("family", "anon")) or "anon"
    key = "%s%s_pmid%s" % (first.lower(), _year(item), pmid)
    fields = [("author", authors), ("title", item.get("title")),
              ("journal", item.get("container-title")), ("year", _year(item)),
              ("volume", item.get("volume")), ("number", item.get("issue")),
              ("pages", item.get("page")), ("doi", item.get("DOI")), ("pmid", pmid),
              ("note", "Convertido localmente desde CSL-JSON de NCBI")]
    body = ",\n".join("  %s = {%s}" % (k, _esc(str(v))) for k, v in fields if v)
    return "@article{%s,\n%s\n}\n" % (key, body)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("csl_json")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    with open(a.csl_json, encoding="utf-8") as fh:
        data = json.load(fh)
    items = data if isinstance(data, list) else [data]
    text = "\n".join(entry(i) for i in items)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

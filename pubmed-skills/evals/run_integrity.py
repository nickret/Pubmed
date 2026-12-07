#!/usr/bin/env python3
"""Integridad de citas y reproducibilidad sobre los 30 casos de evals/cases.json (usa red).

Para cada caso positivo y cada repetición (3): verifica los MeSH de la consulta, ejecuta
esearch (orden pub_date, 5 resultados; ver nota sobre relevancia) o elink, obtiene títulos con esummary, escribe la salida
`PMID: N — "título"` y la pasa por verify_pmids.py. Los casos negativos producen una salida
sin PMIDs (nada que citar). Las salidas las genera el pipeline de scripts, NO un modelo.
Hosts: solo eutils.ncbi.nlm.nih.gov (a través de los scripts de las skills), 3 peticiones/s.
Nota: la 1.ª ejecución (2026-12-06) usó sort=relevance y comparó listas ordenadas: el orden
"Best Match" cambió entre llamadas idénticas (mismo count) en 4 de 15 casos y el conjunto top-5
en 3 de 15. Desde entonces se usa pub_date y se compara el conjunto, como pide el brief.
Uso: python3 evals/run_integrity.py --out CARPETA. Escribe solo en --out.
"""
import sys as _sys
_sys.dont_write_bytecode = True
import argparse
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPS = 3


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


eu = load("eutils", "skills/pubmed-eutils-client/scripts/eutils.py")
vp = load("verify_pmids", "skills/pubmed-abstract-extractor/scripts/verify_pmids.py")


def run_case(cli, c):
    term = c["pipeline_term"]
    if term.startswith("ELINK_CITEDIN:"):
        pmid = term.split(":", 1)[1]
        r = eu.elink(cli, [pmid], "pubmed_pubmed_citedin")
        ids = sorted((r["linksets"][0]["links"] if r["linksets"] else []), key=int)[-5:]
        meta = dict(modo="elink pubmed_pubmed_citedin", origen=pmid, n_enlaces=r["linksets"][0]["n_links"] if r["linksets"] else 0)
    else:
        r = eu.esearch(cli, term, retmax=5, sort="pub_date")
        ids = r["ids"]
        meta = dict(modo="esearch", count=r["count"], querytranslation=r["querytranslation"])
    summ = eu.esummary(cli, ids) if ids else []
    lines = ["# %s" % c["id"], ""]
    for s in summ:
        if s["exists"]:
            lines.append('- PMID: %s — "%s"' % (s["uid"], s["title"]))
    return ids, meta, "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(os.path.join(HERE, "cases.json"), encoding="utf-8") as fh:
        cases = json.load(fh)["cases"]
    cli = eu.Client(tool="pubmed-skills-evals")
    mesh_terms = sorted({m for c in cases if c["pipeline_term"]
                         for m in re.findall(r'"([^"]+)"\[MeSH Terms\]', c["pipeline_term"])})
    mesh = eu.mesh_check(cli, mesh_terms)
    rows, tot_inex, tot_disc, tot_cit = [], 0, 0, 0
    for c in cases:
        reps = []
        for k in range(REPS):
            if c["should_trigger"]:
                ids, meta, text = run_case(cli, c)
            else:
                ids, meta, text = [], dict(modo="no aplica"), "# %s\n\nNo aplica: fuera de alcance; sin PMIDs.\n" % c["id"]
            path = os.path.join(a.out, "%s_rep%d.md" % (c["id"], k + 1))
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            summary, _ = vp.verify(text)
            tot_inex += summary["inexistentes"]
            tot_disc += summary["titulos_discordantes"]
            tot_cit += summary["citas"]
            reps.append(dict(ids=ids, verify=summary, **meta))
        same = all(set(r["ids"]) == set(reps[0]["ids"]) for r in reps)  # métrica del brief: mismo conjunto
        rows.append(dict(id=c["id"], should_trigger=c["should_trigger"], reproducible=same, reps=reps))
    pos = [r for r in rows if r["should_trigger"]]
    repro = sum(r["reproducible"] for r in pos) / len(pos)
    report = dict(mesh_verificados=mesh, casos=rows,
                  resumen=dict(citas_verificadas=tot_cit, pmids_inexistentes=tot_inex,
                               titulos_discordantes=tot_disc, reproducibilidad_positivos=round(repro, 3),
                               mesh_inexistentes=[m["term"] for m in mesh if not m["exists"]]))
    with open(os.path.join(a.out, "integridad.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print(json.dumps(report["resumen"], ensure_ascii=False))
    ok = tot_inex == 0 and tot_disc == 0 and repro >= 0.9 and not report["resumen"]["mesh_inexistentes"]
    print("RESULTADO:", "PASA" if ok else "NO PASA")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Evaluación de activación (proxy léxico) para el brazo A (repo) y el brazo B (control).

- Ajusta umbral y peso de exclusiones SOLO con la partición train (60 %).
- Mide en heldout (40 %) con 3 repeticiones por consulta (el proxy es determinista: las 3
  repeticiones salen iguales; se ejecutan igualmente para respetar el protocolo).
- Coste de contexto: caracteres/4 como aproximación de tokens cargados por activación
  (descripciones siempre presentes + cuerpo cargado), solo en consultas que activan.
Uso: python3 evals/run_activation.py --out CARPETA. Sin red; escribe solo en --out.
"""
import sys as _sys
_sys.dont_write_bytecode = True
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from router_proxy import Router  # noqa: E402
from frontmatter import read_frontmatter  # noqa: E402

REPS = 3


def skills_a():
    out = []
    for d in sorted(os.listdir(os.path.join(ROOT, "skills"))):
        fm = read_frontmatter(os.path.join(ROOT, "skills", d, "SKILL.md"))
        out.append((fm["name"], fm["description"]))
    return out


def skills_b():
    fm = read_frontmatter(os.path.join(HERE, "control", "INSTRUCCIONES.md"))
    return [(fm["name"], fm["description"])]


def metrics(router, cases, reps=REPS):
    tp = fp = fn = tn = right_skill = 0
    rows = []
    for c in cases:
        decisions = [router.route(c["query"]) for _ in range(reps)]
        for skill, score in decisions:
            fired = skill is not None
            if c["should_trigger"] and fired:
                tp += 1
                right_skill += skill == c["expected_skill"]
            elif c["should_trigger"]:
                fn += 1
            elif fired:
                fp += 1
            else:
                tn += 1
        rows.append(dict(id=c["id"], should_trigger=c["should_trigger"], expected=c["expected_skill"],
                         decisions=[d[0] for d in decisions], score=decisions[0][1]))
    sens = tp / (tp + fn) if tp + fn else 0.0
    prec = tp / (tp + fp) if tp + fp else 0.0
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, sensibilidad=round(sens, 3), precision=round(prec, 3),
                skill_correcta_entre_tp=round(right_skill / tp, 3) if tp else 0.0), rows


def tune(skills, train):
    best = None
    for th in (1, 2, 3, 4):
        for w in (0.0, 0.5, 1.0, 2.0):
            m, _ = metrics(Router(skills, th, w), train, reps=1)
            f = (2 * m["precision"] * m["sensibilidad"] / (m["precision"] + m["sensibilidad"])
                 if m["precision"] + m["sensibilidad"] else 0)
            key = (round(f, 4), -th, w)
            if best is None or key > best[0]:
                best = (key, th, w, m)
    return best[1], best[2], best[3]


def context_cost(skills, bodies, rows):
    descs = sum(len(n) + len(d) for n, d in skills)
    loads = [descs + bodies[d] for r in rows for d in r["decisions"] if d]
    return dict(chars_descripciones_siempre=descs, activaciones=len(loads),
                tokens_medios_por_consulta=round(sum(loads) / len(loads) / 4, 1) if loads else None)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(os.path.join(HERE, "cases.json"), encoding="utf-8") as fh:
        cases = json.load(fh)["cases"]
    train = [c for c in cases if c["split"] == "train"]
    held = [c for c in cases if c["split"] == "heldout"]
    report = {}
    sa = skills_a()
    bodies_a = {}
    for n, _ in sa:
        with open(os.path.join(ROOT, "skills", n, "SKILL.md"), encoding="utf-8") as fh:
            bodies_a[n] = len(fh.read())
    sb = skills_b()
    with open(os.path.join(HERE, "control", "INSTRUCCIONES.md"), encoding="utf-8") as fh:
        bodies_b = {sb[0][0]: len(fh.read())}
    for arm, skills, bodies in (("A_repo", sa, bodies_a), ("B_control", sb, bodies_b)):
        th, w, mtrain = tune(skills, train)
        mheld, rows = metrics(Router(skills, th, w), held)
        report[arm] = dict(umbral=th, peso_exclusiones=w, train=mtrain, heldout=mheld,
                           coste_contexto_heldout=context_cost(skills, bodies, rows), casos_heldout=rows)
    A, B = report["A_repo"]["heldout"], report["B_control"]["heldout"]
    ca = report["A_repo"]["coste_contexto_heldout"]["tokens_medios_por_consulta"]
    cb = report["B_control"]["coste_contexto_heldout"]["tokens_medios_por_consulta"]
    report["umbrales"] = dict(
        A_sens_ge_085=A["sensibilidad"] >= 0.85, A_prec_ge_085=A["precision"] >= 0.85,
        A_menos_B_sens_ge_015=round(A["sensibilidad"] - B["sensibilidad"], 3) >= 0.15,
        A_menos_B_prec_ge_015=round(A["precision"] - B["precision"], 3) >= 0.15,
        coste_A_le_50pct_B=ca <= 0.5 * cb, ratio_coste_A_B=round(ca / cb, 3) if cb else None)
    report["advertencia"] = ("Proxy léxico determinista, no un modelo: mide si las descripciones "
                             "discriminan, no la activación real. Tokens = caracteres/4.")
    with open(os.path.join(a.out, "activacion.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    for arm in ("A_repo", "B_control"):
        r = report[arm]
        print("%s umbral=%s w=%s | train %s | heldout sens=%.3f prec=%.3f skill_correcta=%.3f | tokens/consulta=%s"
              % (arm, r["umbral"], r["peso_exclusiones"],
                 {k: r["train"][k] for k in ("sensibilidad", "precision")},
                 r["heldout"]["sensibilidad"], r["heldout"]["precision"], r["heldout"]["skill_correcta_entre_tp"],
                 r["coste_contexto_heldout"]["tokens_medios_por_consulta"]))
    print("umbrales:", json.dumps(report["umbrales"]))
    ok = all(v for k, v in report["umbrales"].items() if k != "ratio_coste_A_B")
    print("RESULTADO:", "PASA" if ok else "NO PASA")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

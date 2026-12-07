#!/usr/bin/env python3
"""Estado local de una alerta de PubMed (sin red, sin correo).

Flujo: 1) `next` imprime la ventana de fechas (mindate/maxdate, datetype=edat) para la próxima
ejecución de `eutils.py esearch`; 2) `update` lee el JSON de esa búsqueda, lista solo los PMIDs
que no estaban en el estado y actualiza state.json.
Uso:
  python3 alert_state.py next   --state state.json --query "TERMINO" [--today AAAA/MM/DD]
  python3 alert_state.py update --state state.json --results esearch.json [--today AAAA/MM/DD]
Escribe solo en el archivo --state (y crea su estado inicial con `next`).
"""
import argparse
import datetime as dt
import json
import os
import sys


def load(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return None


def save(path, state):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(state, fh, ensure_ascii=False, indent=1)


def window(state, today, default_days=30):
    last = state.get("last_run")
    start = last or (dt.datetime.strptime(today, "%Y/%m/%d") - dt.timedelta(days=default_days)).strftime("%Y/%m/%d")
    return dict(datetype="edat", mindate=start, maxdate=today)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=("next", "update"))
    ap.add_argument("--state", required=True)
    ap.add_argument("--query")
    ap.add_argument("--results")
    ap.add_argument("--today", default=dt.date.today().strftime("%Y/%m/%d"))
    a = ap.parse_args(argv)
    state = load(a.state)
    if a.cmd == "next":
        if state is None:
            if not a.query:
                sys.stderr.write("ERROR: primera ejecución: falta --query\n")
                return 2
            state = dict(query=a.query, last_run=None, seen=[], history=[])
            save(a.state, state)
        w = window(state, a.today)
        print(json.dumps(dict(query=state["query"], **w), ensure_ascii=False))
        return 0
    if state is None or not a.results:
        sys.stderr.write("ERROR: falta state.json o --results\n")
        return 2
    with open(a.results, encoding="utf-8") as fh:
        res = json.load(fh)
    if res.get("term") != state["query"]:
        sys.stderr.write("ERROR: los resultados no son de la consulta guardada\n")
        return 2
    seen = set(state["seen"])
    new = [p for p in res.get("ids", []) if p not in seen]
    state["seen"] = sorted(seen | set(new), key=int)
    state["history"].append(dict(run=a.today, count=res.get("count"), new=len(new),
                                 querytranslation=res.get("querytranslation")))
    state["last_run"] = a.today
    save(a.state, state)
    print(json.dumps(dict(nuevos=new, n_nuevos=len(new), count=res.get("count")), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

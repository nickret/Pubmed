#!/usr/bin/env python3
"""Busca enlaces relativos rotos en los .md del repo: [texto](ruta) y rutas en `código` que
apunten a references/ o scripts/. Excluye evals/control/ (control A/B generado: por diseño no
trae scripts ni references). Uso: python3 tools/check_links.py [RAIZ]. Sin red; no escribe.
"""
import os
import re
import sys

MD_LINK = re.compile(r"\]\(([^)\s]+)\)")
CODE_PATH = re.compile(r"`((?:\.\./[\w.-]+/)?(?:references|scripts)/[\w./-]+?\.(?:md|py|json))")


def main(root="."):
    broken, checked = [], 0
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d != ".git"]
        if os.path.relpath(dp, root).replace(os.sep, "/") == "evals/control":
            continue
        for fn in fns:
            if not fn.endswith(".md"):
                continue
            path = os.path.join(dp, fn)
            with open(path, encoding="utf-8") as fh:
                for n, line in enumerate(fh, 1):
                    targets = MD_LINK.findall(line) + CODE_PATH.findall(line)
                    for t in targets:
                        if re.match(r"^[a-z]+:", t) or t.startswith("#"):
                            continue
                        t = t.split("#")[0]
                        checked += 1
                        if not os.path.exists(os.path.normpath(os.path.join(dp, t))):
                            broken.append("%s:%d -> %s" % (os.path.relpath(path, root), n, t))
    print("enlaces relativos comprobados: %d | rotos: %d" % (checked, len(broken)))
    for b in broken:
        print("ROTO: " + b)
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main(*(sys.argv[1:2] or ["."])))

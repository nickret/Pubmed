#!/usr/bin/env python3
"""Comprueba que el conjunto de skills de .claude-plugin/marketplace.json == carpetas de skills/.

También exige en cada carpeta SKILL.md con name (= nombre de carpeta), description y license,
y LICENSE.txt. Uso: python3 tools/check_marketplace.py [RAIZ_REPO]. Sin red; no escribe nada.
"""
import sys as _sys
_sys.dont_write_bytecode = True
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frontmatter import read_frontmatter  # noqa: E402


def main(root="."):
    with open(os.path.join(root, ".claude-plugin", "marketplace.json"), encoding="utf-8") as fh:
        mk = json.load(fh)
    listed = []
    for p in mk.get("plugins", []):
        listed += [s.rstrip("/") for s in p.get("skills", [])]
    folders = sorted("./skills/" + d for d in os.listdir(os.path.join(root, "skills"))
                     if os.path.isdir(os.path.join(root, "skills", d)))
    errors = []
    dup = sorted({s for s in listed if listed.count(s) > 1})
    if dup:
        errors.append("duplicadas en el índice: %s" % dup)
    for s in sorted(set(listed) - set(folders)):
        errors.append("en el índice sin carpeta: " + s)
    for s in sorted(set(folders) - set(listed)):
        errors.append("carpeta sin índice: " + s)
    for f in folders:
        d = os.path.join(root, f[2:])
        smd = os.path.join(d, "SKILL.md")
        if not os.path.isfile(smd):
            errors.append("falta SKILL.md: " + f)
            continue
        fm = read_frontmatter(smd)
        for k in ("name", "description", "license"):
            if not fm.get(k):
                errors.append("%s: falta '%s' en el frontmatter" % (f, k))
        if fm.get("name") and fm["name"] != os.path.basename(d):
            errors.append("%s: name '%s' != carpeta" % (f, fm["name"]))
        if not os.path.isfile(os.path.join(d, "LICENSE.txt")):
            errors.append("falta LICENSE.txt: " + f)
        if fm.get("_lines", 0) >= 500:
            errors.append("%s: SKILL.md con %d líneas (límite < 500)" % (f, fm["_lines"]))
    print("skills en índice: %d | carpetas: %d" % (len(set(listed)), len(folders)))
    for e in errors:
        print("ERROR: " + e)
    print("OK" if not errors else "FALLO (%d)" % len(errors))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(*(sys.argv[1:2] or ["."])))

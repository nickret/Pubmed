#!/usr/bin/env python3
"""Genera el brazo B (control) de la prueba A/B: un solo INSTRUCCIONES.md con el mismo contenido
de texto (cuerpos de SKILL.md + references/*.md), sin descripciones de enrutamiento ni scripts.
Uso: python3 evals/build_control.py  -> escribe evals/control/INSTRUCCIONES.md. Sin red.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def body(path):
    with open(path, encoding="utf-8") as fh:
        t = fh.read()
    return re.sub(r"\A---\n.*?\n---\n", "", t, flags=re.S)


def main():
    parts = ["---\nname: pubmed-instrucciones\ndescription: \"Instrucciones de PubMed.\"\n---\n",
             "# Instrucciones (control de un solo documento)\n",
             "Nota: en este control no hay scripts; escribe tus propias llamadas a E-utilities.\n"]
    for d in sorted(os.listdir(os.path.join(ROOT, "skills"))):
        sd = os.path.join(ROOT, "skills", d)
        parts.append("\n\n## %s\n" % d)
        parts.append(body(os.path.join(sd, "SKILL.md")))
        ref = os.path.join(sd, "references")
        if os.path.isdir(ref):
            for f in sorted(os.listdir(ref)):
                parts.append("\n\n### %s/references/%s\n" % (d, f))
                parts.append(body(os.path.join(ref, f)))
    text = "".join(parts)
    text = re.sub(r"`(?:\.\./[\w.-]+/)?(references|scripts)/([\w./-]+)`", r"«\1/\2»", text)
    os.makedirs(os.path.join(HERE, "control"), exist_ok=True)
    with open(os.path.join(HERE, "control", "INSTRUCCIONES.md"), "w", encoding="utf-8") as fh:
        fh.write(text)
    print("INSTRUCCIONES.md: %d caracteres" % len(text))


if __name__ == "__main__":
    main()

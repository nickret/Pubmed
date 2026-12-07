"""Enrutador léxico de referencia (PROXY). No es un modelo de lenguaje.

Decide qué skill activar comparando la consulta solo con name + description (lo único que el
sistema ve antes de activar, regla R-A2). Disparadores = texto antes de "No usar"; exclusiones =
texto desde "No usar". Sirve para comprobar que las descripciones discriminan; NO mide cómo se
comporta un modelo real. Sin red.
"""
import re
import unicodedata

STOP = set("""para pero como cuando donde sobre entre desde hasta este esta estos estas
que una uno unos unas los las del con sin por mas muy ser hay haz dame dime the and for with
from that this you your use usar usarla cada todo toda todos solo""".split())


def toks(text):
    t = unicodedata.normalize("NFKD", text.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return {w[:6] for w in re.findall(r"[a-z0-9]+", t) if len(w) >= 3 and w not in STOP}


def split_description(desc):
    m = re.search(r"\bNo usar\b", desc)
    return (desc[:m.start()], desc[m.start():]) if m else (desc, "")


class Router:
    def __init__(self, skills, threshold=2, exclusion_weight=1.0):
        self.skills = []
        for name, desc in skills:
            trig, excl = split_description(desc)
            t = toks(name.replace("-", " ") + " " + trig)
            x = toks(excl) - t
            self.skills.append((name, t, x))
        self.threshold = threshold
        self.w = exclusion_weight

    def route(self, query):
        q = toks(query)
        best = (None, float("-inf"))
        for name, t, x in self.skills:
            s = len(q & t) - self.w * len(q & x)
            if s > best[1]:
                best = (name, s)
        return (best[0] if best[1] >= self.threshold else None), best[1]

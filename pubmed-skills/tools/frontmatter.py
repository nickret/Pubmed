"""Lector mínimo de frontmatter YAML (claves de una línea; valores con o sin comillas). Sin red."""


def read_frontmatter(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        lines = fh.read().splitlines()
    d = {"_lines": len(lines)}
    if not lines or lines[0].strip() != "---":
        return d
    for i, line in enumerate(lines[1:], 2):
        if line.strip() == "---":
            d["_fm_end"] = i
            return d
        if ":" in line and not line.startswith((" ", "\t")):
            k, v = line.split(":", 1)
            v = v.strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                v = v[1:-1]
            d[k.strip()] = v
    return {"_lines": len(lines)}

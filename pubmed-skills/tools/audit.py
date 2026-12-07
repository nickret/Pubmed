#!/usr/bin/env python3
"""Auditoría estática (solo lectura) de un repo de skills — versión solo biblioteca estándar.

Port del audit.py de Deconstructor (mismas expresiones regulares, mismas salidas) sin
subprocess ni PyYAML: lee la lista de archivos versionados del índice de git (.git/index,
versiones 2 y 3) y el commit de .git/HEAD. No ejecuta nada del repo y no usa red.
Uso: python3 tools/audit.py RAIZ_REPO CARPETA_SALIDA
Salidas en CARPETA_SALIDA: inventario.json, inventario.csv, hosts.csv, codigo_riesgo.csv
"""
import sys as _sys
_sys.dont_write_bytecode = True
import csv
import json
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frontmatter import read_frontmatter  # noqa: E402

CODE_EXT = {'.py', '.sh', '.js', '.mjs', '.ts', '.cjs'}
URL = re.compile(r'''https?://[^\s<>"'`)\]}\\,;]+''')
REQ = re.compile(r'(requests\.(get|post|put|head)|urllib|urlopen|httpx|aiohttp|fetch\(|curl |wget |http\.client|XMLHttpRequest|axios|<script[^>]+src=|<link[^>]+href=|@import|import .* from [\'"]https?://|npm install|pip install|npx |playwright install|WebFetch|git clone)', re.I)
RISK = re.compile(r'(subprocess\.|os\.system|os\.popen|\beval\(|\bexec\(|child_process|execSync|spawn\(|shell=True|rm -rf|chmod|sudo|npm install|pip install|npx |pnpm|playwright install|curl |wget |requests\.|urllib|urlopen|httpx|fetch\(|anthropic\.Anthropic|ANTHROPIC_API_KEY|os\.environ|open\([^)]*,\s*.w)')
NS = re.compile(r'www\.w3\.org|schemas\.(openxml|microsoft)|purl\.org|apache\.org/licenses|xmlns|opendocument|\.xsd|ns\.adobe', re.I)


def git_dir(repo):
    g = os.path.join(repo, '.git')
    if os.path.isfile(g):
        with open(g, encoding='utf-8') as fh:
            g = os.path.join(repo, fh.read().split(':', 1)[1].strip())
    return g


def ls_files(repo):
    with open(os.path.join(git_dir(repo), 'index'), 'rb') as fh:
        data = fh.read()
    sig, ver, n = struct.unpack('>4sII', data[:12])
    if sig != b'DIRC' or ver not in (2, 3):
        raise SystemExit('índice git no soportado (versión %s)' % ver)
    pos, out = 12, []
    for _ in range(n):
        start = pos
        flags = struct.unpack('>H', data[pos + 60:pos + 62])[0]
        pos += 62
        if ver == 3 and flags & 0x4000:
            pos += 2
        end = data.index(b'\0', pos)
        out.append(data[pos:end].decode('utf-8'))
        pos = start + ((end - start) // 8 + 1) * 8
    return sorted(out)


def head_commit(repo):
    g = git_dir(repo)
    with open(os.path.join(g, 'HEAD'), encoding='utf-8') as fh:
        h = fh.read().strip()
    if not h.startswith('ref:'):
        return h
    ref = h.split(None, 1)[1]
    p = os.path.join(g, ref)
    if os.path.isfile(p):
        with open(p, encoding='utf-8') as fh:
            return fh.read().strip()
    with open(os.path.join(g, 'packed-refs'), encoding='utf-8') as fh:
        for line in fh:
            if line.strip().endswith(' ' + ref):
                return line.split()[0]
    raise SystemExit('no se encontró el commit de ' + ref)


def isbin(path):
    try:
        with open(path, 'rb') as fh:
            return b'\0' in fh.read(2048)
    except OSError:
        return True


def main(repo, out):
    files = ls_files(repo)
    skills = {}
    for f in files:
        p = f.split('/')
        if p[0] == 'skills' and len(p) > 2:
            skills.setdefault(p[1], []).append(f)
        elif p[0] == 'template':
            skills.setdefault('template', []).append(f)
    hosts = []
    for f in files:
        fp = os.path.join(repo, f)
        if isbin(fp):
            continue
        ext = os.path.splitext(f)[1]
        with open(fp, encoding='utf-8', errors='replace') as fh:
            for n, l in enumerate(fh, 1):
                for m in URL.finditer(l):
                    u = m.group(0).rstrip('.')
                    hm = re.match(r'https?://([A-Za-z0-9][^/:?#\s]*\.[A-Za-z0-9.-]+|localhost)', u)
                    if not hm:
                        continue
                    cls = 'peticion_probable' if (ext in CODE_EXT or REQ.search(l)) else 'enlace_o_ejemplo'
                    if NS.search(u + l) and ext in {'.xsd', '.xml', '.txt', '.py'} and not REQ.search(l):
                        cls = 'namespace_xml_o_licencia'
                    hosts.append(dict(file=f, line=n, host=hm.group(1), url=u, clase=cls, texto=l.strip()[:160]))
    risk = []
    for f in files:
        if os.path.splitext(f)[1] in CODE_EXT:
            with open(os.path.join(repo, f), encoding='utf-8', errors='replace') as fh:
                for n, l in enumerate(fh, 1):
                    m = RISK.search(l)
                    if m:
                        risk.append(dict(file=f, line=n, patron=m.group(0), texto=l.strip()[:140]))
    with open(os.path.join(out, 'codigo_riesgo.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['file', 'line', 'patron', 'texto'])
        w.writeheader()
        w.writerows(risk)
    inv = []
    for s, fl in sorted(skills.items()):
        smd = 'skills/%s/SKILL.md' % s if s != 'template' else 'template/SKILL.md'
        d = read_frontmatter(os.path.join(repo, smd)) if smd in fl else {}
        if '_fm_end' not in d:
            d = {}
        code = [f for f in fl if os.path.splitext(f)[1] in CODE_EXT]
        depth = 3 if s != 'template' else 2
        idx = 2 if s != 'template' else 1
        top = sorted({f.split('/')[idx] for f in fl if len(f.split('/')) > depth})
        hs = [h for h in hosts if h['file'] in fl]
        inv.append(dict(skill=s, name=d.get('name'), description_chars=len(d.get('description', '')),
                        frontmatter_keys=[k for k in d if not k.startswith('_')], skill_md_lines=d.get('_lines'),
                        files=len(fl), subdirs=top, license_file=any(f.endswith('LICENSE.txt') for f in fl),
                        code_files=code, code_count=len(code),
                        hosts_peticion_probable=sorted({h['host'] for h in hs if h['clase'] == 'peticion_probable'}),
                        hosts_enlace=sorted({h['host'] for h in hs if h['clase'] == 'enlace_o_ejemplo'}),
                        file_list=sorted(fl)))
    with open(os.path.join(out, 'inventario.json'), 'w', encoding='utf-8') as fh:
        json.dump(dict(commit=head_commit(repo), skills=inv, hosts=hosts), fh, indent=1, ensure_ascii=False)
    with open(os.path.join(out, 'inventario.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(['skill', 'name', 'frontmatter_keys', 'description_chars', 'skill_md_lines', 'archivos',
                    'archivos_codigo', 'licencia', 'subcarpetas', 'hosts_peticion_probable', 'hosts_enlace'])
        for i in inv:
            w.writerow([i['skill'], i['name'], '|'.join(i['frontmatter_keys']), i['description_chars'],
                        i['skill_md_lines'], i['files'], i['code_count'], i['license_file'], '|'.join(i['subdirs']),
                        '|'.join(i['hosts_peticion_probable']), '|'.join(i['hosts_enlace'])])
    with open(os.path.join(out, 'hosts.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['file', 'line', 'host', 'url', 'clase', 'texto'])
        w.writeheader()
        w.writerows(hosts)
    print('commit %s | archivos %d | skills %d | hosts %d | lineas de riesgo %d'
          % (head_commit(repo)[:12], len(files), len(skills), len(hosts), len(risk)))
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))

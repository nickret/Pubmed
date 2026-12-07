#!/usr/bin/env python3
"""Cliente mínimo de NCBI E-utilities para PubMed (solo biblioteca estándar).

Único host contactado: eutils.ncbi.nlm.nih.gov (HTTPS).
- Limitador de tasa: 3 peticiones/s sin clave, 10/s con NCBI_API_KEY (margen de seguridad incluido).
- `tool` y `email` en cada petición (--tool/--email o NCBI_TOOL/NCBI_EMAIL).
- La clave se lee SOLO de la variable NCBI_API_KEY; nunca se imprime ni se escribe.
- POST automático con más de 200 UIDs.
- Reintento con espera ante HTTP 429/502/503/504 (respeta Retry-After).
- PubMed: esearch/efetch por historial no pasan del registro 9 999 (verificado 2026-12-06).
- Escribe solo en la ruta indicada con --out; si no, imprime en stdout.

Ejecuta `python3 eutils.py --help` y `python3 eutils.py <subcomando> --help`.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
DEFAULT_TOOL = "pubmed-skills"
DEFAULT_EMAIL = "pubmed-skills-user@example.com"
POST_THRESHOLD = 200          # NCBI: usar POST con más de 200 UIDs
PUBMED_MAX_RECORDS = 9999     # observado: retstart máx. 9998, 9 999 registros
RETRY_STATUS = {429, 502, 503, 504}


class RateLimiter:
    """Espacia peticiones a `rate` por segundo. Reloj y espera inyectables (para tests)."""

    def __init__(self, rate, clock=time.monotonic, sleep=time.sleep, margin=1.1):
        if rate <= 0:
            raise ValueError("rate debe ser > 0")
        self.interval = margin / float(rate)
        self.clock = clock
        self.sleep = sleep
        self._next = None

    def wait(self):
        now = self.clock()
        if self._next is not None and now < self._next:
            self.sleep(self._next - now)
            now = self.clock()
        self._next = now + self.interval


class EUtilsError(Exception):
    pass


class Client:
    def __init__(self, tool=None, email=None, api_key=None, limiter=None,
                 opener=None, sleep=time.sleep, max_retries=4, timeout=120):
        env = os.environ
        self.tool = tool or env.get("NCBI_TOOL") or DEFAULT_TOOL
        self.email = email or env.get("NCBI_EMAIL") or DEFAULT_EMAIL
        self.api_key = api_key if api_key is not None else env.get("NCBI_API_KEY")
        self.limiter = limiter or RateLimiter(10 if self.api_key else 3)
        self.opener = opener or urllib.request.urlopen
        self.sleep = sleep
        self.max_retries = max_retries
        self.timeout = timeout

    def _params(self, params):
        p = {k: v for k, v in params.items() if v is not None and v != ""}
        p["tool"] = self.tool
        p["email"] = self.email
        if self.api_key:
            p["api_key"] = self.api_key
        return p

    def request(self, endpoint, params, n_ids=0):
        url = BASE + endpoint + ".fcgi"
        data = urllib.parse.urlencode(self._params(params), doseq=True)
        use_post = n_ids > POST_THRESHOLD or len(data) > 1800
        attempt = 0
        while True:
            self.limiter.wait()
            if use_post:
                req = urllib.request.Request(url, data=data.encode("utf-8"), method="POST")
            else:
                req = urllib.request.Request(url + "?" + data, method="GET")
            try:
                with self.opener(req, timeout=self.timeout) as resp:
                    body = resp.read().decode("utf-8", errors="replace")
                if '"API rate limit exceeded"' in body[:200]:
                    raise _RateLimited(None)
                return body
            except urllib.error.HTTPError as e:
                status = e.code
                retry_after = e.headers.get("Retry-After") if e.headers else None
                body = e.read().decode("utf-8", errors="replace") if hasattr(e, "read") else ""
                if status in RETRY_STATUS and attempt < self.max_retries:
                    attempt += 1
                    self.sleep(_backoff(retry_after, attempt))
                    continue
                raise EUtilsError("HTTP %s en %s: %s" % (status, endpoint, _short(body)))
            except _RateLimited:
                if attempt < self.max_retries:
                    attempt += 1
                    self.sleep(_backoff(None, attempt))
                    continue
                raise EUtilsError("límite de tasa excedido tras %d reintentos" % attempt)

    def json(self, endpoint, params, n_ids=0):
        params = dict(params, retmode="json")
        body = self.request(endpoint, params, n_ids)
        try:
            return json.loads(body)
        except ValueError:
            raise EUtilsError("respuesta no JSON de %s: %s" % (endpoint, _short(body)))


class _RateLimited(Exception):
    pass


def _backoff(retry_after, attempt):
    try:
        if retry_after is not None:
            return max(1.0, float(retry_after))
    except ValueError:
        pass
    return min(30.0, 2.0 ** attempt)


def _short(text, n=400):
    text = " ".join(text.split())
    return text[:n]


def _check_window(db, retstart, retmax):
    if db == "pubmed" and retstart + retmax > PUBMED_MAX_RECORDS:
        raise EUtilsError(
            "PubMed solo entrega los primeros %d registros de una búsqueda "
            "(retstart=%d + retmax=%d). Divide la búsqueda por fechas ([dp]/mindate-maxdate)."
            % (PUBMED_MAX_RECORDS, retstart, retmax))


def esearch(c, term, db="pubmed", retmax=20, retstart=0, sort=None, usehistory=False,
            datetype=None, mindate=None, maxdate=None, reldate=None):
    _check_window(db, retstart, retmax)
    d = c.json("esearch", dict(db=db, term=term, retmax=retmax, retstart=retstart, sort=sort,
                               usehistory="y" if usehistory else None, datetype=datetype,
                               mindate=mindate, maxdate=maxdate, reldate=reldate))
    r = d.get("esearchresult", {})
    if "ERROR" in r:
        raise EUtilsError("esearch: " + _short(r["ERROR"]))
    out = dict(db=db, term=term, count=int(r.get("count", 0)),
               querytranslation=r.get("querytranslation"),
               ids=r.get("idlist", []), retstart=retstart, retmax=retmax,
               warnings=r.get("warninglist") or {}, errors=r.get("errorlist") or {})
    if usehistory:
        out["webenv"] = r.get("webenv")
        out["query_key"] = r.get("querykey")
    return out


def esummary(c, ids, db="pubmed", batch=200):
    items = []
    for chunk in _chunks(ids, batch):
        d = c.json("esummary", dict(db=db, id=",".join(chunk)), n_ids=len(chunk))
        res = d.get("result", {})
        for uid in chunk:
            rec = res.get(uid)
            if rec is None or "error" in rec:
                items.append(dict(uid=uid, exists=False,
                                  error=(rec or {}).get("error", "sin registro")))
                continue
            if db == "mesh":
                terms = rec.get("ds_meshterms") or []
                items.append(dict(uid=uid, exists=True, heading=terms[0] if terms else None,
                                  entry_terms=terms[1:], mesh_ui=rec.get("ds_meshui")))
            else:
                doi = next((a.get("value") for a in rec.get("articleids", [])
                            if a.get("idtype") == "doi"), None)
                items.append(dict(uid=uid, exists=True, title=rec.get("title"),
                                  authors=[a.get("name") for a in rec.get("authors", [])],
                                  source=rec.get("source"), pubdate=rec.get("pubdate"),
                                  pubtype=rec.get("pubtype", []), doi=doi))
    return items


def efetch(c, ids=None, db="pubmed", rettype="abstract", retmode="text",
           webenv=None, query_key=None, retstart=0, retmax=20, batch=200):
    if ids:
        parts = []
        for chunk in _chunks(ids, batch):
            parts.append(c.request("efetch", dict(db=db, id=",".join(chunk), rettype=rettype,
                                                  retmode=retmode), n_ids=len(chunk)))
        return "\n".join(parts)
    if not (webenv and query_key):
        raise EUtilsError("efetch necesita --ids o --webenv + --query-key")
    _check_window(db, retstart, retmax)
    return c.request("efetch", dict(db=db, WebEnv=webenv, query_key=query_key, rettype=rettype,
                                    retmode=retmode, retstart=retstart, retmax=retmax))


def elink(c, ids, linkname, dbfrom="pubmed", db="pubmed", per_id=False):
    if per_id:
        params = dict(dbfrom=dbfrom, db=db, linkname=linkname, id=list(ids))
    else:
        params = dict(dbfrom=dbfrom, db=db, linkname=linkname, id=",".join(ids))
    d = c.json("elink", params, n_ids=len(ids))
    out = []
    for s in d.get("linksets", []):
        links = []
        for ldb in s.get("linksetdbs", []):
            if ldb.get("linkname") == linkname:
                links = ldb.get("links", [])
        out.append(dict(ids=s.get("ids", []), linkname=linkname, n_links=len(links), links=links))
    return dict(per_id=per_id, linksets=out)


def mesh_check(c, terms):
    """Comprueba encabezados MeSH contra db=mesh. Nunca uses un MeSH de memoria."""
    out = []
    for t in terms:
        r = esearch(c, '"%s"[MeSH Terms]' % t.replace('"', ""), db="mesh", retmax=5)
        heads = esummary(c, r["ids"], db="mesh") if r["ids"] else []
        exact = [h for h in heads if h.get("heading", "").lower() == t.lower()]
        out.append(dict(term=t, exists=bool(exact), count=r["count"],
                        headings=[h.get("heading") for h in heads],
                        mesh_ui=exact[0]["mesh_ui"] if exact else None,
                        querytranslation=r["querytranslation"]))
    return out


def einfo(c, db="pubmed"):
    d = c.json("einfo", dict(db=db))
    info = (d.get("einforesult", {}).get("dbinfo") or [{}])[0]
    return dict(db=info.get("dbname"), count=info.get("count"), lastupdate=info.get("lastupdate"),
                dbbuild=info.get("dbbuild"),
                fields=[f.get("name") for f in info.get("fieldlist", [])])


def _chunks(seq, n):
    seq = list(seq)
    for i in range(0, len(seq), n):
        yield seq[i:i + n]


def _read_ids(args):
    ids = []
    if getattr(args, "ids", None):
        ids += [x.strip() for x in args.ids.split(",") if x.strip()]
    if getattr(args, "ids_file", None):
        with open(args.ids_file, encoding="utf-8") as fh:
            for line in fh:
                ids += [x.strip() for x in line.replace(",", " ").split() if x.strip()]
    bad = [i for i in ids if not i.isdigit()]
    if bad:
        raise EUtilsError("UIDs no numéricos: %s" % bad[:5])
    return ids


def build_parser():
    p = argparse.ArgumentParser(
        prog="eutils.py",
        description="Cliente NCBI E-utilities (PubMed). Salida JSON salvo efetch de texto. "
                    "Host único: eutils.ncbi.nlm.nih.gov. Tasa: 3/s sin clave, 10/s con "
                    "NCBI_API_KEY. Códigos de salida: 0 ok, 2 error de NCBI o de parámetros.")
    p.add_argument("--tool", help="parámetro tool (por defecto NCBI_TOOL o 'pubmed-skills')")
    p.add_argument("--email", help="parámetro email (por defecto NCBI_EMAIL o un genérico)")
    p.add_argument("--out", help="archivo de salida; única ruta en la que escribe el script")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("esearch", help="buscar; devuelve count, querytranslation e ids")
    s.add_argument("--term", required=True)
    s.add_argument("--db", default="pubmed")
    s.add_argument("--retmax", type=int, default=20, help="PubMed: retstart+retmax <= 9999")
    s.add_argument("--retstart", type=int, default=0)
    s.add_argument("--sort", help="relevance | pub_date | Author | JournalName")
    s.add_argument("--usehistory", action="store_true", help="devuelve webenv y query_key")
    s.add_argument("--datetype", help="edat | pdat | mdat")
    s.add_argument("--mindate", help="AAAA/MM/DD (con --maxdate)")
    s.add_argument("--maxdate")
    s.add_argument("--reldate", type=int, help="últimos N días según --datetype")

    s = sub.add_parser("esummary", help="metadatos (título, autores, revista, fecha, DOI)")
    s.add_argument("--ids", help="UIDs separados por coma")
    s.add_argument("--ids-file", help="archivo con UIDs (uno por línea o separados por coma)")
    s.add_argument("--db", default="pubmed")

    s = sub.add_parser("efetch", help="registros completos (abstract, medline, xml, uilist)")
    s.add_argument("--ids")
    s.add_argument("--ids-file")
    s.add_argument("--db", default="pubmed")
    s.add_argument("--rettype", default="abstract", help="abstract | medline | uilist | xml(=vacío)")
    s.add_argument("--retmode", default="text", help="text | xml")
    s.add_argument("--webenv")
    s.add_argument("--query-key")
    s.add_argument("--retstart", type=int, default=0)
    s.add_argument("--retmax", type=int, default=20)

    s = sub.add_parser("elink", help="enlaces (citado por, similares, a PMC)")
    s.add_argument("--ids")
    s.add_argument("--ids-file")
    s.add_argument("--linkname", default="pubmed_pubmed_citedin",
                   help="pubmed_pubmed_citedin | pubmed_pubmed | pubmed_pmc ...")
    s.add_argument("--per-id", action="store_true",
                   help="un conjunto de enlaces por UID (si no, NCBI devuelve la unión)")

    s = sub.add_parser("mesh", help="verifica que cada término sea un encabezado MeSH exacto")
    s.add_argument("terms", nargs="+")

    s = sub.add_parser("einfo", help="estado de la base (build, recuento, campos)")
    s.add_argument("--db", default="pubmed")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    c = Client(tool=args.tool, email=args.email)
    try:
        if args.cmd == "esearch":
            res = esearch(c, args.term, args.db, args.retmax, args.retstart, args.sort,
                          args.usehistory, args.datetype, args.mindate, args.maxdate, args.reldate)
        elif args.cmd == "esummary":
            res = esummary(c, _read_ids(args), args.db)
        elif args.cmd == "efetch":
            rettype = "" if args.rettype == "xml" else args.rettype
            retmode = "xml" if args.rettype == "xml" else args.retmode
            res = efetch(c, _read_ids(args), args.db, rettype, retmode, args.webenv,
                         args.query_key, args.retstart, args.retmax)
        elif args.cmd == "elink":
            res = elink(c, _read_ids(args), args.linkname, per_id=args.per_id)
        elif args.cmd == "mesh":
            res = mesh_check(c, args.terms)
        else:
            res = einfo(c, args.db)
    except EUtilsError as e:
        sys.stderr.write("ERROR: %s\n" % e)
        return 2
    text = res if isinstance(res, str) else json.dumps(res, ensure_ascii=False, indent=1)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text + ("\n" if not text.endswith("\n") else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())

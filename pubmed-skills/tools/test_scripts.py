#!/usr/bin/env python3
"""Pruebas sin red de los scripts (reloj simulado y abridor HTTP falso).

Uso: python3 tools/test_scripts.py   (unittest; no escribe archivos ni abre conexiones)
"""
import sys as _sys
_sys.dont_write_bytecode = True
import importlib.util
import io
import json
import os
import sys
import unittest
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


eu = load("eutils", "skills/pubmed-eutils-client/scripts/eutils.py")
vp = load("verify_pmids", "skills/pubmed-abstract-extractor/scripts/verify_pmids.py")
cx = load("ctxp_export", "skills/pubmed-citation-export/scripts/ctxp_export.py")
sys.path.insert(0, os.path.join(ROOT, "tools"))
cl = load("check_links", "tools/check_links.py")


class FakeClock:
    def __init__(self):
        self.t = 0.0
        self.sleeps = []

    def clock(self):
        return self.t

    def sleep(self, s):
        self.sleeps.append(s)
        self.t += s


class Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class FakeOpener:
    def __init__(self, clock, script):
        self.clock, self.script, self.calls = clock, list(script), []

    def __call__(self, req, timeout=None):
        self.calls.append((self.clock.t, req))
        item = self.script.pop(0) if self.script else (200, b'{"esearchresult":{"count":"0","idlist":[]}}', {})
        status, body, headers = item
        if status != 200:
            raise urllib.error.HTTPError(getattr(req, "full_url", req), status, "x", headers, io.BytesIO(body))
        return Resp(body)


def max_in_window(times, window=1.0):
    best = 0
    for i, t in enumerate(times):
        best = max(best, sum(1 for u in times[i:] if u < t + window))
    return best


class TestRate(unittest.TestCase):
    def run_n(self, key, n=50):
        c = FakeClock()
        op = FakeOpener(c, [])
        cli = eu.Client(api_key=key, limiter=eu.RateLimiter(10 if key else 3, c.clock, c.sleep),
                        opener=op, sleep=c.sleep)
        for _ in range(n):
            eu.esearch(cli, "x", retmax=0)
        return [t for t, _ in op.calls], op

    def test_sin_clave_max_3_por_segundo(self):
        times, _ = self.run_n(None)
        self.assertLessEqual(max_in_window(times), 3)

    def test_con_clave_max_10_por_segundo(self):
        times, op = self.run_n("CLAVE-FALSA-DE-PRUEBA")
        self.assertLessEqual(max_in_window(times), 10)
        self.assertGreaterEqual(max_in_window(times), 9)

    def test_tool_email_en_cada_peticion(self):
        _, op = self.run_n(None, 3)
        for _, req in op.calls:
            self.assertIn("tool=", req.full_url)
            self.assertIn("email=", req.full_url)


class TestClient(unittest.TestCase):
    def make(self, script):
        c = FakeClock()
        op = FakeOpener(c, script)
        cli = eu.Client(api_key="", limiter=eu.RateLimiter(3, c.clock, c.sleep), opener=op, sleep=c.sleep)
        return cli, op, c

    def test_429_respeta_retry_after(self):
        body = b'{"error":"API rate limit exceeded","count":"4","limit":"3"}'
        ok = b'{"esearchresult":{"count":"5","idlist":["1"],"querytranslation":"x"}}'
        cli, op, c = self.make([(429, body, {"Retry-After": "2"}), (200, ok, {})])
        r = eu.esearch(cli, "x")
        self.assertEqual(r["count"], 5)
        self.assertIn(2.0, c.sleeps)
        self.assertEqual(len(op.calls), 2)

    def test_429_persistente_falla_con_error(self):
        body = b'{"error":"API rate limit exceeded"}'
        cli, op, c = self.make([(429, body, {})] * 10)
        with self.assertRaises(eu.EUtilsError):
            eu.esearch(cli, "x")
        self.assertEqual(len(op.calls), 5)

    def test_post_con_mas_de_200_ids(self):
        ok = b'{"result":{"uids":[]}}'
        cli, op, c = self.make([(200, ok, {})])
        eu.esummary(cli, [str(i) for i in range(1, 202)], batch=500)
        self.assertEqual(op.calls[0][1].get_method(), "POST")

    def test_get_con_pocos_ids(self):
        cli, op, c = self.make([(200, b'{"result":{"uids":[]}}', {})])
        eu.esummary(cli, ["1", "2"])
        self.assertEqual(op.calls[0][1].get_method(), "GET")

    def test_ventana_pubmed_9999(self):
        cli, op, c = self.make([])
        with self.assertRaises(eu.EUtilsError):
            eu.esearch(cli, "x", retstart=9990, retmax=20)
        self.assertEqual(op.calls, [])

    def test_error_en_json_200(self):
        err = b'{"esearchresult":{"ERROR":"retstart cannot be larger than 9998"}}'
        cli, op, c = self.make([(200, err, {})])
        with self.assertRaises(eu.EUtilsError):
            eu.esearch(cli, "x")

    def test_clave_no_aparece_en_salida(self):
        c = FakeClock()
        ok = b'{"esearchresult":{"count":"1","idlist":["1"],"querytranslation":"x"}}'
        op = FakeOpener(c, [(200, ok, {})])
        cli = eu.Client(api_key="SECRETO123", limiter=eu.RateLimiter(10, c.clock, c.sleep), opener=op, sleep=c.sleep)
        out = json.dumps(eu.esearch(cli, "x"))
        self.assertNotIn("SECRETO123", out)


class TestCtxp(unittest.TestCase):
    def test_serie_sin_concurrencia_y_ritmo(self):
        c = FakeClock()
        op = FakeOpener(c, [(200, b"TY  - JOUR\nER  - \n", {})] * 5)
        text, failed = cx.export(["1", "2", "3", "4", "5"], "ris", sleep=c.sleep, opener=op)
        times = [t for t, _ in op.calls]
        self.assertEqual(failed, [])
        self.assertLessEqual(max_in_window(times), 3)
        self.assertEqual(sorted(times), times)


class TestVerify(unittest.TestCase):
    # Búsqueda simulada con datos reales del 2026-12-06: 38290963 y 35300888 existen (títulos de
    # esummary); 99999999 no existe (esummary: "cannot get document summary").
    REAL = {"38290963": "Thulium Fiber Laser Versus Holmium:Yttrium Aluminum Garnet for Lithotripsy: "
                        "A Systematic Review and Meta-analysis.",
            "35300888": "Thulium Fibre Laser versus Holmium:YAG for Ureteroscopic Lithotripsy: Outcomes "
                        "from a Prospective Randomised Clinical Trial."}

    def lookup(self, ids):
        return {i: self.REAL.get(i) for i in ids}

    def test_detecta_inexistente_y_titulo(self):
        txt = ('PMID: 38290963 — "Thulium Fiber Laser Versus Holmium:Yttrium Aluminum Garnet for Lithotripsy: '
               'A Systematic Review and Meta-analysis"\n'
               'PMID: 35300888 — "Titulo equivocado a proposito"\nDato (PMID: 99999999)\n')
        s, rows = vp.verify(txt, self.lookup)
        self.assertEqual(s["inexistentes"], 1)
        self.assertEqual(s["titulos_discordantes"], 1)

    def test_cita_literal_antes_del_pmid_no_es_titulo(self):
        txt = 'Los autores dicen: "algo que no es el titulo" (PMID: 38290963)\n'
        s, rows = vp.verify(txt, self.lookup)
        self.assertEqual(s["titulos_discordantes"], 0)


class TestVerifyComillas(unittest.TestCase):
    # Caso real encontrado en evals (2026-12-06): título de PMID 33769013 con comillas internas.
    def test_titulo_con_comillas_internas(self):
        real = '"VirtualBasket" ureteroscopic holmium laser lithotripsy: intraoperative and early postoperative outcomes.'
        txt = '- PMID: 33769013 — "%s"\n' % real
        s, rows = vp.verify(txt, lambda ids: {"33769013": real})
        self.assertEqual(s["titulos_discordantes"], 0)
        self.assertEqual(rows[0]["claimed_title"], real)


class TestLinks(unittest.TestCase):
    def test_repo_sin_enlaces_rotos(self):
        self.assertEqual(cl.main(ROOT), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

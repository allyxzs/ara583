import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from seguranca import core, server  # noqa: E402
from seguranca.web import PAGINA  # noqa: E402


class TestRondas(unittest.TestCase):
    def setUp(self):
        self.r = core.demo()["rondas"]
        self.pontos = {p["id"]: p for p in self.r["pontos"]}

    def test_cobertura_e_atrasados(self):
        self.assertEqual(self.r["cobertura_pct"], 60.0)
        self.assertEqual(self.r["atrasados"], ["quadra", "maquinas"])
        self.assertEqual(self.r["visitas_total"], 11)

    def test_atraso_em_minutos(self):
        self.assertEqual(self.pontos["quadra"]["atraso_min"], 50)
        self.assertEqual(self.pontos["maquinas"]["atraso_min"], 30)
        self.assertEqual(self.pontos["portaria"]["proxima_prevista"], "2026-12-15T22:05")

    def test_meta_e_cumprimento(self):
        self.assertEqual(self.pontos["portaria"]["meta_ate_agora"], 4)
        self.assertEqual(self.pontos["quadra"]["cumprimento_pct"], 50.0)
        self.assertEqual(self.pontos["garagem"]["cumprimento_pct"], 100.0)

    def test_sem_registro(self):
        dados = core.dados_demo()
        dados["pontos"].append({"id": "telhado", "nome": "Telhado", "intervalo_min": 240})
        r = core.analisar_plantao(dados)["rondas"]
        self.assertEqual(r["sem_registro"], ["telhado"])

    def test_ponto_desconhecido_e_futuro(self):
        dados = core.dados_demo()
        dados["registros_ronda"].append(
            {"ponto_id": "nada", "horario": "2026-12-15T21:00"})
        with self.assertRaises(core.ErroSeguranca):
            core.analisar_plantao(dados)
        dados = core.dados_demo()
        dados["registros_ronda"].append(
            {"ponto_id": "quadra", "horario": "2026-12-15T23:00"})
        with self.assertRaises(core.ErroSeguranca):
            core.analisar_plantao(dados)


class TestAcessos(unittest.TestCase):
    def setUp(self):
        self.a = core.demo()["acessos"]

    def test_dentro_e_saidas(self):
        self.assertEqual(self.a["total_entradas"], 5)
        self.assertEqual(self.a["total_dentro"], 3)
        self.assertEqual(self.a["saidas_registradas"], 2)
        self.assertEqual(self.a["permanencia_media_min"], 106.0)

    def test_alerta_visita_longa(self):
        self.assertEqual(len(self.a["alertas"]), 1)
        self.assertEqual(self.a["alertas"][0]["permanencia_min"], 330)

    def test_saida_antes_da_entrada(self):
        dados = core.dados_demo()
        dados["acessos"][0]["saida"] = "2026-12-15T17:00"
        with self.assertRaises(core.ErroSeguranca):
            core.analisar_plantao(dados)

    def test_tipo_invalido(self):
        dados = core.dados_demo()
        dados["acessos"][0]["tipo"] = "invasor"
        with self.assertRaises(core.ErroSeguranca):
            core.analisar_plantao(dados)


class TestOcorrenciasEStatus(unittest.TestCase):
    def setUp(self):
        self.d = core.demo()

    def test_vencidas_por_sla(self):
        self.assertEqual(self.d["ocorrencias"]["vencidas"], ["OC-104"])
        self.assertEqual(self.d["ocorrencias"]["por_status"]["resolvida"], 1)

    def test_ordem_abertas_por_severidade(self):
        ids = [o["id"] for o in self.d["ocorrencias"]["abertas"]]
        self.assertEqual(ids, ["OC-104", "OC-102", "OC-101"])

    def test_status_geral_transparente(self):
        s = self.d["status_geral"]
        self.assertEqual(s["nota"], 54)  # 100 -16 rondas -25 crítica vencida -5 visita longa
        self.assertEqual(s["nivel"], "alerta")
        self.assertEqual(len(s["fatores"]), 3)

    def test_plantao_tranquilo_nota_100(self):
        dados = core.dados_demo()
        dados["registros_ronda"] += [
            {"ponto_id": "quadra", "horario": "2026-12-15T21:10"},
            {"ponto_id": "maquinas", "horario": "2026-12-15T21:30"}]
        dados["acessos"][2]["saida"] = "2026-12-15T20:00"
        dados["ocorrencias"] = [o for o in dados["ocorrencias"] if o["id"] != "OC-104"]
        s = core.analisar_plantao(dados)["status_geral"]
        self.assertEqual((s["nota"], s["nivel"]), (100, "tranquilo"))

    def test_ressalva_presente(self):
        self.assertIn("não é sistema de vigilância", self.d["ressalva"])
        self.assertIn("não é um sistema de vigilância", PAGINA)

    def test_demo_deterministica_e_grafico(self):
        self.assertEqual(core.demo(), core.demo())
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        self.assertIn("Quadra e playground", svg)
        self.assertIn("não é sistema de vigilância", svg)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), server.fazer_handler())
        cls.porta = cls.srv.server_address[1]
        cls.fio = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{caminho}", timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def test_health_exato(self):
        codigo, corpo = self._get("/api/health")
        self.assertEqual(codigo, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara583", "porta": 5830})

    def test_pagina_e_demo(self):
        codigo, corpo = self._get("/")
        self.assertEqual(codigo, 200)
        self.assertIn("Livro de ocorrências", corpo)
        self.assertIn("Monitor da guarita", corpo)
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["status_geral"]["nota"], 54)

    def test_post_plantao_e_erro(self):
        dados = json.dumps(core.dados_demo()).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/plantao", data=dados,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            self.assertEqual(json.loads(r.read())["rondas"]["cobertura_pct"], 60.0)
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/plantao", data=b'{"pontos": []}',
            headers={"Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()

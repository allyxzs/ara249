import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from documentos_compartilhados import core, server  # noqa: E402


class TestNucleo(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        self.assertEqual(core.grafico_svg(), core.grafico_svg())

    def test_demo_valores(self):
        r = core.demo()
        self.assertEqual(r["total_versoes"], 4)
        self.assertEqual(r["versao_atual"], 4)
        rc = r["resumo_comentarios"]
        self.assertEqual((rc["total"], rc["abertos"], rc["resolvidos"]), (6, 4, 2))
        self.assertEqual(rc["orfaos"], 1)  # "quadra de areia" sumiu
        self.assertEqual(rc["taxa_resolucao_pct"], 33)
        self.assertEqual(r["podem_editar"], ["lia", "rafa", "bento"])
        self.assertEqual(r["so_leem"], ["seu antonio"])
        self.assertEqual(r["indice_colaboracao"], 100 - 24 - 8)

    def test_diff_palavras(self):
        r = core.analisar({"versoes": [
            {"numero": 1, "autor": "a", "texto": "um dois três"},
            {"numero": 2, "autor": "b", "texto": "um dois quatro cinco"}]})
        v2 = r["historico"][1]
        self.assertEqual((v2["adicionadas"], v2["removidas"]), (2, 1))
        self.assertGreater(v2["similaridade"], 0)

    def test_versoes_fora_de_ordem(self):
        r = core.analisar({"versoes": [
            {"numero": 2, "autor": "b", "texto": "texto novo aqui"},
            {"numero": 1, "autor": "a", "texto": "texto velho"}]})
        self.assertEqual([h["numero"] for h in r["historico"]], [1, 2])

    def test_segredo_mascarado(self):
        r = core.demo()
        texto = json.dumps(r, ensure_ascii=False) + core.formatar(r)
        self.assertNotIn("exemplo-secreto-123", texto)
        self.assertIn("token=••••", texto)
        self.assertEqual(core.mascarar("Bearer abc123"), "Bearer ••••")
        self.assertNotIn("maria@exemplo.com", core.mascarar("maria@exemplo.com"))

    def test_sem_editor_penaliza(self):
        r = core.analisar({"versoes": [{"autor": "a", "texto": "oi mundo"}],
                           "permissoes": [{"pessoa": "x", "papel": "leitor"}]})
        self.assertEqual(r["podem_editar"], [])
        self.assertLess(r["indice_colaboracao"], 80)
        self.assertTrue(any("editor" in rec for rec in r["recomendacoes"]))

    def test_entradas_invalidas(self):
        with self.assertRaises(ValueError):
            core.analisar({})
        with self.assertRaises(ValueError):
            core.analisar({"versoes": [{"autor": "a", "texto": "  "}]})
        with self.assertRaises(ValueError):
            core.analisar({"versoes": [{"autor": "a", "texto": "x"},
                                       {"autor": "b", "texto": "y"}]}) \
                if False else core.analisar(
                    {"versoes": [{"numero": 1, "texto": "x"},
                                 {"numero": 1, "texto": "y"}]})
        with self.assertRaises(ValueError):
            core.analisar({"versoes": [{"texto": "x"}],
                           "permissoes": [{"pessoa": "a", "papel": "chefão"}]})

    def test_grafico_contem_dados(self):
        svg = core.grafico_svg()
        self.assertIn("ARA 249", svg)
        self.assertIn("Proposta do mutirão", svg)
        self.assertTrue(svg.endswith("</svg>\n"))

    def test_formatar(self):
        texto = core.formatar(core.demo())
        self.assertIn("índice de colaboração 68/100", texto)
        self.assertIn("[aberto, órfão] rafa", texto)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = server.make_server(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _get(self, caminho):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara249", "porta": 2490})

    def test_pagina(self):
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("Documentos", corpo)
        self.assertIn("2490", corpo)

    def test_demo_api(self):
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["versao_atual"], 4)

    def test_post_analisar(self):
        dados = json.dumps(core.demo_dados()).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar", data=dados,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            self.assertEqual(json.loads(r.read())["indice_colaboracao"], 68)

    def test_post_invalido(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar", data=b"{}",
            headers={"Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()

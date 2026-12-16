"""Servidor local do ARA 249 — só 127.0.0.1, só biblioteca padrão."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA


def make_server(porta=core.PORTA):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # silêncio: nada de log com dados
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo if isinstance(corpo, bytes) else corpo.encode("utf-8")
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                self._enviar(200, PAGINA, "text/html; charset=utf-8")
            elif self.path == "/api/health":
                self._enviar(200, json.dumps(
                    {"ok": True, "agente": core.AGENTE, "porta": core.PORTA}))
            elif self.path == "/api/demo":
                self._enviar(200, json.dumps(core.demo(), ensure_ascii=False))
            else:
                self._enviar(404, json.dumps({"erro": "rota não encontrada"}))

        def do_POST(self):
            if self.path != "/api/analisar":
                self._enviar(404, json.dumps({"erro": "rota não encontrada"}))
                return
            try:
                tamanho = int(self.headers.get("Content-Length") or 0)
                dados = json.loads(self.rfile.read(tamanho) or b"{}")
                resultado = core.analisar(dados)
            except (ValueError, json.JSONDecodeError) as exc:
                self._enviar(400, json.dumps({"erro": str(exc)}, ensure_ascii=False))
                return
            self._enviar(200, json.dumps(resultado, ensure_ascii=False))

    return ThreadingHTTPServer(("127.0.0.1", porta), Handler)


def serve(porta=core.PORTA):
    servidor = make_server(porta)
    print(f"ARA 249 em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()

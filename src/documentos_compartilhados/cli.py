"""CLI do ARA 249: demo, analisar, grafico, serve, --version."""
import json
import os
import sys

from . import core, server

AJUDA = """ARA 249 · Documentos Compartilhados — edição conjunta com comentários e versões

Uso:
  ara249 demo                       documento fictício analisado (offline)
  ara249 analisar <arquivo.json>    analisa o seu documento compartilhado
  ara249 grafico [caminho.svg]      gera o gráfico (padrão: assets/grafico.svg)
  ara249 serve [--porta N]          página local em 127.0.0.1:2490
  ara249 --version
"""


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "ajuda"):
        print(AJUDA)
        return 0
    comando, resto = argv[0], argv[1:]
    try:
        if comando == "--version":
            print(f"ara249 {core.VERSAO}")
        elif comando == "demo":
            print(core.formatar(core.demo()))
        elif comando == "analisar":
            if not resto:
                print("uso: ara249 analisar <arquivo.json>", file=sys.stderr)
                return 2
            with open(resto[0], encoding="utf-8") as arq:
                dados = json.load(arq)
            print(core.formatar(core.analisar(dados)))
        elif comando == "grafico":
            destino = resto[0] if resto else os.path.join("assets", "grafico.svg")
            os.makedirs(os.path.dirname(destino) or ".", exist_ok=True)
            with open(destino, "w", encoding="utf-8") as arq:
                arq.write(core.grafico_svg())
            print(f"gráfico gerado em {destino}")
        elif comando == "serve":
            porta = core.PORTA
            if "--porta" in resto:
                porta = int(resto[resto.index("--porta") + 1])
            server.serve(porta)
        else:
            print(f"comando desconhecido: {comando}\n\n{AJUDA}", file=sys.stderr)
            return 2
    except (OSError, ValueError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    return 0

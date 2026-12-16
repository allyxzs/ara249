#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (1100x640) com PIL.
Azul-noite e ciano: documento herói, comentários laterais, pílulas de
versão — números reais da demo do agente."""
import os
import sys
import textwrap

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from documentos_compartilhados import core  # noqa: E402

RAIZ = os.path.join(os.path.dirname(__file__), "..")
L, A = 1100, 640


def fonte(t, b=False):
    nome = "DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf"
    for pasta in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
        if os.path.exists(pasta + nome):
            return ImageFont.truetype(pasta + nome, t)
    return ImageFont.load_default()


def cena(quadro):
    d = core.demo()
    img = Image.new("RGB", (L, A), (4, 16, 31))
    dr = ImageDraw.Draw(img, "RGBA")
    dr.ellipse([-240, -280, 560, 260], fill=(11, 53, 86, 130))
    dr.ellipse([780, -240, 1300, 220], fill=(8, 51, 68, 110))
    dr.rounded_rectangle([36, 28, 96, 88], 16, fill=(34, 211, 238))
    dr.text((48, 44), "249", font=fonte(24, True), fill=(4, 16, 31))
    dr.text((112, 32), "ARA 249 · Documentos Compartilhados",
            font=fonte(30, True), fill=(230, 247, 255))
    dr.text((114, 70), "edição conjunta · comentários · versões — 127.0.0.1:2490",
            font=fonte(16), fill=(143, 199, 232))
    # pílulas de versão (a ativa anda com o quadro)
    ativa = quadro % 4
    x = 760
    for i, h in enumerate(d["historico"]):
        cor = (34, 211, 238) if i == ativa else (20, 44, 66)
        dr.rounded_rectangle([x, 36, x + 64, 76], 20, fill=cor,
                             outline=(125, 211, 252), width=1)
        dr.text((x + 16, 46), f"v{h['numero']}", font=fonte(18, True),
                fill=(4, 16, 31) if i == ativa else (230, 247, 255))
        x += 76
    # documento herói
    dr.rounded_rectangle([36, 112, 680, 606], 24, fill=(10, 30, 50),
                         outline=(34, 211, 238), width=2)
    dr.text((64, 134), d["titulo"], font=fonte(25, True), fill=(230, 247, 255))
    h = d["historico"][ativa]
    dr.text((64, 170), f"v{h['numero']} · {h['autor']} · {h['data']} · "
            f"{h['palavras']} palavras (+{h['adicionadas']} −{h['removidas']})",
            font=fonte(15), fill=(125, 211, 252))
    y = 208
    for linha in textwrap.wrap(h["texto"], 52):
        dr.text((64, y), linha, font=fonte(18), fill=(214, 240, 255))
        y += 30
    # cursor piscando
    if quadro % 2 == 0:
        dr.rectangle([64, y + 6, 76, y + 30], fill=(34, 211, 238))
    rc = d["resumo_comentarios"]
    numeros = [(str(d["indice_colaboracao"]), "índice /100", (34, 211, 238)),
               (str(rc["abertos"]), "abertos", (230, 247, 255)),
               (str(rc["resolvidos"]), "resolvidos", (52, 211, 153)),
               (str(rc["orfaos"]), "órfãos", (251, 191, 36))]
    x = 64
    for valor, rotulo, cor in numeros:
        dr.rounded_rectangle([x, 492, x + 140, 578], 16, fill=(6, 22, 38),
                             outline=(34, 211, 238), width=1)
        dr.text((x + 16, 502), valor, font=fonte(40, True), fill=cor)
        dr.text((x + 16, 550), rotulo, font=fonte(14), fill=(143, 199, 232))
        x += 152
    # comentários laterais
    dr.rounded_rectangle([704, 112, 1064, 606], 24, fill=(255, 255, 255, 14),
                         outline=(125, 211, 252, 90), width=1)
    dr.text((730, 132), "Comentários da turma", font=fonte(20, True),
            fill=(230, 247, 255))
    y = 172
    for c in d["comentarios"][:5]:
        cor = (52, 211, 153) if c["resolvido"] else (
            (251, 191, 36) if c["orfao"] else (34, 211, 238))
        dr.rounded_rectangle([730, y, 1038, y + 76], 12, fill=(6, 22, 38))
        dr.rectangle([730, y, 736, y + 76], fill=cor)
        dr.text((750, y + 8), f"“{c['trecho'][:30]}”", font=fonte(14, True),
                fill=(125, 211, 252))
        dr.text((750, y + 32), c["texto"][:38], font=fonte(14),
                fill=(214, 240, 255))
        estado = "resolvido" if c["resolvido"] else "aberto"
        if c["orfao"]:
            estado += " · órfão"
        dr.text((750, y + 54), f"{c['autor']} · {estado}", font=fonte(12),
                fill=(143, 199, 232))
        y += 88
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena(3).save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(i) for i in range(12)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=220, loop=0)
    print("print.png e demo.gif gerados (1100x640, 12 quadros)")


if __name__ == "__main__":
    main()

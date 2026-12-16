"""ARA 249 — Documentos Compartilhados.

Edição conjunta com comentários e versões, 100% local: recebe um JSON
com o histórico de versões, os comentários (abertos/resolvidos) e as
permissões de cada pessoa, e devolve o retrato da colaboração —
diferenças palavra a palavra entre versões, comentários órfãos cujo
trecho sumiu do texto atual, quem pode editar/comentar e um índice
de colaboração. Nenhuma rede, nenhuma dependência externa.
"""
import difflib
import html
import re
from collections import Counter

VERSAO = "1.0.0"
AGENTE = "ara249"
PORTA = 2490
DATA_REFERENCIA = "2026-12-16"

_PAPEIS = {"leitor": 1, "comentador": 2, "editor": 3, "dono": 4}
_RE_SEGREDO = re.compile(
    r"(?i)\b(token|senha|password|segredo|api[_-]?key|chave)\s*[:=]\s*\S+")
_RE_BEARER = re.compile(r"(?i)\bBearer\s+\S+")
_RE_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")
_RE_LONGO = re.compile(r"\b\d{9,}\b")


def mascarar(texto):
    """Mascara segredos, e-mails e números longos antes de qualquer saída."""
    t = str(texto)
    t = _RE_SEGREDO.sub(lambda m: m.group(1) + "=••••", t)
    t = _RE_BEARER.sub("Bearer ••••", t)
    t = _RE_EMAIL.sub(lambda m: m.group(0)[0] + "•••@•••", t)
    t = _RE_LONGO.sub("••••", t)
    return t


def _palavras(texto):
    return re.findall(r"\S+", str(texto))


def _diff(antes, depois):
    """Palavras adicionadas/removidas e similaridade entre dois textos."""
    a, b = _palavras(antes), _palavras(depois)
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    adicionadas = removidas = 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op in ("insert", "replace"):
            adicionadas += j2 - j1
        if op in ("delete", "replace"):
            removidas += i2 - i1
    return adicionadas, removidas, round(sm.ratio(), 3)


def analisar(dados):
    """Analisa o documento compartilhado. ValueError em entrada inválida."""
    if not isinstance(dados, dict):
        raise ValueError("entrada deve ser um objeto JSON")
    doc = dados.get("documento") or {}
    titulo = mascarar(doc.get("titulo") or "Documento sem título")
    versoes_brutas = dados.get("versoes")
    if not isinstance(versoes_brutas, list) or not versoes_brutas:
        raise ValueError("informe ao menos uma versão em 'versoes'")
    versoes = []
    for i, v in enumerate(versoes_brutas):
        if not isinstance(v, dict) or not str(v.get("texto") or "").strip():
            raise ValueError(f"versão {i + 1} sem texto")
        versoes.append({
            "numero": int(v.get("numero") or i + 1),
            "autor": mascarar(v.get("autor") or "anônimo"),
            "data": str(v.get("data") or DATA_REFERENCIA),
            "texto": mascarar(v["texto"]),
        })
    versoes.sort(key=lambda v: v["numero"])
    if len({v["numero"] for v in versoes}) != len(versoes):
        raise ValueError("números de versão repetidos")

    historico = []
    anterior = None
    for v in versoes:
        palavras = len(_palavras(v["texto"]))
        if anterior is None:
            add, rem, sim = palavras, 0, 0.0
        else:
            add, rem, sim = _diff(anterior["texto"], v["texto"])
        historico.append({
            "numero": v["numero"], "autor": v["autor"], "data": v["data"],
            "palavras": palavras, "caracteres": len(v["texto"]),
            "adicionadas": add, "removidas": rem, "similaridade": sim,
            "texto": v["texto"],
        })
        anterior = v
    atual = historico[-1]

    comentarios = []
    for i, c in enumerate(dados.get("comentarios") or []):
        if not isinstance(c, dict) or not str(c.get("texto") or "").strip():
            raise ValueError(f"comentário {i + 1} sem texto")
        trecho = mascarar(c.get("trecho") or "")
        comentarios.append({
            "id": str(c.get("id") or f"c{i + 1}"),
            "autor": mascarar(c.get("autor") or "anônimo"),
            "trecho": trecho,
            "texto": mascarar(c["texto"]),
            "resolvido": bool(c.get("resolvido")),
            "versao": int(c.get("versao") or atual["numero"]),
            # Órfão: o trecho comentado não existe mais no texto atual.
            "orfao": bool(trecho) and trecho not in atual["texto"],
        })
    abertos = [c for c in comentarios if not c["resolvido"]]
    resolvidos = [c for c in comentarios if c["resolvido"]]
    orfaos = [c for c in comentarios if c["orfao"]]
    taxa = round(100 * len(resolvidos) / len(comentarios)) if comentarios else 100

    permissoes = []
    for p in dados.get("permissoes") or []:
        if not isinstance(p, dict):
            raise ValueError("permissão inválida")
        papel = str(p.get("papel") or "leitor").lower()
        if papel not in _PAPEIS:
            raise ValueError(f"papel desconhecido: {papel} "
                             f"(use {', '.join(_PAPEIS)})")
        permissoes.append({"pessoa": mascarar(p.get("pessoa") or "anônimo"),
                           "papel": papel})
    podem_editar = [p["pessoa"] for p in permissoes if _PAPEIS[p["papel"]] >= 3]
    podem_comentar = [p["pessoa"] for p in permissoes if _PAPEIS[p["papel"]] >= 2]
    so_leem = [p["pessoa"] for p in permissoes if p["papel"] == "leitor"]

    contribuicoes = Counter(v["autor"] for v in versoes)
    contribuicoes.update(c["autor"] for c in comentarios)
    autores = [{"pessoa": nome, "contribuicoes": n}
               for nome, n in contribuicoes.most_common()]

    indice = 100
    indice -= min(36, len(abertos) * 6)
    indice -= min(24, len(orfaos) * 8)
    if not podem_editar:
        indice -= 20
    if len(versoes) == 1:
        indice -= 10
    if permissoes and not podem_comentar:
        indice -= 10
    indice = max(0, min(100, indice))

    recomendacoes = []
    if abertos:
        recomendacoes.append(f"Responder {len(abertos)} comentário(s) aberto(s) "
                             "antes de fechar a próxima versão.")
    if orfaos:
        recomendacoes.append(f"{len(orfaos)} comentário(s) órfão(s): o trecho "
                             "sumiu do texto — reapontar ou resolver.")
    if not podem_editar:
        recomendacoes.append("Ninguém pode editar: promova alguém a editor.")
    if len(versoes) == 1:
        recomendacoes.append("Só há a versão inicial; edições futuras viram v2, v3…")
    if not recomendacoes:
        recomendacoes.append("Documento saudável: comentários em dia e "
                             "histórico de versões consistente.")

    return {
        "agente": AGENTE, "titulo": titulo, "data_referencia": DATA_REFERENCIA,
        "versao_atual": atual["numero"], "total_versoes": len(versoes),
        "palavras_atual": atual["palavras"], "historico": historico,
        "comentarios": comentarios,
        "resumo_comentarios": {
            "total": len(comentarios), "abertos": len(abertos),
            "resolvidos": len(resolvidos), "orfaos": len(orfaos),
            "taxa_resolucao_pct": taxa,
            "por_autor": dict(Counter(c["autor"] for c in comentarios)),
        },
        "permissoes": permissoes, "podem_editar": podem_editar,
        "podem_comentar": podem_comentar, "so_leem": so_leem,
        "autores": autores, "indice_colaboracao": indice,
        "recomendacoes": recomendacoes,
    }


def demo_dados():
    """Documento fictício fixo da demo (offline, determinístico)."""
    return {
        "documento": {"titulo": "Proposta do mutirão do bairro"},
        "versoes": [
            {"numero": 1, "autor": "lia", "data": "2026-12-10",
             "texto": "Vamos limpar a praça no sábado de manhã. "
                      "Cada família traz uma vassoura e sacos de lixo."},
            {"numero": 2, "autor": "rafa", "data": "2026-12-11",
             "texto": "Vamos limpar a praça no sábado de manhã e pintar os bancos. "
                      "Cada família traz uma vassoura, luvas e sacos de lixo. "
                      "A associação empresta a escada e as tintas."},
            {"numero": 3, "autor": "lia", "data": "2026-12-13",
             "texto": "Vamos limpar a praça no sábado de manhã, pintar os bancos "
                      "e plantar mudas no canteiro central. Cada família traz uma "
                      "vassoura, luvas e sacos de lixo. A associação empresta a "
                      "escada, as tintas e a mangueira. No fim, lanche coletivo "
                      "na sombra da figueira."},
            {"numero": 4, "autor": "bento", "data": "2026-12-15",
             "texto": "Vamos limpar a praça no sábado de manhã, pintar os bancos "
                      "e plantar mudas no canteiro central. Cada família traz uma "
                      "vassoura, luvas e sacos de lixo. A associação empresta a "
                      "escada, as tintas e a mangueira. No fim, lanche coletivo "
                      "na sombra da figueira. Quem puder, chega às 8h para o café."},
        ],
        "comentarios": [
            {"id": "c1", "autor": "rafa", "trecho": "pintar os bancos",
             "texto": "A tinta verde combina com os bancos antigos?",
             "resolvido": True, "versao": 2},
            {"id": "c2", "autor": "lia", "trecho": "lanche coletivo",
             "texto": "Quem organiza a lista do lanche?",
             "resolvido": False, "versao": 3},
            {"id": "c3", "autor": "bento", "trecho": "sacos de lixo",
             "texto": "A prefeitura doa os sacos; não precisa comprar.",
             "resolvido": False, "versao": 4},
            {"id": "c4", "autor": "rafa", "trecho": "quadra de areia",
             "texto": "E a quadra, entra no mutirão?",
             "resolvido": False, "versao": 2},
            {"id": "c5", "autor": "lia", "trecho": "figueira",
             "texto": "Confirmado com a associação (token=exemplo-secreto-123).",
             "resolvido": True, "versao": 3},
            {"id": "c6", "autor": "bento", "trecho": "chega às 8h",
             "texto": "8h é cedo para quem trabalha sexta à noite?",
             "resolvido": False, "versao": 4},
        ],
        "permissoes": [
            {"pessoa": "lia", "papel": "dono"},
            {"pessoa": "rafa", "papel": "editor"},
            {"pessoa": "bento", "papel": "editor"},
            {"pessoa": "gabi", "papel": "comentador"},
            {"pessoa": "seu antonio", "papel": "leitor"},
        ],
    }


def demo():
    return analisar(demo_dados())


def formatar(r):
    linhas = [
        f"ARA 249 · Documentos Compartilhados — {r['titulo']}",
        f"versão atual v{r['versao_atual']} de {r['total_versoes']} · "
        f"{r['palavras_atual']} palavras · índice de colaboração "
        f"{r['indice_colaboracao']}/100",
        "",
        "Histórico de versões:",
    ]
    for h in r["historico"]:
        linhas.append(
            f"  v{h['numero']} · {h['autor']} · {h['data']} · "
            f"{h['palavras']} palavras (+{h['adicionadas']} −{h['removidas']})")
    rc = r["resumo_comentarios"]
    linhas += [
        "",
        f"Comentários: {rc['total']} ({rc['abertos']} abertos, "
        f"{rc['resolvidos']} resolvidos, {rc['orfaos']} órfãos, "
        f"resolução {rc['taxa_resolucao_pct']}%)",
    ]
    for c in r["comentarios"]:
        estado = "resolvido" if c["resolvido"] else "aberto"
        if c["orfao"]:
            estado += ", órfão"
        linhas.append(f"  [{estado}] {c['autor']} sobre “{c['trecho']}”: {c['texto']}")
    linhas += [
        "",
        f"Podem editar: {', '.join(r['podem_editar']) or 'ninguém'} · "
        f"podem comentar: {', '.join(r['podem_comentar']) or 'ninguém'} · "
        f"só leem: {', '.join(r['so_leem']) or 'ninguém'}",
        "Recomendações:",
    ]
    linhas += [f"  - {rec}" for rec in r["recomendacoes"]]
    return "\n".join(linhas)


def grafico_svg(resultado=None):
    """Gráfico determinístico: palavras por versão + comentários por estado."""
    r = resultado or demo()
    historico = r["historico"]
    rc = r["resumo_comentarios"]
    largura, altura = 880, 420
    maximo = max([h["palavras"] for h in historico] + [1])
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="#04101f"/>',
        '<text x="40" y="52" font-family="sans-serif" font-size="26" '
        'font-weight="bold" fill="#e6f7ff">ARA 249 · Documentos Compartilhados</text>',
        f'<text x="40" y="82" font-family="sans-serif" font-size="16" '
        f'fill="#7dd3fc">{html.escape(r["titulo"])} — palavras por versão</text>',
    ]
    x = 60
    passo = 560 // max(1, len(historico))
    for h in historico:
        alt = int(220 * h["palavras"] / maximo)
        partes.append(
            f'<rect x="{x}" y="{340 - alt}" width="{passo - 24}" height="{alt}" '
            f'rx="10" fill="#22d3ee"/>')
        partes.append(
            f'<text x="{x + (passo - 24) // 2}" y="{330 - alt}" '
            f'font-family="sans-serif" font-size="17" font-weight="bold" '
            f'text-anchor="middle" fill="#e6f7ff">{h["palavras"]}</text>')
        partes.append(
            f'<text x="{x + (passo - 24) // 2}" y="366" font-family="sans-serif" '
            f'font-size="15" text-anchor="middle" fill="#a5f3fc">'
            f'v{h["numero"]} · {html.escape(h["autor"])}</text>')
        x += passo
    partes += [
        '<text x="660" y="130" font-family="sans-serif" font-size="16" '
        'fill="#7dd3fc">comentários</text>',
        f'<text x="660" y="190" font-family="sans-serif" font-size="54" '
        f'font-weight="bold" fill="#e6f7ff">{rc["abertos"]}</text>',
        '<text x="660" y="216" font-family="sans-serif" font-size="15" '
        'fill="#a5f3fc">abertos</text>',
        f'<text x="660" y="286" font-family="sans-serif" font-size="54" '
        f'font-weight="bold" fill="#34d399">{rc["resolvidos"]}</text>',
        '<text x="660" y="312" font-family="sans-serif" font-size="15" '
        'fill="#a5f3fc">resolvidos</text>',
        f'<text x="660" y="372" font-family="sans-serif" font-size="15" '
        f'fill="#fbbf24">índice {r["indice_colaboracao"]}/100</text>',
        "</svg>",
    ]
    return "\n".join(partes) + "\n"

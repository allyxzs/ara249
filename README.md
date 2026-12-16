# ARA 249 — Documentos Compartilhados

![Demonstração do ARA 249](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo: documento azul-noite com balão de comentário ciano">

**Edição conjunta sem nuvem: versões, comentários e permissões do
documento da turma, analisados na sua máquina.**

O ARA 249 recebe um JSON com o histórico de versões, os comentários e
as permissões de cada pessoa e devolve o retrato da colaboração:
diff palavra a palavra entre versões, comentários abertos, resolvidos
e **órfãos** (cujo trecho sumiu do texto atual), quem pode editar,
comentar ou só ler, e um índice de colaboração de 0 a 100 com
recomendações. É Python só com biblioteca padrão, sem dependências.

> **Ressalva honesta:** o ARA 249 analisa o retrato do documento; ele
> não é um editor em tempo real nem sincroniza nada com serviços
> externos. A edição continua onde a turma já escreve — aqui você
> confere o estado da colaboração, localmente.

## O que ele faz

- **Histórico de versões** — palavras por versão e diff
  (+adicionadas/−removidas, similaridade) entre uma versão e a
  anterior.
- **Comentários** — abertos, resolvidos, taxa de resolução e órfãos
  detectados quando o trecho comentado não existe mais no texto.
- **Permissões** — papéis `leitor`, `comentador`, `editor` e `dono`,
  com as listas de quem edita, quem comenta e quem só lê.
- **Índice de colaboração** — penaliza comentários abertos e órfãos,
  documento sem editor e histórico de uma versão só.
- **Segredos mascarados** — `token=••••`, `Bearer ••••`, e-mails e
  números longos nunca aparecem por inteiro em saída, UI ou log.

## Formato de entrada (JSON)

```json
{
  "documento": {"titulo": "Proposta do mutirão do bairro"},
  "versoes": [
    {"numero": 1, "autor": "lia", "data": "2026-12-10", "texto": "…"}
  ],
  "comentarios": [
    {"id": "c1", "autor": "rafa", "trecho": "pintar os bancos",
     "texto": "A tinta verde combina?", "resolvido": true, "versao": 2}
  ],
  "permissoes": [{"pessoa": "lia", "papel": "dono"}]
}
```

Veja o arquivo completo em `exemplo/documento-exemplo.json`.

## Demonstração (valores conferidos)

```console
$ ./bin/ara249 demo
ARA 249 · Documentos Compartilhados — Proposta do mutirão do bairro
versão atual v4 de 4 · 53 palavras · índice de colaboração 68/100

Histórico de versões:
  v1 · lia · 2026-12-10 · 17 palavras (+17 −0)
  v2 · rafa · 2026-12-11 · 30 palavras (+15 −2)
  v3 · lia · 2026-12-13 · 45 palavras (+21 −6)
  v4 · bento · 2026-12-15 · 53 palavras (+8 −0)

Comentários: 6 (4 abertos, 2 resolvidos, 1 órfãos, resolução 33%)
  [resolvido] rafa sobre “pintar os bancos”: A tinta verde combina com os bancos antigos?
  [aberto] lia sobre “lanche coletivo”: Quem organiza a lista do lanche?
  [aberto] bento sobre “sacos de lixo”: A prefeitura doa os sacos; não precisa comprar.
  [aberto, órfão] rafa sobre “quadra de areia”: E a quadra, entra no mutirão?
  [resolvido] lia sobre “figueira”: Confirmado com a associação (token=••••
  [aberto] bento sobre “chega às 8h”: 8h é cedo para quem trabalha sexta à noite?

Podem editar: lia, rafa, bento · podem comentar: lia, rafa, bento, gabi · só leem: seu antonio
Recomendações:
  - Responder 4 comentário(s) aberto(s) antes de fechar a próxima versão.
  - 1 comentário(s) órfão(s): o trecho sumiu do texto — reapontar ou resolver.
```

A demo embutida (simulação local, data de referência 2026-12-16) é a
"Proposta do mutirão do bairro": **4 versões** até 53 palavras, **6
comentários** (4 abertos, 2 resolvidos, 1 órfão, resolução de 33%) e
**índice de colaboração 68/100**.

![Interface: azul-noite e ciano, documento herói com comentários laterais](assets/print.png)

![Gráfico de palavras por versão e comentários](assets/grafico.svg)

## Como rodar

Pré-requisito: Python 3.10+. Sem dependências externas.

```bash
./bin/ara249 demo                                    # ensaio offline
./bin/ara249 analisar exemplo/documento-exemplo.json
./bin/ara249 grafico                                 # regenera assets/grafico.svg
./bin/ara249 serve                                   # http://127.0.0.1:2490
./bin/ara249 --version
```

## Interface web

Azul-noite e ciano, vidro fosco: o documento é o herói à esquerda
(trechos comentados destacados), os comentários moram na coluna
lateral com cor por estado (ciano aberto, verde resolvido, âmbar
órfão) e as **pílulas de versão** no topo trocam o texto exibido.
Números grandes mostram índice, abertos, resolvidos e órfãos.

## API JSON (local)

| Rota | O que devolve |
| --- | --- |
| `GET /api/health` | `{"ok": true, "agente": "ara249", "porta": 2490}` |
| `GET /api/demo` | análise completa do documento fictício |
| `POST /api/analisar` | análise do JSON enviado no corpo |

## Testes

```bash
make check   # unittest + gráfico byte a byte + demo + exemplo
```

## Privacidade

Servidor só em `127.0.0.1:2490`, sem rede externa, sem CDN, sem
telemetria. Nenhum texto sai da sua máquina; segredos na entrada são
mascarados antes de qualquer saída.

## Licença

MIT © 2026 allyxzs — veja `LICENSE`.

"""Página web do ARA 249: azul-noite e ciano, documento herói com
comentários laterais e pílulas de versão (clique troca o texto)."""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 249 · Documentos Compartilhados</title>
<style>
:root{--fundo:#04101f;--vidro:rgba(125,211,252,.08);--borda:rgba(125,211,252,.25);
--ciano:#22d3ee;--texto:#e6f7ff;--suave:#8fc7e8}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;color:var(--texto);
background:radial-gradient(900px 500px at 15% -10%,#0b3556,transparent),
radial-gradient(700px 420px at 95% 0,#083344,transparent),var(--fundo);min-height:100vh}
header{display:flex;align-items:center;gap:16px;padding:26px 36px 6px;flex-wrap:wrap}
.logo{width:54px;height:54px;border-radius:16px;background:linear-gradient(135deg,#22d3ee,#0369a1);
display:grid;place-items:center;font-weight:900;font-size:22px;color:#04101f}
h1{margin:0;font-size:30px}h1 span{color:var(--ciano)}
.sub{color:var(--suave);margin-top:2px}
nav{margin-left:auto;display:flex;gap:8px;flex-wrap:wrap}
.pilula{border:1px solid var(--borda);background:var(--vidro);color:var(--texto);
border-radius:999px;padding:8px 16px;cursor:pointer;font-size:14px}
.pilula.ativa{background:var(--ciano);color:#04101f;font-weight:700;border-color:var(--ciano)}
main{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(280px,1fr);gap:22px;
padding:22px 36px 40px;max-width:1280px;margin:auto}
@media(max-width:860px){main{grid-template-columns:1fr}}
.cartao{background:var(--vidro);border:1px solid var(--borda);border-radius:24px;
padding:26px;backdrop-filter:blur(10px)}
.doc h2{margin:0 0 4px;font-size:26px}.meta{color:var(--suave);font-size:14px;margin-bottom:18px}
.texto{font-size:19px;line-height:1.75;background:rgba(4,16,31,.55);border-radius:16px;padding:22px}
.texto mark{background:rgba(34,211,238,.35);color:inherit;border-radius:4px;padding:0 3px}
.numeros{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:18px}
.num{background:rgba(4,16,31,.5);border:1px solid var(--borda);border-radius:18px;padding:14px}
.num b{font-size:38px;display:block}.num span{color:var(--suave);font-size:13px}
.num .ciano{color:var(--ciano)}
.comentario{border-left:3px solid var(--ciano);background:rgba(4,16,31,.5);
border-radius:0 14px 14px 0;padding:12px 14px;margin-bottom:12px}
.comentario.resolvido{border-color:#34d399;opacity:.75}
.comentario.orfao{border-color:#fbbf24}
.comentario .trecho{color:var(--ciano);font-size:13px}
.comentario p{margin:5px 0}.estado{font-size:12px;color:var(--suave)}
h3{margin:0 0 16px;font-size:18px}
footer{padding:0 36px 30px;color:var(--suave);font-size:13px;max-width:1280px;margin:auto}
</style></head><body>
<header><div class="logo">249</div>
<div><h1>Documentos <span>Compartilhados</span></h1>
<div class="sub">edição conjunta com comentários e versões · 127.0.0.1:2490 · tudo local</div></div>
<nav id="versoes" aria-label="Versões"></nav></header>
<main>
<section class="cartao doc"><h2 id="titulo">Carregando…</h2>
<div class="meta" id="meta"></div><div class="texto" id="texto"></div>
<div class="numeros" id="numeros"></div></section>
<aside class="cartao"><h3>Comentários da turma</h3><div id="comentarios"></div>
<h3 style="margin-top:22px">Quem pode o quê</h3><div id="permissoes" class="estado"></div></aside>
</main>
<footer>ARA 249 roda só na sua máquina: nenhum texto sai daqui. Segredos que
aparecerem na entrada são mascarados antes de qualquer exibição.</footer>
<script>
let dados=null;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function mostrarVersao(n){
  const h=dados.historico.find(v=>v.numero===n);
  document.querySelectorAll('.pilula').forEach(p=>p.classList.toggle('ativa',+p.dataset.v===n));
  let texto=esc(h.texto);
  dados.comentarios.forEach(c=>{ if(c.trecho&&h.texto.includes(c.trecho))
    texto=texto.replace(esc(c.trecho),'<mark>'+esc(c.trecho)+'</mark>'); });
  document.getElementById('texto').innerHTML=texto;
  document.getElementById('meta').textContent=
    'v'+h.numero+' · '+h.autor+' · '+h.data+' · '+h.palavras+' palavras (+'+h.adicionadas+' −'+h.removidas+')';
}
fetch('/api/demo').then(r=>r.json()).then(d=>{ dados=d;
  document.getElementById('titulo').textContent=d.titulo;
  document.getElementById('versoes').innerHTML=d.historico.map(h=>
    '<button class="pilula" data-v="'+h.numero+'" onclick="mostrarVersao('+h.numero+')">v'+h.numero+'</button>').join('');
  const rc=d.resumo_comentarios;
  document.getElementById('numeros').innerHTML=
    '<div class="num"><b class="ciano">'+d.indice_colaboracao+'</b><span>índice de colaboração /100</span></div>'+
    '<div class="num"><b>'+rc.abertos+'</b><span>comentários abertos</span></div>'+
    '<div class="num"><b>'+rc.resolvidos+'</b><span>resolvidos ('+rc.taxa_resolucao_pct+'%)</span></div>'+
    '<div class="num"><b>'+rc.orfaos+'</b><span>órfãos (trecho sumiu)</span></div>';
  document.getElementById('comentarios').innerHTML=d.comentarios.map(c=>
    '<div class="comentario'+(c.resolvido?' resolvido':'')+(c.orfao?' orfao':'')+'">'+
    '<div class="trecho">“'+esc(c.trecho)+'”</div><p>'+esc(c.texto)+'</p>'+
    '<div class="estado">'+esc(c.autor)+' · '+(c.resolvido?'resolvido':'aberto')+(c.orfao?' · órfão':'')+' · desde a v'+c.versao+'</div></div>').join('');
  document.getElementById('permissoes').innerHTML=
    'Editam: '+d.podem_editar.map(esc).join(', ')+'<br>Comentam: '+d.podem_comentar.map(esc).join(', ')+
    '<br>Só leem: '+(d.so_leem.map(esc).join(', ')||'ninguém');
  mostrarVersao(d.versao_atual);
});
</script></body></html>
"""

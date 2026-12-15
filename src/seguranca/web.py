"""Página da guarita do ARA 583 — monitor desenhado + livro de ocorrências."""

PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 583 · Segurança Patrimonial — a guarita</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family: Georgia, 'Times New Roman', serif; color:#2e2a20;
    background:
      repeating-linear-gradient(0deg, #7a4a38 0 26px, #6e4232 26px 28px),
      repeating-linear-gradient(90deg, #7a4a38 0 74px, #65402f 74px 76px);
    background-color:#734634; padding:18px 14px 40px; }
  .janela { max-width:1180px; margin:0 auto; background:#efe6cf; border:10px solid #4a3826;
    outline:3px solid #2c2013; box-shadow:0 18px 40px rgba(0,0,0,.55); }
  .verga { background:#4a3826; color:#f2e7c9; padding:10px 18px; display:flex;
    justify-content:space-between; align-items:baseline; flex-wrap:wrap; gap:8px; }
  .verga h1 { margin:0; font-size:24px; letter-spacing:.04em; font-variant:small-caps; }
  .verga .relogio { font-family:'Courier New',monospace; background:#1c1710; color:#ffb84d;
    padding:4px 12px; border:2px inset #6b5636; font-size:18px; }
  .aviso { background:#f7e8b0; border-bottom:2px dashed #a68b3f; padding:8px 18px;
    font-size:14px; font-style:italic; }
  .sala { display:grid; grid-template-columns: 1.25fr 1fr; gap:0; }
  @media (max-width:860px){ .sala{grid-template-columns:1fr;} }
  .parede { background:#3d3a33; padding:16px; }
  .parede h2, .livro h2, .balcao h2 { font-variant:small-caps; letter-spacing:.06em; margin:2px 0 10px; }
  .parede h2 { color:#cfc7ae; font-size:16px; }
  .monitores { display:grid; grid-template-columns:1fr 1fr; gap:10px; }
  .monitor { background:#111; border:6px solid #22201c; border-radius:8px; padding:0;
    cursor:pointer; position:relative; overflow:hidden; text-align:left; width:100%; }
  .monitor svg { display:block; width:100%; height:auto; }
  .monitor .rotulo { position:absolute; left:8px; bottom:6px; color:#d8ffd8;
    font-family:'Courier New',monospace; font-size:12px; text-shadow:0 1px 2px #000; }
  .monitor .rec { position:absolute; right:8px; top:6px; color:#ff5a4d;
    font-family:'Courier New',monospace; font-size:12px; }
  .monitor.ativo { outline:3px solid #ffb84d; }
  .legenda { color:#a99f83; font-size:13px; font-style:italic; margin-top:10px; }
  .lampada { display:flex; align-items:center; gap:12px; margin-top:14px; color:#e8dfc4; }
  .bulbo { width:34px; height:34px; border-radius:50%; border:3px solid #22201c;
    background:#7d7460; flex:none; }
  .lampada small { display:block; color:#a99f83; }
  .livro { background:
      linear-gradient(90deg, #d8c9a3 0 34px, transparent 34px),
      repeating-linear-gradient(0deg, #fdf6df 0 27px, #c9d4e0 27px 28px);
    background-color:#fdf6df; padding:16px 18px 16px 46px; position:relative; }
  .livro::before { content:""; position:absolute; left:12px; top:0; bottom:0; width:10px;
    background:radial-gradient(circle at 5px 14px, #555 4px, transparent 5px);
    background-size:10px 28px; background-repeat:repeat-y; }
  .livro h2 { font-size:19px; border-bottom:2px solid #8a7a4a; padding-bottom:4px; }
  .oc { line-height:28px; font-size:15px; }
  .oc b { font-family:'Courier New',monospace; font-size:13px; }
  .carimbo { display:inline-block; border:2px solid #b3402e; color:#b3402e; padding:0 6px;
    transform:rotate(-3deg); font-family:'Courier New',monospace; font-size:12px;
    text-transform:uppercase; margin-left:6px; }
  .carimbo.ok { border-color:#3f7a4e; color:#3f7a4e; }
  .carimbo.meio { border-color:#a68b3f; color:#8a6d1f; }
  .balcao { border-top:8px solid #5d4630; background:linear-gradient(#8a6a48,#75573a);
    padding:16px 18px 20px; color:#2e2114; }
  .balcao h2 { color:#f2e7c9; font-size:17px; text-shadow:0 1px 2px #0008; }
  .folhas { display:grid; grid-template-columns:1fr 1fr; gap:16px; }
  @media (max-width:860px){ .folhas{grid-template-columns:1fr;} }
  .prancheta { background:#fdf6df; border:1px solid #b8a67c; box-shadow:0 6px 14px rgba(0,0,0,.35);
    padding:26px 16px 14px; position:relative; }
  .prancheta::before { content:""; position:absolute; top:-9px; left:50%; transform:translateX(-50%);
    width:90px; height:20px; background:#9aa0a6; border:2px solid #6d7278; border-radius:4px; }
  table { width:100%; border-collapse:collapse; font-size:14px; }
  th { text-align:left; border-bottom:2px solid #8a7a4a; font-variant:small-caps; padding:3px 4px; }
  td { border-bottom:1px dotted #b8a67c; padding:4px; }
  .tarde { color:#b3402e; font-weight:bold; }
  .emdia { color:#3f7a4e; font-weight:bold; }
  form { display:flex; flex-wrap:wrap; gap:8px; margin-top:14px; align-items:end; }
  label { font-size:13px; font-variant:small-caps; display:flex; flex-direction:column; gap:3px; }
  input, select { font:inherit; font-size:14px; padding:6px 8px; background:#fffdf4;
    border:1px solid #8a7a4a; }
  button.acao { font:inherit; font-variant:small-caps; letter-spacing:.05em; cursor:pointer;
    background:#4a3826; color:#f2e7c9; border:2px outset #8a6a48; padding:7px 16px; }
  button.acao:active { border-style:inset; }
  #msg { font-style:italic; min-height:1.2em; }
  footer { max-width:1180px; margin:12px auto 0; color:#e8dcc0; font-size:13px; text-align:center; }
</style>
</head>
<body>
<div class="janela">
  <div class="verga">
    <h1>Guarita · ARA 583 Segurança Patrimonial</h1>
    <span class="relogio" id="relogio">--:--</span>
  </div>
  <div class="aviso"><b>Atenção:</b> isto é um <b>registro organizacional</b> de rondas,
    acessos e ocorrências — <b>não é um sistema de vigilância</b>. As “câmeras” abaixo são
    desenhos; nenhum vídeo real é capturado ou monitorado.</div>
  <div class="sala">
    <section class="parede">
      <h2>Monitor da guarita (desenhado, sem vídeo)</h2>
      <div class="monitores" id="monitores"></div>
      <p class="legenda">Clique num monitor para destacá-lo. Cena ilustrada do posto —
        o registro de verdade é o livro ao lado.</p>
      <div class="lampada"><div class="bulbo" id="bulbo"></div>
        <div><b id="statusTitulo">Status do plantão</b>
        <small id="statusDetalhe">carregando o livro…</small></div></div>
    </section>
    <section class="livro">
      <h2>Livro de ocorrências</h2>
      <div id="ocorrencias"></div>
      <form id="formOc">
        <label>Nova ocorrência<input name="titulo" required placeholder="ex.: luz do hall apagada"></label>
        <label>Local<input name="local" placeholder="ex.: bloco A"></label>
        <label>Severidade<select name="severidade">
          <option value="baixa">baixa</option><option value="media">média</option>
          <option value="alta">alta</option><option value="critica">crítica</option></select></label>
        <button class="acao" type="submit">Lançar no livro</button>
      </form>
      <p id="msg"></p>
    </section>
  </div>
  <section class="balcao">
    <h2>Balcão do plantão — <span id="posto"></span></h2>
    <div class="folhas">
      <div class="prancheta"><h3 style="margin-top:0">Prancheta de rondas</h3>
        <table><thead><tr><th>Ponto</th><th>Última</th><th>Próxima</th><th>Situação</th></tr></thead>
        <tbody id="rondas"></tbody></table>
        <form id="formRonda">
          <label>Registrar passagem<select name="ponto" id="selPonto"></select></label>
          <button class="acao" type="submit">Carimbar agora (22h da demo)</button>
        </form>
      </div>
      <div class="prancheta"><h3 style="margin-top:0">Caderno de acessos — quem está dentro</h3>
        <table><thead><tr><th>Nome</th><th>Tipo</th><th>Entrada</th><th>Tempo</th></tr></thead>
        <tbody id="acessos"></tbody></table>
        <p id="acessoResumo" style="font-size:14px"></p>
        <form id="formAcesso">
          <label>Nome<input name="nome" required placeholder="visitante fictício"></label>
          <label>Tipo<select name="tipo"><option value="visitante">visitante</option>
            <option value="morador">morador</option><option value="prestador">prestador</option>
            <option value="entrega">entrega</option></select></label>
          <button class="acao" type="submit">Registrar entrada</button>
        </form>
      </div>
    </div>
  </section>
</div>
<footer>ARA 583 · 100% local em 127.0.0.1:5830 · dados da demo são fictícios ·
  registro organizacional, não é sistema de vigilância</footer>
<script>
const CAMERAS = [
  {id:"CAM 01 · PORTÃO", ceu:"#22384a", chao:"#3a3f35", desenho:
    '<rect x="30" y="55" width="8" height="70" fill="#15181c"/><rect x="162" y="55" width="8" height="70" fill="#15181c"/>' +
    [0,1,2,3,4,5].map(i=>'<rect x="'+(46+i*18)+'" y="62" width="4" height="58" fill="#9fb4c0"/>').join("") +
    '<rect x="42" y="70" width="116" height="5" fill="#9fb4c0"/><circle cx="176" cy="34" r="11" fill="#e8e2c8"/>'},
  {id:"CAM 02 · GARAGEM", ceu:"#2c2c30", chao:"#45454a", desenho:
    '<rect x="18" y="30" width="164" height="10" fill="#1b1b1f"/>' +
    [0,1,2].map(i=>'<rect x="'+(30+i*58)+'" y="88" width="44" height="22" rx="6" fill="'+["#7a4a38","#4a6172","#6b6f4a"][i]+'"/><rect x="'+(38+i*58)+'" y="78" width="28" height="14" rx="5" fill="#22262b"/>').join("") +
    '<rect x="86" y="44" width="28" height="6" fill="#f2e7c9"/>'},
  {id:"CAM 03 · CORREDOR", ceu:"#4a4234", chao:"#5d5340", desenho:
    '<polygon points="60,40 140,40 168,125 32,125" fill="#6e6350"/>' +
    '<rect x="88" y="52" width="24" height="42" fill="#3a2f22"/>' +
    '<rect x="40" y="48" width="14" height="30" fill="#8a7a5a"/><rect x="146" y="48" width="14" height="30" fill="#8a7a5a"/>'},
  {id:"CAM 04 · PÁTIO", ceu:"#1f3448", chao:"#33513a", desenho:
    '<circle cx="34" cy="30" r="9" fill="#e8e2c8"/><rect x="128" y="66" width="7" height="44" fill="#3a2c1e"/>' +
    '<circle cx="131" cy="52" r="26" fill="#2c4a33"/><rect x="52" y="96" width="56" height="6" fill="#8a6a48"/>' +
    '<rect x="56" y="102" width="6" height="14" fill="#5d4630"/><rect x="98" y="102" width="6" height="14" fill="#5d4630"/>'},
];
let plantao = null;
function desenharMonitores(){
  document.getElementById("monitores").innerHTML = CAMERAS.map((c,i)=>
    '<button class="monitor'+(i===0?' ativo':'')+'" data-i="'+i+'" aria-label="'+c.id+'">' +
    '<svg viewBox="0 0 200 140"><rect width="200" height="140" fill="'+c.ceu+'"/>' +
    '<rect y="105" width="200" height="35" fill="'+c.chao+'"/>' + c.desenho +
    '<defs><pattern id="scan'+i+'" width="4" height="4" patternUnits="userSpaceOnUse">' +
    '<rect width="4" height="1" fill="#000" opacity=".28"/></pattern></defs>' +
    '<rect width="200" height="140" fill="url(#scan'+i+')"/></svg>' +
    '<span class="rotulo">'+c.id+'</span><span class="rec">● REC</span></button>').join("");
  document.querySelectorAll(".monitor").forEach(m=>m.onclick=()=>{
    document.querySelectorAll(".monitor").forEach(x=>x.classList.remove("ativo"));
    m.classList.add("ativo"); });
}
const hora = iso => iso ? iso.slice(11,16) : "—";
function render(r){
  document.getElementById("relogio").textContent = hora(r.agora) + " · plantão";
  document.getElementById("posto").textContent = r.posto + " · " + r.vigilante;
  const cores = {tranquilo:"#57b06a", "atenção":"#e0b84d", alerta:"#e08a3c", "crítico":"#d84f3c"};
  document.getElementById("bulbo").style.background = cores[r.status_geral.nivel] || "#888";
  document.getElementById("statusTitulo").textContent =
    "Status do plantão: " + r.status_geral.nivel + " (" + r.status_geral.nota + "/100)";
  document.getElementById("statusDetalhe").textContent = r.status_geral.fatores.join(" · ");
  document.getElementById("ocorrencias").innerHTML = r.ocorrencias.todas.map(o=>{
    const selo = o.status==="resolvida" ? '<span class="carimbo ok">resolvida</span>'
      : o.vencida ? '<span class="carimbo">vencida</span>'
      : '<span class="carimbo meio">'+o.status.replace("_"," ")+'</span>';
    return '<div class="oc"><b>'+o.id+'</b> · '+hora(o.aberta_em)+' — '+o.titulo+
      ' <i>(' + o.local + ', severidade ' + o.severidade + ')</i>' + selo + '</div>';
  }).join("") || '<div class="oc">Nenhuma ocorrência lançada. Noite tranquila.</div>';
  document.getElementById("rondas").innerHTML = r.rondas.pontos.map(p=>
    '<tr><td>'+p.nome+'</td><td>'+hora(p.ultima_visita)+'</td><td>'+hora(p.proxima_prevista)+'</td>' +
    '<td class="'+(p.status==="em_dia"?"emdia":"tarde")+'">' +
    (p.status==="em_dia" ? "em dia" : p.status==="atrasado" ? "atrasado "+p.atraso_min+" min" : "sem registro") +
    ' · '+p.visitas+'/'+p.meta_ate_agora+'</td></tr>').join("");
  document.getElementById("selPonto").innerHTML = r.rondas.pontos.map(p=>
    '<option value="'+p.id+'">'+p.nome+'</option>').join("");
  document.getElementById("acessos").innerHTML = r.acessos.dentro_agora.map(a=>
    '<tr><td>'+a.nome+'</td><td>'+a.tipo+'</td><td>'+hora(a.entrada)+'</td><td>'+
    a.permanencia_min+' min</td></tr>').join("") ||
    '<tr><td colspan="4">Ninguém dentro no momento.</td></tr>';
  document.getElementById("acessoResumo").textContent =
    r.acessos.total_entradas + " entradas · " + r.acessos.saidas_registradas +
    " saídas · permanência média " + (r.acessos.permanencia_media_min ?? "—") + " min" +
    (r.acessos.alertas.length ? " · ⚠ " + r.acessos.alertas.map(a=>a.nome).join(", ") +
      " sem saída há muito tempo" : "");
}
async function recalcular(){
  const resp = await fetch("/api/plantao", {method:"POST",
    headers:{"Content-Type":"application/json"}, body: JSON.stringify(plantao)});
  const r = await resp.json();
  if (!resp.ok) { document.getElementById("msg").textContent = "Erro: " + (r.erro||resp.status); return; }
  render(r);
}
async function iniciar(){
  desenharMonitores();
  const r = await (await fetch("/api/demo")).json();
  plantao = r.plantao;
  render(r);
}
document.getElementById("formOc").onsubmit = async e=>{
  e.preventDefault();
  const f = new FormData(e.target);
  plantao.ocorrencias.push({id:"OC-"+(105+plantao.ocorrencias.length),
    titulo:f.get("titulo"), local:f.get("local")||"guarita",
    severidade:f.get("severidade"), status:"aberta", aberta_em:plantao.agora});
  e.target.reset();
  document.getElementById("msg").textContent = "Lançado no livro (só nesta sessão local).";
  await recalcular();
};
document.getElementById("formRonda").onsubmit = async e=>{
  e.preventDefault();
  plantao.registros_ronda.push({ponto_id:new FormData(e.target).get("ponto"),
    horario:plantao.agora, vigilante:plantao.vigilante});
  await recalcular();
};
document.getElementById("formAcesso").onsubmit = async e=>{
  e.preventDefault();
  const f = new FormData(e.target);
  plantao.acessos.push({nome:f.get("nome"), tipo:f.get("tipo"),
    entrada:plantao.agora, destino:""});
  e.target.reset();
  await recalcular();
};
iniciar();
</script>
</body>
</html>
"""

"""Núcleo do ARA 583 Segurança Patrimonial.

Registro organizacional de rondas, acessos e ocorrências de um posto.
NÃO é um sistema de vigilância: não captura vídeo, não monitora câmeras
reais e não substitui empresa de segurança, alarme ou autoridades.
Tudo local, só biblioteca padrão.
"""
import json
import math
from datetime import date, datetime, timedelta

VERSAO = "1.0.0"
HOJE_DEMO = date(2026, 12, 15)
AGORA_DEMO = "2026-12-15T22:00"
RESSALVA = ("Registro organizacional apenas — não é sistema de vigilância: "
            "não captura vídeo, não monitora câmeras reais e não substitui "
            "empresa de segurança, alarme monitorado ou as autoridades.")
SLA_HORAS = {"critica": 2, "alta": 8, "media": 24, "baixa": 72}
PESO_VENCIDA = {"critica": 25, "alta": 15, "media": 8, "baixa": 4}
SEVERIDADES = tuple(SLA_HORAS)
STATUS_OCORRENCIA = ("aberta", "em_andamento", "resolvida")
TIPOS_ACESSO = ("morador", "visitante", "prestador", "entrega")
LIMITE_VISITA_MIN = 240


class ErroSeguranca(ValueError):
    pass


def _dt(valor, campo="horário"):
    if isinstance(valor, datetime):
        return valor
    if not isinstance(valor, str) or not valor.strip():
        raise ErroSeguranca(f"{campo} inválido: {valor!r}")
    try:
        return datetime.fromisoformat(valor.strip().replace(" ", "T", 1))
    except ValueError:
        raise ErroSeguranca(f"{campo} inválido (use AAAA-MM-DDTHH:MM): {valor!r}")


def _iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M") if dt else None


def _lista(dados, chave):
    valor = dados.get(chave, [])
    if not isinstance(valor, list):
        raise ErroSeguranca(f"'{chave}' deve ser uma lista")
    return valor


def _texto(item, chave, contexto):
    valor = item.get(chave)
    if not isinstance(valor, str) or not valor.strip():
        raise ErroSeguranca(f"{contexto}: campo '{chave}' obrigatório")
    return valor.strip()


def analisar_rondas(pontos, registros, turno_inicio, agora):
    if not pontos:
        raise ErroSeguranca("informe ao menos um ponto de ronda")
    por_ponto = {}
    ids = set()
    for p in pontos:
        if not isinstance(p, dict):
            raise ErroSeguranca("cada ponto deve ser um objeto")
        pid = _texto(p, "id", "ponto")
        if pid in ids:
            raise ErroSeguranca(f"ponto duplicado: {pid}")
        ids.add(pid)
        intervalo = p.get("intervalo_min")
        if not isinstance(intervalo, (int, float)) or intervalo <= 0:
            raise ErroSeguranca(f"ponto {pid}: intervalo_min deve ser positivo")
        por_ponto[pid] = []
    for r in registros:
        if not isinstance(r, dict):
            raise ErroSeguranca("cada registro de ronda deve ser um objeto")
        pid = _texto(r, "ponto_id", "registro de ronda")
        if pid not in por_ponto:
            raise ErroSeguranca(f"registro para ponto desconhecido: {pid}")
        quando = _dt(r.get("horario"), "horario da ronda")
        if quando > agora:
            raise ErroSeguranca(f"ronda no futuro em {pid}: {_iso(quando)}")
        por_ponto[pid].append({
            "horario": quando,
            "vigilante": str(r.get("vigilante") or "").strip(),
            "observacao": str(r.get("observacao") or "").strip(),
        })
    saida = []
    for p in pontos:
        pid = p["id"].strip()
        visitas = sorted(por_ponto[pid], key=lambda v: v["horario"])
        ultima = visitas[-1]["horario"] if visitas else None
        base = ultima or turno_inicio
        proxima = base + timedelta(minutes=p["intervalo_min"])
        atraso = max(0, int((agora - proxima).total_seconds() // 60))
        if ultima is None:
            status = "sem_registro"
        elif atraso > 0:
            status = "atrasado"
        else:
            status = "em_dia"
        duracao_turno = max(0, (agora - turno_inicio).total_seconds() / 60)
        meta = max(1, math.floor(duracao_turno / p["intervalo_min"]))
        saida.append({
            "id": pid, "nome": _texto(p, "nome", "ponto"),
            "intervalo_min": p["intervalo_min"],
            "visitas": len(visitas), "meta_ate_agora": meta,
            "cumprimento_pct": round(min(100.0, 100 * len(visitas) / meta), 1),
            "ultima_visita": _iso(ultima), "proxima_prevista": _iso(proxima),
            "status": status, "atraso_min": atraso if status == "atrasado" else 0,
            "ultima_observacao": visitas[-1]["observacao"] if visitas else "",
        })
    em_dia = sum(1 for p in saida if p["status"] == "em_dia")
    return {
        "pontos": saida,
        "total_pontos": len(saida), "em_dia": em_dia,
        "atrasados": [p["id"] for p in saida if p["status"] == "atrasado"],
        "sem_registro": [p["id"] for p in saida if p["status"] == "sem_registro"],
        "visitas_total": sum(p["visitas"] for p in saida),
        "cobertura_pct": round(100 * em_dia / len(saida), 1),
        "proxima_ronda": min(saida, key=lambda p: p["proxima_prevista"])["id"],
    }


def analisar_acessos(acessos, agora):
    dentro, concluidos, alertas = [], [], []
    por_tipo = {t: 0 for t in TIPOS_ACESSO}
    for a in acessos:
        if not isinstance(a, dict):
            raise ErroSeguranca("cada acesso deve ser um objeto")
        nome = _texto(a, "nome", "acesso")
        tipo = str(a.get("tipo") or "").strip().lower()
        if tipo not in TIPOS_ACESSO:
            raise ErroSeguranca(f"acesso de {nome}: tipo deve ser um de {TIPOS_ACESSO}")
        entrada = _dt(a.get("entrada"), "entrada")
        if entrada > agora:
            raise ErroSeguranca(f"entrada no futuro: {nome}")
        por_tipo[tipo] += 1
        item = {"nome": nome, "tipo": tipo, "entrada": _iso(entrada),
                "destino": str(a.get("destino") or "").strip(),
                "saida": None, "permanencia_min": None}
        if a.get("saida"):
            saida = _dt(a["saida"], "saida")
            if saida < entrada:
                raise ErroSeguranca(f"saída antes da entrada: {nome}")
            item["saida"] = _iso(saida)
            item["permanencia_min"] = int((saida - entrada).total_seconds() // 60)
            concluidos.append(item)
        else:
            item["permanencia_min"] = int((agora - entrada).total_seconds() // 60)
            dentro.append(item)
            if tipo in ("visitante", "prestador") and item["permanencia_min"] > LIMITE_VISITA_MIN:
                alertas.append({"nome": nome, "tipo": tipo,
                                "permanencia_min": item["permanencia_min"],
                                "motivo": f"sem saída registrada há mais de {LIMITE_VISITA_MIN} min"})
    dentro.sort(key=lambda x: x["entrada"])
    media = (round(sum(c["permanencia_min"] for c in concluidos) / len(concluidos), 1)
             if concluidos else None)
    return {"total_entradas": len(acessos), "por_tipo": por_tipo,
            "dentro_agora": dentro, "total_dentro": len(dentro),
            "saidas_registradas": len(concluidos),
            "permanencia_media_min": media, "alertas": alertas}


def analisar_ocorrencias(ocorrencias, agora):
    itens, por_severidade, por_status = [], {s: 0 for s in SEVERIDADES}, {s: 0 for s in STATUS_OCORRENCIA}
    for o in ocorrencias:
        if not isinstance(o, dict):
            raise ErroSeguranca("cada ocorrência deve ser um objeto")
        oid = _texto(o, "id", "ocorrência")
        titulo = _texto(o, "titulo", f"ocorrência {oid}")
        sev = str(o.get("severidade") or "").strip().lower()
        if sev not in SEVERIDADES:
            raise ErroSeguranca(f"ocorrência {oid}: severidade deve ser uma de {SEVERIDADES}")
        status = str(o.get("status") or "aberta").strip().lower()
        if status not in STATUS_OCORRENCIA:
            raise ErroSeguranca(f"ocorrência {oid}: status deve ser um de {STATUS_OCORRENCIA}")
        aberta = _dt(o.get("aberta_em"), "aberta_em")
        if aberta > agora:
            raise ErroSeguranca(f"ocorrência no futuro: {oid}")
        resolvida_em = None
        if o.get("resolvida_em"):
            resolvida_em = _dt(o["resolvida_em"], "resolvida_em")
            if resolvida_em < aberta:
                raise ErroSeguranca(f"ocorrência {oid}: resolução antes da abertura")
            status = "resolvida"
        idade_h = round(((resolvida_em or agora) - aberta).total_seconds() / 3600, 2)
        vencida = status != "resolvida" and idade_h > SLA_HORAS[sev]
        por_severidade[sev] += 1
        por_status[status] += 1
        itens.append({"id": oid, "titulo": titulo,
                      "local": str(o.get("local") or "").strip(),
                      "severidade": sev, "status": status,
                      "aberta_em": _iso(aberta), "resolvida_em": _iso(resolvida_em),
                      "idade_h": idade_h, "sla_h": SLA_HORAS[sev],
                      "vencida": vencida,
                      "descricao": str(o.get("descricao") or "").strip()})
    ordem = {s: i for i, s in enumerate(SEVERIDADES)}
    abertas = sorted([i for i in itens if i["status"] != "resolvida"],
                     key=lambda i: (ordem[i["severidade"]], i["aberta_em"]))
    return {"total": len(itens), "por_severidade": por_severidade,
            "por_status": por_status, "abertas": abertas,
            "vencidas": [i["id"] for i in abertas if i["vencida"]],
            "todas": itens}


def status_geral(rondas, acessos, ocorrencias):
    nota, fatores = 100, []
    desconto = min(24, 8 * len(rondas["atrasados"]))
    if desconto:
        nota -= desconto
        fatores.append(f"{len(rondas['atrasados'])} ponto(s) de ronda atrasado(s): -{desconto}")
    desconto = min(20, 10 * len(rondas["sem_registro"]))
    if desconto:
        nota -= desconto
        fatores.append(f"{len(rondas['sem_registro'])} ponto(s) sem registro: -{desconto}")
    for oc in ocorrencias["abertas"]:
        if oc["vencida"]:
            peso = PESO_VENCIDA[oc["severidade"]]
            nota -= peso
            fatores.append(f"ocorrência {oc['id']} ({oc['severidade']}) vencida: -{peso}")
    desconto = min(10, 5 * len(acessos["alertas"]))
    if desconto:
        nota -= desconto
        fatores.append(f"{len(acessos['alertas'])} visita(s) longa(s) sem saída: -{desconto}")
    nota = max(0, nota)
    nivel = ("tranquilo" if nota >= 85 else "atenção" if nota >= 65
             else "alerta" if nota >= 40 else "crítico")
    if not fatores:
        fatores.append("nenhum desconto: rondas em dia e nada vencido")
    return {"nota": nota, "nivel": nivel, "fatores": fatores}


def analisar_plantao(dados, agora=None):
    if not isinstance(dados, dict):
        raise ErroSeguranca("o plantão deve ser um objeto JSON")
    agora_dt = _dt(agora or dados.get("agora") or AGORA_DEMO, "agora")
    turno_inicio = _dt(dados.get("turno_inicio") or "2026-12-15T18:00", "turno_inicio")
    if turno_inicio > agora_dt:
        raise ErroSeguranca("turno_inicio depois do instante de referência")
    rondas = analisar_rondas(_lista(dados, "pontos"), _lista(dados, "registros_ronda"),
                             turno_inicio, agora_dt)
    acessos = analisar_acessos(_lista(dados, "acessos"), agora_dt)
    ocorrencias = analisar_ocorrencias(_lista(dados, "ocorrencias"), agora_dt)
    return {
        "agente": "ara583", "posto": str(dados.get("posto") or "Posto sem nome"),
        "vigilante": str(dados.get("vigilante") or ""),
        "turno_inicio": _iso(turno_inicio), "agora": _iso(agora_dt),
        "rondas": rondas, "acessos": acessos, "ocorrencias": ocorrencias,
        "status_geral": status_geral(rondas, acessos, ocorrencias),
        "ressalva": RESSALVA,
    }


def dados_demo():
    return {
        "posto": "Residencial Horizonte (fictício)",
        "vigilante": "Carlos M. (fictício)",
        "turno_inicio": "2026-12-15T18:00", "agora": AGORA_DEMO,
        "pontos": [
            {"id": "portaria", "nome": "Portaria", "intervalo_min": 60},
            {"id": "garagem", "nome": "Garagem subsolo", "intervalo_min": 90},
            {"id": "salao", "nome": "Salão de festas", "intervalo_min": 120},
            {"id": "quadra", "nome": "Quadra e playground", "intervalo_min": 120},
            {"id": "maquinas", "nome": "Casa de máquinas", "intervalo_min": 180},
        ],
        "registros_ronda": [
            {"ponto_id": "portaria", "horario": f"2026-12-15T{h:02d}:05", "vigilante": "Carlos M."}
            for h in (18, 19, 20, 21)] + [
            {"ponto_id": "garagem", "horario": "2026-12-15T18:20", "vigilante": "Carlos M."},
            {"ponto_id": "garagem", "horario": "2026-12-15T19:50", "vigilante": "Carlos M.",
             "observacao": "vaga 12 com farol aceso; morador avisado"},
            {"ponto_id": "garagem", "horario": "2026-12-15T21:20", "vigilante": "Carlos M."},
            {"ponto_id": "salao", "horario": "2026-12-15T18:40", "vigilante": "Carlos M."},
            {"ponto_id": "salao", "horario": "2026-12-15T20:40", "vigilante": "Carlos M.",
             "observacao": "trancado, luzes apagadas"},
            {"ponto_id": "quadra", "horario": "2026-12-15T19:10", "vigilante": "Carlos M."},
            {"ponto_id": "maquinas", "horario": "2026-12-15T18:30", "vigilante": "Carlos M.",
             "observacao": "bombas em automático, sem vazamento"},
        ],
        "acessos": [
            {"nome": "Ana P. (fictícia)", "tipo": "morador", "entrada": "2026-12-15T18:12",
             "destino": "bloco B, ap. 704"},
            {"nome": "Entregador (fictício)", "tipo": "entrega", "entrada": "2026-12-15T19:02",
             "saida": "2026-12-15T19:09", "destino": "portaria"},
            {"nome": "Técnico de elevador (fictício)", "tipo": "prestador",
             "entrada": "2026-12-15T16:30", "destino": "casa de máquinas"},
            {"nome": "Visita ap. 302 (fictícia)", "tipo": "visitante",
             "entrada": "2026-12-15T20:15", "destino": "bloco A, ap. 302"},
            {"nome": "Morador bloco C (fictício)", "tipo": "morador",
             "entrada": "2026-12-15T17:40", "saida": "2026-12-15T21:05", "destino": "bloco C"},
        ],
        "ocorrencias": [
            {"id": "OC-101", "titulo": "Lâmpada queimada na garagem", "local": "garagem subsolo",
             "severidade": "baixa", "status": "aberta", "aberta_em": "2026-12-15T19:52"},
            {"id": "OC-102", "titulo": "Portão de pedestres não trava sozinho",
             "local": "portaria", "severidade": "alta", "status": "em_andamento",
             "aberta_em": "2026-12-15T14:20",
             "descricao": "síndico acionou a serralheria; ronda reforçada no local"},
            {"id": "OC-103", "titulo": "Barulho após o horário no salão", "local": "salão de festas",
             "severidade": "media", "status": "resolvida", "aberta_em": "2026-12-14T23:10",
             "resolvida_em": "2026-12-14T23:45"},
            {"id": "OC-104", "titulo": "Cerca do fundo com vão aberto", "local": "quadra",
             "severidade": "critica", "status": "aberta", "aberta_em": "2026-12-15T19:15",
             "descricao": "isolado com fita; aguardando manutenção predial"},
        ],
    }


def demo():
    return analisar_plantao(dados_demo())


def carregar_json(caminho):
    with open(caminho, encoding="utf-8") as arq:
        return json.load(arq)


def _esc(texto):
    return (str(texto).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def grafico_svg(resultado=None):
    """SVG determinístico: visitas realizadas × meta até agora, por ponto."""
    r = (resultado or demo())["rondas"]["pontos"]
    largura, altura = 760, 90 + 52 * len(r)
    maximo = max([p["meta_ate_agora"] for p in r] + [1])
    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
              f'viewBox="0 0 {largura} {altura}" role="img">',
              '<rect width="100%" height="100%" fill="#f4ecd9"/>',
              '<text x="28" y="36" font-family="Georgia,serif" font-size="21" '
              'fill="#2e2a20">Rondas do turno — visitas × meta até as 22h</text>',
              '<text x="28" y="58" font-family="monospace" font-size="12" fill="#6b6046">'
              'ARA 583 · registro organizacional, não é sistema de vigilância</text>']
    for i, p in enumerate(r):
        y = 84 + 52 * i
        cor = "#3f7a4e" if p["status"] == "em_dia" else "#b3402e" if p["status"] == "atrasado" else "#8a7a4a"
        w_real = int(380 * p["visitas"] / maximo)
        w_meta = int(380 * p["meta_ate_agora"] / maximo)
        partes += [
            f'<text x="28" y="{y + 15}" font-family="monospace" font-size="13" '
            f'fill="#2e2a20">{_esc(p["nome"])}</text>',
            f'<rect x="240" y="{y}" width="{w_meta}" height="18" fill="none" '
            f'stroke="#8a7a4a" stroke-dasharray="4 3"/>',
            f'<rect x="240" y="{y}" width="{w_real}" height="18" fill="{cor}"/>',
            f'<text x="{248 + w_meta}" y="{y + 15}" font-family="monospace" '
            f'font-size="13" fill="#2e2a20">{p["visitas"]}/{p["meta_ate_agora"]} '
            f'({p["cumprimento_pct"]}%) · {p["status"].replace("_", " ")}</text>']
    partes.append("</svg>")
    return "\n".join(partes) + "\n"

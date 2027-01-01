"""Dashboard de performance da U-TRAX (IDK Brasil), gerado pelo GitHub Actions (atualizar.yml).

Publicado em /relatorios/utrax-performance/ (com senha). Versão do repositório do gerador que mora em
Claude Code/clientes/idk-brasil/dashboard-performance/ (lá o README explica fórmulas e abas).

Fontes:
  - Meta Ads: Graph API com o token do workflow (META_ADS_TOKEN). 4 consultas por conta.
  - HubSpot: selado/dados_hubspot.json.enc, que a tarefa agendada da nuvem do Claude regrava todo dia
    às 6h30 (ver PROMPT_TAREFA_NUVEM.md). Só contagens e somas.
  - template, config, tarefas e jornada: selado/*.enc.
  Tudo lacrado porque o repositório é público e os números são sob NDA (ver selar.py).

Variáveis de ambiente:
  SENHA_UTRAX_PERFORMANCE  senha da página; abre os .enc e criptografa a página publicada
  META_ADS_TOKEN           token da Meta (o mesmo secret dos outros dashboards)
  UTRAX_STATUS_CHAVE       opcional: chave do fluxo n8n das tarefas. Sem ela, tarefas só leitura.

Uso:
  python performance/utrax/gerar.py --saida site/relatorios/utrax-performance
  python performance/utrax/gerar.py --saida PASTA --sem-meta   (usa meta_cache.json desta pasta; só local)
  --previa ARQ  grava também a página ABERTA (sem senha) para conferir no PC. Nunca commitar.
"""

import argparse
import base64
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

import selar  # mesma pasta

AQUI = Path(__file__).resolve().parent
FUSO = ZoneInfo("America/Sao_Paulo")
BASE = "https://graph.facebook.com/v26.0/"
STATUS_URL = "https://n8n.c2pro.com.br/webhook/utrax-status-tarefas"  # fluxo "[Claude] U-TRAX - Status das tarefas do dashboard"

CAMPOS = ("spend,reach,impressions,cpm,inline_link_clicks,actions,"
          "video_thruplay_watched_actions")


def agora():
    return dt.datetime.now(FUSO)


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def acao(lista, *tipos, contem=None):
    """Soma das ações do tipo pedido (ou que contenham um trecho)."""
    total = 0.0
    for a in lista or []:
        t = a.get("action_type", "")
        if t in tipos or (contem and contem in t):
            total += num(a.get("value"))
    return total


def metricas(row):
    if not row:
        return {"gasto": 0, "alcance": 0, "impressoes": 0, "cpm": None, "cliques": 0,
                "visitas_perfil": 0, "thruplay": 0, "engajamento": 0}
    acts = row.get("actions")
    imp = num(row.get("impressions"))
    gasto = num(row.get("spend"))
    return {
        "gasto": gasto,
        "alcance": num(row.get("reach")),
        "impressoes": imp,
        "cpm": (gasto / imp * 1000) if imp else None,
        "cliques": num(row.get("inline_link_clicks")),
        "visitas_perfil": acao(acts, contem="profile_visit"),
        "thruplay": acao(row.get("video_thruplay_watched_actions"), "video_view"),
        "engajamento": acao(acts, "post_engagement"),
    }


def status_legivel(efetivo):
    return "LIGADA" if efetivo == "ACTIVE" else "DESLIGADA"


def link_do_post(criativo):
    """Link do post que a pessoa vê no anúncio: Instagram primeiro, Facebook se não houver."""
    criativo = criativo or {}
    if criativo.get("instagram_permalink_url"):
        return criativo["instagram_permalink_url"]
    post = criativo.get("effective_object_story_id")
    return f"https://www.facebook.com/{post}" if post else None


# ------------------------------------------------------------------ Meta

def token_meta():
    t = os.environ.get("META_ADS_TOKEN", "").strip().strip('"')
    if not t:
        raise RuntimeError("META_ADS_TOKEN não definido")
    return t


def get(caminho, **params):
    """GET na Graph API, com espera no limite de chamadas (códigos 4, 17, 32, 613, 80000+) e paginação."""
    import requests
    params["access_token"] = token_meta()
    url, itens, corpo = BASE + caminho, [], {}
    while url:
        for tentativa in range(4):
            r = requests.get(url, params=params, timeout=60)
            if r.status_code >= 500 or r.status_code == 429:
                time.sleep(5 * (tentativa + 1))
                continue
            corpo = r.json()
            codigo = corpo.get("error", {}).get("code", 0)
            if codigo in (4, 17, 32, 613) or 80000 <= codigo <= 80014:
                print(f"  limite de chamadas da Meta em {caminho.split('/')[-1]}, esperando {60 * (tentativa + 1)}s")
                time.sleep(60 * (tentativa + 1))
                continue
            break
        if "error" in corpo:
            raise RuntimeError(corpo["error"].get("error_user_msg") or corpo["error"].get("message"))
        if "data" not in corpo:
            return corpo
        itens += corpo["data"]
        url, params = corpo.get("paging", {}).get("next"), {}
    return {"data": itens}


def buscar_meta(cfg, periodos):
    contas = []
    for conta in cfg["contas"]:
        act = conta["id"]
        ids = [c["id"] for c in conta["campanhas"]]
        filtro = json.dumps([{"field": "campaign.id", "operator": "IN", "value": ids}])

        anuncios = get(f"{act}/ads", filtering=filtro, limit=200,
                       fields="name,effective_status,campaign{id,name,effective_status,daily_budget},"
                              "adset{id,name,daily_budget,effective_status},"
                              "creative{instagram_permalink_url,effective_object_story_id}").get("data", [])
        ins_ad = get(f"{act}/insights", level="ad", date_preset="maximum", filtering=filtro,
                     limit=500, fields="ad_id,campaign_id," + CAMPOS).get("data", [])
        ins_camp = get(f"{act}/insights", level="campaign", date_preset="maximum", filtering=filtro,
                       limit=50, fields="campaign_id," + CAMPOS).get("data", [])
        ranges = [{"since": p["since"], "until": p["until"]} for p in periodos.values()]
        ins_conta = get(f"{act}/insights", level="account",
                        fields="spend,impressions,reach,inline_link_clicks,actions",
                        time_ranges=json.dumps(ranges)).get("data", [])

        por_ad = {r["ad_id"]: r for r in ins_ad}
        por_camp = {r["campaign_id"]: r for r in ins_camp}
        gasto_periodo, funil_periodo = {}, {}
        for chave, p in periodos.items():
            linha = next((r for r in ins_conta if r.get("date_start") == p["since"]), None)
            gasto_periodo[chave] = num(linha.get("spend")) if linha else 0.0
            acts = (linha or {}).get("actions")
            funil_periodo[chave] = {  # etapas da jornada que acontecem na Meta (todas as campanhas da conta)
                "gasto": gasto_periodo[chave],
                "impressoes": num((linha or {}).get("impressions")),
                "cliques": num((linha or {}).get("inline_link_clicks")),
                "visitas_pagina": acao(acts, "landing_page_view") or acao(acts, "omni_landing_page_view"),
                "leads_formulario": acao(acts, "lead") or acao(acts, "onsite_web_lead", "offsite_conversion.fb_pixel_lead"),
                "conversas": acao(acts, "onsite_conversion.messaging_conversation_started_7d"),
                "checkouts": acao(acts, "initiate_checkout") or acao(acts, "omni_initiated_checkout"),
                "compras": acao(acts, "purchase") or acao(acts, "omni_purchase"),
            }

        campanhas = []
        for c in conta["campanhas"]:
            meus = [a for a in anuncios if a["campaign"]["id"] == c["id"]]
            info = meus[0]["campaign"] if meus else {}
            conjuntos = {}
            for a in meus:
                conjuntos[a["adset"]["id"]] = a["adset"]
            orc = num(info.get("daily_budget")) / 100 if info.get("daily_budget") else \
                sum(num(cj.get("daily_budget")) for cj in conjuntos.values()) / 100
            campanhas.append({
                "id": c["id"],
                "nome": info.get("name", c["id"]),
                "etapa": c["etapa"],
                "status": status_legivel(info.get("effective_status")),
                "status_meta": info.get("effective_status", "sem anúncio"),
                "orcamento_dia": orc,
                "orcamento_planejado_dia": c.get("orcamento_planejado_dia"),
                "conjuntos": [cj["name"] for cj in conjuntos.values()],
                "metricas": metricas(por_camp.get(c["id"])),
                "anuncios": sorted([{
                    "nome": a["name"],
                    "status": a["effective_status"],
                    "link": link_do_post(a.get("creative")),
                    "metricas": metricas(por_ad.get(a["id"])),
                } for a in meus], key=lambda x: x["nome"]),
            })
        contas.append({"id": act, "nome": conta["nome"], "gasto_periodo": gasto_periodo, "funil_periodo": funil_periodo,
                       "campanhas": campanhas})
    return {"buscado_em": agora().isoformat(timespec="minutes"), "contas": contas, "teste": buscar_teste(get, cfg)}


def baixar_miniaturas(anuncios):
    """Miniatura de cada criativo embutida em base64: o endereço da Meta vence, e a página fica no ar o dia todo."""
    import requests
    thumbs = {}
    for a in anuncios:
        cr = a.get("creative") or {}
        if not cr.get("thumbnail_url") or cr.get("id") in thumbs:
            continue
        try:
            r = requests.get(cr["thumbnail_url"], timeout=30)
            tipo = r.headers.get("content-type", "")
            if r.ok and tipo.startswith("image/"):
                thumbs[cr["id"]] = f"data:{tipo};base64," + base64.b64encode(r.content).decode()
        except requests.RequestException:
            pass  # sem miniatura, a página mostra o espaço vazio e mantém o link
    return thumbs


def detalhar(anuncios, por_ad, thumbs):
    """Conjuntos e criativos de uma campanha. O mesmo criativo (mesmo nome) roda em vários conjuntos: aqui vira um só.
    Anúncio desligado que nunca gastou no período fica de fora."""
    conjuntos, criativos = {}, {}
    for a in anuncios:
        l, cj, cr = por_ad.get(a["id"], {}), a["adset"], a.get("creative") or {}
        ligado = a["effective_status"] not in ("PAUSED", "ADSET_PAUSED", "CAMPAIGN_PAUSED", "ARCHIVED", "DELETED")
        if not ligado and not num(l.get("spend")):
            continue
        acts = l.get("actions")
        n = {"gasto": num(l.get("spend")), "impressoes": num(l.get("impressions")),
             "cliques": num(l.get("inline_link_clicks")), "visitas": acao(acts, "landing_page_view"),
             "leads": acao(acts, "lead") or acao(acts, "offsite_conversion.fb_pixel_lead"),
             "video3s": acao(acts, "video_view")}
        zero = dict.fromkeys(n, 0)
        c = conjuntos.setdefault(cj["id"], {"nome": cj["name"], "status": cj.get("effective_status"), "anuncios": 0, **zero})
        k = criativos.setdefault(a["name"], {
            "nome": a["name"], "thumb": thumbs.get(cr.get("id"), ""), "instagram": "", "previa": "",
            "conjuntos": 0, "no_ar": 0, "reprovados": 0, **zero})
        c["anuncios"] += 1
        k["conjuntos"] += 1
        k["no_ar"] += a["effective_status"] == "ACTIVE"
        k["reprovados"] += a["effective_status"] == "DISAPPROVED"
        k["thumb"] = k["thumb"] or thumbs.get(cr.get("id"), "")
        k["instagram"] = k["instagram"] or cr.get("instagram_permalink_url") or ""
        k["previa"] = k["previa"] or a.get("preview_shareable_link") or ""
        for m, v in n.items():
            c[m] += v
            k[m] += v
    ordem = lambda x: (-x["gasto"], x["nome"])
    return {"conjuntos": sorted(conjuntos.values(), key=ordem), "criativos": sorted(criativos.values(), key=ordem)}


def buscar_teste(get, cfg):
    """Campanhas de janeiro, uma por produto: situação e números por dia desde o início do teste."""
    teste = cfg.get("produtos_teste") or {}
    itens = teste.get("itens", [])
    ids = [i for it in itens for i in it["campanhas"]]
    if not ids:
        return {}
    filtro = json.dumps([{"field": "campaign.id", "operator": "IN", "value": ids}])
    anuncios = get(f"{teste['conta']}/ads", filtering=filtro, limit=200,
                   fields="name,effective_status,preview_shareable_link,campaign{id},"
                          "adset{id,name,daily_budget,effective_status},"
                          "creative.thumbnail_width(320).thumbnail_height(320)"
                          "{id,thumbnail_url,instagram_permalink_url}").get("data", [])
    hoje, linhas, por_ad = agora().date().isoformat(), [], {}
    if hoje >= teste["inicio"]:
        linhas = get(f"{teste['conta']}/insights", level="campaign", filtering=filtro, limit=500, time_increment=1,
                     time_range=json.dumps({"since": teste["inicio"], "until": hoje}),
                     fields="campaign_id,spend,impressions,inline_link_clicks,actions").get("data", [])
        por_ad = {l["ad_id"]: l for l in get(
            f"{teste['conta']}/insights", level="ad", filtering=filtro, limit=500,
            time_range=json.dumps({"since": teste["inicio"], "until": hoje}),
            fields="ad_id,spend,impressions,inline_link_clicks,actions").get("data", [])}
    thumbs = baixar_miniaturas(anuncios)
    saida = {}
    for it in itens:
        meus = [a for a in anuncios if a["campaign"]["id"] in it["campanhas"]]
        dias = {}
        for l in linhas:
            if l["campaign_id"] not in it["campanhas"]:
                continue
            d = dias.setdefault(l["date_start"], {"gasto": 0, "impressoes": 0, "cliques": 0, "visitas": 0})
            d["gasto"] += num(l.get("spend"))
            d["impressoes"] += num(l.get("impressions"))
            d["cliques"] += num(l.get("inline_link_clicks"))
            d["visitas"] += acao(l.get("actions"), "landing_page_view")
        saida[it["id"]] = {"anuncios": len(meus), "dias": dias, "detalhe": detalhar(meus, por_ad, thumbs),
                           "no_ar": sum(a["effective_status"] == "ACTIVE" for a in meus),
                           "reprovados": sum(a["effective_status"] == "DISAPPROVED" for a in meus)}
    return saida


def montar_produtos(cfg, hub, meta):
    """Junta Meta (gasto, cliques, visitas) e HubSpot (leads, qualificados) de cada campanha de janeiro."""
    teste, produtos = cfg.get("produtos_teste") or {}, []
    for it in teste.get("itens", []):
        m = (meta.get("teste") or {}).get(it["id"], {})
        h = hub.get("produtos", {}).get(it["id"]) or {}
        dm, dh = m.get("dias", {}), h.get("dias") or {}
        dias = [{"data": d, **{k: dm.get(d, {}).get(k, 0) for k in ("gasto", "impressoes", "cliques", "visitas")},
                 "leads": dh.get(d, {}).get("leads", 0), "qualificados": dh.get(d, {}).get("qualificados", 0)}
                for d in sorted(set(dm) | set(dh), reverse=True)]
        no_ar = sum(d["gasto"] > 0 for d in dias)
        gasto, leads, qual = sum(d["gasto"] for d in dias), h.get("leads"), h.get("qualificados")
        produtos.append({
            **it, "anuncios": m.get("anuncios"), "anuncios_no_ar": m.get("no_ar"), "reprovados": m.get("reprovados"),
            "detalhe": m.get("detalhe") or {"conjuntos": [], "criativos": []},
            "dias": dias, "dias_no_ar": no_ar, "meta_acumulada": no_ar * teste.get("meta_qualificados_dia", 1),
            "gasto": gasto, "cliques": sum(d["cliques"] for d in dias), "visitas": sum(d["visitas"] for d in dias),
            "impressoes": sum(d["impressoes"] for d in dias),
            "leads": leads, "qualificados": qual,
            "custo_lead": gasto / leads if leads and gasto else None,
            "custo": gasto / qual if qual and gasto else None})
    return produtos


def status_api(senha):
    """Endpoint do n8n das tarefas (POST grava, GET lê). Sem UTRAX_STATUS_CHAVE, tarefas só leitura."""
    chave = os.environ.get("UTRAX_STATUS_CHAVE", "").strip()
    if chave:
        return {"url": STATUS_URL, "chave": chave}
    # Sem o secret: a chave lacrada deixa a página só LER as baixas (CS Bia grava na tabela do n8n), sem editar.
    if not (selar.SELADO / "chave-status-tarefas.txt.enc").exists():
        return None
    chave = selar.abrir_arquivo("chave-status-tarefas.txt", senha).decode("utf-8").strip()
    return {"url": STATUS_URL, "chave": chave, "so_leitura": True}


# ------------------------------------------------------------------ tarefas

def preparar_tarefas(dados, hoje):
    lista = []
    for t in dados["tarefas"]:
        t = dict(t)
        prazo = dt.date.fromisoformat(t["data"])
        dias = (prazo - hoje).days
        t["dias"] = dias
        t["status_calc"] = "atrasado" if t["status"] != "feito" and dias < 0 else t["status"]
        t["proximos_7"] = t["status"] != "feito" and 0 <= dias <= 7
        lista.append(t)
    lista.sort(key=lambda t: (t["status_calc"] == "feito", t["data"]))
    return lista


# ------------------------------------------------------------------ página com senha (igual ao proteger.py)

def criptografar(texto, senha):
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    sal, iv = os.urandom(16), os.urandom(12)
    chave = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=sal, iterations=250_000).derive(senha.encode())
    ct = AESGCM(chave).encrypt(iv, texto.encode(), None)
    b64 = lambda b: base64.b64encode(b).decode()
    return {"sal": b64(sal), "iv": b64(iv), "ct": b64(ct), "iter": 250_000}


CASCA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>U·TRAX · Dashboard de performance</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
<style>
body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0a0e14;color:#e8eef5;font:16px/1.5 Inter,Arial,sans-serif}
form{width:min(360px,90vw);padding:32px;border:1px solid #1e2a38;border-radius:16px;background:#0f1520}
h1{font-size:22px;margin:0 0 6px}p{margin:0 0 20px;color:#8a9bb0;font-size:14px}
input{width:100%;box-sizing:border-box;padding:12px 14px;font-size:16px;border-radius:10px;border:1px solid #2a3a4e;background:#0a0e14;color:#e8eef5}
button{margin-top:12px;width:100%;padding:12px;font-size:16px;font-weight:600;border:0;border-radius:10px;background:#00d4ff;color:#0a0e14;cursor:pointer}
.err{color:#ff6b6b;font-size:14px;margin-top:10px;min-height:20px}
</style></head><body>
<form id="f"><h1>U·TRAX · Performance</h1><p>Dashboard da C2Pro. Digite a senha para abrir.</p>
<input id="s" type="password" autocomplete="current-password" aria-label="Senha" autofocus>
<button>Abrir</button><div class="err" id="e"></div></form>
<script>
const P=__PAYLOAD__;
const b=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
async function abrir(senha){
  const k=await crypto.subtle.importKey('raw',new TextEncoder().encode(senha),'PBKDF2',false,['deriveKey']);
  const ch=await crypto.subtle.deriveKey({name:'PBKDF2',salt:b(P.sal),iterations:P.iter,hash:'SHA-256'},k,{name:'AES-GCM',length:256},false,['decrypt']);
  const html=new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:b(P.iv)},ch,b(P.ct)));
  try{(localStorage.getItem('c2pro-confiavel')?localStorage:sessionStorage).setItem('c2pro-utrax-perf',senha)}catch(_){}
  document.open();document.write(html);document.close();
}
document.getElementById('f').addEventListener('submit',e=>{e.preventDefault();abrir(document.getElementById('s').value).catch(()=>{document.getElementById('e').textContent='Senha incorreta.'})});
try{const g=(sessionStorage.getItem('c2pro-utrax-perf')||localStorage.getItem('c2pro-utrax-perf'));if(g)abrir(g).catch(()=>{})}catch(_){}
</script></body></html>
"""


# ------------------------------------------------------------------ montagem

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", required=True, help="pasta onde grava index.html (com senha)")
    ap.add_argument("--sem-meta", action="store_true", help="não consulta a Meta; usa meta_cache.json desta pasta")
    ap.add_argument("--previa", help="grava também a página aberta (sem senha) neste arquivo; nunca commitar")
    a = ap.parse_args()

    senha = os.environ.get("SENHA_UTRAX_PERFORMANCE", "").strip()
    if not senha:
        sys.exit("ERRO: defina SENHA_UTRAX_PERFORMANCE (secret do repositório).")

    def abrir_json(nome):
        return json.loads(selar.abrir_arquivo(nome, senha).decode("utf-8"))

    cfg = abrir_json("config.json")
    hub = abrir_json("dados_hubspot.json")
    tarefas = abrir_json("tarefas.json")
    jornada = abrir_json("jornada.json")
    template = selar.abrir_arquivo("template.html", senha).decode("utf-8")
    periodos = hub["periodos"]

    cache = AQUI / "meta_cache.json"  # fora do Git (.gitignore); no Actions não existe
    meta, aviso_meta = None, None
    if not a.sem_meta:
        try:
            meta = buscar_meta(cfg, periodos)
            cache.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
        except Exception as e:  # limite de chamadas, token, rede
            # Erro de rede do requests traz a URL (com o token): no log público vai só o tipo do erro.
            motivo = str(e)[:120] if isinstance(e, RuntimeError) else type(e).__name__
            aviso_meta = f"A Meta não respondeu nesta rodada ({motivo}). Números da Meta da última rodada boa."
            print("Aviso:", aviso_meta)
    if meta is None:
        if not cache.exists():
            # Sem Meta e sem cache (caso do Actions): falha e o workflow mantém no ar a última versão publicada.
            sys.exit("ERRO: sem dados da Meta nesta rodada e sem meta_cache.json. Página não gerada.")
        meta = json.loads(cache.read_text(encoding="utf-8"))
        aviso_meta = aviso_meta or "Números da Meta da última rodada boa (rodada sem consulta à Meta)."

    # Custo por lead qualificado = gasto Meta (duas contas, todas as campanhas) no período
    # / leads criados no período que estão na etapa Qualificado no HubSpot.
    cplq = {}
    for chave, p in periodos.items():
        gasto = sum(c["gasto_periodo"].get(chave, 0) for c in meta["contas"])
        qual = hub["leads_criados_no_periodo"].get(chave, {}).get("qualified-stage-id", 0)
        leads = sum(hub["leads_criados_no_periodo"].get(chave, {}).values())
        cplq[chave] = {"rotulo": p["rotulo"], "since": p["since"], "until": p["until"],
                       "gasto": gasto, "qualificados": qual, "leads": leads,
                       "marcados": hub.get("qualificados_marcados_no_periodo", {}).get(chave),
                       "custo": (gasto / qual) if qual else None,
                       "custo_por_lead": (gasto / leads) if leads else None}

    hoje = agora().date()
    dados = {
        "gerado_em": agora().isoformat(timespec="minutes"),
        "hoje": hoje.isoformat(),
        "aviso_meta": aviso_meta,
        "config": cfg,
        "meta": {k: v for k, v in meta.items() if k != "teste"},
        "hubspot": hub,
        "cplq": cplq,
        "produtos": montar_produtos(cfg, hub, meta),
        "meta_funil": {k: {m: sum(c.get("funil_periodo", {}).get(k, {}).get(m, 0) for c in meta["contas"])
                           for m in ("gasto", "impressoes", "cliques", "visitas_pagina", "leads_formulario",
                                     "conversas", "checkouts", "compras")}
                       for k in periodos} if all("funil_periodo" in c for c in meta["contas"]) and meta["contas"] else None,
        "tarefas": preparar_tarefas(tarefas, hoje),
        "tarefas_atualizado_em": tarefas.get("atualizado_em"),
        "jornada": jornada,
        "status_api": status_api(senha),
    }
    js = json.dumps(dados, ensure_ascii=False).replace("</", "<\\/")
    tokens = (AQUI / "tokens.css").read_text(encoding="utf-8")
    logo = base64.b64encode((AQUI / "logo.png").read_bytes()).decode()
    html = (template.replace("/*__TOKENS__*/", tokens)
            .replace("/*__LOGO__*/", logo)
            .replace("/*__DADOS__*/{}", js))
    if "/*__DADOS__*/" in html:
        sys.exit("ERRO: o template não tem o marcador /*__DADOS__*/{} esperado.")

    saida = Path(a.saida)
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "index.html").write_text(CASCA.replace("__PAYLOAD__", json.dumps(criptografar(html, senha))),
                                      encoding="utf-8")
    if a.previa:
        Path(a.previa).write_text(html, encoding="utf-8")

    p = cfg.get("periodo_principal", "30d")
    print(f"U-TRAX performance gerado em {saida / 'index.html'} ({dados['gerado_em']}).")
    print(f"HubSpot de {hub.get('atualizado_em')} | Meta de {meta.get('buscado_em')}"
          f" | tarefas: {len(dados['tarefas'])} | edição de status: {'ligada' if dados['status_api'] and not dados['status_api'].get('so_leitura') else 'só leitura'}")
    if aviso_meta:
        print("Aviso:", aviso_meta)
    # Só no log do Actions (repositório público): nenhum valor em reais, só se deu certo.
    print(f"Período {cplq[p]['rotulo']}: gasto e custo por lead qualificado calculados"
          f" ({'ok' if cplq[p]['custo'] is not None else 'sem qualificados no período'}).")
    for c in meta["contas"]:
        for cp in c["campanhas"]:
            print(f"  {cp['etapa']}: {cp['status']} ({cp['status_meta']}), {len(cp['anuncios'])} anúncios")


if __name__ == "__main__":
    main()

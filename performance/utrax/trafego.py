"""Dashboard de tráfego da U-TRAX em funil: as 3 campanhas de janeiro + distribuição (topo e meio, duas contas).

Publicado em /relatorios/utrax-trafego/ (mesma senha do painel de performance). Aproveita o que já existe:
  - selado/config.json.enc          IDs das campanhas (contas[].campanhas e produtos_teste.itens)
  - selado/dados_hubspot.json.enc   leads e qualificados por dia de cada produto
  - selado/trafego-vivo.json.enc     endereço e chave do fluxo do n8n que a página chama ao abrir (Meta na hora)
  - selado/trafego.html.enc         template (fonte: Claude Code/clientes/idk-brasil/dashboard-performance/trafego.html)
Meta: por conta, 1 consulta de insights por anúncio e dia, 1 por campanha e dia (conferência), 1 de anúncios e o saldo.

Uso:
  python performance/utrax/trafego.py --saida site/relatorios/utrax-trafego [--previa ARQ]
  --previa grava a página ABERTA (sem senha), só para conferir no PC. Nunca commitar.
"""

import argparse
import base64
import datetime as dt
import json
import os
import sys
from pathlib import Path

import gerar   # mesma pasta
import selar

DIAS = 30
CAMPOS = "spend,impressions,inline_link_clicks,actions,action_values,video_thruplay_watched_actions"
DESLIGADO = ("PAUSED", "ADSET_PAUSED", "CAMPAIGN_PAUSED", "ARCHIVED", "DELETED")
num, acao = gerar.num, gerar.acao


def primeiro(acts, *tipos):
    """A Meta repete o mesmo evento com nomes diferentes: vale o primeiro que tiver número."""
    for t in tipos:
        v = acao(acts, t)
        if v:
            return v
    return 0.0


def metricas(l):
    a = l.get("actions")
    return {"g": num(l.get("spend")), "i": num(l.get("impressions")), "c": num(l.get("inline_link_clicks")),
            "v": primeiro(a, "landing_page_view", "omni_landing_page_view"),
            "l": primeiro(a, "lead", "offsite_conversion.fb_pixel_lead", "onsite_web_lead"),
            "k": primeiro(a, "initiate_checkout", "omni_initiated_checkout", "offsite_conversion.fb_pixel_initiate_checkout"),
            "p": primeiro(a, "purchase", "omni_purchase", "offsite_conversion.fb_pixel_purchase"),
            "f": primeiro(l.get("action_values"), "purchase", "omni_purchase", "offsite_conversion.fb_pixel_purchase"),
            "s": acao(a, "video_view"), "t": acao(l.get("video_thruplay_watched_actions"), "video_view"),
            "e": acao(a, "post_engagement")}


def buscar(cfg, hoje):
    teste = cfg["produtos_teste"]
    campanhas, anuncios, linhas, saldos = [], {}, [], []
    desde = hoje - dt.timedelta(days=DIAS)
    periodo = json.dumps({"since": desde.isoformat(), "until": hoje.isoformat()})
    for conta in cfg["contas"]:
        act = conta["id"]
        alvo = [{"id": c["id"], "grupo": c["etapa"].lower(), "nome": conta["nome"], "conta": conta["nome"],
                 "verba": c.get("orcamento_planejado_dia")} for c in conta["campanhas"]]
        if act == teste["conta"]:
            alvo += [{"id": i, "grupo": it["id"], "nome": it["nome"], "conta": conta["nome"], "verba": it["verba_dia"]}
                     for it in teste["itens"] for i in it["campanhas"]]
        filtro = json.dumps([{"field": "campaign.id", "operator": "IN", "value": [c["id"] for c in alvo]}])

        lista = gerar.get(f"{act}/ads", filtering=filtro, limit=100,
                          fields="name,effective_status,preview_shareable_link,campaign{id,name,effective_status},"
                                 "adset{id,name,effective_status},creative.thumbnail_width(240).thumbnail_height(240)"
                                 "{id,thumbnail_url,instagram_permalink_url}")["data"]
        por_ad = gerar.get(f"{act}/insights", level="ad", time_increment=1, time_range=periodo, filtering=filtro,
                           limit=500, fields="ad_id,campaign_id," + CAMPOS)["data"]
        por_camp = gerar.get(f"{act}/insights", level="campaign", time_increment=1, time_range=periodo,
                             filtering=filtro, limit=500, fields="campaign_id,spend")["data"]
        # Hoje ainda está gastando: as duas consultas não saem no mesmo segundo, daí a folga de R$ 2.
        dif = abs(sum(num(l["spend"]) for l in por_ad) - sum(num(l["spend"]) for l in por_camp))
        if dif > 2:
            raise RuntimeError("soma dos anúncios difere do total das campanhas")

        com_gasto = {l["ad_id"] for l in por_ad if num(l["spend"]) > 0}
        usados = [a for a in lista if a["id"] in com_gasto or a["effective_status"] not in DESLIGADO]
        thumbs = gerar.baixar_miniaturas(usados)
        for a in usados:
            cr = a.get("creative") or {}
            anuncios[a["id"]] = {"n": a["name"], "s": a["effective_status"], "c": a["campaign"]["id"],
                                 "j": a["adset"]["name"], "js": a["adset"]["effective_status"], "th": cr.get("id", ""),
                                 "ig": cr.get("instagram_permalink_url") or "", "pv": a.get("preview_shareable_link") or ""}
        for l in por_ad:
            m = {k: round(v, 2) for k, v in metricas(l).items() if v}
            if m:
                linhas.append({"d": l["date_start"], "a": l["ad_id"], "q": l["campaign_id"], **m})
        for c in alvo:
            info = next((a["campaign"] for a in lista if a["campaign"]["id"] == c["id"]), {})
            campanhas.append({**c, "meta": info.get("name", c["id"]), "status": info.get("effective_status", "")})
        info = gerar.get(act, fields="is_prepay_account,spend_cap,amount_spent")
        if info.get("is_prepay_account") and num(info.get("spend_cap")):
            saldos.append({"conta": conta["nome"], "valor": (num(info["spend_cap"]) - num(info["amount_spent"])) / 100,
                           "verba_dia": sum(c["verba"] or 0 for c in alvo)})
        for a in anuncios.values():
            if a["th"] in thumbs:
                a["th"] = thumbs[a["th"]]
    # miniatura repetida (o mesmo criativo em vários conjuntos) vai uma vez só
    imgs = {}
    for a in anuncios.values():
        a["th"] = imgs.setdefault(a["th"], len(imgs)) if a["th"].startswith("data:") else None
    return campanhas, anuncios, linhas, saldos, list(imgs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", required=True)
    ap.add_argument("--previa", help="grava também a página aberta (sem senha); nunca commitar")
    ap.add_argument("--template", help="usa este template aberto em vez do lacrado (só no PC)")
    a = ap.parse_args()
    senha = os.environ.get("SENHA_UTRAX_PERFORMANCE", "").strip()
    if not senha:
        sys.exit("ERRO: defina SENHA_UTRAX_PERFORMANCE (secret do repositório).")
    cfg = json.loads(selar.abrir_arquivo("config.json", senha))
    hub = json.loads(selar.abrir_arquivo("dados_hubspot.json", senha))
    template = (Path(a.template).read_bytes() if a.template else selar.abrir_arquivo("trafego.html", senha)).decode("utf-8")

    agora = gerar.agora()
    try:
        campanhas, anuncios, linhas, saldos, imgs = buscar(cfg, agora.date())
    except Exception as e:  # erro de rede traz a URL com o token: no log público vai só o tipo
        sys.exit(f"ERRO: Meta não respondeu ({str(e)[:120] if isinstance(e, RuntimeError) else type(e).__name__}).")

    teste = cfg["produtos_teste"]
    dados = {"gerado_em": agora.isoformat(timespec="minutes"), "hoje": agora.date().isoformat(), "inicio": teste["inicio"],
             "meta_dia": teste.get("meta_qualificados_dia", 1), "campanhas": campanhas, "anuncios": anuncios,
             "linhas": linhas, "saldos": saldos, "imgs": imgs, "hub_em": hub.get("atualizado_em"),
             "hub": {it["id"]: (hub.get("produtos", {}).get(it["id"]) or {}).get("dias") or {} for it in teste["itens"]}}
    # A chave só existe dentro da página criptografada. Sem ela, a página fica com os números desta publicação.
    if (selar.SELADO / "trafego-vivo.json.enc").exists():
        dados["vivo"] = json.loads(selar.abrir_arquivo("trafego-vivo.json", senha))
    html = (template.replace("/*__TOKENS__*/", (gerar.AQUI / "tokens.css").read_text(encoding="utf-8"))
            .replace("/*__LOGO__*/", base64.b64encode((gerar.AQUI / "logo.png").read_bytes()).decode())
            .replace("/*__DADOS__*/{}", json.dumps(dados, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")))
    if "/*__DADOS__*/" in html:
        sys.exit("ERRO: o template não tem o marcador /*__DADOS__*/{} esperado.")
    # Mesma senha e mesma chave de navegador do painel de performance: quem já abriu um abre o outro direto.
    casca = (gerar.CASCA.replace("U·TRAX · Dashboard de performance", "U·TRAX · Tráfego em funil")
             .replace("U·TRAX · Performance", "U·TRAX · Tráfego"))
    saida = Path(a.saida)
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "index.html").write_text(casca.replace("__PAYLOAD__", json.dumps(gerar.criptografar(html, senha))), encoding="utf-8")
    if a.previa:
        Path(a.previa).write_text(html, encoding="utf-8")
    print(f"U-TRAX tráfego gerado ({dados['gerado_em']}): {len(campanhas)} campanhas, {len(anuncios)} anúncios, {len(html)//1024} KB")


if __name__ == "__main__":
    main()

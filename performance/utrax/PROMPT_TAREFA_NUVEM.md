# Tarefa agendada na nuvem do Claude: números do HubSpot da U-TRAX

- **Quando:** todo dia às 06h30 de Brasília, e de novo às 20h30 pela tarefa do relatório do fim do dia,
  que segue estas mesmas instruções e depois passa as contagens das campanhas ao gestor de tráfego.
- **Repositório:** `Carlos-primo/c2pro-dashboards`, com permissão de push na `main`.
- **Conector:** HubSpot (conta 51344730), só leitura.
- **O que acontece depois:** o push de `performance/utrax/selado/dados_hubspot.json.enc` dispara o
  `atualizar.yml` sozinho (gatilho `push` só nesse caminho), que busca a Meta, gera a página e publica em
  `/relatorios/utrax-performance/`. Se a tarefa falhar, a repescagem das 07h41 gera a página com o último
  HubSpot lacrado.

Copie o bloco abaixo como prompt da tarefa.

```
Você atualiza os números do HubSpot do dashboard de performance da U-TRAX no repositório
Carlos-primo/c2pro-dashboards (branch main). O repositório é PÚBLICO e os números são sob NDA:
o arquivo com os números NUNCA entra no Git aberto; só entra lacrado (selado/dados_hubspot.json.enc).

Regras:
- HubSpot só leitura. Só contagens e somas: NUNCA grave nome, e-mail, telefone, empresa ou qualquer dado
  de pessoa. Não use search_crm_objects nem get_crm_objects; só query_crm_data com COUNT e SUM.
- No repositório você só mexe em performance/utrax/selado/dados_hubspot.json.enc. Nenhum outro arquivo,
  nenhum workflow disparado à mão, nenhuma outra branch.
- Não imprima os números na resposta final (o log pode ser lido por outras pessoas): diga só se deu certo.

1. Chame mcp__claude_ai_HubSpot__get_user_details e confira que a conta (portal) é 51344730.
   Se não for, ou se o conector não responder, pare sem escrever nada e termine com o erro.

2. Datas no fuso America/Sao_Paulo:
   HOJE = data de hoje; D7 = HOJE - 6 dias; D30 = HOJE - 30 dias;
   INI = primeiro dia do mês de HOJE; FIM = último dia do mês de HOJE. Formato AAAA-MM-DD.

3. Rode com mcp__claude_ai_HubSpot__query_crm_data (verbosityLevel LOW), trocando as datas:
   a) SELECT hs_pipeline_stage, COUNT(*) FROM LEAD GROUP BY hs_pipeline_stage
   b7) SELECT hs_pipeline_stage, COUNT(*) FROM LEAD WHERE hs_createdate >= 'D7' GROUP BY hs_pipeline_stage
   b30) SELECT hs_pipeline_stage, COUNT(*) FROM LEAD WHERE hs_createdate >= 'D30' GROUP BY hs_pipeline_stage
   bm) SELECT hs_pipeline_stage, COUNT(*) FROM LEAD WHERE hs_createdate >= 'INI' GROUP BY hs_pipeline_stage
   c) SELECT pipeline, dealstage, COUNT(*), SUM(amount_in_home_currency) FROM DEAL GROUP BY pipeline, dealstage
   d) SELECT dealstage, COUNT(*), SUM(amount_in_home_currency) FROM DEAL WHERE dealstage IN ('1367777584','1368002360','1386928015') AND closedate >= 'INI' GROUP BY dealstage
   e) SELECT DATE_TRUNC(closedate, 'MONTH'), COUNT(*), SUM(amount_in_home_currency) FROM DEAL WHERE dealstage IN ('1367777584','1368002360','1386928015') AND closedate >= '2026-07-01' GROUP BY DATE_TRUNC(closedate, 'MONTH')
   f) SELECT dealstage, COUNT(*) FROM DEAL WHERE pipeline = '903904820' AND createdate >= 'INI' GROUP BY dealstage
   g) SELECT pipeline, dealstage, COUNT(*), SUM(amount_in_home_currency) FROM DEAL WHERE hs_is_closed = 'false' AND closedate >= 'INI' AND closedate <= 'FIM' GROUP BY pipeline, dealstage
   h) SELECT pipeline, dealstage, COUNT(*), SUM(amount_in_home_currency) FROM DEAL WHERE dealstage IN ('1367777584','1368002360','1386928015') AND closedate >= 'INI' AND closedate <= 'FIM' GROUP BY pipeline, dealstage
   i) SELECT pipeline, dealstage, COUNT(*), SUM(amount_in_home_currency) FROM DEAL WHERE hs_is_closed = 'false' GROUP BY pipeline, dealstage
   j) SELECT DATE_TRUNC(closedate, 'MONTH'), COUNT(*), SUM(amount_in_home_currency) FROM DEAL WHERE hs_is_closed = 'false' AND closedate >= '2026-01-01' GROUP BY DATE_TRUNC(closedate, 'MONTH')
   Campanhas de janeiro (a data 2027-01-02 é fixa; no máximo 2 dimensões por GROUP BY):
   k1) SELECT origem_do_lead, DATE_TRUNC(hs_createdate, 'DAY'), COUNT(*) FROM LEAD WHERE hs_createdate >= '2027-01-02' AND origem_do_lead IN ('lp-imersoes-checkout','planejamento-2027-utrax','lp-metodo-3x3-checkout') GROUP BY origem_do_lead, DATE_TRUNC(hs_createdate, 'DAY')
   k2) SELECT origem_do_lead, DATE_TRUNC(hs_createdate, 'DAY'), COUNT(*) FROM LEAD WHERE hs_createdate >= '2027-01-02' AND origem_do_lead IN ('lp-imersoes-checkout','planejamento-2027-utrax','lp-metodo-3x3-checkout') AND hs_lead_name LIKE '%teste%' GROUP BY origem_do_lead, DATE_TRUNC(hs_createdate, 'DAY')
   k3) SELECT origem_do_lead, DATE_TRUNC(hs_v2_date_entered_qualified_stage_id_233247981, 'DAY'), COUNT(*) FROM LEAD WHERE hs_createdate >= '2027-01-02' AND origem_do_lead IN ('lp-imersoes-checkout','planejamento-2027-utrax','lp-metodo-3x3-checkout') AND hs_v2_date_entered_qualified_stage_id_233247981 >= '2027-01-02' AND hs_pipeline_stage != 'unqualified-stage-id' GROUP BY origem_do_lead, DATE_TRUNC(hs_v2_date_entered_qualified_stage_id_233247981, 'DAY')
   k4) SELECT origem_do_lead, DATE_TRUNC(hs_v2_date_entered_qualified_stage_id_233247981, 'DAY'), COUNT(*) FROM LEAD WHERE hs_createdate >= '2027-01-02' AND origem_do_lead IN ('lp-imersoes-checkout','planejamento-2027-utrax','lp-metodo-3x3-checkout') AND hs_v2_date_entered_qualified_stage_id_233247981 >= '2027-01-02' AND hs_pipeline_stage != 'unqualified-stage-id' AND hs_lead_name LIKE '%teste%' GROUP BY origem_do_lead, DATE_TRUNC(hs_v2_date_entered_qualified_stage_id_233247981, 'DAY')
   m7, m30, mm) SELECT hs_pipeline_stage, COUNT(*) FROM LEAD WHERE hs_v2_date_entered_qualified_stage_id_233247981 >= 'D7' GROUP BY hs_pipeline_stage   (e de novo com D30 e com INI)
   "Dataset is empty" nessas consultas quer dizer zero, não é erro.

4. Monte o arquivo /tmp/utrax/dados_hubspot.json (FORA do repositório) seguindo EXATAMENTE a estrutura de
   performance/utrax/dados_hubspot.modelo.json (mesmas chaves, mesma ordem, mesmos tipos), sem a chave "_modelo":
   - atualizado_em: data e hora de agora, ISO com fuso, ex. "2027-01-05T06:31:00-03:00"
   - fonte, etapas_leads, consultas: copie do modelo, sem mudar
   - periodos: "7d" {rotulo "Últimos 7 dias", since D7, until HOJE}; "30d" {rotulo "Últimos 30 dias", since D30,
     until HOJE}; "mes" {rotulo "<Mês por extenso com inicial maiúscula> (mês atual)", since INI, until HOJE}
   - leads_total: resultado (a). Chave = id da etapa (new-stage-id, attempting-stage-id, connected-stage-id,
     1385891443, qualified-stage-id, unqualified-stage-id). Se o resultado trouxer "Nome (id)", use o id.
     Etapa que não veio = 0. Números inteiros.
   - leads_criados_no_periodo: {"7d": (b7), "30d": (b30), "mes": (bm)}, mesmas chaves e regra.
   - negocios_por_etapa: (c), uma linha por pipeline e etapa com contagem > 0:
     {"pipeline", "etapa", "qtd", "valor"}. pipeline escrito "A · Perpétuo Digital", "B · Vendas High-Touch" ou
     "C · Dental Strategy Summit (DSS)" (o pipeline 903904820 é o B); etapa = nome da etapa sem o id;
     valor = soma em reais (número, 2 casas; vazio = 0).
   - receita_mes_atual: {"mes": "AAAA-MM" de HOJE, "rotulo": "<mês minúsculo>/AA" (ex. "janeiro/27"),
     "vendas": soma das contagens de (d), "valor": soma dos valores de (d), "regra": copie do modelo}
   - receita_por_mes: (e), uma linha por mês de 2026-07 até o mês de HOJE, em ordem:
     {"mes": "AAAA-MM", "vendas", "valor"}; mês sem venda = 0 e 0.
   - funil_mes_atual: {"mes": "AAAA-MM", "vendas": receita_mes_atual.vendas, "reunioes": soma das contagens de (f),
     "qualificados": leads_criados_no_periodo.mes["qualified-stage-id"],
     "regra_reunioes": "Negócios do Pipeline B (High-Touch) criados no mês: <n> em <etapa>, <n> em <etapa>. É a melhor
     aproximação de reuniões que o CRM dá hoje." (com os números de (f)),
     "regra_qualificados": copie do modelo}
   - oportunidades_mes: {"mes", "rotulo" (iguais aos de receita_mes_atual), "regra_aberto" e "regra_fechado"
     (copie do modelo), "aberto_no_mes": (g), "fechado_no_mes": (h) só linhas com contagem > 0,
     "aberto_total": (i) só linhas com contagem > 0 (as três listas no formato de negocios_por_etapa),
     "aberto_sem_data": {"qtd": total de contagens de (i) - total de (j), "valor": soma de valores de (i) - soma de (j),
     "regra": copie do modelo}}
   - produtos: "since" e "regra" copiados do modelo; origem lp-imersoes-checkout = imersao,
     planejamento-2027-utrax = planejamento, lp-metodo-3x3-checkout = metodo3x3. Por produto e por dia:
     leads = k1 - k2, qualificados = k3 - k4. "dias" só com os dias em que algum dos dois é maior que 0;
     "leads" e "qualificados" do produto = soma dos dias. Sem nada: 0, 0 e dias {}.
   - qualificados_marcados_no_periodo: {"7d": (m7), "30d": (m30), "mes": (mm)}, somando todas as etapas menos
     unqualified-stage-id.

5. Confira antes de lacrar:
   - python -c "import json; json.load(open('/tmp/utrax/dados_hubspot.json', encoding='utf-8'))" passa;
   - nenhum valor tem "@", telefone ou nome de pessoa (só nomes de etapa e pipeline);
   - leads_total soma igual ao total de (a); receita_mes_atual.valor igual à soma de (d).

6. Lacre e publique (na raiz do repositório):
   pip install -q cryptography   (se ainda não tiver)
   git checkout main && git pull --rebase origin main
   python performance/utrax/selar.py selar /tmp/utrax/dados_hubspot.json
   git status --porcelain   -> só pode aparecer performance/utrax/selado/dados_hubspot.json.enc
   git add performance/utrax/selado/dados_hubspot.json.enc
   git commit -m "dados HubSpot U-TRAX <HOJE>"
   git push origin main
   Se o push for recusado: git pull --rebase origin main e push de novo, uma vez só.
   No fim: rm -rf /tmp/utrax

7. Resposta final: "ok, dados de <HOJE> lacrados e enviados" ou o erro. Sem números.
```

## Por que lacrado e não `dados_hubspot.json` aberto

O `c2pro-dashboards` é público (o GitHub Pages grátis exige). Receita, pipeline e leads da U-TRAX
abertos no repositório ficariam visíveis para qualquer pessoa, fora da senha da página. O `selar.py`
lacra com a chave pública (`chave_publica.txt`), que não abre nada; só o workflow, com o secret
`SENHA_UTRAX_PERFORMANCE`, abre. A tarefa da nuvem não precisa de nenhum segredo.

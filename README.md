# Dashboards C2Pro

Dashboards de distribuição (Meta Ads) que puxam os dados direto da API da Meta, sem IA no meio.
Atualizam sozinhos todo dia às 2h (Brasília) pelo GitHub Actions e ficam publicados no GitHub Pages,
cada cliente num link fixo:

```
https://carlos-primo.github.io/c2pro-dashboards/<cliente>/
```

| Cliente | Link |
|---|---|
| C2Pro | https://carlos-primo.github.io/c2pro-dashboards/c2pro/ |
| Evaldit Rafaela | https://carlos-primo.github.io/c2pro-dashboards/evaldit-rafaela-ibama/ |
| Amanda Elia Advogada (período fixo: 22/12/2025 a 18/02/2026) | https://carlos-primo.github.io/c2pro-dashboards/amanda-elia/ |
| Ingrid Villarraso (acompanhamento: todas as campanhas; hoje, 3, 7, 14 e 30 dias) | https://carlos-primo.github.io/c2pro-dashboards/ingrid-villarraso/ |

## O que cada dashboard de distribuição mostra

- **Custo de visualização:** custo por view (3s), por view de 25%, 50% e 75%, custo por engajamento
- **Atenção e retenção:** hook rate, retenção, tempo médio assistido, custo por ThruPlay e curva de retenção
- **Entrega:** investimento, alcance, impressões, frequência, CPM
- **Dia a dia:** views de 3s e hook rate nos últimos 30 dias
- **Campanhas:** tabela com as métricas de distribuição por campanha
- **Criativos:** ranking ordenável (custo por view, hook rate, retenção, custo por engajamento), com link pro post no Instagram e prévia do anúncio

Últimos 7 ou 30 dias (botão no topo), comparados com o período anterior. O dia de hoje não entra.

**Regra fixa:** só entram campanhas com `DISTRIBUICAO` no nome. O filtro está no código (`FILTRO` em `gerar.py`), não é configurável, e o gerador aborta se algum dado fugir da regra.

**Definições:** hook rate = views de 3s ÷ impressões. Retenção = ThruPlays ÷ views de 3s.

## Acompanhamento de todas as campanhas no link de distribuição

Com `"modelo": "acompanhamento"` no `clientes/<slug>/config.json` (hoje: Ingrid Villarraso, desde 18/11/2026), o link de
distribuição vira o dashboard de acompanhamento do `gerar_funis.py`: todas as campanhas da conta, ativas e pausadas que
gastaram no período, uma aba por funil (`abas` no config), criativos filtráveis por campanha e as métricas do objetivo de
cada uma (cliques no link do grupo, conversas, ThruPlays com hook rate e retenção). Período `0` = "Hoje" (parcial).
A Ingrid roda também às 9h, 12h, 15h, 18h e 21h para o "Hoje" ficar atual.

## Contatos e distribuição no mesmo link

Com `"modelo": "contatos_distribuicao"` no `clientes/<slug>/config.json`, o dashboard ganha duas abas
(hoje: Ingrid Villarraso). Cada aba é o dashboard aprovado do seu tipo, com as métricas do objetivo dela:

- **Contatos:** só campanhas com `CONTATOS` no nome (filtro fixo em `gerar_contatos_distribuicao.py`). Mesmas regras
  do dashboard de contatos: conversas iniciadas, criativos ranqueados por contatos, engajamento e vídeo, funil
  impressões > cliques > contatos. Sem investimento, custo ou comparação.
- **Distribuição:** só campanhas com `DISTRIBUICAO` no nome, igual ao dashboard de distribuição (custos por view,
  hook rate, retenção, entrega, dia a dia, campanhas e criativos).

Roda junto com a distribuição (2h). Rodar no PC: `python gerar.py <slug>`. Sem senha nesse modelo.

## Dashboards de vendas

Mesma lógica, para campanhas com `VENDAS` no nome (filtro fixo em `FILTRO` no `gerar_vendas.py`).
Cada cliente é uma pasta `vendas/<slug>/config.json` e o link fica:

```
https://carlos-primo.github.io/c2pro-dashboards/vendas/<cliente>/
```

| Cliente | Link |
|---|---|
| Ordus System (acompanhamento: todas as campanhas, por funil; ontem, 3, 7, 14 e 30 dias) | https://carlos-primo.github.io/c2pro-dashboards/vendas/ordus/ |
| Vita Hair (Débora Maciel): dashboard único desde 24/11/2026, com abas Aula Raiz da Queda (captação, desde 14/12/2026), Teste EletroFísico, Cabelo de Princesa, Perpétuo e Caminhada Juntas; leads, vendas reais da Hotmart por aba e por produto. A Black saiu em 14/12/2026 (`excluir` no config; o config antigo está no histórico do Git) | https://carlos-primo.github.io/c2pro-dashboards/vendas/vita-hair/ |
| Rocha Mazzo Advogados (Raio-X da MP 1.376) | https://carlos-primo.github.io/c2pro-dashboards/vendas/rocha-mazzo/ |
| BJJ Protech (tráfego completo: abas por tipo, Google e distribuição; com senha) | https://carlos-primo.github.io/c2pro-dashboards/vendas/bjj-protech/ |
| Wescley Lima (perpétuo: funil VSL, vendas reais da Kiwify; ontem, 3, 7, 14, 30 dias e este mês) | https://carlos-primo.github.io/c2pro-dashboards/vendas/wescley/ |
| Rafaela Evaldt: dashboard único desde 25/11/2026, com abas Black e Distribuição; ontem, 3, 7, 30 dias e este mês; faturamento do pixel. Desde 01/12/2026, quadro fixo "Resultado final da Black" (`resultado_final`: vendas reais da Hotmart pela planilha do webhook, 12 a 30/11) | https://carlos-primo.github.io/c2pro-dashboards/vendas/rafaela-evaldt/ |

- **Resumo:** custo por compra, compras, investimento, faturamento, ROAS e ticket médio
- **Funil visual:** impressões (CPM) > cliques no link (CTR, CPC) > visitas à página (connect rate, custo por visita) > checkouts (página para checkout, custo por checkout) > compras (checkout para compra, custo por compra), com variação em pontos percentuais e alerta na etapa que mais caiu
- **Entrega, dia a dia, campanhas e criativos** com o funil de cada um

Ontem, últimos 3, 7 ou 30 dias, comparados com o período anterior. Compras e faturamento são os registrados pelo pixel.
Pelo Claude Code: skill `c2pro-dashboard-vendas`. Rodar no PC: `python gerar_vendas.py [slug]` e abrir `site/vendas/<slug>/index.html`.
Senha opcional: secret `SENHA_VENDAS_<SLUG>` no passo "Gerar dashboards de vendas" do workflow.

Exceções por cliente no `config.json`, só com pedido do Carlos (hoje só a Rocha Mazzo): `filtros_extra` (aceita outro
trecho no nome além de VENDAS, ex. `LOWTICKET`), `desde` (período a mais, de uma data até ontem) e `hotmart` (vendas
reais da Hotmart comparadas com as compras do pixel, com custo por venda e ROAS reais; credencial nos secrets
`HOTMART_<SLUG>_CLIENT_ID` e `_CLIENT_SECRET`). O mesmo quadro sai da Kiwify com `kiwify` no config (`produtos` e `excluir_planos`, valor líquido; secrets `KIWIFY_<SLUG>_CLIENT_ID`, `_CLIENT_SECRET` e `_ACCOUNT_ID`, ver `gerar_kiwify.py`). `periodos_extra` acrescenta períodos (ex. `[14]`). `faturamento_real` com `"fonte": "Asaas"` traz o que entrou
no Asaas em cada período (assinatura, parcelada, avulsa e líquido), pela chave no secret `ASAAS_<SLUG>_API_KEY`
(`gerar_asaas.py`; hoje só a BJJ Protech).

**Visão completa de tráfego** (BJJ Protech, só com pedido do Carlos): `mes_atual` (período "Este mês"), `frentes`
(resultado por frente, pelo nome da campanha e do conjunto), `destinos` (qual página vende mais: LP x site), `atletas`
(cursos de coprodução por atleta, 90 dias, com a sobra depois do repasse), `google` (seção Google Ads separada, só
campanhas com VENDAS), `regua_roas`, `faturamento_real`, `paginas` (abas Geral + uma por tipo de campanha, mais a
aba Google) e `distribuicao` (aba com o dashboard de distribuição da mesma conta, na mesma senha). Detalhes no topo do `gerar_vendas.py` e na skill
`c2pro-dashboard-vendas`. Com Google, o workflow precisa das variáveis `GOOGLE_ADS_*` no passo de vendas.

## Dashboards de acompanhamento por funil

Todas as campanhas da conta, uma aba por funil (`gerar_funis.py`, detalhes no topo do arquivo). Cada um é uma pasta
`funis/<slug>/config.json` e o link fica `https://carlos-primo.github.io/c2pro-dashboards/funis/<slug>/`.
Roda às 3h (Brasília), junto com vendas. Senha: secret `SENHA_FUNIS_<SLUG>` no passo "Gerar dashboards por funil".

| Cliente | Link |
|---|---|
| U-TRAX (IDK, consultoria): as 2 contas, idade, gênero, posicionamento e alerta de idade dos conjuntos ativos; com senha | https://carlos-primo.github.io/c2pro-dashboards/funis/utrax/ |
| Krav Maga ABC (Mário): Meta, Google e funil real no WhatsApp; com senha | https://carlos-primo.github.io/c2pro-dashboards/funis/krav-maga-abc/ |

Opcionais do Krav Maga ABC (27/12/2026): `google_resultado`, `resultados`, `ignorar_eventos`, `fuso_exibicao` e o arquivo
`rastreio.json` (conversas reais e entradas no grupo, do C2 Rastreio, só contagens, atualizado à mão). Também roda às 9h, 12h,
15h, 18h e 21h, por causa do período "Hoje".

Opcionais do config usados na U-TRAX (24/11/2026): `contas` (várias contas de anúncio num link só, cada campanha mostra a
conta), `quebras` (idade, gênero e posicionamento em cada aba e na visão geral, mais o quadro "Idade dos conjuntos
ativos", que fica vermelho com idade aberta até 65+ ou Advantage+ de público ligado e amarelo acima de `idade_maxima`).
`gargalos` (27/11/2026): o funil de cada aba vira o funil com gargalos. Cada taxa de passagem abaixo da referência
(CTR 1%, carregamento 70%, página para lead 20%, formulário da Meta 25%, clique para conversa 40%, página para checkout
5%, checkout para compra 25%, hook rate 25%, retenção 25%) fica em vermelho, a pior vira o "principal gargalo" com a dica
do que olhar, e a visão geral ganha o quadro "Gargalos por funil". Para trocar referências: `{"ctr": 1.2, ...}` no lugar
de `true`. Etapa com menos de 30 pessoas na entrada não conta.

## Dashboards da Black Friday

Campanhas com `BLACK` no nome (filtro no config), separadas por conta de anuncio. Resultado principal: lead, com compras do pixel como secundario.
Cada cliente e uma pasta `black/<slug>/config.json` com a lista de `contas`, e o link fica:

```
https://carlos-primo.github.io/c2pro-dashboards/black/<cliente>/
```

| Cliente | Contas | Link |
|---|---|---|
| Wescley Lima | Camila e Revenda (C.Ad2) | https://carlos-primo.github.io/c2pro-dashboards/black/wescley/ |

Abas por conta + "Todas as contas" (alcance nao soma entre contas). Com o campo `google` no config (`{"customer_id": "...", "nome": "..."}`), ganha a aba Google Ads, separada da Meta e com o mesmo filtro: campanhas, anuncios (titulos, descricoes, destino), pesquisas que converteram e dia a dia. Wescley: conta Google da Camila, 732-120-2082. Reaproveita o `gerar_vendas.py`. Rodar no PC: `python gerar_black.py [slug]`. Com o campo `hotmart` no config (Wescley, desde 23/11/2026): vendas reais da Hotmart dos anúncios (UTM com o nome da campanha BLACK), por campanha e anúncio, com custo por venda e ROAS reais, e a meta de faturamento do mês (`meta`). Secrets `HOTMART_<SLUG>_CLIENT_ID` e `_CLIENT_SECRET` no passo da Black.
Senha opcional: secret `SENHA_BLACK_<SLUG>` no passo "Gerar dashboards da Black" do workflow.

A Black da Vita Hair (Débora) entrou no dashboard de vendas dela em 24/11/2026; o link `black/vita-hair/` redireciona pra lá (`redirecionar/`).

O lançamento LP05 da Rafaela acabou; desde 25/11/2026 o link `lancamento/rafaela-lp05/` redireciona pro dashboard único dela (`vendas/rafaela-evaldt/`). O config do LP05 está no histórico do Git, se precisar voltar.

**Origem dos leads (pago x orgânico)**, com `origem_leads` no config (Wescley pode usar; a Vita Hair usa no `vendas/vita-hair`, com o resumo em `vendas/vita-hair/origem.json`): aba que lê a planilha de captura
de UTM da página e separa os leads em **tráfego pago** (UTM de anúncio da Meta: source ig/fb/an, campanhas C2PRO) e
**orgânico** (bio do Instagram, WhatsApp, e-mail da RD Station), além de **não traqueado** (cadastro sem UTM nenhuma). Mostra pago x orgânico nos mesmos períodos da
aba Meta, dia a dia empilhado, os canais, os anúncios que trouxeram lead pago e o custo por lead pago real (investimento
Meta ÷ leads pagos da planilha). Todo cadastro conta, como no gerenciador (inclusive os que chegaram com a UTM mas
e-mail "null"); só os testes ficam de fora, e "pessoas diferentes" aparece à parte. O quadro "Gerenciador x planilha"
mostra os leads da Meta separados em clique (7 dias) e só visualização (1 dia), que a planilha conta como orgânico. Link direto: `.../black/<slug>/#origem`.
Se a planilha estiver como "qualquer pessoa com o link pode ver", é lida a cada atualização. Se não, usa o resumo salvo em
`black/<slug>/origem.json` (só contagens, sem e-mail, nome ou telefone). Pra atualizar o resumo: baixar a planilha em CSV e
rodar `python origem_leads.py <slug> arquivo.csv`, depois dar push. Regras em `origem_leads.py`.

## Dashboards de leads

Avaliação de leads: só volume, sem investimento, custo ou comparação com período anterior (nada disso vai pro payload).
Entram todas as campanhas da conta. Cada cliente é uma pasta `leads/<slug>/config.json` e o link fica:

```
https://carlos-primo.github.io/c2pro-dashboards/leads/<cliente>/
```

| Cliente | Link |
|---|---|
| Atento Corretora | https://carlos-primo.github.io/c2pro-dashboards/leads/atento/ |
| Paty Clar | https://carlos-primo.github.io/c2pro-dashboards/leads/paty-clar/ |
| Krav Maga Ipiranga | https://carlos-primo.github.io/c2pro-dashboards/leads/krav-maga-ipiranga/ |
| Krav Maga Tatuapé | https://carlos-primo.github.io/c2pro-dashboards/leads/krav-maga-tatuape/ |
| Krav Maga ABC | https://carlos-primo.github.io/c2pro-dashboards/leads/krav-maga-abc/ |
| Rocha Mazzo Advogados | https://carlos-primo.github.io/c2pro-dashboards/leads/rocha-mazzo/ |
| Acesso Contábil Empresarial (Prof. Osvaldo): com custos desde 04/12/2026 (ontem, 3, 7, 14, 30 dias, este mês e mês passado) | https://carlos-primo.github.io/c2pro-dashboards/leads/acesso-contabil/ |

- **Resumo:** leads no período e quantos criativos geraram lead
- **Criativos que mais geraram leads:** ranking por quantidade de leads, cada criativo somado em todos os públicos em que rodou, com link pro Instagram e prévia
- **Funil geral:** impressões > cliques no link (CTR) > visitas à página, quando houver > leads (conversão em lead)

Filtro de período: últimos 7 e 30 dias. Leads são os que a Meta registrou (formulário ou pixel).

Exceção, só com pedido do Carlos (hoje só a Acesso Contábil): `"custos": true` mostra as métricas principais (resultado,
custo por resultado, valor usado, leads qualificados e custo por qualificado, CPM, CTR, CPC), valor e custo por lead em
cada criativo e a seção "Campanhas e públicos" (cada campanha com os conjuntos e a descrição do público: personalizado,
interesses, Advantage+, local e idade). `periodos` troca os botões (ex. `[1, 3, 7, 14, 30, "mes", "mes_passado"]`;
30 é obrigatório) e `periodo_inicial` escolhe o que abre primeiro.
Rodar no PC: `python gerar_leads.py [slug]` e abrir `site/leads/<slug>/index.html`.
Senha opcional: secret `SENHA_LEADS_<SLUG>` no passo "Gerar dashboards de leads" do workflow.

## Dashboards de lançamento (captação de lançamento pago)

Para a captação de um lançamento pago (venda de ingresso). Entram só campanhas com `CAPTACAO` **e** o código
do lançamento no nome (ex: `LP05`). `CAPTACAO` é o padrão do `gerar_lancamento.py`; o código vem do config.
Quando o cliente nomeia as campanhas de outro jeito, o config troca `CAPTACAO` por outro termo em `filtro_campanha`
(ex: o Athila usa `ICP` em todas as campanhas de ingresso).
Cada lançamento é uma pasta `lancamento/<slug>/config.json` e o link fica:

```
https://carlos-primo.github.io/c2pro-dashboards/lancamento/<slug>/
```

| Cliente | Lançamento | Link |
|---|---|---|
| Rafaela Evaldt | LP05 (02/10/2026; encerrado, o link redireciona pro `vendas/rafaela-evaldt/` desde 25/11/2026) | https://carlos-primo.github.io/c2pro-dashboards/lancamento/rafaela-lp05/ |
| AgroFácil (Athila) | Imersão Consultor Pecuário, campanhas ICP (22/09 a 17/10/2026) | https://carlos-primo.github.io/c2pro-dashboards/lancamento/agrofacil-athila/ |

- **Captação:** custo por ingresso, ingressos, investimento, faturamento, ROAS, ticket médio, o funil de vendas
  (impressões > cliques > visitas > checkouts > ingressos), entrega, dia a dia desde o início (ingressos, checkouts e
  custo por ingresso de cada dia, com a média do lançamento), tabelas de campanhas
  e públicos (clicáveis) e ranking de criativos (cada criativo somado em todos os públicos)
- **Funil filtrado:** escolhe campanha, público e/ou criativo (combináveis) e vê o funil, os números e os ingressos
  por dia só daquilo, com tabela pra comparar lado a lado. Link direto: `.../lancamento/<slug>/#filtro`
- **Distribuição** (com `"distribuicao": true` no config): as métricas do dashboard de distribuição (só campanhas
  `DISTRIBUICAO`) nos mesmos períodos do lançamento. Link direto: `.../#distribuicao`
- **Geral** (com `vendas_reais` no config): tudo que a conta investiu no período, campanha por campanha (captação,
  distribuição e outras), contra os ingressos vendidos da planilha. Link direto: `.../#geral`

**Vendas reais** (`vendas_reais` no config): o total de ingressos do funil vem de `lancamento/<slug>/vendas.json`
(contagem por dia tirada da planilha de vendas do cliente, sem e-mail nem telefone, porque o repositório é público), e o
faturamento passa a ser ingressos × `ticket_liquido` (bruto = ingressos × `preco`). ROAS = faturamento líquido ÷
investimento. Por campanha, público e criativo continua o pixel (só ele sabe de onde veio cada venda). Dias depois do
`ate` do `vendas.json` usam o pixel até a planilha ser atualizada (o dashboard avisa). Pra atualizar: contar de novo os
e-mails únicos da planilha, regravar o `vendas.json` e dar push.

Períodos: ontem, últimos 3 e 7 dias e "lançamento todo" (do `inicio` até ontem). Só compara com o período anterior
quando ele cabe dentro do lançamento. Cadastros (lead) aparecem à parte, fora do funil.

config.json: `nome`, `subtitulo`, `conta_anuncio`, `lancamento` (código no nome das campanhas), `inicio` (AAAA-MM-DD),
`criativos_gasto_minimo`, `fim` opcional (quando a captação acabar), `filtro_campanha` opcional e `apelidos` opcional
(`{"NOME_NO_GERENCIADOR": "nome que o cliente entende"}` para públicos e campanhas), `vendas_reais` opcional
(`{"arquivo": "vendas.json", "ticket_liquido": 102.93, "preco": 117}`) e `distribuicao` opcional (`true`).
Rodar no PC: `python gerar_lancamento.py [slug]` e abrir `site/lancamento/<slug>/index.html`.
Senha opcional: secret `SENHA_LANCAMENTO_<SLUG>` no passo "Gerar dashboards de lançamento" do workflow.

## Adicionar um cliente

Pelo Claude Code, no workspace da agência: skill `c2pro-dashboard-distribuicao` (é só dizer o nome do cliente). Manualmente:

1. Criar `clientes/<slug>/config.json` (copiar o da C2Pro e trocar):
   - `nome`, `subtitulo`
   - `conta_anuncio`: `act_...` do cliente
   - `criativos_gasto_minimo`: gasto mínimo pro anúncio aparecer no ranking
2. Commit e push. O link fica `https://carlos-primo.github.io/c2pro-dashboards/<slug>/`
3. Pra rodar na hora: aba Actions > Atualizar dashboards > Run workflow

O token da Meta precisa ter acesso à conta de anúncio do cliente.

Senha opcional por cliente: criar o secret `SENHA_<SLUG>` (ex: `SENHA_CLIENTE_X`) e adicioná-lo no bloco `env` do passo "Gerar dashboards" em `.github/workflows/atualizar.yml`.

## Rodar no PC (teste)

```bash
pip install -r requirements.txt
python gerar.py          # todos os clientes
python gerar.py c2pro    # só um
```

Abre `site/<slug>/index.html` no navegador. Localmente o token vem do `.env` da skill meta-ads do workspace `Claude Code` ao lado.

## Token da Meta

Fica no secret `META_ADS_TOKEN` (ninguém vê, nem em repositório público). Token de usuário expira em cerca
de 60 dias. Pra não precisar trocar, use um token de **System User** do Business Manager (não expira).

## Privacidade

O repositório é público (o código não tem nenhum segredo). Os dados só existem na página publicada,
que qualquer pessoa com o link consegue abrir. A página raiz fica em branco e não lista os clientes,
e as páginas pedem para não serem indexadas pelo Google.

## Planejamentos

Páginas estáticas de planejamento estratégico de cliente (não puxam dados, não são dashboards de acompanhamento).
Cada uma fica em `planejamento/<cliente>/index.html` e o workflow só copia a pasta pro site:

```
https://carlos-primo.github.io/c2pro-dashboards/planejamento/<cliente>/
```

| Cliente | Link |
|---|---|
| Mariana Groth (Growth Compliance) | https://carlos-primo.github.io/c2pro-dashboards/planejamento/mariana-groth/ |
| Bárbara Nunes (consultoria) | https://carlos-primo.github.io/c2pro-dashboards/planejamento/barbara-nunes/ |
| Rodrigo Goedert (BJJ Protech) · Janeiro 2027 | https://carlos-primo.github.io/c2pro-dashboards/planejamento/rodrigo-goedert-janeiro-2027/ |

## Relatórios

Relatórios fechados de um período (não atualizam sozinhos). Os dados ficam dentro do próprio HTML, em
`relatorios/<cliente>/index.html`, e o workflow só copia a pasta pro site:

```
https://carlos-primo.github.io/c2pro-dashboards/relatorios/<cliente>/
```

| Cliente | Relatório | Link |
|---|---|---|
| Todos Arquitetura | Vendas de ingressos (captação 27/08 a 15/09/2026) | https://carlos-primo.github.io/c2pro-dashboards/relatorios/todos-arquitetura/ |
| BJJ Protech | Análise do fim de semana de queda (10 e 11/10/2026) | https://carlos-primo.github.io/c2pro-dashboards/relatorios/bjj-protech-fim-de-semana/ |
| Ana Paula Lima | Passagem de bastão para a Jessica (28/10/2026; com senha, conteúdo criptografado) | https://carlos-primo.github.io/c2pro-dashboards/relatorios/ana-paula-lima-passagem-de-bastao/ |
| Rodrigo Goedert (BJJ Protech) | Passagem de bastão para a Jessica (02/11/2026; com senha, conteúdo criptografado) | https://carlos-primo.github.io/c2pro-dashboards/relatorios/rodrigo-goedert-passagem-de-bastao/ |
| U-TRAX e IDK B2B | Passagem de bastão para a Jessica e o Márcio (15/12/2026; com senha, conteúdo criptografado) | https://carlos-primo.github.io/c2pro-dashboards/relatorios/idk-brasil-passagem-de-bastao/ |
| Layla Souza (Nutryin) | Passagem de bastão para a Jessica (21/12/2026; com senha, conteúdo criptografado) | https://carlos-primo.github.io/c2pro-dashboards/relatorios/layla-souza-passagem-de-bastao/ |
| Grupo do Bastidores | Resumo do encontro "IA nos bastidores dos lançamentos" (21/11/2026; com senha, conteúdo criptografado) | https://carlos-primo.github.io/c2pro-dashboards/relatorios/bastidores-ia-lancamentos/ |
| Evaldt | Novos posts para anúncio, página de aprovação (26/12/2026; com senha, conteúdo criptografado) | https://carlos-primo.github.io/c2pro-dashboards/relatorios/evaldt-novos-posts/ |

## Apresentações

Slides estáticos da C2Pro (pitch, palestra). Cada um fica em `apresentacoes/<nome>/index.html`, com as
imagens em `img/`, e o workflow só copia a pasta pro site. Setas ou toque pra navegar, `F` tela cheia,
`N` mostra o roteiro (ou `?roteiro` no link).

| Apresentação | Link |
|---|---|
| Pitch Dobre seus Lucros com IA (Universo Subido + Viver de IA) | https://carlos-primo.github.io/c2pro-dashboards/apresentacoes/dobre-seus-lucros-com-ia/ |
| Debriefing EARQ Mind, 1º lançamento (com senha, conteúdo criptografado) | https://carlos-primo.github.io/c2pro-dashboards/apresentacoes/earq-debriefing-l01/ |
| Resultados Atento, 13 a 22/10/2026 (com senha, conteúdo criptografado) | https://carlos-primo.github.io/c2pro-dashboards/apresentacoes/atento-resultados-out26/ |
| Histórico e Black, Débora Maciel, 29/10/2026 (com senha, conteúdo criptografado) | https://carlos-primo.github.io/c2pro-dashboards/apresentacoes/debora-historico-black/ |
| Estratégia de novembro, BJJ Protech (Rodrigo Goedert), 02/11/2026 (com senha, conteúdo criptografado) | https://carlos-primo.github.io/c2pro-dashboards/apresentacoes/bjj-protech-estrategia-nov26/ |
| Call quinzenal, BJJ Protech (Rodrigo Goedert), 13/11/2026 (com senha, conteúdo criptografado) | https://carlos-primo.github.io/c2pro-dashboards/apresentacoes/bjj-protech-quinzenal-13nov/ |
| Call de 18/12/2026, BJJ Protech (Rodrigo Goedert): meta de dezembro, oferta de virada e janeiro (com senha, conteúdo criptografado) | https://carlos-primo.github.io/c2pro-dashboards/apresentacoes/bjj-protech-call-18dez/ |

## Dashboards do Google Ads

Contatos (conversões do Google, como clique no WhatsApp), custo por contato, taxa de conversão, contatos por dia, campanhas e termos de pesquisa (que converteram, que gastaram sem converter e temas da Performance Max). Últimos 7 ou 30 dias, comparados com o período anterior.
Cada cliente é uma pasta `google/<slug>/config.json` (`nome`, `subtitulo`, `customer_id`) e o link fica `https://carlos-primo.github.io/c2pro-dashboards/google/<slug>/`.
Atualiza todo dia às 4h (Brasília). Precisa dos secrets `GOOGLE_ADS_CLIENT_ID`, `GOOGLE_ADS_CLIENT_SECRET`, `GOOGLE_ADS_REFRESH_TOKEN` e `GOOGLE_ADS_LOGIN_CUSTOMER_ID`. Rodar no PC: `python gerar_google.py [slug]` com essas variáveis no ambiente.

| Cliente | Link |
|---|---|
| Luke Garcia | https://carlos-primo.github.io/c2pro-dashboards/google/luke-garcia/ |

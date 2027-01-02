# U-TRAX (IDK) · Dashboard de performance

Publicado em `https://carlos-primo.github.io/c2pro-dashboards/relatorios/utrax-performance/` (com senha).
Fonte de trabalho (edição): `Claude Code/clientes/idk-brasil/dashboard-performance/` no PC do Carlos.

**Este repositório é público e os números da U-TRAX são sob NDA.** Nada do dashboard fica aberto aqui:
template, config, tarefas, jornada e HubSpot ficam lacrados em `selado/*.enc` (ver `selar.py`).
Só a senha da página (secret `SENHA_UTRAX_PERFORMANCE`) abre. Arquivo `.json` ou `index.html` aberto
nesta pasta está no `.gitignore` de propósito.

## Como roda (sem o PC do Carlos)

1. **06h30** · tarefa agendada na nuvem do Claude lê o HubSpot pelo conector, lacra e dá push em
   `selado/dados_hubspot.json.enc` (prompt em `PROMPT_TAREFA_NUVEM.md`).
2. **O push dispara o `atualizar.yml`** só para este dashboard: `gerar.py` abre os lacres com a senha, busca a
   Meta com `META_ADS_TOKEN`, monta a página, criptografa com a mesma senha e grava em
   `site/relatorios/utrax-performance/` (passa por cima da cópia estática de `relatorios/utrax-performance/`).
3. **Repescagem 07h41, 10h41 e 13h41** · se a página não foi gerada hoje (`gerado.txt`), gera com o último HubSpot lacrado.
4. Na hora: Actions > Atualizar dashboards > Run workflow, `dashboard` = `performance/utrax`.
5. Se a geração falhar (Meta fora, senha errada), fica no ar a última versão publicada.

## Arquivos

| Arquivo | O que é |
|---|---|
| `gerar.py` | Gerador (Meta + lacres → página com senha) |
| `trafego.py` | Gerador do tráfego em funil (ver abaixo) |
| `selar.py` | Lacra e abre os arquivos de `selado/` |
| `chave_publica.txt` | Chave que lacra (não abre nada). Gerada a partir da senha |
| `selado/*.enc` | template.html, config.json, tarefas.json, jornada.json, dados_hubspot.json lacrados |
| `dados_hubspot.modelo.json` | Estrutura do HubSpot com valores zerados (para a tarefa da nuvem) |
| `logo.png`, `tokens.css` | Logo e tokens do C2Pro Design System |

## Tráfego em funil (`/relatorios/utrax-trafego/`)

Segunda página, com a mesma senha: funil das três campanhas de janeiro (Imersão, Planejamento, Método 3x3) e,
numa aba separada e sem somar, a distribuição (topo e meio, nas duas contas). Meta por anúncio e dia, HubSpot do
mesmo lacre. `trafego.py` confere o gasto dos anúncios com o das campanhas e para se não bater.
Sai junto com o performance e também às 9h07, 12h07, 15h07, 18h07 e 21h07. Na hora: `dashboard` =
`relatorios/utrax-trafego`. Template: `trafego.html` na pasta de trabalho, lacrado em `selado/trafego.html.enc`.

Ao abrir, a página busca na hora os últimos 3 dias da Meta, o status e o saldo por um fluxo do n8n
(`[Claude] U-TRAX - Dados ao vivo do dashboard de tráfego`, memória de 8 minutos) e refaz funis e comentários.
Endereço e chave ficam em `selado/trafego-vivo.json.enc`. Se a busca falhar, ficam os números da publicação.
O HubSpot não é na hora: vem das leituras da nuvem (6h30, 9h25, 12h25, 16h25 e 20h30).

## Mudou tarefa, config, jornada ou template (no PC)

Editar na pasta de trabalho e lacrar (lacrar não precisa de senha):

    python performance/utrax/selar.py selar "<pasta de trabalho>/tarefas.json"
    git add performance/utrax/selado/tarefas.json.enc && git commit -m "U-TRAX: tarefas" && git push

O push em `selado/` já dispara a geração da página.

## Trocar a senha

Trocou o secret `SENHA_UTRAX_PERFORMANCE`? Os lacres antigos não abrem mais. Rodar com a senha nova
(arquivo fora do Git) e commitar `chave_publica.txt` e `selado/`:

    python performance/utrax/selar.py inicial --fonte "<pasta de trabalho>" --senha-arquivo "<arquivo da senha>"

## Tarefas editáveis (n8n)

No build automático as tarefas saem **só leitura**. Para ligar a edição de status: criar o secret
`UTRAX_STATUS_CHAVE` com a mesma chave do fluxo n8n "[Claude] U-TRAX - Status das tarefas do dashboard"
(a do PC fica em `pessoal/idk-brasil/chave-status-tarefas.txt`). O passo do workflow já lê esse secret;
sem ele, só leitura: a página lê as baixas da tabela do n8n com a chave lacrada em
`selado/chave-status-tarefas.txt.enc` (a CS Bia grava ali quando um acesso é liberado). A chave vai só dentro da página criptografada. O n8n já aceita `carlos-primo.github.io`.

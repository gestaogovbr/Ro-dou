## Exemplos de configuração do arquivo YAML

Neste segmento, você encontrará uma série de exemplos práticos de utilização do Ro-DOU. A leitura dos exemplos ajudará a visualizar de que maneira o Ro-DOU pode ser utilizado.

<iframe width="560" height="315" src="https://www.youtube.com/embed/L6wlMqLlNBs?si=1n3qs7AZjxYfJWoh" title="Explorando as Dags do Ro-DOU com Exemplos Práticos" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>

### Índice

* [Exemplo 1](#exemplo-1) — pesquisa diária de termos com envio por e-mail
* [Exemplo 2](#exemplo-2) — agendamento CRON, seções do DOU e CSV anexado
* [Exemplo 3](#exemplo-3) — termos dinâmicos a partir de consulta SQL (`from_db_select`)
* [Exemplo 4](#exemplo-4) — termos dinâmicos a partir de variável do Airflow (`from_airflow_variable`)
* [Exemplo 5](#exemplo-5) — execução mensal e busca aproximada (`is_exact_search`)
* [Exemplo 6](#exemplo-6) — busca no Querido Diário por município
* [Exemplo 7](#exemplo-7) — documentação da DAG em markdown (`doc_md`)
* [Exemplo 8](#exemplo-8-depreciado) — Discord direto (depreciado)
* [Exemplo 9](#exemplo-9-depreciado) — Slack direto (depreciado)
* [Exemplo 10](#exemplo-10) — múltiplos canais de notificação com Apprise (`notification`)
* [Exemplo 11](#exemplo-11) — filtro por órgão/unidade (`department`)
* [Exemplo 12](#exemplo-12) — múltiplas buscas no mesmo arquivo (DOU + QD)
* [Exemplo 13](#exemplo-13) — filtro por tipo de publicação (`pubtype`)
* [Exemplo 14](#exemplo-14) — múltiplos municípios no Querido Diário (`territory_id`)
* [Exemplo 15](#exemplo-15) — termos dinâmicos a partir de banco de dados externo
* [Exemplo 16](#exemplo-16) — busca básica no INLABS
* [Exemplo 17](#exemplo-17) — operadores de busca avançada no INLABS
* [Exemplo 18](#exemplo-18) — ocultar filtros de pesquisa no relatório (`hide_filters`)
* [Exemplo 19](#exemplo-19) — busca sem termos, filtrando só por órgão e tipo de publicação
* [Exemplo 20](#exemplo-20) — notificação de falha na execução da DAG (`on_failure_callback`)
* [Exemplo 21](#exemplo-21) — termos a serem ignorados na busca (`terms_ignore`)
* [Exemplo 22](#exemplo-22) — resumo automático com IA generativa
* [Exemplo 23](#exemplo-23) — busca no Diário Oficial do Estado de São Paulo (DOESP)
* [Exemplo 24](#exemplo-24) — omitir anexos e tabelas do corpo do texto
* [Exemplo 25](#exemplo-25) — resumo executivo geral com IA generativa
* [Exemplo 26](#exemplo-26) — envio para o Microsoft Teams (`notification`)
* [Exemplo 27](#exemplo-27) — termos ignorados apenas na ocorrência (`terms_ignore_scope`)

### Exemplo 1

A configuração a seguir cria uma DAG que realiza a pesquisa **diária** dos
**6 termos listados** e envia o relatório para o **e-mail** fornecido.

```yaml
dag:
  id: pesquisa_dou_termos_interesse_nitai
  description: Pesquisa termos de interesse de Nitai.
  search:
    terms:
      - dados abertos
      - governo aberto
      - engenharia de dados
      - software livre
      - código aberto
      - open source
  report:
    emails:
      - endereco@dominio.com
```

### Exemplo 2

A configuração a seguir realiza a pesquisa diária de **segunda-feira a sexta-feira, 8AM**, apenas na **Seção 1 e na Edição Suplementar** e envia o resultado em **formato CSV**, anexado ao e-mail. O parâmetro `schedule`
aceita valores CRON.

```yaml
dag:
  id: dag_id_deve_ser_unico_em_todo_airflow
  description: DAG exemplo de monitoramento no DOU.
  schedule: 0 8 * * MON-FRI
  search:
    terms:
      - alocação
      - realoca
      - permuta
      - estrutura regimental
      - organização básica
    dou_sections:
      - SECAO_1
      - EDICAO_SUPLEMENTAR
  report:
    emails:
      - dest1@gestao.gov.br
      - dest2@gestao.gov.br
    attach_csv: True
    subject: Assunto do Email
```

Note que aqui são utilizados os parâmetros opcionais `schedule`,
`dou_section` e `attach_csv`.

### Exemplo 3

A configuração a seguir utiliza o parâmetro `from_db_select` em `terms`, que torna dinâmica a parametrização dos termos para pesquisa. Note também a inclusão de `tags` que ajudam na organização e na busca das DAGs no Airflow.

```yaml
dag:
  id: dag_ultra_dinamica
  description: A pesquisa depende do select SQL.
  tags:
    - projeto_a
    - departamento_x
  search:
    terms:
      from_db_select:
        sql: SELECT text FROM schema.tabela;
        conn_id: airflow_conn_id
  report:
    emails:
      - email-destino@gestao.gov.br
    subject: "[String] com caracteres especiais deve estar entre aspas"
```

!!! warning "Requisitos de segurança do `from_db_select`"
    - **Somente leitura:** o `sql` deve ser uma única instrução `SELECT`
      (ou `WITH ... SELECT`). Comandos de escrita, `SELECT ... INTO`,
      `EXEC`, `COPY` e múltiplas instruções são rejeitados na validação do
      YAML: nesse caso, a DAG não é gerada e deixa de aparecer no Airflow.
      No PostgreSQL, a consulta roda em transação `READ ONLY` com
      *timeout* de 60 segundos. Se a consulta retornar mais de 10.000
      linhas, a task `select_terms_from_db` falha; o resultado não é
      truncado.
    - **Usuário do banco:** cadastre as conexões usadas em `from_db_select`
      com um usuário que tenha apenas permissão de `SELECT` na tabela ou
      *view* de termos. As validações acima reduzem o risco, mas é essa
      permissão que define o que um YAML consegue ler.

### Exemplo 4

A configuração a seguir utiliza o parâmetro `from_airflow_variable` em `terms`, que também carrega dinamicamente a lista de termos. Neste caso, há a recuperação a partir de uma **variável do Airflow**. Aqui, também é utilizado o campo `field` para limitar as pesquisas ao campo título das publicações no Diário Oficial da União.

```yaml
dag:
  id: pesquisa_a_lista_na_variavel
  description: É fácil editar a variável na interface do Airflow.
  search:
    terms:
      from_airflow_variable: nome_da_variavel_no_airflow
    field: TITULO
  report:
    emails:
      - email-destino@gestao.gov.br
    skip_null: False
```
Caso não encontre nenhum resultado, será enviado um e-mail informando que
nenhum termo foi encontrado.


### Exemplo 5

A configuração a seguir produz uma DAG que executa apenas **uma vez por mês**, no dia 1 às 8 AM, como pode ser visto no `schedule`. Simultaneamente, a pesquisa no Diário Oficial da União é realizada nos diários oficiais do **último mês** inteiro, através do uso do parâmetro `date`. Aqui, também é utilizado o parâmetro `is_exact_search`
com valor `False` para utilizar uma pesquisa aproximada.

Apesar do fato de que o termo buscado "paralelpip**i**do" contenha um erro ortográfico, a busca retorna os resultados corretos. [Veja!](https://www.in.gov.br/consulta/-/buscar/dou?q=ddm__text__21040__texto_pt_BR-paralelepipido&s=todos&exactDate=ano&sortType=0)

```yaml
dag:
  id: relatorio_mensal_do_dou
  description: Envia um numero menor de emails.
  schedule: 0 8 1 * *
  search:
    terms:
      - paralelpipido
    date: MES
    is_exact_search: False
  report:
    emails:
      - email-destino@gestao.gov.br
```

### Exemplo 6

A configuração a seguir produz uma DAG que pesquisa no Querido Diário pelos termos "pandemia", "dados pessoais" e "prefeitura", buscando apenas os resultados do Diário Oficial de Belo Horizonte. Para conhecer o Querido Diário, acesse
[https://queridodiario.ok.org.br/](https://queridodiario.ok.org.br/).

```yaml
dag:
  id: dou_qd_example
  description: DAG de teste
  search:
    sources:
    - QD
    territory_id: 3106200 # Belo Horizonte
    terms:
      - pandemia
      - prefeitura
      - '"dados pessoais"'
      - '"Software+valor"~100'
      - '"\"Alimentação escolar\"+valor"~100'
    is_exact_search: False
    number_of_excerpts: 5
    excerpt_size: 500
  report:
    emails:
      - destination@gestao.gov.br
    attach_csv: True
    subject: "Teste do Ro-dou"
```

### Exemplo 7

A configuração a seguir produz uma DAG exatamente igual ao exemplo básico, mas adiciona uma descrição longa do que a DAG faz, usando o parâmetro
`doc_md`. Essa descrição pode conter formatação markdown, incluindo
títulos, listas, links etc.

Além disso, acrescenta também uma referência ao nome do arquivo que
gerou a DAG, bem como os seus parâmetros.

```yaml
dag:
  id: markdown_docs_example
  description: DAG com documentação em markdown
  search:
    terms:
    - dados abertos
    - governo aberto
    - lei de acesso à informação
  report:
    emails:
      - destination@gestao.gov.br
    subject: "Teste do Ro-dou"
  doc_md: >-
    ## Ola!

    Esta é uma DAG de exemplo com documentação em markdown. Esta
    descrição é opcional e pode ser definida no parâmetro `doc_md`.

      * Ah, aqui você também pode usar *markdown* para
      * escrever listas, por exemplo,
      * ou colocar [links](graph)!
```

Para ver essa documentação, basta clicar o botão "DAG Docs" em qualquer
tela de visualização da DAG no Airflow.

![Botão "DAG Docs". Captura de tela da documentação de DAG no Airflow.](https://github.com/gestaogovbr/Ro-dou/blob/main/docs/img/exemplo-dag-doc_md.png?raw=true)

### Exemplo 8 (Depreciado)

!!! warning "Depreciado"
    Este exemplo utiliza a configuração `discord` que foi **depreciada**.
    Utilize o parâmetro `notification` com URLs do [Apprise](https://github.com/caronc/apprise)
    conforme o **Exemplo 10**.

Esta configuração envia as notificações para canais Discord. É necessário ter
permissões de administrador no Discord para gerar o Webhook:


```yaml
dag:
  id: discord_example
  description: Envia notificações para canal Discord
  search:
    terms:
    - manifestação cultural
    - expressão cultural
    - política cultural
  report:
    discord:
      webhook: https://discord.com/api/webhooks/105220xxxxxx811250/Q-XsfdnoHtudTQ-8A6zzzzznitai-vi0bGLE7xxxxxxxxxxxxxxxxxxxmx94R3oZ1h0ngl1
```

### Exemplo 9 (Depreciado)

!!! warning "Depreciado"
    Este exemplo utiliza a configuração `slack` que foi **depreciada**.
    Utilize o parâmetro `notification` com URLs do [Apprise](https://github.com/caronc/apprise)
    conforme o **Exemplo 10**.

Esta configuração envia as notificações para canais Slack. É necessário ter
permissões de administrador no Slack para gerar o Webhook:

```yaml
dag:
  id: slack_example
  description: Envia notificações para canal Slack
  search:
    terms:
    - manifestação cultural
    - expressão cultural
    - política cultural
  report:
    slack:
      webhook: https://hooks.slack.com/services/XXXXXXXX/XXXXNFDXXX/n6QXXXXrPwxQ71ZXXXXXT9
```
### Exemplo 10
Esta configuração possibilita o envio de notificações através de múltiplos canais
utilizando o parâmetro `notification`. O Ro-DOU emprega a biblioteca
[Apprise](https://github.com/caronc/apprise) para realizar o envio de notificações.
Por meio dela, é possível estabelecer integração com diversos serviços de
comunicação como Slack, Discord, Telegram, Microsoft Teams, entre outros.

O parâmetro `notification` recebe uma lista de URLs no formato do Apprise.
Para consultar os formatos de URL suportados, acesse a
[documentação do Apprise](https://github.com/caronc/apprise/wiki).

```yaml
dag:
  id: notification_example
  description: Envia notificações para múltiplos canais com Apprise
  search:
    terms:
    - manifestação cultural
    - expressão cultural
    - política cultural
  report:
    notification:
      - slack://TokenA/TokenB/TokenC
      - discord://WebhookID/WebhookToken
      - tgram://bot_token/chat_id
```

### Exemplo 11
Esta configuração filtra os resultados por órgão/unidade selecionados.
Por enquanto disponível apenas para as pesquisas no DOU.

```yaml
dag:
  id: department_example
  description: DAG de teste (filtro por departamento)
  search:
    terms:
      - dados abertos
    department:
      - Ministério da Gestão e da Inovação em Serviços Públicos
      - Ministério da Defesa
  report:
    emails:
      - destination@gestao.gov.br
    subject: "Teste do Ro-dou"
```

### Exemplo 12
Esta configuração permite múltiplas buscas utilizando o mesmo arquivo.
O Ro-dou permite numa mesma busca juntar resultados do DOU e Querido Diário.

```yaml
dag:
  id: multiple_searchs_example
  description: DAG de teste com múltiplas buscas
  search:
    - header: "Pesquisa no DOU"
      sources:
        - DOU
      terms:
        - dados abertos
        - governo aberto
        - lei de acesso à informação
      force_rematch: On
      ignore_signature_match: On
    - header: "Pesquisa no QD"
      sources:
        - QD
      terms:
        - dados abertos
        - governo aberto
        - lei de acesso à informação
      force_rematch: On
      ignore_signature_match: On
    - header: "Pesquisa no DOU e QD (misto)"
      sources:
        - DOU
        - QD
      terms:
        - dados abertos
        - governo aberto
        - lei de acesso à informação
      force_rematch: On
      ignore_signature_match: On
  report:
    emails:
      - destination@gestao.gov.br
    subject: "Teste do Ro-dou"
```

### Exemplo 13
Esta configuração filtra os resultados por tipos de publicações selecionadas.
Disponível para as pesquisas no DOU e INLABS.

```yaml
dag:
  id: pubtype_example
  description: DAG de teste (filtro por tipo de publicação)
  search:
    sources:
      - DOU
    terms:
      - programa
    pubtype:
      - Ato
      - Portaria
      - Edital
      - Extrato
      - Ratificação
      - Resolução
      - Retificação
      - Protocolo
  report:
    emails:
      - destination@gestao.gov.br
    subject: "Teste do Ro-dou"
```

### Exemplo 14
Esta dag recebe e lista dados de múltiplos territórios para busca no Querido Diário.

```yaml
dag:
  id: qd_list_territory_id_example
  description: DAG de teste com múltiplos territory_id
  schedule: 0 8 * * MON-FRI
  search:
    header: "Teste com múltiplos territory_id"
    territory_id:
      - 3300100
      - 3300159
      - 3300209
      - 3305703
    sources:
      - QD
    terms:
      - LGPD
      - RIO DE JANEIRO
      - DADOS PESSOAIS
    is_exact_search: True
    number_of_excerpts: 5
    excerpt_size: 500
  report:
    emails:
      - destination@economia.gov.br
    subject: "Teste do Ro-dou"
    skip_null: False
```

### Exemplo 15
Realiza as busca de termos a partir de uma fonte de um banco SGBD externo, possibilitando assim que os termos de buscas sejam dinâmicos.

```yaml
dag:
  id: terms_from_db_example
  description: DAG de teste
  search:
    terms:
      from_db_select:
        sql: >
          SELECT 'cloroquina' as TERMO, 'Ações inefetivas' as GRUPO
          UNION SELECT 'ivermectina' as TERMO, 'Ações inefetivas' as GRUPO
          UNION SELECT 'vacina contra covid' as TERMO, 'Ações efetivas' as GRUPO
          UNION SELECT 'higienização das mãos' as TERMO, 'Ações efetivas' as GRUPO
          UNION SELECT 'uso de máscara' as TERMO, 'Ações efetivas' as GRUPO
          UNION SELECT 'distanciamento social' as TERMO, 'Ações efetivas' as GRUPO
        conn_id: example_database_conn_name
    date: MES
  report:
    emails:
      - destination@economia.gov.br
    attach_csv: True
    subject: "[String] com caracteres especiais deve estar entre aspas"
```

### Exemplo 16
Esta dag coleta e realiza pesquisas de dados do inlabs.

```yaml
dag:
  id: inlabs_example
  description: DAG de teste
  tags:
    - inlabs
  schedule: 0 8 * * MON-FRI
  dataset: inlabs
  owner:
    - ro-dou
  search:
    sources:
    - INLABS
    terms:
      - tecnologia
      - informação
    use_summary: True
  report:
    emails:
      - destination@economia.gov.br
    attach_csv: True
    subject: "Teste do Ro-dou"
```

### Exemplo 17
Esta dag realiza pesquisas com parâmetros de busca avançados quando a fonte é INLABS.

```yaml
dag:
  id: inlabs_advanced_search_example
  description: DAG de teste
  tags:
    - inlabs
  dataset: inlabs
  owner:
    - ro-dou
  search:
    sources:
      - INLABS
    terms:
      - designar AND (MGI OR "MINISTÉRIO FAZENDA")
      - instituto AND federal NOT paraná
  report:
    emails:
      - destination@economia.gov.br
    attach_csv: True
    subject: "Teste do Ro-dou"
```

### Exemplo 18
Esta dag é utilizada para ocultar filtros de pesquisa de texto e outros metadados.

```yaml
dag:
  id: hide_filters_example
  description: DAG de teste
  tags:
    - inlabs
  owner:
    - ro-dou
  schedule: 0 8 * * MON-FRI
  search:
    header: HEADER TEXT
    sources:
    - INLABS
    terms:
    - tecnologia
    - informação
    department:
      - Ministério da Gestão e da Inovação em Serviços Públicos
      - Ministério da Defesa
  report:
    emails:
      - destination@economia.gov.br
    attach_csv: True
    subject: "Teste do Ro-dou"
    hide_filters: True
```

### Exemplo 19
Esta dag é utilizada quando nenhum termo é definido (obrigatório informar tipo de
publicação ou órgão/unidade).

```yaml
dag:
  id: no_terms_example
  description: DAG de teste sem termos definidos
  search:
    sources:
    - INLABS
    department:
      - Ministério da Gestão e da Inovação em Serviços Públicos
    pubtype:
      - Portaria
      - Resolução
    dou_sections:
      - SECAO_1
  report:
    emails:
      - destination@economia.gov.br
    subject: "Teste do Ro-dou - Todas as Portarias e Resoluções do MGI"
```

### Exemplo 20
Esta configuração envia as notificações de falhas na execução da DAG para
uma lista de email específica.

```yaml
dag:
  id: dag_callback_example
  description: DAG de callback
  callback:
    on_failure_callback:
    - departamentodeti@economia.gov.br
  search:
    sources:
    - INLABS
    terms:
    - tecnologia
    - informação
  report:
    emails:
      - destination@economia.gov.br
    subject: "Teste do Ro-dou - Envia callback para email nas falhas"
```

### Exemplo 21
Esta configuração permite que seja configurado uma lista de termos a serem ignorados
na busca. No exemplo abaixo serão ignorados as publicações que tiverem o termo "deputados"
no corpo do texto.

```yaml
dag:
  id: terms_ignore_example
  description: DAG de exemplo com termos ignorados
  dataset: inlabs
  search:
    sources:
    - INLABS
    terms:
    - câmara
    terms_ignore:
    - deputados
  report:
    emails:
      - destination@economia.gov.br
    subject: "Teste do Ro-dou - Termos ignorados"
```

### Exemplo 22
Esta configuração permite que seja utilizado IA generativa para criação de resumos das
publicações.

```yaml
dag:
  id: ai_summary_example
  description: DAG de teste de geração de resumo com IA
  tags:
    - inlabs
  schedule: 0 8 * * MON-FRI
  dataset: inlabs
  owner:
    - cdata
  ai_config:
    provider: openai
    api_key_var: OPENAI_API_KEY
    model: gpt-4o-mini
    temperature: 0.2
    max_tokens: 200
  search:
    sources:
      - INLABS
    terms:
      - tecnologia da informação
      - inovação
    ai_search_config:
      use_ai_summary: True
      ai_pub_limit: 5
      ai_custom_prompt: |
        Você é um assistente especializado em análise de
        publicações do Diário Oficial da União (DOU).
        Resuma o texto em uma única frase objetiva, fiel ao conteúdo original, em português brasileiro.

        Inclua o termo "{}" no texto.

        O resumo deve focar em:
        - órgão responsável
        - tipo de ato
        - ação principal

        Não invente informações. Não use markdown. Retorne apenas a frase.
  report:
    emails:
      - destination@economia.gov.br
    attach_csv: True
    subject: "Teste do Ro-dou com IA"
```
### Exemplo 23
Esta configuração demonstra como realizar uma busca no Diário Oficial do Estado de São Paulo (DOE-SP), restringindo a pesquisa ao caderno Executivo.

```yaml
dag:
  id: doesp_example
  description: "Example DAG searching Diário Oficial do Estado de São Paulo (DOE-SP)"
  search:
    sources:
      - DOESP
    terms:
      - unicamp
      - edital
    journals:
      - Executivo
    date: DIA
  report:
    emails:
      - destination@economia.gov.br

```
### Exemplo 24
Esta configuração demonstra como realizar uma busca omitindo anexos e tabelas no corpo
do texto

```yaml
dag:
  id: hide_attachments_example
  description: DAG de teste omitindo anexos e tabelas
  tags:
    - inlabs
  dataset: inlabs
  owner:
    - cdata
  search:
    sources:
    - INLABS
    terms:
      - tecnologia
      - informação
    ignore_attachments: True
    ignore_inline_tables: True
    min_table_rows: 1
  report:
    emails:
      - destination@economia.gov.br
    attach_csv: True
    subject: "Teste do Ro-dou (omitindo anexos e tabelas)"

```
### Exemplo 25
Esta configuração permite que seja utilizado IA generativa para criação do resumo executivo
das principais publicações

```yaml
dag:
  id: ai_executive_summary_example
  description: DAG de teste de geração de resumo com IA
  tags:
    - inlabs
  dataset: inlabs
  owner:
    - cdata
  ai_config:
    provider: openai
    api_key_var: OPENAI_API_KEY
    model: gpt-4o-mini
  search:
    sources:
      - INLABS
    terms:
      - dados abertos
    use_summary: True
  report:
    ai_report_config:
      use_ai_executive_summary: True
      ai_executive_pub_limit: 10
      executive_temperature: 0.2
      executive_max_tokens: 600
    emails:
      - destination@economia.gov.br
    attach_csv: True
    subject: "Teste do Ro-dou com Resumo Executivo por IA"
```

### Exemplo 26
Esta configuração envia as notificações para um canal do Microsoft Teams,
utilizando o parâmetro `notification` (Apprise).

O webhook do Teams é criado pelo aplicativo **Workflows** (Power Automate),
pois os antigos conectores "Incoming Webhook" do Office 365 foram
descontinuados pela Microsoft:

1. No canal do Teams, abra o menu **⋯ > Workflows**.
2. Escolha o modelo **Postar em um canal quando uma solicitação de webhook for recebida**
   (*Post to a channel when a webhook request is received*).
3. Conclua o assistente e copie a URL gerada.
4. Cole a URL completa, sem alterações, na lista `notification`.

```yaml
dag:
  id: teams_example
  description: Envia notificações para canal do Microsoft Teams
  search:
    terms:
    - manifestação cultural
    - expressão cultural
    - política cultural
  report:
    notification:
      - https://prod-00.westus.logic.azure.com:443/workflows/WorkflowID/triggers/manual/paths/invoke?api-version=2016-06-01&sp=%2Ftriggers%2Fmanual%2Frun&sv=1.0&sig=Signature
```

Também é aceito o formato curto do Apprise
`workflows://{host}:{porta}/{WorkflowID}/{Signature}`. No Airflow, a tarefa de
envio aparece como `notify_teams_N`, em que `N` é a posição da URL na lista.

!!! warning "A URL do webhook é uma credencial"
    O parâmetro `sig` da URL autoriza qualquer pessoa a publicar no canal.
    Não compartilhe a URL nem a versione em repositórios públicos; em caso de
    vazamento, exclua o fluxo no Workflows e crie outro.

### Exemplo 27
Por padrão, `terms_ignore` exclui a publicação inteira. Com `terms_ignore_scope: OCCURRENCE`,
apenas os trechos ignorados são desconsiderados. O recurso está disponível somente para o INLABS.

No exemplo abaixo, a busca pela Universidade Federal do Rio Grande (FURG) não retorna publicações
que citam somente a UFRGS ou a UFRN, mas mantém as que também citam a FURG, como uma portaria de
redistribuição de servidor entre as instituições.

```yaml
dag:
  id: terms_ignore_occurrence_example
  description: DAG de exemplo com termos ignorados por ocorrência
  dataset: inlabs
  search:
    sources:
    - INLABS
    terms:
    - Universidade Federal do Rio Grande
    terms_ignore:
    - Universidade Federal do Rio Grande do Sul
    - Universidade Federal do Rio Grande do Norte
    terms_ignore_scope: OCCURRENCE
  report:
    emails:
      - destination@economia.gov.br
    subject: "Teste do Ro-dou - Termos ignorados por ocorrência"
```

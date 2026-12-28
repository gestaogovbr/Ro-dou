# Changelog

## What's Changed
## [0.14.1] - 2026-12-28
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* Fix: trata pontuação dos termos como texto no modo SQL do INLABS by @flip-sa in https://github.com/gestaogovbr/Ro-dou/pull/398
* fix: imagem não herda mais os metadados OCI do Airflow by @felipe1fan in https://github.com/gestaogovbr/Ro-dou/pull/402

## New Contributors
* @flip-sa made their first contribution in https://github.com/gestaogovbr/Ro-dou/pull/398

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.14.0...0.14.1

## [0.14.0] - 2026-12-17
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
*Feat/390 Adiciona o parâmetro terms_ignore_scope às buscas no INLABS, permitindo escolher entre excluir a publicação inteira (comportamento padrão) ou desconsiderar apenas as ocorrências dos termos ignorados, preservando a publicação quando houver outras correspondências válidas com os termos pesquisados. by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/392

### 🚀 Outros
* Substitui o git-rsync por sidecars by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/391
* fix: codifica usuário e senha do PostgreSQL nas conexões do Helm by @lbarrosby in https://github.com/gestaogovbr/Ro-dou/pull/384
* fix: a busca com date MES não quebra mais no fim do mês by @felipe1fan in https://github.com/gestaogovbr/Ro-dou/pull/393
* fix: envia os embeds do Discord em lotes de 10 by @Cosmess in https://github.com/gestaogovbr/Ro-dou/pull/394
* fix: evita publicações repetidas no envio pelo notification by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/396


## New Contributors
* @felipe1fan made their first contribution in https://github.com/gestaogovbr/Ro-dou/pull/393
* @Cosmess made their first contribution in https://github.com/gestaogovbr/Ro-dou/pull/394

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.13.6...0.13.7

## [0.13.5] - 2026-10-23
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* Fix/371 querido diario endpoint retry by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/373
* chore: instala dependências da imagem com uv em vez de pip by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/374


**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.13.4...0.13.5

## [0.13.4] - 2026-10-20
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* fix: usa pullPolicy Always na imagem do Ro-DOU no chart Helm by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/369
* feat: adiciona envio de notificações para o Microsoft Teams by @marcelogwolff in https://github.com/gestaogovbr/Ro-dou/pull/370

## New Contributors
* @marcelogwolff made their first contribution in https://github.com/gestaogovbr/Ro-dou/pull/370

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.13.3...0.13.4

## [0.13.3] - 2026-10-13
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* test: adiciona testes E2E live do INLABS e DOU (make tests-live) by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/361
* fix: corrige check_first_run_of_day para triggers retroativas by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/366


**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.13.2...0.13.3

## [0.13.2] - 2026-09-28
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* Adicionar instruções específicas para agentes de IA que atuem no repositório Ro-DOU. by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/350
* fix: corrige UniqueViolation em article_raw ao carregar dados do INLABS by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/349
* fix: replace shell commands with Python filesystem APIs by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/351
* Removes `AIRFLOW__CORE__ENABLE_XCOM_PICKLING` by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/352
* docs: add security and privacy guidance for AI features by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/354
* fix: escape apostrophes in INLABS SQL search terms by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/357
* docs: adiciona política de segurança e canal privado de reporte by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/355
* docs: avisos de credenciais padrão e de segurança do OpenSearch no chart Helm by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/353
* fix: sanitiza e-mails e restringe conexões/SQL em from_db_select by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/358


**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.13.1...0.13.2

## [0.13.1] - 2026-09-10
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* fix: corrige conexão smtp_default quebrada no docker-compose e Helm by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/342
* fix: Corrigir identificação da primeira execução do dia considerando o timezone by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/346


**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.13.0...0.13.1

## [0.13.0] - 2026-09-03
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
* Adiciona a possibilidade de gerar um resumo executivo consolidado das publicações (INLABS) by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/343

### 🚀 Outros
* chore: formatação ruff e type hints em schemas.py by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/329
* docs: documenta configuração de alerta por e-mail em falha de DAG by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/332
* test: adiciona teste de integração ponta a ponta da DAG by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/335
* feat(helm): support repository subdirectory sync and proxy configuration by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/341
* docs: enxuga guia de instalação k8s para usar só o Helm chart by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/340
* feat: Permitir que a DAG seja ativada ou desativada via parametro by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/339



**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.12.4...0.13.0

## [0.12.4] - 2026-08-19
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* Add gitrysnc chart on Helm by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/330
* Create optional ingress service for airflow by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/331
* Remove k8s folder (replaced by Helm Charts)


**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.12.3...0.12.4

## [0.12.3] - 2026-08-17
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
* Create Helm Chart by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/325

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.12.2...0.12.3

## [0.12.2] - 2026-08-14
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* Update kubernetes manifets to airflow 3 by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/324


**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.12.1...0.12.2

## [0.12.1] - 2026-08-12
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* docs: reorganiza e revisa a documentação by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/319
* Fix Makefile - step test inlabs_db_test_connection by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/320
* fix: substitui execution_date por logical_date no callback de falha by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/322


**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.12.0...0.12.1

- Migração do Airflow 2 para Airflow 3

### 🚀 Outros
* Update CHANGELOG.md for 0.11.1 by @github-actions[bot] in https://github.com/gestaogovbr/Ro-dou/pull/316
* feat: notify on failure in INLABS load DAG by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/315
* docs: adiciona vídeo tutorial do gerador YAML/CLI by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/317
* airflow3: migrate Airflow 2 changes to Airflow 3 by @luisssguilherme in https://github.com/gestaogovbr/Ro-dou/pull/290

## New Contributors
* @luisssguilherme made their first contribution in https://github.com/gestaogovbr/Ro-dou/pull/290

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.11.1...0.12.0

## [0.11.1] - 2026-07-23
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* feat: gerador web interativo de configuração YAML na documentação by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/311
* POC: gerador de YAML de configuração de DAGs via CLI by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/314
* refactor: split notification into per-channel tasks and remove Slack … by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/297

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.11.0...0.11.1

## [0.11.0] - 2026-07-15
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* docs: atualização de recursos e funcionalidades by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/308
* feat: adiciona parâmetros  ignore_attachments, ignore_inline_tables e min_table_rows  (#299) by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/306


**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.10.3...0.11.0

## [0.10.1] - 2026-05-29
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* Update CHANGELOG.md for 0.10.0 by @github-actions[bot] in https://github.com/gestaogovbr/Ro-dou/pull/284
* fix: rewrite failure_template.html for better email client compatibility by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/286
* isolate AI dependencies on build by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/285
* feat: add ementa/IA tags and redesign document link layout in notific… by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/287
* do not trim text if has_ementa by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/289


**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.10.0...0.10.1

## [0.10.0] - 2026-04-24
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
* Nova feature: Geração de resumos por IA by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/281

### 🚀 Outros
* Update CHANGELOG.md for 0.9.0 by @github-actions[bot] in https://github.com/gestaogovbr/Ro-dou/pull/273
* feat: detect and convert markdown tables to HTML in publication texts by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/275
* refactor: extrair lógica de notificação de falha para FailureSender by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/277
* Fix/highlight terms accent insensitive by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/280
* docs: add Ro-DOU usage and responsibility guide by @HenriqueLopes741 in https://github.com/gestaogovbr/Ro-dou/pull/282


## New Contributors
* @HenriqueLopes741 made their first contribution in https://github.com/gestaogovbr/Ro-dou/pull/282

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.9.0...0.10.0

## [0.9.0] - 2026-02-10
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
* feat: integração com apprise - Possibilidade de envio do clipping por múltiplos canais by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/214
* feat: adiciona suporte ao parâmetro terms_ignore para filtrar resultados by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/269
### 🚀 Outros
**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.8.2...0.9.0

## [0.8.2] - 2026-01-29
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* Corrige novo template HTML para cliente outlook by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/260
* Remove espaços em branco do título - INLABS by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/264
* fix: remoção de título duplicado no abstract do email by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/270


**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.8.1...0.8.2

## [0.8.1] - 2025-12-12
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Change
### 🚀 Outros
* Hotfix for new layout email by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/254


**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.8.0...0.8.1


## [0.8.0] - 2025-12-11
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed

### Features
* Criação de novo layout estilizado em HTML para notificação em email - Feat add new layout to email by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/208
* feat: adiciona o número da versão no site da documentação by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/235

### 🚀 Outros
* Inclusão de tutoriais em vídeos na documentação - AdicionandoIframe by @Ian070508 in https://github.com/gestaogovbr/Ro-dou/pull/245

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.7.1...0.8.0

## [0.7.1] - 2025-12-04
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* MakerunIMG by @Ian070508 in https://github.com/gestaogovbr/Ro-dou/pull/242
* fix: adiciona User-Agent apropriado nas requisições DOU by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/241
* refactor: Melhorar a robustez do DOUHook: tratamento de requisições, paginação e logging de erros by @duarch in https://github.com/gestaogovbr/Ro-dou/pull/243

## New Contributors
* @duarch made their first contribution in https://github.com/gestaogovbr/Ro-dou/pull/243

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.7.0...0.7.1

## [0.7.0] - 2025-12-01

## What's Changed 
### Feat
* Adiciona parâmetro de comprimento de texto INLABS by @Heitorh3 in #217
### Hotfix
* Adiciona User-Agent nas requisições da API do DOU by @edulauer in #238
* fix: Melhora tratamento de erros na API do DOU by @Heitorh3 in #236
* fix: resolving error when cutting message text in INLABS system by @Heitorh3 in #219
* Fix terms from airflow variable not working by @Heitorh3 in #221
* Fix case-insensitive sorting in _find_matches by @edulauer in #233
### 🚀 Outros
* Traduções RO-DOU by @Ian070508 in #203
* feat: melhorar resiliência HTTP/SSL e tornar MSSQL opcional by @lucianoedipo in #206
* Create manifests for kubernetes deployment by @edulauer in #220
* docs: adiciona badge do GitHub e customiza template ReadTheDocs by @Heitorh3 in #232
* feat: tornar o parser mais resiliente a entradas inválidas by @Heitorh3 in #224
* Feat add teste loading dag by @Heitorh3 in #225

New Contributors
@lucianoedipo made their first contribution in #206
Full Changelog: 0.6.0...0.7.0


## [0.6.0] - 2025-08-15
## What's Changed 
* Adicionar suporte a busca sem termos específicos no Ro-DOU by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/200
* Cria a tabela article_raw automaticamente ao iniciar o container by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/187
* Adiciona documentação sobre instalação no WSL by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/195
### 🚀 Outros
* Atualiza exemplos.md by @Ian070508 in https://github.com/gestaogovbr/Ro-dou/pull/181
* Atualizar a versão do Postgres by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/186
* Atualização e tradução dos textos para o inglês por @Ian070508 in https://github.com/gestaogovbr/Ro-dou/pull/188
* Personaliza o rodapé do e-mail com a logo do Ro-dou by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/192
* Atualiza email de contato by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/193
* Remove o título "None" quando a publicação não contém título by @Heitorh3 in https://github.com/gestaogovbr/Ro-dou/pull/196


## New Contributors
* @Ian070508 made their first contribution in https://github.com/gestaogovbr/Ro-dou/pull/181
* @Heitorh3 made their first contribution in https://github.com/gestaogovbr/Ro-dou/pull/186

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.5.0...0.6.0

## [0.5.0] - 2025-03-11
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* Adiciona novos parâmetros para o QD by @slfabio in https://github.com/gestaogovbr/Ro-dou/pull/172
**excerpt_size:** Número máximo de caracteres exibidos no trecho onde o termo de busca foi localizado. (Funcionalidade disponível apenas no Querido Diário)
**number_of_excerpts:** Número máximo de ocorrências do termo de busca em uma mesma edição. (Funcionalidade disponível apenas no Querido Diário)
**is_exact_search** Permite realizar buscas avançados no Querido Diário quando False
* Update tests-requirements.txt by @gustavosantosio in https://github.com/gestaogovbr/Ro-dou/pull/173

## New Contributors
* @gustavosantosio made their first contribution in https://github.com/gestaogovbr/Ro-dou/pull/173

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.4.0...0.5.0

## [0.4.0] - 2025-03-05
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* Create new parameter department_ignore by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/174


**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.3.2...0.4.0

## [0.3.2] - 2025-01-31
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### 🚀 Outros
* reform auto-generated DAG Docs by @salomaolopes in https://github.com/gestaogovbr/Ro-dou/pull/167



**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.3.1...0.3.2


## [0.3.1] - 2025-01-16
## What's Changed
* Remove JSON schemas, as it is no longer needed by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/159
* Usar validação de data e UI de calendário nos parâmetros das DAGs in https://github.com/gestaogovbr/Ro-dou/pull/162

## [0.3.0] - 2024-11-12

## What's Changed
* Permitir busca no Querido Diário para um grupo de municípios by @slfabio in https://github.com/gestaogovbr/Ro-dou/pull/148
A partir desta mudança, é permitido informar uma lista de municípios para buscas no Querido Diário.

* Cria novo parâmetro de filtro por tipo de publicação by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/154
O parâmetro pubtype permite filtrar publicações tanto no DOU quanto no INLABS com base no tipo (Decreto, Lei, Ata, etc.).

* Melhorias no deployment local by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/156

### 🚀 Outros
* Update CHANGELOG.md for 0.2.4 by @github-actions in https://github.com/gestaogovbr/Ro-dou/pull/145

## New Contributors
* @slfabio made their first contribution in https://github.com/gestaogovbr/Ro-dou/pull/148

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.2.4...0.2.5

## [0.2.4] - 2024-09-10
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### Hotfix
Corrige resultados incompletos na busca com filtros por unidades [b57b486a2fb692e3e664e764dcc5e2c0f83c9948](https://github.com/gestaogovbr/Ro-dou/commit/b57b486a2fb692e3e664e764dcc5e2c0f83c9948)

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.2.3...0.2.4

## [0.2.3] - 2024-09-04
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### Hotfix
* Ajusta o código para utilizar XCom_pull de múltiplos Tasks IDs no Airflow 2.10.0. by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/140
### 🚀 Outros
* Ignore markdown files in CI Tests by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/141



**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.2.2...0.2.3

## [0.2.2] - 2024-09-02
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed

* Upgrade Airflow to 2.10.0 by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/137

### 🚀 Outros

* Cast tags to a list when generating dags by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/135



**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.2.1...0.2.2

## [0.2.1] - 2024-08-30
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
* Criar busca de exemplo para DOU e Querido Diário (modo misto) by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/132
### 🚀 Outros
* Hotfix by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/131



**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.2.0...0.2.1

## [0.2.0] - 2024-08-29
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
* Os resultados agora são agrupados por unidade, quando informada. 
* Utilização do Pydantic para validação dos campos do yaml.
### 🚀 Outros
* Agrupar resultados por unidade by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/122
* Migrate yaml file validation from JSON schema to Pydantic schemas by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/118
* Fix logic operators in result_as_html function by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/123
* Add syspath for schemas and change dag.owners to string by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/125
* Alter trigger to run CI Tests on push only to main branch by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/127
* Hotfix para correção de variável no módulo de envio de email by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/128
* Corrige as linhas e colunas na exportação via CSV by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/129


**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.1.5...0.2.0

## [0.1.5] - 2024-08-09
<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
* Cria parâmetro opcional para uso da ementa (se houver) da publicação ao invés da janela de contexto ou texto completo. by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/113
* Cria parâmetro para uso de **dataset** no Data-Aware Schedulling. O schedule da DAG agora pode ser definido por três meios: _cron, dataset_ ou _cron + dataset_ <br>
*  by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/115

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.1.4...0.1.5

## [0.1.4] - 2024-07-30
### What's Changed
* Close p tag in watermark by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/109

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.1.3...0.1.4

## [0.1.3] - 2024-07-25
- Cria a nova página de documentação do Ro-DOU no Github Pages
- Cria a marca d'agua do Ro-DOU no template do email
- Adiciona quebra de linhas no texto no modo full_text (INLABS)
- Corrige bug quando a paginação de resultados é igual a 2 (DOU)

### What's Changed
* Update README.md by @marcelosinnerworkings in https://github.com/gestaogovbr/Ro-dou/pull/95
* Fix format for Outlook display by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/96
* Force justify text by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/97
* Include parameter for dynamic no result text in notification by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/98
* add dataset trigger scheduler by @vitorbellini in https://github.com/gestaogovbr/Ro-dou/pull/99
* Fix pagination by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/104
* Keep line breaks in full text mode by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/105
* Add watermark in email template by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/108

### New Contributors
* @marcelosinnerworkings made their first contribution in https://github.com/gestaogovbr/Ro-dou/pull/95

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.1.2...0.1.3

## [0.1.2]
- Integração com o portal INLABS, da Imprensa Nacional, permitindo a leitura das edições do DOU pelos arquivos XML
- Remove dependências com o framework FastETL
- Cria filtro de pesquisa por unidade (department)
- Cria opção de exibição de texto completo da publicação
- Cria opção de busca avançada usando operadores lógicos (INLABS)
- Implementa a opção de múltiplos searchs no mesmo YAML
- Cria opção para omitir metadados (hide_filter) no relatório do clipping
- Cria opção para permitir inclusão de cabeçalho e rodapé no corpo do relatório
- Formata o texto para modo justificado


### What's Changed
* Move DOUhook from FastETL to Ro-dou src by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/66
* Validate yaml by @vitorbellini in https://github.com/gestaogovbr/Ro-dou/pull/75
* Create filter for department by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/77
* change exact search to consider special characters by @gutaors in https://github.com/gestaogovbr/Ro-dou/pull/80
* Inlabs db by @vitorbellini in https://github.com/gestaogovbr/Ro-dou/pull/81
* add full_text option by @vitorbellini in https://github.com/gestaogovbr/Ro-dou/pull/82
* Implement search with logical operators by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/85
* Implement subsearchs by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/87
* Fix select_terms_from_db bug by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/88
* Create param hide_filter by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/90
* Hide filters for slack and discord by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/91
* Add Header and footer text by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/93
* Justify text in email report by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/94

### New Contributors
* @gutaors made their first contribution in https://github.com/gestaogovbr/Ro-dou/pull/80

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.1.1...0.1.2

## [0.1.1]
### What's Changed
fix css file access

## [0.1.0] - 2023-08-31

Altera a forma de encontrar os arquivos de configuração das DAGs (`dag_confs/*.yml`).

Antes considerava que a pasta `dag_confs/` estava na mesma raiz que os arquivos do ro-dou em `./src`. Agora o caminho da(s) pasta(s) deve ser informado pela variável de ambiente `RO_DOU__DAG_CONF_DIR` e separado por `:` quando mais de um.

**Exemplo:**

As pastas `/opt/airflow/dags/repo1/dag_confs` e `/opt/airflow/dags/repo2/dag_confs` possuem arquivos de configuração (yaml) para geração das DAGs do rodou. A variável de ambiente `RO_DOU__DAG_CONF_DIR` deve ser atribuída assim:

```shell
RO_DOU__DAG_CONF_DIR=/opt/airflow/dags/repo1/dag_confs:/opt/airflow/dags/repo2/dag_confs
```

Esta alteração permite que os arquivos de configuração das DAGs (`dag_confs/*.yml`) estejam em qualquer pasta da máquina ou container.

### What's Changed
* Change name organization economia to gestao by @salomaolopes in https://github.com/gestaogovbr/Ro-dou/pull/60
* change dag_confs search by @vitorbellini in https://github.com/gestaogovbr/Ro-dou/pull/62

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/compare/0.0.7...0.1.0


## [0.0.7]  2023-04-27
### What's Changed
* fix workflow docker build publish
  
## [0.0.6]  2023-04-27
### What's Changed
* fix workflow docker build publish
  
## [0.0.5]  2023-04-27
### What's Changed
* fix workflow docker build publish

## [0.0.4]  2023-04-27
### What's Changed
* fix workflow docker build publish
  
## [0.0.3]  2023-04-27
### What's Changed
* fix workflow docker build publish

## [0.0.2]  2023-04-25
### What's Changed
* Conjunto de mudanças para v.1 by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/4
* Cria resiliência na chamada da API do DOU by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/5
* Cria opção de pesquisa no Querido Diário by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/14
* Trigger date horario local by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/17
* altera template de data do título do email by @salomaolopes in https://github.com/gestaogovbr/Ro-dou/pull/18
* Incluir serviço do selenium no docker-compose.yml by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/22
* Adiciona tentativas de execução na função search_text_with_retry by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/23
* Criar parâmetro para enviar email by @salomaolopes in https://github.com/gestaogovbr/Ro-dou/pull/24
* Make tests run in colored output by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/25
* Implementa feature de documentação markdown e informações úteis by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/31
* Add documentation and separate tests for DAG Docs by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/34
* Fix spelling in "links" by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/35
* Fix searching terms read from database by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/39
* remove selenium from Ro-dou by @vitorbellini in https://github.com/gestaogovbr/Ro-dou/pull/40
* Mount as a volume only the modules used by Ro-DOU by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/44
* Upgrade actions/checkout to v3 in CI by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/47
* [dou_dag_generator] enables to find ro_dou folder inside airflow dags… by @vitorbellini in https://github.com/gestaogovbr/Ro-dou/pull/49
* Decouple this project from the airflow2-docker image by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/51
* Bundle src code and plugin into docker image by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/53
* [WIP] Discord Integration by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/50
* Workflow to build and publish docker image by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/54
* update fastetl import by @vitorbellini in https://github.com/gestaogovbr/Ro-dou/pull/56
* Slack integration by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/58

### New Contributors
* @nitaibezerra made their first contribution in https://github.com/gestaogovbr/Ro-dou/pull/4

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/commits/0.0.2

## [0.0.1]  2023-04-25
### What's Changed
* Conjunto de mudanças para v.1 by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/4
* Cria resiliência na chamada da API do DOU by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/5
* Cria opção de pesquisa no Querido Diário by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/14
* Trigger date horario local by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/17
* altera template de data do título do email by @salomaolopes in https://github.com/gestaogovbr/Ro-dou/pull/18
* Incluir serviço do selenium no docker-compose.yml by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/22
* Adiciona tentativas de execução na função search_text_with_retry by @edulauer in https://github.com/gestaogovbr/Ro-dou/pull/23
* Criar parâmetro para enviar email by @salomaolopes in https://github.com/gestaogovbr/Ro-dou/pull/24
* Make tests run in colored output by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/25
* Implementa feature de documentação markdown e informações úteis by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/31
* Add documentation and separate tests for DAG Docs by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/34
* Fix spelling in "links" by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/35
* Fix searching terms read from database by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/39
* remove selenium from Ro-dou by @vitorbellini in https://github.com/gestaogovbr/Ro-dou/pull/40
* Mount as a volume only the modules used by Ro-DOU by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/44
* Upgrade actions/checkout to v3 in CI by @augusto-herrmann in https://github.com/gestaogovbr/Ro-dou/pull/47
* [dou_dag_generator] enables to find ro_dou folder inside airflow dags… by @vitorbellini in https://github.com/gestaogovbr/Ro-dou/pull/49
* Decouple this project from the airflow2-docker image by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/51
* Bundle src code and plugin into docker image by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/53
* [WIP] Discord Integration by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/50
* Workflow to build and publish docker image by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/54
* update fastetl import by @vitorbellini in https://github.com/gestaogovbr/Ro-dou/pull/56
* Slack integration by @nitaibezerra in https://github.com/gestaogovbr/Ro-dou/pull/58

### New Contributors
* @nitaibezerra made their first contribution in https://github.com/gestaogovbr/Ro-dou/pull/4

**Full Changelog**: https://github.com/gestaogovbr/Ro-dou/commits/0.0.1


# Ro-DOU on Kubernetes

Instruções para subir o Ro-DOU em um cluster Kubernetes 🚀🚀🚀

O deploy no Kubernetes é feito pelo chart Helm em `helm/ro-dou`, que instala
Airflow 3, PostgreSQL, SMTP4dev e, opcionalmente, OpenSearch e a
sincronização das configurações das DAGs via Git (git-sync).

## Pré-requisitos

- Kubernetes 1.19 ou superior
- Helm 3.0 ou superior
- Uma `StorageClass` compatível com as configurações de persistência do chart
- Para executar o OpenSearch no cluster, `vm.max_map_count` deve ser pelo
  menos `262144` no nó

## Instalação

> **Atenção: altere as credenciais antes de usar em produção.**
> Os valores padrão do chart (chaves Fernet, JWT e da API, `admin`/`admin`,
> senhas do PostgreSQL e do OpenSearch) são de desenvolvimento e estão
> publicados no repositório. Sobrescreva-os em um `my-values.yaml` que não
> seja versionado, conforme a seção
> [Antes de usar em produção](#antes-de-usar-em-producao).

Para instalar o chart com o nome de release `rodou`:

```bash
helm install rodou ./helm/ro-dou
```

Para personalizar a instalação, crie um arquivo de valores e informe-o com
`-f`:

```bash
helm install rodou ./helm/ro-dou -f my-values.yaml
```

## Atualização

Para atualizar uma instalação existente:

```bash
helm upgrade rodou ./helm/ro-dou -f my-values.yaml
```

!!! warning "Ao atualizar: DAGs com `from_db_select`"
    Revise o `sql` dos YAMLs que usam `from_db_select`: consultas que não sejam uma única
    instrução `SELECT` (ou `WITH ... SELECT`) são rejeitadas na validação do
    YAML e a DAG deixa de ser gerada. Consultas que retornem mais de 10.000
    linhas fazem a task falhar. Os requisitos completos estão em
    [Exemplos](../como_funciona/exemplos.md#exemplo-3).

## Desinstalação

```bash
helm uninstall rodou
```

Os volumes persistentes podem permanecer no cluster após a desinstalação.
Verifique os PVCs antes de remover seus dados manualmente.

## Acesso local

Interface e API do Airflow:

```bash
kubectl port-forward service/rodou-ro-dou-airflow-api-server 8080:8080
```

Acesse `http://localhost:8080` com o usuário e a senha definidos por
`airflow.secrets._AIRFLOW_WWW_USER_USERNAME` e
`airflow.secrets._AIRFLOW_WWW_USER_PASSWORD` (padrão `admin`/`admin`).

Interface do SMTP4dev:

```bash
kubectl port-forward service/rodou-ro-dou-smtp4dev 5001:5001
```

## Sincronização dos `dag_confs` via Git (git-sync)

A partir do chart `0.7.0`, habilite `gitSync` no arquivo de valores:

```yaml
gitSync:
  enabled: true
  repository: https://github.com/sua-organizacao/dag-confs.git
  ref: main
  sourceDir: dag_confs
  period: 5m
```

Deixe `sourceDir: ""` para YAMLs na raiz do repositório. Cada pod do Airflow
recebe um `emptyDir` independente, um init container que bloqueia o início até
a primeira sincronização, uma verificação do diretório com a imagem do Airflow
e um sidecar que busca novos commits periodicamente.
Não há PVC nem CronJob para esses arquivos. O chart configura automaticamente
`RO_DOU__DAG_CONF_DIR` para o checkout publicado pelo `git-sync`.

Para repositórios privados, use um Secret existente com o token HTTPS:

```yaml
gitSync:
  enabled: true
  repository: https://github.com/sua-organizacao/dag-confs.git
  secret:
    name: git-token
    key: token
    username: x-access-token
```

Não coloque tokens na URL ou no arquivo de valores. Falhas iniciais de rede ou
autenticação mantêm o pod em inicialização; consulte os logs de `git-sync-init`.
Falhas posteriores reiniciam o sidecar, preservando o último checkout local.
Ao recriar o pod, os arquivos são baixados novamente. Réplicas podem receber
um novo commit em momentos diferentes.

!!! warning "Migração do gitRsync"
    Faça backup do PVC antigo antes do upgrade: o Helm pode excluí-lo ao
    remover esse recurso do chart. Para retê-lo, siga o procedimento de
    upgrade intermediário no [README do chart](https://github.com/gestaogovbr/Ro-dou/blob/main/helm/ro-dou/README.md#migração-de-gitrsync-chart-anterior-à-versão-070).
    Remova `gitRsync` e configure `gitSync`, convertendo `branch` em `ref` e
    `schedule` em `period` (`*/5 * * * *` vira `5m`). Não reutilize os valores
    legados com `--reuse-values`. `gitRsync.enabled: true` impede a renderização.

!!! warning "PVC dos logs"
    O volume compartilhado de logs continua `ReadWriteOnce` e pode causar
    `FailedAttachVolume` com pods em nós diferentes. A sincronização Git local
    elimina essa dependência somente para os YAMLs; os logs exigem solução separada.

!!! warning "Quem pode editar os YAMLs"
    Os arquivos sincronizados viram DAGs sem outra revisão. Proteja a branch
    sincronizada e exija revisão da equipe responsável pelo Ro-DOU (por
    exemplo, com `CODEOWNERS`), principalmente para mudanças em
    `from_db_select`. As conexões usadas nesses YAMLs devem ter usuários de
    banco somente leitura, restritos às tabelas de termos.

## Configuração

A pasta `helm/ro-dou` contém um
[`README.md`](https://github.com/gestaogovbr/Ro-dou/blob/main/helm/ro-dou/README.md)
com mais informações: tabela de parâmetros, exposição por Ingress,
configuração de SMTP externo, OpenSearch e sincronização das configurações
das DAGs via Git (git-sync).

Consulte também
[`helm/ro-dou/values.yaml`](https://github.com/gestaogovbr/Ro-dou/blob/main/helm/ro-dou/values.yaml)
para a lista completa de valores.

### Antes de usar em produção

O chart traz valores de desenvolvimento em `airflow.secrets`
(`AIRFLOW__CORE__FERNET_KEY`, usuário/senha `admin`/`admin`,
`AIRFLOW__API_AUTH__JWT_SECRET`, `AIRFLOW__API__SECRET_KEY`, credenciais de
SMTP e do INLABS, entre outros), além das senhas padrão de PostgreSQL
(`postgres.secrets`) e OpenSearch. Como esses valores são públicos, sobrescreva
**todos** no seu `my-values.yaml` antes de instalar em um ambiente real, não
versione esse arquivo e prefira Secrets gerenciados fora do repositório.

### OpenSearch em produção

> **Atenção: por padrão, o OpenSearch roda sem autenticação e sem TLS.**
> O chart inicia a instância opcional com `opensearch.security.disablePlugin: true`,
> o que desliga o plugin de segurança. Use-a apenas em desenvolvimento e testes.

Em produção, utilize um OpenSearch externo com o plugin de segurança e TLS
habilitados, com certificado válido:

```yaml
opensearch:
  enabled: false
  connection:
    enabled: true
    host: https://opensearch.exemplo.gov.br

airflow:
  secrets:
    OPENSEARCH_USER: "<usuario-dedicado>"
    OPENSEARCH_PASS: "<senha-forte>"
```

Com um `host` iniciado por `https://`, o Ro-DOU já usa TLS, mas por padrão não
valida o certificado do servidor. Defina a variável do Airflow
`OPENSEARCH_VERIFY_CERTS` com o valor `true`; o chart não a cria. Não use
`false`: a variável é lida como texto e qualquer valor não vazio conta como
verdadeiro. Prefira um usuário dedicado, com acesso restrito ao índice `dou`, e
restrinja o acesso de rede à porta do OpenSearch. Mais detalhes no
[README do chart](https://github.com/gestaogovbr/Ro-dou/blob/main/helm/ro-dou/README.md).

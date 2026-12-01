# Chart Helm do Ro-DOU

Este chart instala o Ro-DOU no Kubernetes com Airflow 3, PostgreSQL,
SMTP4dev e OpenSearch opcional.

> **Atenção: altere as credenciais antes de usar em produção.**
> Os valores padrão de `values.yaml` (chaves Fernet, JWT e da API, usuário e
> senha `admin`/`admin` do Airflow, senhas do PostgreSQL e do OpenSearch, entre
> outros) são apenas para desenvolvimento e estão publicados neste repositório.
> Quem instalar o chart sem sobrescrevê-los terá um ambiente com credenciais
> conhecidas por qualquer pessoa. Sobrescreva todos os valores de
> `airflow.secrets` e `postgres.secrets` em um arquivo próprio, que **não deve
> ser versionado**, ou use `--set` e Secrets gerenciados fora do repositório.

## Pré-requisitos

- Kubernetes 1.19 ou superior
- Helm 3.0 ou superior
- Uma `StorageClass` compatível com as configurações de persistência do chart
- Para executar o OpenSearch no cluster, `vm.max_map_count` deve ser pelo menos
  `262144` no nó

## Instalação

Para instalar o chart com o nome de release `rodou`:

```bash
helm install rodou ./helm/ro-dou
```

Para personalizar a instalação, crie um arquivo de valores e informe-o com
`-f`:

```bash
helm install rodou ./helm/ro-dou -f my-values.yaml
```

Exemplo de `my-values.yaml` com os valores que precisam ser trocados (os valores
abaixo são placeholders; gere os seus):

```yaml
airflow:
  secrets:
    AIRFLOW__CORE__FERNET_KEY: "<gere-uma-chave-fernet>"
    AIRFLOW__API_AUTH__JWT_SECRET: "<segredo-aleatorio>"
    AIRFLOW__API__SECRET_KEY: "<segredo-aleatorio>"
    _AIRFLOW_WWW_USER_USERNAME: "<usuario-admin>"
    _AIRFLOW_WWW_USER_PASSWORD: "<senha-forte>"
    INLABS_PORTAL_LOGIN: "<login-inlabs>"
    INLABS_PORTAL_PASSWORD: "<senha-inlabs>"
postgres:
  secrets:
    postgres-user: "<usuario-postgres>"
    postgres-password: "<senha-forte>"
```

## Atualização

Para atualizar uma instalação existente:

```bash
helm upgrade rodou ./helm/ro-dou -f my-values.yaml
```

> **Atenção:** antes do `helm upgrade`, revise o `sql` dos YAMLs que usam
> `from_db_select`: consultas que não sejam uma única instrução `SELECT`
> impedem a geração da DAG.

A imagem do Ro-DOU usa `pullPolicy: Always` por padrão, para que a versão
mais recente da tag `latest` seja baixada sempre que um pod for criado.

## Desinstalação

```bash
helm uninstall rodou
```

Os volumes persistentes podem permanecer no cluster após a desinstalação.
Verifique os PVCs antes de remover seus dados manualmente.

## Configuração

Os principais valores configuráveis são:

| Parâmetro | Descrição | Valor padrão |
| --- | --- | --- |
| `airflow.image.repository` | Repositório da imagem do Airflow/Ro-DOU | `ghcr.io/gestaogovbr/ro-dou` |
| `airflow.image.tag` | Tag da imagem do Airflow/Ro-DOU | `latest` |
| `airflow.image.pullPolicy` | Política de download da imagem | `Always` |
| `airflow.apiServer.replicas` | Réplicas do servidor de API | `1` |
| `airflow.apiServer.port` | Porta do servidor de API | `8080` |
| `airflow.apiServer.service.type` | Tipo do Service do servidor de API | `ClusterIP` |
| `airflow.apiServer.ingress.enabled` | Cria um Ingress para a interface e API do Airflow | `false` |
| `airflow.apiServer.ingress.className` | Nome da `IngressClass` | `""` |
| `airflow.apiServer.ingress.annotations` | Anotações adicionadas ao Ingress | `{}` |
| `airflow.apiServer.ingress.hosts` | Hosts e caminhos publicados pelo Ingress | `airflow.local` |
| `airflow.apiServer.ingress.tls` | Configuração TLS do Ingress | `[]` |
| `airflow.scheduler.replicas` | Réplicas do scheduler | `1` |
| `airflow.dagProcessor.replicas` | Réplicas do processador de DAGs | `1` |
| `airflow.pvc.storage` | Espaço solicitado para os logs do Airflow | `1Gi` |
| `airflow.pvc.storageClassName` | `StorageClass` usada pelos logs do Airflow | `""` |
| `gitSync.enabled` | Sincronização local por pod, com init container e sidecar | `false` |
| `gitSync.image.repository` | Imagem oficial do sincronizador | `registry.k8s.io/git-sync/git-sync` |
| `gitSync.image.tag` | Versão do git-sync v4 | `v4.8.1` |
| `gitSync.image.pullPolicy` | Política de download | `IfNotPresent` |
| `gitSync.repository` | URL HTTPS do repositório Git | `""` |
| `gitSync.ref` | Branch, tag ou commit sincronizado | `main` |
| `gitSync.sourceDir` | Diretório relativo dos YAMLs; vazio usa a raiz | `""` |
| `gitSync.period` | Intervalo entre sincronizações (duração, não expressão cron) | `5m` |
| `gitSync.syncTimeout` | Timeout por sincronização | `120s` |
| `gitSync.secret.name` | Secret existente com o token HTTPS; vazio para repositório público | `""` |
| `gitSync.secret.key` | Chave do token no Secret | `token` |
| `gitSync.secret.username` | Usuário para autenticação HTTPS | `x-access-token` |
| `gitSync.env` | Proxies `HTTP_PROXY`, `HTTPS_PROXY` e `NO_PROXY` | valores vazios |
| `gitSync.resources` | Requests e limits do init container e sidecar | `{}` |
| `airflow.secrets.AIRFLOW__CORE__FERNET_KEY` | Chave Fernet usada pelo Airflow | valor de desenvolvimento (**altere em produção**) |
| `airflow.secrets.AIRFLOW__API_AUTH__JWT_SECRET` | Chave de assinatura dos tokens JWT | valor de desenvolvimento (**altere em produção**) |
| `airflow.secrets.AIRFLOW__API__SECRET_KEY` | Chave secreta do servidor de API | valor de desenvolvimento (**altere em produção**) |
| `airflow.secrets._AIRFLOW_WWW_USER_USERNAME` | Usuário administrador inicial | `admin` (**altere em produção**) |
| `airflow.secrets._AIRFLOW_WWW_USER_PASSWORD` | Senha do administrador inicial | `admin` (**altere em produção**) |
| `airflow.secrets.AIRFLOW__SMTP__SMTP_HOST` | Host SMTP externo; vazio usa o SMTP4dev deste release | `""` |
| `airflow.secrets.OPENSEARCH_USER` | Usuário utilizado para acessar o OpenSearch | `OPENSEARCH_USER` (**altere em produção**) |
| `airflow.secrets.OPENSEARCH_PASS` | Senha do OpenSearch e senha inicial do administrador | `OPENSEARCH_PASS` (**altere em produção**) |
| `postgres.image.repository` | Repositório da imagem do PostgreSQL | `postgres` |
| `postgres.image.tag` | Tag da imagem do PostgreSQL | `15` |
| `postgres.service.port` | Porta do PostgreSQL | `5432` |
| `postgres.secrets.postgres-user` | Usuário do PostgreSQL | `postgres` (**altere em produção**) |
| `postgres.secrets.postgres-password` | Senha do PostgreSQL | `postgres` (**altere em produção**) |
| `postgres.secrets.postgres-db` | Banco de metadados do Airflow | `airflow` |
| `postgres.storage` | Espaço solicitado para os dados do PostgreSQL | `1Gi` |
| `postgres.pgdata` | Diretório dos dados (`PGDATA`) dentro do volume; vazio usa o padrão da imagem | `/var/lib/postgresql/data/pgdata` |
| `smtp4dev.enabled` | Implanta o SMTP4dev no cluster | `true` |
| `smtp4dev.image.repository` | Repositório da imagem do SMTP4dev | `rnwood/smtp4dev` |
| `smtp4dev.image.tag` | Tag da imagem do SMTP4dev | `v3` |
| `smtp4dev.service.webPort` | Porta da interface web do SMTP4dev | `5001` |
| `opensearch.enabled` | Implanta o OpenSearch no cluster | `false` |
| `opensearch.image.repository` | Repositório da imagem do OpenSearch | `opensearchproject/opensearch` |
| `opensearch.image.tag` | Tag da imagem do OpenSearch | `2` |
| `opensearch.service.port` | Porta HTTP do OpenSearch | `9200` |
| `opensearch.connection.enabled` | Habilita o uso do OpenSearch pelo Ro-DOU | `false` |
| `opensearch.connection.host` | URL de um OpenSearch externo; vazio usa o Service deste release | `""` |
| `opensearch.security.disablePlugin` | Desabilita o plugin de segurança | `true` |
| `opensearch.persistence.storage` | Espaço solicitado para os dados do OpenSearch | `1Gi` |
| `opensearch.persistence.storageClassName` | `StorageClass` dos dados do OpenSearch | `""` |

Consulte [`values.yaml`](./values.yaml) para ver todos os valores disponíveis.

## Exposição do Airflow por Ingress

Por padrão, o servidor de API e a interface do Airflow são expostos apenas por
um Service `ClusterIP`. Para criar também um Ingress:

```yaml
airflow:
  config:
    AIRFLOW__API__BASE_URL: https://airflow.exemplo.gov.br
  apiServer:
    ingress:
      enabled: true
      className: nginx
      annotations: {}
      hosts:
        - host: airflow.exemplo.gov.br
          paths:
            - path: /
              pathType: Prefix
      tls:
        - secretName: airflow-tls
          hosts:
            - airflow.exemplo.gov.br
```

O controlador de Ingress e o Secret TLS devem existir no cluster. Se TLS não
for necessário, mantenha `tls: []` e use a URL HTTP correspondente em
`AIRFLOW__API__BASE_URL`.

## Configuração de SMTP

Por padrão, `airflow.secrets.AIRFLOW__SMTP__SMTP_HOST` fica vazio. Nesse caso,
o chart configura automaticamente o endereço do serviço SMTP4dev criado para
o release, por exemplo `meu-rodou-ro-dou-smtp4dev`.

Para não implantar o SMTP4dev, defina `smtp4dev.enabled: false` e informe o
host de um servidor SMTP externo:

```yaml
smtp4dev:
  enabled: false

airflow:
  secrets:
    AIRFLOW__SMTP__SMTP_HOST: smtp.exemplo.gov.br
```

Para usar outro servidor de e-mail, informe o host e as demais credenciais em
um arquivo de valores:

```yaml
airflow:
  secrets:
    AIRFLOW__SMTP__SMTP_HOST: smtp.exemplo.gov.br
    AIRFLOW__SMTP__SMTP_PORT: "587"
    AIRFLOW__SMTP__SMTP_STARTTLS: "true"
    AIRFLOW__SMTP__SMTP_USER: usuario
    AIRFLOW__SMTP__SMTP_PASSWORD: senha
    AIRFLOW__SMTP__SMTP_MAIL_FROM: rodou@exemplo.gov.br
```

## Configuração do OpenSearch

O OpenSearch e sua integração com o Ro-DOU ficam desabilitados por padrão.
Para implantar a instância `single-node` incluída no chart e habilitar seu uso:

```yaml
opensearch:
  enabled: true
  connection:
    enabled: true

airflow:
  secrets:
    OPENSEARCH_USER: usuario
    OPENSEARCH_PASS: senha-segura
```

Quando `opensearch.connection.host` fica vazio, o chart configura o Airflow
com a URL interna do Service criado para o release, por exemplo
`http://rodou-ro-dou-opensearch:9200`.

Para utilizar uma instalação externa, mantenha `opensearch.enabled: false` e
informe a URL externa:

```yaml
opensearch:
  enabled: false
  connection:
    enabled: true
    host: https://opensearch.exemplo.gov.br

airflow:
  secrets:
    OPENSEARCH_USER: usuario
    OPENSEARCH_PASS: senha-segura
```

### OpenSearch em produção

> **Atenção: por padrão, o OpenSearch roda sem autenticação e sem TLS.**
> O valor padrão `opensearch.security.disablePlugin: true` desliga o plugin de
> segurança da instância implantada por este chart. Qualquer cliente que
> alcance o Service na porta 9200 consegue ler e alterar os índices. Use essa
> instância somente em desenvolvimento e testes e não a exponha fora do cluster.

Para produção, utilize um OpenSearch externo (por exemplo, um serviço gerenciado
ou um cluster próprio) com o plugin de segurança e o TLS habilitados, com
certificado válido:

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

Com um `host` iniciado por `https://`, o Ro-DOU já usa TLS. Por padrão, porém,
o certificado do servidor **não é validado**. Para validá-lo, defina no Airflow
a variável abaixo (interface em *Admin → Variables* ou `airflow variables set`);
o chart não a cria:

| Variável | Valor | Descrição |
|---|---|---|
| `OPENSEARCH_VERIFY_CERTS` | `true` | Valida o certificado do servidor |

Boas práticas:

- Use um usuário dedicado, com permissões restritas ao índice `dou`, em vez do
  administrador do OpenSearch.
- Não defina `OPENSEARCH_VERIFY_CERTS` como `false`: a variável é lida como
  texto e qualquer valor não vazio é tratado como verdadeiro. Para não validar o
  certificado, não defina a variável.
- Restrinja o acesso de rede à porta do OpenSearch (por exemplo, com
  `NetworkPolicy` ou regras de firewall) aos componentes do Airflow.

Ativar o plugin de segurança na instância implantada pelo chart (apenas
alterando `opensearch.security.disablePlugin` para `false`) não é suficiente e
não é um cenário documentado: as verificações de saúde do StatefulSet e a URL
padrão do Airflow usam HTTP sem credenciais, e a validação do certificado
(`OPENSEARCH_VERIFY_CERTS`) não é configurada pelo chart.

## Sincronização das configurações das DAGs via Git

O `gitSync` é desabilitado por padrão. Quando habilitado, cada pod do
servidor de API, scheduler e processador de DAGs recebe um volume `emptyDir`
próprio, um init container `git-sync-init`, uma verificação do diretório com a imagem
do Airflow e um sidecar convencional `git-sync`.
Não há CronJob nem PVC para as configurações das DAGs. A imagem oficial já
contém o Git; nenhum pacote é instalado durante a inicialização.

O init container precisa concluir a primeira sincronização antes de iniciar o
Airflow. Em seguida, `git-sync-check-config` verifica a existência e o acesso
ao diretório usando o mesmo usuário da imagem do Airflow. Se o diretório
estiver ausente, corrija `sourceDir` ou o repositório e recrie o pod para
sincronizar novamente. Alterações de configuração disparam rollout dos pods. Falhas de autenticação ou rede mantêm o pod em inicialização, com
novas tentativas pelo Kubernetes. O sidecar consulta o Git a cada `5m`; se
falhar, reinicia e mantém o último checkout local disponível. Pods podem
observar commits em momentos diferentes. Ao recriar um pod, o volume é vazio
e uma nova sincronização inicial é obrigatória.

Para um repositório público com os YAMLs em `dag_confs/`:

```yaml
gitSync:
  enabled: true
  repository: https://github.com/sua-organizacao/dag-confs.git
  ref: main
  sourceDir: dag_confs
  period: 5m
```

Deixe `sourceDir: ""` se os YAMLs estiverem na raiz do repositório. Use um
diretório existente, relativo ao checkout, sem segmentos `..` nem `:`.
O chart deriva `RO_DOU__DAG_CONF_DIR` como
`/opt/airflow/git-sync/repo/<sourceDir>` e substitui o valor dessa variável em
`airflow.config` enquanto `gitSync` estiver habilitado. O Airflow lê o volume
somente para leitura, através do symlink `repo` atualizado atomicamente pelo
sincronizador; não use `subPath` para montar o checkout.

Para repositórios privados, crie um Secret fora do chart contendo a chave
`token` e informe somente sua referência:

```yaml
gitSync:
  enabled: true
  repository: https://github.com/sua-organizacao/dag-confs.git
  secret:
    name: git-token
    key: token
    username: x-access-token
```

O token fica disponível apenas aos sincronizadores. Não inclua credenciais
na URL do repositório. Para outros provedores HTTPS, ajuste `secret.username`.
Os sincronizadores executam como UID/GID `65533`, sem root; o pod usa
`fsGroup: 65533` para permitir escrita no `emptyDir`. O Airflow continua
usando o usuário da sua imagem e precisa conseguir ler os YAMLs publicados.
Submódulos Git não são sincronizados.

Para validar o chart localmente, com Helm 3, Python e PyYAML disponíveis:

```bash
helm lint helm/ro-dou
helm template ro-dou helm/ro-dou > /dev/null
python3 -m unittest discover -s helm/ro-dou/tests -v
```

O teste de integração é opcional localmente e executado na CI. Requer Docker,
Git e as imagens `registry.k8s.io/git-sync/git-sync:v4.8.1` e
`python:3.10-bookworm`; usa somente um repositório sintético temporário:

```bash
GITSYNC_DOCKER_TESTS=1 python3 -m unittest discover -s helm/ro-dou/tests -v
```

### Migração de gitRsync (chart anterior à versão 0.7.0)

1. Confirme que todos os YAMLs necessários estão versionados no Git e faça
   backup do PVC antigo. O Helm pode excluir o PVC criado pelo chart ao
   removê-lo do manifesto durante o upgrade. Se precisar retê-lo, faça primeiro
   um upgrade intermediário usando o chart antigo com a anotação
   `helm.sh/resource-policy: keep` no template desse PVC; confirme que a anotação
   consta do manifesto armazenado da release antes de instalar o novo chart.
   PVCs fornecidos por `existingClaim` não eram gerenciados pelo chart.
2. Remova o bloco `gitRsync` do arquivo de valores e configure `gitSync`.
   Copie `repository`, `sourceDir`, `secret.name`, `secret.key` e proxies;
   converta `branch` em `ref` e `schedule` em `period` (por exemplo,
   `*/5 * * * *` passa a `5m`). As opções `persistence`, `targetOwner` e
   `targetDir` deixam de existir.
3. Renderize os manifests antes do upgrade. `gitRsync.enabled: true` causa
   erro explícito, mesmo que `gitSync` também esteja habilitado. Evite
   `--reuse-values`: remova os valores legados e forneça o arquivo migrado.
4. Após o upgrade, acompanhe `git-sync-init` e `git-sync` com `kubectl logs`
   e confirme as DAGs na interface do Airflow. A remoção manual de volumes
   antigos é uma operação separada, após verificar backup e retenção.

> **Limitação de logs:** o PVC de logs do Airflow continua compartilhado com
> acesso `ReadWriteOnce`. Esta mudança elimina a disputa pelo volume dos
> YAMLs; pods em nós diferentes ainda podem sofrer `FailedAttachVolume` por
> causa dos logs. Essa arquitetura de armazenamento requer tratamento separado.


## Serviços

- **Servidor de API do Airflow:** porta 8080, incluindo a interface web e a API
- **PostgreSQL:** porta 5432
- **SMTP4dev:** interface web na porta 5001, SMTP na porta 25 e IMAP na porta 143
- **OpenSearch opcional:** API HTTP na porta 9200

O Airflow 3 executa o servidor de API, o scheduler e o processador de DAGs em
componentes separados.

Para acessar a interface do Airflow localmente:

```bash
kubectl port-forward service/rodou-ro-dou-airflow-api-server 8080:8080
```

Para acessar a interface do SMTP4dev:

```bash
kubectl port-forward service/rodou-ro-dou-smtp4dev 5001:5001
```

## Persistência

O chart cria um PVC para os logs do Airflow, um volume persistente para os
dados do PostgreSQL e, quando habilitado, um volume para o OpenSearch. As
configurações sincronizadas por Git usam `emptyDir` local por pod. Ajuste a
`StorageClass`, o modo de acesso e o tamanho dos volumes persistentes de
acordo com o cluster antes da instalação.

O PostgreSQL grava os dados em `/var/lib/postgresql/data/pgdata`, um
subdiretório do volume. Assim o `initdb` não falha quando o volume recém-criado
já traz entradas na raiz, como o `lost+found` de discos formatados em ext4.

> **Atenção ao atualizar:** em instalações criadas antes dessa opção, os dados
> do PostgreSQL estão na raiz do volume. Para continuar usando-os, defina
> `postgres.pgdata: ""` no seu arquivo de valores antes do `helm upgrade`.
> Sem isso, o PostgreSQL inicializa um banco vazio no subdiretório e os dados
> antigos ficam intocados na raiz do volume.

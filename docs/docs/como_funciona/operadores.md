# Operadores de Pesquisa Avançada

⚠️ **Estes operadores estão disponíveis apenas para a fonte INLABS** (`sources: - INLABS`). Eles não se aplicam às demais fontes (DOU, Querido Diário, DOESP).

⚠️ **Os operadores desta página exigem o OpenSearch** (`RO_DOU_INLABS_USE_OPENSEARCH` igual a `True`). O backend padrão do INLABS é o PostgreSQL (modo SQL), que não reconhece `AND`, `OR`, `NOT`, `+`, `-`, `&&` nem aspas: nele, termos escritos assim podem gerar erro ou não retornar resultados. Veja como escolher o backend em [Backend de busca do INLABS](../como_utilizar/instalacao.md#backend-de-busca-do-inlabs-sql-ou-opensearch) e, mais abaixo, os [operadores do modo SQL](#operadores-no-modo-sql).

Com o OpenSearch, os seguintes operadores de pesquisa avançada podem ser utilizados nas consultas configuradas nos arquivos YAML:

| Operador | Significado | Exemplo |
|-----------|-------------|----------|
| `AND` | Ambos os termos devem existir | `apple AND banana` |
| `OR` | Pelo menos um dos termos pode existir | `apple OR banana` |
| `NOT` | Exclui um termo da busca | `apple NOT banana` |
| `+` | Define um termo obrigatório | `+apple banana` |
| `-` | Exclui um termo da busca | `apple -banana` |
| `&&` | Equivalente ao operador `AND` | `apple && banana` |
| `!` | Equivalente ao operador `NOT` | `apple !banana` |

Também é possível combinar expressões utilizando parênteses:

```text
(ministério OR MGI) AND designar
```

Ou:

```text
(instituto AND federal) NOT paraná
```

Além disso, o operador de aspas duplas (`"`) pode ser utilizado para buscar expressões exatas:

```text
"instituto federal"
```

O exemplo abaixo demonstra, na prática, como esses operadores podem ser utilizados no Ro-DOU:

```yaml
dag:
  id: inlabs_advanced_search_example
  description: DAG de teste
  tags:
    - inlabs
  schedule: 0 8 * * MON-FRI
  owner:
    - cdata

  search:
    sources:
      - INLABS

    terms:
      - '(ministério OR MGI) AND designar'
      - '(instituto AND federal) NOT paraná'
      - '+servidor aposentadoria'
      - 'educação -temporário'
      - '"instituto federal"'

  report:
    emails:
      - destination@economia.gov.br

    attach_csv: true
    subject: "Teste do Ro-DOU"
```

## Operadores no modo SQL

No backend padrão (PostgreSQL), os operadores disponíveis são:

| Operador | Significado | Exemplo |
|-----------|-------------|----------|
| `&` | Ambos os termos devem existir | `instituto & federal` |
| <code>&#124;</code> | Pelo menos um dos termos pode existir | <code>MGI &#124; ministério</code> |
| `!` | Exclui um termo da busca | `instituto & federal ! paraná` |

Os parênteses agrupam expressões quando o termo usa `&`, `|` ou `!`, como em `designar & (MGI | ministério)`. Em um termo sem esses operadores, os parênteses e a pontuação são buscados como texto: `Sistema Único de Saúde (SUS)` encontra exatamente essa expressão.

```yaml
  search:
    sources:
      - INLABS

    terms:
      - 'designar & (MGI | ministério)'
      - 'instituto & federal ! paraná'
      - 'Sistema Único de Saúde (SUS)'
```

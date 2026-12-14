# ruff: noqa: UP007, UP045, UP006, UP035
"""
This module defines the Pydantic models for validating the structure of
the YAML files used in the application.

The main classes are:

- `SearchTerms`: search terms in the YAML file.
- `Search`: search configuration in the YAML file.
- `Report`: report configuration in the YAML file.
- `DAG`: DAG defined in the YAML file.
- `Config`: overall configuration in the YAML file.

These models are used to validate the YAML files using the Pydantic
library.
"""

import os
import sys
import textwrap

from typing import Literal, Optional, Union, Set

from pydantic import (
    AnyHttpUrl,
    BaseModel,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from ai.config import prompt, executive_summary_prompt
from ai.provider import AIProvider
from utils.sql_guard import validate_select_only


class DBSelect(BaseModel):
    """Represents the structure of the 'from_db_select' field in the YAML file."""

    sql: str = Field(description="SQL query to fetch the search terms")
    conn_id: str = Field(description="Airflow connection ID to use for the SQL query")

    @field_validator("sql")
    @staticmethod
    def validate_sql(sql: str) -> str:
        """Accepts only a single read-only SELECT statement."""
        return validate_select_only(sql)


class FetchTermsConfig(BaseModel):
    """Represents configuration information for fetching search terms from
    a data source."""

    from_airflow_variable: Optional[str] = Field(
        default=None,
        description="Variável do Airflow a ser usada como termos de pesquisa",
    )
    from_db_select: Optional[DBSelect] = Field(
        default=None,
        description="Consulta SQL para buscar os termos de pesquisa em um "
        "banco de dados",
    )


class AISearchConfig(BaseModel):
    """Represents the AI Search configuration in the YAML file."""

    use_ai_summary: bool = Field(
        default=False,
        description="Define se no relatório será exibido um resumo gerado por IA. "
        "Valores: True ou False. Default: False. "
        "(Funcionalidade disponível apenas no INLABS)",
    )

    ai_custom_prompt: Optional[str] = Field(
        default=prompt,
        description="Prompt do agente para geração do resumo por IA. "
        "(Funcionalidade disponível apenas no INLABS)",
    )

    ai_pub_limit: Optional[int] = Field(
        default=10,
        description="Número máximo de publicações a serem processadas por IA. "
        "(Funcionalidade disponível apenas no INLABS)",
    )

    temperature: Optional[float] = Field(
        default=0.2,
        ge=0.0,
        le=1.0,
        description="Parâmetro de temperature para o gerador de IA. Valores entre 0 e 1.",
    )

    max_tokens: Optional[int] = Field(
        default=200, description="Número máximo de tokens para a resposta da IA."
    )

class AIReportConfig(BaseModel):
    """Represents the AI Report configuration in the YAML file."""

    use_ai_executive_summary: bool = Field(
        default=False,
        description="Define se será exibido um resumo executivo gerado por IA. "
        "Valores: True ou False. Default: False. "
        "(Funcionalidade disponível apenas no INLABS)",
    )

    ai_executive_custom_prompt: Optional[str] = Field(
        default=executive_summary_prompt,
        description="Prompt do agente para geração do resumo executivo por IA. "
        "(Funcionalidade disponível apenas no INLABS)",
    )

    ai_executive_pub_limit: Optional[int] = Field(
        default=10,
        description="Número máximo de publicações a serem processadas por IA. "
        "(Funcionalidade disponível apenas no INLABS)",
    )

    executive_temperature: Optional[float] = Field(
        default=0.2,
        ge=0.0,
        le=1.0,
        description="Parâmetro de temperature para o gerador de IA. Valores entre 0 e 1.",
    )

    executive_max_tokens: Optional[int] = Field(
        default=600, description="Número máximo de tokens para a resposta da IA."
    )


class SearchField(BaseModel):
    """Represents the field for search in the YAML file."""

    description: str
    value: str


class SearchConfig(BaseModel):
    """Represents the search configuration in the YAML file."""

    header: Optional[str] = Field(
        default=None, description="Cabeçalho da consulta de pesquisa"
    )
    sources: Optional[list[str]] = Field(
        default=["DOU"],
        description="Lista de fontes de dados para pesquisar (Querido Diário [QD], "
        "Diário Oficial da União [DOU], INLABS). Default: DOU.",
    )
    territory_id: Optional[Union[int, list[int]]] = Field(
        default=None,
        description="ID do território no Querido Diário para filtragem "
        "baseada em localização",
    )
    date: Optional[str] = Field(
        default="DIA",
        description="Intervalo de data para busca. Valores: DIA, SEMANA, "
        "MES, ANO. Default: DIA",
    )
    dou_sections: Optional[list[str]] = Field(
        default=["TODOS"],
        description=textwrap.dedent("""
            Seção do Diário Oficial a procurar:

            - SECAO_1
            - SECAO_2
            - SECAO_3
            - EDICAO_EXTRA
            - EDICAO_EXTRA_1A
            - EDICAO_EXTRA_1B
            - EDICAO_EXTRA_1D
            - EDICAO_EXTRA_2A
            - EDICAO_EXTRA_2B
            - EDICAO_EXTRA_2D
            - EDICAO_EXTRA_3A
            - EDICAO_EXTRA_3B
            - EDICAO_EXTRA_3D
            - EDICAO_SUPLEMENTAR
            - TODOS

            Default: TODOS
        """),
    )
    journals: Optional[list[Union[str, dict]]] = Field(
        default=None,
        description="Lista de cadernos (seções) do DOE-SP para filtrar a pesquisa.",
    )
    department: Optional[list[str]] = Field(
        default=None, description="Lista de departamentos para filtrar a pesquisa"
    )
    department_ignore: Optional[list[str]] = Field(
        default=None, description="Lista de departamentos a serem ignorados na pesquisa"
    )
    terms: Optional[Union[list[str], FetchTermsConfig]] = Field(
        default=None,
        description="Lista de termos de pesquisa ou uma forma de buscá-los. "
        "Opcional quando há filtros de department ou pubtype definidos",
    )
    terms_ignore: Optional[list[str]] = Field(
        default=None,
        description="Lista de termos que deverão ser ignorados na pesquisa. ",
    )
    terms_ignore_scope: Literal["PUBLICATION", "OCCURRENCE"] = Field(
        default="PUBLICATION",
        description="Escopo de aplicação do terms_ignore. PUBLICATION: exclui a "
        "publicação inteira quando ela contém um termo ignorado. OCCURRENCE: "
        "desconsidera apenas os trechos ignorados e mantém a publicação se ainda "
        "houver correspondência com terms. Default: PUBLICATION. "
        "(OCCURRENCE disponível apenas no INLABS)",
    )
    field: Optional[str] = Field(
        default="TUDO",
        description="Campos dos quais os termos devem ser pesquisados. "
        "Valores: TUDO, TITULO, CONTEUDO. Default: TUDO",
    )
    is_exact_search: Optional[bool] = Field(
        default=True,
        description="Busca somente o termo exato. Valores: True ou False. "
        "Default: True.",
    )
    ignore_signature_match: Optional[bool] = Field(
        default=False,
        description="Busca somente o termo exato. Valores: True ou False. "
        "Default: True.",
    )
    force_rematch: Optional[bool] = Field(
        default=False,
        description="Indica que a busca deve ser forçada, mesmo que já "
        "tenha sido feita anteriormente. Valores: True ou False. "
        "Default: False.",
    )
    full_text: Optional[bool] = Field(
        default=False,
        description="Define se no relatório será exibido o texto completo, "
        "ao invés de um resumo. Valores: True ou False. Default: False. "
        "(Funcionalidade disponível apenas no INLABS)",
    )
    text_length: Optional[int] = Field(
        default=400,
        description="Tamanho do texto que será retornado na mensagem."
        "(Funcionalidade disponível apenas no INLABS)",
    )
    use_summary: Optional[bool] = Field(
        default=False,
        description="Define se no relatório será exibido a ementa, se existir. "
        "Valores: True ou False. Default: False. "
        "(Funcionalidade disponível apenas no INLABS)",
    )
    ignore_attachments: Optional[bool] = Field(
        default=False,
        description="Define se os conteúdos anexos à matéria (tabelas, quadros, "
        "anexos) devem ser suprimidos do relatório. "
        "Valores: True ou False. Default: False. "
        "(Funcionalidade disponível apenas no INLABS)",
    )
    ignore_inline_tables: Optional[bool] = Field(
        default=False,
        description="Define se as tabelas HTML embutidas no corpo das publicações "
        "devem ser substituídas por um marcador de texto. Útil quando o "
        "texto da publicação contém tabelas extensas (ex: listas de beneficiários, "
        "relação de aprovados) que poluem o texto. "
        "Aplica-se tanto ao recorte quanto ao full_text. "
        "Valores: True ou False. Default: False. "
        "(Funcionalidade disponível apenas no INLABS)",
    )
    min_table_rows: Optional[int] = Field(
        default=1,
        ge=1,
        description="Número mínimo de linhas que uma tabela inline deve ter para ser "
        "omitida quando ignore_inline_tables=True. Com o default 1, todas as tabelas "
        "são omitidas; defina um valor maior para manter tabelas menores (que ficam "
        "como exceção à regra). Default: 1. "
        "(Funcionalidade disponível apenas no INLABS)",
    )
    pubtype: Optional[list[str]] = Field(
        default=None, description="Lista de tipo de publicações para filtrar a pesquisa"
    )
    excerpt_size: Optional[int] = Field(
        default=None,
        description="Número máximo de caracteres exibidos no trecho onde o termo de busca foi localizado. "
        "(Funcionalidade disponível apenas no Querido Diário)",
    )
    number_of_excerpts: Optional[int] = Field(
        default=None,
        description="Número máximo de ocorrências do termo de busca em uma mesma edição. "
        "(Funcionalidade disponível apenas no Querido Diário)",
    )
    ai_search_config: Optional[AISearchConfig] = Field(
        default=None,
        description="Configuração específica para o uso de IA no relatório. "
        "(Funcionalidade disponível apenas no INLABS)",
    )
    show_relevancy: Optional[bool] = Field(
        default=False,
        description="Define se no relatório será exibida a tag de relevância para cada resultado. "
        "(Funcionalidade disponível apenas no INLABS)",
    )

    @model_validator(mode="after")
    def validate_search_criteria(self):
        """Validate that at least one search criterion is provided."""
        if not self.terms and "QD" in self.sources:
            raise ValueError(
                "Os termos de pesquisa são obrigatórios quando a fonte QD é selecionada. "
            )

        if not any([self.terms, self.department, self.pubtype]):
            raise ValueError(
                "Pelo menos um critério de busca deve ser fornecido: "
                "terms, department ou pubtype"
            )

        if self.terms_ignore_scope == "OCCURRENCE":
            if "INLABS" not in self.sources or {"DOU", "DOESP"} & set(self.sources):
                raise ValueError(
                    "terms_ignore_scope: OCCURRENCE está disponível apenas para a "
                    "fonte INLABS."
                )
            if not self.terms:
                raise ValueError(
                    "terms_ignore_scope: OCCURRENCE exige o parâmetro 'terms'."
                )
        return self


class CallBacksConfig(BaseModel):
    """Represents the configuration of the callback functions in the YAML file."""

    on_failure_callback: Optional[list[EmailStr]] = Field(
        default=None,
        description="Um e-mail ou uma lista de e-mails para enviar o relatório de falha",
    )


class ReportConfig(BaseModel):
    """Represents the report configuration in the YAML file."""

    slack: Optional[dict] = Field(
        default=None, description="Configuração do webhook do Slack para relatórios"
    )
    discord: Optional[dict] = Field(
        default=None, description="Configuração do webhook do Discord para relatórios"
    )
    notification: Optional[list[str]] = Field(
        default=None,
        description="Configuração dos métodos de notificação para relatórios",
    )
    emails: Optional[list[EmailStr]] = Field(
        default=None, description="Lista de endereços de e-mail para enviar o relatório"
    )
    attach_csv: Optional[bool] = Field(
        default=False,
        description="Se deve anexar um arquivo CSV com os resultados da pesquisa."
        "Default: False.",
    )
    subject: Optional[str] = Field(
        default=None, description="Assunto do relatório por e-mail"
    )
    skip_null: Optional[bool] = Field(
        default=True,
        description="Se deve pular a notificação de resultados nulos/vazios. "
        "Default: True.",
    )
    page_title: Optional[str] = Field(
        default=None,
        description="Título da página do relatório que é enviado por e-mail",
    )
    hide_filters: Optional[bool] = Field(
        default=False,
        description="Se deve ocultar os filtros aplicados no relatório."
        "Default: False.",
    )
    header_text: Optional[str] = Field(
        default=None, description="Texto a ser incluído no cabeçalho do relatório"
    )
    footer_text: Optional[str] = Field(
        default=None, description="Texto a ser incluído no rodapé do relatório"
    )
    no_results_found_text: Optional[str] = Field(
        default="Nenhum dos termos pesquisados foi encontrado nesta consulta",
        description="Texto a ser exibido quando não há resultados",
    )
    ai_report_config: Optional[AIReportConfig] = Field(
        default=None,
        description="Configuração específica para o uso de IA no resumo executivo. "
        "(Funcionalidade disponível apenas no INLABS)",
    )

class AIConfig(BaseModel):
    """Represents the AI configuration in the YAML file."""

    provider: AIProvider = Field(description="Nome do provedor da API de IA")

    api_key_var: str = Field(description="Variável do Airflow da chave da API de IA")

    model: str = Field(description="Modelo da API de IA")

    temperature: Optional[float] = Field(
        default=0.2,
        ge=0.0,
        le=1.0,
        description="Parâmetro de temperature para o gerador de IA. Valores entre 0 e 1.",
    )

    max_tokens: Optional[int] = Field(
        default=200, description="Número máximo de tokens para a resposta da IA."
    )




class DAGConfig(BaseModel):
    """Represents the DAG configuration in the YAML file."""

    id: str = Field(description="Nome único da DAG")
    description: str = Field(description="Descrição da DAG")
    tags: Optional[Set[str]] = Field(
        default={"dou", "generated_dag"},
        description="Conjunto de tags para filtragem da DAG no Airflow",
    )
    owner: Optional[list[str]] = Field(
        default=[], description="Lista de owners para filtragem da DAG no Airflow"
    )
    schedule: Optional[str] = Field(default=None, description="Expressão cron")
    dataset: Optional[str] = Field(default=None, description="Nome do Dataset")
    search: Union[list[SearchConfig], SearchConfig] = Field(
        description="Seção para definição da busca no Diário"
    )
    callback: Union[CallBacksConfig, None] = Field(
        default=None,
        description="Seção para definição dos endereços de e-mail de notificação",
    )
    doc_md: Optional[str] = Field(default=None, description="description")

    ai_config: Optional[AIConfig] = Field(
        default=None, description="Configurações de IA"
    )
    report: ReportConfig = Field(
        description="Aceita: `slack`, `discord`, `emails`, `attach_csv`, "
        "`subject`, `skip_null`"
    )

    @field_validator("search")
    @staticmethod
    def cast_to_list(
        search_param: Union[list[SearchConfig], SearchConfig],
    ) -> list[SearchConfig]:
        """Cast the value of "search" parameter to always be a list.
        If the yaml configuration file does not use a list, convert to
        a list with a single search.
        """
        if not isinstance(search_param, list):
            return [search_param]
        return search_param

    @field_validator("callback")
    def validate_callback(cls, value):
        if value is None:
            return None
        if isinstance(value, dict):
            return CallBacksConfig(**value)
        return value

    @field_validator("tags")
    @staticmethod
    def add_default_tags(tags_param: Optional[Set[str]]) -> Set[str]:
        """Add default tags to the list of tags."""
        tags_param.update({"dou", "generated_dag"})
        return tags_param

    @model_validator(mode="after")
    def validate_ai_config(self):
        for search in self.search:
            if (
                search.ai_search_config is not None
                and search.ai_search_config.use_ai_summary
                and not self.ai_config
            ):
                raise ValueError(
                    "O campo 'ai_config' deve ser fornecido quando 'use_ai_summary' é True."
                )

        return self


class RoDouConfig(BaseModel):
    """Represents the overall configuration in the YAML file."""

    dag: DAGConfig = Field(description="Instanciação da DAG")

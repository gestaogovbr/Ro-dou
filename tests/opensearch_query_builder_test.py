import pytest

from dags.ro_dou_src.utils.open_search.query_builder import OpenSearchQueryBuilder


@pytest.fixture
def query_builder() -> OpenSearchQueryBuilder:
    """Return a fresh OpenSearch query builder for each test."""
    return OpenSearchQueryBuilder()


def _texto_clause(query_body):
    """Return the first text clause from a generated query body."""
    return query_body["query"]["bool"]["must"][0]


def _collect_names(clause):
    """Collect all OpenSearch ``_name`` values from a nested clause."""
    names = []
    if isinstance(clause, dict):
        for key, value in clause.items():
            if key in {"match", "match_phrase"}:
                for field_query in value.values():
                    names.append(field_query["_name"])
            else:
                names.extend(_collect_names(value))
    elif isinstance(clause, list):
        for item in clause:
            names.extend(_collect_names(item))
    return names


def test_build_keeps_non_text_filters(query_builder):
    """Keep existing filter behavior while adding highlight to the query."""
    query_builder.payload = {
        "pubname": ["DO1"],
        "arttype": ["Portaria", "Resolução"],
        "pubdate": ["2024-04-01", "2024-04-02"],
    }

    assert query_builder.build() == {
        "query": {
            "bool": {
                "filter": [
                    {
                        "range": {
                            "pubdate": {
                                "gte": "2024-04-01",
                                "lte": "2024-04-02",
                            }
                        }
                    }
                ],
                "must": [
                    {"match_phrase": {"pubname": "DO1"}},
                    {
                        "bool": {
                            "should": [
                                {"match_phrase": {"arttype": "Portaria"}},
                                {"match_phrase": {"arttype": "Resolução"}},
                            ],
                            "minimum_should_match": 1,
                        }
                    },
                ],
            }
        },
        "highlight": {
            "pre_tags": ["<%%>"],
            "post_tags": ["</%%>"],
            "fields": {"texto_plain": {}},
        },
        "size": 200,
        "sort": [{"_score": "desc"}],
    }


def test_build_simple_text_query_uses_named_match_phrase(query_builder):
    """Build unquoted multi-word text as a named ``match_phrase`` clause."""
    query_builder.payload = {
        "texto": ["estrutura regimental"],
        "pubdate": ["2024-04-01"],
    }

    assert _texto_clause(query_builder.build()) == {
        "match_phrase": {
            "texto_plain": {
                "query": "estrutura regimental",
                "_name": "estrutura regimental",
            }
        }
    }


def test_build_morphological_text_query_uses_phrase_query(
    query_builder,
):
    """Keep multi-word text terms together when delegating to OpenSearch."""
    query_builder.payload = {
        "texto": ["Estrutura regimental"],
        "pubdate": ["2026-06-22"],
    }

    text_clause = _texto_clause(query_builder.build())

    assert text_clause == {
        "match_phrase": {
            "texto_plain": {
                "query": "Estrutura regimental",
                "_name": "Estrutura regimental",
            }
        }
    }


def test_build_and_query_uses_named_must_clauses(query_builder):
    """Build AND expressions as named ``must`` clauses."""
    query_builder.payload = {
        "texto": ["Resolução AND SEGES"],
        "pubdate": ["2024-04-01"],
    }

    assert _texto_clause(query_builder.build()) == {
        "bool": {
            "must": [
                {"match": {"texto_plain": {"query": "Resolução", "_name": "Resolução"}}},
                {"match": {"texto_plain": {"query": "SEGES", "_name": "SEGES"}}},
            ]
        }
    }


def test_build_or_query_uses_should_with_minimum_match(query_builder):
    """Build OR expressions as named ``should`` clauses."""
    query_builder.payload = {
        "texto": ["Resolução OR SEGES"],
        "pubdate": ["2024-04-01"],
    }

    assert _texto_clause(query_builder.build()) == {
        "bool": {
            "should": [
                {"match": {"texto_plain": {"query": "Resolução", "_name": "Resolução"}}},
                {"match": {"texto_plain": {"query": "SEGES", "_name": "SEGES"}}},
            ],
            "minimum_should_match": 1,
        }
    }


def test_build_not_query_uses_must_not(query_builder):
    """Build NOT expressions as named ``must_not`` clauses."""
    query_builder.payload = {
        "texto": ["Resolução AND NOT SEGES"],
        "pubdate": ["2024-04-01"],
    }

    assert _texto_clause(query_builder.build()) == {
        "bool": {
            "must": [
                {"match": {"texto_plain": {"query": "Resolução", "_name": "Resolução"}}},
            ],
            "must_not": [
                {"match": {"texto_plain": {"query": "SEGES", "_name": "SEGES"}}},
            ],
        }
    }


def test_build_quoted_phrase_preserves_single_named_term(query_builder):
    """Preserve quoted phrases as one named term."""
    query_builder.payload = {
        "texto": ['"estrutura regimental" AND SEGES'],
        "pubdate": ["2024-04-01"],
    }

    assert _texto_clause(query_builder.build()) == {
        "bool": {
            "must": [
                {
                    "match_phrase": {
                        "texto_plain": {
                            "query": "estrutura regimental",
                            "_name": "estrutura regimental",
                        }
                    }
                },
                {"match": {"texto_plain": {"query": "SEGES", "_name": "SEGES"}}},
            ]
        }
    }


def test_build_unquoted_phrase_inside_boolean_expression(query_builder):
    """Keep multi-word terms as phrases inside boolean expressions."""
    query_builder.payload = {
        "texto": ["Unidade regional AND SEGES"],
        "pubdate": ["2026-06-25"],
    }

    assert _texto_clause(query_builder.build()) == {
        "bool": {
            "must": [
                {
                    "match_phrase": {
                        "texto_plain": {
                            "query": "Unidade regional",
                            "_name": "Unidade regional",
                        }
                    }
                },
                {"match": {"texto_plain": {"query": "SEGES", "_name": "SEGES"}}},
            ]
        }
    }


def test_build_terms_ignore_uses_match_phrase(query_builder):
    """Exclude ignored terms as exact phrases, not broad query strings."""
    query_builder.payload = {
        "texto": ["Estrutura regimental"],
        "terms_ignore": ["Programa de Gestão de Desempenho"],
        "pubdate": ["2024-04-01"],
    }

    assert query_builder.build()["query"]["bool"]["must_not"] == [
        {"match_phrase": {"texto_plain": "Programa de Gestão de Desempenho"}}
    ]


def test_build_parentheses_preserve_boolean_precedence(query_builder):
    """Preserve parentheses and boolean precedence in generated clauses."""
    query_builder.payload = {
        "texto": ["(Resolução OR Portaria) AND NOT SEGES"],
        "pubdate": ["2024-04-01"],
    }

    assert _texto_clause(query_builder.build()) == {
        "bool": {
            "must": [
                {
                    "bool": {
                        "should": [
                            {
                                "match": {
                                    "texto_plain": {
                                        "query": "Resolução",
                                        "_name": "Resolução",
                                    }
                                }
                            },
                            {
                                "match": {
                                    "texto_plain": {
                                        "query": "Portaria",
                                        "_name": "Portaria",
                                    }
                                }
                            },
                        ],
                        "minimum_should_match": 1,
                    }
                },
            ],
            "must_not": [
                {"match": {"texto_plain": {"query": "SEGES", "_name": "SEGES"}}},
            ],
        }
    }


def test_all_final_text_terms_receive_name(query_builder):
    """Ensure every final text term receives an OpenSearch ``_name``."""
    query_builder.payload = {
        "texto": ['"estrutura regimental" AND (Resolução OR SEGES) AND NOT revogado'],
        "pubdate": ["2024-04-01"],
    }

    assert sorted(_collect_names(_texto_clause(query_builder.build())), key=str.lower) == [
        "estrutura regimental",
        "Resolução",
        "revogado",
        "SEGES",
    ]


def test_occurrence_scope_matches_only_outside_ignored_phrases(query_builder):
    """Filter by position with intervals while scoring with the regular match."""
    query_builder.payload = {
        "texto": ["Universidade Federal do Rio Grande"],
        "terms_ignore": [
            "Universidade Federal do Rio Grande do Sul",
            "Universidade Federal do Rio Grande do Norte",
        ],
        "terms_ignore_scope": "OCCURRENCE",
        "pubdate": ["2024-04-01"],
    }

    query_body = query_builder.build()

    def phrase(text):
        return {"match": {"query": text, "max_gaps": 0, "ordered": True}}

    assert "must_not" not in query_body["query"]["bool"]
    assert _texto_clause(query_body) == {
        "bool": {
            "must": [
                {
                    "match_phrase": {
                        "texto_plain": {"query": "Universidade Federal do Rio Grande"}
                    }
                }
            ],
            "filter": [
                {
                    "intervals": {
                        "texto_plain": {
                            "_name": "Universidade Federal do Rio Grande",
                            "match": {
                                "query": "Universidade Federal do Rio Grande",
                                "max_gaps": 0,
                                "ordered": True,
                                "filter": {
                                    "not_overlapping": {
                                        "any_of": {
                                            "intervals": [
                                                phrase(
                                                    "Universidade Federal do Rio Grande do Sul"
                                                ),
                                                phrase(
                                                    "Universidade Federal do Rio Grande do Norte"
                                                ),
                                            ]
                                        }
                                    }
                                },
                            },
                        }
                    }
                }
            ],
        }
    }


def test_occurrence_scope_applies_to_every_term_of_the_expression(query_builder):
    """Apply the occurrence filter to positive and negated terms alike."""
    query_builder.payload = {
        "texto": ["câmara & portaria ! edital"],
        "terms_ignore": ["câmara dos deputados"],
        "terms_ignore_scope": "OCCURRENCE",
        "pubdate": ["2024-04-01"],
    }

    clause = _texto_clause(query_builder.build())

    def interval_names(node):
        if isinstance(node, dict):
            if "intervals" in node and "texto_plain" in node["intervals"]:
                return [node["intervals"]["texto_plain"]["_name"]]
            return [n for value in node.values() for n in interval_names(value)]
        if isinstance(node, list):
            return [n for value in node for n in interval_names(value)]
        return []

    assert sorted(interval_names(clause)) == ["câmara", "edital", "portaria"]
    assert interval_names(clause["bool"]["must_not"]) == ["edital"]


def test_publication_scope_keeps_excluding_the_whole_publication(query_builder):
    """The explicit default scope generates the same query as no scope at all."""
    payload = {
        "texto": ["câmara"],
        "terms_ignore": ["câmara dos deputados"],
        "pubdate": ["2024-04-01"],
    }
    query_builder.payload = payload
    without_scope = query_builder.build()
    query_builder.payload = {**payload, "terms_ignore_scope": "PUBLICATION"}

    assert query_builder.build() == without_scope

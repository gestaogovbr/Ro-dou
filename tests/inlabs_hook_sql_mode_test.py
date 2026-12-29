"""Tests for the legacy PostgreSQL INLABS search mode."""


from hooks.inlabs_hook_sql_mode import INLABSSQLModeHook

def test_generate_sql_escapes_apostrophe_in_search_term():
    queries = INLABSSQLModeHook._generate_sql(
        {
            "texto": ["Sant'Anna"],
            "pubdate": ["2026-09-23"],
        }
    )

    assert r"dou_inlabs.unaccent('(?<!\w)Sant''Anna(?!\w)')" in queries["select"]


def test_generate_sql_occurrence_scope_searches_outside_ignored_terms():
    """Ignored terms are blanked out of the searched text, not filtered out."""
    select = INLABSSQLModeHook._generate_sql(
        {
            "texto": ["câmara", "senado & sessão"],
            "terms_ignore": ["câmara dos deputados", "Sant'Anna"],
            "terms_ignore_scope": "ocorrencia",
            "pubdate": ["2026-09-23"],
        }
    )["select"]

    # The text is cleaned once per publication, not once per term.
    assert select.count("regexp_replace(") == 1
    assert (
        r"regexp_replace(dou_inlabs.unaccent(texto), dou_inlabs.unaccent("
        r"'(?<!\w)(?:câmara dos deputados|Sant''Anna)(?!\w)'), ' # ', 'gi')"
        " AS searched_text"
    ) in select
    assert "!~*" not in select
    for term in ("câmara", "senado", "sessão"):
        assert (
            rf"searched_text ~* dou_inlabs.unaccent('(?<!\w){term}(?!\w)')" in select
        )


def test_generate_sql_publication_scope_keeps_excluding_the_whole_publication():
    """The explicit default scope generates the same SQL as no scope at all."""
    payload = {
        "texto": ["câmara"],
        "terms_ignore": ["câmara dos deputados"],
        "pubdate": ["2026-09-23"],
    }
    without_scope = INLABSSQLModeHook._generate_sql(payload)["select"]

    assert (
        r"dou_inlabs.unaccent(texto) !~* dou_inlabs.unaccent('(?<!\w)câmara dos deputados(?!\w)')"
        in without_scope
    )
    assert (
        INLABSSQLModeHook._generate_sql(
            {**payload, "terms_ignore_scope": "publicacao"}
        )["select"]
        == without_scope
    )


def test_generate_sql_occurrence_scope_skips_blank_ignored_terms():
    """A blank item would turn the pattern into one that matches anything."""
    payload = {
        "texto": ["câmara"],
        "terms_ignore": ["câmara dos deputados", "", " "],
        "terms_ignore_scope": "ocorrencia",
        "pubdate": ["2026-09-23"],
    }

    select = INLABSSQLModeHook._generate_sql(payload)["select"]

    assert r"'(?<!\w)(?:câmara dos deputados)(?!\w)'" in select


def test_generate_sql_occurrence_scope_treats_ignored_terms_as_plain_text():
    """Punctuation must neither act as a regex nor break the query."""
    select = INLABSSQLModeHook._generate_sql(
        {
            "texto": ["FURG"],
            "terms_ignore": ["Rio Grande (FURG)", "Petrobras S.A."],
            "terms_ignore_scope": "ocorrencia",
            "pubdate": ["2026-09-23"],
        }
    )["select"]

    assert r"(?:Rio Grande \(FURG\)|Petrobras S\.A\.)" in select


def test_generate_sql_search_terms_treat_punctuation_as_plain_text():
    """Punctuation in a search term must neither act as a regex nor stop the match."""
    select = INLABSSQLModeHook._generate_sql(
        {
            "texto": ["Petrobras S.A.", "R$ 1.000,00"],
            "pubdate": ["2026-09-23"],
        }
    )["select"]

    assert r"dou_inlabs.unaccent('(?<!\w)Petrobras S\.A\.(?!\w)')" in select
    assert r"dou_inlabs.unaccent('(?<!\w)R\$ 1\.000,00(?!\w)')" in select


def test_generate_sql_operator_sub_terms_treat_punctuation_as_plain_text():
    select = INLABSSQLModeHook._generate_sql(
        {
            "texto": ["designar & R$ 100"],
            "pubdate": ["2026-09-23"],
        }
    )["select"]

    assert (
        r"(dou_inlabs.unaccent(texto) ~* dou_inlabs.unaccent('(?<!\w)designar(?!\w)')"
        r" AND dou_inlabs.unaccent(texto) ~* dou_inlabs.unaccent('(?<!\w)R\$ 100(?!\w)'))"
    ) in select


def test_generate_sql_operators_keep_working():
    select = INLABSSQLModeHook._generate_sql(
        {
            "texto": ["(MGI | ministério) & designar ! paraná"],
            "pubdate": ["2026-09-23"],
        }
    )["select"]

    assert (
        r"((dou_inlabs.unaccent(texto) ~* dou_inlabs.unaccent('(?<!\w)MGI(?!\w)')"
        r" OR dou_inlabs.unaccent(texto) ~* dou_inlabs.unaccent('(?<!\w)ministério(?!\w)'))"
        r" AND dou_inlabs.unaccent(texto) ~* dou_inlabs.unaccent('(?<!\w)designar(?!\w)')"
        r" AND dou_inlabs.unaccent(texto) !~* dou_inlabs.unaccent('(?<!\w)paraná(?!\w)'))"
    ) in select


def test_generate_sql_publication_scope_treats_ignored_terms_as_plain_text():
    select = INLABSSQLModeHook._generate_sql(
        {
            "texto": ["FURG"],
            "terms_ignore": ["Rio Grande (FURG)"],
            "pubdate": ["2026-09-23"],
        }
    )["select"]

    assert (
        r"dou_inlabs.unaccent(texto) !~* "
        r"dou_inlabs.unaccent('(?<!\w)Rio Grande \(FURG\)(?!\w)')"
    ) in select


def test_generate_sql_parentheses_without_operators_are_plain_text():
    """A term like "... (SUS)" must not break the query."""
    select = INLABSSQLModeHook._generate_sql(
        {
            "texto": ["Sistema Único de Saúde (SUS)"],
            "pubdate": ["2026-09-23"],
        }
    )["select"]

    assert (
        r"dou_inlabs.unaccent(texto) ~* "
        r"dou_inlabs.unaccent('(?<!\w)Sistema Único de Saúde \(SUS\)(?!\w)')"
    ) in select


def test_report_text_terms_split_only_terms_with_operators():
    assert INLABSSQLModeHook._report_text_terms(
        [
            "Sistema Único de Saúde (SUS)",
            "(MGI | ministério) & designar ! paraná",
            " ANS ",
            "",
            "   ",
        ]
    ) == ["Sistema Único de Saúde (SUS)", "MGI", "ministério", "designar", "ANS"]

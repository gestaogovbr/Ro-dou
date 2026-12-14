"""Tests for the legacy PostgreSQL INLABS search mode."""


from hooks.inlabs_hook_sql_mode import INLABSSQLModeHook

def test_generate_sql_escapes_apostrophe_in_search_term():
    queries = INLABSSQLModeHook._generate_sql(
        {
            "texto": ["Sant'Anna"],
            "pubdate": ["2026-09-23"],
        }
    )

    assert r"dou_inlabs.unaccent('\ySant''Anna\y')" in queries["select"]


def test_generate_sql_occurrence_scope_searches_outside_ignored_terms():
    """Ignored terms are blanked out of the searched text, not filtered out."""
    select = INLABSSQLModeHook._generate_sql(
        {
            "texto": ["câmara", "senado & sessão"],
            "terms_ignore": ["câmara dos deputados", "Sant'Anna"],
            "terms_ignore_scope": "OCCURRENCE",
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
        assert rf"searched_text ~* dou_inlabs.unaccent('\y{term}\y')" in select


def test_generate_sql_publication_scope_keeps_excluding_the_whole_publication():
    """The explicit default scope generates the same SQL as no scope at all."""
    payload = {
        "texto": ["câmara"],
        "terms_ignore": ["câmara dos deputados"],
        "pubdate": ["2026-09-23"],
    }
    without_scope = INLABSSQLModeHook._generate_sql(payload)["select"]

    assert (
        r"dou_inlabs.unaccent(texto) !~* dou_inlabs.unaccent('\ycâmara dos deputados\y')"
        in without_scope
    )
    assert (
        INLABSSQLModeHook._generate_sql(
            {**payload, "terms_ignore_scope": "PUBLICATION"}
        )["select"]
        == without_scope
    )


def test_generate_sql_occurrence_scope_skips_blank_ignored_terms():
    """A blank item would turn the pattern into one that matches anything."""
    payload = {
        "texto": ["câmara"],
        "terms_ignore": ["câmara dos deputados", "", " "],
        "terms_ignore_scope": "OCCURRENCE",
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
            "terms_ignore_scope": "OCCURRENCE",
            "pubdate": ["2026-09-23"],
        }
    )["select"]

    assert r"(?:Rio Grande \(FURG\)|Petrobras S\.A\.)" in select

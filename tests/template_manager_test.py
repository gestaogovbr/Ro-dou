"""Testes dos filtros de sanitização usados nos templates de e-mail."""

import pytest
from bs4 import BeautifulSoup

from dags.ro_dou_src.notification.templateManager import safe_url, sanitize_html


class TestSanitizeHtml:
    @pytest.mark.parametrize("with_sections", [False, True])
    def test_keeps_table_structure(self, with_sections):
        header = '<tr><th colspan="2">Itens</th></tr>'
        body = (
            '<tr><td rowspan="2"><span class="highlight">Termo</span></td>'
            '<td><strong>Primeiro</strong></td></tr><tr><td>Segundo</td></tr>'
        )
        if with_sections:
            content = (
                f'<caption>Resultado</caption><thead>{header}</thead>'
                f'<tbody>{body}</tbody><tfoot><tr><td>Total</td></tr></tfoot>'
            )
        else:
            content = header + body

        soup = BeautifulSoup(sanitize_html(f'<table>{content}</table>'), 'html.parser')
        table = soup.find('table')

        assert table is not None
        assert [cell.get_text() for cell in table.find_all(['th', 'td'])] == (
            ['Itens', 'Termo', 'Primeiro', 'Segundo'] + (['Total'] if with_sections else [])
        )
        assert table.th['colspan'] == '2'
        assert table.td['rowspan'] == '2'
        assert table.select_one('td span.highlight').text == 'Termo'
        assert table.select_one('td strong').text == 'Primeiro'
        assert len(table.find_all('tr')) == (4 if with_sections else 3)
        if with_sections:
            assert table.caption.text == 'Resultado'
            assert table.thead.th.text == 'Itens'
            assert table.tbody.td.text == 'Termo'
            assert table.tfoot.td.text == 'Total'

    @pytest.mark.parametrize('tag', ['th', 'td'])
    @pytest.mark.parametrize('attribute', ['colspan', 'rowspan'])
    @pytest.mark.parametrize('value', ['', '0', '000', '-1', '+2', '1.5', '2px', ' 2 ', '٢'])
    def test_removes_invalid_cell_spans(self, tag, attribute, value):
        result = sanitize_html(
            f'<table><tr><{tag} {attribute}="{value}">Texto</{tag}></tr></table>'
        )
        cell = BeautifulSoup(result, 'html.parser').find(tag)

        assert cell.text == 'Texto'
        assert attribute not in cell.attrs

    def test_removes_unsafe_content_inside_table(self):
        result = sanitize_html(
            '<table style="display:none" background="https://tracker.example/bg">'
            '<tr onclick="alert(1)"><td colspan="2" class="evil" style="color:red">'
            '<a href="javascript:alert(1)">Texto</a>'
            '<img src="https://tracker.example/pixel" onerror="alert(1)">'
            '<script>alert(1)</script><style>td{display:none}</style>'
            '<span class="highlight" onclick="alert(1)">Termo</span>'
            '</td></tr></table>'
        )
        table = BeautifulSoup(result, 'html.parser').table

        assert table.get_text() == 'TextoTermo'
        assert table.attrs == {}
        assert table.tr.attrs == {}
        assert table.td.attrs == {'colspan': '2'}
        assert table.span.attrs == {'class': ['highlight']}
        assert table.find(['a', 'img', 'script', 'style']) is None
        assert 'tracker.example' not in result
        assert 'alert(1)' not in result

    @pytest.mark.parametrize("value", [None, ""])
    def test_empty_value(self, value):
        assert sanitize_html(value) == ""

    def test_removes_link_but_keeps_text(self):
        result = sanitize_html('<a href="https://evil.example">clique aqui</a>')

        assert "<a" not in result
        assert "evil.example" not in result
        assert "clique aqui" in result

    def test_removes_remote_image(self):
        result = sanitize_html('texto <img src="https://tracker.example/x.png">')

        assert "<img" not in result
        assert "tracker.example" not in result
        assert "texto" in result

    def test_removes_script_and_style_content(self):
        result = sanitize_html("<script>alert(1)</script><style>p{}</style>ok")

        assert result == "ok"

    def test_keeps_highlight_span(self):
        result = sanitize_html("<span class='highlight'>termo</span>")

        assert result == '<span class="highlight">termo</span>'

    def test_removes_other_span_attributes(self):
        result = sanitize_html(
            '<span class="phishing" style="display:none" onclick="x()">termo</span>'
        )

        assert result == "<span>termo</span>"

    def test_keeps_basic_formatting(self):
        value = "<p>linha 1<br>linha <strong>2</strong> <em>3</em></p>"

        assert sanitize_html(value) == value


class TestSafeUrl:
    @pytest.mark.parametrize(
        "url",
        [
            "https://www.in.gov.br/web/dou/-/extrato-342504508",
            "http://pesquisa.in.gov.br/imprensa/jsp/visualiza/index.jsp",
            "https://querido-diario.nyc3.cdn.digitaloceanspaces.com/4106902/x",
        ],
    )
    def test_accepts_http_urls(self, url):
        assert safe_url(url) == url

    @pytest.mark.parametrize(
        "url",
        [
            None,
            "",
            "javascript:alert(1)",
            " JavaScript:alert(1)",
            "data:text/html;base64,PHNjcmlwdD4=",
            "mailto:alguem@example.com",
            "//evil.example/path",
            "/web/dou/-/relativo",
            "https://",
            "http://[invalid",
        ],
    )
    def test_rejects_non_http_urls(self, url):
        assert safe_url(url) == ""

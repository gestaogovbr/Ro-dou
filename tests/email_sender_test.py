from collections import namedtuple
from unittest.mock import patch

from bs4 import BeautifulSoup

import pytest
import apprise

from dags.ro_dou_src.notification.email_sender import EmailSender

from notification.isender import ISender

@pytest.fixture
def mock_report_config():
    """Mock ReportConfig for testing"""
    MockReportConfig = namedtuple(
        "MockReportConfig",
        [
            "hide_filters",
            "header_text",
            "footer_text",
            "no_results_found_text"
        ]
    )
    return MockReportConfig(
        hide_filters=False,
        header_text="Test Header",
        footer_text="Test Footer",
        no_results_found_text="Nenhum resultado encontrado"
    )

@pytest.fixture
def mock_report_config_with_executive_summary():
    """Mock ReportConfig for testing"""
    MockReportConfig = namedtuple(
        "MockReportConfig",
        [
            "hide_filters",
            "header_text",
            "footer_text",
            "no_results_found_text",
            "executive_summary"
        ]
    )
    return MockReportConfig(
        hide_filters=False,
        header_text="Test Header",
        footer_text="Test Footer",
        no_results_found_text="Nenhum resultado encontrado",
        executive_summary="Resumo Executivo"
    )

@pytest.fixture
def mock_report_config_send_email():
    """Mock ReportConfig for testing"""
    MockReportConfig = namedtuple(
        "MockReportConfig",
        [
            "hide_filters",
            "subject",
            "skip_null",
            "emails",
            "attach_csv",
            "header_text",
            "footer_text",
            "no_results_found_text"
        ]
    )
    return MockReportConfig(
        hide_filters=False,
        subject="Test Subject",
        skip_null=False,
        emails=["teste@gestao.gov.br"],
        attach_csv=False,
        header_text="Test Header",
        footer_text="Test Footer",
        no_results_found_text="Nenhum resultado encontrado"
    )

class TestEmailSenderInit:
    def test_init_with_valid_config(self, mock_report_config):
        sender = EmailSender(mock_report_config)

        assert isinstance(sender, ISender)


class TestEmailSenderProcessing:
    @pytest.mark.parametrize(
        'flags, label',
        [
            ({'full_text': True}, 'full-text'),
            ({'has_ementa': True}, 'ementa'),
            ({'ai_generated': True}, 'ia'),
            ({}, 'recort'),
        ],
    )
    @patch('dags.ro_dou_src.notification.email_sender.send_email')
    def test_sends_sanitized_table(
        self, mock_send_email, mock_report_config_send_email, flags, label
    ):
        sender = EmailSender(mock_report_config_send_email)
        document = {
            'section': 'Seção 3',
            'title': 'Documento sintético',
            'href': 'https://example.com/documento',
            'date': '02/09/2021',
            'abstract': (
                '<table style="display:none"><caption>Itens</caption>'
                '<thead><tr><th colspan="2">Descrição</th></tr></thead>'
                '<tbody><tr><td rowspan="2"><%%>termo</%%></td>'
                '<td onclick="alert(1)">Primeiro'
                '<a href="https://evil.example">link</a>'
                '<img src="https://tracker.example/pixel">'
                '<script>alert(1)</script><style>td{display:none}</style>'
                '</td></tr><tr><td>Segundo</td></tr></tbody></table>'
            ),
            **flags,
        }
        report = [{
            'header': 'Seção 3',
            'department': [],
            'department_ignore': [],
            'pubtype': [],
            'result': {'single_group': {'all_publications': {'single_department': [document]}}},
        }]

        sender.send_report(search_report=report, report_date='2024-04-01')

        mock_send_email.assert_called_once()
        content = mock_send_email.call_args.kwargs['html_content']
        abstract = BeautifulSoup(content, 'html.parser').select_one('div.abstract')
        assert abstract.select_one(f'span.tag.{label}') is not None
        table = abstract.table
        assert table is not None
        assert table.caption.text == 'Itens'
        assert table.thead.th['colspan'] == '2'
        assert table.tbody.td['rowspan'] == '2'
        assert [cell.get_text(strip=True) for cell in table.select('tbody td')] == [
            'termo', 'Primeirolink', 'Segundo',
        ]
        assert table.select_one('td span.highlight').text == 'termo'
        assert table.attrs == {}
        assert table.find(['a', 'img', 'script', 'style']) is None
        assert not table.select('[onclick], [style]')
        assert 'evil.example' not in content
        assert 'tracker.example' not in content
        assert 'alert(1)' not in content

    def test_generate_email_content(self, mock_report_config):
        sender = EmailSender(mock_report_config)

        sender.search_report = [
            {
                "header": "Seção 3",
                "department": ["Departamento A"],
                "department_ignore": ["Departamento B"],
                "pubtype": ["Tipo 1", "Tipo 2"],
                "result": {
                    "group_1": {
                        "term_1": {
                            "Department A": [
                                {
                                    "section": "Seção 3",
                                    "title": "EXTRATO DE COMPROMISSO",
                                    "href": "https://www.in.gov.br/web/dou/-/extrato-de-compromisso-342504508",
                                    "abstract": "ALESSANDRO GLAUCO DOS ANJOS DE VASCONCELOS - Secretário-Executivo Adjunto...",
                                    "date": "02/09/2021",
                                    "arttype": [
                                        "Edital",
                                        "Ata",
                                        "Portaria",
                                    ],
                                },
                            ],
                        },
                    },
                },
            },
        ]

        email_content = sender._generate_email_content()

        soup = BeautifulSoup(email_content, 'html.parser')

        # Procurar por elementos específicos
        abstract = soup.find("div", class_="abstract")
        date = soup.find('div', string='02/09/2021')
        footer = soup.find('div', class_='ext_footer')

        assert abstract is not None
        assert abstract.find("span", class_="recort") is not None
        assert abstract.text.strip() == 'Recorte: ALESSANDRO GLAUCO DOS ANJOS DE VASCONCELOS - Secretário-Executivo Adjunto...'
        assert date is not None
        assert date.text == '02/09/2021'
        assert footer is not None

    @patch('dags.ro_dou_src.notification.email_sender.send_email')
    def test_generate_email_content_with_executive_summary(
        self, mock_send_email, mock_report_config_send_email
    ):
        sender = EmailSender(mock_report_config_send_email)
        report = [
            {
                "header": "Seção 3",
                "department": [],
                "department_ignore": [],
                "pubtype": [],
                "result": {
                    "single_group": {
                        "all_publications": {
                            "single_department": [
                                {
                                    "section": "Seção 3",
                                    "title": "Documento de teste",
                                    "href": "https://example.com/documento",
                                    "abstract": None,
                                    "date": "02/09/2021",
                                }
                            ]
                        }
                    }
                },
            }
        ]

        sender.send(
            search_report=report,
            report_date="2024-04-01",
            executive_summary="**Resumo executivo gerado pela IA**",
        )

        email_content = mock_send_email.call_args.kwargs["html_content"]
        soup = BeautifulSoup(email_content, "html.parser")
        summary = soup.find("div", class_="executive-summary")

        assert summary is not None
        assert summary.find("h3").text == "Resumo Executivo"
        assert summary.find("strong").text == "Resumo executivo gerado pela IA"

    @patch('dags.ro_dou_src.notification.email_sender.send_email')
    def test_external_content_is_sanitized(
        self, mock_send_email, mock_report_config_send_email
    ):
        sender = EmailSender(mock_report_config_send_email)
        report = [
            {
                "header": "Seção 3",
                "department": [],
                "department_ignore": [],
                "pubtype": [],
                "result": {
                    "single_group": {
                        "all_publications": {
                            "single_department": [
                                {
                                    "section": "QD - Edição ordinária <img src='https://tracker.example/s.png'>",
                                    "title": "Município <a href='https://evil.example'>X</a>",
                                    "href": "javascript:alert(1)",
                                    "abstract": (
                                        "<p>O <%%>termo</%%> e o <span class='highlight'>outro</span> "
                                        "<a href='https://evil.example'>clique aqui</a>"
                                        "<img src='https://tracker.example/x.png'></p>"
                                    ),
                                    "date": "02/09/2021",
                                }
                            ]
                        }
                    }
                },
            }
        ]

        sender.send_report(search_report=report, report_date="2024-04-01")

        email_content = mock_send_email.call_args.kwargs["html_content"]
        soup = BeautifulSoup(email_content, "html.parser")
        result_body = soup.find("div", class_="result-body")

        assert "evil.example" not in email_content
        assert "tracker.example" not in email_content
        assert "javascript:" not in email_content
        assert result_body.find("img") is None
        assert result_body.find("a") is None
        assert soup.find("span", class_="document-title").text == "Município X"

        abstract = soup.find("div", class_="abstract")
        highlights = [s.text for s in abstract.find_all("span", class_="highlight")]
        assert highlights == ["termo", "outro"]
        assert "clique aqui" in abstract.text

    def test_get_csv_tempfile(self, mock_report_config):
        sender = EmailSender(mock_report_config)
        sender.search_report = [
            {
                "header": "Seção 3",
                "department": ["Departamento A"],
                "department_ignore": ["Departamento B"],
                "pubtype": ["Tipo 1", "Tipo 2"],
                "result": {
                    "group_1": {
                        "term_1": {
                            "Department A": [
                                {
                                    "section": "Seção 3",
                                    "title": "EXTRATO DE COMPROMISSO",
                                    "href": "https://www.in.gov.br/web/dou/-/extrato-de-compromisso-342504508",
                                    "abstract": "ALESSANDRO GLAUCO DOS ANJOS DE VASCONCELOS - Secretário-Executivo Adjunto...",
                                    "date": "02/09/2021",
                                    "arttype": [
                                        "Edital",
                                        "Ata",
                                        "Portaria",
                                    ],
                                },
                            ],
                        },
                    },
                },
            },
        ]
        csv_file = sender.get_csv_tempfile()
        assert csv_file is not None
        assert csv_file.name.endswith('.csv')

    @patch('dags.ro_dou_src.notification.email_sender.send_email')
    def test_send_email(self, mock_send_email, mock_report_config_send_email):
        sender = EmailSender(mock_report_config_send_email)
        report = [
            {
                "header": "Seção 3",
                "department": ["Departamento A"],
                "department_ignore": ["Departamento B"],
                "pubtype": ["Tipo 1", "Tipo 2"],
                "result": {
                    "group_1": {
                        "term_1": {
                            "Department A": [
                                {
                                    "section": "Seção 3",
                                    "title": "EXTRATO DE COMPROMISSO",
                                    "href": "https://www.in.gov.br/web/dou/-/extrato-de-compromisso-342504508",
                                    "abstract": "ALESSANDRO GLAUCO DOS ANJOS DE VASCONCELOS - Secretário-Executivo Adjunto...",
                                    "date": "02/09/2021",
                                    "arttype": [
                                        "Edital",
                                        "Ata",
                                        "Portaria",
                                    ],
                                },
                            ],
                        },
                    },
                },
            },
        ]

        result = sender.send(search_report=report, report_date="2024-04-01")

        # Verifica que send_email foi chamado exatamente 1 vez
        assert mock_send_email.call_count == 1

        # Verifica os argumentos da chamada
        call_args = mock_send_email.call_args
        assert call_args[1]['to'] == ["teste@gestao.gov.br"]
        assert "Test Subject - DOs de 2024-04-01" == call_args[1]['subject']
        assert 'html_content' in call_args[1]
        assert call_args[1]['mime_charset'] == 'utf-8'

        # O método send não retorna nada quando envia o email
        assert result is None

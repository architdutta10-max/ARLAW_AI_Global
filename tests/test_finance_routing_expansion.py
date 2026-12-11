import pytest
from app import llm

ROUTER = llm.classify_task

@pytest.mark.parametrize('question', [
    'What is union trade?',
    'What is a trade union?',
    'Explain international trade.',
    'What is banking?',
    'Explain personal finance.',
    'What is corporate finance?',
    'How does the stock market work?',
    'Explain investment risk.',
    'What are mutual funds?',
    'What is inflation?',
    'Explain GDP.',
    'What is monetary policy?',
    'What is fiscal policy?',
    'What are imports and exports?',
    'What is insurance?',
    'Explain working capital.',
    'What is financial accounting?',
    'What is GST?',
    'What is taxation?',
])
def test_financial_questions_route_to_finance_specialist(question):
    expected = (
        "economics"
        if question in {
            "Explain international trade.",
            "What is inflation?",
            "Explain GDP.",
            "What is monetary policy?",
            "What is fiscal policy?",
        }
        else "finance_tax"
    )
    assert ROUTER(question) == expected, question


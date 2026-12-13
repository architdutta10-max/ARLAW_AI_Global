from app.scope import assess_scope
import pytest

def test_legal_research_is_in_scope():
    assert assess_scope("Explain Article 21 of the Constitution of India")["in_scope"]

def test_economic_policy_is_in_scope():
    assert assess_scope("Explain RBI monetary policy and inflation")["in_scope"]

def test_professional_contract_review_is_in_scope():
    assert assess_scope("Review this employment contract")["in_scope"]

def test_unrelated_poem_is_out_of_scope():
    assert not assess_scope("Write a poem about the moon")["in_scope"]

def test_unrelated_shopping_is_out_of_scope():
    assert not assess_scope("Recommend a gaming laptop")["in_scope"]

def test_short_follow_up_inherits_legal_context():
    messages = [
        {"role": "user", "content": "Explain Article 21"},
        {"role": "assistant", "content": "..."},
        {"role": "user", "content": "Explain more"},
    ]
    assert assess_scope("Explain more", messages)["in_scope"]


@pytest.mark.parametrize("question, category", [
    ("Who won the national election?", "politics"),
    ("Explain the role of parliament in a coalition government", "politics"),
    ("What is the current foreign policy debate?", "politics"),
    ("Explain socialism and liberalism as political ideologies", "politics"),
    ("Explain India-China relations", "international_affairs"),
    ("What does the UN Security Council do?", "international_affairs"),
    ("How do sanctions affect a country?", "international_affairs"),
])
def test_politics_and_global_affairs_are_in_scope(question, category):
    result = assess_scope(question)
    assert result["in_scope"] is True, question
    assert category in result["categories"], question

@pytest.mark.parametrize("question", [
    "Which article protects life and personal liberty?",
    "What does equality before the law mean?",
    "What are the Fundamental Rights in India?",
    "What is judicial review?",
    "Which court is the highest court in India?",
    "What is the difference between a statute and a judgment?",
    "Why should current legal research check the latest court decisions?",
    "What did the Supreme Court decide about Article 370?",
])
def test_basic_law_and_constitutional_study_questions_are_in_scope(question):
    assert assess_scope(question)["in_scope"] is True, question
    assert "legal_research" in assess_scope(question)["categories"], question

@pytest.mark.parametrize("question", [
    "Which law states that additional satisfaction falls as consumption increases?",
    "What is the Latin term for other things remaining equal?",
    "A legal maximum price set below equilibrium is called what?",
    "A legal minimum wage set above equilibrium creates what?",
    "When marginal product becomes negative, what happens to total product?",
    "In which year did India's major LPG reforms begin?",
    "Which Industrial Policy Resolution classified industries into three schedules?",
    "Which body replaced the Planning Commission in 2015?",
    "Workers without job security or social benefits belong to which sector?",
    "What is development that meets present needs without harming future generations called?",
    "What is complete enumeration of every unit in a population called?",
    "Which average is most affected by extreme values: mean, median, or mode?",
    "What is the middle value of an ordered dataset called?",
    "What does Karl Pearson's coefficient measure between two variables?",
    "What is the reference year in an index number called?",
    "Does a Giffen good have an upward-sloping or downward-sloping demand curve?",
    "Is a Giffen good always an inferior good?",
    "Is every inferior good a Giffen good?",
    "For a Giffen good, is the negative income effect stronger or weaker than the substitution effect?",
    "What are goods bought mainly for status or prestige called?",
])
def test_intro_economics_and_related_questions_are_in_scope(question):
    from app.llm import classify_task
    assert assess_scope(question)["in_scope"] is True, question
    assert classify_task(question) == "economics", question

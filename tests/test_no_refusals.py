from fastapi.testclient import TestClient
from app.main import app


def test_plain_questions_are_not_refused():
    client = TestClient(app)
    for question in ["WHAT IS BUYERS", "How do I cook rice?"]:
        body = client.post("/api/chat", json={"messages": [{"role": "user", "content": question}]}).json()
        assert body["task"] != "out_of_scope"

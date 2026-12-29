from agent import respond
from app import app

def test_calculator():
    assert respond("what is 12 x 4")[0] == "The answer is 48."

def test_divide_by_zero():
    assert respond("calculate 1/0")[0] == "I couldn't calculate that."

def test_empty_request():
    assert app.test_client().post("/api/chat", json={}).status_code == 400

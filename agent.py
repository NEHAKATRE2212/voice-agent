"""A small agent: route to a tool first, otherwise ask an LLM."""
import ast, operator, os, re
from datetime import datetime
import requests

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Mod: operator.mod}

def calculate(expr):
    def ev(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return -ev(n.operand)
        raise ValueError("unsupported")
    return ev(ast.parse(expr, mode="eval").body)

def ask_llm(text, history):
    url = os.getenv("LLM_URL", "http://localhost:11434/v1/chat/completions")
    key = os.getenv("LLM_API_KEY", "")
    messages = [{"role": "system", "content": "You are a voice assistant. Reply in 1-3 short plain sentences."},
                *history, {"role": "user", "content": text}]
    try:
        r = requests.post(url, timeout=60,
                          headers={"Authorization": f"Bearer {key}"} if key else {},
                          json={"model": os.getenv("LLM_MODEL", "llama3.2"), "messages": messages})
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()
    except (requests.RequestException, KeyError, IndexError, ValueError):
        return "I can't reach the language model. Check that Ollama is running or your API settings."

def respond(text, history=()):
    t = text.lower().strip(" ?.!")
    if re.search(r"\b(what time is it|what is the time|current time)\b", t):
        return datetime.now().strftime("It's %I:%M %p."), "clock"
    if re.search(r"\b(today's date|what is the date|what's the date)\b", t):
        return datetime.now().strftime("Today is %A, %d %B %Y."), "calendar"
    m = re.match(r"(?:what is |what's |calculate )?([\d\s.+\-*/%()x]+)$", t)
    if m and re.search(r"\d\s*[+\-*/%x]\s*[\d(]", m.group(1)):
        try:
            return f"The answer is {calculate(m.group(1).replace('x', '*').strip()):g}.", "calculator"
        except (ValueError, SyntaxError, ZeroDivisionError, OverflowError):
            return "I couldn't calculate that.", "calculator"
    return ask_llm(text, list(history)), "llm"

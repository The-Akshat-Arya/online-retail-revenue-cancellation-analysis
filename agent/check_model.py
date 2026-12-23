import time

import ollama

from config import MODEL
from tools.analysis import TOOLS

CASES = [
    ("What were our total gross sales?", "overall_kpis", {}),
    ("What is the order cancellation rate?", "overall_kpis", {}),
    ("Which countries generated the highest revenue?", "top_countries", {}),
    ("Top 3 countries by sales, not counting the UK", "top_countries", {"limit": 3, "exclude_uk": True}),
    ("How did sales change month by month?", "monthly_trend", {}),
    ("What are the 5 best selling products?", "top_products", {"limit": 5}),
    ("Which products lose the most money to cancellations?", "cancelled_products", {}),
    ("What is the weather in London?", None, {}),
]

SYSTEM = "You answer questions about an online retailer's sales data. Only use a tool if the question is about that data."

passed = 0

for question, expected, params in CASES:
    start = time.time()
    reply = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}],
        tools=TOOLS,
        options={"temperature": 0},
    )
    calls = reply.message.tool_calls or []
    name = calls[0].function.name if calls else None
    args = dict(calls[0].function.arguments) if calls else {}
    ok = name == expected and all(str(args.get(k)).lower() == str(v).lower() for k, v in params.items())
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}  {time.time() - start:5.1f}s  {question}  ->  {name} {args}")

print(f"\n{passed}/{len(CASES)} passed")

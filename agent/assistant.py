import inspect
import json

import ollama

from config import MODEL
from guard import unsupported_numbers
from tools.analysis import TOOLS

FUNCTIONS = {tool.__name__: tool for tool in TOOLS}

ROUTER = "Pick the tool that answers the question about an online retailer's sales data. If no data tool can answer it, pick cannot_answer."

EXPLAINER = (
    "Answer the question in a few short sentences using only the tool result. "
    "Copy figures exactly as given. Do not calculate, estimate or round. "
    "Money is in British pounds."
)

OUT_OF_SCOPE = "I can't answer that from this data. Ask me about sales totals, cancellations, countries, products or monthly trends."


def cannot_answer():
    """Use for customer counts, profit, margin, cost, forecasts or predictions, unrelated topics, and messages that are not a question."""


def chat(messages, **extra):
    return ollama.chat(model=MODEL, messages=messages, options={"temperature": 0}, **extra).message


def ask(question):
    request = {"role": "user", "content": question}
    choice = chat([{"role": "system", "content": ROUTER}, request], tools=TOOLS + [cannot_answer])

    if not choice.tool_calls or choice.tool_calls[0].function.name not in FUNCTIONS:
        return {"answer": OUT_OF_SCOPE, "tool": None, "args": {}, "data": None, "unverified": []}

    call = choice.tool_calls[0]
    name = call.function.name
    tool = FUNCTIONS[name]
    accepted = inspect.signature(tool).parameters
    args = {k: v for k, v in call.function.arguments.items() if k in accepted}

    try:
        data = tool(**args)
    except ValueError:
        args = {}
        data = tool()

    if not data:
        return {"answer": "I found no data for that.", "tool": name, "args": args, "data": None, "unverified": []}

    reply = chat(
        [
            {"role": "system", "content": EXPLAINER},
            request,
            {"role": "assistant", "content": "", "tool_calls": [call]},
            {"role": "tool", "tool_name": name, "content": json.dumps(data)},
        ]
    )
    return {
        "answer": reply.content,
        "tool": name,
        "args": args,
        "data": data,
        "unverified": unsupported_numbers(reply.content, data, question),
    }


if __name__ == "__main__":
    while True:
        question = input("\nAsk (or press Enter to quit): ").strip()
        if not question:
            break
        result = ask(question)
        print(f"\nTool: {result['tool']} {result['args']}")
        print(result["answer"])
        if result["unverified"]:
            print(f"\nWARNING, not found in the data: {', '.join(result['unverified'])}")
        elif result["tool"]:
            print("\nNumber check passed")

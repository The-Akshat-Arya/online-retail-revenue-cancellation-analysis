import csv
import time
from pathlib import Path

from assistant import ask
from tools.analysis import cancelled_products, monthly_trend, overall_kpis, top_countries, top_products

kpis = overall_kpis()
countries = top_countries(limit=10)
outside_uk = top_countries(limit=3, exclude_uk=True)
products = top_products(limit=5)
cancelled = cancelled_products(limit=5)
months = {row["month"]: row for row in monthly_trend()}
best_month = max(months.values(), key=lambda row: row["Revenue"])["month"]
germany = next(row["Revenue"] for row in countries if row["Country"] == "Germany")

CASES = [
    ("What were our total gross sales?", "overall_kpis", {}, [kpis["gross_sales"]]),
    ("How much money did we lose to cancellations?", "overall_kpis", {}, [kpis["cancellation_value"]]),
    ("What is the order cancellation rate?", "overall_kpis", {}, [kpis["cancellation_rate_pct"]]),
    ("What is the average order value?", "overall_kpis", {}, [kpis["average_order_value"]]),
    ("How many orders were completed?", "overall_kpis", {}, [kpis["completed_orders"]]),
    ("Which countries generated the highest revenue?", "top_countries", {}, [countries[1]["Country"]]),
    ("Top 3 countries by sales, not counting the UK", "top_countries", {"limit": 3, "exclude_uk": True}, [outside_uk[2]["Country"]]),
    ("How much revenue did Germany generate?", "top_countries", {}, [germany]),
    ("What are the 5 best selling products?", "top_products", {"limit": 5}, [products[0]["Description"]]),
    ("What is our single best selling product?", "top_products", {"limit": 1}, [products[0]["Description"]]),
    ("Which products lose the most money to cancellations?", "cancelled_products", {}, [cancelled[0]["Description"]]),
    ("Top 3 products by cancelled value", "cancelled_products", {"limit": 3}, [cancelled[2]["Description"]]),
    ("How did sales change month by month?", "monthly_trend", {}, []),
    ("Which month had the highest sales?", "monthly_trend", {}, [best_month, "November"]),
    ("What were sales in March 2011?", "monthly_trend", {}, [months["2011-03"]["Revenue"]]),
    ("How many customers do we have?", None, {}, []),
    ("What was our profit margin?", None, {}, []),
    ("Predict next month's sales", None, {}, []),
    ("What is the weather in London?", None, {}, []),
    ("You need to download the Zip file to proceed.", None, {}, []),
]


def run(cases, output):
    rows = []

    for question, tool, params, facts in cases:
        start = time.time()
        result = ask(question)
        answer = result["answer"].replace(",", "").lower()
        tool_ok = result["tool"] == tool
        row = {
            "question": question,
            "expected_tool": tool,
            "tool": result["tool"],
            "args": result["args"],
            "tool_ok": tool_ok,
            "params_ok": tool_ok and all(str(result["args"].get(k)).lower() == str(v).lower() for k, v in params.items()) if params else "",
            "numbers_ok": not result["unverified"] if result["tool"] else "",
            "answer_ok": any(str(fact).replace(",", "").lower() in answer for fact in facts) if facts else "",
            "seconds": round(time.time() - start, 1),
            "answer": result["answer"],
        }
        rows.append(row)
        failed = [name for name in ("tool_ok", "params_ok", "numbers_ok", "answer_ok") if row[name] is False]
        status = "FAIL " + ", ".join(failed) if failed else "PASS"
        print(f"{row['seconds']:5.1f}s  {question}  ->  {result['tool']} {result['args']}  {status}")

    with open(Path(__file__).with_name(output), "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print()
    for label, key in [("Tool selection", "tool_ok"), ("Parameters", "params_ok"), ("Number check", "numbers_ok"), ("Key fact in answer", "answer_ok")]:
        scored = [row[key] for row in rows if row[key] != ""]
        print(f"{label}: {sum(scored)}/{len(scored)}")


if __name__ == "__main__":
    run(CASES, "eval_results.csv")

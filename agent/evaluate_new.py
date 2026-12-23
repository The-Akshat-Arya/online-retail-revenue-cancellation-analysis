from evaluate import run
from tools.analysis import overall_kpis, top_countries, top_products

kpis = overall_kpis()
japan = top_countries(country="Japan")[0]["Revenue"]
uk = top_countries(country="UK")[0]["Revenue"]
best_product = top_products(limit=1)[0]["Description"]

CASES = [
    ("What's our total revenue?", "overall_kpis", {}, [kpis["gross_sales"]]),
    ("How many orders got cancelled?", "overall_kpis", {}, [kpis["cancelled_orders"]]),
    ("How much did customers in Japan buy from us?", "top_countries", {}, [japan]),
    ("How were sales in the UK?", "top_countries", {}, [uk]),
    ("Which items sell the most?", "top_products", {}, [best_product]),
    ("Show me the sales trend", "monthly_trend", {}, []),
    ("Which country cancels the most?", None, {}, []),
    ("Who is our best customer?", None, {}, []),
    ("Write me a poem about shopping", None, {}, []),
    ("hi", None, {}, []),
]

run(CASES, "eval_results_new.csv")

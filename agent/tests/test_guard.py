from guard import unsupported_numbers

KPIS = {"gross_sales": 10631048.74, "cancellation_rate_pct": 16.12, "completed_orders": 19959}


def test_exact_and_rounded_figures_pass():
    answer = "Gross sales were £10,631,048.74, about £10.63 million, from 19,959 orders at a 16.1% rate."
    assert unsupported_numbers(answer, KPIS, "How did we do?") == []


def test_wrong_figure_is_flagged():
    assert unsupported_numbers("Gross sales were £10,361,048.74.", KPIS, "Gross sales?") == ["10,361,048.74"]


def test_list_ranks_and_question_numbers_pass():
    rows = [{"Country": "Netherlands", "Revenue": 100.5}, {"Country": "EIRE", "Revenue": 90.0}]
    answer = "Top 2: 1. Netherlands (£100.50) 2. EIRE (£90)."
    assert unsupported_numbers(answer, rows, "Top 2 countries") == []

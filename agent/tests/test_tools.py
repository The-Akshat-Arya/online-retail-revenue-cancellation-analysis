import pytest

from tools.analysis import cancelled_products, monthly_trend, overall_kpis, top_countries, top_products


def test_kpis_match_readme():
    kpis = overall_kpis()
    assert kpis["gross_sales"] == pytest.approx(10_631_048.74, abs=0.01)
    assert kpis["cancellation_value"] == pytest.approx(893_979.73, abs=0.01)
    assert kpis["adjusted_sales"] == pytest.approx(9_737_069.01, abs=0.01)
    assert kpis["completed_orders"] == 19959
    assert kpis["cancelled_orders"] == 3836
    assert kpis["cancellation_rate_pct"] == 16.12
    assert kpis["average_order_value"] == 532.64


def test_months_add_up_to_gross_sales():
    total = sum(row["Revenue"] for row in monthly_trend())
    assert total == pytest.approx(overall_kpis()["gross_sales"], abs=0.1)


def test_countries_outside_uk():
    names = [row["Country"] for row in top_countries(limit="2", exclude_uk="true")]
    assert names == ["Netherlands", "EIRE"]


def test_top_cancelled_product():
    assert cancelled_products(limit=1)[0]["Description"].startswith("PAPER CRAFT")


def test_product_limit():
    assert len(top_products(limit=5)) == 5

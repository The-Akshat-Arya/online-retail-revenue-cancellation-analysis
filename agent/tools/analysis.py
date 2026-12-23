from functools import lru_cache

import pandas as pd
from pydantic import validate_call

from config import CANCELLED_FILE, NON_PRODUCT_CODES, SALES_FILE


@lru_cache
def load(path):
    return pd.read_csv(path, dtype={"InvoiceNo": str, "StockCode": str}, parse_dates=["InvoiceDate"])


def ranked(frame, group, value, limit):
    totals = frame.groupby(group)[value].sum().nlargest(limit).round(2)
    return [{group: name, value: float(total)} for name, total in totals.items()]


def products_only(frame):
    return frame[~frame["StockCode"].str.upper().isin(NON_PRODUCT_CODES)]


@validate_call
def overall_kpis():
    """Total gross sales, cancellation value, adjusted sales, order counts, cancellation rate and average order value."""
    sales, cancelled = load(SALES_FILE), load(CANCELLED_FILE)
    gross = sales["Revenue"].sum()
    lost = cancelled["CancellationValue"].sum()
    completed = sales["InvoiceNo"].nunique()
    cancelled_orders = cancelled["InvoiceNo"].nunique()
    return {
        "gross_sales": round(float(gross), 2),
        "cancellation_value": round(float(lost), 2),
        "adjusted_sales": round(float(gross - lost), 2),
        "completed_orders": completed,
        "cancelled_orders": cancelled_orders,
        "cancellation_rate_pct": round(cancelled_orders / (completed + cancelled_orders) * 100, 2),
        "average_order_value": round(float(gross / completed), 2),
    }


@validate_call
def monthly_trend():
    """Sales and cancellation value for each month."""
    sales, cancelled = load(SALES_FILE), load(CANCELLED_FILE)
    monthly = pd.concat(
        [
            sales.groupby(sales["InvoiceDate"].dt.to_period("M"))["Revenue"].sum(),
            cancelled.groupby(cancelled["InvoiceDate"].dt.to_period("M"))["CancellationValue"].sum(),
        ],
        axis=1,
    ).fillna(0).sort_index().round(2)
    last = sales["InvoiceDate"].max()
    return [
        {
            "month": str(month),
            "Revenue": float(row["Revenue"]),
            "CancellationValue": float(row["CancellationValue"]),
            "partial_month": month == last.to_period("M") and not last.is_month_end,
        }
        for month, row in monthly.iterrows()
    ]


@validate_call
def top_countries(limit: int = 10, exclude_uk: bool = False):
    """Countries ranked by sales revenue.

    Args:
        limit: number of countries to return
        exclude_uk: leave out the United Kingdom
    """
    sales = load(SALES_FILE)
    if exclude_uk:
        sales = sales[sales["Country"] != "United Kingdom"]
    return ranked(sales, "Country", "Revenue", limit)


@validate_call
def top_products(limit: int = 10):
    """Best selling products ranked by sales revenue.

    Args:
        limit: number of products to return
    """
    return ranked(products_only(load(SALES_FILE)), "Description", "Revenue", limit)


@validate_call
def cancelled_products(limit: int = 10):
    """Products ranked by the value lost to cancellations.

    Args:
        limit: number of products to return
    """
    return ranked(products_only(load(CANCELLED_FILE)), "Description", "CancellationValue", limit)


TOOLS = [overall_kpis, monthly_trend, top_countries, top_products, cancelled_products]

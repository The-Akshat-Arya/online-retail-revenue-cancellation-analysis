# Online Retail Revenue & Cancellation Analysis

An end-to-end analysis of a UK online retailer's transactions, from raw Excel file to Power BI dashboard, with **RetailOps AI**, a local assistant that answers plain-English questions about the same data.

**Python · Pandas · MySQL · Power BI · DAX · Ollama · Streamlit**

| Gross sales | Cancellation value | Completed orders | Cancellation rate | Average order value |
|:---:|:---:|:---:|:---:|:---:|
| £10.63M | £894K | 19,959 | 16.12% | £532.64 |

---

## Screenshots

### Power BI dashboard

![Power BI dashboard](dashboard/dashboard-preview.png)

### RetailOps AI

![RetailOps AI answering a question](dashboard/agent-answer.png)

![Number check and chart](dashboard/agent-chart.png)

---

## What the project covers

```text
Online Retail.xlsx → Python audit and cleaning → clean CSV files
                                                  ├── MySQL analysis
                                                  ├── Power BI dashboard
                                                  └── RetailOps AI
```

The questions behind it:

- How much did the business sell, and how much was lost to cancellations?
- How did sales and cancellations change month by month?
- Which international markets and products matter most?
- How much revenue comes from known and anonymous customers?

---

## Key findings

- Gross sales were **£10,631,048.74**. Cancellations came to **£893,979.73**, about 8.4% of that, leaving adjusted sales of **£9,737,069.01**.
- **3,836 orders were cancelled**, an order cancellation rate of 16.12%.
- Sales climbed sharply in the final quarter, with November 2011 the strongest month.
- Outside the United Kingdom, the Netherlands and EIRE were the largest markets.
- `PAPER CRAFT , LITTLE BIRDIE` shows £168,469.60 in sales and the same value in cancellations, so a gross "best seller" list can mislead.

December 2011 only runs to the 9th, so it should not be compared with full months.

### Recommendations

- Investigate products with unusually high cancellation value, checking stock, fulfilment and product descriptions.
- Plan inventory and fulfilment capacity ahead of September to November.
- Prioritise the Netherlands, EIRE, Germany and France among international markets.
- Encourage customer registration, so fewer sales are anonymous.
- Track cancellation rate and cancellation value together, since they measure different risks.

---

## Data

The [Online Retail dataset](https://archive.ics.uci.edu/dataset/352/online+retail) from the UCI Machine Learning Repository: 541,909 rows from 1 December 2010 to 9 December 2011.

| Issue found in the audit | Rows |
|---|---:|
| Missing customer ID | 135,080 |
| Negative quantity | 10,624 |
| Cancelled transactions | 9,288 |
| Exact duplicates | 5,268 |
| Zero or negative price | 2,517 |
| Missing description | 1,454 |

Cleaning removes duplicates and invalid rows, separates completed sales from cancellations (invoices starting with `C`), marks unknown customers as `-1` and adds revenue and date fields. The result is **524,877 sales rows** and **9,251 cancellation rows**.

---

## SQL analysis

[`sql/analysis_queries.sql`](sql/analysis_queries.sql) covers overall KPIs, monthly trends and month-over-month growth, country performance, top and most cancelled products, customer value segments, and known versus anonymous revenue. It uses CTEs, joins, window functions (`LAG`, `NTILE`), conditional logic and aggregation.

## Power BI model

Sales and cancellations are separate tables that share Date and Country dimensions, so one slicer filters both.

```DAX
Adjusted Sales = [Gross Sales] - [Cancellation Value]

Cancellation Rate =
DIVIDE([Cancelled Orders], [Completed Orders] + [Cancelled Orders], 0)

Average Order Value = DIVIDE([Gross Sales], [Completed Orders], 0)
```

---

## RetailOps AI

Ask a question, get an answer with a chart and the data behind it. Everything runs on your own machine.

### How it works

1. A local model (`llama3.2:3b` on Ollama) reads the question and picks a tool.
2. The tool calculates the result with pandas. The model does no calculating of its own.
3. The model writes a short answer from that result.
4. A number check flags any figure in the answer that is not in the result.

### What you can ask

| Topic | Example |
|---|---|
| Overall KPIs | What is the order cancellation rate? |
| Countries | Top 3 countries by sales, not counting the UK |
| Monthly trend | Which month had the highest sales? |
| Best sellers | What are the 5 best selling products? |
| Cancellations | Which products lose the most money to cancellations? |

Profit, costs, customer counts and forecasts are outside what it covers.

### Evaluation

| Measure | First run (20) | After fixes (same 20) | Unseen (10) |
|---|:---:|:---:|:---:|
| Correct tool | 15/20 | 19/20 | 6/10 |
| Correct parameters | 4/4 | 4/4 | not scored |
| Answers passing the number check | 18/19 | 16/16 | 9/9 |
| Expected figure or name in the answer | 11/14 | 14/14 | 2/5 |

The fixes were made using the first 20 questions, so the unseen column is the fairer guide to real use.

### Limitations

- Vague or unsupported messages such as "hi" or "best customer" can still trigger a data tool.
- The country filter is not always applied, so a smaller market such as Japan can be missed.
- The number check confirms a figure exists in the result, not that it is attached to the right item.
- Each question is answered on its own, with no memory of earlier ones.

---

## Getting started

### 1. Set up

```bash
git clone https://github.com/The-Akshat-Arya/online-retail-revenue-cancellation-analysis.git
cd online-retail-revenue-cancellation-analysis
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt -r agent/requirements.txt
```

The activation command is for Windows. On macOS or Linux use `source .venv/bin/activate`.

### 2. Prepare the data

Download the dataset, save it as `data/Online Retail.xlsx`, then run:

```bash
python python/audit_data.py
python python/clean_data.py
```

### 3. Run RetailOps AI

Install [Ollama](https://ollama.com), then:

```bash
ollama pull llama3.2:3b
python -m streamlit run agent/app.py
```

Your browser opens the app. Type a question and press Enter. Open **How this was calculated** to see the tool used and the data it returned. Press `Ctrl+C` in the terminal to stop.

The first answer is slower while the model loads.

### 4. SQL and Power BI

Run `sql/create_database.sql`, then the two import scripts (update the file paths to match your machine), then `sql/analysis_queries.sql`. The dashboard is `dashboard/online_retail_DB.pbix`.

### 5. Tests and evaluation

```bash
pytest agent
python agent/evaluate.py
python agent/evaluate_new.py
```

---

## Project structure

```text
├── agent/        RetailOps AI: app, model loop, tools, number check, tests
├── dashboard/    Power BI file and screenshots
├── data/         sample and cancellation data
├── python/       audit and cleaning scripts
└── sql/          database setup and analysis queries
```

---

## Author

**Akshat Arya** · [GitHub](https://github.com/The-Akshat-Arya) · [LinkedIn](https://linkedin.com/in/akshat-arya-a6644740b)

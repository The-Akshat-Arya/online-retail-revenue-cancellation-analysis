from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SALES_FILE = ROOT / "data" / "sales_transactions.csv"
CANCELLED_FILE = ROOT / "data" / "cancelled_transactions.csv"

MODEL = "llama3.2:3b"

NON_PRODUCT_CODES = ["POST", "DOT", "M", "D", "S", "C2", "CRUK", "PADS", "AMAZONFEE", "BANK CHARGES"]

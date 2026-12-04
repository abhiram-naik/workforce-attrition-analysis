"""Paths, dataset source and fixed settings. Everything is relative to the repo root."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
WAREHOUSE_PATH = DATA_DIR / "warehouse.duckdb"

SQL_DIR = ROOT / "sql"
REPORTS_DIR = ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
TABLES_DIR = REPORTS_DIR / "tables"

# Source: IBM HR Analytics Employee Attrition & Performance sample, as published in IBM's
# "employee-attrition-aif360" repository. Data licence: Open Database License (ODbL 1.0) for the
# database and Database Contents License (DbCL 1.0) for its contents (see data/README.md).
# Pinned to one commit so the numbers in this repo are reproducible.
SOURCE_COMMIT = "13287d5f717dc978eda249aef4665e04c7cec8b0"
SOURCE_URL = (
    "https://raw.githubusercontent.com/IBM/employee-attrition-aif360/"
    f"{SOURCE_COMMIT}/data/emp_attrition.csv"
)
SOURCE_SHA256 = "a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659"
RAW_FILE = RAW_DIR / "emp_attrition.csv"

# Model settings (fixed so results are reproducible).
RANDOM_STATE = 42
TEST_SIZE = 0.2
CV_FOLDS = 5


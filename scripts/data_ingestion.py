from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
REPORTS_DIR = BASE_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

EXPECTED_FILES = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]


def inspect_datasets() -> dict[str, pd.DataFrame]:
    loaded: dict[str, pd.DataFrame] = {}
    lines: list[str] = ["Day 1 Data Ingestion & Quality Report", "=" * 40]

    for filename in EXPECTED_FILES:
        file_path = RAW_DIR / filename
        if not file_path.exists():
            msg = f"[MISSING] {filename} not found in {RAW_DIR}"
            print(msg)
            lines.append(msg)
            continue

        df = pd.read_csv(file_path)
        loaded[filename] = df
        null_total = int(df.isna().sum().sum())
        dup_total = int(df.duplicated().sum())

        info_line = (
            f"{filename}: shape={df.shape}, nulls={null_total}, duplicates={dup_total}"
        )
        print(info_line)
        print("  Columns:", list(df.columns))
        lines.append(info_line)
        lines.append(f"  Columns: {list(df.columns)}")

    if "01_fund_master.csv" in loaded and "02_nav_history.csv" in loaded:
        master_codes = set(loaded["01_fund_master.csv"]["amfi_code"].dropna().unique())
        nav_codes = set(loaded["02_nav_history.csv"]["amfi_code"].dropna().unique())
        missing_in_nav = sorted(master_codes - nav_codes)
        extra_in_nav = sorted(nav_codes - master_codes)

        check_lines = [
            "-" * 40,
            f"AMFI codes in 01_fund_master.csv: {len(master_codes)}",
            f"AMFI codes in 02_nav_history.csv: {len(nav_codes)}",
            f"Missing in nav_history: {missing_in_nav}",
            f"Extra in nav_history: {extra_in_nav}",
        ]
        for cl in check_lines:
            print(cl)
        lines.extend(check_lines)

    report_path = REPORTS_DIR / "day1_data_quality_report.txt"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nSaved report to {report_path}")
    return loaded


if __name__ == "__main__":
    inspect_datasets()

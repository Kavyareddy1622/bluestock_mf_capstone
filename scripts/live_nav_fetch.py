import json
from pathlib import Path
import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

API_BASE_URL = "https://api.mfapi.in/mf"

TARGET_SCHEMES = {
    125497: "HDFC_Top_100",
    119551: "SBI_Bluechip",
    120503: "ICICI_Bluechip",
    118632: "Nippon_Large_Cap",
    119092: "Axis_Bluechip",
    120841: "Kotak_Bluechip",
}


def fetch_scheme_nav(scheme_code: int, label: str, timeout: int = 15) -> pd.DataFrame:
    url = f"{API_BASE_URL}/{scheme_code}"
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    payload = response.json()

    meta = payload.get("meta", {})
    nav_rows = payload.get("data", [])
    if not nav_rows:
        raise ValueError(f"No NAV records returned for scheme_code={scheme_code}")

    df = pd.DataFrame(nav_rows)
    df["scheme_code"] = scheme_code
    df["scheme_label"] = label
    df["scheme_name"] = meta.get("scheme_name", label)
    df["fund_house"] = meta.get("fund_house", "")
    df["parsed_date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df["nav_numeric"] = pd.to_numeric(df["nav"], errors="coerce")

    raw_json_path = RAW_DIR / f"live_nav_{scheme_code}.json"
    raw_json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    raw_csv_path = RAW_DIR / f"live_nav_{scheme_code}_{label}.csv"
    df.to_csv(raw_csv_path, index=False)
    print(f"[OK] {scheme_code} ({label}): {len(df)} rows -> {raw_csv_path.name}")
    return df


def main() -> None:
    all_frames: list[pd.DataFrame] = []
    for code, label in TARGET_SCHEMES.items():
        try:
            df = fetch_scheme_nav(code, label)
            all_frames.append(df)
        except Exception as exc:
            print(f"[ERROR] Failed fetching {code} ({label}): {exc}")

    if all_frames:
        combined = pd.concat(all_frames, ignore_index=True)
        combined_path = RAW_DIR / "live_nav_day1_combined.csv"
        combined.to_csv(combined_path, index=False)
        print(f"\nSaved combined live NAV file: {combined_path} ({len(combined)} total rows)")


if __name__ == "__main__":
    main()

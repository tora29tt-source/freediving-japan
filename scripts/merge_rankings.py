#!/usr/bin/env python3
"""
merge_rankings.py
==================
rankings_historical.json（過去分・固定）と、
data/ にあるすべての rankings_{year}.json を結合して
all_rankings_data.json を再生成する。

年が変わっても前年分（例: rankings_2026.json）が消えないよう、
今年だけでなく、ある年のファイルを全部取り込む。

Usage:
    python3 scripts/merge_rankings.py
"""

import json
import datetime
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"
HISTORICAL_PATH = DATA_DIR / "rankings_historical.json"
OUT_PATH        = DATA_DIR / "all_rankings_data.json"


def load_json(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main():
    # --- 過去データ読み込み ---
    historical = load_json(HISTORICAL_PATH)
    hist_records = historical.get("records", [])
    hist_overall = historical.get("overall", [])
    hist_years   = historical.get("years", [])
    print(f"📚 historical: {len(hist_records)} records, {len(hist_overall)} overall ({len(hist_years)}年分)")

    # --- 年ごとのデータ読み込み ---
    by_year = {}
    updated = None
    for path in sorted(DATA_DIR.glob("rankings_[0-9][0-9][0-9][0-9].json")):
        data = load_json(path)
        records, overall = data.get("records", []), data.get("overall", [])
        if not records and not overall:
            continue
        year = str(data.get("year") or path.stem.split("_")[1])
        by_year[year] = (records, overall)
        updated = max(updated or "", data.get("updatedAt") or "")
        print(f"📅 {year}: {len(records)} records, {len(overall)} overall (updated: {data.get('updatedAt')})")

    # --- マージ（同じ年が historical にもあれば、年ごとのファイルを優先） ---
    all_records = [r for r in hist_records if str(r.get("year", "")) not in by_year]
    all_overall = [o for o in hist_overall if str(o.get("year", "")) not in by_year]
    for year in sorted(by_year, key=int):
        all_records += by_year[year][0]
        all_overall += by_year[year][1]

    years_fetched = sorted({str(y) for y in hist_years} | set(by_year), key=int)

    out = {
        "updated":       updated or datetime.date.today().isoformat(),
        "years_fetched": years_fetched,
        "records":       all_records,
        "overall":       all_overall,
        "errors":        [],
    }

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    print(f"\n✅ 生成完了: {OUT_PATH.name}")
    print(f"   records: {len(all_records)}, overall: {len(all_overall)}, years: {years_fetched}")


if __name__ == "__main__":
    main()

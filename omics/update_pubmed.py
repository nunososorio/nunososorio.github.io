#!/usr/bin/env python3
"""Appends missing years (up to 2026) to articles_per_year.csv using NCBI PubMed E-utilities."""
import csv, json, time, urllib.parse, urllib.request
from pathlib import Path

CSV_PATH = Path(__file__).resolve().parent / "articles_per_year.csv"
TARGET_END_YEAR = 2026

with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f))

header = rows[0]
keywords = header[1:]
existing_years = {int(r[0]) for r in rows[1:] if r and r[0].isdigit()}
last_year = max(existing_years)
new_years = [y for y in range(last_year + 1, TARGET_END_YEAR + 1)]

if not new_years:
    print(f"[INFO] Already up to date through {last_year}.")
    raise SystemExit(0)

for yr in new_years:
    row = [str(yr)]
    for kw in keywords:
        term = urllib.parse.quote(f'("{kw}"[Title/Abstract]) AND ({yr}[dp])')
        url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term={term}&retmode=json&rettype=count"
        with urllib.request.urlopen(url, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        count = data.get("esearchresult", {}).get("count", "0")
        row.append(str(count))
        print(f"  {yr} | {kw}: {count}")
        time.sleep(0.38)
    rows.append(row)

with CSV_PATH.open("w", encoding="utf-8", newline="") as f:
    csv.writer(f).writerows(rows)
print(f"[OK] Updated {CSV_PATH.name} through {TARGET_END_YEAR}.")

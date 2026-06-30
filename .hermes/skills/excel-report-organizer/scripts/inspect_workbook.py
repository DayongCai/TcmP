#!/usr/bin/env python3
"""Quick workbook inspection for excel-report-organizer skill."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def inspect(path: Path) -> int:
    try:
        import pandas as pd
    except ImportError:
        print("Missing dependency: pip install pandas openpyxl")
        return 1

    if not path.exists():
        print(f"File not found: {path}")
        return 1

    suffix = path.suffix.lower()
    if suffix == ".csv":
        df = pd.read_csv(path, nrows=5)
        print(f"File: {path}")
        print(f"Type: CSV")
        print(f"Columns ({len(df.columns)}): {list(df.columns)}")
        print(f"Sample rows: {len(df)} (preview only)")
        return 0

    xl = pd.ExcelFile(path)
    print(f"File: {path}")
    print(f"Sheets ({len(xl.sheet_names)}): {xl.sheet_names}")
    for name in xl.sheet_names:
        df = pd.read_excel(path, sheet_name=name, nrows=0)
        full = pd.read_excel(path, sheet_name=name)
        empty_rows = int(full.isna().all(axis=1).sum())
        print(f"  - {name!r}: rows={len(full)}, cols={len(df.columns)}, empty_rows={empty_rows}")
        print(f"    columns: {list(df.columns)[:12]}{'...' if len(df.columns) > 12 else ''}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect Excel/CSV workbook structure")
    parser.add_argument("path", help="Path to .xlsx, .xls, or .csv")
    args = parser.parse_args()
    return inspect(Path(args.path))


if __name__ == "__main__":
    sys.exit(main())

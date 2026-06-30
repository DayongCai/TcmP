#!/usr/bin/env python3
"""Organize and clean Excel reports for excel-report-organizer skill."""

from __future__ import annotations

import argparse
import glob
import sys
from pathlib import Path


def _load_frames(paths: list[Path], header_row: int) -> list:
    import pandas as pd

    frames = []
    for path in paths:
        suffix = path.suffix.lower()
        if suffix == ".csv":
            df = pd.read_csv(path, header=header_row)
            df.insert(0, "_source_file", path.name)
            frames.append(df)
            continue
        xl = pd.ExcelFile(path)
        for sheet in xl.sheet_names:
            df = pd.read_excel(path, sheet_name=sheet, header=header_row)
            df.insert(0, "_source_file", path.name)
            df.insert(1, "_source_sheet", sheet)
            frames.append(df)
    return frames


def _clean(df, dedupe_cols: list[str] | None):
    import pandas as pd

    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    df = df.dropna(how="all")
    df = df.loc[:, ~df.columns.astype(str).str.match(r"^Unnamed")]
    if dedupe_cols:
        existing = [c for c in dedupe_cols if c in df.columns]
        if existing:
            df = df.drop_duplicates(subset=existing, keep="first")
    return df


def _write_output(
    df,
    output: Path,
    summary_by: str | None,
    sum_col: str | None,
) -> None:
    import pandas as pd

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="清洗数据", index=False)
        if summary_by and summary_by in df.columns:
            numeric = sum_col if sum_col and sum_col in df.columns else None
            if numeric:
                summary = df.groupby(summary_by, dropna=False)[numeric].sum().reset_index()
            else:
                summary = df.groupby(summary_by, dropna=False).size().reset_index(name="计数")
            summary.to_excel(writer, sheet_name="汇总", index=False)


def organize(
    inputs: list[Path],
    output: Path,
    *,
    merge: bool,
    header_row: int,
    dedupe_cols: list[str] | None,
    summary_by: str | None,
    sum_col: str | None,
) -> int:
    try:
        import pandas as pd  # noqa: F401
    except ImportError:
        print("Missing dependency: pip install pandas openpyxl")
        return 1

    if not inputs:
        print("No input files matched.")
        return 1

    frames = _load_frames(inputs, header_row)
    if merge or len(frames) > 1:
        combined = pd.concat([_clean(f, dedupe_cols) for f in frames], ignore_index=True)
        _write_output(combined, output, summary_by, sum_col)
        print(f"Merged {len(inputs)} file(s), {len(frames)} sheet(s) -> {output} ({len(combined)} rows)")
    else:
        cleaned = _clean(frames[0], dedupe_cols)
        _write_output(cleaned, output, summary_by, sum_col)
        print(f"Cleaned -> {output} ({len(cleaned)} rows)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Clean and organize Excel reports")
    parser.add_argument("inputs", nargs="+", help="Input .xlsx/.xls/.csv paths or globs")
    parser.add_argument("-o", "--output", required=True, help="Output .xlsx path")
    parser.add_argument("--merge", action="store_true", help="Merge multiple inputs")
    parser.add_argument("--header-row", type=int, default=0, help="0-based header row index")
    parser.add_argument("--dedupe", help="Comma-separated columns for deduplication")
    parser.add_argument("--summary-by", help="Group column for summary sheet")
    parser.add_argument("--sum-col", help="Numeric column to sum in summary")
    args = parser.parse_args()

    paths: list[Path] = []
    for pattern in args.inputs:
        matched = [Path(p) for p in glob.glob(pattern)]
        paths.extend(matched if matched else [Path(pattern)])

    dedupe = [c.strip() for c in args.dedupe.split(",")] if args.dedupe else None
    return organize(
        paths,
        Path(args.output),
        merge=args.merge,
        header_row=args.header_row,
        dedupe_cols=dedupe,
        summary_by=args.summary_by,
        sum_col=args.sum_col,
    )


if __name__ == "__main__":
    sys.exit(main())

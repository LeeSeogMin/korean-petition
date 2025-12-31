#!/usr/bin/env python3
"""
Repro 02: Preprocess petitions_raw.csv into data/processed/

입력:
- data/raw/petitions_raw.csv

출력(기본):
- data/processed/full_processed.csv
- data/processed/train.csv
- data/processed/valid.csv
- data/processed/test.csv
"""

from __future__ import annotations

import argparse
import re
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)


def clean_text(text: object) -> str:
    if pd.isna(text):
        return ""
    value = str(text)
    value = re.sub(r"<[^>]+>", "", value)
    value = re.sub(r"http[s]?://\S+", "", value)
    value = re.sub(r"\S+@\S+", "", value)
    value = re.sub(r"[^\w\s가-힣a-zA-Z0-9.,!?~\-]", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value


def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["title_clean"] = df["title"].apply(clean_text)
    df["content_clean"] = df["content"].apply(clean_text)
    df["full_text"] = (df["title_clean"] + " " + df["content_clean"]).str.strip()

    df["text_length"] = df["full_text"].apply(len)
    df["word_count"] = df["full_text"].apply(lambda x: len(str(x).split()))

    df["policy_agenda"] = (df["num_agree"] >= 10000).astype(int)

    begin_date = pd.to_datetime(df["begin"], errors="coerce")
    df["year"] = begin_date.dt.year
    df["month"] = begin_date.dt.month
    df["year_month"] = begin_date.dt.to_period("M").astype(str)

    df["category_encoded"] = pd.Categorical(df["category"]).codes

    return df


def quality_filter(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset=["petition_idx"], keep="first")
    df = df.dropna(subset=["title", "content", "num_agree", "category"])
    df = df[df["content_clean"].str.len() > 10]
    return df


def split_train_valid_test(df: pd.DataFrame, valid_size: float, test_size: float) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    train_df, temp_df = train_test_split(
        df,
        test_size=(valid_size + test_size),
        random_state=RANDOM_SEED,
        stratify=df["policy_agenda"],
    )
    relative_test_size = test_size / (valid_size + test_size)
    valid_df, test_df = train_test_split(
        temp_df,
        test_size=relative_test_size,
        random_state=RANDOM_SEED,
        stratify=temp_df["policy_agenda"],
    )
    return train_df, valid_df, test_df


def write_report(df: pd.DataFrame, train_df: pd.DataFrame, valid_df: pd.DataFrame, test_df: pd.DataFrame, out_path: Path) -> None:
    lines: list[str] = []
    lines.append("# 데이터 전처리 보고서\n")
    lines.append(f"**생성일**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    lines.append("\n## 1. 데이터 크기\n")
    lines.append(f"- 전체: {len(df):,}\n")
    lines.append(f"- Train: {len(train_df):,}\n")
    lines.append(f"- Valid: {len(valid_df):,}\n")
    lines.append(f"- Test: {len(test_df):,}\n")
    lines.append("\n## 2. 종속변수 분포(policy_agenda)\n")
    for name, part in [("전체", df), ("Train", train_df), ("Valid", valid_df), ("Test", test_df)]:
        pos = int(part["policy_agenda"].sum())
        rate = float(part["policy_agenda"].mean() * 100)
        lines.append(f"- {name}: 양성 {pos:,} ({rate:.2f}%)\n")

    out_path.write_text("".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Preprocess petitions_raw.csv into train/valid/test")
    parser.add_argument(
        "--input",
        default=str(DATA_RAW_DIR / "petitions_raw.csv"),
        help="input CSV path",
    )
    parser.add_argument("--valid-size", type=float, default=0.15)
    parser.add_argument("--test-size", type=float, default=0.15)
    args = parser.parse_args()

    in_path = Path(args.input)
    if not in_path.exists():
        raise FileNotFoundError(f"missing input: {in_path}")

    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    raw = pd.read_csv(in_path, encoding="utf-8-sig")
    processed = preprocess(raw)
    processed = quality_filter(processed)

    train_df, valid_df, test_df = split_train_valid_test(processed, valid_size=args.valid_size, test_size=args.test_size)

    processed.to_csv(DATA_PROCESSED_DIR / "full_processed.csv", index=False, encoding="utf-8-sig")
    train_df.to_csv(DATA_PROCESSED_DIR / "train.csv", index=False, encoding="utf-8-sig")
    valid_df.to_csv(DATA_PROCESSED_DIR / "valid.csv", index=False, encoding="utf-8-sig")
    test_df.to_csv(DATA_PROCESSED_DIR / "test.csv", index=False, encoding="utf-8-sig")

    report_path = DATA_PROCESSED_DIR / "preprocessing_report.md"
    write_report(processed, train_df, valid_df, test_df, report_path)

    print(f"[OK] processed saved: {DATA_PROCESSED_DIR}")
    print(f"[OK] report saved: {report_path}")
    print("\n[NOTE] GitHub 공개 시 data/processed/*.csv는 커밋하지 마세요(.gitignore).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

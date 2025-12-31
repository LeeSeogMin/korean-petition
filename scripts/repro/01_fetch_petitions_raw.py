#!/usr/bin/env python3
"""
Repro 01: Fetch raw petition data into data/raw/

주의:
- 이 스크립트는 네트워크 접근 및 외부 패키지 설치가 필요할 수 있습니다.
- GitHub 공개 시 데이터 파일은 커밋하지 않습니다(.gitignore).
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"


def fetch_via_petitions_dataset(begin_date: str, end_date: str) -> pd.DataFrame:
    """
    petitions_dataset 패키지를 통해 데이터를 수집합니다.
    - Source: https://github.com/lovit/petitions_dataset
    """
    try:
        from petitions_dataset import fetch, Petitions  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise RuntimeError(
            "petitions_dataset 패키지가 필요합니다. "
            "설치 예: pip install -e <cloned_repo> 또는 pip로 설치 가능한 형태로 준비"
        ) from exc

    fetch()
    petitions = Petitions()
    petitions_filtered = petitions.select_date(begin_date, end_date)

    rows = []
    for petition in petitions_filtered:
        rows.append(
            {
                "petition_idx": petition.get("petition_idx", ""),
                "category": petition.get("category", ""),
                "title": petition.get("title", ""),
                "content": petition.get("content", ""),
                "num_agree": petition.get("num_agree", 0),
                "begin": petition.get("begin", ""),
                "end": petition.get("end", ""),
                "status": petition.get("status", ""),
            }
        )

    return pd.DataFrame(rows)


def write_summary(df: pd.DataFrame, output_path: Path) -> None:
    positive = (df["num_agree"] >= 10000).sum()
    negative = (df["num_agree"] < 10000).sum()
    ratio = (negative / positive) if positive else float("inf")

    lines = []
    lines.append("# 청와대 국민청원 데이터 수집 보고서\n")
    lines.append(f"**생성일**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    lines.append("\n## 1. 기본 정보\n")
    lines.append(f"- **총 청원 수**: {len(df):,}건\n")
    lines.append(f"- **기간(문자열 기준)**: {df['begin'].min()} ~ {df['end'].max()}\n")
    lines.append("\n## 2. 종속변수 분포(연구 기준: num_agree>=10,000)\n")
    lines.append(f"- **정책의제화 성공(>=10,000)**: {positive:,}건 ({positive/len(df)*100:.2f}%)\n")
    lines.append(f"- **정책의제화 미달(<10,000)**: {negative:,}건 ({negative/len(df)*100:.2f}%)\n")
    lines.append(f"- **클래스 불균형 비율**: 1:{ratio:.1f}\n")

    output_path.write_text("".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch raw petition dataset to data/raw/")
    parser.add_argument("--begin", default="2017-08-01", help="begin date (YYYY-MM-DD)")
    parser.add_argument("--end", default="2019-08-31", help="end date (YYYY-MM-DD)")
    parser.add_argument(
        "--out",
        default=str(DATA_RAW_DIR / "petitions_raw.csv"),
        help="output CSV path",
    )
    args = parser.parse_args()

    DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)

    out_path = Path(args.out).resolve()
    df = fetch_via_petitions_dataset(begin_date=args.begin, end_date=args.end)

    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"[OK] raw saved: {out_path} ({len(df):,} rows)")

    report_path = out_path.with_suffix(".report.md")
    write_summary(df, report_path)
    print(f"[OK] report saved: {report_path}")

    print("\n[NOTE] GitHub 공개 시 data/raw/*.csv는 커밋하지 마세요(.gitignore).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


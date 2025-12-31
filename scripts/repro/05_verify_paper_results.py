#!/usr/bin/env python3
"""
Repro 05: paper.md 결과 검증

paper.md에 기술된 분석 결과가 실제 데이터와 일치하는지 검증합니다.
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# 논문 부록 B의 감성 사전
ANGER_KEYWORDS = ['분노', '화나', '짜증', '열받', '빡치', '처벌', '엄벌', '사형', '구속', '징역', '처단', '응징']
POSITIVE_KEYWORDS = ['좋', '행복', '감사', '희망', '발전', '개선', '성공', '지원', '협력', '도움', '기대', '환영', '축하', '사랑', '평화']
NEGATIVE_KEYWORDS = ['나쁘', '문제', '피해', '고통', '불법', '범죄', '폭력', '차별', '부정', '비리', '부패', '불공정',
                     '억울', '분노', '슬픔', '죽음', '살인', '자살', '학대', '성폭력', '폭행', '사기', '횡령']


def calculate_sentence_count(text: str) -> int:
    """문장 수 계산 (마침표/물음표/느낌표 기준)"""
    if pd.isna(text) or text == "":
        return 0
    sentences = re.split(r'[.!?]', str(text))
    return len([s for s in sentences if s.strip()])


def calculate_avg_word_length(text: str) -> float:
    """평균 단어 길이 계산"""
    if pd.isna(text) or text == "":
        return 0.0
    words = str(text).split()
    if len(words) == 0:
        return 0.0
    return sum(len(word) for word in words) / len(words)


def calculate_sentiment_score(text: str) -> float:
    """
    감성 점수 계산 (-1 ~ +1)
    공식: (N₊ − N₋) / (N₊ + N₋ + 1)
    """
    if pd.isna(text) or text == "":
        return 0.0

    text_lower = str(text).lower()
    n_pos = sum(text_lower.count(kw) for kw in POSITIVE_KEYWORDS)
    n_neg = sum(text_lower.count(kw) for kw in NEGATIVE_KEYWORDS)

    return (n_pos - n_neg) / (n_pos + n_neg + 1)


def calculate_anger_score(text: str, word_count: int) -> float:
    """
    분노 점수 계산 (0 ~ 1)
    공식: (N분노 / 단어수) × 10
    """
    if pd.isna(text) or text == "" or word_count == 0:
        return 0.0

    text_lower = str(text).lower()
    n_anger = sum(text_lower.count(kw) for kw in ANGER_KEYWORDS)

    return min((n_anger / word_count) * 10, 1.0)


def calculate_specificity_score(text: str, word_count: int) -> float:
    """
    구체성 점수 계산 (0 ~ 1)
    공식: (N숫자 + N날짜 + N기관명) / 단어수
    """
    if pd.isna(text) or text == "" or word_count == 0:
        return 0.0

    text_str = str(text)

    # 숫자 포함 토큰 수
    n_numbers = len(re.findall(r'\d+', text_str))

    # 날짜 패턴 수 (YYYY-MM-DD, YYYY/MM/DD, YYYY.MM.DD)
    n_dates = len(re.findall(r'\d{4}[-/.]\d{1,2}[-/.]\d{1,2}', text_str))

    # 기관명 패턴 (괄호 내 내용)
    n_orgs = len(re.findall(r'\([^)]+\)', text_str))

    return min((n_numbers + n_dates + n_orgs) / word_count, 1.0)


def add_linguistic_features(df: pd.DataFrame) -> pd.DataFrame:
    """언어적 특성 변수 추가"""
    df = df.copy()

    print("언어적 특성 변수 계산 중...")

    # sentence_count
    df['sentence_count'] = df['full_text'].apply(calculate_sentence_count)

    # avg_sentence_length
    df['avg_sentence_length'] = df['text_length'] / df['sentence_count'].replace(0, 1)

    # avg_word_length
    df['avg_word_length'] = df['full_text'].apply(calculate_avg_word_length)

    # sentiment_score
    df['sentiment_score'] = df['full_text'].apply(calculate_sentiment_score)

    # anger_score
    df['anger_score'] = df.apply(lambda row: calculate_anger_score(row['full_text'], row['word_count']), axis=1)

    # specificity_score
    df['specificity_score'] = df.apply(lambda row: calculate_specificity_score(row['full_text'], row['word_count']), axis=1)

    # topic_id (카테고리 기반)
    df['topic_id'] = df['category_encoded']

    return df


def verify_table1(train: pd.DataFrame, valid: pd.DataFrame, test: pd.DataFrame, full: pd.DataFrame) -> None:
    """표 1. 데이터 분할 현황 검증"""
    print("\n" + "=" * 60)
    print("표 1. 데이터 분할 현황 검증")
    print("=" * 60)

    results = []
    for name, df in [("학습(Train)", train), ("검증(Validation)", valid), ("테스트(Test)", test), ("합계", full)]:
        count = len(df)
        ratio = count / len(full) * 100
        positive_ratio = df['policy_agenda'].mean() * 100

        results.append({
            '구분': name,
            '건수': f"{count:,}",
            '비율': f"{ratio:.0f}%",
            '양성 비율': f"{positive_ratio:.2f}%"
        })

    df_table = pd.DataFrame(results)
    print(df_table.to_string(index=False))

    print("\n논문 표 1 예상값:")
    print("학습(Train): 299,532건 (70%), 양성 0.21%")
    print("검증(Validation): 64,185건 (15%), 양성 0.21%")
    print("테스트(Test): 64,186건 (15%), 양성 0.21%")
    print("합계: 427,903건 (100%), 양성 0.21%")


def verify_table3(df: pd.DataFrame) -> None:
    """표 3. 주요 변수의 기술통계 검증"""
    print("\n" + "=" * 60)
    print("표 3. 주요 변수의 기술통계 검증")
    print("=" * 60)

    variables = {
        'text_length': '텍스트 길이(자)',
        'word_count': '단어 수',
        'sentence_count': '문장 수',
        'sentiment_score': '감성 점수',
        'anger_score': '분노 점수',
        'specificity_score': '구체성 점수'
    }

    results = []
    for var, label in variables.items():
        if var in df.columns:
            results.append({
                '변수': label,
                '평균': f"{df[var].mean():.0f}" if var != 'sentiment_score' and var != 'anger_score' and var != 'specificity_score' else f"{df[var].mean():.3f}",
                '표준편차': f"{df[var].std():.0f}" if var != 'sentiment_score' and var != 'anger_score' and var != 'specificity_score' else f"{df[var].std():.3f}",
                '최소': f"{df[var].min():.0f}" if var != 'sentiment_score' and var != 'anger_score' and var != 'specificity_score' else f"{df[var].min():.2f}",
                '중앙값': f"{df[var].median():.0f}" if var != 'sentiment_score' and var != 'anger_score' and var != 'specificity_score' else f"{df[var].median():.3f}",
                '최대': f"{df[var].max():.0f}" if var != 'sentiment_score' and var != 'anger_score' and var != 'specificity_score' else f"{df[var].max():.2f}"
            })

    df_table = pd.DataFrame(results)
    print(df_table.to_string(index=False))

    print("\n논문 표 3 예상값:")
    print("텍스트 길이(자): 평균 423, 표준편차 335, 최소 50, 중앙값 331, 최대 8,050")
    print("단어 수: 평균 94, 표준편차 75, 최소 10, 중앙값 74, 최대 1,949")
    print("문장 수: 평균 8.5, 표준편차 6.8, 최소 1, 중앙값 7, 최대 150")
    print("감성 점수: 평균 -0.047, 표준편차 0.231, 최소 -1, 중앙값 -0.042, 최대 1")
    print("분노 점수: 평균 0.042, 표준편차 0.067, 최소 0, 중앙값 0.021, 최대 1")
    print("구체성 점수: 평균 0.032, 표준편차 0.032, 최소 0, 중앙값 0.022, 최대 0.39")


def main() -> int:
    print("=" * 60)
    print("paper.md 결과 검증 시작")
    print("=" * 60)

    # 데이터 로드
    print("\n데이터 로드 중...")
    train = pd.read_csv(DATA_PROCESSED_DIR / "train.csv")
    valid = pd.read_csv(DATA_PROCESSED_DIR / "valid.csv")
    test = pd.read_csv(DATA_PROCESSED_DIR / "test.csv")
    full = pd.read_csv(DATA_PROCESSED_DIR / "full_processed.csv")

    print(f"전체 데이터: {len(full):,}건")
    print(f"학습 데이터: {len(train):,}건")
    print(f"검증 데이터: {len(valid):,}건")
    print(f"테스트 데이터: {len(test):,}건")

    # 표 1 검증
    verify_table1(train, valid, test, full)

    # 언어적 특성 변수 추가 (full 데이터에만 샘플링하여 계산)
    print("\n샘플 데이터로 언어적 특성 계산 중 (10,000건)...")
    sample = full.sample(n=min(10000, len(full)), random_state=42)
    sample_with_features = add_linguistic_features(sample)

    # 표 3 검증
    verify_table3(sample_with_features)

    print("\n" + "=" * 60)
    print("검증 완료")
    print("=" * 60)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

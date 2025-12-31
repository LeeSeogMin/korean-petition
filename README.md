# 청와대 국민청원 데이터 분석 재현 패키지

청와대 국민청원(2017-2019) 데이터 분석 연구의 재현 가능한 패키지입니다.

## 프로젝트 개요

- **데이터**: 청와대 국민청원 427,903건 (2017-08-01 ~ 2019-08-31)
- **분석 목적**: 정책의제화 성공 요인 분석 (동의 수 10,000건 이상)

## 재현 방법

### 1. 환경 설정

```bash
pip install -r requirements.txt
```

### 2. 데이터 수집

```bash
python scripts/repro/01_fetch_petitions_raw.py
```

### 3. 데이터 전처리

```bash
python scripts/repro/02_preprocess_petitions.py
```

## 데이터 구조

### 원본 데이터

- `petition_idx`: 청원 ID
- `category`: 카테고리
- `title`: 제목
- `content`: 내용
- `num_agree`: 동의 수
- `begin`, `end`: 기간
- `status`: 상태

### 전처리 데이터

추가 필드:
- `title_clean`, `content_clean`: 정제된 텍스트
- `full_text`: 제목+내용
- `text_length`: 텍스트 길이
- `word_count`: 단어 수
- `policy_agenda`: 정책의제화 여부 (1: ≥10,000, 0: <10,000)
- `category_encoded`: 카테고리 인코딩
- `year`, `month`: 시간 정보

### 전처리 과정

1. HTML 태그, URL, 이메일 제거
2. 중복 제거, 결측치 제거
3. Train(70%) / Valid(15%) / Test(15%) 분할 (stratified, seed=42)

## 의존성

- pandas
- numpy
- scikit-learn
- petitions_dataset (https://github.com/lovit/petitions_dataset)

## 주의사항

- 대용량 데이터(`data/raw/`, `data/processed/`)는 `.gitignore`로 제외
- 재현을 위해 각자 데이터 수집 필요
- `data/sample/`에 검증용 샘플 데이터 포함

## 참고

- 청와대 국민청원: https://www1.president.go.kr/petitions
- petitions_dataset: https://github.com/lovit/petitions_dataset

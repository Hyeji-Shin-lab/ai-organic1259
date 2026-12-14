# AI 합성 경로 예측 및 보고서 생성 스킬

유기합성 기말 프로젝트 제출물.
물질 정보(이름과 SMILES)를 입력하면 AI 모델로 **합성 경로 · 합성 조건 · 산출율**을
예측하고, 세 결과를 취합한 보고서를 생성한다.

---

## 빠른 시작

```bash
# 1) 환경 확인
python skill/scripts/adapters.py

# 2) 산출율 모델 준비 (최초 1회, 학습/검증 분리)
python skill/scripts/yield_drfp.py --validate

# 3) 합성 경로 예측
python skill/scripts/pipeline.py --name abemaciclib \
    --smiles "CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1" \
    --config config.yml --outdir results \
    --n-routes 3 --time-limit 300 --iteration-limit 500

# 4) 통합 요약 생성
python skill/scripts/collect_findings.py --results results

# 5) 보고서 변환 (본문 마크다운 작성 후)
python skill/scripts/make_report.py --md report/report.md \
    --out "report/보고서.docx" --figures-root results --max-pages 20
```

환경 구성은 `env/SETUP.md`, 스킬 사용법은 `skill/SKILL.md`를 참고한다.
모델 없이 배선만 점검하려면 `python skill/scripts/selftest.py`를 실행한다.

---

## 저장소 구조

```
final-project/
├── skill/
│   ├── SKILL.md                  # 스킬 본체 — 모델이 읽고 보고서를 작성하는 지시문
│   ├── references/
│   │   ├── model_notes.md        # 모델별 성능·한계 + 본 프로젝트 실측 결과
│   │   └── report_outline.md     # 보고서 목차와 분량 배분
│   └── scripts/
│       ├── chem.py               # 구조 처리·이미지 렌더링·반응 유형 분류
│       ├── adapters.py           # 예측 모델 래퍼 (실패해도 기록 후 계속 진행)
│       ├── pipeline.py           # 오케스트레이터 (CPU 전용)
│       ├── yield_drfp.py         # DRFP+XGBoost 산출율 모델 학습·예측
│       ├── refresh_yields.py     # 경로 재탐색 없이 분석만 갱신
│       ├── collect_findings.py   # 결과 통합 요약 생성
│       ├── make_report.py        # 마크다운 + 그림 -> docx
│       └── selftest.py           # 모델 없이 배선 검증
├── env/                          # 환경 구성 안내
├── targets/                      # 대상 물질 및 비교용 문헌 경로
├── results/                      # 예측 결과 (자동 생성)
│   └── FINDINGS.md               # 전체 통합 요약
└── report/                       # 최종 보고서
```

---

## 설계상의 핵심 결정

### 1. 반응 유형을 먼저 분류한 뒤 산출율을 예측한다

산출율 모델은 **Buchwald–Hartwig 아민화**와 **Suzuki–Miyaura 커플링**의
고속실험 데이터로만 학습되었다. 이 저장소는 `chem.py`의 분류기로 각 단계가
학습 도메인에 속하는지 먼저 판정하고, **도메인 밖이면 예측을 수행하지 않는다.**

분류기는 작용기의 존재 여부가 아니라 **이탈기가 생성물에서 실제로 소비되었는지**를
대조하여 판정한다. 분자 골격에 붙어 있을 뿐 반응에 참여하지 않는 치환기(예:
아베마시클립의 방향족 플루오린)를 이탈기로 오인하면 탈보호나 알킬화 반응이
C–N 커플링으로 잘못 분류되기 때문이다.

### 2. 수율 예측 입력을 학습 형식과 일치시킨다

학습 데이터의 반응 SMILES에는 촉매·리간드·염기·첨가제가 모두 포함되어 있다.
역합성이 내놓은 `반응물>>생성물`을 그대로 넣으면 학습 분포를 벗어나므로,
조건 성분을 붙여 학습 형식을 재현한 뒤 예측한다.

부수 효과로 **리간드·염기 조합별 수율 비교**가 가능해진다.

### 3. 실패를 숨기지 않고 기록한다

모델 설치 실패, 탐색 실패, 도메인 밖 판정은 모두 `status`와 `error` 필드에 남아
`FINDINGS.md`의 실패 기록으로 모인다. 규칙 기반 대체값은
`backend: rule_based_fallback`으로 표시되어 AI 예측과 구분된다.

### 4. 보고서 서식을 코드가 담당한다

보고서를 작성하는 모델은 마크다운 본문만 쓴다. 그림 삽입, 캡션 번호, 표 서식,
페이지 수 점검은 `make_report.py`가 처리한다.

### 5. CPU 전용으로 동작한다

같은 PC에서 다른 GPU 작업이 돌고 있어도 충돌하지 않도록 실행 시 CUDA를
비활성화한다. 해제하려면 `--allow-gpu`를 준다.

---

## 사용 모델

| 예측 과제 | 모델 | 저장소 |
|---|---|---|
| 합성 경로 | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder |
| 합성 경로(보조) | Synthex | https://github.com/schwallergroup/synthex/tree/submission |
| 합성 조건 | Parrot | https://github.com/wangxr0526/Parrot |
| 합성 조건(보조) | ASKCOS context_recommender | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| 산출율 | rxn_yields (Yield-BERT) | https://github.com/rxn4chemistry/rxn_yields |
| 산출율 | DRFP + XGBoost | https://github.com/reymond-group/drfp |

---

## 대상 물질과 결과

| 물질 | 역할 | 완결 경로 | 경로 후보 | 재고 내 출발물질 |
|---|---|---|---|---|
| 로사르탄 | 쉬운 대조군 | **성공** | 854 | 3/3 |
| 아베마시클립 | 메인 | 실패 | 644 | 5/6 |
| 파클리탁셀 | 실패 사례 | 실패 | 1,344 | 4/5 |

아베마시클립은 Suzuki 커플링과 Buchwald–Hartwig 아민화를 모두 포함하는
문헌 경로가 알려져 있어, 산출율 모델의 두 학습 도메인을 동시에 평가할 수 있다.
AI 예측 경로와 문헌 경로를 같은 파이프라인으로 분석하여 비교한다.

### 산출율 모델 성능 (자체 학습, 학습 70% / 검증 30%)

| 모델 | 전체 반응 수 | 검증 세트 | R² | 평균절대오차 |
|---|---|---|---|---|
| Buchwald–Hartwig | 3,955 | 1,187 | 0.953 | 3.91% |
| Suzuki–Miyaura | 5,760 | 1,728 | 0.843 | 7.63% |

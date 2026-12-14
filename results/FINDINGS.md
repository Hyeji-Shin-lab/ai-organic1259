# 예측 결과 통합 요약 (FINDINGS)

이 파일은 `collect_findings.py`가 각 물질의 `results.json`에서 자동 생성한다.
보고서 작성 시 수치는 이 파일과 각 물질의 `summary.md`를 근거로 한다.

## 1. 대상 물질과 탐색 결과

| 물질 | 분자식 | 분자량 | 입체중심 | 고리 | 완결 경로 | 생성 경로 수 | 재고 내 출발물질 |
|---|---|---|---|---|---|---|---|
| abemaciclib | C27H32F2N8 | 506.61 | 0 | 5 | 실패 | 644 | 5/6 |
| abemaciclib-literature | C27H32F2N8 | 506.61 | 0 | 5 | 해당 없음 | — | — |
| losartan | C22H23ClN6O | 422.92 | 0 | 4 | 성공 | 854 | 3/3 |
| paclitaxel | C47H51NO14 | 853.92 | 11 | 7 | 실패 | 1344 | 4/5 |

## 2. 경로별 단계 분석

### abemaciclib

- 경로 출처: aizynthfinder (상태 ok)
- 대상 물질 구조 이미지: `abemaciclib/target.png`

**경로 1** — 6단계, 산출율 모델 적용 1/6 (17%), 적용 단계 기준 총수율 추정 86.8%

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 예측 출처 | 반응식 그림 |
|---|---|---|---|---|---|
| 1 | 아마이드 커플링 | high | 예측 미수행 | rxn_yields/skipped | `abemaciclib/route_1/step_01.png` |
| 2 | 기타/미분류 | low | 예측 미수행 | rxn_yields/skipped | `abemaciclib/route_1/step_02.png` |
| 3 | Heck 반응 | medium | 예측 미수행 | rxn_yields/skipped | `abemaciclib/route_1/step_03.png` |
| 4 | N-알킬화 | high | 예측 미수행 | rxn_yields/skipped | `abemaciclib/route_1/step_04.png` |
| 5 | Heck 반응 | medium | 예측 미수행 | rxn_yields/skipped | `abemaciclib/route_1/step_05.png` |
| 6 | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | medium | 86.8% | drfp_xgboost/ok | `abemaciclib/route_1/step_06.png` |

조건 스크리닝 (단계 6): 리간드·염기 조합 12종에 대해 예측한 결과 최고 86.8%, 중앙값 59.0%, 최저 32.2%. 최고 수율 조합의 염기는 `CN1CCCN2C1=NCCC2`이다.

**경로 2** — 5단계, 산출율 모델 적용 1/5 (20%), 적용 단계 기준 총수율 추정 80.5%

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 예측 출처 | 반응식 그림 |
|---|---|---|---|---|---|
| 1 | 기타/미분류 | low | 예측 미수행 | rxn_yields/skipped | `abemaciclib/route_2/step_01.png` |
| 2 | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | medium | 80.5% | drfp_xgboost/ok | `abemaciclib/route_2/step_02.png` |
| 3 | 기타/미분류 | low | 예측 미수행 | rxn_yields/skipped | `abemaciclib/route_2/step_03.png` |
| 4 | N-알킬화 | high | 예측 미수행 | rxn_yields/skipped | `abemaciclib/route_2/step_04.png` |
| 5 | N-알킬화 | high | 예측 미수행 | rxn_yields/skipped | `abemaciclib/route_2/step_05.png` |

조건 스크리닝 (단계 2): 리간드·염기 조합 12종에 대해 예측한 결과 최고 80.5%, 중앙값 50.2%, 최저 27.3%. 최고 수율 조합의 염기는 `CN1CCCN2C1=NCCC2`이다.

**경로 3** — 7단계, 산출율 모델 적용 1/7 (14%), 적용 단계 기준 총수율 추정 86.8%

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 예측 출처 | 반응식 그림 |
|---|---|---|---|---|---|
| 1 | Heck 반응 | medium | 예측 미수행 | rxn_yields/skipped | `abemaciclib/route_3/step_01.png` |
| 2 | 아마이드 커플링 | high | 예측 미수행 | rxn_yields/skipped | `abemaciclib/route_3/step_02.png` |
| 3 | 기타/미분류 | low | 예측 미수행 | rxn_yields/skipped | `abemaciclib/route_3/step_03.png` |
| 4 | Heck 반응 | medium | 예측 미수행 | rxn_yields/skipped | `abemaciclib/route_3/step_04.png` |
| 5 | N-알킬화 | high | 예측 미수행 | rxn_yields/skipped | `abemaciclib/route_3/step_05.png` |
| 6 | Heck 반응 | medium | 예측 미수행 | rxn_yields/skipped | `abemaciclib/route_3/step_06.png` |
| 7 | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | medium | 86.8% | drfp_xgboost/ok | `abemaciclib/route_3/step_07.png` |

조건 스크리닝 (단계 7): 리간드·염기 조합 12종에 대해 예측한 결과 최고 86.8%, 중앙값 59.0%, 최저 32.2%. 최고 수율 조합의 염기는 `CN1CCCN2C1=NCCC2`이다.

### abemaciclib-literature

- 경로 출처: 사람 입력 경로 (문헌 보고 수렴형 경로 (사람이 입력 — AI 예측 아님)) (상태 ok)
- 대상 물질 구조 이미지: `abemaciclib-literature/target.png`

**경로 1** — 3단계, 산출율 모델 적용 2/3 (67%), 적용 단계 기준 총수율 추정 16.42%

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 예측 출처 | 반응식 그림 |
|---|---|---|---|---|---|
| 1 | Suzuki–Miyaura 크로스 커플링 | high | 20.4% | drfp_xgboost/ok | `abemaciclib-literature/route_1/step_01.png` |
| 2 | 환원적 아민화 | high | 예측 미수행 | rxn_yields/skipped | `abemaciclib-literature/route_1/step_02.png` |
| 3 | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | medium | 80.5% | drfp_xgboost/ok | `abemaciclib-literature/route_1/step_03.png` |

조건 스크리닝 (단계 3): 리간드·염기 조합 12종에 대해 예측한 결과 최고 80.5%, 중앙값 50.0%, 최저 27.1%. 최고 수율 조합의 염기는 `CN1CCCN2C1=NCCC2`이다.

### losartan

- 경로 출처: aizynthfinder (상태 ok)
- 대상 물질 구조 이미지: `losartan/target.png`

**경로 1** — 2단계, 산출율 모델 적용 1/2 (50%), 적용 단계 기준 총수율 추정 13.9%

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 예측 출처 | 반응식 그림 |
|---|---|---|---|---|---|
| 1 | N-알킬화 | high | 예측 미수행 | rxn_yields/skipped | `losartan/route_1/step_01.png` |
| 2 | Suzuki–Miyaura 크로스 커플링 | high | 13.9% | drfp_xgboost/ok | `losartan/route_1/step_02.png` |

**경로 2** — 2단계, 산출율 모델 적용 1/2 (50%), 적용 단계 기준 총수율 추정 14.2%

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 예측 출처 | 반응식 그림 |
|---|---|---|---|---|---|
| 1 | N-알킬화 | high | 예측 미수행 | rxn_yields/skipped | `losartan/route_2/step_01.png` |
| 2 | Suzuki–Miyaura 크로스 커플링 | high | 14.2% | drfp_xgboost/ok | `losartan/route_2/step_02.png` |

**경로 3** — 2단계, 산출율 모델 적용 1/2 (50%), 적용 단계 기준 총수율 추정 14.2%

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 예측 출처 | 반응식 그림 |
|---|---|---|---|---|---|
| 1 | 기타/미분류 | low | 예측 미수행 | rxn_yields/skipped | `losartan/route_3/step_01.png` |
| 2 | Suzuki–Miyaura 크로스 커플링 | high | 14.2% | drfp_xgboost/ok | `losartan/route_3/step_02.png` |

### paclitaxel

- 경로 출처: aizynthfinder (상태 ok)
- 대상 물질 구조 이미지: `paclitaxel/target.png`

**경로 1** — 5단계, 산출율 모델 적용 0/5 (0%)

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 예측 출처 | 반응식 그림 |
|---|---|---|---|---|---|
| 1 | 카보닐 환원 | medium | 예측 미수행 | rxn_yields/skipped | `paclitaxel/route_1/step_01.png` |
| 2 | 카보닐 환원 | medium | 예측 미수행 | rxn_yields/skipped | `paclitaxel/route_1/step_02.png` |
| 3 | 카보닐 환원 | medium | 예측 미수행 | rxn_yields/skipped | `paclitaxel/route_1/step_03.png` |
| 4 | 카보닐 환원 | medium | 예측 미수행 | rxn_yields/skipped | `paclitaxel/route_1/step_04.png` |
| 5 | 카보닐 환원 | medium | 예측 미수행 | rxn_yields/skipped | `paclitaxel/route_1/step_05.png` |

**경로 2** — 5단계, 산출율 모델 적용 0/5 (0%)

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 예측 출처 | 반응식 그림 |
|---|---|---|---|---|---|
| 1 | 카보닐 환원 | medium | 예측 미수행 | rxn_yields/skipped | `paclitaxel/route_2/step_01.png` |
| 2 | 카보닐 환원 | medium | 예측 미수행 | rxn_yields/skipped | `paclitaxel/route_2/step_02.png` |
| 3 | 카보닐 환원 | medium | 예측 미수행 | rxn_yields/skipped | `paclitaxel/route_2/step_03.png` |
| 4 | 기타/미분류 | low | 예측 미수행 | rxn_yields/skipped | `paclitaxel/route_2/step_04.png` |
| 5 | 아마이드 커플링 | high | 예측 미수행 | rxn_yields/skipped | `paclitaxel/route_2/step_05.png` |

**경로 3** — 5단계, 산출율 모델 적용 0/5 (0%)

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 예측 출처 | 반응식 그림 |
|---|---|---|---|---|---|
| 1 | 카보닐 환원 | medium | 예측 미수행 | rxn_yields/skipped | `paclitaxel/route_3/step_01.png` |
| 2 | 카보닐 환원 | medium | 예측 미수행 | rxn_yields/skipped | `paclitaxel/route_3/step_02.png` |
| 3 | 카보닐 환원 | medium | 예측 미수행 | rxn_yields/skipped | `paclitaxel/route_3/step_03.png` |
| 4 | 카보닐 환원 | medium | 예측 미수행 | rxn_yields/skipped | `paclitaxel/route_3/step_04.png` |
| 5 | 아마이드 커플링 | high | 예측 미수행 | rxn_yields/skipped | `paclitaxel/route_3/step_05.png` |

## 3. 실패 및 한계 기록 (모델별 집계)

| 백엔드 / 상태 | 건수 |
|---|---|
| rule_based_fallback / fallback | 42 |

## 4. 산출율 모델 성능 (자체 학습 · 검증 분리)

| 모델 | 전체 반응 수 | 검증 세트 | R² | 평균절대오차 |
|---|---|---|---|---|
| Buchwald–Hartwig | 3955 | 1187 | 0.9534 | 3.91% |
| Suzuki–Miyaura | 5760 | 1728 | 0.8433 | 7.63% |

학습 70% / 검증 30% 무작위 분할. 위 수치는 모두 검증 세트 성능이다.

## 5. 실행 환경

- 플랫폼: Windows-10-10.0.26300-SP0
- Python: 3.11.9
- 연산 장치: CPU (CUDA 비활성화)

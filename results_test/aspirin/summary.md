# 예측 결과 요약 — aspirin

- 생성 시각: 2026-12-15T17:32:50
- 실행 환경: Windows-10-10.0.26300-SP0 / Python 3.11.9
- 연산 장치: CPU (CUDA 비활성화)

## 1. 대상 물질

- 이름: aspirin
- SMILES: `CC(=O)Oc1ccccc1C(=O)O`
- 분자식: C9H8O4 / 분자량: 180.16
- cLogP 1.31 · TPSA 63.6 Å² · HBD 1 · HBA 3 · 회전가능결합 2
- 고리 1개(방향족 1개) · 입체중심 0개 · 무거운원자 13개
- 구조 이미지: `target.png`

## 2. 합성 경로 예측

- 사용 모델: aizynthfinder (상태: ok, 11.43초)

### 경로 1 — 1단계

- 출발물질: `CC(=O)OC(C)=O`, `O=C(O)c1ccccc1O`
- 산출율 모델 적용 가능 단계: 0/1 (적용률 0%)
- 중간체 그림: `route_1/intermediates.png`

| 단계 | 반응 유형 | 신뢰도 | 촉매/리간드 | 염기 | 용매 | 온도(°C) | 예측 수율 | 산출율 모델 |
|---|---|---|---|---|---|---|---|---|
| 1 | 에스터 가수분해 | high | - / - | LiOH, NaOH 또는 KOH | THF/메탄올/물 | 0–60 | — | rxn_yields:skipped |

#### 단계 1: 에스터 가수분해

- 반응식: `CC(=O)OC(C)=O.O=C(O)c1ccccc1O>>CC(=O)Oc1ccccc1C(=O)O`
- 반응식 그림: `route_1/step_01.png`
- 분류 근거:
  - 에스터 -> 카복실산 전환
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 에스터의 염기 가수분해 표준 조건
  - 분위기: 대기
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

### 경로 2 — 1단계

- 출발물질: `CC(=O)Cl`, `O=C(O)c1ccccc1O`
- 산출율 모델 적용 가능 단계: 0/1 (적용률 0%)
- 중간체 그림: `route_2/intermediates.png`

| 단계 | 반응 유형 | 신뢰도 | 촉매/리간드 | 염기 | 용매 | 온도(°C) | 예측 수율 | 산출율 모델 |
|---|---|---|---|---|---|---|---|---|
| 1 | 기타/미분류 | low | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |

#### 단계 1: 기타/미분류

- 반응식: `CC(=O)Cl.O=C(O)c1ccccc1O>>CC(=O)Oc1ccccc1C(=O)O`
- 반응식 그림: `route_2/step_01.png`
- 비고: 정의된 SMARTS 패턴에 해당하지 않습니다. 수작업 확인 필요.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

### 경로 3 — 1단계

- 출발물질: `CC(=O)O`, `O=C(O)c1ccccc1O`
- 산출율 모델 적용 가능 단계: 0/1 (적용률 0%)
- 중간체 그림: `route_3/intermediates.png`

| 단계 | 반응 유형 | 신뢰도 | 촉매/리간드 | 염기 | 용매 | 온도(°C) | 예측 수율 | 산출율 모델 |
|---|---|---|---|---|---|---|---|---|
| 1 | 기타/미분류 | low | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |

#### 단계 1: 기타/미분류

- 반응식: `CC(=O)O.O=C(O)c1ccccc1O>>CC(=O)Oc1ccccc1C(=O)O`
- 반응식 그림: `route_3/step_01.png`
- 비고: 정의된 SMARTS 패턴에 해당하지 않습니다. 수작업 확인 필요.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

## 3. 실행 환경 및 모델 가용성

- rdkit: True
- aizynthfinder: True
- synthex: False
- parrot: False
- rxn_yields: False
- drfp: True
- simpletransformers: False
- torch: False
- xgboost: True
- AIZYNTH_CONFIG: 
- PARROT_CMD: 
- RXN_YIELDS_MODEL_DIR: 
- cuda_available: False
- gpu_name: 

## 4. 실패 및 한계 기록

- [conditions (경로 1 단계 1)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 2 단계 1)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 3 단계 1)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.

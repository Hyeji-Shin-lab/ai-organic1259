# 예측 결과 요약 — abemaciclib-literature

- 생성 시각: 2026-12-15T15:05:02
- 실행 환경: Windows-10-10.0.26300-SP0 / Python 3.11.9
- 연산 장치: CPU (CUDA 비활성화)

## 1. 대상 물질

- 이름: abemaciclib-literature
- SMILES: `CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1`
- 분자식: C27H32F2N8 / 분자량: 506.61
- cLogP 4.94 · TPSA 75.0 Å² · HBD 1 · HBA 7 · 회전가능결합 7
- 고리 5개(방향족 4개) · 입체중심 0개 · 무거운원자 37개
- 구조 이미지: `target.png`

## 2. 합성 경로 예측

- 사용 모델: 사람 입력 경로 (문헌 보고 공정 경로 (사람이 입력 — AI 예측 아님)) (상태: ok, 0.0초)

### 경로 1 — 3단계

- 출발물질: `CC1(C)OB(c2cc(F)c3nc(C)n(C(C)C)c3c2)OC1(C)C`, `Clc1ncc(F)c(Cl)n1`, `O=Cc1ccc(N)nc1`, `CCN1CCNCC1`
- 산출율 모델 적용 가능 단계: 2/3 (적용률 67%)
- 예측 총 수율(적용 가능 단계 기준): 16.12% — 산출율 예측에 성공한 2개 단계의 곱
  - 주의: 도메인 밖 단계가 제외되었으므로 실제 총 수율의 상한에 해당합니다.
- 중간체 그림: `route_1/intermediates.png`

| 단계 | 반응 유형 | 신뢰도 | 촉매/리간드 | 염기 | 용매 | 온도(°C) | 예측 수율 | 산출율 모델 |
|---|---|---|---|---|---|---|---|---|
| 1 | Suzuki–Miyaura 크로스 커플링 | high | Pd(PPh3)4 또는 Pd(dppf)Cl2 / SPhos / XPhos (전자 부족 기질에서) | K2CO3, Cs2CO3 또는 K3PO4 | 1,4-다이옥세인/물 (4:1) 또는 톨루엔/에탄올/물 | 80–100 | 20.4% | drfp_xgboost:ok |
| 2 | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | medium | 없음 (금속 비촉매) / - | DIPEA, K2CO3 또는 TsOH 촉매 조건 | DMSO, NMP, 2-프로판올 또는 1,4-다이옥세인 | 80–140 | 79.0% | drfp_xgboost:ok |
| 3 | 환원적 아민화 | high | - / - | 아세트산 (촉매량) | DCE, 메탄올 또는 THF | 0–25 | — | rxn_yields:skipped |

#### 단계 1: Suzuki–Miyaura 크로스 커플링

- 반응식: `CC1(C)OB(c2cc(F)c3nc(C)n(C(C)C)c3c2)OC1(C)C.Clc1ncc(F)c(Cl)n1>>Clc1ncc(F)c(-c2cc(F)c3nc(C)n(C(C)C)c3c2)n1`
- 반응식 그림: `route_1/step_01.png`
- 분류 근거:
  - 반응물에 보론산 피나콜 에스터 존재
  - 붕소 친핵체와 할로젠화 아릴이 모두 생성물에서 소비됨
- 비고: 아릴-아릴 C–C 결합 형성. rxn_yields의 Suzuki HTE 학습 도메인에 해당.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: Suzuki–Miyaura 커플링의 표준 조건 범위
  - 분위기: 질소 또는 아르곤
- 산출율 예측 출처: drfp_xgboost (상태 ok)
  - 예측 수율: 20.4% (원시 출력 None)

#### 단계 2: 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁

- 반응식: `Clc1ncc(F)c(-c2cc(F)c3nc(C)n(C(C)C)c3c2)n1.O=Cc1ccc(N)nc1>>O=Cc1ccc(Nc2ncc(F)c(-c3cc(F)c4nc(C)n(C(C)C)c4c3)n2)nc1`
- 반응식 그림: `route_1/step_02.png`
- 분류 근거:
  - 반응물에 방향족 아민(Ar–NH–) 존재
  - 할로젠화 아릴의 할로젠이 생성물에서 소비됨
  - Cl가 고리 질소의 ortho 위치에 있어 Meisenheimer 중간체가 안정화됨
- 비고: 생성물이 동일하여 SNAr와 Pd 촉매 Buchwald–Hartwig 아민화를 구조만으로 구분할 수 없습니다. 두 경로 모두 보고서에 제시하고, 산출율은 Buchwald–Hartwig 모델로 예측하되 전제 조건을 명시합니다.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 활성화된 헤테로아릴 할라이드의 친핵성 방향족 치환 표준 조건
  - 분위기: 대기 또는 질소
- 산출율 예측 출처: drfp_xgboost (상태 ok)
  - 예측 수율: 79.0% (원시 출력 None)

#### 단계 3: 환원적 아민화

- 반응식: `O=Cc1ccc(Nc2ncc(F)c(-c3cc(F)c4nc(C)n(C(C)C)c4c3)n2)nc1.CCN1CCNCC1>>CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1`
- 반응식 그림: `route_1/step_03.png`
- 분류 근거:
  - 알데하이드 + 아민
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: NaBH(OAc)3 / NaBH3CN 환원적 아민화 표준 조건
  - 분위기: 대기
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
- [conditions (경로 1 단계 2)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 1 단계 3)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.

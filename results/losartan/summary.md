# 예측 결과 요약 — losartan

- 생성 시각: 2026-12-14T16:27:32
- 실행 환경: Windows-10-10.0.26300-SP0 / Python 3.11.9
- 연산 장치: CPU (CUDA 비활성화)

## 1. 대상 물질

- 이름: losartan
- SMILES: `CCCCc1nc(Cl)c(CO)n1Cc1ccc(-c2ccccc2-c2nnn[nH]2)cc1`
- 분자식: C22H23ClN6O / 분자량: 422.92
- cLogP 4.27 · TPSA 92.51 Å² · HBD 2 · HBA 5 · 회전가능결합 8
- 고리 4개(방향족 4개) · 입체중심 0개 · 무거운원자 30개
- 구조 이미지: `target.png`

## 2. 합성 경로 예측

- 사용 모델: aizynthfinder (상태: ok, 29.22초)

### 경로 1 — 2단계

- 출발물질: `Brc1ccccc1-c1nnn[nH]1`, `CCCCc1nc(Cl)c(CO)[nH]1`, `OB(O)c1ccc(CBr)cc1`
- 산출율 모델 적용 가능 단계: 1/2 (적용률 50%)
- 예측 총 수율(적용 가능 단계 기준): 13.9% — 산출율 예측에 성공한 1개 단계의 곱
  - 주의: 도메인 밖 단계가 제외되었으므로 실제 총 수율의 상한에 해당합니다.
- 중간체 그림: `route_1/intermediates.png`

| 단계 | 반응 유형 | 신뢰도 | 촉매/리간드 | 염기 | 용매 | 온도(°C) | 예측 수율 | 산출율 모델 |
|---|---|---|---|---|---|---|---|---|
| 1 | N-알킬화 | high | - / - | K2CO3 또는 Cs2CO3 | DMF 또는 아세토나이트릴 | 25–80 | — | rxn_yields:skipped |
| 2 | Suzuki–Miyaura 크로스 커플링 | high | Pd(PPh3)4 또는 Pd(dppf)Cl2 / SPhos / XPhos (전자 부족 기질에서) | K2CO3, Cs2CO3 또는 K3PO4 | 1,4-다이옥세인/물 (4:1) 또는 톨루엔/에탄올/물 | 80–100 | 13.9% | drfp_xgboost:ok |

#### 단계 1: N-알킬화

- 반응식: `CCCCc1nc(Cl)c(CO)[nH]1.OB(O)c1ccc(CBr)cc1>>CCCCc1nc(Cl)c(CO)n1Cc1ccc(B(O)O)cc1`
- 반응식 그림: `route_1/step_01.png`
- 분류 근거:
  - 알킬(또는 벤질) 할라이드가 생성물에서 소비됨
  - 아릴 할라이드는 생성물에 그대로 남아 반응에 참여하지 않음
- 비고: 질소 친핵체의 알킬화. 산출율 모델 학습 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 질소 친핵체의 알킬화 표준 조건
  - 분위기: 대기
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 2: Suzuki–Miyaura 크로스 커플링

- 반응식: `Brc1ccccc1-c1nnn[nH]1.CCCCc1nc(Cl)c(CO)n1Cc1ccc(B(O)O)cc1>>CCCCc1nc(Cl)c(CO)n1Cc1ccc(-c2ccccc2-c2nnn[nH]2)cc1`
- 반응식 그림: `route_1/step_02.png`
- 분류 근거:
  - 반응물에 아릴 보론산(c-B(OH)2) 존재
  - 붕소 친핵체와 할로젠화 아릴이 모두 생성물에서 소비됨
- 비고: 아릴-아릴 C–C 결합 형성. rxn_yields의 Suzuki HTE 학습 도메인에 해당.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: Suzuki–Miyaura 커플링의 표준 조건 범위
  - 분위기: 질소 또는 아르곤
- 산출율 예측 출처: drfp_xgboost (상태 ok)
  - 예측 수율: 13.9% (원시 출력 None)

### 경로 2 — 2단계

- 출발물질: `OB(O)c1ccccc1-c1nnn[nH]1`, `CCCCc1nc(Cl)c(CO)[nH]1`, `BrCc1ccc(Br)cc1`
- 산출율 모델 적용 가능 단계: 1/2 (적용률 50%)
- 예측 총 수율(적용 가능 단계 기준): 14.2% — 산출율 예측에 성공한 1개 단계의 곱
  - 주의: 도메인 밖 단계가 제외되었으므로 실제 총 수율의 상한에 해당합니다.
- 중간체 그림: `route_2/intermediates.png`

| 단계 | 반응 유형 | 신뢰도 | 촉매/리간드 | 염기 | 용매 | 온도(°C) | 예측 수율 | 산출율 모델 |
|---|---|---|---|---|---|---|---|---|
| 1 | N-알킬화 | high | - / - | K2CO3 또는 Cs2CO3 | DMF 또는 아세토나이트릴 | 25–80 | — | rxn_yields:skipped |
| 2 | Suzuki–Miyaura 크로스 커플링 | high | Pd(PPh3)4 또는 Pd(dppf)Cl2 / SPhos / XPhos (전자 부족 기질에서) | K2CO3, Cs2CO3 또는 K3PO4 | 1,4-다이옥세인/물 (4:1) 또는 톨루엔/에탄올/물 | 80–100 | 14.2% | drfp_xgboost:ok |

#### 단계 1: N-알킬화

- 반응식: `CCCCc1nc(Cl)c(CO)[nH]1.BrCc1ccc(Br)cc1>>CCCCc1nc(Cl)c(CO)n1Cc1ccc(Br)cc1`
- 반응식 그림: `route_2/step_01.png`
- 분류 근거:
  - 알킬(또는 벤질) 할라이드가 생성물에서 소비됨
  - 아릴 할라이드는 생성물에 그대로 남아 반응에 참여하지 않음
- 비고: 질소 친핵체의 알킬화. 산출율 모델 학습 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 질소 친핵체의 알킬화 표준 조건
  - 분위기: 대기
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 2: Suzuki–Miyaura 크로스 커플링

- 반응식: `OB(O)c1ccccc1-c1nnn[nH]1.CCCCc1nc(Cl)c(CO)n1Cc1ccc(Br)cc1>>CCCCc1nc(Cl)c(CO)n1Cc1ccc(-c2ccccc2-c2nnn[nH]2)cc1`
- 반응식 그림: `route_2/step_02.png`
- 분류 근거:
  - 반응물에 아릴 보론산(c-B(OH)2) 존재
  - 붕소 친핵체와 할로젠화 아릴이 모두 생성물에서 소비됨
- 비고: 아릴-아릴 C–C 결합 형성. rxn_yields의 Suzuki HTE 학습 도메인에 해당.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: Suzuki–Miyaura 커플링의 표준 조건 범위
  - 분위기: 질소 또는 아르곤
- 산출율 예측 출처: drfp_xgboost (상태 ok)
  - 예측 수율: 14.2% (원시 출력 None)

### 경로 3 — 2단계

- 출발물질: `OB(O)c1ccccc1-c1nnn[nH]1`, `OCc1ccc(Br)cc1`, `CCCCc1nc(Cl)c(CO)[nH]1`
- 산출율 모델 적용 가능 단계: 1/2 (적용률 50%)
- 예측 총 수율(적용 가능 단계 기준): 14.2% — 산출율 예측에 성공한 1개 단계의 곱
  - 주의: 도메인 밖 단계가 제외되었으므로 실제 총 수율의 상한에 해당합니다.
- 중간체 그림: `route_3/intermediates.png`

| 단계 | 반응 유형 | 신뢰도 | 촉매/리간드 | 염기 | 용매 | 온도(°C) | 예측 수율 | 산출율 모델 |
|---|---|---|---|---|---|---|---|---|
| 1 | 기타/미분류 | low | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 2 | Suzuki–Miyaura 크로스 커플링 | high | Pd(PPh3)4 또는 Pd(dppf)Cl2 / SPhos / XPhos (전자 부족 기질에서) | K2CO3, Cs2CO3 또는 K3PO4 | 1,4-다이옥세인/물 (4:1) 또는 톨루엔/에탄올/물 | 80–100 | 14.2% | drfp_xgboost:ok |

#### 단계 1: 기타/미분류

- 반응식: `OCc1ccc(Br)cc1.CCCCc1nc(Cl)c(CO)[nH]1>>CCCCc1nc(Cl)c(CO)n1Cc1ccc(Br)cc1`
- 반응식 그림: `route_3/step_01.png`
- 비고: 정의된 SMARTS 패턴에 해당하지 않습니다. 수작업 확인 필요.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 2: Suzuki–Miyaura 크로스 커플링

- 반응식: `OB(O)c1ccccc1-c1nnn[nH]1.CCCCc1nc(Cl)c(CO)n1Cc1ccc(Br)cc1>>CCCCc1nc(Cl)c(CO)n1Cc1ccc(-c2ccccc2-c2nnn[nH]2)cc1`
- 반응식 그림: `route_3/step_02.png`
- 분류 근거:
  - 반응물에 아릴 보론산(c-B(OH)2) 존재
  - 붕소 친핵체와 할로젠화 아릴이 모두 생성물에서 소비됨
- 비고: 아릴-아릴 C–C 결합 형성. rxn_yields의 Suzuki HTE 학습 도메인에 해당.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: Suzuki–Miyaura 커플링의 표준 조건 범위
  - 분위기: 질소 또는 아르곤
- 산출율 예측 출처: drfp_xgboost (상태 ok)
  - 예측 수율: 14.2% (원시 출력 None)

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
- [conditions (경로 2 단계 1)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 2 단계 2)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 3 단계 1)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 3 단계 2)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.

# 예측 결과 요약 — abemaciclib

- 생성 시각: 2026-12-14T16:26:59
- 실행 환경: Windows-10-10.0.26300-SP0 / Python 3.11.9
- 연산 장치: CPU (CUDA 비활성화)

## 1. 대상 물질

- 이름: abemaciclib
- SMILES: `CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1`
- 분자식: C27H32F2N8 / 분자량: 506.61
- cLogP 4.94 · TPSA 75.0 Å² · HBD 1 · HBA 7 · 회전가능결합 7
- 고리 5개(방향족 4개) · 입체중심 0개 · 무거운원자 37개
- 구조 이미지: `target.png`

## 2. 합성 경로 예측

- 사용 모델: aizynthfinder (상태: ok, 30.35초)

### 경로 1 — 6단계

- 출발물질: `CCN1CCNCC1`, `Cc1ccc(Br)nc1`, `O=C1CCC(=O)N1Br`, `N=C(N)N`, `CC(=O)O`, `CC(C)Nc1cc(C(O)C(F)=CN(C)C)cc(F)c1N`
- 산출율 모델 적용 가능 단계: 1/6 (적용률 17%)
- 예측 총 수율(적용 가능 단계 기준): 86.8% — 산출율 예측에 성공한 1개 단계의 곱
  - 주의: 도메인 밖 단계가 제외되었으므로 실제 총 수율의 상한에 해당합니다.
- 중간체 그림: `route_1/intermediates.png`

| 단계 | 반응 유형 | 신뢰도 | 촉매/리간드 | 염기 | 용매 | 온도(°C) | 예측 수율 | 산출율 모델 |
|---|---|---|---|---|---|---|---|---|
| 1 | 아마이드 커플링 | high | - / - | DIPEA 또는 트라이에틸아민 | DMF, DCM 또는 아세토나이트릴 | 0–25 | — | rxn_yields:skipped |
| 2 | 기타/미분류 | low | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 3 | Heck 반응 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 4 | N-알킬화 | high | - / - | K2CO3 또는 Cs2CO3 | DMF 또는 아세토나이트릴 | 25–80 | — | rxn_yields:skipped |
| 5 | Heck 반응 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 6 | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | medium | 없음 (금속 비촉매) / - | DIPEA, K2CO3 또는 TsOH 촉매 조건 | DMSO, NMP, 2-프로판올 또는 1,4-다이옥세인 | 80–140 | 86.8% | drfp_xgboost:ok |

#### 단계 1: 아마이드 커플링

- 반응식: `CC(=O)O.CC(C)Nc1cc(C(O)C(F)=CN(C)C)cc(F)c1N>>Cc1nc2c(F)cc(C(O)C(F)=CN(C)C)cc2n1C(C)C`
- 반응식 그림: `route_1/step_01.png`
- 분류 근거:
  - 카복실산(또는 산 염화물) + 아민 조합
- 비고: 축합제(HATU/EDC 등) 또는 산 염화물 경로. 산출율 모델 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: HATU/EDC·HOBt 등 축합제를 쓰는 아마이드 커플링 표준 조건
  - 분위기: 대기
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 2: 기타/미분류

- 반응식: `Cc1ccc(Br)nc1.O=C1CCC(=O)N1Br>>BrCc1ccc(Br)nc1`
- 반응식 그림: `route_1/step_02.png`
- 비고: 정의된 SMARTS 패턴에 해당하지 않습니다. 수작업 확인 필요.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 3: Heck 반응

- 반응식: `Cc1nc2c(F)cc(C(O)C(F)=CN(C)C)cc2n1C(C)C>>Cc1nc2c(F)cc(C(=O)C(F)=CN(C)C)cc2n1C(C)C`
- 반응식 그림: `route_1/step_03.png`
- 분류 근거:
  - 할로젠화 아릴 + 알켄
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 4: N-알킬화

- 반응식: `CCN1CCNCC1.BrCc1ccc(Br)nc1>>CCN1CCN(Cc2ccc(Br)nc2)CC1`
- 반응식 그림: `route_1/step_04.png`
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

#### 단계 5: Heck 반응

- 반응식: `N=C(N)N.Cc1nc2c(F)cc(C(=O)C(F)=CN(C)C)cc2n1C(C)C>>Cc1nc2c(F)cc(-c3nc(N)ncc3F)cc2n1C(C)C`
- 반응식 그림: `route_1/step_05.png`
- 분류 근거:
  - 할로젠화 아릴 + 알켄
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 6: 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁

- 반응식: `CCN1CCN(Cc2ccc(Br)nc2)CC1.Cc1nc2c(F)cc(-c3nc(N)ncc3F)cc2n1C(C)C>>CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1`
- 반응식 그림: `route_1/step_06.png`
- 분류 근거:
  - 반응물에 방향족 아민(Ar–NH–) 존재
  - 할로젠화 아릴의 할로젠이 생성물에서 소비됨
  - Br가 고리 질소의 ortho 위치에 있어 Meisenheimer 중간체가 안정화됨
- 비고: 생성물이 동일하여 SNAr와 Pd 촉매 Buchwald–Hartwig 아민화를 구조만으로 구분할 수 없습니다. 두 경로 모두 보고서에 제시하고, 산출율은 Buchwald–Hartwig 모델로 예측하되 전제 조건을 명시합니다.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 활성화된 헤테로아릴 할라이드의 친핵성 방향족 치환 표준 조건
  - 분위기: 대기 또는 질소
- 산출율 예측 출처: drfp_xgboost (상태 ok)
  - 예측 수율: 86.8% (원시 출력 None)

### 경로 2 — 5단계

- 출발물질: `CCN1CCNCC1`, `CC(C)I`, `O=C1CCC(=O)N1Br`, `Cc1ccc(N)nc1`, `O=P(Cl)(Cl)Cl`, `Cc1nc2c(F)cc(-c3nc(O)ncc3F)cc2[nH]1`
- 산출율 모델 적용 가능 단계: 1/5 (적용률 20%)
- 예측 총 수율(적용 가능 단계 기준): 80.5% — 산출율 예측에 성공한 1개 단계의 곱
  - 주의: 도메인 밖 단계가 제외되었으므로 실제 총 수율의 상한에 해당합니다.
- 중간체 그림: `route_2/intermediates.png`

| 단계 | 반응 유형 | 신뢰도 | 촉매/리간드 | 염기 | 용매 | 온도(°C) | 예측 수율 | 산출율 모델 |
|---|---|---|---|---|---|---|---|---|
| 1 | 기타/미분류 | low | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 2 | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | medium | 없음 (금속 비촉매) / - | DIPEA, K2CO3 또는 TsOH 촉매 조건 | DMSO, NMP, 2-프로판올 또는 1,4-다이옥세인 | 80–140 | 80.5% | drfp_xgboost:ok |
| 3 | 기타/미분류 | low | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 4 | N-알킬화 | high | - / - | K2CO3 또는 Cs2CO3 | DMF 또는 아세토나이트릴 | 25–80 | — | rxn_yields:skipped |
| 5 | N-알킬화 | high | - / - | K2CO3 또는 Cs2CO3 | DMF 또는 아세토나이트릴 | 25–80 | — | rxn_yields:skipped |

#### 단계 1: 기타/미분류

- 반응식: `O=P(Cl)(Cl)Cl.Cc1nc2c(F)cc(-c3nc(O)ncc3F)cc2[nH]1>>Cc1nc2c(F)cc(-c3nc(Cl)ncc3F)cc2[nH]1`
- 반응식 그림: `route_2/step_01.png`
- 비고: 정의된 SMARTS 패턴에 해당하지 않습니다. 수작업 확인 필요.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 2: 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁

- 반응식: `Cc1ccc(N)nc1.Cc1nc2c(F)cc(-c3nc(Cl)ncc3F)cc2[nH]1>>Cc1ccc(Nc2ncc(F)c(-c3cc(F)c4nc(C)[nH]c4c3)n2)nc1`
- 반응식 그림: `route_2/step_02.png`
- 분류 근거:
  - 반응물에 방향족 아민(Ar–NH–) 존재
  - 반응물에 아졸 N–H 존재
  - 할로젠화 아릴의 할로젠이 생성물에서 소비됨
  - Cl가 고리 질소의 ortho 위치에 있어 Meisenheimer 중간체가 안정화됨
- 비고: 생성물이 동일하여 SNAr와 Pd 촉매 Buchwald–Hartwig 아민화를 구조만으로 구분할 수 없습니다. 두 경로 모두 보고서에 제시하고, 산출율은 Buchwald–Hartwig 모델로 예측하되 전제 조건을 명시합니다.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 활성화된 헤테로아릴 할라이드의 친핵성 방향족 치환 표준 조건
  - 분위기: 대기 또는 질소
- 산출율 예측 출처: drfp_xgboost (상태 ok)
  - 예측 수율: 80.5% (원시 출력 None)

#### 단계 3: 기타/미분류

- 반응식: `O=C1CCC(=O)N1Br.Cc1ccc(Nc2ncc(F)c(-c3cc(F)c4nc(C)[nH]c4c3)n2)nc1>>Cc1nc2c(F)cc(-c3nc(Nc4ccc(CBr)cn4)ncc3F)cc2[nH]1`
- 반응식 그림: `route_2/step_03.png`
- 비고: 정의된 SMARTS 패턴에 해당하지 않습니다. 수작업 확인 필요.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 4: N-알킬화

- 반응식: `CC(C)I.Cc1nc2c(F)cc(-c3nc(Nc4ccc(CBr)cn4)ncc3F)cc2[nH]1>>Cc1nc2c(F)cc(-c3nc(Nc4ccc(CBr)cn4)ncc3F)cc2n1C(C)C`
- 반응식 그림: `route_2/step_04.png`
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

#### 단계 5: N-알킬화

- 반응식: `CCN1CCNCC1.Cc1nc2c(F)cc(-c3nc(Nc4ccc(CBr)cn4)ncc3F)cc2n1C(C)C>>CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1`
- 반응식 그림: `route_2/step_05.png`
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

### 경로 3 — 7단계

- 출발물질: `CCN1CCNCC1`, `Cc1ccc(Br)nc1`, `O=C1CCC(=O)N1Br`, `N=C(N)N`, `CC(=O)O`, `CC(C)Nc1cc(C(O)C(F)=CN(C)C)cc(F)c1[N+](=O)[O-]`
- 산출율 모델 적용 가능 단계: 1/7 (적용률 14%)
- 예측 총 수율(적용 가능 단계 기준): 86.8% — 산출율 예측에 성공한 1개 단계의 곱
  - 주의: 도메인 밖 단계가 제외되었으므로 실제 총 수율의 상한에 해당합니다.
- 중간체 그림: `route_3/intermediates.png`

| 단계 | 반응 유형 | 신뢰도 | 촉매/리간드 | 염기 | 용매 | 온도(°C) | 예측 수율 | 산출율 모델 |
|---|---|---|---|---|---|---|---|---|
| 1 | Heck 반응 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 2 | 아마이드 커플링 | high | - / - | DIPEA 또는 트라이에틸아민 | DMF, DCM 또는 아세토나이트릴 | 0–25 | — | rxn_yields:skipped |
| 3 | 기타/미분류 | low | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 4 | Heck 반응 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 5 | N-알킬화 | high | - / - | K2CO3 또는 Cs2CO3 | DMF 또는 아세토나이트릴 | 25–80 | — | rxn_yields:skipped |
| 6 | Heck 반응 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 7 | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | medium | 없음 (금속 비촉매) / - | DIPEA, K2CO3 또는 TsOH 촉매 조건 | DMSO, NMP, 2-프로판올 또는 1,4-다이옥세인 | 80–140 | 86.8% | drfp_xgboost:ok |

#### 단계 1: Heck 반응

- 반응식: `CC(C)Nc1cc(C(O)C(F)=CN(C)C)cc(F)c1[N+](=O)[O-]>>CC(C)Nc1cc(C(O)C(F)=CN(C)C)cc(F)c1N`
- 반응식 그림: `route_3/step_01.png`
- 분류 근거:
  - 할로젠화 아릴 + 알켄
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 2: 아마이드 커플링

- 반응식: `CC(=O)O.CC(C)Nc1cc(C(O)C(F)=CN(C)C)cc(F)c1N>>Cc1nc2c(F)cc(C(O)C(F)=CN(C)C)cc2n1C(C)C`
- 반응식 그림: `route_3/step_02.png`
- 분류 근거:
  - 카복실산(또는 산 염화물) + 아민 조합
- 비고: 축합제(HATU/EDC 등) 또는 산 염화물 경로. 산출율 모델 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: HATU/EDC·HOBt 등 축합제를 쓰는 아마이드 커플링 표준 조건
  - 분위기: 대기
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 3: 기타/미분류

- 반응식: `Cc1ccc(Br)nc1.O=C1CCC(=O)N1Br>>BrCc1ccc(Br)nc1`
- 반응식 그림: `route_3/step_03.png`
- 비고: 정의된 SMARTS 패턴에 해당하지 않습니다. 수작업 확인 필요.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 4: Heck 반응

- 반응식: `Cc1nc2c(F)cc(C(O)C(F)=CN(C)C)cc2n1C(C)C>>Cc1nc2c(F)cc(C(=O)C(F)=CN(C)C)cc2n1C(C)C`
- 반응식 그림: `route_3/step_04.png`
- 분류 근거:
  - 할로젠화 아릴 + 알켄
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 5: N-알킬화

- 반응식: `CCN1CCNCC1.BrCc1ccc(Br)nc1>>CCN1CCN(Cc2ccc(Br)nc2)CC1`
- 반응식 그림: `route_3/step_05.png`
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

#### 단계 6: Heck 반응

- 반응식: `N=C(N)N.Cc1nc2c(F)cc(C(=O)C(F)=CN(C)C)cc2n1C(C)C>>Cc1nc2c(F)cc(-c3nc(N)ncc3F)cc2n1C(C)C`
- 반응식 그림: `route_3/step_06.png`
- 분류 근거:
  - 할로젠화 아릴 + 알켄
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 7: 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁

- 반응식: `CCN1CCN(Cc2ccc(Br)nc2)CC1.Cc1nc2c(F)cc(-c3nc(N)ncc3F)cc2n1C(C)C>>CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1`
- 반응식 그림: `route_3/step_07.png`
- 분류 근거:
  - 반응물에 방향족 아민(Ar–NH–) 존재
  - 할로젠화 아릴의 할로젠이 생성물에서 소비됨
  - Br가 고리 질소의 ortho 위치에 있어 Meisenheimer 중간체가 안정화됨
- 비고: 생성물이 동일하여 SNAr와 Pd 촉매 Buchwald–Hartwig 아민화를 구조만으로 구분할 수 없습니다. 두 경로 모두 보고서에 제시하고, 산출율은 Buchwald–Hartwig 모델로 예측하되 전제 조건을 명시합니다.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 활성화된 헤테로아릴 할라이드의 친핵성 방향족 치환 표준 조건
  - 분위기: 대기 또는 질소
- 산출율 예측 출처: drfp_xgboost (상태 ok)
  - 예측 수율: 86.8% (원시 출력 None)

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
- [conditions (경로 1 단계 4)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 1 단계 5)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 1 단계 6)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 2 단계 1)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 2 단계 2)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 2 단계 3)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 2 단계 4)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 2 단계 5)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 3 단계 1)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 3 단계 2)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 3 단계 3)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 3 단계 4)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 3 단계 5)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 3 단계 6)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 3 단계 7)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.

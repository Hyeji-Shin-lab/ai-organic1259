# 예측 결과 요약 — paclitaxel

- 생성 시각: 2026-12-14T16:28:01
- 실행 환경: Windows-10-10.0.26300-SP0 / Python 3.11.9
- 연산 장치: CPU (CUDA 비활성화)

## 1. 대상 물질

- 이름: paclitaxel
- SMILES: `CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](O)[C@@H](NC(=O)c4ccccc4)c4ccccc4)C(C)=C1C3(C)C)[C@]1(OC(C)=O)CO[C@@H]1C[C@@H]2O`
- 분자식: C47H51NO14 / 분자량: 853.92
- cLogP 3.74 · TPSA 221.29 Å² · HBD 4 · HBA 14 · 회전가능결합 10
- 고리 7개(방향족 3개) · 입체중심 11개 · 무거운원자 62개
- 구조 이미지: `target.png`

## 2. 합성 경로 예측

- 사용 모델: aizynthfinder (상태: ok, 53.99초)

### 경로 1 — 5단계

- 출발물질: `CC(=O)OC(C)=O`, `CC(=O)OC(C)=O`, `O=C(O)c1ccccc1`, `O=C(O)c1ccccc1`, `CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](O)[C@](O)(C[C@@H]1OC(=O)[C@H](O)[C@@H](NC(=O)c1ccccc1)c1ccccc1)C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O`
- 산출율 모델 적용 가능 단계: 0/5 (적용률 0%)
- 중간체 그림: `route_1/intermediates.png`

| 단계 | 반응 유형 | 신뢰도 | 촉매/리간드 | 염기 | 용매 | 온도(°C) | 예측 수율 | 산출율 모델 |
|---|---|---|---|---|---|---|---|---|
| 1 | 카보닐 환원 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 2 | 카보닐 환원 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 3 | 카보닐 환원 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 4 | 카보닐 환원 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 5 | 카보닐 환원 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |

#### 단계 1: 카보닐 환원

- 반응식: `O=C(O)c1ccccc1.CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](O)[C@](O)(C[C@@H]1OC(=O)[C@H](O)[C@@H](NC(=O)c1ccccc1)c1ccccc1)C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O>>CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](O)[C@](O)(C[C@@H]1OC(=O)[C@H](OC(=O)c1ccccc1)[C@@H](NC(=O)c1ccccc1)c1ccccc1)C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O`
- 반응식 그림: `route_1/step_01.png`
- 분류 근거:
  - 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 비고: LiAlH4, NaBH4 등 환원제 사용. 산출율 모델 학습 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 2: 카보닐 환원

- 반응식: `O=C(O)c1ccccc1.CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](O)[C@](O)(C[C@@H]1OC(=O)[C@H](OC(=O)c1ccccc1)[C@@H](NC(=O)c1ccccc1)c1ccccc1)C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O>>CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](OC(=O)c4ccccc4)[C@](O)(C[C@@H]1OC(=O)[C@H](OC(=O)c1ccccc1)[C@@H](NC(=O)c1ccccc1)c1ccccc1)C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O`
- 반응식 그림: `route_1/step_02.png`
- 분류 근거:
  - 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 비고: LiAlH4, NaBH4 등 환원제 사용. 산출율 모델 학습 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 3: 카보닐 환원

- 반응식: `CC(=O)OC(C)=O.CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](OC(=O)c4ccccc4)[C@](O)(C[C@@H]1OC(=O)[C@H](OC(=O)c1ccccc1)[C@@H](NC(=O)c1ccccc1)c1ccccc1)C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O>>CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](OC(=O)c4ccccc4)[C@@H](NC(=O)c4ccccc4)c4ccccc4)C(C)=C1C3(C)C)[C@]1(O)CO[C@@H]1C[C@@H]2O`
- 반응식 그림: `route_1/step_03.png`
- 분류 근거:
  - 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 비고: LiAlH4, NaBH4 등 환원제 사용. 산출율 모델 학습 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 4: 카보닐 환원

- 반응식: `CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](OC(=O)c4ccccc4)[C@@H](NC(=O)c4ccccc4)c4ccccc4)C(C)=C1C3(C)C)[C@]1(O)CO[C@@H]1C[C@@H]2O>>CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](O)[C@@H](NC(=O)c4ccccc4)c4ccccc4)C(C)=C1C3(C)C)[C@]1(O)CO[C@@H]1C[C@@H]2O`
- 반응식 그림: `route_1/step_04.png`
- 분류 근거:
  - 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 비고: LiAlH4, NaBH4 등 환원제 사용. 산출율 모델 학습 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 5: 카보닐 환원

- 반응식: `CC(=O)OC(C)=O.CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](O)[C@@H](NC(=O)c4ccccc4)c4ccccc4)C(C)=C1C3(C)C)[C@]1(O)CO[C@@H]1C[C@@H]2O>>CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](O)[C@@H](NC(=O)c4ccccc4)c4ccccc4)C(C)=C1C3(C)C)[C@]1(OC(C)=O)CO[C@@H]1C[C@@H]2O`
- 반응식 그림: `route_1/step_05.png`
- 분류 근거:
  - 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 비고: LiAlH4, NaBH4 등 환원제 사용. 산출율 모델 학습 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

### 경로 2 — 5단계

- 출발물질: `O=C(O)c1ccccc1`, `CC(=O)OC(C)=O`, `CC(=O)OC(C)=O`, `O=C(O)c1ccccc1`, `CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](O)[C@](O)(C[C@@H]1OC(=O)[C@H](O)[C@H](c1ccccc1)[N+](=O)[O-])C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O`
- 산출율 모델 적용 가능 단계: 0/5 (적용률 0%)
- 중간체 그림: `route_2/intermediates.png`

| 단계 | 반응 유형 | 신뢰도 | 촉매/리간드 | 염기 | 용매 | 온도(°C) | 예측 수율 | 산출율 모델 |
|---|---|---|---|---|---|---|---|---|
| 1 | 카보닐 환원 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 2 | 카보닐 환원 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 3 | 카보닐 환원 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 4 | 기타/미분류 | low | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 5 | 아마이드 커플링 | high | - / - | DIPEA 또는 트라이에틸아민 | DMF, DCM 또는 아세토나이트릴 | 0–25 | — | rxn_yields:skipped |

#### 단계 1: 카보닐 환원

- 반응식: `O=C(O)c1ccccc1.CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](O)[C@](O)(C[C@@H]1OC(=O)[C@H](O)[C@H](c1ccccc1)[N+](=O)[O-])C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O>>CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](OC(=O)c4ccccc4)[C@](O)(C[C@@H]1OC(=O)[C@H](O)[C@H](c1ccccc1)[N+](=O)[O-])C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O`
- 반응식 그림: `route_2/step_01.png`
- 분류 근거:
  - 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 비고: LiAlH4, NaBH4 등 환원제 사용. 산출율 모델 학습 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 2: 카보닐 환원

- 반응식: `CC(=O)OC(C)=O.CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](OC(=O)c4ccccc4)[C@](O)(C[C@@H]1OC(=O)[C@H](O)[C@H](c1ccccc1)[N+](=O)[O-])C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O>>CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](O)[C@H](c4ccccc4)[N+](=O)[O-])C(C)=C1C3(C)C)[C@]1(O)CO[C@@H]1C[C@@H]2O`
- 반응식 그림: `route_2/step_02.png`
- 분류 근거:
  - 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 비고: LiAlH4, NaBH4 등 환원제 사용. 산출율 모델 학습 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 3: 카보닐 환원

- 반응식: `CC(=O)OC(C)=O.CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](O)[C@H](c4ccccc4)[N+](=O)[O-])C(C)=C1C3(C)C)[C@]1(O)CO[C@@H]1C[C@@H]2O>>CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](O)[C@H](c4ccccc4)[N+](=O)[O-])C(C)=C1C3(C)C)[C@]1(OC(C)=O)CO[C@@H]1C[C@@H]2O`
- 반응식 그림: `route_2/step_03.png`
- 분류 근거:
  - 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 비고: LiAlH4, NaBH4 등 환원제 사용. 산출율 모델 학습 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 4: 기타/미분류

- 반응식: `CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](O)[C@H](c4ccccc4)[N+](=O)[O-])C(C)=C1C3(C)C)[C@]1(OC(C)=O)CO[C@@H]1C[C@@H]2O>>CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](O)[C@@H](N)c4ccccc4)C(C)=C1C3(C)C)[C@]1(OC(C)=O)CO[C@@H]1C[C@@H]2O`
- 반응식 그림: `route_2/step_04.png`
- 비고: 정의된 SMARTS 패턴에 해당하지 않습니다. 수작업 확인 필요.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 5: 아마이드 커플링

- 반응식: `O=C(O)c1ccccc1.CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](O)[C@@H](N)c4ccccc4)C(C)=C1C3(C)C)[C@]1(OC(C)=O)CO[C@@H]1C[C@@H]2O>>CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](O)[C@@H](NC(=O)c4ccccc4)c4ccccc4)C(C)=C1C3(C)C)[C@]1(OC(C)=O)CO[C@@H]1C[C@@H]2O`
- 반응식 그림: `route_2/step_05.png`
- 분류 근거:
  - 카복실산(또는 산 염화물) + 아민 조합
  - 생성물에 아마이드 결합 존재
- 비고: 축합제(HATU/EDC 등) 또는 산 염화물 경로. 산출율 모델 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: HATU/EDC·HOBt 등 축합제를 쓰는 아마이드 커플링 표준 조건
  - 분위기: 대기
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

### 경로 3 — 5단계

- 출발물질: `O=C(O)c1ccccc1`, `CC(=O)OC(C)=O`, `CC(=O)OC(C)=O`, `O=C(O)c1ccccc1`, `CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](O)[C@](O)(C[C@@H]1OC(=O)[C@@H]1OC(=O)N[C@H]1c1ccccc1)C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O`
- 산출율 모델 적용 가능 단계: 0/5 (적용률 0%)
- 중간체 그림: `route_3/intermediates.png`

| 단계 | 반응 유형 | 신뢰도 | 촉매/리간드 | 염기 | 용매 | 온도(°C) | 예측 수율 | 산출율 모델 |
|---|---|---|---|---|---|---|---|---|
| 1 | 카보닐 환원 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 2 | 카보닐 환원 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 3 | 카보닐 환원 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 4 | 카보닐 환원 | medium | 미상 / 미상 | 미상 | 미상 | 미상 | — | rxn_yields:skipped |
| 5 | 아마이드 커플링 | high | - / - | DIPEA 또는 트라이에틸아민 | DMF, DCM 또는 아세토나이트릴 | 0–25 | — | rxn_yields:skipped |

#### 단계 1: 카보닐 환원

- 반응식: `O=C(O)c1ccccc1.CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](O)[C@](O)(C[C@@H]1OC(=O)[C@@H]1OC(=O)N[C@H]1c1ccccc1)C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O>>CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](OC(=O)c4ccccc4)[C@](O)(C[C@@H]1OC(=O)[C@@H]1OC(=O)N[C@H]1c1ccccc1)C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O`
- 반응식 그림: `route_3/step_01.png`
- 분류 근거:
  - 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 비고: LiAlH4, NaBH4 등 환원제 사용. 산출율 모델 학습 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 2: 카보닐 환원

- 반응식: `CC(=O)OC(C)=O.CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](OC(=O)c4ccccc4)[C@](O)(C[C@@H]1OC(=O)[C@@H]1OC(=O)N[C@H]1c1ccccc1)C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O>>CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@@H]4OC(=O)N[C@H]4c4ccccc4)C(C)=C1C3(C)C)[C@]1(O)CO[C@@H]1C[C@@H]2O`
- 반응식 그림: `route_3/step_02.png`
- 분류 근거:
  - 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 비고: LiAlH4, NaBH4 등 환원제 사용. 산출율 모델 학습 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 3: 카보닐 환원

- 반응식: `CC(=O)OC(C)=O.CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@@H]4OC(=O)N[C@H]4c4ccccc4)C(C)=C1C3(C)C)[C@]1(O)CO[C@@H]1C[C@@H]2O>>CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@@H]4OC(=O)N[C@H]4c4ccccc4)C(C)=C1C3(C)C)[C@]1(OC(C)=O)CO[C@@H]1C[C@@H]2O`
- 반응식 그림: `route_3/step_03.png`
- 분류 근거:
  - 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 비고: LiAlH4, NaBH4 등 환원제 사용. 산출율 모델 학습 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 4: 카보닐 환원

- 반응식: `CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@@H]4OC(=O)N[C@H]4c4ccccc4)C(C)=C1C3(C)C)[C@]1(OC(C)=O)CO[C@@H]1C[C@@H]2O>>CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](O)[C@@H](N)c4ccccc4)C(C)=C1C3(C)C)[C@]1(OC(C)=O)CO[C@@H]1C[C@@H]2O`
- 반응식 그림: `route_3/step_04.png`
- 분류 근거:
  - 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 비고: LiAlH4, NaBH4 등 환원제 사용. 산출율 모델 학습 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: 해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음
  - 분위기: 미상
- 산출율 예측 출처: rxn_yields (상태 skipped)
  - 사유: 이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.

#### 단계 5: 아마이드 커플링

- 반응식: `O=C(O)c1ccccc1.CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](O)[C@@H](N)c4ccccc4)C(C)=C1C3(C)C)[C@]1(OC(C)=O)CO[C@@H]1C[C@@H]2O>>CC(=O)O[C@@H]1C(=O)[C@@]2(C)[C@H]([C@H](OC(=O)c3ccccc3)[C@]3(O)C[C@H](OC(=O)[C@H](O)[C@@H](NC(=O)c4ccccc4)c4ccccc4)C(C)=C1C3(C)C)[C@]1(OC(C)=O)CO[C@@H]1C[C@@H]2O`
- 반응식 그림: `route_3/step_05.png`
- 분류 근거:
  - 카복실산(또는 산 염화물) + 아민 조합
  - 생성물에 아마이드 결합 존재
- 비고: 축합제(HATU/EDC 등) 또는 산 염화물 경로. 산출율 모델 도메인 밖.
- 조건 예측 출처: rule_based_fallback (상태 fallback)
  - 사유: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
  - 조건 근거: HATU/EDC·HOBt 등 축합제를 쓰는 아마이드 커플링 표준 조건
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
- [conditions (경로 1 단계 4)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
- [conditions (경로 1 단계 5)] rule_based_fallback / fallback: PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. 문헌 표준 조건표로 대체했습니다.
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

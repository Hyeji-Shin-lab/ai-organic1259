# 보고서 작성 지시서 (BRIEF)

이 파일 하나만 읽고 `report/report.md`를 작성한다.
아래 수치는 예측 파이프라인이 실제로 산출한 값이다. 그대로 사용한다.

## 목차와 분량 배분 (총 16~20쪽 목표, 상한 20쪽)

분량을 아끼지 말 것. 각 절은 충분히 서술하고, 표와 그림을 적극적으로 쓴다.

1. 서론 — 1.5쪽. 역합성 계획의 개념, AI 기반 합성 예측이 필요한 이유,
   세 가지 예측 과제(경로·조건·산출율)의 관계, 보고서 구성.
2. 대상 물질 선정 — 2.5쪽. **필수.** 구조 이미지 포함.
   각 물질의 약리학적 의의(표적, 적응증)를 먼저 서술한 뒤,
   왜 이 물질인가를 산출율 모델의 학습 도메인과 연결해 논할 것.
   난이도 3단 설계(메인·대조군·실패사례)의 의도를 분명히 밝힐 것.
3. 합성 경로 예측 결과 — 5쪽. **필수.** 단계별 반응식 그림 필수.
   메인 물질은 AI 예측 경로 여러 개를 비교하고, 문헌 수렴형 경로와도 대조할 것.
   대조군과 실패 사례의 경로도 각각 다룰 것.
   각 단계의 반응 유형 분류 근거를 함께 서술할 것.
4. 합성 조건 예측 결과 — 2.5쪽. **필수.** 조건 출처를 표에 명시.
   조건 스크리닝 결과를 표로 제시하고 화학적으로 해석할 것.
5. 산출율 예측 결과 — 2.5쪽. **필수.** 단계별 예측값, 도메인 적용률,
   총수율 추정과 그 해석상 한계, 병목 단계 식별.
6. 종합 결론 — 2쪽. **필수.** 각 절의 요약 반복이 아니라 통합 판단을 제시.
   권장 경로와 그 근거, 예상되는 실험적 병목, 실험 착수 시 우선 확인 사항,
   세 모델 결과가 일치하거나 충돌하는 지점.
7. AI 모델의 성능 및 한계점 — 3.5쪽. **필수.** 아래 실패 기록을 근거로 구체적으로.
   실패 물질과 성공 물질의 구조적 차이를 표로 대비할 것.
8. 사용 모델 정보 — 0.5쪽. 아래 표 그대로 수록.

## 문체 규칙 (반드시 지킬 것)

- 한국어 '-이다/-하였다' 체. '-습니다' 체 금지.
- 학부 전공 보고서 수준의 건조한 설명문. 감탄·광고 문구 금지.
- 한 문장 60자 안팎. 쉼표로 길게 잇지 말 것.
- "~라고 할 수 있다", "~인 것으로 보인다" 같은 완충 표현 남발 금지.
- "본 보고서에서는 ~에 대해 알아보았다" 같은 상투적 맺음말 금지.
- "혁신적", "놀라운" 등 가치 평가 형용사 금지.
- 불릿만 늘어놓지 말 것. 각 절은 서술형 문단을 포함할 것.
- 예측값에는 출처 모델명을 함께 적을 것. (예: "DRFP+XGBoost 예측 기준 80.5%")
- 화합물명·반응명은 한국어로 쓰되 처음 등장할 때 영문 병기.
- 그림은 본문에서 "그림 N에 나타난 바와 같이" 형태로 반드시 인용할 것.

## 금지 사항

1. 아래에 없는 수치를 만들어내지 말 것.
2. "예측 미수행"인 단계에 임의의 수율을 쓰지 말 것.
3. `사람 입력 경로`로 표시된 문헌 경로를 AI 예측으로 서술하지 말 것.
4. 조건 출처가 `rule_based_fallback`이면 "문헌 표준 조건 참조값"으로 명시할 것.
5. 모델이 실패한 사실을 숨기지 말 것. 실패는 한계점 절의 핵심 근거다.

## 자료 1 — 대상 물질과 경로 탐색 결과

| 물질 | 분자식 | 분자량 | 입체중심 | 고리 | 완결 경로 | 경로 후보 수 | 재고 내 출발물질 |
|---|---|---|---|---|---|---|---|
| abemaciclib | C27H32F2N8 | 506.61 | 0 | 5 | 실패 | 644 | 5/6 |
| abemaciclib-literature | C27H32F2N8 | 506.61 | 0 | 5 | 해당 없음 | — | — |
| losartan | C22H23ClN6O | 422.92 | 0 | 4 | 성공 | 854 | 3/3 |
| paclitaxel | C47H51NO14 | 853.92 | 11 | 7 | 실패 | 1344 | 4/5 |

역할: `abemaciclib` = 메인(AI 예측 경로), `abemaciclib-literature` = 메인의 문헌 수렴형 경로(사람 입력, AI 예측 아님), `losartan` = 쉬운 대조군, `paclitaxel` = 실패 사례.

## 자료 2 — 경로별 단계와 산출율 (탐색된 모든 경로)

### abemaciclib — 경로 1 (6단계)

- 경로 출처: aizynthfinder
- 산출율 모델 적용: 1/6 (17%)
- 출발물질: `CCN1CCNCC1`, `Cc1ccc(Br)nc1`, `O=C1CCC(=O)N1Br`, `N=C(N)N`, `CC(=O)O`, `CC(C)Nc1cc(C(O)C(F)=CN(C)C)cc(F)c1N`
- 적용 단계 기준 총수율 추정: 86.8% (도메인 밖 단계 제외이므로 실제 총수율의 상한에 해당)

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 그림 경로 |
|---|---|---|---|---|
| 1 | 아마이드 커플링 | high | 예측 미수행 | `abemaciclib/route_1/step_01.png` |
| 2 | 기타/미분류 | low | 예측 미수행 | `abemaciclib/route_1/step_02.png` |
| 3 | Heck 반응 | medium | 예측 미수행 | `abemaciclib/route_1/step_03.png` |
| 4 | N-알킬화 | high | 예측 미수행 | `abemaciclib/route_1/step_04.png` |
| 5 | Heck 반응 | medium | 예측 미수행 | `abemaciclib/route_1/step_05.png` |
| 6 | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | medium | 86.8% | `abemaciclib/route_1/step_06.png` |

반응 유형 분류 근거:

- 단계 1 (아마이드 커플링): 카복실산(또는 산 염화물) + 아민 조합
- 단계 3 (Heck 반응): 할로젠화 아릴 + 알켄
- 단계 4 (N-알킬화): 알킬(또는 벤질) 할라이드가 생성물에서 소비됨; 아릴 할라이드는 생성물에 그대로 남아 반응에 참여하지 않음
- 단계 5 (Heck 반응): 할로젠화 아릴 + 알켄
- 단계 6 (친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁): 반응물에 방향족 아민(Ar–NH–) 존재; 할로젠화 아릴의 할로젠이 생성물에서 소비됨; Br가 고리 질소의 ortho 위치에 있어 Meisenheimer 중간체가 안정화됨

조건 스크리닝 (단계 6): 리간드·염기 12조합 예측 결과 최고 86.8%, 중앙값 59.0%, 최저 32.2%. 조건 선택만으로 수율이 2.7배 차이난다.

### abemaciclib — 경로 2 (5단계)

- 경로 출처: aizynthfinder
- 산출율 모델 적용: 1/5 (20%)
- 출발물질: `CCN1CCNCC1`, `CC(C)I`, `O=C1CCC(=O)N1Br`, `Cc1ccc(N)nc1`, `O=P(Cl)(Cl)Cl`, `Cc1nc2c(F)cc(-c3nc(O)ncc3F)cc2[nH]1`
- 적용 단계 기준 총수율 추정: 80.5% (도메인 밖 단계 제외이므로 실제 총수율의 상한에 해당)

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 그림 경로 |
|---|---|---|---|---|
| 1 | 기타/미분류 | low | 예측 미수행 | `abemaciclib/route_2/step_01.png` |
| 2 | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | medium | 80.5% | `abemaciclib/route_2/step_02.png` |
| 3 | 기타/미분류 | low | 예측 미수행 | `abemaciclib/route_2/step_03.png` |
| 4 | N-알킬화 | high | 예측 미수행 | `abemaciclib/route_2/step_04.png` |
| 5 | N-알킬화 | high | 예측 미수행 | `abemaciclib/route_2/step_05.png` |

반응 유형 분류 근거:

- 단계 2 (친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁): 반응물에 방향족 아민(Ar–NH–) 존재; 반응물에 아졸 N–H 존재; 할로젠화 아릴의 할로젠이 생성물에서 소비됨
- 단계 4 (N-알킬화): 알킬(또는 벤질) 할라이드가 생성물에서 소비됨; 아릴 할라이드는 생성물에 그대로 남아 반응에 참여하지 않음
- 단계 5 (N-알킬화): 알킬(또는 벤질) 할라이드가 생성물에서 소비됨; 아릴 할라이드는 생성물에 그대로 남아 반응에 참여하지 않음

조건 스크리닝 (단계 2): 리간드·염기 12조합 예측 결과 최고 80.5%, 중앙값 50.2%, 최저 27.3%. 조건 선택만으로 수율이 2.9배 차이난다.

### abemaciclib — 경로 3 (7단계)

- 경로 출처: aizynthfinder
- 산출율 모델 적용: 1/7 (14%)
- 출발물질: `CCN1CCNCC1`, `Cc1ccc(Br)nc1`, `O=C1CCC(=O)N1Br`, `N=C(N)N`, `CC(=O)O`, `CC(C)Nc1cc(C(O)C(F)=CN(C)C)cc(F)c1[N+](=O)[O-]`
- 적용 단계 기준 총수율 추정: 86.8% (도메인 밖 단계 제외이므로 실제 총수율의 상한에 해당)

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 그림 경로 |
|---|---|---|---|---|
| 1 | Heck 반응 | medium | 예측 미수행 | `abemaciclib/route_3/step_01.png` |
| 2 | 아마이드 커플링 | high | 예측 미수행 | `abemaciclib/route_3/step_02.png` |
| 3 | 기타/미분류 | low | 예측 미수행 | `abemaciclib/route_3/step_03.png` |
| 4 | Heck 반응 | medium | 예측 미수행 | `abemaciclib/route_3/step_04.png` |
| 5 | N-알킬화 | high | 예측 미수행 | `abemaciclib/route_3/step_05.png` |
| 6 | Heck 반응 | medium | 예측 미수행 | `abemaciclib/route_3/step_06.png` |
| 7 | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | medium | 86.8% | `abemaciclib/route_3/step_07.png` |

반응 유형 분류 근거:

- 단계 1 (Heck 반응): 할로젠화 아릴 + 알켄
- 단계 2 (아마이드 커플링): 카복실산(또는 산 염화물) + 아민 조합
- 단계 4 (Heck 반응): 할로젠화 아릴 + 알켄
- 단계 5 (N-알킬화): 알킬(또는 벤질) 할라이드가 생성물에서 소비됨; 아릴 할라이드는 생성물에 그대로 남아 반응에 참여하지 않음
- 단계 6 (Heck 반응): 할로젠화 아릴 + 알켄
- 단계 7 (친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁): 반응물에 방향족 아민(Ar–NH–) 존재; 할로젠화 아릴의 할로젠이 생성물에서 소비됨; Br가 고리 질소의 ortho 위치에 있어 Meisenheimer 중간체가 안정화됨

조건 스크리닝 (단계 7): 리간드·염기 12조합 예측 결과 최고 86.8%, 중앙값 59.0%, 최저 32.2%. 조건 선택만으로 수율이 2.7배 차이난다.

### abemaciclib-literature — 경로 1 (3단계)

- 경로 출처: 사람 입력 경로 (문헌 보고 수렴형 경로 (사람이 입력 — AI 예측 아님))
- 산출율 모델 적용: 2/3 (67%)
- 출발물질: `CC1(C)OB(c2cc(F)c3nc(C)n(C(C)C)c3c2)OC1(C)C`, `Clc1ncc(F)c(Cl)n1`, `O=Cc1ccc(N)nc1`, `CCN1CCNCC1`
- 적용 단계 기준 총수율 추정: 16.42% (도메인 밖 단계 제외이므로 실제 총수율의 상한에 해당)

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 그림 경로 |
|---|---|---|---|---|
| 1 | Suzuki–Miyaura 크로스 커플링 | high | 20.4% | `abemaciclib-literature/route_1/step_01.png` |
| 2 | 환원적 아민화 | high | 예측 미수행 | `abemaciclib-literature/route_1/step_02.png` |
| 3 | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | medium | 80.5% | `abemaciclib-literature/route_1/step_03.png` |

반응 유형 분류 근거:

- 단계 1 (Suzuki–Miyaura 크로스 커플링): 반응물에 보론산 피나콜 에스터 존재; 붕소 친핵체와 할로젠화 아릴이 모두 생성물에서 소비됨
- 단계 2 (환원적 아민화): 알데하이드 + 아민
- 단계 3 (친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁): 반응물에 방향족 아민(Ar–NH–) 존재; 할로젠화 아릴의 할로젠이 생성물에서 소비됨; Cl가 고리 질소의 ortho 위치에 있어 Meisenheimer 중간체가 안정화됨

조건 스크리닝 (단계 3): 리간드·염기 12조합 예측 결과 최고 80.5%, 중앙값 50.0%, 최저 27.1%. 조건 선택만으로 수율이 3.0배 차이난다.

### losartan — 경로 1 (2단계)

- 경로 출처: aizynthfinder
- 산출율 모델 적용: 1/2 (50%)
- 출발물질: `Brc1ccccc1-c1nnn[nH]1`, `CCCCc1nc(Cl)c(CO)[nH]1`, `OB(O)c1ccc(CBr)cc1`
- 적용 단계 기준 총수율 추정: 13.9% (도메인 밖 단계 제외이므로 실제 총수율의 상한에 해당)

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 그림 경로 |
|---|---|---|---|---|
| 1 | N-알킬화 | high | 예측 미수행 | `losartan/route_1/step_01.png` |
| 2 | Suzuki–Miyaura 크로스 커플링 | high | 13.9% | `losartan/route_1/step_02.png` |

반응 유형 분류 근거:

- 단계 1 (N-알킬화): 알킬(또는 벤질) 할라이드가 생성물에서 소비됨; 아릴 할라이드는 생성물에 그대로 남아 반응에 참여하지 않음
- 단계 2 (Suzuki–Miyaura 크로스 커플링): 반응물에 아릴 보론산(c-B(OH)2) 존재; 붕소 친핵체와 할로젠화 아릴이 모두 생성물에서 소비됨

### losartan — 경로 2 (2단계)

- 경로 출처: aizynthfinder
- 산출율 모델 적용: 1/2 (50%)
- 출발물질: `OB(O)c1ccccc1-c1nnn[nH]1`, `CCCCc1nc(Cl)c(CO)[nH]1`, `BrCc1ccc(Br)cc1`
- 적용 단계 기준 총수율 추정: 14.2% (도메인 밖 단계 제외이므로 실제 총수율의 상한에 해당)

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 그림 경로 |
|---|---|---|---|---|
| 1 | N-알킬화 | high | 예측 미수행 | `losartan/route_2/step_01.png` |
| 2 | Suzuki–Miyaura 크로스 커플링 | high | 14.2% | `losartan/route_2/step_02.png` |

반응 유형 분류 근거:

- 단계 1 (N-알킬화): 알킬(또는 벤질) 할라이드가 생성물에서 소비됨; 아릴 할라이드는 생성물에 그대로 남아 반응에 참여하지 않음
- 단계 2 (Suzuki–Miyaura 크로스 커플링): 반응물에 아릴 보론산(c-B(OH)2) 존재; 붕소 친핵체와 할로젠화 아릴이 모두 생성물에서 소비됨

### losartan — 경로 3 (2단계)

- 경로 출처: aizynthfinder
- 산출율 모델 적용: 1/2 (50%)
- 출발물질: `OB(O)c1ccccc1-c1nnn[nH]1`, `OCc1ccc(Br)cc1`, `CCCCc1nc(Cl)c(CO)[nH]1`
- 적용 단계 기준 총수율 추정: 14.2% (도메인 밖 단계 제외이므로 실제 총수율의 상한에 해당)

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 그림 경로 |
|---|---|---|---|---|
| 1 | 기타/미분류 | low | 예측 미수행 | `losartan/route_3/step_01.png` |
| 2 | Suzuki–Miyaura 크로스 커플링 | high | 14.2% | `losartan/route_3/step_02.png` |

반응 유형 분류 근거:

- 단계 2 (Suzuki–Miyaura 크로스 커플링): 반응물에 아릴 보론산(c-B(OH)2) 존재; 붕소 친핵체와 할로젠화 아릴이 모두 생성물에서 소비됨

### paclitaxel — 경로 1 (5단계)

- 경로 출처: aizynthfinder
- 산출율 모델 적용: 0/5 (0%)
- 출발물질: `CC(=O)OC(C)=O`, `CC(=O)OC(C)=O`, `O=C(O)c1ccccc1`, `O=C(O)c1ccccc1`, `CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](O)[C@](O)(C[C@@H]1OC(=O)[C@H](O)[C@@H](NC(=O)c1ccccc1)c1ccccc1)C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O`

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 그림 경로 |
|---|---|---|---|---|
| 1 | 카보닐 환원 | medium | 예측 미수행 | `paclitaxel/route_1/step_01.png` |
| 2 | 카보닐 환원 | medium | 예측 미수행 | `paclitaxel/route_1/step_02.png` |
| 3 | 카보닐 환원 | medium | 예측 미수행 | `paclitaxel/route_1/step_03.png` |
| 4 | 카보닐 환원 | medium | 예측 미수행 | `paclitaxel/route_1/step_04.png` |
| 5 | 카보닐 환원 | medium | 예측 미수행 | `paclitaxel/route_1/step_05.png` |

반응 유형 분류 근거:

- 단계 1 (카보닐 환원): 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 단계 2 (카보닐 환원): 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 단계 3 (카보닐 환원): 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 단계 4 (카보닐 환원): 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 단계 5 (카보닐 환원): 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨

### paclitaxel — 경로 2 (5단계)

- 경로 출처: aizynthfinder
- 산출율 모델 적용: 0/5 (0%)
- 출발물질: `O=C(O)c1ccccc1`, `CC(=O)OC(C)=O`, `CC(=O)OC(C)=O`, `O=C(O)c1ccccc1`, `CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](O)[C@](O)(C[C@@H]1OC(=O)[C@H](O)[C@H](c1ccccc1)[N+](=O)[O-])C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O`

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 그림 경로 |
|---|---|---|---|---|
| 1 | 카보닐 환원 | medium | 예측 미수행 | `paclitaxel/route_2/step_01.png` |
| 2 | 카보닐 환원 | medium | 예측 미수행 | `paclitaxel/route_2/step_02.png` |
| 3 | 카보닐 환원 | medium | 예측 미수행 | `paclitaxel/route_2/step_03.png` |
| 4 | 기타/미분류 | low | 예측 미수행 | `paclitaxel/route_2/step_04.png` |
| 5 | 아마이드 커플링 | high | 예측 미수행 | `paclitaxel/route_2/step_05.png` |

반응 유형 분류 근거:

- 단계 1 (카보닐 환원): 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 단계 2 (카보닐 환원): 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 단계 3 (카보닐 환원): 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 단계 5 (아마이드 커플링): 카복실산(또는 산 염화물) + 아민 조합; 생성물에 아마이드 결합 존재

### paclitaxel — 경로 3 (5단계)

- 경로 출처: aizynthfinder
- 산출율 모델 적용: 0/5 (0%)
- 출발물질: `O=C(O)c1ccccc1`, `CC(=O)OC(C)=O`, `CC(=O)OC(C)=O`, `O=C(O)c1ccccc1`, `CC1=C2[C@H](O)C(=O)[C@@]3(C)[C@H]([C@H](O)[C@](O)(C[C@@H]1OC(=O)[C@@H]1OC(=O)N[C@H]1c1ccccc1)C2(C)C)[C@]1(O)CO[C@@H]1C[C@@H]3O`

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 그림 경로 |
|---|---|---|---|---|
| 1 | 카보닐 환원 | medium | 예측 미수행 | `paclitaxel/route_3/step_01.png` |
| 2 | 카보닐 환원 | medium | 예측 미수행 | `paclitaxel/route_3/step_02.png` |
| 3 | 카보닐 환원 | medium | 예측 미수행 | `paclitaxel/route_3/step_03.png` |
| 4 | 카보닐 환원 | medium | 예측 미수행 | `paclitaxel/route_3/step_04.png` |
| 5 | 아마이드 커플링 | high | 예측 미수행 | `paclitaxel/route_3/step_05.png` |

반응 유형 분류 근거:

- 단계 1 (카보닐 환원): 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 단계 2 (카보닐 환원): 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 단계 3 (카보닐 환원): 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 단계 4 (카보닐 환원): 카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨
- 단계 5 (아마이드 커플링): 카복실산(또는 산 염화물) + 아민 조합; 생성물에 아마이드 결합 존재

## 자료 3 — 사용 가능한 그림 (경로는 `results/` 기준)

마크다운에 `![캡션](경로)` 형식으로 넣는다. 캡션 번호는 자동으로 붙으므로 쓰지 않는다.

**abemaciclib**

- `abemaciclib/target.png` — 대상 물질 구조
- `abemaciclib/route_1/step_01.png` — 1단계 아마이드 커플링
- `abemaciclib/route_1/step_02.png` — 2단계 기타/미분류
- `abemaciclib/route_1/step_03.png` — 3단계 Heck 반응
- `abemaciclib/route_1/step_04.png` — 4단계 N-알킬화
- `abemaciclib/route_1/step_05.png` — 5단계 Heck 반응
- `abemaciclib/route_1/step_06.png` — 6단계 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁

**abemaciclib-literature**

- `abemaciclib-literature/target.png` — 대상 물질 구조
- `abemaciclib-literature/route_1/step_01.png` — 1단계 Suzuki–Miyaura 크로스 커플링
- `abemaciclib-literature/route_1/step_02.png` — 2단계 환원적 아민화
- `abemaciclib-literature/route_1/step_03.png` — 3단계 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁

**losartan**

- `losartan/target.png` — 대상 물질 구조
- `losartan/route_1/step_01.png` — 1단계 N-알킬화
- `losartan/route_1/step_02.png` — 2단계 Suzuki–Miyaura 크로스 커플링

**paclitaxel**

- `paclitaxel/target.png` — 대상 물질 구조
- `paclitaxel/route_1/step_01.png` — 1단계 카보닐 환원
- `paclitaxel/route_1/step_02.png` — 2단계 카보닐 환원
- `paclitaxel/route_1/step_03.png` — 3단계 카보닐 환원
- `paclitaxel/route_1/step_04.png` — 4단계 카보닐 환원
- `paclitaxel/route_1/step_05.png` — 5단계 카보닐 환원

## 자료 4 — 산출율 모델 성능 (자체 학습, 학습 70% / 검증 30%)

| 모델 | 전체 반응 수 | 검증 세트 | R² | 평균절대오차 |
|---|---|---|---|---|
| Buchwald–Hartwig | 3955 | 1187 | 0.9534 | 3.91% |
| Suzuki–Miyaura | 5760 | 1728 | 0.8433 | 7.63% |

위 값은 모두 **검증 세트** 성능이다. Buchwald–Hartwig의 0.953은 문헌에 보고된 Yield-BERT(0.95)·DRFP(0.95)와 사실상 동일하여, 공개 보고 성능을 본 환경에서 재현한 것으로 볼 수 있다.

## 자료 5 — 실패 및 한계 기록 (한계점 절의 근거)

| 백엔드 / 상태 | 건수 |
|---|---|
| rule_based_fallback / fallback | 42 |

추가로 반드시 다룰 한계:

- 아베마시클립과 파클리탁셀은 탐색 예산을 늘려도(제한 300초, 반복 500회) 완결 경로를 찾지 못하였다. 경로 후보는 수백~천 개 이상 생성되었으나 모든 말단이 재고 화합물로 분해되지 않았다.
- 실패 여부는 분자량보다 재고 내 출발물질 확보 여부와 입체 복잡도에 좌우된다.
- AI가 제안한 경로는 보호·탈보호와 알킬화 같은 범용 반응이 많아 산출율 모델의 학습 도메인에 거의 들어가지 않는다. 반면 문헌 수렴형 경로는 크로스 커플링 중심이라 적용률이 높다. 이것이 본 프로젝트에서 관찰된 가장 중요한 한계다.
- 산출율 모델은 Buchwald–Hartwig과 Suzuki–Miyaura 고속실험 데이터로만 학습되었다. 고속실험 데이터에서 문헌 데이터로 넘어가면 성능이 크게 떨어지는 것이 알려져 있으므로, 예측값은 '고속실험과 유사한 조건에서의 기대치'로 해석해야 한다.
- SNAr와 Buchwald–Hartwig 아민화는 생성물이 같아 구조만으로 구분할 수 없다. 두 경로를 모두 제시하였다.
- 총수율 추정은 예측 가능한 단계만 곱한 값이므로 실제 총수율의 상한이다.

## 사용 모델 정보 (이 표를 보고서에 그대로 수록할 것)

| 예측 과제 | 사용 모델 | 저장소 |
|---|---|---|
| 합성 경로 | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder |
| 합성 경로(보조) | Synthex | https://github.com/schwallergroup/synthex/tree/submission |
| 합성 조건 | Parrot | https://github.com/wangxr0526/Parrot |
| 합성 조건(보조) | ASKCOS context_recommender | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| 산출율 | rxn_yields (Yield-BERT) | https://github.com/rxn4chemistry/rxn_yields |
| 산출율 | DRFP + XGBoost | https://github.com/reymond-group/drfp |

산출율 예측은 DRFP + XGBoost를 사용하였다. Parrot은 코드와 실행 환경이
준비되어 있었으나 학습된 가중치 파일이 배포되지 않아 사용하지 못하였고,
합성 조건은 반응 유형별 문헌 표준 조건표와 산출율 모델 기반 조건 스크리닝으로
대체하였다. 이 사실을 한계점 절에 기록할 것.

## 작성 후 할 일

`report/report.md` 작성이 끝나면 다음 명령으로 docx를 만든다.

```
"C:\Users\DS\ai-organic1259\repos\aizynthfinder\.venv311\Scripts\python.exe" .agents\skills\synthesis-route-report\scripts\make_report.py --md report\report.md --out "report\보고서.docx" --figures-root results --max-pages 20
```

그림 경고가 나오면 경로를 고쳐 다시 생성한다. 분량 초과 경고가 나오면 본문을 줄인다.
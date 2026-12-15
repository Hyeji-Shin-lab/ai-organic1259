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
   **자료 5(단계별 통합 표)를 반드시 싣고**, 네 모델이 같은 방향을 가리키는
   지점과 어긋나는 지점을 짚을 것.
   권장 경로와 그 근거, 예상되는 실험적 병목, 실험 착수 시 우선 확인 사항,
   세 모델 결과가 일치하거나 충돌하는 지점.
7. AI 모델의 성능 및 한계점 — 3.5쪽. **필수.**
   **자료 10(문헌 실측값과의 대조)을 반드시 포함한다.** 모델 예측을 실제
   보고된 수율·조건과 나란히 놓고 정량적으로 평가할 것.
   아래 자료 11(실행 환경과 재현 과정)의 내용을 반드시 포함한다.
   모델 정확도뿐 아니라 **공개 모델을 현재 환경에서 재현할 때의 장벽**
   (환경 노후화, 가중치 배포, 라이브러리 세대 차이)을 구체적으로 다룬다. 아래 실패 기록을 근거로 구체적으로.
   실패 물질과 성공 물질의 구조적 차이를 표로 대비할 것.
8. 추가 분석 — 2.5쪽. 아래 자료를 사용한다.
   - 산출율 모델 두 종(Yield-BERT, DRFP+XGBoost)의 예측 비교와 해석
   - MOPAC PM7 반경험적 양자 계산 결과(부분 전하, HOMO/LUMO)와
     데이터 기반 예측의 연결
   - Discovery Studio Visualizer 를 이용한 반응 자리의 3차원 접근성 분석
     (전자적 요인과 입체적 요인을 함께 논할 것, 그림 2장 포함)
9. 사용 모델 정보 — 0.5쪽. 아래 표 그대로 수록.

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

- 경로 출처: 사람 입력 경로 (문헌 보고 공정 경로 (사람이 입력 — AI 예측 아님))
- 산출율 모델 적용: 2/3 (67%)
- 출발물질: `CC1(C)OB(c2cc(F)c3nc(C)n(C(C)C)c3c2)OC1(C)C`, `Clc1ncc(F)c(Cl)n1`, `O=Cc1ccc(N)nc1`, `CCN1CCNCC1`
- 적용 단계 기준 총수율 추정: 16.12% (도메인 밖 단계 제외이므로 실제 총수율의 상한에 해당)

| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 그림 경로 |
|---|---|---|---|---|
| 1 | Suzuki–Miyaura 크로스 커플링 | high | 20.4% | `abemaciclib-literature/route_1/step_01.png` |
| 2 | 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁 | medium | 79.0% | `abemaciclib-literature/route_1/step_02.png` |
| 3 | 환원적 아민화 | high | 예측 미수행 | `abemaciclib-literature/route_1/step_03.png` |

반응 유형 분류 근거:

- 단계 1 (Suzuki–Miyaura 크로스 커플링): 반응물에 보론산 피나콜 에스터 존재; 붕소 친핵체와 할로젠화 아릴이 모두 생성물에서 소비됨
- 단계 2 (친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁): 반응물에 방향족 아민(Ar–NH–) 존재; 할로젠화 아릴의 할로젠이 생성물에서 소비됨; Cl가 고리 질소의 ortho 위치에 있어 Meisenheimer 중간체가 안정화됨
- 단계 3 (환원적 아민화): 알데하이드 + 아민

조건 스크리닝 (단계 2): 리간드·염기 12조합 예측 결과 최고 79.0%, 중앙값 49.2%, 최저 27.1%. 조건 선택만으로 수율이 2.9배 차이난다.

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
- `abemaciclib-literature/route_1/step_02.png` — 2단계 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁
- `abemaciclib-literature/route_1/step_03.png` — 3단계 환원적 아민화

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

## 자료 5 — 단계별 통합 표 (모든 모델 결과를 한 줄에)

**이 표가 '각 모델의 추론 결과를 취합한 결론' 절의 핵심 근거다.** 같은 반응 단계에 대해 네 종류의 모델이 각각 무엇을 말하는지 나란히 놓은 것이다. 보고서에서는 이 표를 그대로 싣고, 모델들이 일치하는 지점과 어긋나는 지점을 짚어 해석할 것.

| 물질 | 경로 | 단계 | 반응 유형 | 조건 예측(Parrot 1순위) | 수율 DRFP | 수율 BERT | 반응자리 전하 | LUMO(eV) | 6Å 내 원자 |
|---|---|---|---|---|---|---|---|---|---|
| abemaciclib | 1 | 1 | 아마이드 커플링 | CC(=O)O | — | — | — | — | — |
| abemaciclib | 1 | 2 | 기타/미분류 | ClC(Cl)(Cl)Cl, O=C(OOC(=O)c1ccccc1)c1ccccc1 | — | — | — | — | — |
| abemaciclib | 1 | 3 | Heck 반응 | O=[Mn]=O, ClCCl | — | — | — | — | — |
| abemaciclib | 1 | 4 | N-알킬화 | C1CCOC1 | — | — | — | — | — |
| abemaciclib | 1 | 5 | Heck 반응 | CN(C)C=O, Cl | — | — | — | — | — |
| abemaciclib | 1 | 6 | 친핵성 방향족 치환(SNAr) — Buchwal | CO | 86.8% | 10.3% | +0.1368 | -0.967 | 6 |
| abemaciclib | 2 | 1 | 기타/미분류 | ClCCl, CCN(C(C)C)C(C)C | — | — | — | — | — |
| abemaciclib | 2 | 2 | 친핵성 방향족 치환(SNAr) — Buchwal | CN1CCCC1=O | 80.5% | 7.1% | +0.2888 | -1.515 | 9 |
| abemaciclib | 2 | 3 | 기타/미분류 | ClC(Cl)(Cl)Cl | — | — | — | — | — |
| abemaciclib | 2 | 4 | N-알킬화 | CN(C)C=O, O=C([O-])[O-].[K+].[K+] | — | — | — | — | — |
| abemaciclib | 2 | 5 | N-알킬화 | C1CCOC1, CCN(CC)CC | — | — | — | — | — |
| abemaciclib | 3 | 1 | Heck 반응 | [Pd], CO | — | — | — | — | — |
| abemaciclib | 3 | 2 | 아마이드 커플링 | CC(=O)O | — | — | — | — | — |
| abemaciclib | 3 | 3 | 기타/미분류 | ClC(Cl)(Cl)Cl, O=C(OOC(=O)c1ccccc1)c1ccccc1 | — | — | — | — | — |
| abemaciclib | 3 | 4 | Heck 반응 | O=[Mn]=O, ClCCl | — | — | — | — | — |
| abemaciclib | 3 | 5 | N-알킬화 | C1CCOC1 | — | — | — | — | — |
| abemaciclib | 3 | 6 | Heck 반응 | CN(C)C=O, Cl | — | — | — | — | — |
| abemaciclib | 3 | 7 | 친핵성 방향족 치환(SNAr) — Buchwal | CO | 86.8% | 10.3% | +0.1368 | -0.967 | 6 |
| abemaciclib-literature | 1 | 1 | Suzuki–Miyaura 크로스 커플링 | c1ccc([P](c2ccccc2)(c2ccccc2)[Pd]([P](c2ccccc2)( | 20.4% | 0.0% | +0.2949 | -1.609 | 18 |
| abemaciclib-literature | 1 | 2 | 친핵성 방향족 치환(SNAr) — Buchwal | CN(C)C=O, [H-].[Na+] | 79.0% | 15.2% | — | — | — |
| abemaciclib-literature | 1 | 3 | 환원적 아민화 | ClCCl, CC(=O)O | — | — | +0.2891 | -1.462 | 9 |
| losartan | 1 | 1 | N-알킬화 | CN(C)C=O, O=C([O-])[O-].[Cs+].[Cs+] | — | — | — | — | — |
| losartan | 1 | 2 | Suzuki–Miyaura 크로스 커플링 | c1ccc([P](c2ccccc2)(c2ccccc2)[Pd]([P](c2ccccc2)( | 13.9% | 0.0% | +0.0409 | -1.462 | 15 |
| losartan | 2 | 1 | N-알킬화 | CN(C)C=O, O=C([O-])[O-].[K+].[K+] | — | — | — | — | — |
| losartan | 2 | 2 | Suzuki–Miyaura 크로스 커플링 | c1ccc([P](c2ccccc2)(c2ccccc2)[Pd]([P](c2ccccc2)( | 14.2% | 0.0% | +0.0399 | -1.23 | 10 |
| losartan | 3 | 1 | 기타/미분류 | O, [Na+].[OH-] | — | — | — | — | — |
| losartan | 3 | 2 | Suzuki–Miyaura 크로스 커플링 | c1ccc([P](c2ccccc2)(c2ccccc2)[Pd]([P](c2ccccc2)( | 14.2% | 0.0% | +0.0399 | -1.23 | 10 |
| paclitaxel | 1 | 1 | 카보닐 환원 | C1CCOC1, CCOC(=O)N=NC(=O)OCC | — | — | — | — | — |
| paclitaxel | 1 | 2 | 카보닐 환원 | C1CCOC1, CCOC(=O)N=NC(=O)OCC | — | — | — | — | — |
| paclitaxel | 1 | 3 | 카보닐 환원 | c1ccncc1 | — | — | — | — | — |
| paclitaxel | 1 | 4 | 카보닐 환원 | CO, O=C([O-])O.[Na+] | — | — | — | — | — |
| paclitaxel | 1 | 5 | 카보닐 환원 | c1ccncc1 | — | — | — | — | — |
| paclitaxel | 2 | 1 | 카보닐 환원 | C1CCOC1, CCOC(=O)N=NC(=O)OCC | — | — | — | — | — |
| paclitaxel | 2 | 2 | 카보닐 환원 | c1ccncc1 | — | — | — | — | — |
| paclitaxel | 2 | 3 | 카보닐 환원 | c1ccncc1 | — | — | — | — | — |
| paclitaxel | 2 | 4 | 기타/미분류 | [Zn], CC(=O)O | — | — | — | — | — |
| paclitaxel | 2 | 5 | 아마이드 커플링 | ClCCl, C(=NC1CCCCC1)=NC1CCCCC1 | — | — | — | — | — |
| paclitaxel | 3 | 1 | 카보닐 환원 | C1CCOC1, CCOC(=O)N=NC(=O)OCC | — | — | — | — | — |
| paclitaxel | 3 | 2 | 카보닐 환원 | c1ccncc1 | — | — | — | — | — |
| paclitaxel | 3 | 3 | 카보닐 환원 | c1ccncc1 | — | — | — | — | — |
| paclitaxel | 3 | 4 | 카보닐 환원 | ClCCl | — | — | — | — | — |
| paclitaxel | 3 | 5 | 아마이드 커플링 | ClCCl, C(=NC1CCCCC1)=NC1CCCCC1 | — | — | — | — | — |

읽는 법: 전하가 양으로 클수록 그 자리가 친전자성이 크고, LUMO 가 낮을수록 친핵체의 공격을 받기 쉽다. 6 Å 내 원자 수가 많을수록 입체적으로 붐빈다. 조건·수율·전자구조·입체구조가 같은 방향을 가리키는 단계와 서로 어긋나는 단계를 구분하여 서술할 것.

## 자료 6 — 합성 조건 예측 (Parrot)

Parrot(USPTO-Condition 학습 모델)으로 반응 34건의 조건을 예측하였다. 아래는 주요 단계의 상위 예측이다. 촉매·용매·시약은 SMILES로 표기되어 있으므로 보고서에는 화합물 이름으로 바꾸어 서술한다.

**abemaciclib 경로 1 단계 1** — 아마이드 커플링

| 순위 | 촉매 | 용매1 | 용매2 | 시약1 | 점수 |
|---|---|---|---|---|---|
| top-1 | — | CC(=O)O | — | — | -1.3593 |
| top-2 | — | O | — | — | -2.5169 |
| top-3 | — | Cc1ccccc1C | — | — | -2.947 |

**abemaciclib 경로 1 단계 2** — 기타/미분류

| 순위 | 촉매 | 용매1 | 용매2 | 시약1 | 점수 |
|---|---|---|---|---|---|
| top-1 | — | ClC(Cl)(Cl)Cl | — | O=C(OOC(=O)c1ccccc1)c1ccccc1 | -1.17 |
| top-2 | — | ClC(Cl)(Cl)Cl | — | CC(C)(C#N)N=NC(C)(C)C#N | -1.7427 |
| top-3 | O=C(OOC(=O)c1ccccc1)c1ccccc1 | ClC(Cl)(Cl)Cl | — | — | -1.9154 |

**abemaciclib 경로 1 단계 3** — Heck 반응

| 순위 | 촉매 | 용매1 | 용매2 | 시약1 | 점수 |
|---|---|---|---|---|---|
| top-1 | O=[Mn]=O | ClCCl | — | — | -1.2706 |
| top-2 | — | ClCCl | — | CC(=O)OI1(OC(C)=O)(OC(C)=O)OC(=O)c2ccccc21 | -1.5798 |
| top-3 | O=[Mn]=O | ClC(Cl)Cl | — | — | -2.2154 |

**abemaciclib 경로 1 단계 4** — N-알킬화

| 순위 | 촉매 | 용매1 | 용매2 | 시약1 | 점수 |
|---|---|---|---|---|---|
| top-1 | — | C1CCOC1 | — | — | -2.3566 |
| top-2 | — | CC#N | — | O=C([O-])[O-].[K+].[K+] | -2.49 |
| top-3 | — | CN(C)C=O | — | O=C([O-])[O-].[K+].[K+] | -2.7693 |

**abemaciclib 경로 1 단계 5** — Heck 반응

| 순위 | 촉매 | 용매1 | 용매2 | 시약1 | 점수 |
|---|---|---|---|---|---|
| top-1 | — | CN(C)C=O | — | Cl | -2.0918 |
| top-2 | — | CCO | — | Cl | -2.4487 |
| top-3 | — | CCO | — | O=C(O)O | -2.871 |

**abemaciclib 경로 1 단계 6** — 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁

| 순위 | 촉매 | 용매1 | 용매2 | 시약1 | 점수 |
|---|---|---|---|---|---|
| top-1 | — | CO | ClCCl | — | -0.1007 |
| top-2 | — | C1COCCO1 | — | CC1(C)c2cccc(P(c3ccccc3)c3ccccc3)c2Oc2c(P(c3ccccc3)c3ccccc3)cccc21 | -3.2691 |
| top-3 | — | CO | ClCCl | [Pd] | -5.7179 |

**abemaciclib 경로 2 단계 2** — 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁

| 순위 | 촉매 | 용매1 | 용매2 | 시약1 | 점수 |
|---|---|---|---|---|---|
| top-1 | — | CN1CCCC1=O | — | — | -3.0863 |
| top-2 | — | CCCCO | — | — | -3.2252 |
| top-3 | — | CN1CCCC1=O | — | O | -3.5702 |

**abemaciclib-literature 경로 1 단계 1** — Suzuki–Miyaura 크로스 커플링

| 순위 | 촉매 | 용매1 | 용매2 | 시약1 | 점수 |
|---|---|---|---|---|---|
| top-1 | c1ccc([P](c2ccccc2)(c2ccccc2)[Pd]([P](c2ccccc2)(c2ccccc2)c2ccccc2)([P](c2ccccc2)(c2ccccc2)c2ccccc2)[P](c2ccccc2)(c2ccccc2)c2ccccc2)cc1 | C1COCCO1 | — | O=C([O-])[O-].[Na+].[Na+] | -2.5123 |
| top-2 | c1ccc([P](c2ccccc2)(c2ccccc2)[Pd]([P](c2ccccc2)(c2ccccc2)c2ccccc2)([P](c2ccccc2)(c2ccccc2)c2ccccc2)[P](c2ccccc2)(c2ccccc2)c2ccccc2)cc1 | C1COCCO1 | — | O | -3.4224 |
| top-3 | — | C1COCCO1 | — | O=C([O-])[O-].[Na+].[Na+] | -3.4709 |

**abemaciclib-literature 경로 1 단계 2** — 친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁

| 순위 | 촉매 | 용매1 | 용매2 | 시약1 | 점수 |
|---|---|---|---|---|---|
| top-1 | — | CN(C)C=O | — | [H-].[Na+] | -2.2199 |
| top-2 | — | C1COCCO1 | — | CC1(C)c2cccc(P(c3ccccc3)c3ccccc3)c2Oc2c(P(c3ccccc3)c3ccccc3)cccc21 | -2.3994 |
| top-3 | — | C1CCOC1 | — | [H-].[Na+] | -3.2948 |

**losartan 경로 1 단계 2** — Suzuki–Miyaura 크로스 커플링

| 순위 | 촉매 | 용매1 | 용매2 | 시약1 | 점수 |
|---|---|---|---|---|---|
| top-1 | c1ccc([P](c2ccccc2)(c2ccccc2)[Pd]([P](c2ccccc2)(c2ccccc2)c2ccccc2)([P](c2ccccc2)(c2ccccc2)c2ccccc2)[P](c2ccccc2)(c2ccccc2)c2ccccc2)cc1 | C1COCCO1 | O | O=C([O-])[O-].[K+].[K+] | -3.1045 |
| top-2 | c1ccc([P](c2ccccc2)(c2ccccc2)[Pd]([P](c2ccccc2)(c2ccccc2)c2ccccc2)([P](c2ccccc2)(c2ccccc2)c2ccccc2)[P](c2ccccc2)(c2ccccc2)c2ccccc2)cc1 | O | — | COCCOC | -3.5284 |
| top-3 | c1ccc([P](c2ccccc2)(c2ccccc2)[Pd]([P](c2ccccc2)(c2ccccc2)c2ccccc2)([P](c2ccccc2)(c2ccccc2)c2ccccc2)[P](c2ccccc2)(c2ccccc2)c2ccccc2)cc1 | O | — | C1COCCO1 | -3.6164 |

점수는 로그 확률이므로 0 에 가까울수록 모델이 확신하는 조건이다.

## 자료 7 — 산출율 모델 두 종의 예측 비교

같은 반응에 대해 동일한 리간드·염기 격자를 적용하여 두 모델로 예측하였다.

| 물질 | 경로 | 단계 | 반응 유형 | 조건 수 | Yield-BERT 최고 | DRFP 최고 | 차이 |
|---|---|---|---|---|---|---|---|
| abemaciclib | 1 | 6 | 친핵성 방향족 치환(SNAr) — Buchw | 12 | 10.3% | 86.8% | -76.5 |
| abemaciclib | 2 | 2 | 친핵성 방향족 치환(SNAr) — Buchw | 12 | 7.1% | 80.5% | -73.4 |
| abemaciclib | 3 | 7 | 친핵성 방향족 치환(SNAr) — Buchw | 12 | 10.3% | 86.8% | -76.5 |
| abemaciclib-literature | 1 | 1 | Suzuki–Miyaura 크로스 커플링 | 1 | 0.0% | 20.4% | -20.4 |
| abemaciclib-literature | 1 | 2 | 친핵성 방향족 치환(SNAr) — Buchw | 12 | 15.2% | 79.0% | -63.8 |
| losartan | 1 | 2 | Suzuki–Miyaura 크로스 커플링 | 1 | 0.0% | 13.9% | -13.9 |
| losartan | 2 | 2 | Suzuki–Miyaura 크로스 커플링 | 1 | 0.0% | 14.2% | -14.2 |
| losartan | 3 | 2 | Suzuki–Miyaura 크로스 커플링 | 1 | 0.0% | 14.2% | -14.2 |

두 모델의 예측 차이는 평균 44.11%p, 최대 76.5%p 였다.

해석 지침: 두 모델 모두 고속실험 데이터로 학습되었고 학습 분포 안에서는 R² 0.84~0.95 의 성능을 보인다. 그럼에도 실제 약물 분자에서 이만큼 엇갈린다는 것은, 두 모델 모두 학습 범위를 크게 벗어난 기질에 대해 외삽하고 있음을 뜻한다. 단일 모델의 수율 예측값을 그대로 신뢰해서는 안 된다는 근거로 삼는다.

## 자료 8 — MOPAC PM7 양자 계산 (추가 분석)

반응물과 생성물 12개에 대해 PM7 반경험적 계산을 수행하였다. RDKit 으로 3차원 구조를 만들고 MMFF 로 사전 최적화한 뒤 PM7 로 구조 최적화와 Mulliken 전하 분석을 수행하였다.

| 파일 | 원자 수 | 생성 엔탈피(kcal/mol) | HOMO(eV) | LUMO(eV) | 간격(eV) |
|---|---|---|---|---|---|
| mol_01.out | 16 | 19.52013 | -8.61 | 0.062 | 8.672 |
| mol_02.out | 10 | -9.36583 | -10.752 | -1.609 | 9.143 |
| mol_03.out | 17 | 105.43764 | -10.134 | -1.462 | 8.672 |
| mol_04.out | 36 | 32.38249 | -8.57 | 0.092 | 8.662 |
| mol_05.out | 21 | -51.06233 | -10.049 | -1.23 | 8.819 |
| mol_06.out | 34 | 34.27641 | -8.894 | -0.488 | 8.406 |
| mol_07.out | 38 | -17.96515 | -9.2 | -0.621 | 8.579 |
| mol_08.out | 42 | -171.85029 | -9.215 | -0.583 | 8.632 |
| mol_09.out | 26 | -4.35223 | -9.413 | -1.515 | 7.898 |
| mol_10.out | 37 | -20.10362 | -8.987 | -0.967 | 8.02 |
| mol_11.out | 35 | -18.7544 | -9.196 | -1.462 | 7.734 |
| mol_12.out | 47 | -191.22825 | -8.674 | -0.5 | 8.174 |

### 반응 자리의 친전자성

아릴 할라이드에서 할로젠이 결합한 탄소의 부분 전하다. 값이 클수록 친핵체의 공격을 받기 쉽다.

| 파일 | 할로젠 | 탄소 부분 전하 | LUMO(eV) | 해당 단계 예측 수율 |
|---|---|---|---|---|
| mol_02.out | Cl | +0.2949 | -1.609 | 20.4% |
| mol_03.out | Br | -0.0159 | -1.462 | 13.9% |
| mol_06.out | Br | +0.1368 | -0.488 | 86.8% |
| mol_07.out | Cl | +0.0399 | -0.621 | 14.2% |
| mol_08.out | Cl | +0.0409 | -0.583 | 13.9% |
| mol_09.out | Cl | +0.2888 | -1.515 | 80.5% |
| mol_11.out | Cl | +0.2891 | -1.462 | 20.4% |

해석 지침: 피리미딘 고리의 C2 자리처럼 고리 질소 두 개 사이에 낀 탄소는 부분 전하가 뚜렷하게 양이고 LUMO 가 낮다. 이는 금속 촉매 없이도 친핵성 방향족 치환이 진행될 수 있음을 시사하며, 반응 유형 분류에서 SNAr 와 Buchwald-Hartwig 아민화를 구분하지 못했던 문제에 대한 전자 구조적 근거가 된다. 반대로 일반 아릴 브로마이드는 부분 전하가 0 근처여서 팔라듐 촉매가 필요하다.

## 자료 9 — 반응 자리의 3차원 접근성 (추가 분석)

MOPAC PM7 로 최적화한 구조를 Discovery Studio Visualizer 로 열어 반응 자리의 입체적 접근성을 분석하였다. 전자적으로 유리해도 주변 치환기가 가로막으면 반응이 진행되지 않으므로, 전하·LUMO 와 함께 보아야 한다.

측정 지표: SASA 는 그 원자가 바깥으로 드러난 표면적이고, 6 Å 내 원자 수는 주변이 얼마나 붐비는지를 나타낸다. 반응 자리는 반응식과 대조하여 **실제로 소비되는 자리**만 인정하였다 (골격에 구경꾼으로 붙은 할로젠은 제외).

| 파일 | 반응 자리 | 역할 | SASA(Å²) | 4Å 내 | 6Å 내 | 해당 단계 예측 수율 |
|---|---|---|---|---|---|---|
| mol_02 | C-Cl | 친전자체 (할로젠 이탈) | 6.991 | 5 | 5 | 20.4% |
| mol_06 | C-Br | 친전자체 (할로젠 이탈) | 7.791 | 3 | 6 | 86.8% |
| mol_03 | C-Br | 친전자체 (할로젠 이탈) | 8.17 | 6 | 8 | 13.9% |
| mol_07 | C-Br | 친전자체 (할로젠 이탈) | 8.193 | 3 | 9 | 14.2% |
| mol_09 | C-Cl | 친전자체 (할로젠 이탈) | 6.925 | 5 | 9 | 80.5% |
| mol_11 | C-Cl | 친전자체 (할로젠 이탈) | 6.994 | 5 | 9 | 20.4% |
| mol_05 | C-B | 붕소 친핵체 (Suzuki 커플링) | 6.663 | 8 | 10 | 14.2% |
| mol_08 | C-B | 붕소 친핵체 (Suzuki 커플링) | 6.356 | 5 | 15 | 13.9% |
| mol_12 | C-B | 붕소 친핵체 (Suzuki 커플링) | 6.682 | 9 | 18 | 20.4% |

해석 지침: 붕소 친핵체(C–B)의 반응 자리는 SASA 가 가장 낮고 6 Å 내 원자 수가 가장 많다. 보론산 피나콜 에스터는 붕소 양옆의 산소와 그에 붙은 메틸기가 반응 자리를 덮기 때문이다. Suzuki 커플링 단계의 예측 수율이 일관되게 낮게 나온 것을, 모델의 한계만이 아니라 **기질의 입체 장애**로도 설명할 수 있다.

보고서에 넣을 그림 (경로는 report/ 기준):

- `mol_06.png` — 트인 반응 자리. 브로민이 분자 바깥으로 돌출되어 어느 방향에서도 접근 가능하다 (6 Å 내 6개).
- `mol_12.png` — 막힌 반응 자리. 붕소가 피나콜 에스터의 산소 두 개 사이에 끼어 있고 메틸기와 아이소프로필기가 위아래를 덮는다 (6 Å 내 18개).

두 그림은 Discovery Studio Visualizer 의 공간 채움 모델로 표시한 것이며, 원자를 반데르발스 반지름대로 그려 입체 장애가 그대로 드러난다.

## 자료 10 — 문헌 실측값과의 대조 (모델 성능 평가의 핵심 근거)


보고서의 "AI 모델의 성능 및 한계점" 절에서 사용한다.
모델 예측을 평가하려면 정답이 필요하다. 아래는 아베마시클립 합성에 대해
문헌에 보고된 실제 조건과 수율이다.

### 출처

- Frederick, M. O.; Kjell, D. P. "A synthesis of abemaciclib utilizing a
  Leuckart-Wallach reaction." *Tetrahedron Letters* **2015**, *56*(7), 949-951.
- Abemaciclib 미니리뷰 (Scheme 1 해설), SCIRP

### 1단계 Suzuki-Miyaura 커플링 — 문헌 실측

| 항목 | 문헌 보고값 |
|---|---|
| 반응물 | 보론산 에스터 + 2,4-다이클로로-5-플루오로피리미딘 |
| 촉매 | PdCl2(PPh3)2 |
| 염기 | Na2CO3 |
| 용매 | DME (1,2-다이메톡시에테인) |
| 온도 | 80도 |
| 시간 | 4시간 |
| **분리 수율** | **66%** |

### 우리 예측과의 대조

| 항목 | 문헌 실측 | 본 프로젝트 예측 | 평가 |
|---|---|---|---|
| 촉매 | PdCl2(PPh3)2 | Parrot: Pd(PPh3)4 | 같은 Pd-포스핀 계열 |
| 염기 | Na2CO3 | Parrot: Na2CO3 | **정확히 일치** |
| 용매 | DME | Parrot: 1,4-다이옥세인 | 같은 에터 계열 |
| 수율 | 66% | DRFP+XGBoost: 20.4% | **45.6%p 과소평가** |
| 수율 | 66% | Yield-BERT: 0.0% | **66%p 과소평가** |

### 해석 지침 (보고서에 쓸 내용)

이 대조는 세 가지를 보여준다.

1. **조건 예측은 실용적인 수준이다.** Parrot 이 제시한 촉매·염기·용매가 문헌
   조건과 같은 계열이며 염기는 정확히 일치하였다. 실험 설계의 출발점으로
   쓸 만하다.

2. **수율 예측은 이 기질에서 신뢰할 수 없다.** 두 모델 모두 실측 66% 를
   크게 과소평가하였다(20.4%, 0.0%). 두 모델이 서로 44%p 엇갈린 것에 더해,
   실측 대비로도 틀렸다는 점이 확인되었다.

3. **원인은 학습 범위다.** 두 모델 모두 고속실험 데이터로 학습되었고 그
   범위 안에서는 R2 0.84~0.95 의 성능을 보인다(자료 4). 그러나 고속실험
   데이터의 기질은 단순한 소분자이고, 아베마시클립의 보론산 에스터는
   벤즈이미다졸과 피나콜 보호기를 포함한 큰 분자다. 3차원 접근성 분석에서
   이 붕소 자리가 가장 막혀 있었다는 결과(자료 9)와도 맞물린다.

**결론: 조건 예측은 참고할 수 있으나, 수율 예측값을 그대로 실험 계획의
근거로 삼아서는 안 된다.** 수율 모델은 학습 도메인과 유사한 단순 기질에서만
신뢰할 수 있으며, 실제 신약 분자처럼 복잡한 기질에는 외삽이 된다.

### 주의

Buchwald-Hartwig 단계와 환원적 아민화 단계의 분리 수율은 본 조사에서
확정적으로 확인하지 못하였다. 확인된 값만 보고서에 인용하고, 확인되지 않은
값을 추정하여 적지 말 것.

## 자료 11 — 실행 환경과 재현 과정 (보고서의 실행 환경 절과 한계점 절에 사용)


보고서의 "실행 환경" 절과 "AI 모델의 성능 및 한계점" 절에서 사용한다.
아래는 실제로 겪은 사실이며, 재현성 평가의 근거 자료다.

### 1. 하드웨어 및 운영체제

- Windows 11 (x64), 다중 코어 CPU(MOPAC 실행 시 28스레드 사용)
- GPU(RTX 4060)는 다른 작업이 점유 중이었으므로, 본 파이프라인은 모두 CPU로 실행하였다.
  `pipeline.py` 는 실행 시 CUDA 를 비활성화하여 GPU 메모리를 점유하지 않는다.

### 2. 모델별 실행 환경

| 모델 | Python | 비고 |
|---|---|---|
| AiZynthFinder 4.4.1 | 3.11 | 공개 데이터(USPTO 정책 + ZINC 재고) 약 775 MB 사용 |
| DRFP + XGBoost | 3.11 | 공개 고속실험 데이터로 직접 학습 |
| rxn_yields (Yield-BERT) | 3.8 | 배포된 체크포인트를 transformers 로 직접 적재 |
| Parrot | 3.8 | 전용 가상환경 분리 |
| MOPAC 23.2.5 | 해당 없음 | PM7 반경험적 계산 |

하나의 환경에 모든 모델을 설치할 수 없어 **환경을 분리**하였다. 이것이 이
프로젝트에서 확인한 실무적 제약 중 하나다.

### 3. 재현 과정에서 실제로 발생한 문제

공개된 연구용 모델을 현재 환경에서 되살리는 과정에서 다음 문제를 겪었다.
모델 성능과 별개로, 재현성을 가로막는 현실적 장벽에 해당한다.

#### 3.1 조건 예측 모델(Parrot)의 환경 노후화

Parrot 은 2022년 시점의 코드이며 원 환경은 Python 3.7 기준이다.
최신 환경(Python 3.11)에서 실행을 시도하자 다음이 순차적으로 발생하였다.

1. `transformers` 최신 버전에서 `AdamW` 가 제거되어 import 실패
2. 이어서 `SequenceSummary` 가 제거되어 import 실패
3. `setuptools` 81 이상에서 `pkg_resources` 가 제거되어 import 실패
4. `pandarallel` 이 최신 `pandas` 와 호환되지 않아 import 실패
5. 최종적으로 `collections.Iterable` 참조에서 실패
   — 이 이름은 **Python 3.10 에서 언어 차원으로 제거**되었다

1~4는 패키지 버전 고정으로 우회할 수 있었으나, 5는 Python 버전 자체의 문제였다.
Python 3.8 전용 환경을 별도로 구성한 뒤에야 정상 실행되었다.

#### 3.2 모델 가중치 배포 방식

Parrot 의 학습된 가중치는 저장소에 포함되어 있지 않고 외부 클라우드에서
별도로 내려받아야 했다(모델 약 101 MB, 라벨 매핑 데이터 약 536 MB).

#### 3.3 수치 라이브러리의 세대 차이

NumPy 1.x 로 빌드된 패키지와 NumPy 2.x 를 요구하는 패키지가 섞이면
`_ARRAY_API not found` 경고 또는 import 실패가 발생한다.
구형 모델을 쓰는 환경에서는 NumPy 를 2 미만으로 고정해야 했다.

#### 3.4 문자 인코딩

한국어 Windows 에서 설정 파일(YAML)을 cp949 로 읽는 탓에, 파일에 한글 주석이
있으면 `UnicodeDecodeError` 로 탐색이 즉시 실패하였다. 설정 파일은 ASCII 로만
작성해야 한다.

### 4. 시사점

AI 기반 합성 예측의 실제 장벽은 모델의 예측 정확도만이 아니다.
공개 모델이 발표 시점의 환경에 묶여 있고 가중치 배포가 분산되어 있어,
**다른 연구자가 같은 결과를 재현하는 데 드는 비용이 크다.**
본 프로젝트에서는 모델별 환경 분리, 버전 고정 목록 작성, 설정 파일 자동 생성
스크립트 도입으로 이 문제에 대응하였다.

## 자료 12 — 실패 및 한계 기록 (한계점 절의 근거)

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

세 범주 모두 실제로 모델을 실행하였다.

- 합성 경로: AiZynthFinder (Synthex 는 미실행)
- 합성 조건: Parrot (ASKCOS context_recommender 는 미실행)
- 산출율: DRFP + XGBoost 와 rxn_yields(Yield-BERT) 두 종을 모두 실행하여 비교

추가로 MOPAC PM7 반경험적 양자 계산을 수행하였다.
미실행 모델(Synthex, ASKCOS)은 한계점 절에 사유와 함께 기록할 것.
Parrot 은 조건 예측에 실제로 사용하였으므로, 사용하지 못했다고 서술하지 말 것.

## 작성 후 할 일

`report/report.md` 작성이 끝나면 다음 명령으로 docx를 만든다.

```
"C:\Users\DS\ai-organic1259\repos\aizynthfinder\.venv311\Scripts\python.exe" .agents\skills\synthesis-route-report\scripts\make_report.py --md report\report.md --out "report\보고서.docx" --figures-root results --max-pages 20
```

그림 경고가 나오면 경로를 고쳐 다시 생성한다. 분량 초과 경고가 나오면 본문을 줄인다.
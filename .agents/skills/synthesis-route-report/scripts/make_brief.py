"""
make_brief.py — 보고서 작성에 필요한 모든 것을 한 파일로 압축한다.

보고서를 쓰는 모델이 여러 파일을 읽으면 그만큼 토큰을 쓴다. 이 스크립트는
예측 결과에서 실제로 필요한 수치, 그림 경로, 목차, 문체 규칙만 뽑아
`report/BRIEF.md` 한 장으로 만든다. 모델은 이 파일 하나만 읽으면 된다.

    python make_brief.py --results results --out report/BRIEF.md

표준 라이브러리만 사용한다.
"""

from __future__ import annotations

import argparse
import json
import re
import os

STYLE = """## 문체 규칙 (반드시 지킬 것)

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
"""

RULES = """## 금지 사항

1. 아래에 없는 수치를 만들어내지 말 것.
2. "예측 미수행"인 단계에 임의의 수율을 쓰지 말 것.
3. `사람 입력 경로`로 표시된 문헌 경로를 AI 예측으로 서술하지 말 것.
4. 조건 출처가 `rule_based_fallback`이면 "문헌 표준 조건 참조값"으로 명시할 것.
5. 모델이 실패한 사실을 숨기지 말 것. 실패는 한계점 절의 핵심 근거다.
"""

OUTLINE = """## 분량 설계 — 모든 내용을 20쪽 안에 담는다

제출 규정은 최대 20쪽이다. 내용을 빼서 맞추는 것이 아니라, **처음부터 20쪽에
다 들어가도록 구성해서** 쓴다. 아래는 그 설계다. 아홉 개 절이 전부 들어가고
합계가 19쪽이 되도록 미리 배분해 두었다.

분량은 세 가지로 결정된다. **본문 1,700자 = 1쪽, 표 1행 = 0.08쪽,
그림 1장 = 0.34쪽.** 표가 가장 비싸다. 표 13행이면 벌써 1쪽이다.

| 절 | 본문 글자 | 표 행 | 그림 | 분량 |
|---|---|---|---|---|
| 1. 서론 | 700 | 0 | 0 | 0.4쪽 |
| 2. 대상 물질 선정 | 1,200 | 10 | 3 | 2.4쪽 |
| 3. 합성 경로 예측 결과 | 1,900 | 20 | 6 | 4.4쪽 |
| 4. 합성 조건 예측 결과 | 1,600 | 20 | 0 | 2.2쪽 |
| 5. 산출율 예측 결과 | 1,400 | 12 | 0 | 1.6쪽 |
| 6. 종합 결론 | 1,300 | 12 | 0 | 1.6쪽 |
| 7. AI 모델의 성능 및 한계점 | 1,600 | 12 | 0 | 1.7쪽 |
| 8. 추가 분석 | 1,000 | 14 | 2 | 2.2쪽 |
| 9. 하네스별 결과물 비교 | 800 | 10 | 0 | 1.1쪽 |
| 10. 사용 모델 정보 | 0 | 10 | 0 | 0.7쪽 |
| 11. 참고 문헌 | 1,500 | 0 | 0 | 0.9쪽 |
| **합계** | **13,000자** | **120행** | **11장** | **19.4쪽** |

**본문을 예산보다 길게 쓰면 규정을 넘긴다.** 그때 분량을 맞추려고 표를
깎으면 근거가 사라져 점수를 잃는다. 처음부터 예산 안에서 쓰는 것이
유일한 방법이다.

배점은 **표와 그림**에서 나온다. 공지의 "합성 정보 제공 다양성 30점" 과
"보고서 가독성 30점" 이 그것이다. 산문을 길게 써서 얻는 점수는 없다.
그러므로 **본문을 짧게 쓰고 그 자리를 표로 채운다.** 본문 1,700자를
덜어내면 표 21행이 들어간다.

## 분량을 지키면서 내용을 다 담는 방법

**표는 보통 12행 이내로 한다.** 다만 아래 "반드시 실어야 할 표" 의 최소
행수는 지킨다. 행을 줄여야 할 때는 그 목록에 없는 표부터 줄인다.
모든 경로의 모든 단계를 늘어놓을 필요는 없다. 주요 경로를 표로 하고
나머지는 문장으로 처리한다.
예: "로사르탄 경로 2와 3은 경로 1과 같은 2단계 구성이며 예측 수율은
14.2%로 거의 같다."

**같은 내용을 표와 본문에 두 번 쓰지 않는다.** 표를 실었으면 본문에서는
그 표가 보여주는 경향과 그 의미만 쓴다. 숫자를 다시 읽어주지 않는다.

**나열하지 말고 묶는다.** 반응 유형 분류 근거를 단계마다 한 줄씩 쓰면
금세 몇 쪽이 된다. 분류 원리를 본문 두세 문장으로 설명하고, 대표 사례
몇 건만 표 하나에 담는다.

**그림은 줄이지 않는다.** 가독성 배점이 걸려 있다. 분량이 모자라면
본문과 표에서 덜어낸다.

다만 **20쪽 상한이 그림 수보다 우선한다.** 본문과 표를 줄여도 자리가
나지 않으면 그림 수가 모자란 채로 둔다. 그림을 채우려고 20쪽을 넘기지
않는다. 순서는 ① 20쪽 상한 ② 공지 필수 항목 ③ 그림 11장 ④ 그 밖의 규칙.

## 표 — 아래 목록이 전부다. 더 만들지 마라

**표는 이 목록의 것만 만든다. 개수 상한은 18개, 행 합계 상한은 120행이다.**
목록에 없는 표를 추가하지 마라. 3~4행짜리 작은 표를 여러 개 만들면
행 합계가 금세 두 배가 된다. 수치가 서너 개뿐이면 표로 만들지 말고
문장 안에 넣는다.

괄호 안 숫자는 최소 행수다. 최소를 채우되 배분표의 절별 행수를 넘기지 않는다.

| 절 | 표 | 최소 행 | 자료 |
|---|---|---|---|
| 2 | 대상 물질 비교(분자식·분자량·입체중심·고리·완결 경로·재고) | 3 | 자료 1 |
| 2 | 고리 구성과 구조 특징 | 3 | 자료 1 |
| 3 | 경로별 단계와 반응 유형·산출율 | 12 | 자료 2 |
| 4 | Parrot 조건 예측(촉매·용매·시약·점수) | 6 | 자료 6 |
| 4 | **ASKCOS 반응 온도 예측** | 5 | 자료 7 |
| 4 | 두 모델의 용매 예측 비교 | 5 | 자료 7 |
| 5 | 산출율 모델 성능(R², 평균절대오차) | 2 | 자료 4 |
| 5 | 단계별 두 모델 예측 비교 | 6 | 자료 8 |
| 6 | **단계별 통합 표**(조건·수율 2종·전하·LUMO·혼잡도) | 8 | 자료 5 |
| 7 | **문헌 실측값과 예측의 대조** | 5 | 자료 11 |
| 7 | 실패 물질과 성공 물질의 구조적 차이 | 3 | 자료 14 |
| 8 | MOPAC 양자 계산(생성 엔탈피·HOMO/LUMO·전하) | 4 | 자료 9 |
| 8 | 3차원 접근성(SASA·주변 원자 수·예측 수율) | 3 | 자료 10 |
| 8 | **물성과 반응 중 상태 판정** | 5 | 자료 12 |
| 9 | **하네스별 결과물 비교** | 5 | 자료 15 |
| 9 | 하네스 공통 수행 항목 | 4 | 자료 15 |
| 10 | 사용 모델과 저장소 주소 | 6 | 사용 모델 정보 |
| 10 | 추가 분석 도구 | 3 | 사용 모델 정보 |

굵게 표시한 네 개는 **산문으로 때우기 쉬우니 특히 주의한다.**
문헌 실측 대조표는 모델 성능을 평가하는 유일한 정량
근거이므로 반드시 표로 싣는다.

조건 스크리닝(리간드·염기 12조합)의 최고·중앙값·최저는 자료 2의 해당 단계
항목에 있다. 그 내용으로 절을 만들었으면 표도 함께 싣는다. 제목만 달고
산문으로 때우지 말 것.

## 그림 11장의 배치 — 경로가 보이게 묶을 것

공지는 "구조 정보를 **이미지로 첨부해서 합성 경로를 정리**할 것" 을 요구한다.
단계 하나씩 띄엄띄엄 싣지 말고, **한 경로의 연속된 단계**를 나란히 실어
그 경로가 어떻게 이어지는지 보이게 한다.

| 절 | 그림 | 장수 |
|---|---|---|
| 2 | 대상 물질 3종의 구조 — `abemaciclib/target.png`, `losartan/target.png`, `paclitaxel/target.png` **세 파일을 그대로 쓴다. `abemaciclib-literature/target.png` 는 같은 분자라 쓰지 않는다** | 3 |
| 3 | **문헌 수렴형 경로의 1·2·3단계 전부** (완결된 경로 하나를 처음부터 끝까지) | 3 |
| 3 | 아베마시클립 AI 예측 경로의 핵심 단계 | 2 |
| 3 | 로사르탄 경로의 Suzuki 단계 | 1 |
| 8 | 3차원 구조 캡처 (트인 자리 / 막힌 자리) | 2 |

문헌 경로 3장을 연속으로 싣는 것이 핵심이다. 3단계짜리라 **완결된 합성
경로 하나가 그림만으로 전달된다.** 나머지는 보조다.

그림 경로는 `results/` 기준 상대 경로로 쓴다. 3차원 캡처 두 장도
`results/mol_06.png`, `results/mol_12.png` 에 있으므로 `mol_06.png` 처럼
쓰면 된다.

### 캡션은 대괄호 안에만 쓴다

변환 스크립트가 그림 아래에 **"그림 N. <대괄호 안의 글>" 형식으로 번호와
캡션을 자동으로 붙인다.** 따라서 원고에는 그림 한 줄만 쓰면 된다.

```markdown
![문헌 경로 2단계 — SNAr 커플링. 피리미딘의 염소가 아미노피리딘과 치환된다.](abemaciclib-literature/route_1/step_02.png)
```

**그림 앞뒤에 따로 캡션 문단을 쓰지 마라.** 그러면 캡션이 두 번 나온다.
번호도 직접 붙이지 마라. 그림을 넣고 빼면 번호가 어긋난다.

캡션은 그림마다 다르게 쓰고, 무엇을 보여주는 그림인지 캡션만 읽어도 알 수
있게 한다. 연속 단계 그림에는 몇 단계인지와 그 단계에서 무엇이 결합하는지
적는다.

### 표에 그림 파일 경로를 적지 마라

표에 `그림 경로` 같은 칸을 만들어 `route_1/step_01.png` 같은 파일 이름을
적지 마라. **그것은 그림이 아니다.** 독자는 파일 이름을 보고 구조를 알 수
없고 배점도 받지 못한다. 그 자리에 **그림을 실제로 넣어라.** 분량이 부족하면 표 5행을 줄여 그림 한 장의 자리를 만든다.

## 절 번호를 건너뛰지 말 것

소절 번호는 1 부터 빠짐없이 이어 붙인다. 8.4 다음에 8.6 이 오는 식으로
번호를 건너뛰지 않는다. 소절을 지웠으면 뒤 번호를 당긴다.

## 내부 이름을 본문에 쓰지 말 것

`mol_01`, `아베마시클립-literature`, `abemaciclib_r1_s6`, `경로1 단계6` 같은
표기는 이 프로젝트의 **파일 이름과 내부 식별자**다. 화학 용어가 아니며
보고서를 읽는 사람에게는 아무 의미가 없다.

본문에서는 그 물질이나 단계를 **화학적으로** 가리켜야 한다.

| 쓰지 말 것 | 이렇게 쓸 것 |
|---|---|
| mol_12의 SASA가 낮다 | 보론산 피나콜 에스터의 반응 자리 SASA가 낮다 |
| 아베마시클립-literature 경로 1 단계 1 | 문헌 경로의 Suzuki 커플링 단계 |
| 경로 2 단계 2에서 | AI 예측 경로 2의 SNAr 단계에서 |

표 안에서 행을 구별하기 위해 식별자가 꼭 필요하면 쓸 수 있으나, 그때도
`mol_12 (보론산 에스터)` 처럼 **무엇인지 함께 적는다.**

표기를 섞지 말 것. `literature` 와 `리터러처` 가 한 원고에 같이 나왔다.
한국어 보고서이므로 **"문헌 경로"** 로 통일한다.

## 수치를 제시할 때는 표를 반드시 그릴 것

소제목만 쓰고 그 아래 표를 빠뜨리면 해석 문장만 남아 근거가 사라진다.

대조·비교를 말하는 곳에는 반드시 표가 있어야 한다. 특히 **문헌 실측값과
예측값의 대조표**는 이 보고서에서 모델 성능을 평가하는 유일한 정량적 근거이므로
생략할 수 없다. 자료의 표를 그대로 옮기되 행 수만 맞추면 된다.

## 용어 표기 — 자료에 쓰인 표기를 그대로 따를 것

한 보고서 안에서 표기가 흔들리면 다른 물질로 읽힌다. **자료에 나온 표기를 그대로 쓰고, 임의로
바꾸지 말 것.**

| 쓸 것 | 쓰지 말 것 |
|---|---|
| 테트라하이드로퓨란 | 테트라하이드로푸란 |
| N,N-다이메틸폼아마이드 | N,N-다이메틸포름아마이드 |
| 다이클로로메테인 | 디클로로메탄, 다이클로로메탄 |
| 1,4-다이옥세인 | 1,4-다이옥산 |
| Suzuki–Miyaura (또는 Suzuki 커플링) | 수즈키, 스즈키 |
| Buchwald–Hartwig | 부흐발트–하트위그 |
| 아민화 | 아미노화 |

인명이 들어간 반응 이름(Suzuki–Miyaura, Buchwald–Hartwig, Leuckart–Wallach)은
**로마자 그대로** 쓴다. 한글로 음차하지 않는다.

## 절 제목 규칙

절 제목에 **"자료 5", "자료 10" 같은 번호를 쓰지 말 것.** 그것은 이 지시서
내부의 번호이고, 보고서를 읽는 사람은 그 번호가 무엇인지 알 수 없다.

- 틀림: `6.1 자료 5 — 단계별 통합 표`
- 맞음: `6.1 단계별 예측 결과 통합`

## 각 절에 담을 내용

1. **서론 — 본문 800자, 표 0, 그림 0** — 역합성 계획의 개념, AI 예측이 필요한 이유, 세 예측 과제
   (경로·조건·산출율)의 관계, 보고서 구성.
2. **대상 물질 선정 — 본문 1,300자, 표 8행, 그림 3장** — 각 물질의 약리학적 의의를 짧게 밝히고, 왜 이
   물질인가를 산출율 모델의 학습 도메인과 연결해 논한다.
   마지막 소절에서 **3단 설계의 의도**를 쓰되, 세 물질의 역할을 나열하는
   것으로 끝내지 말 것. "메인·대조군·실패사례이다" 처럼 라벨만 붙이면
   설명이 아니다. **왜 세 개가 필요했는지**를 써야 한다. 즉
   한 물질만 다루면 모델이 잘한 것인지 그 물질이 쉬웠던 것인지 구별할 수
   없고, 난이도가 다른 세 물질을 같은 파이프라인에 넣어야 성공과 실패를
   가르는 요인(재고 내 출발물질 확보, 입체중심 수)을 짚어낼 수 있다는
   점을 논한다.
3. **합성 경로 예측 결과 — 본문 2,400자, 표 16행, 그림 6장** — 메인 물질의 AI 예측 경로와 문헌 수렴형 경로를
   대조한다. 대조군과 실패 사례는 각각 짧게 다룬다. 반응 유형 분류는 위의
   "나열하지 말고 묶는다"를 따른다.
4. **합성 조건 예측 결과 — 본문 1,800자, 표 20행** — **조건 예측 모델 두 종(Parrot, ASKCOS)을 모두
   실행하였으므로 둘을 대조한다.** 두 모델이 같은 용매를 제시한 경우와
   엇갈린 경우를 표 하나로 보이고, ASKCOS 만 제공하는 **반응 온도** 예측도
   함께 싣는다. 조건 스크리닝 결과도 표로 제시하고 화학적으로 해석한다.
   경로마다 표를 따로 만들지 말 것.
5. **산출율 예측 결과 — 본문 1,500자, 표 10행** — 단계별 예측값, 도메인 적용률, 총수율 추정과 그
   해석상 한계, 병목 단계 식별.
6. **종합 결론 — 본문 1,900자, 표 12행** — 각 절의 요약 반복이 아니라 통합 판단을 제시한다.
   단계별 통합 표는 핵심 행만 추려 싣는다(최대 12행). 네 모델이 같은
   방향을 가리키는 지점과 어긋나는 지점, 권장 경로와 근거, 예상되는
   실험적 병목, 실험 착수 시 우선 확인 사항.
7. **AI 모델의 성능 및 한계점 — 본문 2,200자, 표 10행** — 아래 **세 가지를 모두** 다룬다.
   첫째, **ASKCOS GRAPH 모델의 분자 크기 한계.** 원자 수가 많은 분자에서
   `IndexError: index 65 is out of bounds` 로 서버가 500 오류를 냈고, 34건 중
   17건이 여기 해당하여 FP 모델로 전환해야 했다. 공지가 요구하는 "예측이
   실패한 경우" 의 대표 사례이므로 **생략하지 말 것.**
   둘째, 문헌 실측값과의 대조를 반드시 포함하고,
   예측을 보고된 수율·조건과 나란히 놓아 정량적으로 평가한다. 재현 과정에서
   겪은 장벽(환경 노후화, 라이브러리 세대 차이, 파이썬 환경 의존성)도
   다룬다. 실패 물질과 성공 물질의 구조적 차이를 표로 대비한다(최대 8행).
8. **추가 분석 — 본문 1,100자, 표 12행, 그림 2장. 가장 짧은 절이다** — 산출율 모델 두 종의 예측 비교, MOPAC PM7 양자 계산과
   데이터 기반 예측의 연결, 반응 자리의 3차원 접근성(전자적 요인과 입체적
   요인을 함께), EPI Suite 물성에 근거한 반응 중 물질 상태 분석. 특히
   문헌 Suzuki 단계의 휘발성 반응물 문제와, 물성이 수율 모델과 무상관인
   독립 정보라는 점을 다룬다.
9. **하네스별 결과물 비교 — 본문 900자, 표 9행, 그림 0장** — 자료 15 를 쓴다.
   같은 스킬·같은 자료·같은 모델로 서로 다른 에이전트 하네스에서 보고서를
   생성했을 때 결과가 어떻게 갈렸는지 정리한다. 수치표를 먼저 싣고, 무엇이
   같았고 무엇이 달랐는지를 해석한다. **측정이 하네스마다 1회뿐이라는 한계를
   반드시 함께 적는다.** 어느 하네스가 우수하다는 식으로 단정하지 않는다.
10. **사용 모델 정보 — 본문 0자, 표 9행** — 아래 표 그대로 수록. 설명 문장을
   붙이지 말고 표만 싣는다.
11. **참고 문헌 — 본문 1,500자, 표 0행** — 자료 17 의 목록을 번호를 붙여
   그대로 싣는다. 표로 만들지 말고 번호 목록으로 쓴다. 목록에 없는 문헌을
   지어내지 않는다. 설명 문장을 붙이지 않는다.

**8절을 부풀리지 말 것.** 8절은 추가 점수 항목이고 3절은 공지가 직접
요구한 핵심이다. 8절이 커지면 3절의 그림과 표가 밀려난다. **점수가 큰 절을 먼저 채우고 8절은 마지막에 남는 만큼만 쓴다.**

## 다 쓴 뒤

docx 변환 명령이 예상 쪽수와 내역(본문 몇 자, 표 몇 행, 그림 몇 장)을
출력한다. 20쪽을 넘으면 위 배분표와 비교해 어느 절이 넘쳤는지 찾아 줄이고
다시 변환한다. 글꼴이나 여백을 줄여서 맞추지 않는다.
"""


REFERENCES_SECTION = """## 자료 17 — 참고 문헌 (11절에 그대로 수록)

아래 목록을 번호를 붙여 그대로 싣는다. 여기에 없는 문헌을 추가하지 않는다.

**학술 문헌**

1. Genheden, S.; Thakkar, A.; Chadimova, V.; Reymond, J.-L.; Engkvist, O.;
   Bjerrum, E. AiZynthFinder: a fast, robust and flexible open-source software
   for retrosynthetic planning. *Journal of Cheminformatics* **2020**, *12*, 70.
   DOI: 10.1186/s13321-020-00472-1
2. Saigiridharan, L.; Hassen, A. K.; Lai, H.; Torren-Peraire, P.; Engkvist, O.;
   Genheden, S. AiZynthFinder 4.0: developments based on learnings from 3 years
   of industrial application. *Journal of Cheminformatics* **2024**, *16*.
   DOI: 10.1186/s13321-024-00860-x
3. Wang, X.; Hsieh, C.-Y.; Yin, X.; Wang, J.; Li, Y.; Deng, Y.; Jiang, D.;
   Wu, Z.; Du, H.; Chen, H.; Li, Y.; Liu, H.; Wang, Y.; Luo, P.; Hou, T.;
   Yao, X. Generic Interpretable Reaction Condition Predictions with Open
   Reaction Condition Datasets and Unsupervised Learning of Reaction Center.
   *Research* **2023**, *6*, 0231. DOI: 10.34133/research.0231
4. Gao, H.; Struble, T. J.; Coley, C. W.; Wang, Y.; Green, W. H.; Jensen, K. F.
   Using Machine Learning To Predict Suitable Conditions for Organic Reactions.
   *ACS Central Science* **2018**, *4*(11), 1465-1476.
   DOI: 10.1021/acscentsci.8b00357
5. Probst, D.; Schwaller, P.; Reymond, J.-L. Reaction classification and yield
   prediction using the differential reaction fingerprint DRFP.
   *Digital Discovery* **2022**, *1*(2), 91-97. DOI: 10.1039/d1dd00006c
6. Schwaller, P.; Vaucher, A. C.; Laino, T.; Reymond, J.-L. Prediction of
   chemical reaction yields using deep learning. *Machine Learning: Science and
   Technology* **2021**, *2*(1), 015016. DOI: 10.1088/2632-2153/abc81d
7. Ahneman, D. T.; Estrada, J. G.; Lin, S.; Dreher, S. D.; Doyle, A. G.
   Predicting reaction performance in C-N cross-coupling using machine learning.
   *Science* **2018**, *360*(6385), 186-190. DOI: 10.1126/science.aar5169
8. Perera, D.; Tucker, J. W.; Brahmbhatt, S.; Helal, C. J.; Chong, A.;
   Farrell, W.; Richardson, P.; Sach, N. W. A platform for automated
   nanomole-scale reaction screening and micromole-scale synthesis in flow.
   *Science* **2018**, *359*(6374), 429-434. DOI: 10.1126/science.aap9112
9. Stewart, J. J. P. Optimization of parameters for semiempirical methods VI:
   more modifications to the NDDO approximations and re-optimization of
   parameters. *Journal of Molecular Modeling* **2013**, *19*(1), 1-32.
   DOI: 10.1007/s00894-012-1667-x
10. Sterling, T.; Irwin, J. J. ZINC 15 - Ligand Discovery for Everyone.
    *Journal of Chemical Information and Modeling* **2015**, *55*(11),
    2324-2337. DOI: 10.1021/acs.jcim.5b00559
11. Frederick, M. O.; Kjell, D. P. A synthesis of abemaciclib utilizing a
    Leuckart-Wallach reaction. *Tetrahedron Letters* **2015**, *56*(7), 949-951.
12. 아베마시클립 합성 경로 리뷰. *Molecules* **2024**, *29*, 3029 (Scheme 3).

**소프트웨어 및 데이터베이스**

13. AiZynthFinder. https://github.com/MolecularAI/aizynthfinder
14. Synthex (submission branch).
    https://github.com/schwallergroup/synthex/tree/submission
15. ASKCOS context_recommender v2.
    https://gitlab.com/mlpds_mit/askcosv2/context_recommender
16. Parrot. https://github.com/wangxr0526/Parrot
17. rxn_yields (Yield-BERT). https://github.com/rxn4chemistry/rxn_yields
18. DRFP. https://github.com/reymond-group/drfp
19. MOPAC 23.2.5. http://openmopac.net
20. U.S. EPA. EPI Suite 4.11 (2017 업데이트 포함).
    https://www.epa.gov/tsca-screening-tools
21. RDKit: Open-source cheminformatics. https://www.rdkit.org
22. BIOVIA Discovery Studio Visualizer 2025. Dassault Systemes.
"""

SYNTHEX_SECTION = """## 자료 16 — Synthex 실행 시도 기록 (한계점 절의 근거)

공지가 지정한 합성경로 예측 모델은 AiZynthFinder 와 Synthex 두 가지다.
AiZynthFinder 는 세 물질 모두에 실행하였다. Synthex 는 아래와 같이
설치까지는 성공하였으나 실행에 이르지 못하였다.

| 단계 | 결과 |
|---|---|
| Python 3.11.9 및 uv 0.13.16 준비 | 성공 |
| 저장소 복제(submission 분기) | 성공 |
| 기본 환경 설치 | 성공 |
| 전체 환경 설치(약 2 GB) | 성공 |
| 오프라인 데모 실행 | **실패** |
| 설정 검증 | 환경 변수 미설정으로 중단 |
| 실제 경로 예측 | 미수행 |

막힌 지점은 두 가지이며 성격이 서로 다르다.

**첫째, 배포물 자체의 무결성 문제다.** 공식 문서는 오프라인 데모가
`SynthEx offline demo: PASS` 를 출력한다고 명시한다. 이 단계는 외부
서비스나 자격증명이 전혀 필요 없는 구간이다. 그러나 실제 실행에서는
`ValueError: checkpoint digest mismatch: strategies.json` 이 발생하였다.
배포된 체크포인트 파일의 해시가 코드가 기대하는 값과 맞지 않는다는 뜻이다.
파일을 임의로 수정하거나 체크포인트를 재생성하지 않았다. 그렇게 하면
저자가 배포한 모델과 다른 것을 실행하게 되어 결과를 신뢰할 수 없기 때문이다.

**둘째, 외부 상용 서비스에 대한 종속이다.** `.env.example` 이 요구하는
환경 변수는 `GEMINI_API_KEY`, `SYNTHEX_AIZYNTHFINDER_CONFIG`,
`SYNTHEX_ASSET_MANIFEST` 세 가지다. 즉 실제 경로 예측 워크플로는 외부
상용 LLM 서비스의 계정과 키를 요구한다. 설치가 끝나도 그 계정 없이는
동작하지 않는다.

이 두 가지는 모델의 예측 성능과는 무관한 문제이며, **공개된 연구 코드를
제삼자가 되살릴 때 부딪히는 재현성 장벽**에 해당한다. 본 프로젝트에서
Parrot 의 환경 노후화, ASKCOS GRAPH 모델의 원자 수 한계와 같은 범주의
문제다.

> 작성자에게: Synthex 는 실행 자체를 하지 못하였으므로 성능에 대해서는
> 아무것도 쓸 수 없다. 설치는 되었으나 실행 단계에서 막혔다는 사실과 그
> 두 원인만 쓴다. 이 안내문 자체는 보고서에 옮겨 적지 말 것.
"""

HARNESS_SECTION = """## 자료 15 — 하네스별 결과물 비교 (9절의 근거)

같은 스킬 파일, 같은 자료(`report/BRIEF.md`), 같은 모델(upstage/solar-pro4),
같은 한 줄 프롬프트("skill 읽어서 보고서 작성해줘")로 **에이전트 하네스만
바꾸어** 보고서를 생성한 결과다. 세 번 모두 이전 원고(`report/report.md`)를
지운 상태에서 시작하였다.

| 항목 | opencode | pi | feynman |
|---|---|---|---|
| 쪽수 | 20쪽 | 18쪽 | 19쪽 |
| 본문 글꼴 | 9.5pt(자동 축소) | 10.5pt(축소 없음) | 9.5pt(자동 축소) |
| 본문 글자수 | 15,651자 | 11,712자 | 19,067자 |
| 표 개수 / 행 | 19개 / 124행 | 16개 / 98행 | 12개 / 97행 |
| 그림 | 11장 | 11장 | 9장 |
| 소요 시간 | 약 20분 | 약 20분 | 약 5분 |

세 하네스가 **공통으로 수행한 것**은 다음과 같다.

| 항목 | 결과 |
|---|---|
| 스킬 인식 및 지시 수행 | 세 하네스 모두 성공 |
| 원고 파일 저장과 docx 변환 | 세 하네스 모두 수행 |
| 사실 오류(없는 고리·오타·내부 식별자 유출) | 세 하네스 모두 0건 |
| 필수 표 수록 | 세 하네스 모두 충족 |

이 결과에서 확인된 것은 다음 네 가지다.

- **사실 관계는 하네스와 무관하였다.** 환각·오타·내부 식별자 유출이 세 번
  모두 0건이었다. 수치와 근거를 자료에 모두 적어 두면 생성 주체가 달라져도
  내용 정확도가 유지된다는 뜻이다.
- **갈린 것은 분량 절제였다.** 본문 예산 13,000자를 기준으로 pi 는 적게 썼고
  (11,712자) feynman 은 크게 넘겼다(19,067자). 글꼴을 줄이지 않고 끝낸 것은
  pi 뿐이다.
- **feynman 은 가장 빨랐으나 그림 두 장을 넣지 않았다.** 스킬은 "분량 때문에
  그림을 깎지 말 것"을 명시하고 있으므로, 지시를 지키지 못한 사례에 해당한다.
  그림은 공지의 가독성 배점과 직접 연결되므로 결과물의 손실이 크다.
- **표를 만드는 성향도 달랐다.** opencode 가 가장 많은 표(19개 124행)를
  만들었고 feynman 이 가장 적었다(12개 97행).

이 비교에는 다음 한계가 있다. 위 수치는 하네스마다 **1회 실행** 결과다. 같은
하네스라도 실행할 때마다 결과가 달라진다. 실제로 opencode 를 추론 강도만
바꾸어 반복 실행한 판본들은 19쪽에서 25쪽까지, 그림 8장에서 11장까지
흩어졌다. 따라서 이 비교는 **경향을 보여 주는 관찰이지 하네스의 우열을
확정하는 측정이 아니다.**

> 작성자에게: 어느 하네스가 우수하다고 단정하지 말 것.
> 이 안내문 자체는 보고서에 옮겨 적지 말 것.
"""

MODELS_TABLE = """## 사용 모델 정보 (이 표를 보고서에 그대로 수록할 것)

| 예측 과제 | 사용 모델 | 저장소 |
|---|---|---|
| 합성 경로 | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder |
| 합성 경로(보조) | Synthex | https://github.com/schwallergroup/synthex/tree/submission |
| 합성 조건 | Parrot | https://github.com/wangxr0526/Parrot |
| 합성 조건 | ASKCOS context_recommender v2 | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| 산출율 | rxn_yields (Yield-BERT) | https://github.com/rxn4chemistry/rxn_yields |
| 산출율 | DRFP + XGBoost | https://github.com/reymond-group/drfp |

세 범주 모두 실제로 모델을 실행하였다. 합성 조건과 산출율은 각각 두 종을
모두 실행하여 서로 대조하였다. 합성 경로의 보조 모델인 Synthex 는 설치까지
성공하였으나 실행에 이르지 못하였다. 자세한 경위는 아래 자료 16 에 있으며,
한계점 절에서 다룬다.

- 합성 경로: AiZynthFinder (Synthex 는 미실행)
- 합성 조건: Parrot 과 ASKCOS context_recommender v2 두 종을 모두 실행하여 대조
- 산출율: DRFP + XGBoost 와 rxn_yields(Yield-BERT) 두 종을 모두 실행하여 비교

추가로 MOPAC PM7 반경험적 양자 계산을 수행하였다.
> 작성자에게: 미실행 모델은 Synthex 하나뿐이다. ASKCOS 와 Parrot 은 34개
> 반응 전부에 조건을 제시하였으므로(자료 6, 자료 7) 미실행으로 쓰지 말 것.
> 이 안내문 자체는 보고서에 옮겨 적지 말 것.
"""




# 조건 예측 모델은 용매·시약을 SMILES 로 돌려준다. 그대로 보고서에 실으면
# 잘못 읽힌다. 예를 들어 "CO" 는 SMILES 로 메탄올(CH3OH)인데 화학식으로
# 읽으면 일산화탄소가 된다. 아래 표로 이름을 함께 붙인다.
REAGENT_NAMES = {
    "CO": "메탄올", "CCO": "에탄올", "O": "물", "ClCCl": "다이클로로메테인",
    "ClC(Cl)Cl": "클로로폼", "ClC(Cl)(Cl)Cl": "사염화탄소",
    "C1CCOC1": "테트라하이드로퓨란", "C1COCCO1": "1,4-다이옥세인",
    "CCOCC": "다이에틸 에터", "COCCOC": "1,2-다이메톡시에테인",
    "CN(C)C=O": "N,N-다이메틸폼아마이드", "CN1CCCC1=O": "N-메틸-2-피롤리돈",
    "CS(C)=O": "다이메틸설폭사이드", "CC#N": "아세토나이트릴",
    "CC(=O)O": "아세트산", "CC(=O)OC(C)=O": "아세트산 무수물",
    "c1ccncc1": "피리딘", "Cc1ccccc1": "톨루엔", "Cc1ccccc1C": "o-자일렌",
    "CCOC(C)=O": "에틸 아세테이트", "CC(C)=O": "아세톤", "CC(C)O": "아이소프로판올",
    "N": "암모니아", "Cl": "염화수소", "O=C(O)O": "탄산",
    "[OH-].[Na+]": "수산화 소듐", "[Na+].[OH-]": "수산화 소듐",
    "O=C([O-])[O-].[Na+].[Na+]": "탄산 소듐", "O=C([O-])[O-].[K+].[K+]": "탄산 포타슘",
    "CCN(CC)CC": "트라이에틸아민", "CC(C)(C)[O-].[K+]": "포타슘 tert-뷰톡사이드",
    "[H-].[Na+]": "수소화 소듐", "O=S(=O)(O)O": "황산",
}


def chem_name(smiles):
    """SMILES 에 알려진 이름이 있으면 '이름 (SMILES)' 로, 없으면 SMILES 그대로."""
    if not smiles:
        return "—"
    nm = REAGENT_NAMES.get(smiles)
    return ("%s (`%s`)" % (nm, smiles)) if nm else ("`%s`" % smiles)


_LABELS = None


def _write_figure_target(total):
    """변환기(make_report.py)가 읽을 그림 목표를 남긴다."""
    try:
        os.makedirs("report", exist_ok=True)
        with open(os.path.join("report", "figure_target.txt"), "w",
                  encoding="utf-8") as fh:
            fh.write(str(total))
    except OSError:
        pass

def figure_plan():
    """실제로 쓸 수 있는 그림이 몇 장인지 센다.

    그림 목표를 11장으로 고정해 두면, 다른 물질로 돌릴 때 있지도 않은
    그림을 채우라고 요구하게 된다. 그래서 results/ 에 실제로 있는 그림만
    세어 목표를 정한다. 현재 자료에서는 11장이 나온다.
    """
    import glob
    targets = [d for d in glob.glob(os.path.join("results", "*", "target.png"))
               if "-literature" not in d]
    lit = glob.glob(os.path.join("results", "*-literature", "route_*", "step_*.png"))
    other = [f for f in glob.glob(os.path.join("results", "*", "route_*", "step_*.png"))
             if "-literature" not in f]
    three_d = glob.glob(os.path.join("results", "mol_*.png"))
    n_t, n_l = len(targets), min(3, len(lit))
    n_o, n_3 = min(3, len(other)), min(2, len(three_d))
    return {"targets": n_t, "literature": n_l, "route": n_o, "three_d": n_3,
            "total": n_t + n_l + n_o + n_3}

def say(name):
    """mol_NN 같은 내부 식별자를 보고서에 쓸 수 있는 화학적 표현으로 바꾼다."""
    global _LABELS
    if _LABELS is None:
        path = os.path.join("targets", "molecule_labels.json")
        try:
            with open(path, encoding="utf-8") as fh:
                _LABELS = json.load(fh)
        except Exception:
            _LABELS = {}
    key = str(name).replace(".mop", "").replace(".out", "").replace(".png", "")
    v = _LABELS.get(key)
    if v:
        return "%s (%s)" % (v["label"], key)
    # 이름표가 없는 분자. mol_07 같은 내부 식별자를 그대로 내보내면 보고서에
    # 그대로 실린다. 사람이 읽을 수 있는 순번으로 바꾼다.
    m = re.match(r"^mol_0*(\d+)$", key)
    return ("중간체 %s" % m.group(1)) if m else name


def build(results_dir: str) -> str:
    L: list[str] = []
    L.append("# 보고서 작성 지시서 (BRIEF)")
    L.append("")
    L.append("이 파일 하나만 읽고 `report/report.md`를 작성한다.")
    L.append("아래 수치는 예측 파이프라인이 실제로 산출한 값이다. 그대로 사용한다.")
    L.append("")
    fp = figure_plan()
    outline = OUTLINE
    if fp["total"] != 11:
        outline = (outline
                   .replace("| **11장** |", "| **%d장** |" % fp["total"])
                   .replace("③ 그림 11장", "③ 그림 %d장" % fp["total"])
                   .replace("## 그림 11장의 배치", "## 그림 %d장의 배치" % fp["total"]))
        outline += (
            "\n> 이번 실행에서 실제로 쓸 수 있는 그림은 **%d장**이다"
            " (대상 물질 %d, 문헌 경로 %d, 예측 경로 %d, 3차원 %d).\n"
            "> 위 배치표에 적힌 그림 중 **없는 것은 넣지 않는다.**"
            " 없는 그림을 지어내거나 경로를 추측해 쓰지 마라.\n"
            % (fp["total"], fp["targets"], fp["literature"], fp["route"], fp["three_d"]))
    L.append(outline)
    _write_figure_target(fp["total"])
    L.append(STYLE)
    L.append(RULES)

    docs = []
    for name in sorted(os.listdir(results_dir)):
        p = os.path.join(results_dir, name, "results.json")
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as fh:
                d = json.load(fh)
            d["_dir"] = name
            docs.append(d)

    # --- 물질 개요 ---
    L.append("## 자료 1 — 대상 물질과 경로 탐색 결과")
    L.append("")
    L.append("")
    L.append("> 작성자에게: 아래 표의 완결 경로 칸은 물질마다 값이 다르다.")
    L.append("> 로사르탄은 성공, 아베마시클립과 파클리탁셀은 실패다. 셋을 묶어")
    L.append("> \"모두 실패\" 라고 쓰면 3단 설계의 결론(성공과 실패를 가르는 것은")
    L.append("> 분자량이 아니라 재고 내 출발물질 확보와 입체 복잡도)이 성립하지")
    L.append("> 않는다. 이 안내문 자체는 보고서에 옮겨 적지 말 것.")
    L.append("")
    L.append("| 물질 | 분자식 | 분자량 | 입체중심 | 고리 | 완결 경로 | 경로 후보 수 | 재고 내 출발물질 |")
    L.append("|---|---|---|---|---|---|---|---|")
    for d in docs:
        pr = d["target"]["properties"]
        stat = (d["stages"].get("route", {}).get("data") or {}).get("statistics", {}) or {}
        solved = {True: "성공", False: "실패", None: "해당 없음"}.get(stat.get("is_solved"), "—")
        stock = (f"{stat.get('number_of_precursors_in_stock')}/{stat.get('number_of_precursors')}"
                 if stat.get("number_of_precursors") else "—")
        L.append(f"| {d['_dir']} | {pr.get('formula','—')} | {pr.get('mw','—')} | "
                 f"{pr.get('stereocenters','—')} | {pr.get('rings','—')} | {solved} | "
                 f"{stat.get('number_of_routes','—')} | {stock} |")
    L.append("")
    L.append("역할: `abemaciclib` = 메인(AI 예측 경로), `abemaciclib-literature` = 메인의 "
             "문헌 수렴형 경로(사람 입력, AI 예측 아님), `losartan` = 쉬운 대조군, "
             "`paclitaxel` = 실패 사례.")
    L.append("")

    # --- 경로별 단계 ---
    # --- 대상 물질의 구조 사실 ---
    sn_path = os.path.join("targets", "structure_notes.json")
    if not os.path.isfile(sn_path):
        L.append("### 대상 물질의 구조 정보 — 확인된 자료가 없다")
        L.append("")
        L.append("이번 물질에 대해서는 고리 구성·구조 특징·약리 분류를 확인한")
        L.append("자료가 없다. **따라서 그 세 가지를 보고서에 쓰지 마라.**")
        L.append("고리 이름(피리미딘, 벤즈이미다졸 등), 표적 단백질, 적응증,")
        L.append("약효 분류를 추측해서 적으면 환각이 된다. 분자식·분자량·")
        L.append("입체중심 수처럼 자료에 수치로 있는 것만 쓴다.")
        L.append("")
    if os.path.isfile(sn_path):
        with open(sn_path, encoding="utf-8") as fh:
            sn = json.load(fh)
        L.append("### 대상 물질의 고리 구성 (지어내지 말고 이 내용만 쓸 것)")
        L.append("")
        L.append("| 물질 | 고리 구성 | 그 밖의 구조 특징 | 약리 분류 |")
        L.append("|---|---|---|---|")
        for k, v in sn.items():
            L.append("| %s | %s | %s | %s |" % (
                k, v["rings"], v["features"], v.get("pharmacology", "—")))
        L.append("")
        for k, v in sn.items():
            if v.get("note"):
                L.append("- %s: %s" % (k, v["note"]))
        L.append("")
        L.append("그림 설명을 쓸 때도 위 내용만 사용한다. 표에 없는 고리 이름")
        L.append("(피라졸, 퓨란 등)을 임의로 적지 말 것.")
        L.append("")

    L.append("## 자료 2 — 경로별 단계와 산출율 (탐색된 모든 경로)")
    L.append("")
    for d in docs:
        src = d["stages"].get("route", {}).get("backend", "")
        for r in d.get("routes", []):
            ds = r["domain_summary"]
            ov = r["overall_yield_estimate"]
            L.append(f"### {d['_dir']} — 경로 {r['route_id']} ({r['n_steps']}단계)")
            L.append("")
            L.append(f"- 경로 출처: {src}")
            L.append(f"- 산출율 모델 적용: {ds['in_domain_steps']}/{ds['total_steps']} "
                     f"({ds['coverage']:.0%})")
            if r.get("starting_materials"):
                mats = ", ".join(f"`{m}`" for m in r["starting_materials"][:6])
                L.append(f"- 출발물질: {mats}")
            if ov["value_percent"] is not None:
                n_app = ov.get("n_steps_applied") or ov.get("n_applied")
                extra = f", 적용 단계 {n_app}개" if n_app else ""
                L.append(f"- 적용 단계 기준 총수율 추정: {ov['value_percent']}%"
                         f"{extra} (도메인 밖 단계 제외이므로 실제 총수율의 상한)")
            L.append("")
            L.append("| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 그림 경로 |")
            L.append("|---|---|---|---|---|")
            for s_ in r["steps"]:
                yd = s_["yield"].get("data") or {}
                val = yd.get("predicted_yield")
                vt = f"{val}%" if val is not None else "예측 미수행"
                fig = f"`{d['_dir']}/{s_['figure']}`" if s_.get("figure") else "—"
                rc = s_["reaction_class"]
                L.append(f"| {s_['step_no']} | {rc['name']} | {rc['confidence']} | "
                         f"{vt} | {fig} |")
            L.append("")

            ev_lines = []
            for s_ in r["steps"]:
                rc = s_["reaction_class"]
                if rc.get("evidence"):
                    ev_lines.append(f"- 단계 {s_['step_no']} ({rc['name']}): "
                                    + "; ".join(rc["evidence"][:3]))
            if ev_lines:
                L.append("반응 유형 분류 근거:")
                L.append("")
                L.extend(ev_lines)
                L.append("")

            for s_ in r["steps"]:
                cs = (s_["yield"].get("data") or {}).get("condition_screen")
                if cs:
                    ratio = cs["best_yield"] / max(cs["worst_yield"], 0.1)
                    L.append(f"조건 스크리닝 (단계 {s_['step_no']}): 리간드·염기 "
                             f"{cs['n_conditions']}조합 예측 결과 최고 {cs['best_yield']}%, "
                             f"중앙값 {cs['median_yield']}%, 최저 {cs['worst_yield']}%. "
                             f"조건 선택만으로 수율이 {ratio:.1f}배 차이난다.")
                    L.append("")

    # --- 그림 목록 ---
    L.append("## 자료 3 — 사용 가능한 그림 (경로는 `results/` 기준)")
    L.append("")
    L.append("마크다운에 `![캡션](경로)` 형식으로 넣는다. 캡션 번호는 자동으로 붙으므로 쓰지 않는다.")
    L.append("")
    for d in docs:
        figs = []
        if d["target"].get("figure"):
            figs.append((f"{d['_dir']}/{d['target']['figure']}", "대상 물질 구조"))
        for r in d.get("routes", [])[:1]:
            for s in r["steps"]:
                if s.get("figure"):
                    figs.append((f"{d['_dir']}/{s['figure']}",
                                 f"{s['step_no']}단계 {s['reaction_class']['name']}"))
        if figs:
            L.append(f"**{d['_dir']}**")
            L.append("")
            for path, cap in figs:
                L.append(f"- `{path}` — {cap}")
            L.append("")

    # --- 모델 성능 ---
    mp = os.path.join(results_dir, "_models", "yield_model_report.json")
    if os.path.isfile(mp):
        with open(mp, encoding="utf-8") as fh:
            m = json.load(fh)
        L.append("## 자료 4 — 산출율 모델 성능 (자체 학습, 학습 70% / 검증 30%)")
        L.append("")
        L.append("| 모델 | 전체 반응 수 | 검증 세트 | R² | 평균절대오차 |")
        L.append("|---|---|---|---|---|")
        for key, label in (("bh_training", "Buchwald–Hartwig"),
                           ("suzuki_training", "Suzuki–Miyaura")):
            r = m.get(key) or {}
            if r.get("status") == "ok":
                L.append(f"| {label} | {r['n_total']} | {r['n_test']} | {r['r2']} | {r['mae']}% |")
        L.append("")
        L.append("위 값은 모두 **검증 세트** 성능이다. Buchwald–Hartwig의 0.953은 문헌에 "
                 "보고된 Yield-BERT(0.95)·DRFP(0.95)와 사실상 동일하여, 공개 보고 성능을 "
                 "본 환경에서 재현한 것으로 볼 수 있다.")
        L.append("")

    # --- 단계별 통합 표 (모든 모델 결과를 한 줄에) ---
    mopac_path = os.path.join(results_dir, "_models", "mopac_analysis.json")
    dsv_path0 = os.path.join(results_dir, "_models", "dsv_accessibility.json")
    bert_path0 = os.path.join(results_dir, "_models", "yield_bert_predictions.json")

    def _load(path):
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
        return {}

    mop = _load(mopac_path)
    dsv = _load(dsv_path0)
    bert = _load(bert_path0)

    # 분자 파일 -> 단계 태그 연결은 mopac/index.json 에 들어 있다
    idx_path = os.path.join(os.path.dirname(results_dir), "mopac", "index.json")
    mol_steps: dict[str, list[str]] = {}
    if os.path.isfile(idx_path):
        with open(idx_path, encoding="utf-8") as fh:
            for it in json.load(fh):
                mol_steps[it["file"].replace(".mop", "")] = it.get("steps", [])

    by_tag: dict[str, dict] = {}

    def slot(tag):
        return by_tag.setdefault(tag, {})

    for r in mop.get("records", []):
        base = r["file"].replace(".out", "")
        base_label = say(base)
        site = r.get("reaction_site")
        for tag in mol_steps.get(base, []):
            e = slot(tag)
            e.setdefault("mopac", []).append({
                "file": base,
                "homo": r.get("homo_ev"), "lumo": r.get("lumo_ev"),
                "gap": r.get("gap_ev"),
                "site_charge": site["carbon_charge"] if site else None,
            })
    for r in dsv.get("records", []):
        a = r.get("accessibility")
        if not a:
            continue
        for tag in mol_steps.get(r["file"], []):
            e = slot(tag)
            e.setdefault("dsv", []).append({
                "file": r["file"],
                "label": r["reaction_site"]["label"],
                "sasa": a["sasa_reaction_carbon"],
                "near6": a["heavy_atoms_within_6A"],
            })
    for r in bert.get("predictions", []):
        tag = f"{r['target']}_r{r['route_id']}_s{r['step_no']}"
        slot(tag)["bert"] = r.get("yield_bert_best")

    rows = []
    for d in docs:
        for route in d.get("routes", []):
            for st in route["steps"]:
                tag = f"{d['_dir']}_r{route['route_id']}_s{st['step_no']}"
                extra = by_tag.get(tag, {})
                yd = st["yield"].get("data") or {}
                cp = st.get("conditions_parrot") or []
                top = cp[0] if cp else {}
                cond = ", ".join(x for x in [
                    chem_name(top.get("catalyst")), chem_name(top.get("solvent1")),
                    chem_name(top.get("reagent1"))] if x and x != "—")
                mo = extra.get("mopac") or []
                charges = [m["site_charge"] for m in mo if m.get("site_charge") is not None]
                lumos = [m["lumo"] for m in mo if m.get("lumo") is not None]
                dv = extra.get("dsv") or []
                near = [x["near6"] for x in dv]
                if not (yd.get("predicted_yield") or cond or charges or near):
                    continue
                rows.append({
                    "target": d["_dir"], "route": route["route_id"],
                    "step": st["step_no"],
                    "cls": st["reaction_class"]["name"],
                    "drfp": yd.get("predicted_yield"),
                    "bert": extra.get("bert"),
                    "cond": cond[:48] if cond else None,
                    "charge": max(charges) if charges else None,
                    "lumo": min(lumos) if lumos else None,
                    "near6": max(near) if near else None,
                })

    if rows:
        L.append("## 자료 5 — 단계별 통합 표 (모든 모델 결과를 한 줄에)")
        L.append("")
        L.append("**이 표가 '각 모델의 추론 결과를 취합한 결론' 절의 핵심 근거다.** "
                 "같은 반응 단계에 대해 네 종류의 모델이 각각 무엇을 말하는지 나란히 "
                 "놓은 것이다. 보고서에서는 이 표를 그대로 싣고, 모델들이 "
                 "일치하는 지점과 어긋나는 지점을 짚어 해석할 것.")
        L.append("")
        L.append("| 물질 | 경로 | 단계 | 반응 유형 | 조건 예측(Parrot 1순위) | 수율 DRFP | 수율 BERT | 반응자리 전하 | LUMO(eV) | 6Å 내 원자 |")
        L.append("|---|---|---|---|---|---|---|---|---|---|")
        for r in rows:
            drfp_s = f"{r['drfp']}%" if r["drfp"] is not None else "—"
            bert_s = f"{r['bert']}%" if r["bert"] is not None else "—"
            chg_s = f"{r['charge']:+.4f}" if r["charge"] is not None else "—"
            lumo_s = str(r["lumo"]) if r["lumo"] is not None else "—"
            near_s = str(r["near6"]) if r["near6"] is not None else "—"
            L.append(f"| {r['target']} | {r['route']} | {r['step']} | "
                     f"{r['cls'][:26]} | {r['cond'] or '—'} | {drfp_s} | "
                     f"{bert_s} | {chg_s} | {lumo_s} | {near_s} |")
        L.append("")
        L.append("읽는 법: 전하가 양으로 클수록 그 자리가 친전자성이 크고, LUMO 가 낮을수록 "
                 "친핵체의 공격을 받기 쉽다. 6 Å 내 원자 수가 많을수록 입체적으로 붐빈다. "
                 "조건·수율·전자구조·입체구조가 같은 방향을 가리키는 단계와 서로 "
                 "어긋나는 단계를 구분하여 서술할 것.")
        L.append("")

    # --- Parrot 조건 예측 ---
    parrot_path = os.path.join(results_dir, "_models", "parrot_conditions.json")
    if os.path.isfile(parrot_path):
        with open(parrot_path, encoding="utf-8") as fh:
            pdata = json.load(fh)
        L.append("## 자료 6 — 합성 조건 예측 (Parrot)")
        L.append("")
        L.append(f"Parrot(USPTO-Condition 학습 모델)으로 반응 "
                 f"{pdata.get('n_matched')}건의 조건을 예측하였다. "
                 "아래는 주요 단계의 상위 예측이다. 촉매·용매·시약은 SMILES로 표기되어 "
                 "있으므로 보고서에는 화합물 이름으로 바꾸어 서술한다.")
        L.append("")
        shown = 0
        for item in pdata.get("results", []):
            occ = item["occurrences"][0]
            if occ["yield_model_domain"] == "out_of_domain" and shown >= 6:
                continue
            L.append(f"**{occ['target']} 경로 {occ['route_id']} 단계 {occ['step_no']}** "
                     f"— {occ['reaction_class']}")
            L.append("")
            L.append("| 순위 | 촉매 | 용매1 | 용매2 | 시약1 | 점수 |")
            L.append("|---|---|---|---|---|---|")
            for c in item["conditions"]:
                L.append(f"| {c['rank']} | {chem_name(c.get('catalyst'))} | "
                         f"{chem_name(c.get('solvent1'))} | {chem_name(c.get('solvent2'))} | "
                         f"{chem_name(c.get('reagent1'))} | {c.get('score')} |")
            L.append("")
            shown += 1
            if shown >= 10:
                break
        L.append("점수는 로그 확률이므로 0 에 가까울수록 모델이 확신하는 조건이다.")
        L.append("")

    # --- ASKCOS 조건 예측 ---
    ak_path = os.path.join(results_dir, "_models", "askcos_notes.md")
    if os.path.isfile(ak_path):
        with open(ak_path, encoding="utf-8") as fh:
            ak_text = fh.read()
        body = ["#" + ln if ln.startswith("##") else ln
                for ln in ak_text.splitlines()[1:]]
        L.append("## 자료 7 — 합성 조건 예측 (ASKCOS) 과 Parrot 과의 대조")
        L.append("")
        L.extend(body)
        L.append("")

    # --- 산출율 모델 2종 비교 ---
    bert_path = os.path.join(results_dir, "_models", "yield_bert_predictions.json")
    if os.path.isfile(bert_path):
        with open(bert_path, encoding="utf-8") as fh:
            bdata = json.load(fh)
        L.append("## 자료 8 — 산출율 모델 두 종의 예측 비교")
        L.append("")
        L.append("같은 반응에 대해 동일한 리간드·염기 격자를 적용하여 두 모델로 예측하였다.")
        L.append("")
        L.append("| 물질 | 경로 | 단계 | 반응 유형 | 조건 수 | Yield-BERT 최고 | DRFP 최고 | 차이 |")
        L.append("|---|---|---|---|---|---|---|---|")
        for r in bdata.get("predictions", []):
            L.append(f"| {r['target']} | {r['route_id']} | {r['step_no']} | "
                     f"{r['reaction_class'][:24]} | {r.get('n_conditions', '—')} | "
                     f"{r.get('yield_bert_best', '—')}% | "
                     f"{r.get('drfp_xgboost_best', '—')}% | "
                     f"{r.get('difference', '—')} |")
        L.append("")
        if bdata.get("mean_abs_difference") is not None:
            L.append(f"두 모델의 예측 차이는 평균 {bdata['mean_abs_difference']}%p, "
                     f"최대 {bdata.get('max_abs_difference')}%p 였다.")
        L.append("")
        L.append("해석 지침: 두 모델 모두 고속실험 데이터로 학습되었고 학습 분포 안에서는 "
                 "R² 0.84~0.95 의 성능을 보인다. 그럼에도 실제 약물 분자에서 이만큼 "
                 "엇갈린다는 것은, 두 모델 모두 학습 범위를 크게 벗어난 기질에 대해 "
                 "외삽하고 있음을 뜻한다. 단일 모델의 수율 예측값을 그대로 신뢰해서는 "
                 "안 된다는 근거로 삼는다.")
        L.append("")

    # --- MOPAC 양자 계산 ---
    mopac_path = os.path.join(results_dir, "_models", "mopac_analysis.json")
    if os.path.isfile(mopac_path):
        with open(mopac_path, encoding="utf-8") as fh:
            mdata = json.load(fh)
        recs = mdata.get("records", [])
        L.append("## 자료 9 — MOPAC PM7 양자 계산 (추가 분석)")
        L.append("")
        L.append(f"반응물과 생성물 {len(recs)}개에 대해 PM7 반경험적 계산을 수행하였다. "
                 "RDKit 으로 3차원 구조를 만들고 MMFF 로 사전 최적화한 뒤 PM7 로 "
                 "구조 최적화와 Mulliken 전하 분석을 수행하였다.")
        L.append("")
        L.append("| 물질 | 원자 수 | 생성 엔탈피(kcal/mol) | HOMO(eV) | LUMO(eV) | 간격(eV) |")
        L.append("|---|---|---|---|---|---|")
        for r in recs:
            L.append(f"| {say(r['file'])} | {r.get('n_atoms_parsed', '—')} | "
                     f"{r.get('heat_of_formation_kcal', '—')} | "
                     f"{r.get('homo_ev', '—')} | {r.get('lumo_ev', '—')} | "
                     f"{r.get('gap_ev', '—')} |")
        L.append("")
        sites = [r for r in recs if r.get("reaction_site")]
        if sites:
            L.append("### 반응 자리의 친전자성")
            L.append("")
            L.append("아릴 할라이드에서 할로젠이 결합한 탄소의 부분 전하다. "
                     "값이 클수록 친핵체의 공격을 받기 쉽다.")
            L.append("")
            L.append("| 물질 | 할로젠 | 탄소 부분 전하 | LUMO(eV) | 해당 단계 예측 수율 |")
            L.append("|---|---|---|---|---|")
            for r in sites:
                st = r["reaction_site"]
                L.append(f"| {say(r['file'])} | {st['halogen']} | "
                         f"{st['carbon_charge']:+.4f} | {r.get('lumo_ev', '—')} | "
                         f"{r.get('predicted_yield', '—')}% |")
            L.append("")
            L.append("해석 지침: 피리미딘 고리의 C2 자리처럼 고리 질소 두 개 사이에 낀 "
                     "탄소는 부분 전하가 뚜렷하게 양이고 LUMO 가 낮다. 이는 금속 촉매 "
                     "없이도 친핵성 방향족 치환이 진행될 수 있음을 시사하며, 반응 유형 "
                     "분류에서 SNAr 와 Buchwald-Hartwig 아민화를 구분하지 못했던 문제에 "
                     "대한 전자 구조적 근거가 된다. 반대로 일반 아릴 브로마이드는 부분 "
                     "전하가 0 근처여서 팔라듐 촉매가 필요하다.")
            L.append("")

    # --- 3차원 접근성 (Discovery Studio) ---
    dsv_path = os.path.join(results_dir, "_models", "dsv_accessibility.json")
    if os.path.isfile(dsv_path):
        with open(dsv_path, encoding="utf-8") as fh:
            ddata = json.load(fh)
        sites = [r for r in ddata.get("records", []) if r.get("accessibility")]
        if sites:
            L.append("## 자료 10 — 반응 자리의 3차원 접근성 (추가 분석)")
            L.append("")
            L.append("MOPAC PM7 로 최적화한 구조를 Discovery Studio Visualizer 로 열어 "
                     "반응 자리의 입체적 접근성을 분석하였다. 전자적으로 유리해도 주변 "
                     "치환기가 가로막으면 반응이 진행되지 않으므로, 전하·LUMO 와 함께 "
                     "보아야 한다.")
            L.append("")
            L.append("측정 지표: SASA 는 그 원자가 바깥으로 드러난 표면적이고, "
                     "6 Å 내 원자 수는 주변이 얼마나 붐비는지를 나타낸다. "
                     "반응 자리는 반응식과 대조하여 **실제로 소비되는 자리**만 인정하였다 "
                     "(골격에 구경꾼으로 붙은 할로젠은 제외).")
            L.append("")
            L.append("| 물질 | 반응 자리 | 역할 | SASA(Å²) | 4Å 내 | 6Å 내 | 해당 단계 예측 수율 |")
            L.append("|---|---|---|---|---|---|---|")
            for r in sorted(sites, key=lambda x: x["accessibility"]["heavy_atoms_within_6A"]):
                a = r["accessibility"]
                st = r["reaction_site"]
                L.append(f"| {say(r['file'])} | {st['label']} | {st['role']} | "
                         f"{a['sasa_reaction_carbon']} | {a['heavy_atoms_within_4A']} | "
                         f"{a['heavy_atoms_within_6A']} | "
                         f"{r.get('predicted_yield', '—')}% |")
            L.append("")
            L.append("해석 지침: 붕소 친핵체(C–B)의 반응 자리는 SASA 가 가장 낮고 6 Å 내 "
                     "원자 수가 가장 많다. 보론산 피나콜 에스터는 붕소 양옆의 산소와 그에 "
                     "붙은 메틸기가 반응 자리를 덮기 때문이다. Suzuki 커플링 단계의 예측 "
                     "수율이 일관되게 낮게 나온 것을, 모델의 한계만이 아니라 **기질의 "
                     "입체 장애**로도 설명할 수 있다.")
            L.append("")
            L.append("보고서에 넣을 그림 (경로는 report/ 기준):")
            L.append("")
            L.append("- `mol_06.png` (" + say("mol_06") + ") — 트인 반응 자리. 브로민이 분자 바깥으로 돌출되어 "
                     "어느 방향에서도 접근 가능하다 (6 Å 내 6개).")
            L.append("- `mol_12.png` (" + say("mol_12") + ") — 막힌 반응 자리. 붕소가 피나콜 에스터의 산소 두 개 "
                     "사이에 끼어 있고 메틸기와 아이소프로필기가 위아래를 덮는다 "
                     "(6 Å 내 18개).")
            L.append("")
            L.append("두 그림은 Discovery Studio Visualizer 의 공간 채움 모델로 "
                     "표시한 것이며, 원자를 반데르발스 반지름대로 그려 입체 장애가 "
                     "그대로 드러난다.")
            L.append("")

    # --- 문헌 실측 대조 ---
    lit_path = os.path.join(results_dir, "_models", "literature_reference.md")
    if os.path.isfile(lit_path):
        with open(lit_path, encoding="utf-8") as fh:
            lit_text = fh.read()
        body = ["#" + ln if ln.startswith("##") else ln
                for ln in lit_text.splitlines()[1:]]
        L.append("## 자료 11 — 문헌 실측값과의 대조 (모델 성능 평가의 핵심 근거)")
        L.append("")
        L.extend(body)
        L.append("")

    # --- EPI Suite 물성/상태 ---
    epi_path = os.path.join(results_dir, "_models", "episuite_notes.md")
    if os.path.isfile(epi_path):
        with open(epi_path, encoding="utf-8") as fh:
            epi_text = fh.read()
        body = ["#" + ln if ln.startswith("##") else ln
                for ln in epi_text.splitlines()[1:]]
        L.append("## 자료 12 — EPI Suite 물성 기반 물질 상태 분석 (추가 분석)")
        L.append("")
        L.extend(body)
        L.append("")

    # --- 실행 환경 ---
    env_path = os.path.join(results_dir, "_models", "environment_notes.md")
    if os.path.isfile(env_path):
        with open(env_path, encoding="utf-8") as fh:
            env_text = fh.read()
        # 제목 줄을 자료 번호에 맞춰 바꾸고 하위 제목을 한 단계 낮춘다
        lines = env_text.splitlines()
        body = []
        for ln in lines[1:]:
            body.append("#" + ln if ln.startswith("##") else ln)
        L.append("## 자료 13 — 실행 환경과 재현 과정 (보고서의 실행 환경 절과 한계점 절에 사용)")
        L.append("")
        L.extend(body)
        L.append("")

    # --- 실패 기록 ---
    L.append("## 자료 14 — 실패 및 한계 기록 (한계점 절의 근거)")
    L.append("")
    agg: dict[str, int] = {}
    for d in docs:
        for f in d.get("failures", []):
            k = f"{f.get('backend')} / {f.get('status')}"
            agg[k] = agg.get(k, 0) + 1
    if agg:
        L.append("**읽는 법**: 아래 건수는 파이프라인이 자체 규칙으로 조건을 채운 횟수다.")
        L.append("Parrot 과 ASKCOS 를 나중에 실행하여 **같은 단계들을 모두 덮어썼으므로**,")
        L.append("이 숫자는 \"두 조건 모델이 실패한 건수\"가 아니다. 보고서에서 이 숫자를")
        L.append("조건 예측 모델의 실패로 서술하지 말 것. 두 모델은 34개 반응 전부에")
        L.append("조건을 제시하였다(자료 6, 자료 7).")
        L.append("")
        L.append("| 백엔드 / 상태 | 건수 |")
        L.append("|---|---|")
        for k, v in sorted(agg.items(), key=lambda kv: -kv[1]):
            L.append(f"| {k} | {v} |")
        L.append("")
    L.append("추가로 반드시 다룰 한계:")
    L.append("")
    L.append("- 아베마시클립과 파클리탁셀은 탐색 예산을 늘려도(제한 300초, 반복 500회) "
             "완결 경로를 찾지 못하였다. 경로 후보는 수백~천 개 이상 생성되었으나 "
             "모든 말단이 재고 화합물로 분해되지 않았다.")
    L.append("- 실패 여부는 분자량보다 재고 내 출발물질 확보 여부와 입체 복잡도에 좌우된다.")
    L.append("- AI가 제안한 경로는 보호·탈보호와 알킬화 같은 범용 반응이 많아 산출율 "
             "모델의 학습 도메인에 거의 들어가지 않는다. 반면 문헌 수렴형 경로는 "
             "크로스 커플링 중심이라 적용률이 높다. 이것이 본 프로젝트에서 관찰된 가장 중요한 한계다.")
    L.append("- 산출율 모델은 Buchwald–Hartwig과 Suzuki–Miyaura 고속실험 데이터로만 "
             "학습되었다. 고속실험 데이터에서 문헌 데이터로 넘어가면 성능이 크게 떨어지는 "
             "것이 알려져 있으므로, 예측값은 '고속실험과 유사한 조건에서의 기대치'로 "
             "해석해야 한다.")
    L.append("- SNAr와 Buchwald–Hartwig 아민화는 생성물이 같아 구조만으로 구분할 수 없다. "
             "두 경로를 모두 제시하였다.")
    L.append("- 총수율 추정은 예측 가능한 단계만 곱한 값이므로 실제 총수율의 상한이다.")
    L.append("- **경로끼리 총수율을 직접 비교하지 말 것.** 곱한 단계 수가 다르면")
    L.append("  값의 크기를 비교하는 의미가 없다. 1개 단계만 곱한 86.8% 와 2개")
    L.append("  단계를 곱한 16.1% 를 나란히 놓고 \"문헌 경로가 더 낮다\" 고 쓰면")
    L.append("  틀린 서술이다. 단계가 늘수록 곱이 작아지는 것은 당연하다.")
    L.append("  비교가 필요하면 **같은 반응 유형의 단계별 예측값끼리** 비교하고,")
    L.append("  총수율은 각 경로 안에서 병목을 찾는 데만 쓴다.")
    L.append("")

    # --- 하네스별 결과물 비교 ---
    L.append(HARNESS_SECTION)
    L.append(SYNTHEX_SECTION)
    L.append(REFERENCES_SECTION)

    L.append(MODELS_TABLE)

    L.append("## 작성 후 할 일")
    L.append("")
    L.append("`report/report.md` 작성이 끝나면 docx 로 변환한다. 저장소 루트에서 실행한다.")
    L.append("")
    L.append("```")
    L.append("<파이썬> skill/scripts/make_report.py --md report/report.md \\")
    L.append('    --out "report/보고서.docx" \\')
    L.append("    --figures-root results --figures-root report \\")
    L.append("    --max-pages 20")
    L.append("```")
    L.append("")
    L.append("`<파이썬>` 은 python-docx 가 설치된 파이썬이다. 어느 것인지 모르면")
    L.append("`python skill/scripts/make_report.py --help` 를 먼저 실행해 보고,")
    L.append("`ModuleNotFoundError: No module named 'docx'` 가 나면")
    L.append("`python -m pip install python-docx` 로 설치한다.")
    L.append("")
    L.append("`--figures-root` 를 **두 번** 지정해야 한다. 구조식은 `results/` 에,")
    L.append("3차원 캡처는 `report/` 에 있다.")
    L.append("")
    L.append("실행하면 그림 수·표 수·예상 분량이 출력된다. **20쪽을 넘으면 표 행부터")
    L.append("줄이고 다시 변환한다. 20쪽 이하가 될 때까지 반복한다.** 그림 경고가")
    L.append("나오면 경로를 고쳐 다시 생성한다.")

    return "\n".join(L)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    ap.add_argument("--out", default=os.path.join("report", "BRIEF.md"))
    args = ap.parse_args()

    text = build(os.path.abspath(args.results))
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"생성 완료: {args.out} ({len(text):,}자)")


if __name__ == "__main__":
    main()

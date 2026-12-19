---
name: synthesis-route-report
description: 물질 정보(이름과 SMILES)를 입력받아 AI 모델로 합성 경로·합성 조건·산출율을 예측하고, 구조 이미지가 포함된 한국어 보고서(docx)를 생성한다
tools: [shell, read, write]
---

# 합성 경로 예측 및 보고서 작성

물질 정보가 주어지면 **합성 경로 → 반응 유형 분류 → 합성 조건 → 산출율** 순으로
예측하고, 결과를 종합한 보고서를 만든다.

**지침은 이 파일에 전부 들어 있다.** 같은 폴더의 `skill.md` 는 이 파일을
가리키는 안내문일 뿐이므로 따로 읽지 않아도 된다. 아래를 끝까지 읽고
그대로 따른다. 특히 문체 지침과 금지 사항을 지켜야 한다.

---

## 먼저 무엇을 요청받았는지 가른다

**① 물질을 지정하지 않고 "스킬로 보고서를 써 달라" 고 한 경우 — 대부분 이쪽이다**

예측은 **이미 전부 끝나 결과가 저장소에 들어 있다.** 추가 설치도 설정도
필요 없다. 파이프라인을 다시 돌리지 마라. 아래 "2단계 — 보고서 작성" 으로
바로 가서 `report/BRIEF.md` 를 읽고 원고를 쓴 뒤 docx 로 변환하면 된다.
`python` 과 `python-docx` 만 있으면 된다.

**② 새로운 물질(이름과 SMILES)을 준 경우**

그 물질에는 예측 결과가 없으므로 파이프라인부터 돌려야 한다. 아래 "실행
전제" 와 "1단계" 를 따른다. 여기에는 AiZynthFinder 의 정책·재고 파일
(약 775 MB)과 해당 패키지가 깔린 파이썬이 필요하다.

**준비가 안 되어 있으면 그 사실을 사용자에게 말하라.** 무엇이 없는지
(데이터 파일인지 파이썬 패키지인지) 알리고 멈춘다. **없는 예측 결과를
지어내서 보고서를 쓰지 마라.** 기존 세 물질의 수치를 새 물질의 결과인 것처럼
옮겨 적는 것도 안 된다. 그것은 보고서가 아니라 허위 기록이다.

---

## 실행 전제

저장소 루트에서 실행한다.

**파이썬을 먼저 정해야 한다.** 이 프로젝트는 rdkit, numpy, pandas,
scikit-learn, xgboost, aizynthfinder 가 설치된 파이썬을 요구하며, 시스템 기본
`python` 에는 대개 없다. 모르면 그냥 한 번 실행해 보면 된다.

```
python run_project.py --name aspirin --smiles "CC(=O)Oc1ccccc1C(=O)O"
```

패키지가 없으면 `run_project.py` 가 **시작하자마자** 멈추고, 이 컴퓨터에서
조건을 모두 갖춘 파이썬의 경로를 찾아 출력한다. 그 경로를 아래 예시의 `PY`
자리에 넣는다. 그 전에는 다음 단계로 넘어가지 말 것.

윈도우 PowerShell 에서 따옴표가 포함된 경로를 실행할 때는 맨 앞에 `&` 를 붙인다.

```
& "C:\...\Scripts\python.exe" run_project.py --name <물질명> --smiles "<SMILES>"
```

**처음 한 번은 설정 파일을 만들어야 한다.** AiZynthFinder 는 데이터 파일의
절대 경로를 요구하므로, 컴퓨터마다 설정이 달라진다.

```
%PY% setup_config.py
```

데이터 폴더를 자동으로 찾아 `config.yml` 을 만든다. 찾지 못하면
`--data-dir <폴더>` 로 위치를 알려준다. 데이터가 아예 없으면
`download_public_data <폴더>` 로 먼저 내려받는다.

---

## 사용법

사용자가 물질 정보(이름과 SMILES)를 주면 아래 순서로 처리한다.

### 1단계 — 예측 실행 (명령 한 번)

```bash
%PY% run_project.py --name <물질명> --smiles "<SMILES>"
```

이 명령 하나가 다음을 모두 수행한다.

1. `config.yml` 확인, 없으면 데이터 폴더를 탐색해 자동 생성
2. 산출율 모델 확인, 없으면 공개 고속실험 데이터로 학습
3. 합성 경로 예측 + 반응 유형 분류 + 조건 + 산출율
4. 조건 예측 모델 입력 파일 생성
5. 결과 통합 요약 `results/FINDINGS.md` 생성
6. **보고서 작성 지시서 `report/BRIEF.md` 생성**

여러 물질이면 `--name/--smiles` 대신 `--targets targets/targets.json` 을 쓴다.
실행이 끝나면 어느 단계가 성공하고 실패했는지 요약이 출력된다.
실패한 단계가 있어도 나머지는 계속 진행되며, 그 기록은 보고서의 한계점 자료가 된다.

### 2단계 — 보고서 작성

**읽을 파일은 `report/BRIEF.md` 하나다.**

그 파일에 목차, 절별 목표 분량, 문체 규칙, 모든 수치, 그림 경로, 반응 분류
근거, 조건 예측 결과(두 모델), 산출율 비교, 양자 계산, 3차원 접근성, 물질
상태 분석, 문헌 실측값과의 대조, 실패 기록이 모두 들어 있다.

`results/FINDINGS.md` 나 각 물질의 `summary.md` 를 **대신 읽지 마라.** 그
파일들에는 조건 예측·양자 계산·3차원 접근성·물성 분석·문헌 대조 결과가
들어 있지 않다. BRIEF.md 와 내용이 어긋나 보이더라도 BRIEF.md 를 따른다.

**읽기 전 확인.** BRIEF.md 가 다음 조건을 만족하지 않으면 멈추고 사용자에게
알려라. 다른 파일로 대체해서 진행하지 마라.

- 파일 길이가 30,000자 이상이다
- 맨 앞에 "분량 설계" 절이 있고 절별 배분표가 표로 들어 있다
- `## 자료` 로 시작하는 절이 10개 이상 있다

조건을 만족하지 않으면 지시서가 옛날 것이거나 다른 물질로 생성된 것이다.
사용자에게 다음 명령을 실행하라고 안내하라.

```
%PY% skill/scripts/make_brief.py --results results --out report/BRIEF.md
```

#### 합성 예측에 사용한 모델

공지가 지정한 모델이다. 예측은 모두 실행이 끝나 결과가 저장소에 들어 있다.

| 예측 과제 | 모델 | 저장소 | 실행 |
|---|---|---|---|
| 합성 경로 | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder | 완료 |
| 합성 경로 | Synthex | https://github.com/schwallergroup/synthex/tree/submission | 설치만 (자료 16) |
| 합성 조건 | ASKCOS context_recommender v2 | https://gitlab.com/mlpds_mit/askcosv2/context_recommender | 완료 |
| 합성 조건 | Parrot | https://github.com/wangxr0526/Parrot | 완료 |
| 산출율 | rxn_yields (Yield-BERT) | https://github.com/rxn4chemistry/rxn_yields | 완료 |
| 산출율 | DRFP + XGBoost | https://github.com/reymond-group/drfp | 완료 |

추가 분석 도구: MOPAC 23.2.5 (PM7), EPI Suite 4.11, Discovery Studio
Visualizer 2025, RDKit.

#### 규칙이 서로 부딪힐 때의 우선순위

아래 순서를 지킨다. 위의 것이 항상 이긴다.

1. **공지가 요구한 필수 항목** — 물질 선정 이유, 합성 경로·조건·산출율
   결과, 각 모델 결과를 취합한 결론, AI 모델의 성능 및 한계점.
   열한 절을 모두 쓴다. **분량을 이유로 필수 항목을 빼지 않는다.**
2. **그림 11장** — 배점 항목이다. 분량을 이유로 그림을 빼지 않는다.
3. **최대 25쪽** — 각 절이 예산 안에서 쓰이면 저절로 지켜진다. 그래도
   넘으면 변환기가 본문 글꼴을 9pt 까지 자동으로 줄여 맞춘다. 이 과제에는
   글꼴 크기 제한이 없다. **분량 때문에 내용이나 그림을 빼지 마라.**
4. 그 밖의 문체·표기 규칙.

**"빼지 마라"는 "늘려라"가 아니다.** 필수 항목을 모두 담되, 각 절의 본문
예산을 넘기지 않는다. 같은 내용을 길게 늘여 쓰거나, 자료에 없는 말을
덧붙여 분량을 채우는 것은 과장이며 점수가 되지 않는다. **짧게 쓰고 그
자리를 표와 그림으로 채우는 것이 이 보고서의 원칙이다.**

#### 지켜야 할 제약

BRIEF.md 맨 앞의 **분량 설계** 절이 이 보고서의 규칙이다. 요약하면,

- **제출 상한은 25쪽이다.** 내용을 빼서 맞추는 것이 아니라, 열한 절이 모두
  들어가면서 합계가 25쪽을 넘지 않도록 처음부터 구성해서 쓴다.
- 분량은 **본문 1,700자 = 1쪽, 표 1행 = 0.08쪽, 그림 1장 = 0.34쪽** 으로
  정해진다. **표가 가장 비싸다.** 표 13행이면 벌써 1쪽이다.
- 한 표는 최대 12행. 모든 경로의 모든 단계를 표로 나열하지 말고, 주요
  경로만 표로 하고 나머지는 문장으로 처리한다.
- 그림은 줄이지 않는다. 가독성 배점이 걸려 있다. 단계별 반응식 그림을
  반드시 포함한다.
- 절 제목과 본문에 `mol_01`, `abemaciclib_r1_s6`, "자료 5" 같은 **내부
  식별자를 쓰지 마라.** 그 물질이나 단계를 화학적으로 가리켜라.
- 수치는 BRIEF.md 에 있는 것만 쓴다. 없는 값을 지어내지 않는다.
- 모델이 실패한 사실을 숨기지 않는다. 실패는 한계점 절의 근거다.

자세한 규칙과 예시는 BRIEF.md 의 해당 절에 있다. 그쪽이 우선한다.

#### report.md 가 이미 있어도 처음부터 새로 쓴다

`report/report.md` 에 이전 실행이 남긴 원고가 있을 수 있다. **그것을 고쳐
쓰지 말고 처음부터 새로 작성한다.** 이전 원고는 다른 설정에서 만들어진
것이라 분량 배분이 지금 기준과 다를 수 있고, 오탈자만 고쳐 넘기면 이
스킬이 요구하는 구조를 갖추지 못한다.

기존 원고를 참고 자료로 삼지도 마라. 근거는 `report/BRIEF.md` 하나다.
작성은 빈 문서에서 시작해 1절부터 9절까지 순서대로 쓴다.

`report/보고서.docx` 가 이미 있어도 마찬가지다. 그 파일이 있다고 해서
작업이 끝난 것이 아니다. 원고를 새로 쓰고 다시 변환한다.

이전 판본은 `report/versions/` 에 자동으로 보관되므로 덮어써도 잃지 않는다.

#### 먼저 알아 둘 것 — 분량 때문에 그림이나 표를 깎지 마라

분량이 25쪽을 넘으면 **변환기가 본문 글꼴을 10.5pt 에서 한 단계씩
(10.0 → 9.5 → 9.0) 줄여 자동으로 맞춘다.** 따라서 분량이 넘친다는 이유로
그림을 빼거나 표를 깎을 필요가 없다. 그렇게 하면 배점만 잃는다.

본문을 줄이는 것이 먼저이고, 그것으로 안 되면 글꼴 축소에 맡긴다.
**그림 11장과 필수 표는 어떤 경우에도 유지한다.**

#### 원고 작성 — 절 단위로 쓰고 바로 확인한다

**한 번에 다 쓰고 나중에 줄이려 하지 마라.** 지난 두 번 모두 그 방식으로
실패했다. 다 쓴 뒤에는 어디를 줄여야 할지 알기 어렵고, 줄이다 보면 점수가
걸린 표와 그림부터 깎이게 된다.

아래 순서를 지킨다.

1. `report/report.md` 에 **1절부터 차례로** 쓴다. 각 절을 쓸 때
   BRIEF.md 배분표의 그 절 예산(본문 글자 수, 표 행 수, 그림 장수)을
   먼저 확인하고, 그 안에서 쓴다.
2. **표를 먼저 배치하고 본문을 나중에 쓴다.** 표에 들어갈 수치를 정하고
   나면, 본문에는 그 표가 보여주지 못하는 해석만 남으므로 저절로 짧아진다.
   반대로 본문부터 쓰면 수치를 문장으로 풀어쓰게 되어 두 배로 길어진다.
3. 서너 절을 쓸 때마다 아래 점검을 돌려 절별 대조표를 본다.

```bash
%PY% skill/scripts/make_report.py --md report/report.md --out report/tmp.docx ^
     --check-only --max-pages 25
```

   절별로 본문 글자·표 행·그림이 예산 대비 얼마나 넘치거나 모자라는지
   표로 보여 준다. **초과한 절은 그 자리에서 줄이고 다음 절로 넘어간다.**
   뒤로 미루면 마지막에 감당할 수 없게 된다.
4. 9절까지 다 쓰면 점검을 한 번 더 돌린다.
   **"OK, 변환해도 좋다" 가 나오면 다음 단계로 간다.** 나오지 않으면
   대조표에서 초과한 절을 줄이고 다시 점검한다.

   **줄이기는 최대 두 번까지만 시도한다.** 두 번 줄여 봐도 상한을 못
   맞추면 더 붙들지 말고 그대로 변환으로 넘어간다. 변환기가 본문 글꼴을
   10.5pt 에서 한 단계씩(10.0 → 9.5 → 9.0) 줄여 25쪽에 맞춘다.
   **분량 때문에 보고서가 만들어지지 않는 일은 없어야 한다.**

   글꼴 축소는 최후 수단이다. 읽기 불편해지므로 먼저 본문을 줄여 보되,
   거기에 매달려 작업을 끝내지 못하는 것이 더 나쁘다. 그림과 표는
   끝까지 지킨다.

#### 줄일 때와 채울 때의 우선순위

- 본문이 넘치면: 표와 중복된 문장, 수치를 하나씩 읽어 주는 문장, 앞 절에서
  한 말을 다시 꺼내는 문단을 지운다.
- 표가 넘치면: "반드시 실어야 할 표" 목록에 **없는** 표부터 줄인다.
- **그림은 어떤 경우에도 깎지 마라.** 분량이 넘치는 문제는 변환기의 글꼴
  축소가 해결하므로, 그림을 줄여서 쪽수를 맞출 이유가 전혀 없다. 그림
  11장은 끝까지 유지한다. 모자라면 채운다.
  3절 그림을 깎으면 공지가 직접 요구한 "이미지로 합성 경로를 정리" 에
  어긋난다.
- 8절(추가 분석)이 가장 짧은 절이다. 분량이 모자라면 여기부터 줄인다.

### 4단계 — docx 변환

```bash
%PY% skill/scripts/make_report.py --md report/report.md ^
     --out "report/보고서.docx" --figures-root results --figures-root report ^
     --max-pages 25
```

`--figures-root` 는 두 번 지정한다. 그림은 모두 `results/` 에 있으나,
`report/` 도 함께 주면 위치가 바뀌어도 찾는다.

실행하면 그림 수, 표 수, **예상 분량**이 출력된다.

**예상 분량이 25쪽을 넘으면 그대로 두지 마라.** 출력에 본문 글자 수, 표 행
수, 그림 장수가 함께 나오므로, BRIEF.md 의 배분표와 비교해 어느 절이
넘쳤는지 찾는다. 표 행을 먼저 줄이고(한 행이 약 0.08쪽), 그래도 모자라면
본문을 줄인다. 그림은 줄이지 않는다. 고친 뒤 다시 변환하고, **25쪽 이하가
될 때까지 반복한다.** 글꼴이나 여백을 줄여서 맞추지 마라.

**"그림이 부족합니다" 경고가 나오면 그림을 더 넣고 다시 변환한다.** 목표는
11장(대상 물질 구조 3장 + 단계별 반응식 6장 + 3차원 캡처 2장)이다. 분량이
빠듯하면 표 행을 줄여 자리를 만든다. **표 5행을 줄이면 그림 한 장이 들어간다**
(표 1행 0.08쪽, 그림 1장 0.34쪽).

**그림 11장은 줄이지 않는다.** 표와 본문을 줄여도 자리가 안 나면 그대로 두고
변환으로 넘어간다. 변환기가 본문 글꼴을 9pt 까지 줄여 25쪽에 맞춘다.

"찾지 못한 그림" 경고가 남아 있으면 경로를 고쳐 다시 실행한다.

변환 결과에 경고가 하나도 없고 예상 분량이 25쪽 이하여야 끝난다.
3단계 점검을 먼저 통과했다면 여기서 초과가 날 일은 거의 없다.

작업을 마치면 사용자에게 최종 쪽수, 그림 수, 표 수를 보고한다.

---

## 선택 단계 (별도 환경이 필요)

아래는 `run_project.py` 에 포함되지 않는다. 각각 다른 파이썬 환경을 요구하기
때문이다. 사용자가 요청하거나 환경이 갖춰져 있을 때만 수행한다.

### 조건 예측 모델 본 실행 (Parrot)

Parrot 은 Python 3.7 시기의 코드라 최신 환경에서 동작하지 않는다.
`tools/requirements_parrot37.txt` 로 Python 3.8 전용 환경을 만든 뒤 실행한다.

```bash
<python38> tools/parrot_run_cpu.py --input parrot_input.txt ^
    --output results/_models/parrot_conditions.csv
<python38> skill/scripts/merge_parrot.py --csv results/_models/parrot_conditions.csv ^
    --map parrot_input.txt.map.json --results results
```

### 산출율 두 번째 모델 (Yield-BERT)

```bash
<python38> skill/scripts/yield_bert.py --checkpoint-root <rxn_yields trained_models> ^
    --results results --out results/_models/yield_bert_predictions.json
```

### 양자 계산 (MOPAC)

```bash
%PY% skill/scripts/make_mopac.py --results results --outdir mopac
cd mopac && for %f in (*.mop) do mopac %f
%PY% skill/scripts/parse_mopac.py --mopac mopac ^
    --out results/_models/mopac_analysis.json
```

### 3차원 접근성 (Discovery Studio Visualizer)

MOPAC 으로 최적화된 좌표를 써서 반응 자리의 용매접근표면적과 주변 혼잡도를
계산하고, 사람이 눈으로 확인할 3차원 구조 파일을 만든다.

```bash
%PY% skill/scripts/make_dsv.py --mopac-dir mopac --results results --outdir dsv
```

`dsv/*.pdb` 를 Discovery Studio Visualizer 에서 열고 CPK(공간채움) 모형으로
바꾸어 반응 자리가 가려진 정도를 캡처한다. 결과 수치는
`results/_models/dsv_accessibility.json` 에 저장된다.

### 물성 및 물질 상태 (EPI Suite)

반응 온도에서 물질이 고체로 남는지, 기화로 손실될 위험이 있는지 판정한다.

```bash
%PY% skill/scripts/make_episuite_input.py --results results
```

생성된 `episuite/episuite_input.txt` 를 EPI Suite 에서 실행한다.
**Batch Mode → Batch File Input Using SMILE Strings → StringFormat →
입력 파일 선택 → Summary Output → Start Batch.**
결과 파일(`EPIBAT01.OUT`)을 `episuite/` 로 옮긴 뒤:

```bash
%PY% skill/scripts/parse_episuite.py --out-file episuite/EPIBAT01.OUT
%PY% skill/scripts/analyze_state.py
```

EPI Suite 는 입력 SMILES 를 자기 표기로 바꿔 출력하므로(`Cl`→`CL`, 결합기호
제거, 고리번호 재배정) 문자열로 대조하면 안 된다. 파서가 입력 순서로 연결하고
분자식 원자 수로 검증한다. 검증에 실패하면 결과를 저장하지 않고 중단한다.

선택 단계를 수행한 뒤에는 **지시서를 다시 만들어야** 그 결과가 반영된다.

```bash
%PY% skill/scripts/make_brief.py --results results --out report/BRIEF.md
```

## 반드시 지킬 것

1. 파이프라인을 실행하지 않고 보고서를 쓰지 않는다. 수치는 `FINDINGS.md`에서 가져온다.
2. 없는 수치를 만들어내지 않는다. 산출율이 "예측 미수행"인 단계에 임의의 값을 쓰지 않는다.
3. 조건 예측 출처가 `rule_based_fallback`이면 "문헌 표준 조건 참조값"으로 명시한다.
4. 사람이 입력한 경로(`사람 입력 경로`로 기록됨)를 AI 예측으로 서술하지 않는다.
5. 모델이 실패한 사실을 숨기지 않는다. 실패 기록은 한계점 절의 근거다.

---

## 산출물

| 파일 | 내용 |
|---|---|
| `results/<물질명>/target.png` | 대상 물질 구조 |
| `results/<물질명>/route_N/step_XX.png` | 단계별 반응식 그림 |
| `results/<물질명>/summary.md` | 물질별 상세 자료 |
| `results/FINDINGS.md` | 전체 통합 요약 |
| `results/_models/parrot_conditions.json` | 합성 조건 예측 결과 |
| `results/_models/mopac_analysis.json` | 양자 계산 결과 (부분전하, HOMO/LUMO) |
| `results/_models/dsv_accessibility.json` | 반응 자리 3차원 접근성 |
| `results/_models/episuite_properties.json` | 녹는점·끓는점·증기압 추정값 |
| `results/_models/episuite_state_analysis.json` | 반응 중 물질 상태 판정 |
| `results/_models/literature_reference.md` | 문헌 실측 조건·수율과의 대조 |
| `report/BRIEF.md` | **보고서 작성용 단일 자료 파일** |
| `report/보고서.docx` | 최종 보고서 |

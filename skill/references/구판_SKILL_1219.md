---
name: synthesis-route-report
description: 물질 정보(이름과 SMILES)를 입력받아 AI 모델로 합성 경로·합성 조건·산출율을 예측하고, 그 결과를 종합하여 구조 이미지가 포함된 한국어 보고서(docx)를 작성한다. 사용자가 특정 화합물의 합성법, 합성 경로, 반응 조건, 예상 수율을 묻거나 합성 보고서를 요청할 때 사용한다.
---

# AI 합성 경로 예측 및 보고서 작성 스킬

물질 정보가 주어지면 **합성 경로 → 반응 유형 분류 → 합성 조건 → 산출율** 순으로
예측하고, 결과를 종합한 보고서를 생성한다.

---

## 0. 먼저 알아야 할 설계 원칙

이 스킬의 결과를 올바르게 해석하려면 다음 두 가지를 알아야 한다.

**(1) 산출율 모델에는 적용 범위가 있다.**
수율 예측 모델은 Buchwald–Hartwig 아민화와 Suzuki–Miyaura 커플링의
고속실험(HTE) 데이터로만 학습되었다. 이 스킬은 각 단계를 먼저 분류하여
**학습 도메인 밖이면 수율 예측을 수행하지 않고 "예측 미수행"으로 기록한다.**
그럴듯한 숫자를 만들어내지 않기 위한 설계다.

**(2) 수율 예측 입력에는 조건이 포함된다.**
학습 데이터의 반응 SMILES는 `아릴할라이드 . 아민 . Pd촉매 . 리간드 . 염기 . 첨가제 >> 생성물`
형식이다. 따라서 역합성이 내놓은 `반응물>>생성물`을 그대로 넣으면 학습 분포를
벗어난다. 이 스킬은 조건 성분을 붙여 학습 형식과 동일한 입력을 만든 뒤 예측하며,
그 과정에서 **리간드·염기 조합별 수율을 함께 비교**한다.

---

## 1. 입력

- 물질 이름 + SMILES (권장)
- 이름만 주어지면 알고 있는 SMILES를 쓰되 **보고서에 출처를 명시**한다. 확신이 없으면 사용자에게 묻는다.
- 여러 물질은 `targets/targets.json` 형식으로 묶는다.

---

## 2. 실행 절차

아래 명령은 저장소 루트에서 실행한다. `PY`는 필요한 패키지가 설치된 파이썬
실행 파일이다 (아래 5절 참고).

### Step 0 — 설정 파일 생성 (최초 1회)

```
%PY% setup_config.py
```

AiZynthFinder 데이터 폴더를 자동 탐색하여 이 컴퓨터에 맞는 `config.yml` 을
만든다. 설정 파일에는 절대 경로가 들어가므로 저장소에 포함하지 않는다.

### Step 1 — 환경 확인

```
%PY% skill\scripts\adapters.py
```

출력 JSON에서 `aizynthfinder`가 `true`인지 확인한다. 아니면 5절의 준비 절차를
사용자에게 안내한다. **설치 없이 결과를 지어내지 않는다.**

### Step 2 — 산출율 모델 준비 (최초 1회)

```
%PY% skill\scripts\yield_drfp.py --validate
```

Buchwald–Hartwig과 Suzuki–Miyaura 수율 모델을 각각 학습하고(학습 70% / 검증 30%),
검증 성능을 `results/_models/yield_model_report.json`에 저장한다.
**이 수치는 보고서의 모델 성능 절에 그대로 인용한다.**

### Step 3 — 합성 경로 예측

```
%PY% skill\scripts\pipeline.py --name <물질명> --smiles "<SMILES>" ^
     --config config.yml --outdir results ^
     --n-routes 3 --time-limit 300 --iteration-limit 500
```

여러 물질이면 `--targets targets\targets.json`을 쓴다.
CPU 전용으로 동작하며 GPU를 점유하지 않는다.

생성물:
- `results/<물질명>/target.png` — 대상 물질 구조
- `results/<물질명>/route_N/step_XX.png` — 단계별 반응식 그림
- `results/<물질명>/route_N/intermediates.png` — 중간체 모음
- `results/<물질명>/summary.md` — 물질별 상세 자료
- `results/<물질명>/results.json` — 원자료

### Step 4 — (선택) 비교용 경로 분석

문헌 경로 등 사람이 입력한 경로를 같은 파이프라인으로 분석하여 AI 예측과 비교할 수 있다.

```
%PY% skill\scripts\pipeline.py --name <물질명>-literature --smiles "<SMILES>" ^
     --route-file targets\route_<물질명>_literature.json --outdir results
```

결과의 경로 출처가 `사람 입력 경로`로 기록되므로 **보고서에서 AI 예측과 반드시 구분하여 서술한다.**

### Step 5 — 통합 요약 생성

```
%PY% skill\scripts\collect_findings.py --results results
```

`results/FINDINGS.md`가 만들어진다. **보고서 작성의 1차 자료다.**

> 분류기나 수율 모델만 고쳤고 경로는 그대로일 때는 경로 재탐색 없이
> `%PY% skill\scripts\refresh_yields.py --results results` 로 분석만 다시 돌린다.

### Step 6 — 보고서 원고 작성

먼저 작성용 자료 파일을 만든다.

```
%PY% skill\scripts\make_brief.py --results results --out report\BRIEF.md
```

`report/BRIEF.md` 를 처음부터 끝까지 읽고 `report/report.md` 에 마크다운으로
작성한다. 그 파일 하나에 목차, 절별 목표 분량, 문체 규칙, 모든 수치, 그림 경로,
조건·산출율·양자계산·3차원·물성 결과, 문헌 대조, 한계점 근거가 모두 들어 있다.
**다른 파일을 더 읽을 필요가 없다.**

선택 단계(Parrot, Yield-BERT, MOPAC, DSV, EPI Suite)를 추가로 수행했다면
`make_brief.py` 를 **다시 실행해야** 그 결과가 자료에 반영된다.

그림은 `results/` 기준 상대 경로로 넣는다.

```markdown
![아베마시클립의 화학 구조](abemaciclib/target.png)
![3단계: SNAr/Buchwald-Hartwig 커플링](abemaciclib-literature/route_1/step_03.png)
```

### Step 7 — 보고서 변환

```
%PY% skill\scripts\make_report.py --md report\report.md ^
     --out "report\보고서.docx" --figures-root results --max-pages 20
```

그림 삽입·표 서식·캡션 번호·분량 점검은 이 스크립트가 처리한다.
"찾지 못한 그림" 경고가 나오면 경로를 고쳐 다시 실행한다.
분량이 넘치면 **본문을 줄인다**(글꼴이나 여백을 줄이지 않는다).

---

## 3. 보고서 필수 포함 항목

1. **대상 물질 선정 이유** — 약리학적 의의와 함께, 경로에 포함된 반응 유형이
   산출율 모델의 학습 도메인과 어떤 관계인지 반드시 논한다.
2. **합성 경로 결과** — 단계별 서술 + 각 단계 반응식 그림.
3. **합성 조건 결과** — 촉매·리간드·염기·용매·온도와 **예측 출처**. 조건 스크리닝
   결과가 있으면 리간드·염기 조합별 수율 비교를 표로 제시한다.
4. **산출율 결과** — 단계별 예측값, 도메인 밖이라 예측하지 않은 단계, 총수율 추정.
5. **종합 결론** — 세 예측을 취합한 합성 실험 결론. 권장 경로, 병목 단계, 주의점.
6. **AI 모델의 성능 및 한계점** — `FINDINGS.md`의 실패 기록을 근거로 구체적으로.
7. **추가 분석** — 수행한 것만 쓴다. 각각 예측 결과와 **연결지어** 해석한다.
   - MOPAC PM7 양자 계산: 반응 자리의 부분 전하·LUMO 가 반응 유형 분류를
     뒷받침하는지.
   - 3차원 접근성: 반응 자리가 가려진 정도와 예측 산출율의 대응.
   - EPI Suite 물성: 반응 온도에서 물질이 고체인지, 기화 위험이 있는지.
     물성은 산출율 모델이 보지 못하는 **독립 정보**임을 분명히 한다
     (산출율 모델은 반응 SMILES 만 입력받는다).
   - 문헌 실측값과의 대조: 조건·수율 예측을 보고된 값과 정량 비교.
8. **사용 모델 정보** — 6절의 두 표를 모두 수록한다.

---

## 4. 문체 지침

> **보고서 문장이 어색하면 완성된 글을 직접 고치지 말고 이 절을 수정한 뒤 다시 생성한다.**

- 한국어 **'-이다/-하였다' 체**. '-습니다' 체를 쓰지 않는다.
- 학부 전공 보고서 수준의 건조한 설명문. 감탄이나 광고 문구를 쓰지 않는다.
- 한 문장은 60자 안팎. 쉼표로 길게 잇지 않는다.
- "~라고 할 수 있다", "~인 것으로 보인다" 같은 완충 표현을 남발하지 않는다.
  근거가 있으면 단정하고, 없으면 없다고 쓴다.
- "본 보고서에서는 ~에 대해 알아보았다" 같은 상투적 맺음말을 쓰지 않는다.
- "혁신적", "놀라운" 등 가치 평가 형용사를 쓰지 않는다.
- 불릿만 늘어놓지 않는다. 각 절은 서술형 문단을 포함한다.
- 예측값에는 **반드시 출처 모델명을 함께 적는다**. (예: "DRFP+XGBoost 예측 기준 80.5%")
- 예측값과 문헌값을 같은 문장에 쓸 때 어느 쪽이 예측인지 분명히 구분한다.
- 화합물명·반응명은 한국어로 쓰되 처음 등장할 때 영문을 괄호로 병기한다.
- 그림은 본문에서 "그림 N에 나타난 바와 같이" 형태로 인용한다.

---

## 5. 금지 사항

1. **파이프라인을 실행하지 않고 보고서를 쓰지 않는다.** 수치는 `FINDINGS.md`에서 가져온다.
2. **없는 수치를 만들어내지 않는다.** 산출율이 "예측 미수행"인 단계에 임의의 값을 쓰지 않는다.
3. **규칙 기반 대체값을 AI 예측으로 서술하지 않는다.** 조건 예측 출처가
   `rule_based_fallback`이면 "문헌 표준 조건에 기반한 참조값"으로 명시한다.
4. **모델이 실패한 사실을 숨기지 않는다.** 실패는 한계점 절의 핵심 근거다.
5. **사람이 입력한 경로를 AI 예측으로 서술하지 않는다.**
6. 문헌 수율을 인용할 때는 출처를 밝힌다. 출처가 없으면 쓰지 않는다.

---

## 6. 사용 모델 정보

보고서에 이 표를 수록한다.

| 예측 과제 | 사용 모델 | 저장소 | 비고 |
|---|---|---|---|
| 합성 경로 | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder | 신경망 유도 몬테카를로 트리 탐색. USPTO 템플릿 정책 + ZINC 재고 |
| 합성 경로(보조) | Synthex | https://github.com/schwallergroup/synthex/tree/submission | 비교용 역합성 모델 |
| 합성 조건 | Parrot | https://github.com/wangxr0526/Parrot | 촉매·용매·시약·온도 예측 (USPTO-Condition 학습) |
| 합성 조건(보조) | ASKCOS context_recommender | https://gitlab.com/mlpds_mit/askcosv2/context_recommender | 비교용 조건 추천 |
| 산출율 | rxn_yields (Yield-BERT) | https://github.com/rxn4chemistry/rxn_yields | 반응 SMILES 기반 수율 회귀 |
| 산출율 | DRFP + XGBoost | https://github.com/reymond-group/drfp | 차분 반응 지문 기반 수율 회귀 (이 스킬의 기본 산출율 모델) |

예측 결과를 물리·화학적으로 검증하기 위해 아래 도구를 함께 사용하였다.
보고서의 추가 분석 절에서 이 표도 수록한다.

| 분석 | 도구 | 버전 / 모듈 | 출처 |
|---|---|---|---|
| 양자 계산 (부분전하, HOMO/LUMO) | MOPAC | v23.2.5, PM7 | https://github.com/openmopac/mopac |
| 3차원 접근성 | Discovery Studio Visualizer + RDKit | DSV 2025, rdFreeSASA | https://www.3ds.com/products/biovia/discovery-studio |
| 물성 추정 (녹는점·끓는점·증기압) | EPI Suite | v4.11 + 2017 업데이트, MPBPWIN v1.43 | https://www.epa.gov/tsca-screening-tools/epi-suitetm-estimation-program-interface |

---

## 7. 실행 환경 준비

### 이미 구성된 환경에서 (수업 자료 사용)

필요한 것은 세 가지다.

1. **파이썬 환경** — `aizynthfinder`, `rdkit`, `drfp`, `xgboost`, `scikit-learn`,
   `pandas`, `openpyxl`, `python-docx`, `pillow`가 설치된 환경.
2. **AiZynthFinder 공개 데이터** — USPTO 확장/필터 정책 모델과 ZINC 재고 파일.
3. **`config.yml`** — `setup_config.py` 가 자동 생성한다. 직접 쓸 수도 있다.

```yaml
expansion:
  uspto:
    - <경로>/uspto_model.onnx
    - <경로>/uspto_unique_templates.csv.gz
filter:
  uspto: <경로>/uspto_filter_model.onnx
stock:
  zinc: <경로>/zinc_stock.hdf5
```

> **주의:** 이 파일에 한글 주석을 넣지 않는다. 한국어 윈도우에서 cp949로 읽히며
> UTF-8 한글에서 `UnicodeDecodeError`가 발생한다.

산출율 모델은 `COURSE_ROOT` 환경변수가 가리키는 위치에서
`repos/drfp_install/data/Dreher_and_Doyle_input_data.xlsx`(Buchwald–Hartwig)와
`repos/drfp_install/data/Suzuki-Miyaura/random_splits/`(Suzuki)를 찾는다.

### 새 환경에서 처음 구성할 때

```
conda create -n synthroute python=3.11 -y
conda activate synthroute
pip install aizynthfinder[all] rdkit drfp xgboost scikit-learn pandas openpyxl python-docx pillow
download_public_data <데이터 폴더>
```

내려받은 폴더의 경로로 `config.yml`을 작성한다.

---

## 8. 문제 해결

| 증상 | 원인 | 조치 |
|---|---|---|
| 경로 탐색이 `failed`, 사유에 config.yml | 설정 파일 경로 오류 | `--config`로 절대 경로 전달 |
| `UnicodeDecodeError: cp949` | config.yml에 한글 | 설정 파일을 ASCII로만 작성 |
| 탐색은 되는데 `is_solved=false` | 재고로 분해되지 않음 | 정상 동작. 한계점 절에 실패 사례로 기록 |
| 산출율이 전부 "예측 미수행" | 경로에 학습 도메인 반응 없음 | 정상 동작. 물질 선정 이유 절에서 논의 |
| `AttributeError: _ARRAY_API not found` | NumPy 1.x/2.x ABI 경고 | 치명적이지 않다. 뒤에 결과가 나왔으면 정상 |
| 배치 파일이 줄마다 오류 | 줄바꿈이 LF | CRLF로 저장 |
| 그림이 docx에 안 들어감 | 경로 불일치 | `--figures-root results` 확인 |
| 모델 없이 배선만 점검 | — | `python skill\scripts\selftest.py` (결과를 보고서에 쓰지 말 것) |

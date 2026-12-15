---
name: synthesis-route-report
description: 물질 정보(이름과 SMILES)를 입력받아 AI 모델로 합성 경로·합성 조건·산출율을 예측하고, 구조 이미지가 포함된 한국어 보고서(docx)를 생성한다
tools: [shell, read, write]
---

# 합성 경로 예측 및 보고서 작성

물질 정보가 주어지면 **합성 경로 → 반응 유형 분류 → 합성 조건 → 산출율** 순으로
예측하고, 결과를 종합한 보고서를 만든다.

자세한 지침은 같은 폴더의 `skill.md`에 있다. **보고서를 쓰기 전에 반드시 `skill.md`를
끝까지 읽어라.** 특히 문체 지침과 금지 사항을 지켜야 한다.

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

`report/BRIEF.md` 를 처음부터 끝까지 읽는다. 그 파일 하나에
목차, 절별 목표 분량, 문체 규칙, 모든 수치, 그림 경로, 반응 분류 근거,
조건 예측 결과, 양자 계산 결과, 3차원 접근성, 물질 상태 분석,
문헌 실측값과의 대조, 한계점 근거가 모두 들어 있다.
**다른 파일을 더 읽을 필요가 없다.**

그 내용을 바탕으로 `report/report.md` 에 한국어 보고서를 쓴다.
그림은 `results/` 기준 상대 경로로 넣는다.

```markdown
![아베마시클립의 화학 구조](abemaciclib/target.png)
```

### 3단계 — docx 변환

```bash
%PY% skill/scripts/make_report.py --md report/report.md ^
     --out "report/보고서.docx" --figures-root results --max-pages 20
```

그림 삽입·캡션 번호·표 서식·분량 점검은 이 스크립트가 처리한다.
"찾지 못한 그림" 경고가 나오면 경로를 고쳐 다시 실행한다.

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

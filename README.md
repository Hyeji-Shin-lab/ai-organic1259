# AI 합성 경로 예측 및 보고서 생성 스킬

유기합성 기말 프로젝트 제출물.
물질 정보(이름과 SMILES)를 입력하면 AI 모델로 **합성 경로 · 합성 조건 · 산출율**을
예측하고, 세 결과를 취합한 보고서를 생성한다.

---

## 이 저장소를 받은 분께 — 재현 방법

이 저장소는 **두 가지 수준으로 재현**할 수 있다. 하는 일이 다르므로 구분한다.

### A. 보고서 재현 — 내려받고 바로 된다

예측 결과가 모두 저장소에 포함되어 있으므로(`results/`, `mopac/`, `dsv/`,
`episuite/`), 모델을 설치하지 않아도 보고서를 다시 만들 수 있다.
공지의 "skill을 읽고 solar pro4가 report를 작성" 에 해당한다.

```
git clone https://github.com/Hyeji-Shin-lab/ai-organic1259.git
cd ai-organic1259
opencode
```

내려받으면 `AGENTS.md`, `.agents/`, `report/`, `results/` 가 폴더 최상위에
바로 보인다. 하위 폴더로 더 들어가지 않는다.

opencode 창에서:

```
synthesis-route-report 스킬로 보고서를 작성해줘.
```

스킬이 `report/BRIEF.md` 를 읽고 `report/report.md` 를 쓴 뒤 docx 로 변환한다.
변환에는 python-docx 만 있으면 된다. 없으면 다음을 먼저 실행한다.

```
python -m pip install python-docx
```

**`AGENTS.md` 가 보이는 그 폴더에서 opencode 를 실행해야 한다.** 그 위치여야
`.agents/skills/synthesis-route-report` 가 스킬로 인식되고, `AGENTS.md` 가
자동으로 읽힌다. 다른 폴더에서 실행하면 스킬이 보이지 않는다.

`AGENTS.md` 덕분에 호출은 짧아도 된다. "스킬로 보고서 써줘", "skill 읽고
보고서 작성해줘", "보고서 만들어줘" 중 무엇이든 같은 스킬이 쓰인다.

### B. 새 물질 예측 — 모델 설치가 필요하다

처음 보는 물질로 경로·조건·산출율을 새로 예측하려면 예측 모델들이 있어야
한다. 모델 가중치와 데이터는 용량이 커서 이 저장소에 포함하지 않았다.
`env/SETUP.md` 를 보고 환경을 구성한 뒤:

```
python run_project.py --name <물질명> --smiles "<SMILES>"
```

파이썬에 패키지가 없으면 `run_project.py` 가 시작하자마자 멈추고, 이 컴퓨터
에서 조건을 갖춘 파이썬 경로를 찾아 알려준다.

필요한 외부 구성은 다음과 같다.

| 구성 | 용도 | 비고 |
|---|---|---|
| AiZynthFinder + 공개 데이터(약 775MB) | 합성 경로 | `download_public_data` 로 내려받음 |
| Python 3.8 별도 환경 | Parrot 조건 예측 | Parrot 은 구세대 라이브러리를 요구 |
| Docker | ASKCOS 조건 예측 | 컨테이너로 서비스를 띄워 HTTP 질의 |
| MOPAC v23 | 양자 계산 | 선택 |
| EPI Suite 4.11 | 물성 추정 | 선택, 윈도우 전용 |
| Discovery Studio Visualizer | 3차원 구조 확인 | 선택 |

### 재현성 검증 기록

처음 보는 물질(아스피린)로 A 가 아닌 B 경로 전체를 실행해 동작을 확인하였다.
그 결과가 `results_test/` 에 남아 있다. 6단계가 모두 성공하였다.

---

## 빠른 시작

> **먼저 읽을 것 — 파이썬 선택**
>
> 이 프로젝트는 rdkit, numpy, pandas, scikit-learn, xgboost, aizynthfinder 가
> 설치된 파이썬을 요구한다. 시스템 기본 `python` 으로 실행하면 패키지가 없어
> 실패한다. 어느 파이썬을 써야 할지 모르면 그냥 실행해 보면 된다.
> `run_project.py` 가 시작하자마자 환경을 점검하고, 이 컴퓨터에서 **조건을
> 모두 갖춘 파이썬의 경로를 찾아 알려준 뒤** 멈춘다.
>
> ```powershell
> python run_project.py --name aspirin --smiles "CC(=O)Oc1ccccc1C(=O)O"
> ```
>
> 아래 예시의 `python` 을 그렇게 알아낸 경로로 바꿔 쓴다.
> PowerShell 에서 따옴표가 포함된 경로를 실행할 때는 맨 앞에 `&` 를 붙인다.

```bash
# 1) 환경 확인
python skill/scripts/adapters.py

# 2) 산출율 모델 준비 (최초 1회, 학습/검증 분리)
python skill/scripts/yield_drfp.py --validate

# 3) 합성 경로 예측
python skill/scripts/pipeline.py --name abemaciclib \
    --smiles "CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1" \
    --config config.yml --outdir results \
    --n-routes 3 --time-limit 300 --iteration-limit 500

# 4) 통합 요약 생성
python skill/scripts/collect_findings.py --results results

# 5) 합성 조건 예측 (Parrot — 별도 Python 3.8 환경)
python skill/scripts/make_parrot_input.py --results results
python tools/parrot_run_cpu.py --config configs/config_inference_use_uspto.yaml
python skill/scripts/merge_parrot.py --results results

# 6) 추가 분석 — 양자 계산 (MOPAC PM7)
python skill/scripts/make_mopac.py --results results --outdir mopac
#   생성된 mopac/*.mop 를 MOPAC 으로 실행한 뒤
python skill/scripts/parse_mopac.py --mopac-dir mopac

# 7) 추가 분석 — 3차원 접근성 (Discovery Studio Visualizer)
python skill/scripts/make_dsv.py --mopac-dir mopac --results results --outdir dsv
#   dsv/*.pdb 를 DSV 에서 열어 CPK(공간채움) 모형으로 확인

# 8) 추가 분석 — 물성·물질 상태 (EPI Suite)
#   episuite/episuite_input.txt 를 EPI Suite 배치 모드로 실행한 뒤
python skill/scripts/parse_episuite.py --out-file episuite/EPIBAT01.OUT
python skill/scripts/analyze_state.py

# 9) 보고서 작성용 자료 생성 -> report/BRIEF.md
python skill/scripts/make_brief.py --results results --out report/BRIEF.md

# 10) 보고서 변환 (본문 마크다운 작성 후)
python skill/scripts/make_report.py --md report/report.md \
    --out "report/보고서.docx" --figures-root results --max-pages 20
```

환경 구성은 `env/SETUP.md`, 스킬 사용법은 `skill/SKILL.md`를 참고한다.
모델 없이 배선만 점검하려면 `python skill/scripts/selftest.py`를 실행한다.

---

## 저장소 구조

```
final-project/
├── skill/
│   ├── SKILL.md                  # 스킬 본체 — 모델이 읽고 보고서를 작성하는 지시문
│   ├── references/
│   │   ├── model_notes.md        # 모델별 성능·한계 + 본 프로젝트 실측 결과
│   │   └── report_outline.md     # 보고서 목차와 분량 배분
│   └── scripts/
│       ├── chem.py               # 구조 처리·이미지 렌더링·반응 유형 분류
│       ├── adapters.py           # 예측 모델 래퍼 (실패해도 기록 후 계속 진행)
│       ├── pipeline.py           # 오케스트레이터 (CPU 전용)
│       ├── yield_drfp.py         # DRFP+XGBoost 산출율 모델 학습·예측
│       ├── yield_bert.py         # Yield-BERT 산출율 예측 (동일 조건 격자)
│       ├── validate_yield_models.py  # 산출율 모델 검증
│       ├── refresh_yields.py     # 경로 재탐색 없이 분석만 갱신
│       ├── make_parrot_input.py  # Parrot 입력 반응 SMILES 추출
│       ├── merge_parrot.py       # Parrot 조건 예측을 단계에 병합 (정규 SMILES 대조)
│       ├── make_mopac.py         # MOPAC PM7 입력(.mop) 생성
│       ├── parse_mopac.py        # 생성열·HOMO/LUMO·부분전하 파싱
│       ├── make_dsv.py           # PM7 최적화 좌표로 .pdb/.sdf 생성 + SASA 계산
│       ├── parse_episuite.py     # EPI Suite 배치 출력 파싱 (원자 수 대조 검증)
│       ├── analyze_state.py      # 물성 + 예측 용매로 반응 중 물질 상태 판정
│       ├── collect_findings.py   # 결과 통합 요약 생성
│       ├── make_brief.py         # 보고서 작성용 단일 자료 파일 생성
│       ├── make_report.py        # 마크다운 + 그림 -> docx
│       └── selftest.py           # 모델 없이 배선 검증
├── env/                          # 환경 구성 안내
├── targets/                      # 대상 물질 및 비교용 문헌 경로
├── tools/                        # Parrot 설치·CPU 실행 보조 스크립트
├── results/                      # 예측 결과 (자동 생성)
│   ├── FINDINGS.md               # 전체 통합 요약
│   └── _models/                  # 모델별 원자료 + 문헌 대조 + 환경 기록
├── mopac/                        # MOPAC PM7 입력·출력 (12종)
├── dsv/                          # Discovery Studio 용 3차원 구조 (.pdb/.sdf)
├── episuite/                     # EPI Suite 입력 SMILES 및 배치 출력
└── report/                       # 보고서 자료(BRIEF.md)와 최종 보고서
```

---

## 설계상의 핵심 결정

### 1. 반응 유형을 먼저 분류한 뒤 산출율을 예측한다

산출율 모델은 **Buchwald–Hartwig 아민화**와 **Suzuki–Miyaura 커플링**의
고속실험 데이터로만 학습되었다. 이 저장소는 `chem.py`의 분류기로 각 단계가
학습 도메인에 속하는지 먼저 판정하고, **도메인 밖이면 예측을 수행하지 않는다.**

분류기는 작용기의 존재 여부가 아니라 **이탈기가 생성물에서 실제로 소비되었는지**를
대조하여 판정한다. 분자 골격에 붙어 있을 뿐 반응에 참여하지 않는 치환기(예:
아베마시클립의 방향족 플루오린)를 이탈기로 오인하면 탈보호나 알킬화 반응이
C–N 커플링으로 잘못 분류되기 때문이다.

### 2. 수율 예측 입력을 학습 형식과 일치시킨다

학습 데이터의 반응 SMILES에는 촉매·리간드·염기·첨가제가 모두 포함되어 있다.
역합성이 내놓은 `반응물>>생성물`을 그대로 넣으면 학습 분포를 벗어나므로,
조건 성분을 붙여 학습 형식을 재현한 뒤 예측한다.

부수 효과로 **리간드·염기 조합별 수율 비교**가 가능해진다.

### 3. 실패를 숨기지 않고 기록한다

모델 설치 실패, 탐색 실패, 도메인 밖 판정은 모두 `status`와 `error` 필드에 남아
`FINDINGS.md`의 실패 기록으로 모인다. 규칙 기반 대체값은
`backend: rule_based_fallback`으로 표시되어 AI 예측과 구분된다.

### 4. 보고서 서식을 코드가 담당한다

보고서를 작성하는 모델은 마크다운 본문만 쓴다. 그림 삽입, 캡션 번호, 표 서식,
페이지 수 점검은 `make_report.py`가 처리한다.

### 5. CPU 전용으로 동작한다

같은 PC에서 다른 GPU 작업이 돌고 있어도 충돌하지 않도록 실행 시 CUDA를
비활성화한다. 해제하려면 `--allow-gpu`를 준다.

---

## 사용 모델

| 예측 과제 | 모델 | 저장소 |
|---|---|---|
| 합성 경로 | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder |
| 합성 경로(보조) | Synthex | https://github.com/schwallergroup/synthex/tree/submission |
| 합성 조건 | Parrot | https://github.com/wangxr0526/Parrot |
| 합성 조건(보조) | ASKCOS context_recommender | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| 산출율 | rxn_yields (Yield-BERT) | https://github.com/rxn4chemistry/rxn_yields |
| 산출율 | DRFP + XGBoost | https://github.com/reymond-group/drfp |

### 추가 분석 도구

공지의 추가 점수 항목에 대응하여 아래 도구를 함께 사용하였다.

| 분석 | 도구 | 버전 / 모듈 | 출처 |
|---|---|---|---|
| 양자 계산 (부분전하, HOMO/LUMO) | MOPAC | v23.2.5, PM7 | https://github.com/openmopac/mopac |
| 3차원 구조·반응자리 접근성 | Discovery Studio Visualizer + RDKit | DSV 2025, rdFreeSASA | https://www.3ds.com/products/biovia/discovery-studio |
| 물성 추정 (녹는점·끓는점·증기압) | EPI Suite | v4.11 + 2017 업데이트, MPBPWIN v1.43 | https://www.epa.gov/tsca-screening-tools/epi-suitetm-estimation-program-interface |

---

## 대상 물질과 결과

| 물질 | 역할 | 완결 경로 | 경로 후보 | 재고 내 출발물질 |
|---|---|---|---|---|
| 로사르탄 | 쉬운 대조군 | **성공** | 854 | 3/3 |
| 아베마시클립 | 메인 | 실패 | 644 | 5/6 |
| 파클리탁셀 | 실패 사례 | 실패 | 1,344 | 4/5 |

아베마시클립은 Suzuki 커플링과 Buchwald–Hartwig 아민화를 모두 포함하는
문헌 경로가 알려져 있어, 산출율 모델의 두 학습 도메인을 동시에 평가할 수 있다.
AI 예측 경로와 문헌 경로를 같은 파이프라인으로 분석하여 비교한다.

### 산출율 모델 성능 (자체 학습, 학습 70% / 검증 30%)

| 모델 | 전체 반응 수 | 검증 세트 | R² | 평균절대오차 |
|---|---|---|---|---|
| Buchwald–Hartwig | 3,955 | 1,187 | 0.953 | 3.91% |
| Suzuki–Miyaura | 5,760 | 1,728 | 0.843 | 7.63% |

---

## 추가 분석 결과

예측 모델 세 종(경로·조건·산출율) 외에, 예측 결과를 물리·화학적으로 검증하기
위해 아래 세 가지 분석을 수행하였다. 자료는 `results/_models/` 에 있다.

### MOPAC PM7 양자 계산 — 12종, 전부 정상 종료

반응 자리의 부분 전하와 LUMO 에너지를 계산하여, 데이터 기반 예측이 전자적으로
타당한지 확인하였다. 피리미딘 C2 탄소는 부분 전하 +0.289, LUMO 약 −1.5 eV 로
친전자성이 뚜렷한 반면, 아릴 브로마이드 탄소는 −0.016 에 그쳤다. 즉 모델이
SNAr 로 분류한 자리가 실제로 친핵체의 공격을 받기 쉬운 자리임이 뒷받침된다.

- 자료: `results/_models/mopac_analysis.json`, 입출력: `mopac/`

### 3차원 접근성 — 반응 자리가 가려진 정도와 산출율의 대응

PM7 으로 최적화된 좌표를 써서 반응 자리의 용매접근표면적(SASA)과 6 Å 이내
이웃 원자 수를 계산하고, Discovery Studio Visualizer 의 공간채움 모형으로
눈으로도 확인하였다. 붕소 반응 자리는 SASA 6.36–6.68, 이웃 원자 15–18개로
가장 막혀 있었고 해당 Suzuki 단계의 예측 산출율이 낮았다. 반대로 가장 노출된
C–Br 자리(SASA 7.79, 이웃 6개)는 예측 산출율 86.8% 로 가장 높았다.

- 자료: `results/_models/dsv_accessibility.json`, 구조: `dsv/`, 캡처: `report/mol_06.png`, `report/mol_12.png`

### EPI Suite 물성 기반 물질 상태 분석

녹는점·끓는점·증기압을 추정한 뒤, Parrot 이 제시한 용매의 환류 온도와 대조하여
각 물질이 반응 중 고체인지 액체인지, 기화 위험이 있는지 판정하였다.

- 단계–분자 조합 17건 중 **14건이 반응 온도에서 고체**다(녹는점이 환류 온도보다
  평균 65.7도 높음). 즉 대부분의 단계가 용해도에 의존하는 불균일계다.
- 문헌 Suzuki 단계의 친전자체는 증기압 0.537 mmHg 로 12종 중 가장 크며,
  2위의 19배다. **휘발성 반응물과 고체 반응물을 함께 가열하는 조합**으로,
  문헌 실측 수율이 66% 에 그친 것과 연결지어 해석할 수 있다.
- 녹는점–환류온도 차와 산출율 예측값의 상관계수는 **r = −0.200** 으로 무상관이다.
  산출율 모델은 반응 SMILES 만 입력받으므로 물질의 상태를 원리적으로 알 수 없다.
  따라서 이 분석은 산출율 예측을 중복 검증하는 것이 아니라 **보완**한다.

- 자료: `results/_models/episuite_properties.json`, `results/_models/episuite_state_analysis.json`,
  해설: `results/_models/episuite_notes.md`

### 문헌 실측값과의 대조

모델 성능을 평가하려면 정답이 필요하므로, 아베마시클립 문헌 공정의 보고된
조건과 수율을 조사하여 예측과 대조하였다. 조건 예측(Parrot)은 염기가 정확히
일치하고 촉매·용매도 같은 계열이었으나, 산출율 예측은 실측 66% 를 20.4% 와
0.0% 로 크게 과소평가하였다.

- 자료: `results/_models/literature_reference.md`

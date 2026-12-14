# 실행 환경 구성

## 0. 다른 프로젝트와의 격리 (같은 PC에서 작업할 때)

이 파이프라인은 **CPU만 사용**한다. `pipeline.py`가 실행 시 `CUDA_VISIBLE_DEVICES`를
비우므로 GPU 메모리를 점유하지 않는다. 따라서 같은 PC에서 GPU 학습이 돌고 있어도
동시에 실행할 수 있다.

CPU 경합이 걱정되면 배치 파일처럼 낮은 우선순위로 실행한다.

```bat
set OMP_NUM_THREADS=2
set MKL_NUM_THREADS=2
start /low /b /wait "" %PY% -u skill\scripts\pipeline.py ...
```

**기존 conda 환경에 패키지를 추가하기 전에 프롬프트의 환경 이름을 눈으로 확인한다.**
특히 `rxn_yields`는 구버전 의존성(구버전 PyTorch, `simpletransformers`, RDKit 2020.03)을
요구하므로, 다른 프로젝트 환경에 설치하면 PyTorch가 다운그레이드되어 기존 코드가
깨질 수 있다. 이 저장소는 그 위험을 피하려고 **DRFP + XGBoost**를 기본 산출율
모델로 사용한다.

---

## 1. 필요한 것

| 항목 | 용도 |
|---|---|
| Python 3.10~3.12 환경 | 전체 |
| `aizynthfinder` | 합성 경로 탐색 |
| `rdkit` | 구조 처리·이미지 렌더링·반응 분류 |
| `drfp`, `xgboost`, `scikit-learn` | 산출율 예측 |
| `pandas`, `openpyxl` | 학습 데이터 읽기 |
| `python-docx`, `pillow` | 보고서 docx 생성 |
| AiZynthFinder 공개 데이터 4종 | USPTO 정책 모델 + ZINC 재고 |
| 산출율 학습 데이터 2종 | Buchwald–Hartwig, Suzuki–Miyaura 고속실험 데이터 |

---

## 2. 새 환경에서 처음 구성할 때

```bash
conda create -n synthroute python=3.11 -y
conda activate synthroute
pip install aizynthfinder[all] rdkit drfp xgboost scikit-learn pandas openpyxl python-docx pillow

# 공개 데이터 내려받기 (약 750MB)
download_public_data <데이터 폴더>
```

`conda install -c anaconda graphviz`는 선택 사항이다. AiZynthFinder가 경로 그림을
그릴 때 `dot` 실행 파일을 직접 호출하는데, 없으면 그 기능만 동작하지 않는다.
단계별 반응식 그림은 RDKit이 그리므로 영향받지 않는다.

---

## 3. config.yml 작성

내려받은 데이터 파일의 **절대 경로**를 적는다.

```yaml
expansion:
  uspto:
    - <데이터 폴더>/uspto_model.onnx
    - <데이터 폴더>/uspto_unique_templates.csv.gz
filter:
  uspto: <데이터 폴더>/uspto_filter_model.onnx
stock:
  zinc: <데이터 폴더>/zinc_stock.hdf5
```

> **중요:** 이 파일에 한글 주석을 넣지 않는다. 한국어 윈도우에서는 cp949로 읽히며
> UTF-8 한글이 들어 있으면 `UnicodeDecodeError`로 탐색이 즉시 실패한다.

경로는 실행할 때 `--config`로 넘긴다. 환경변수(`AIZYNTH_CONFIG_FILE`)로도 되지만,
배치 파일에서 하위 프로세스로 전달되지 않는 경우가 있어 인자 전달을 권장한다.

---

## 4. 산출율 학습 데이터 위치

`yield_drfp.py`는 `COURSE_ROOT` 환경변수가 가리키는 폴더에서 다음을 찾는다.

```
<COURSE_ROOT>/repos/drfp_install/data/Dreher_and_Doyle_input_data.xlsx
<COURSE_ROOT>/repos/drfp_install/data/Suzuki-Miyaura/random_splits/random_split_0.tsv
```

설정하지 않으면 기본값을 쓴다. 다른 위치에 있으면 환경변수로 지정한다.

```bat
set COURSE_ROOT=C:\path\to\course\assets
```

준비되면 모델을 학습한다. 학습/검증을 7:3으로 분리하고 검증 성능을
`results/_models/yield_model_report.json`에 저장한다.

```
%PY% skill\scripts\yield_drfp.py --validate
```

---

## 5. 동작 확인

```
# 모델 없이 배선만 점검 (구조 이미지와 summary.md 생성 여부 확인)
%PY% skill\scripts\selftest.py --outdir results\_selftest

# 설치 상태 점검
%PY% skill\scripts\adapters.py
```

`adapters.py` 출력에서 `"aizynthfinder": true`가 보이면 경로 탐색이 가능하다.

---

## 6. 자주 생기는 문제

| 증상 | 원인 | 조치 |
|---|---|---|
| `UnicodeDecodeError: cp949` | config.yml에 한글 | ASCII로만 작성 |
| 탐색이 즉시 실패, 사유에 config.yml | 경로 전달 실패 | `--config`로 절대 경로 전달 |
| `is_solved=false` | 재고로 분해되지 않음 | 정상 동작. 한계점으로 기록 |
| `AttributeError: _ARRAY_API not found` | NumPy 1.x/2.x ABI 경고 | 치명적이지 않다. 뒤에 결과가 나오면 정상 |
| 배치 파일이 줄마다 오류 | 줄바꿈이 LF | CRLF로 저장 |
| 경로 탐색이 느림 | CPU 트리 탐색 특성 | 정상. `--time-limit`로 조절 |
| Parrot 조건 예측이 안 됨 | 학습된 가중치 없음 | 규칙 기반 조건표로 대체되며 그 사실이 기록된다 |

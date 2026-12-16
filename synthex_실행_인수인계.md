# Synthex 실행 — 작업 인수인계

이 파일 하나만 읽으면 작업을 이어받을 수 있다. 사람에게 묻지 말고
아래 절차를 수행하면 된다. 막히면 그 지점을 기록해 두면 된다.

---

## 1. 목적

덕성여대 AI신약학과 유기합성 기말 프로젝트에서, 과제 공지가 지정한
합성경로 예측 모델은 두 가지다.

- AiZynthFinder — **실행 완료**
- **Synthex — 미실행. 이번에 실행하려는 대상.**

공지 배점에 "합성 정보 제공 다양성 30점"이 있으므로, Synthex 를 실행하면
지정 모델 6종 중 6종을 모두 쓰게 된다.

저장소: https://github.com/schwallergroup/synthex/tree/submission (브랜치 `submission`)

---

## 2. 전제 조건

| 항목 | 상태 |
|---|---|
| Python 3.11 | 필요 |
| `uv` (패키지 관리자) | 필요. 없으면 `pip install uv` |
| **Gemini API 키** | **필요. 사용자가 발급해야 한다** |
| AiZynthFinder 정책·재고 파일 | **이미 있음**(아래 경로) |
| 디스크 | 약 2 GB |

**Gemini 키 발급**: https://aistudio.google.com 에서 무료로 만들 수 있다.
Synthex 는 기본 모델로 `gemini-3.1-pro-preview` 를 쓰며,
`--model gemini-3.7-flash` 로 더 싼 모델로 바꿀 수 있다.
**비용을 아끼려면 flash 를 쓴다.**

이미 갖고 있는 AiZynthFinder 자산(경로 그대로 사용):

```
C:\Users\DS\ai-organic1259\aizynth_data\uspto_model.onnx              (91 MB)
C:\Users\DS\ai-organic1259\aizynth_data\uspto_unique_templates.csv.gz  (3 MB)
C:\Users\DS\ai-organic1259\aizynth_data\uspto_filter_model.onnx        (17 MB)
C:\Users\DS\ai-organic1259\aizynth_data\zinc_stock.hdf5               (663 MB)
```

설정 파일은 `C:\Users\DS\ai-organic1259\final-project\config.yml` 에 있다.

---

## 3. 설치

제출용 저장소를 건드리지 않도록 **별도 폴더**에서 작업한다.

```powershell
cd C:\Users\DS
git clone -b submission https://github.com/schwallergroup/synthex.git synthex
cd synthex
uv sync --python 3.11 --frozen
uv run python demo/run_demo.py
```

마지막 명령이 `SynthEx offline demo: PASS` 를 출력하면 핵심 설치는 성공이다.
**이 단계까지는 API 키가 필요 없다.** 여기서 실패하면 그 오류를 기록하고
멈춘다.

이어서 전체 환경을 설치한다.

```powershell
uv sync --python 3.11 --frozen --extra manuscript
```

---

## 3-1. 여기서 멈춘다 — 자격증명은 쓰지 않는다

**이 작업은 3절까지만 수행한다.** 4절 이후(Gemini 자격증명을 쓰는 실제
경로 예측)는 **실행하지 않는다.** 사용자가 외부 상용 LLM 계정을 이
프로젝트에 연결하지 않기로 결정했다.

따라서 목표는 바뀐다. **"Synthex 를 어디까지 세울 수 있는가"를 확인하고
기록하는 것**이 이번 작업의 전부다. 공지가 요구하는 "AI 모델의 성능 및
한계점 — 예측이 실패한 경우 정리"의 자료가 된다.

확인할 것은 다음 네 가지다.

1. `uv sync --python 3.11 --frozen` 이 성공하는가. 실패하면 **오류 원문**.
2. `uv run python demo/run_demo.py` 가 `SynthEx offline demo: PASS` 를
   출력하는가.
3. `uv sync --python 3.11 --frozen --extra manuscript` 가 성공하는가.
   (약 2 GB)
4. `.env.example` 에 어떤 항목이 요구되는가. **파일 내용을 그대로 옮겨
   적는다.** 어떤 외부 서비스에 종속되는지가 기록의 핵심이다.

그다음 `results\_models\synthex_notes.md` 를 작성하고(6절 참고) 끝낸다.
`.env` 를 만들지 말고, 키를 묻지도 말 것.

---

## 4. 설정 (수행하지 않음 — 기록용)

```powershell
cp .env.example .env
```

`.env` 를 열어 다음을 채운다.

```
GEMINI_API_KEY=<사용자가 발급한 키>
SYNTHEX_AIZYNTHFINDER_CONFIG=C:/Users/DS/ai-organic1259/final-project/config.yml
SYNTHEX_ASSET_MANIFEST=<저장소가 요구하는 형식에 맞춰 작성>
```

`.env.example` 에 적힌 키 이름을 그대로 따른다. 위 두 번째·세 번째 항목은
이름이 다를 수 있으니 **`.env.example` 의 실제 내용을 우선한다.**

설정이 올바른지 확인한다.

```powershell
uv run --env-file .env synthex config validate configs/synthex.manuscript.yml --assets
```

AiZynthFinder 연계 없이 Gemini 만으로 돌릴 때는 `--assets` 를 뺀다.

---

## 5. 실행 (수행하지 않음 — 기록용)

대상 물질 세 가지다. **아베마시클립부터 한 건만 먼저 돌려 비용과 소요
시간을 확인한 뒤** 나머지를 판단한다.

```powershell
uv run --env-file .env synthex plan 'CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1' --target-id abemaciclib --config configs/synthex.manuscript.yml --output runs/abemaciclib --model gemini-3.7-flash
```

나머지 두 물질의 SMILES:

| 물질 | SMILES |
|---|---|
| losartan | `CCCCc1nc(Cl)c(CO)n1Cc1ccc(-c2ccccc2-c2nnn[nH]2)cc1` |
| paclitaxel | `CC1=C2[C@@H](C(=O)[C@@]3([C@H](C[C@@H]4[C@]([C@H]3[C@@H]([C@@](C2(C)C)(C[C@@H]1OC(=O)[C@@H]([C@H](c1ccccc1)NC(=O)c1ccccc1)O)O)OC(=O)c1ccccc1)(CO4)OC(=O)C)O)C)OC(=O)C` |

비용은 대상 복잡도, 전략 수(기본 3), 검토 반복 횟수(기본 최대 6)에 따라
달라진다. **기본값을 그대로 쓰고, 줄이려면 전략 수와 검토 횟수를 먼저 줄인다.**

---

## 6. 결과를 저장소로 가져오기

성공하든 실패하든 결과를 제출 저장소에 기록한다.

```powershell
mkdir C:\Users\DS\ai-organic1259\final-project\results\_models\synthex
Copy-Item -Recurse runs\* C:\Users\DS\ai-organic1259\final-project\results\_models\synthex\
```

그리고 `results\_models\synthex_notes.md` 를 작성한다. 담을 내용:

- 설치가 어디까지 성공했는가 (오프라인 데모 통과 여부)
- 사용한 Gemini 모델과 전략·검토 설정
- 대상별 결과: 경로를 찾았는가, 몇 단계인가, 출발물질이 재고에 있는가
- AiZynthFinder 가 찾은 경로와 **같은가 다른가** — 이것이 비교의 핵심이다
- 소요 시간과 대략의 호출 횟수
- 실패했다면 **오류 메시지 원문**

---

## 7. 실패해도 된다

실행이 안 되더라도 그 자체가 보고서의 "AI 모델의 성능 및 한계점" 절
자료가 된다. 공지가 실패 사례 정리를 요구하고 있다. **다만 추측으로
쓰지 말고 실제 오류 메시지를 기록한다.**

특히 이런 것이 기록할 가치가 있다.

- 의존성 버전 충돌 (공개 연구 코드의 재현성 장벽)
- Gemini 모델 이름이 더 이상 제공되지 않는 경우
- 자산 매니페스트 형식 불일치

---

## 8. 하지 말 것

1. `C:\Users\DS\ai-organic1259\final-project` 안의 `skill/`, `.agents/`,
   `AGENTS.md`, `report/보고서.docx` 를 **수정하지 마라.** 확정된 제출물이다.
2. `report/BRIEF.md` 를 직접 고치지 마라. 자료는 `skill/scripts/make_brief.py`
   가 생성한다.
3. 결과를 추측해서 적지 마라. 실제 출력만 기록한다.

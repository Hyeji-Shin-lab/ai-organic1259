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
| 1. 서론 | 1,000 | 0 | 0 | 0.6쪽 |
| 2. 대상 물질 선정 | 1,800 | 6 | 3 | 2.6쪽 |
| 3. 합성 경로 예측 결과 | 2,800 | 14 | 6 | 4.8쪽 |
| 4. 합성 조건 예측 결과 | 2,000 | 16 | 0 | 2.4쪽 |
| 5. 산출율 예측 결과 | 1,800 | 12 | 0 | 2.0쪽 |
| 6. 종합 결론 | 2,000 | 12 | 0 | 2.1쪽 |
| 7. AI 모델의 성능 및 한계점 | 2,200 | 10 | 0 | 2.1쪽 |
| 8. 추가 분석 | 1,400 | 8 | 2 | 2.1쪽 |
| 9. 사용 모델 정보 | 0 | 9 | 0 | 0.7쪽 |
| **합계** | **15,000자** | **87행** | **11장** | **19.4쪽** |

**이 표의 숫자를 지키면 20쪽을 넘지 않는다.** 한 절을 넘겨 쓰면 다른 절에서
그만큼 덜어야 한다. 절을 통째로 빼지 말 것. 아홉 절 모두 필수다.

## 분량을 지키면서 내용을 다 담는 방법

**표를 길게 쓰지 않는다.** 한 표는 최대 12행이다. 모든 경로의 모든 단계를
행으로 늘어놓으면 그것만으로 수십 행이 된다. 메인 물질의 주요 경로만 표로
하고, 나머지는 문장으로 처리한다.
예: "로사르탄 경로 1은 2단계로, Suzuki 커플링 1건에 산출율 모델이 적용되어
13.9%로 예측되었다."

**같은 내용을 표와 본문에 두 번 쓰지 않는다.** 표를 실었으면 본문에서는
그 표가 보여주는 경향과 그 의미만 쓴다. 숫자를 다시 읽어주지 않는다.

**나열하지 말고 묶는다.** 반응 유형 분류 근거를 단계마다 한 줄씩 쓰면
금세 몇 쪽이 된다. 분류 원리를 본문 두세 문장으로 설명하고, 대표 사례
몇 건만 표 하나(최대 12행)에 담는다.

**그림은 줄이지 않는다.** 가독성 배점이 걸려 있다. 분량이 모자라면
본문과 표에서 덜어낸다.

## 그림 11장의 배치

지난 원고는 그림이 3장뿐이었고 **단계별 반응식 그림이 한 장도 없었다.**
공지는 "구조 정보를 이미지로 첨부해서 합성 경로를 정리할 것"을 요구한다.

- 2절: 대상 물질 구조 3장 (물질당 1장)
- 3절: **단계별 반응식 그림 6장** — 자료 3의 그림 목록에서 고른다.
  메인 물질의 주요 경로와 문헌 경로의 단계를 우선한다.
- 8절: 3차원 구조 캡처 2장

캡션은 **모두 다르게** 쓴다. 지난 원고는 "그림 1. 대상 물질 구조"가 세 번
반복되었다. 캡션만 읽어도 무엇을 보여주는 그림인지 알 수 있어야 한다.
예: "그림 2. 로사르탄의 구조. 테트라졸 고리가 산성 작용기이다."


## 내부 이름을 본문에 쓰지 말 것

`mol_01`, `아베마시클립-literature`, `abemaciclib_r1_s6`, `경로1 단계6` 같은
표기는 이 프로젝트의 **파일 이름과 내부 식별자**다. 화학 용어가 아니며
보고서를 읽는 사람에게는 아무 의미가 없다. 지난 원고에서 19번 나왔다.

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

지난 원고 7.1절은 "1단계 Suzuki 커플링 — 문헌 실측:" 과 "우리 예측과의 대조:"
라고 소제목만 쓰고 **그 아래 표를 빠뜨렸다.** 해석 문장만 남아 근거가 사라졌다.

대조·비교를 말하는 곳에는 반드시 표가 있어야 한다. 특히 **문헌 실측값과
예측값의 대조표**는 이 보고서에서 모델 성능을 평가하는 유일한 정량적 근거이므로
생략할 수 없다. 자료의 표를 그대로 옮기되 행 수만 맞추면 된다.

## 절 제목 규칙

절 제목에 **"자료 5", "자료 10" 같은 번호를 쓰지 말 것.** 그것은 이 지시서
내부의 번호이고, 보고서를 읽는 사람은 그 번호가 무엇인지 알 수 없다.

- 틀림: `6.1 자료 5 — 단계별 통합 표`
- 맞음: `6.1 단계별 예측 결과 통합`

## 각 절에 담을 내용

1. **서론** — 역합성 계획의 개념, AI 예측이 필요한 이유, 세 예측 과제
   (경로·조건·산출율)의 관계, 보고서 구성.
2. **대상 물질 선정** — 각 물질의 약리학적 의의를 짧게 밝히고, 왜 이
   물질인가를 산출율 모델의 학습 도메인과 연결해 논한다.
   마지막 소절에서 **3단 설계의 의도**를 쓰되, 세 물질의 역할을 나열하는
   것으로 끝내지 말 것. 지난 원고는 "메인·대조군·실패사례이다"라고
   라벨만 붙이고 끝났다. **왜 세 개가 필요했는지**를 써야 한다. 즉
   한 물질만 다루면 모델이 잘한 것인지 그 물질이 쉬웠던 것인지 구별할 수
   없고, 난이도가 다른 세 물질을 같은 파이프라인에 넣어야 성공과 실패를
   가르는 요인(재고 내 출발물질 확보, 입체중심 수)을 짚어낼 수 있다는
   점을 논한다.
3. **합성 경로 예측 결과** — 메인 물질의 AI 예측 경로와 문헌 수렴형 경로를
   대조한다. 대조군과 실패 사례는 각각 짧게 다룬다. 반응 유형 분류는 위의
   "나열하지 말고 묶는다"를 따른다.
4. **합성 조건 예측 결과** — **조건 예측 모델 두 종(Parrot, ASKCOS)을 모두
   실행하였으므로 둘을 대조한다.** 두 모델이 같은 용매를 제시한 경우와
   엇갈린 경우를 표 하나로 보이고, ASKCOS 만 제공하는 **반응 온도** 예측도
   함께 싣는다. 조건 스크리닝 결과도 표로 제시하고 화학적으로 해석한다.
   경로마다 표를 따로 만들지 말 것.
5. **산출율 예측 결과** — 단계별 예측값, 도메인 적용률, 총수율 추정과 그
   해석상 한계, 병목 단계 식별.
6. **종합 결론** — 각 절의 요약 반복이 아니라 통합 판단을 제시한다.
   단계별 통합 표는 핵심 행만 추려 싣는다(최대 12행). 네 모델이 같은
   방향을 가리키는 지점과 어긋나는 지점, 권장 경로와 근거, 예상되는
   실험적 병목, 실험 착수 시 우선 확인 사항.
7. **AI 모델의 성능 및 한계점** — 아래 **세 가지를 모두** 다룬다.
   첫째, **ASKCOS GRAPH 모델의 분자 크기 한계.** 원자 수가 많은 분자에서
   `IndexError: index 65 is out of bounds` 로 서버가 500 오류를 냈고, 34건 중
   17건이 여기 해당하여 FP 모델로 전환해야 했다. 공지가 요구하는 "예측이
   실패한 경우" 의 대표 사례이므로 **생략하지 말 것.**
   둘째, 문헌 실측값과의 대조를 반드시 포함하고,
   예측을 보고된 수율·조건과 나란히 놓아 정량적으로 평가한다. 재현 과정에서
   겪은 장벽(환경 노후화, 라이브러리 세대 차이, 파이썬 환경 의존성)도
   다룬다. 실패 물질과 성공 물질의 구조적 차이를 표로 대비한다(최대 8행).
8. **추가 분석** — 산출율 모델 두 종의 예측 비교, MOPAC PM7 양자 계산과
   데이터 기반 예측의 연결, 반응 자리의 3차원 접근성(전자적 요인과 입체적
   요인을 함께), EPI Suite 물성에 근거한 반응 중 물질 상태 분석. 특히
   문헌 Suzuki 단계의 휘발성 반응물 문제와, 물성이 수율 모델과 무상관인
   독립 정보라는 점을 다룬다.
9. **사용 모델 정보** — 아래 표 그대로 수록.

## 다 쓴 뒤

docx 변환 명령이 예상 쪽수와 내역(본문 몇 자, 표 몇 행, 그림 몇 장)을
출력한다. 20쪽을 넘으면 위 배분표와 비교해 어느 절이 넘쳤는지 찾아 줄이고
다시 변환한다. 글꼴이나 여백을 줄여서 맞추지 않는다.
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
모두 실행하여 서로 대조하였다. 합성 경로의 보조 모델인 Synthex 는 실행하지
못하였으며, 그 사유는 한계점 절에 기록한다.

- 합성 경로: AiZynthFinder (Synthex 는 미실행)
- 합성 조건: Parrot (ASKCOS context_recommender 는 미실행)
- 산출율: DRFP + XGBoost 와 rxn_yields(Yield-BERT) 두 종을 모두 실행하여 비교

추가로 MOPAC PM7 반경험적 양자 계산을 수행하였다.
미실행 모델(Synthex, ASKCOS)은 한계점 절에 사유와 함께 기록할 것.
Parrot 은 조건 예측에 실제로 사용하였으므로, 사용하지 못했다고 서술하지 말 것.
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
    return ("%s (%s)" % (v["label"], key)) if v else name


def build(results_dir: str) -> str:
    L: list[str] = []
    L.append("# 보고서 작성 지시서 (BRIEF)")
    L.append("")
    L.append("이 파일 하나만 읽고 `report/report.md`를 작성한다.")
    L.append("아래 수치는 예측 파이프라인이 실제로 산출한 값이다. 그대로 사용한다.")
    L.append("")
    L.append(OUTLINE)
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
                L.append(f"- 적용 단계 기준 총수율 추정: {ov['value_percent']}% "
                         f"(도메인 밖 단계 제외이므로 실제 총수율의 상한에 해당)")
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
        L.append("| 파일 | 원자 수 | 생성 엔탈피(kcal/mol) | HOMO(eV) | LUMO(eV) | 간격(eV) |")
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
            L.append("| 파일 | 할로젠 | 탄소 부분 전하 | LUMO(eV) | 해당 단계 예측 수율 |")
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
    L.append("")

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

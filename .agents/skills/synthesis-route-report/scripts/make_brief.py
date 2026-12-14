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

OUTLINE = """## 목차와 분량 배분 (총 16~20쪽 목표, 상한 20쪽)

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
"""

MODELS_TABLE = """## 사용 모델 정보 (이 표를 보고서에 그대로 수록할 것)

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
"""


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

    # --- 실패 기록 ---
    L.append("## 자료 5 — 실패 및 한계 기록 (한계점 절의 근거)")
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
    L.append("`report/report.md` 작성이 끝나면 다음 명령으로 docx를 만든다.")
    L.append("")
    L.append("```")
    L.append('"C:\\Users\\DS\\ai-organic1259\\repos\\aizynthfinder\\.venv311\\Scripts\\python.exe" '
             ".agents\\skills\\synthesis-route-report\\scripts\\make_report.py "
             "--md report\\report.md --out \"report\\보고서.docx\" "
             "--figures-root results --max-pages 20")
    L.append("```")
    L.append("")
    L.append("그림 경고가 나오면 경로를 고쳐 다시 생성한다. "
             "분량 초과 경고가 나오면 본문을 줄인다.")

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

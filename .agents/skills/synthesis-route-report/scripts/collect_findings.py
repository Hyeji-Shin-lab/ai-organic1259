"""
collect_findings.py — 여러 물질의 예측 결과를 한 파일로 모은다.

results/<물질>/results.json 들을 읽어 results/FINDINGS.md 를 만든다.
보고서를 작성하는 모델이 이 파일 하나만 읽어도 전체 그림을 잡을 수 있게 한다.
표준 라이브러리만 사용하므로 어떤 환경에서도 실행된다.

    python collect_findings.py --results results
"""

from __future__ import annotations

import argparse
import json
import os


def load_all(root: str) -> list[dict]:
    out = []
    for name in sorted(os.listdir(root)):
        p = os.path.join(root, name, "results.json")
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as fh:
                d = json.load(fh)
            d["_dir"] = name
            out.append(d)
    return out


def build(root: str) -> str:
    docs = load_all(root)
    L: list[str] = ["# 예측 결과 통합 요약 (FINDINGS)", ""]
    L.append("이 파일은 `collect_findings.py`가 각 물질의 `results.json`에서 자동 생성한다.")
    L.append("보고서 작성 시 수치는 이 파일과 각 물질의 `summary.md`를 근거로 한다.")
    L.append("")

    # --- 1. 물질별 개요 ---
    L.append("## 1. 대상 물질과 탐색 결과")
    L.append("")
    L.append("| 물질 | 분자식 | 분자량 | 입체중심 | 고리 | 완결 경로 | 생성 경로 수 | 재고 내 출발물질 |")
    L.append("|---|---|---|---|---|---|---|---|")
    for d in docs:
        pr = d["target"]["properties"]
        st = d["stages"].get("route", {})
        stat = (st.get("data") or {}).get("statistics", {}) or {}
        solved = stat.get("is_solved")
        solved_txt = {True: "성공", False: "실패", None: "해당 없음"}.get(solved, str(solved))
        stock = (f"{stat.get('number_of_precursors_in_stock')}/"
                 f"{stat.get('number_of_precursors')}"
                 if stat.get("number_of_precursors") else "—")
        L.append(f"| {d['_dir']} | {pr.get('formula','—')} | {pr.get('mw','—')} | "
                 f"{pr.get('stereocenters','—')} | {pr.get('rings','—')} | {solved_txt} | "
                 f"{stat.get('number_of_routes','—')} | {stock} |")
    L.append("")

    # --- 2. 단계별 상세 ---
    L.append("## 2. 경로별 단계 분석")
    L.append("")
    for d in docs:
        st = d["stages"].get("route", {})
        L.append(f"### {d['_dir']}")
        L.append("")
        L.append(f"- 경로 출처: {st.get('backend')} (상태 {st.get('status')})")
        if d["target"].get("figure"):
            L.append(f"- 대상 물질 구조 이미지: `{d['_dir']}/{d['target']['figure']}`")
        L.append("")
        for r in d.get("routes", []):
            ds = r["domain_summary"]
            ov = r["overall_yield_estimate"]
            L.append(f"**경로 {r['route_id']}** — {r['n_steps']}단계, "
                     f"산출율 모델 적용 {ds['in_domain_steps']}/{ds['total_steps']} "
                     f"({ds['coverage']:.0%})"
                     + (f", 적용 단계 기준 총수율 추정 {ov['value_percent']}%"
                        if ov["value_percent"] is not None else ""))
            L.append("")
            L.append("| 단계 | 반응 유형 | 분류 신뢰도 | 산출율 | 예측 출처 | 반응식 그림 |")
            L.append("|---|---|---|---|---|---|")
            for s in r["steps"]:
                rc = s["reaction_class"]
                y = s["yield"]
                yd = y.get("data") or {}
                val = yd.get("predicted_yield")
                val_txt = f"{val}%" if val is not None else "예측 미수행"
                fig = f"`{d['_dir']}/{s['figure']}`" if s.get("figure") else "—"
                L.append(f"| {s['step_no']} | {rc['name']} | {rc['confidence']} | "
                         f"{val_txt} | {y['backend']}/{y['status']} | {fig} |")
            L.append("")

            for s in r["steps"]:
                yd = s["yield"].get("data") or {}
                cs = yd.get("condition_screen")
                if cs:
                    L.append(f"조건 스크리닝 (단계 {s['step_no']}): "
                             f"리간드·염기 조합 {cs['n_conditions']}종에 대해 예측한 결과 "
                             f"최고 {cs['best_yield']}%, 중앙값 {cs['median_yield']}%, "
                             f"최저 {cs['worst_yield']}%. "
                             f"최고 수율 조합의 염기는 `{cs['best_base']}`이다.")
                    L.append("")
    # --- 3. 실패 기록 ---
    L.append("## 3. 실패 및 한계 기록 (모델별 집계)")
    L.append("")
    agg: dict[str, int] = {}
    for d in docs:
        for f in d.get("failures", []):
            key = f"{f.get('backend')} / {f.get('status')}"
            agg[key] = agg.get(key, 0) + 1
    if agg:
        L.append("| 백엔드 / 상태 | 건수 |")
        L.append("|---|---|")
        for k, v in sorted(agg.items(), key=lambda kv: -kv[1]):
            L.append(f"| {k} | {v} |")
    else:
        L.append("기록된 실패 없음")
    L.append("")

    # --- 4. 모델 성능 ---
    mp = os.path.join(root, "_models", "yield_model_report.json")
    if os.path.isfile(mp):
        with open(mp, encoding="utf-8") as fh:
            m = json.load(fh)
        L.append("## 4. 산출율 모델 성능 (자체 학습 · 검증 분리)")
        L.append("")
        L.append("| 모델 | 전체 반응 수 | 검증 세트 | R² | 평균절대오차 |")
        L.append("|---|---|---|---|---|")
        for key, label in (("bh_training", "Buchwald–Hartwig"),
                           ("suzuki_training", "Suzuki–Miyaura")):
            r = m.get(key) or {}
            if r.get("status") == "ok":
                L.append(f"| {label} | {r['n_total']} | {r['n_test']} | "
                         f"{r['r2']} | {r['mae']}% |")
        L.append("")
        L.append("학습 70% / 검증 30% 무작위 분할. 위 수치는 모두 검증 세트 성능이다.")
        L.append("")

    # --- 5. 실행 환경 ---
    if docs:
        env = docs[0]["meta"]
        L.append("## 5. 실행 환경")
        L.append("")
        L.append(f"- 플랫폼: {env.get('platform')}")
        L.append(f"- Python: {env.get('python')}")
        L.append(f"- 연산 장치: {env.get('device')}")
        L.append("")

    return "\n".join(L)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    args = ap.parse_args()
    root = os.path.abspath(args.results)
    text = build(root)
    dest = os.path.join(root, "FINDINGS.md")
    with open(dest, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"생성 완료: {dest} ({len(text)} 자)")


if __name__ == "__main__":
    main()

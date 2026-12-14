"""
pipeline.py — 합성 정보 예측 오케스트레이터

물질 정보(이름 + SMILES)를 입력받아 다음을 순서대로 수행하고,
보고서 작성에 필요한 모든 자료를 results/<name>/ 아래에 생성한다.

  1. 구조 검증 · 물성 계산 · 대상 물질 구조 이미지
  2. 합성 경로 예측            (AiZynthFinder)
  3. 각 단계 반응 유형 분류     (chem.classify_reaction)
  4. 합성 조건 예측            (Parrot / 규칙 기반 대체)
  5. 산출율 예측               (rxn_yields, 학습 도메인 내 단계만)
  6. 단계별 반응식 이미지 렌더링
  7. results.json + summary.md 저장

summary.md 가 Solar Pro 4 가 읽고 보고서를 작성하는 1차 자료다.

사용 예
-------
    python pipeline.py --name abemaciclib \
        --smiles "CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1" \
        --outdir ../../results

GPU 격리
--------
이 파이프라인은 CPU 전용으로 동작한다. 같은 PC에서 다른 프로젝트가
GPU를 쓰고 있어도 VRAM을 점유하지 않도록 CUDA를 명시적으로 비활성화한다.
(--allow-gpu 를 주면 해제)
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from datetime import datetime

# ---- GPU 격리: 다른 프로젝트의 GPU 작업과 충돌하지 않도록 기본값은 CPU ----
if "--allow-gpu" not in sys.argv:
    os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import adapters  # noqa: E402
import chem      # noqa: E402


def _slug(text: str) -> str:
    return "".join(c if c.isalnum() or c in "-_" else "-" for c in text.lower()).strip("-")


# ---------------------------------------------------------------------------
# 단계별 자료 생성
# ---------------------------------------------------------------------------

def analyze_route(route: dict, outdir: str, route_dir: str) -> dict:
    """한 경로의 각 단계에 대해 분류 · 조건 · 산출율 · 이미지를 생성."""
    os.makedirs(route_dir, exist_ok=True)
    analyzed_steps = []

    for step in route["steps"]:
        rxn_smiles = step["rxn_smiles"]
        rxn_class = chem.classify_reaction(rxn_smiles)

        cond = adapters.predict_conditions(rxn_smiles, rxn_class)
        yld = adapters.predict_yield(rxn_smiles, rxn_class)

        rel = os.path.relpath(route_dir, outdir)
        img_name = f"step_{step['step_no']:02d}.png"
        img_path = chem.draw_reaction(rxn_smiles, os.path.join(route_dir, img_name))

        analyzed_steps.append({
            "step_no": step["step_no"],
            "rxn_smiles": rxn_smiles,
            "reactants": step["reactants"],
            "product": step["product"],
            "reaction_class": rxn_class.to_dict(),
            "conditions": cond.to_dict(),
            "yield": yld.to_dict(),
            "figure": os.path.join(rel, img_name).replace("\\", "/") if img_path else None,
            "template_metadata": step.get("metadata", {}),
        })

    # 중간체 모음 그림
    smiles_seq, legends = [], []
    for s in route["steps"]:
        smiles_seq.append(s["product"])
        legends.append(f"단계 {s['step_no']} 생성물")
    grid = chem.draw_grid(smiles_seq, os.path.join(route_dir, "intermediates.png"),
                          legends=legends)

    classes = [chem.classify_reaction(s["rxn_smiles"]) for s in route["steps"]]
    summary = chem.domain_summary(classes)

    # 전체 수율 추정: 도메인 내 단계 예측값의 곱 (도메인 밖 단계는 제외)
    predicted = [s["yield"]["data"].get("predicted_yield")
                 for s in analyzed_steps
                 if s["yield"]["status"] == "ok"
                 and isinstance(s["yield"].get("data"), dict)
                 and s["yield"]["data"].get("predicted_yield") is not None]
    overall = None
    if predicted:
        acc = 1.0
        for p in predicted:
            acc *= p / 100.0
        overall = round(acc * 100.0, 2)

    return {
        "route_id": route["route_id"],
        "n_steps": route["n_steps"],
        "starting_materials": route["starting_materials"],
        "scores": route.get("scores", {}),
        "steps": analyzed_steps,
        "domain_summary": summary,
        "overall_yield_estimate": {
            "value_percent": overall,
            "basis": (f"산출율 예측에 성공한 {len(predicted)}개 단계의 곱"
                      if predicted else "예측에 성공한 단계가 없어 산출 불가"),
            "caveat": ("도메인 밖 단계가 제외되었으므로 실제 총 수율의 상한에 해당합니다."
                       if summary["out_of_domain_steps"] else ""),
        },
        "figures": {
            "intermediates": (os.path.relpath(grid, outdir).replace("\\", "/")
                              if grid else None),
        },
    }


# ---------------------------------------------------------------------------
# summary.md — Solar Pro 4 가 읽는 1차 자료
# ---------------------------------------------------------------------------

def route_from_file(path: str) -> adapters.StageResult:
    """사람이 입력한 경로(문헌 경로 등)를 AI 예측과 같은 형식으로 읽어들인다.

    AI 예측 경로와 문헌 경로를 같은 파이프라인으로 분석해 비교하기 위한 입력이다.
    backend 에 출처를 남겨, 보고서에서 AI 예측과 혼동되지 않게 한다.

    파일 형식:
      {"source": "...", "steps": [{"rxn_smiles": "A.B>>C", "note": "..."}, ...]}
    """
    with open(path, encoding="utf-8") as fh:
        spec = json.load(fh)

    steps = []
    for i, item in enumerate(spec.get("steps", []), start=1):
        rxn = item["rxn_smiles"]
        left = rxn.split(">>")[0]
        steps.append({
            "step_no": i,
            "depth": 0,
            "product": rxn.split(">>")[-1],
            "reactants": [s for s in left.split(".") if s],
            "rxn_smiles": rxn,
            "metadata": {"note": item.get("note", "")},
        })

    route = {
        "route_id": 1,
        "n_steps": len(steps),
        "steps": steps,
        "starting_materials": spec.get("starting_materials", []),
        "scores": {},
    }
    return adapters.StageResult(
        "route", f"사람 입력 경로 ({spec.get('source', path)})", "ok",
        {"routes": [route], "statistics": {"source": "file", "path": path}},
        None, 0.0,
        ["AI 예측이 아니라 외부에서 입력된 경로입니다."])


def write_summary(result: dict, outdir: str) -> str:
    L: list[str] = []
    name = result["target"]["name"]
    props = result["target"]["properties"]

    L.append(f"# 예측 결과 요약 — {name}")
    L.append("")
    L.append(f"- 생성 시각: {result['meta']['generated_at']}")
    L.append(f"- 실행 환경: {result['meta']['platform']} / Python {result['meta']['python']}")
    L.append(f"- 연산 장치: {result['meta']['device']}")
    L.append("")

    L.append("## 1. 대상 물질")
    L.append("")
    L.append(f"- 이름: {name}")
    L.append(f"- SMILES: `{props.get('smiles')}`")
    if props.get("valid"):
        L.append(f"- 분자식: {props['formula']} / 분자량: {props['mw']}")
        L.append(f"- cLogP {props['logp']} · TPSA {props['tpsa']} Å² · "
                 f"HBD {props['hbd']} · HBA {props['hba']} · "
                 f"회전가능결합 {props['rotatable_bonds']}")
        L.append(f"- 고리 {props['rings']}개(방향족 {props['aromatic_rings']}개) · "
                 f"입체중심 {props['stereocenters']}개 · 무거운원자 {props['heavy_atoms']}개")
    if result["target"].get("figure"):
        L.append(f"- 구조 이미지: `{result['target']['figure']}`")
    L.append("")

    route_stage = result["stages"]["route"]
    L.append("## 2. 합성 경로 예측")
    L.append("")
    L.append(f"- 사용 모델: {route_stage['backend']} (상태: {route_stage['status']}, "
             f"{route_stage['runtime_s']}초)")
    if route_stage.get("error"):
        L.append(f"- **실패 사유**: {route_stage['error']}")
    L.append("")

    for route in result.get("routes", []):
        ds = route["domain_summary"]
        L.append(f"### 경로 {route['route_id']} — {route['n_steps']}단계")
        L.append("")
        L.append(f"- 출발물질: " + ", ".join(f"`{s}`" for s in route["starting_materials"]))
        L.append(f"- 산출율 모델 적용 가능 단계: {ds['in_domain_steps']}/{ds['total_steps']} "
                 f"(적용률 {ds['coverage']:.0%})")
        ov = route["overall_yield_estimate"]
        if ov["value_percent"] is not None:
            L.append(f"- 예측 총 수율(적용 가능 단계 기준): {ov['value_percent']}% "
                     f"— {ov['basis']}")
            if ov["caveat"]:
                L.append(f"  - 주의: {ov['caveat']}")
        if route["figures"].get("intermediates"):
            L.append(f"- 중간체 그림: `{route['figures']['intermediates']}`")
        L.append("")

        L.append("| 단계 | 반응 유형 | 신뢰도 | 촉매/리간드 | 염기 | 용매 | 온도(°C) | 예측 수율 | 산출율 모델 |")
        L.append("|---|---|---|---|---|---|---|---|---|")
        for s in route["steps"]:
            rc = s["reaction_class"]
            cdata = s["conditions"].get("data") or {}
            cond = cdata.get("conditions") or {}
            preds = cdata.get("predictions")
            if preds and not cond:
                cond = {"catalyst": json.dumps(preds, ensure_ascii=False)[:60]}
            ydata = s["yield"].get("data") or {}
            ypred = ydata.get("predicted_yield")
            ytxt = f"{ypred}%" if ypred is not None else "—"
            backend = s["yield"]["backend"]
            ystatus = s["yield"]["status"]
            L.append(
                f"| {s['step_no']} | {rc['name']} | {rc['confidence']} | "
                f"{cond.get('catalyst', '—')} / {cond.get('ligand', '—')} | "
                f"{cond.get('base', '—')} | {cond.get('solvent', '—')} | "
                f"{cond.get('temperature_c', '—')} | {ytxt} | {backend}:{ystatus} |")
        L.append("")

        for s in route["steps"]:
            rc = s["reaction_class"]
            L.append(f"#### 단계 {s['step_no']}: {rc['name']}")
            L.append("")
            L.append(f"- 반응식: `{s['rxn_smiles']}`")
            if s.get("figure"):
                L.append(f"- 반응식 그림: `{s['figure']}`")
            if rc.get("evidence"):
                L.append("- 분류 근거:")
                for e in rc["evidence"]:
                    L.append(f"  - {e}")
            if rc.get("notes"):
                L.append(f"- 비고: {rc['notes']}")
            cs = s["conditions"]
            cdata = cs.get("data") or {}
            cond = cdata.get("conditions") or {}
            L.append(f"- 조건 예측 출처: {cs['backend']} (상태 {cs['status']})")
            if cs.get("error"):
                L.append(f"  - 사유: {cs['error']}")
            if cond.get("basis"):
                L.append(f"  - 조건 근거: {cond['basis']}")
            if cond.get("atmosphere"):
                L.append(f"  - 분위기: {cond['atmosphere']}")
            ys = s["yield"]
            ydata = ys.get("data") or {}
            L.append(f"- 산출율 예측 출처: {ys['backend']} (상태 {ys['status']})")
            if ydata.get("predicted_yield") is not None:
                L.append(f"  - 예측 수율: {ydata['predicted_yield']}% "
                         f"(원시 출력 {ydata.get('raw_output')})")
            if ys.get("error"):
                L.append(f"  - 사유: {ys['error']}")
            L.append("")

    L.append("## 3. 실행 환경 및 모델 가용성")
    L.append("")
    for k, v in result["meta"]["environment"].items():
        L.append(f"- {k}: {v}")
    L.append("")

    L.append("## 4. 실패 및 한계 기록")
    L.append("")
    if result["failures"]:
        for f in result["failures"]:
            L.append(f"- [{f['stage']}] {f['backend']} / {f['status']}: {f['error']}")
    else:
        L.append("- 기록된 실패 없음")
    L.append("")

    path = os.path.join(outdir, "summary.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    return path


# ---------------------------------------------------------------------------
# 메인
# ---------------------------------------------------------------------------

def run(name: str, smiles: str, outroot: str, n_routes: int = 3,
        config_file: str | None = None, time_limit: int | None = None,
        iteration_limit: int | None = None,
        max_transforms: int | None = None,
        route_file: str | None = None) -> dict:
    t0 = time.time()
    outdir = os.path.join(outroot, _slug(name))
    os.makedirs(outdir, exist_ok=True)

    props = chem.properties(smiles)
    # 보고서에서 캡션이 따로 붙으므로 그림 안에는 글자를 넣지 않는다
    fig = chem.draw_molecule(smiles, os.path.join(outdir, "target.png"),
                             legend="", width=620, height=480)

    result: dict = {
        "meta": {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "platform": platform.platform(),
            "python": platform.python_version(),
            "device": ("CPU (CUDA 비활성화)"
                       if os.environ.get("CUDA_VISIBLE_DEVICES", "") == "" else "GPU 허용"),
            "environment": adapters.probe_environment(),
        },
        "target": {
            "name": name,
            "properties": props,
            "figure": "target.png" if fig else None,
        },
        "stages": {},
        "routes": [],
        "failures": [],
    }

    if not props.get("valid"):
        result["failures"].append({
            "stage": "input", "backend": "rdkit", "status": "failed",
            "error": "SMILES를 파싱할 수 없습니다. 입력을 확인하세요.",
        })
        result["meta"]["total_runtime_s"] = round(time.time() - t0, 2)
        with open(os.path.join(outdir, "results.json"), "w", encoding="utf-8") as fh:
            json.dump(result, fh, ensure_ascii=False, indent=2)
        write_summary(result, outdir)
        return result

    if route_file:
        route_stage = route_from_file(route_file)
    else:
        route_stage = adapters.predict_route(smiles, n_routes=n_routes,
                                             config_file=config_file,
                                             time_limit=time_limit,
                                             iteration_limit=iteration_limit,
                                             max_transforms=max_transforms)
    result["stages"]["route"] = route_stage.to_dict()
    if route_stage.status != "ok":
        result["failures"].append({
            "stage": "route", "backend": route_stage.backend,
            "status": route_stage.status, "error": route_stage.error,
        })
    else:
        for route in route_stage.data["routes"]:
            route_dir = os.path.join(outdir, f"route_{route['route_id']}")
            analyzed = analyze_route(route, outdir, route_dir)
            result["routes"].append(analyzed)
            for s in analyzed["steps"]:
                for key in ("conditions", "yield"):
                    st = s[key]
                    if st["status"] in ("failed", "fallback"):
                        result["failures"].append({
                            "stage": f"{key} (경로 {route['route_id']} 단계 {s['step_no']})",
                            "backend": st["backend"], "status": st["status"],
                            "error": st["error"],
                        })

    result["meta"]["total_runtime_s"] = round(time.time() - t0, 2)

    with open(os.path.join(outdir, "results.json"), "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2)
    write_summary(result, outdir)
    return result


def main() -> None:
    ap = argparse.ArgumentParser(
        description="물질 정보를 입력받아 합성 경로·조건·산출율을 예측한다.")
    ap.add_argument("--name", help="물질 이름")
    ap.add_argument("--smiles", help="대상 물질 SMILES")
    ap.add_argument("--targets", help="여러 물질을 담은 JSON 파일 경로")
    ap.add_argument("--outdir", default="results", help="결과 저장 위치")
    ap.add_argument("--n-routes", type=int, default=3, help="분석할 경로 개수")
    ap.add_argument("--config", default=None, help="AiZynthFinder config.yml 경로")
    ap.add_argument("--allow-gpu", action="store_true",
                    help="GPU 사용 허용 (기본값은 CPU 전용)")
    ap.add_argument("--time-limit", type=int, default=None,
                    help="경로 탐색 제한 시간(초)")
    ap.add_argument("--iteration-limit", type=int, default=None,
                    help="경로 탐색 반복 횟수 상한")
    ap.add_argument("--max-transforms", type=int, default=None,
                    help="역합성 최대 단계 수")
    ap.add_argument("--route-file", default=None,
                    help="사람이 입력한 경로(JSON)를 분석. 지정하면 AI 탐색을 건너뛴다")
    args = ap.parse_args()

    jobs: list[tuple[str, str]] = []
    if args.targets:
        with open(args.targets, encoding="utf-8") as fh:
            for item in json.load(fh)["targets"]:
                jobs.append((item["name"], item["smiles"]))
    elif args.name and args.smiles:
        jobs.append((args.name, args.smiles))
    else:
        ap.error("--name 과 --smiles 를 함께 주거나, --targets 파일을 지정하세요.")

    for name, smiles in jobs:
        print(f"\n=== {name} ===", flush=True)
        res = run(name, smiles, args.outdir, args.n_routes, args.config,
                  args.time_limit, args.iteration_limit, args.max_transforms,
                  args.route_file)
        stage = res["stages"].get("route", {})
        print(f"경로 예측: {stage.get('backend')} / {stage.get('status')}")
        print(f"분석된 경로 수: {len(res['routes'])}, 기록된 문제: {len(res['failures'])}")
        print(f"결과: {os.path.join(args.outdir, _slug(name))}/summary.md")


if __name__ == "__main__":
    main()

"""
refresh_yields.py — 경로 재탐색 없이 산출율·조건·분류만 다시 계산한다.

합성 경로 탐색은 분자당 수 분이 걸리지만, 산출율 모델이나 반응 분류기를
고쳤을 때 경로 자체는 바뀌지 않는다. 이 스크립트는 이미 저장된
results.json 의 반응식을 그대로 재사용하여 분석 단계만 다시 수행한다.

    python refresh_yields.py --results results
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

import pipeline  # noqa: E402


def refresh(dirpath: str) -> dict | None:
    jpath = os.path.join(dirpath, "results.json")
    if not os.path.isfile(jpath):
        return None
    with open(jpath, encoding="utf-8") as fh:
        data = json.load(fh)
    if not data.get("routes"):
        return None

    new_routes = []
    for old in data["routes"]:
        route = {
            "route_id": old["route_id"],
            "n_steps": old["n_steps"],
            "starting_materials": old.get("starting_materials", []),
            "scores": old.get("scores", {}),
            "steps": [{
                "step_no": s["step_no"],
                "depth": 0,
                "product": s["product"],
                "reactants": s["reactants"],
                "rxn_smiles": s["rxn_smiles"],
                "metadata": s.get("template_metadata", {}),
            } for s in old["steps"]],
        }
        route_dir = os.path.join(dirpath, f"route_{old['route_id']}")
        new_routes.append(pipeline.analyze_route(route, dirpath, route_dir))

    data["routes"] = new_routes
    failures = [f for f in data.get("failures", []) if f.get("stage") == "route"]
    for r in new_routes:
        for s in r["steps"]:
            for key in ("conditions", "yield"):
                st = s[key]
                if st["status"] in ("failed", "fallback"):
                    failures.append({
                        "stage": f"{key} (경로 {r['route_id']} 단계 {s['step_no']})",
                        "backend": st["backend"], "status": st["status"],
                        "error": st["error"],
                    })
    data["failures"] = failures

    with open(jpath, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    pipeline.write_summary(data, dirpath)

    ok = sum(1 for r in new_routes for s in r["steps"] if s["yield"]["status"] == "ok")
    total = sum(len(r["steps"]) for r in new_routes)
    return {"dir": os.path.basename(dirpath), "routes": len(new_routes),
            "steps": total, "yield_ok": ok}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    args = ap.parse_args()
    root = os.path.abspath(args.results)
    for name in sorted(os.listdir(root)):
        d = os.path.join(root, name)
        if not os.path.isdir(d) or name.startswith("_"):
            continue
        res = refresh(d)
        if res:
            print(f"  {res['dir']:24s} 경로 {res['routes']}개 · 단계 {res['steps']}개 "
                  f"· 산출율 예측 성공 {res['yield_ok']}개")
        else:
            print(f"  {name:24s} 건너뜀 (경로 없음)")


if __name__ == "__main__":
    main()

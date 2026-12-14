"""
make_parrot_input.py — 예측된 경로의 반응들을 Parrot 입력 형식으로 추출한다.

Parrot은 `reactants>>product` 형태의 반응 SMILES를 한 줄에 하나씩 담은
txt 파일을 입력으로 받는다. 이 스크립트는 results/ 아래의 모든 경로에서
반응식을 모아 중복을 제거하고 그 형식으로 저장한다.

    python make_parrot_input.py --results results --out parrot_input.txt

같은 반응이 여러 경로에 나타나므로 중복 제거가 중요하다. 어떤 반응이
어느 물질·경로·단계에서 왔는지는 매핑 파일에 함께 기록하여, 예측 결과를
다시 각 단계에 붙일 수 있게 한다.
"""

from __future__ import annotations

import argparse
import json
import os


def collect(results_dir: str) -> tuple[list[str], list[dict]]:
    seen: dict[str, dict] = {}
    for name in sorted(os.listdir(results_dir)):
        p = os.path.join(results_dir, name, "results.json")
        if not os.path.isfile(p):
            continue
        with open(p, encoding="utf-8") as fh:
            data = json.load(fh)
        for route in data.get("routes", []):
            for step in route["steps"]:
                rxn = step["rxn_smiles"]
                entry = seen.setdefault(rxn, {"rxn_smiles": rxn, "occurrences": []})
                entry["occurrences"].append({
                    "target": name,
                    "route_id": route["route_id"],
                    "step_no": step["step_no"],
                    "reaction_class": step["reaction_class"]["name"],
                    "yield_model_domain": step["reaction_class"]["yield_model_domain"],
                })
    rxns = list(seen.keys())
    mapping = list(seen.values())
    return rxns, mapping


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    ap.add_argument("--out", default="parrot_input.txt")
    ap.add_argument("--map-out", default=None,
                    help="반응-단계 매핑 JSON 경로 (기본: <out>.map.json)")
    args = ap.parse_args()

    rxns, mapping = collect(os.path.abspath(args.results))

    os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        for r in rxns:
            fh.write(r + "\n")

    map_out = args.map_out or (args.out + ".map.json")
    with open(map_out, "w", encoding="utf-8") as fh:
        json.dump(mapping, fh, ensure_ascii=False, indent=2)

    n_occ = sum(len(m["occurrences"]) for m in mapping)
    print(f"반응 {len(rxns)}건 (전체 단계 {n_occ}건에서 중복 제거)")
    print(f"  입력 파일: {args.out}")
    print(f"  매핑 파일: {map_out}")


if __name__ == "__main__":
    main()

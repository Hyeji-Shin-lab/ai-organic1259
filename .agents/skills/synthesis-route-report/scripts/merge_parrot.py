"""
merge_parrot.py — Parrot 조건 예측 결과를 각 반응 단계에 연결한다.

Parrot 출력 CSV 는 반응 하나당 top-k 행이 이어지고, 두 번째 행부터는
rxn_smiles 칸이 비어 있다. 이를 앞의 값으로 채운 뒤, make_parrot_input.py 가
남긴 매핑 파일을 이용해 "어느 물질의 어느 경로 몇 단계" 인지 되붙인다.

결과는 results/_models/parrot_conditions.json 에 저장되고,
각 물질의 results.json 안 해당 단계에도 conditions_parrot 로 기록된다.

    python merge_parrot.py --csv results/_models/parrot_conditions.csv \
        --map parrot_input.txt.map.json --results results
"""

from __future__ import annotations

import argparse
import csv
import json
import os


def canon_key(rxn: str) -> str:
    """반응 SMILES 를 비교 가능한 표준형으로 바꾼다.

    Parrot 은 입력 반응을 자체적으로 정규화하여 출력하므로 원본 문자열과
    그대로 비교하면 대부분 어긋난다. 양쪽을 RDKit 표준형으로 바꾸고
    반응물 순서를 정렬하여 비교한다.
    """
    try:
        from rdkit import Chem, RDLogger
        RDLogger.DisableLog("rdApp.*")
    except ImportError:
        return rxn.strip()

    if ">>" in rxn:
        left, right = rxn.split(">>")[0], rxn.split(">>")[-1]
    else:
        parts = rxn.split(">")
        left, right = parts[0], parts[-1]

    def norm(block: str) -> str:
        outs = []
        for smi in block.split("."):
            smi = smi.strip()
            if not smi:
                continue
            m = Chem.MolFromSmiles(smi)
            outs.append(Chem.MolToSmiles(m) if m else smi)
        return ".".join(sorted(outs))

    return norm(left) + ">>" + norm(right)


def read_predictions(csv_path: str, top_n: int = 3) -> dict[str, list[dict]]:
    """반응 SMILES -> 상위 n개 조건 목록."""
    out: dict[str, list[dict]] = {}
    current = None
    with open(csv_path, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            rxn = (row.get("rxn_smiles") or "").strip()
            if rxn:
                current = rxn
                out.setdefault(current, [])
            if current is None:
                continue
            if len(out[current]) >= top_n:
                continue

            def clean(key):
                v = (row.get(key) or "").strip()
                return v or None

            entry = {
                "rank": (row.get("top-k") or "").strip(),
                "catalyst": clean("catalyst1"),
                "solvent1": clean("solvent1"),
                "solvent2": clean("solvent2"),
                "reagent1": clean("reagent1"),
                "reagent2": clean("reagent2"),
                "score": float(row["scores"]) if row.get("scores") else None,
            }
            if row.get("temperatures"):
                try:
                    entry["temperature_c"] = round(float(row["temperatures"]), 1)
                except ValueError:
                    pass
            out[current].append(entry)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--map", required=True)
    ap.add_argument("--results", default="results")
    ap.add_argument("--top", type=int, default=3)
    args = ap.parse_args()

    preds = read_predictions(os.path.abspath(args.csv), args.top)
    with open(os.path.abspath(args.map), encoding="utf-8") as fh:
        mapping = json.load(fh)

    # Parrot 출력은 정규화된 형태이므로 양쪽을 표준형으로 맞춰 대조한다
    preds_canon = {canon_key(k): v for k, v in preds.items()}

    def lookup(rxn: str):
        return preds.get(rxn) or preds_canon.get(canon_key(rxn))

    rxn_to_steps = {m["rxn_smiles"]: m["occurrences"] for m in mapping}

    linked = []
    matched = 0
    for rxn, occurrences in rxn_to_steps.items():
        conds = lookup(rxn)
        if not conds:
            continue
        matched += 1
        linked.append({"rxn_smiles": rxn, "conditions": conds,
                       "occurrences": occurrences})

    results_dir = os.path.abspath(args.results)
    out_path = os.path.join(results_dir, "_models", "parrot_conditions.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump({"n_reactions": len(rxn_to_steps), "n_matched": matched,
                   "source": "Parrot (USPTO-Condition 학습 모델)",
                   "results": linked}, fh, ensure_ascii=False, indent=2)

    # 각 물질의 results.json 에도 반영
    updated = 0
    for name in sorted(os.listdir(results_dir)):
        p = os.path.join(results_dir, name, "results.json")
        if not os.path.isfile(p):
            continue
        with open(p, encoding="utf-8") as fh:
            data = json.load(fh)
        changed = False
        for route in data.get("routes", []):
            for step in route["steps"]:
                conds = lookup(step["rxn_smiles"])
                if conds:
                    step["conditions_parrot"] = conds
                    changed = True
                    updated += 1
        if changed:
            with open(p, "w", encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False, indent=2)

    print(f"Parrot 예측이 있는 반응: {matched}/{len(rxn_to_steps)}")
    print(f"조건이 연결된 단계: {updated}개")
    print(f"저장: {out_path}")
    print()
    for item in linked[:4]:
        occ = item["occurrences"][0]
        print(f"  {occ['target']} 경로{occ['route_id']} 단계{occ['step_no']} "
              f"[{occ['reaction_class']}]")
        for c in item["conditions"][:2]:
            parts = [f"촉매 {c['catalyst']}" if c["catalyst"] else None,
                     f"용매 {c['solvent1']}" if c["solvent1"] else None,
                     f"시약 {c['reagent1']}" if c["reagent1"] else None]
            parts = [x for x in parts if x]
            print(f"      {c['rank']}: " + ", ".join(parts)
                  + f"  (점수 {c['score']})")


if __name__ == "__main__":
    main()

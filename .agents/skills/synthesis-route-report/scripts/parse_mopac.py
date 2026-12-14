"""
parse_mopac.py — MOPAC 출력에서 전자 구조 지표를 뽑아 예측 수율과 연결한다.

뽑는 값
-------
  * 생성 엔탈피 (FINAL HEAT OF FORMATION)
  * HOMO / LUMO 에너지와 그 간격
  * 원자별 부분 전하 (NET ATOMIC CHARGES)
  * 반응 자리 탄소의 부분 전하

왜 반응 자리인가
----------------
C-N 커플링과 Suzuki 커플링은 모두 아릴 할라이드의 탄소가 공격받는 자리다.
그 탄소의 부분 전하가 양일수록 친전자성이 크고, LUMO 가 낮을수록 친핵체의
공격을 받기 쉽다. 데이터 기반 수율 예측과 나란히 놓으면 "왜 그 수율인가"를
전자 구조로 설명할 수 있다.

MOPAC 입력은 RDKit 원자 순서 그대로 썼으므로, 출력의 원자 번호 i 는
RDKit 분자의 원자 인덱스 i-1 과 일치한다. 이를 이용해 반응 자리를 찾는다.

    python parse_mopac.py --mopac mopac --out results/_models/mopac_analysis.json
"""

from __future__ import annotations

import argparse
import json
import os
import re

HOF_RE = re.compile(r"FINAL HEAT OF FORMATION\s*=\s*(-?\d+\.\d+)\s*KCAL/MOL")
HL_RE = re.compile(r"HOMO LUMO ENERGIES \(EV\)\s*=\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)")
CHARGE_HDR = "NET ATOMIC CHARGES AND DIPOLE CONTRIBUTIONS"


def parse_out(path: str) -> dict:
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()

    res: dict = {"file": os.path.basename(path)}

    m = HOF_RE.search(text)
    if m:
        res["heat_of_formation_kcal"] = float(m.group(1))

    m = HL_RE.search(text)
    if m:
        homo, lumo = float(m.group(1)), float(m.group(2))
        res["homo_ev"] = homo
        res["lumo_ev"] = lumo
        res["gap_ev"] = round(lumo - homo, 3)

    # 원자별 전하표 파싱
    charges: list[dict] = []
    idx = text.find(CHARGE_HDR)
    if idx >= 0:
        for line in text[idx:].splitlines()[2:]:
            parts = line.split()
            if len(parts) < 3:
                if charges:
                    break
                continue
            try:
                num = int(parts[0])
                sym = parts[1]
                q = float(parts[2])
            except ValueError:
                if charges:
                    break
                continue
            charges.append({"index": num, "symbol": sym, "charge": q})
    if charges:
        res["charges"] = charges
        res["n_atoms_parsed"] = len(charges)

    res["normal_termination"] = "JOB ENDED NORMALLY" in text
    return res


def reaction_site(smiles: str) -> dict | None:
    """아릴 할라이드의 할로젠 결합 탄소를 찾아 그 인덱스를 돌려준다."""
    try:
        from rdkit import Chem, RDLogger
        RDLogger.DisableLog("rdApp.*")
    except ImportError:
        return None

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    mol = Chem.AddHs(mol)      # MOPAC 입력과 같은 원자 순서

    best = None
    for atom in mol.GetAtoms():
        if atom.GetSymbol() not in ("Cl", "Br", "I"):
            continue
        nbrs = atom.GetNeighbors()
        if not nbrs:
            continue
        c = nbrs[0]
        if c.GetIsAromatic() and c.GetSymbol() == "C":
            best = {"carbon_index": c.GetIdx(), "halogen": atom.GetSymbol(),
                    "halogen_index": atom.GetIdx()}
            break
    return best


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mopac", default="mopac")
    ap.add_argument("--out", default=os.path.join("results", "_models",
                                                  "mopac_analysis.json"))
    args = ap.parse_args()

    mdir = os.path.abspath(args.mopac)
    index_path = os.path.join(mdir, "index.json")
    index = []
    if os.path.isfile(index_path):
        with open(index_path, encoding="utf-8") as fh:
            index = json.load(fh)
    by_file = {it["file"].replace(".mop", ".out"): it for it in index}

    records = []
    for fn in sorted(os.listdir(mdir)):
        if not fn.endswith(".out"):
            continue
        res = parse_out(os.path.join(mdir, fn))
        meta = by_file.get(fn, {})
        res["smiles"] = meta.get("smiles")
        res["roles"] = meta.get("roles")
        res["reaction_class"] = meta.get("reaction_class")
        res["predicted_yield"] = meta.get("predicted_yield")
        res["steps"] = meta.get("steps")

        site = reaction_site(res["smiles"]) if res.get("smiles") else None
        if site and res.get("charges"):
            # MOPAC 출력의 원자 번호는 1부터, RDKit 인덱스는 0부터
            target = site["carbon_index"] + 1
            hit = next((c for c in res["charges"] if c["index"] == target), None)
            if hit:
                res["reaction_site"] = {
                    "halogen": site["halogen"],
                    "carbon_atom_number": target,
                    "carbon_symbol": hit["symbol"],
                    "carbon_charge": hit["charge"],
                }

        if res.get("charges"):
            qs = [c["charge"] for c in res["charges"]]
            res["charge_range"] = {"min": round(min(qs), 4),
                                   "max": round(max(qs), 4)}
            del res["charges"]        # 요약 파일이 너무 커지지 않도록 제거
        records.append(res)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump({"n": len(records), "records": records}, fh,
                  ensure_ascii=False, indent=2)

    print(f"{'파일':12s} {'원자':>4s} {'ΔHf(kcal)':>11s} {'HOMO':>8s} "
          f"{'LUMO':>8s} {'간격':>7s} {'반응자리전하':>12s} {'예측수율':>8s}")
    print("-" * 80)
    for r in records:
        site = r.get("reaction_site")
        print(f"{r['file']:12s} {r.get('n_atoms_parsed', 0):4d} "
              f"{r.get('heat_of_formation_kcal', float('nan')):11.2f} "
              f"{r.get('homo_ev', float('nan')):8.3f} "
              f"{r.get('lumo_ev', float('nan')):8.3f} "
              f"{r.get('gap_ev', float('nan')):7.3f} "
              f"{(site['carbon_charge'] if site else float('nan')):12.4f} "
              f"{(r['predicted_yield'] if r.get('predicted_yield') is not None else float('nan')):8.1f}")

    print()
    print(f"저장: {args.out}")

    sites = [r for r in records if r.get("reaction_site")]
    if sites:
        print()
        print("=== 반응 자리가 확인된 분자 (아릴 할라이드) ===")
        for r in sites:
            s = r["reaction_site"]
            print(f"  {r['file']}: {s['halogen']} 결합 탄소 "
                  f"#{s['carbon_atom_number']} 전하 {s['carbon_charge']:+.4f}, "
                  f"LUMO {r.get('lumo_ev')} eV")


if __name__ == "__main__":
    main()

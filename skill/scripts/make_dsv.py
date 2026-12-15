"""
make_dsv.py — 반응 자리 접근성의 3차원 분석 자료를 만든다.

목적
----
MOPAC 계산으로 반응 자리가 **전자적으로** 공격받기 쉬운지는 확인하였다
(부분 전하, LUMO). 그러나 전자적으로 유리해도 주변 치환기가 입체적으로
가로막으면 반응은 진행되지 않는다. 이 스크립트는 그 **입체적 접근성**을
정량화하고, Discovery Studio Visualizer 로 열어볼 수 있는 구조 파일을 만든다.

하는 일
-------
1. MOPAC 이 PM7 로 최적화한 좌표를 .arc 파일에서 읽어온다
   (RDKit 추정 구조가 아니라 양자 계산으로 다듬어진 구조를 쓴다)
2. 그 좌표로 다음 형식의 파일을 생성한다
   - .pdb  : Discovery Studio Visualizer 에서 바로 열림
   - .sdf  : 결합 정보가 포함된 형식
3. 반응 자리(아릴 할라이드의 할로젠 결합 탄소)에 대해 다음을 계산한다
   - 용매 접근 가능 표면적(SASA): 그 원자가 바깥으로 얼마나 드러나 있는가
   - 반경 4 Å / 6 Å 안의 무거운 원자 수: 주변이 얼마나 붐비는가
   - 가장 가까운 이웃까지의 거리
4. 예측 수율·부분 전하와 함께 표로 정리한다

    python make_dsv.py --mopac mopac --outdir dsv
"""

from __future__ import annotations

import argparse
import json
import os

from rdkit import Chem, RDLogger
from rdkit.Chem import AllChem, rdFreeSASA
from rdkit.Geometry import Point3D

RDLogger.DisableLog("rdApp.*")


def read_arc_coords(path: str) -> list[tuple[str, float, float, float]]:
    """MOPAC .arc 파일의 최적화된 최종 좌표를 읽는다.

    좌표부는 '원소 x +1 y +1 z +1' 형태의 줄로 이어진다.
    """
    coords: list[tuple[str, float, float, float]] = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            parts = line.split()
            if len(parts) < 7:
                continue
            sym = parts[0]
            if not sym.isalpha() or len(sym) > 2:
                continue
            try:
                x = float(parts[1]); y = float(parts[3]); z = float(parts[5])
            except (ValueError, IndexError):
                continue
            if parts[2].lstrip("+-").isdigit() and parts[4].lstrip("+-").isdigit():
                coords.append((sym, x, y, z))
    return coords


def build_mol(smiles: str, coords) -> Chem.Mol | None:
    """SMILES 로 분자를 만들고 MOPAC 좌표를 입혀 3차원 구조를 완성한다.

    MOPAC 입력을 RDKit 원자 순서로 썼으므로 좌표 순서가 그대로 대응된다.
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    mol = Chem.AddHs(mol)
    if mol.GetNumAtoms() != len(coords):
        return None
    conf = Chem.Conformer(mol.GetNumAtoms())
    for i, (sym, x, y, z) in enumerate(coords):
        if mol.GetAtomWithIdx(i).GetSymbol() != sym:
            return None                      # 순서가 어긋나면 포기한다
        conf.SetAtomPosition(i, Point3D(x, y, z))
    mol.RemoveAllConformers()
    mol.AddConformer(conf, assignId=True)
    return mol


def load_step_reactions(results_dir: str) -> dict[str, str]:
    """'<물질>_r<경로>_s<단계>' 태그 -> 반응 SMILES 사전."""
    out: dict[str, str] = {}
    if not os.path.isdir(results_dir):
        return out
    for name in sorted(os.listdir(results_dir)):
        p = os.path.join(results_dir, name, "results.json")
        if not os.path.isfile(p):
            continue
        with open(p, encoding="utf-8") as fh:
            data = json.load(fh)
        for route in data.get("routes", []):
            for step in route["steps"]:
                tag = f"{name}_r{route['route_id']}_s{step['step_no']}"
                out[tag] = step["rxn_smiles"]
    return out


def _count_pattern(smiles: str, smarts: str) -> int:
    m = Chem.MolFromSmiles(smiles)
    q = Chem.MolFromSmarts(smarts)
    if m is None or q is None:
        return 0
    return len(m.GetSubstructMatches(q))


def reaction_site(mol: Chem.Mol, rxn_smiles: str | None = None) -> dict | None:
    """이 분자에서 **실제로 반응하는 자리**를 찾는다.

    단순히 할로젠이 붙은 아릴 탄소를 고르면 안 된다. 분자 골격에 구경꾼으로
    붙어 있는 할로젠(예: 로사르탄 전구체 이미다졸 고리의 염소)을 반응 자리로
    오인하게 된다. 다음 순서로 판정한다.

      1. 붕소가 결합한 탄소가 있으면 그 자리 (Suzuki 커플링의 친핵체 쪽)
      2. 할로젠이 결합한 아릴 탄소 중, 그 할로젠이 **생성물에서 실제로
         소비되는** 경우만 반응 자리로 인정
      3. 반응식을 알 수 없으면 판정하지 않는다
    """
    # 1) 붕소 결합 탄소
    for atom in mol.GetAtoms():
        if atom.GetSymbol() != "B":
            continue
        for nb in atom.GetNeighbors():
            if nb.GetSymbol() == "C":
                return {"carbon_index": nb.GetIdx(), "label": "C-B",
                        "partner": "B", "partner_index": atom.GetIdx(),
                        "role": "붕소 친핵체 (Suzuki 커플링)"}

    if not rxn_smiles:
        return None

    left = rxn_smiles.split(">>")[0]
    right = rxn_smiles.split(">>")[-1].split(".")[0]

    # 2) 소비되는 할로젠만 인정
    for sym in ("Cl", "Br", "I", "F"):
        smarts = f"[c][{sym}]"
        before = sum(_count_pattern(s, smarts) for s in left.split(".") if s)
        after = _count_pattern(right, smarts)
        if before - after <= 0:
            continue
        for atom in mol.GetAtoms():
            if atom.GetSymbol() != sym:
                continue
            nbrs = atom.GetNeighbors()
            if not nbrs:
                continue
            c = nbrs[0]
            if c.GetIsAromatic() and c.GetSymbol() == "C":
                return {"carbon_index": c.GetIdx(), "label": f"C-{sym}",
                        "partner": sym, "partner_index": atom.GetIdx(),
                        "role": "친전자체 (할로젠 이탈)"}
    return None


def accessibility(mol: Chem.Mol, site: dict) -> dict:
    """반응 자리의 입체적 접근성을 수치로 계산한다."""
    conf = mol.GetConformer()
    ci = site["carbon_index"]
    hi = site["partner_index"]
    p0 = conf.GetAtomPosition(ci)

    # 원자별 용매 접근 가능 표면적
    radii = rdFreeSASA.classifyAtoms(mol)
    try:
        rdFreeSASA.CalcSASA(mol, radii)
        sasa_c = float(mol.GetAtomWithIdx(ci).GetProp("SASA"))
        sasa_x = float(mol.GetAtomWithIdx(hi).GetProp("SASA"))
    except Exception:
        sasa_c = sasa_x = float("nan")

    near4 = near6 = 0
    nearest = None
    for atom in mol.GetAtoms():
        idx = atom.GetIdx()
        if idx in (ci, hi) or atom.GetSymbol() == "H":
            continue
        p = conf.GetAtomPosition(idx)
        d = ((p.x - p0.x) ** 2 + (p.y - p0.y) ** 2 + (p.z - p0.z) ** 2) ** 0.5
        # 결합으로 직접 이어진 원자는 '장애물'이 아니라 반응 자리의 일부다
        if mol.GetBondBetweenAtoms(ci, idx) is not None:
            continue
        if d <= 4.0:
            near4 += 1
        if d <= 6.0:
            near6 += 1
        if nearest is None or d < nearest:
            nearest = d

    return {
        "sasa_reaction_carbon": round(sasa_c, 3),
        "sasa_leaving_group": round(sasa_x, 3),
        "heavy_atoms_within_4A": near4,
        "heavy_atoms_within_6A": near6,
        "nearest_nonbonded_heavy_A": round(nearest, 3) if nearest else None,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mopac", default="mopac")
    ap.add_argument("--results", default="results")
    ap.add_argument("--outdir", default="dsv")
    ap.add_argument("--out-json", default=os.path.join("results", "_models",
                                                       "dsv_accessibility.json"))
    args = ap.parse_args()

    mdir = os.path.abspath(args.mopac)
    outdir = os.path.abspath(args.outdir)
    os.makedirs(outdir, exist_ok=True)

    with open(os.path.join(mdir, "index.json"), encoding="utf-8") as fh:
        index = json.load(fh)
    step_rxn = load_step_reactions(os.path.abspath(args.results))

    records = []
    print(f"{'파일':12s} {'원자':>4s} {'좌표':>6s} {'반응자리':>8s} "
          f"{'SASA(Å²)':>9s} {'4Å내':>5s} {'6Å내':>5s} {'예측수율':>8s}")
    print("-" * 72)

    for item in index:
        base = item["file"].replace(".mop", "")
        arc = os.path.join(mdir, base + ".arc")
        if not os.path.isfile(arc):
            continue
        coords = read_arc_coords(arc)
        mol = build_mol(item["smiles"], coords)
        if mol is None:
            print(f"{base:12s} 구조 구성 실패 (좌표 {len(coords)}개)")
            continue

        # Discovery Studio Visualizer 용 파일
        pdb_path = os.path.join(outdir, base + ".pdb")
        sdf_path = os.path.join(outdir, base + ".sdf")
        Chem.MolToPDBFile(mol, pdb_path)
        w = Chem.SDWriter(sdf_path)
        mol.SetProp("_Name", f"{base} {'/'.join(item.get('roles', []))}")
        mol.SetProp("SMILES", item["smiles"])
        if item.get("predicted_yield") is not None:
            mol.SetProp("predicted_yield", str(item["predicted_yield"]))
        w.write(mol)
        w.close()

        rxn = None
        for tag in (item.get("steps") or []):
            if tag in step_rxn:
                rxn = step_rxn[tag]
                break
        site = reaction_site(mol, rxn)
        rec = {
            "file": base,
            "smiles": item["smiles"],
            "roles": item.get("roles"),
            "reaction_class": item.get("reaction_class"),
            "predicted_yield": item.get("predicted_yield"),
            "n_atoms": mol.GetNumAtoms(),
            "pdb": os.path.relpath(pdb_path, os.getcwd()).replace("\\", "/"),
            "sdf": os.path.relpath(sdf_path, os.getcwd()).replace("\\", "/"),
        }
        if site:
            rec["reaction_site"] = {
                "label": site["label"],
                "role": site["role"],
                "carbon_atom_number": site["carbon_index"] + 1,
            }
            rec["accessibility"] = accessibility(mol, site)

        records.append(rec)
        acc = rec.get("accessibility")
        print(f"{base:12s} {mol.GetNumAtoms():4d} {len(coords):6d} "
              f"{(site['label'] if site else '—'):>8s} "
              f"{(acc['sasa_reaction_carbon'] if acc else float('nan')):9.2f} "
              f"{(acc['heavy_atoms_within_4A'] if acc else 0):5d} "
              f"{(acc['heavy_atoms_within_6A'] if acc else 0):5d} "
              f"{(item['predicted_yield'] if item.get('predicted_yield') is not None else float('nan')):8.1f}")

    out_json = os.path.abspath(args.out_json)
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump({"n": len(records),
                   "note": "좌표는 MOPAC PM7 최적화 구조. SASA 는 원자별 용매 접근 가능 표면적.",
                   "records": records}, fh, ensure_ascii=False, indent=2)

    print()
    print(f"구조 파일 {len(records) * 2}개 생성: {outdir}")
    print(f"접근성 수치 저장: {out_json}")
    print()
    print("Discovery Studio Visualizer 에서 dsv 폴더의 .pdb 또는 .sdf 를 연다.")


if __name__ == "__main__":
    main()

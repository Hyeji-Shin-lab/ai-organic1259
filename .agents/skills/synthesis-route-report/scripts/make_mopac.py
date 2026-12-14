"""
make_mopac.py — 반응 단계의 분자들에 대해 MOPAC 입력(.mop)을 생성한다.

목적
----
합성 경로 예측·수율 예측은 데이터 기반 모델의 결과다. 여기에 반(半)경험적
양자 계산(PM7)을 더하면, 왜 그 단계가 잘 되는지 또는 어려운지를 전자 구조로
설명할 수 있다. 특히 C-N 커플링과 Suzuki 커플링에서는

  * 아릴 할라이드 탄소의 부분 전하 -> 친전자성의 척도
  * LUMO 에너지                   -> 친핵체 공격 받기 쉬운 정도
  * HOMO-LUMO 간격                -> 반응성 일반 지표

가 핵심 지표다. 예측 수율과 나란히 놓으면 해석이 가능해진다.

생성 절차
---------
1. results.json 에서 산출율 예측이 수행된 단계(=학습 도메인 내부)를 고른다
2. 그 단계의 반응물과 생성물 SMILES 를 모은다
3. RDKit 으로 3차원 좌표를 만들고 MMFF 로 사전 최적화한다
4. PM7 입력 파일(.mop)을 쓴다

    python make_mopac.py --results results --outdir mopac --max-atoms 60
"""

from __future__ import annotations

import argparse
import json
import os

from rdkit import Chem, RDLogger
from rdkit.Chem import AllChem

RDLogger.DisableLog("rdApp.*")


def build_3d(smiles: str, seed: int = 0xF00D):
    """SMILES -> 수소 포함 3차원 구조 (MMFF 사전 최적화)."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    mol = Chem.AddHs(mol)
    params = AllChem.ETKDGv3()
    params.randomSeed = seed
    if AllChem.EmbedMolecule(mol, params) != 0:
        # 좌표 생성 실패 시 무작위 좌표로 재시도
        params.useRandomCoords = True
        if AllChem.EmbedMolecule(mol, params) != 0:
            return None
    try:
        AllChem.MMFFOptimizeMolecule(mol, maxIters=2000)
    except Exception:
        pass
    return mol


def write_mop(mol, path: str, title: str, keywords: str) -> int:
    """MOPAC 입력 파일을 쓴다. 반환값은 원자 수."""
    conf = mol.GetConformer()
    lines = [keywords, title, ""]
    for atom in mol.GetAtoms():
        p = conf.GetAtomPosition(atom.GetIdx())
        # 좌표 뒤의 1 은 그 자유도를 최적화하라는 뜻이다
        lines.append(f"{atom.GetSymbol():2s} {p.x:12.6f} 1 {p.y:12.6f} 1 "
                     f"{p.z:12.6f} 1")
    lines.append("")
    with open(path, "w", encoding="ascii", errors="replace") as fh:
        fh.write("\n".join(lines))
    return mol.GetNumAtoms()


def collect_molecules(results_dir: str) -> list[dict]:
    """산출율 예측이 수행된 단계의 반응물·생성물을 모은다."""
    out: dict[str, dict] = {}
    for name in sorted(os.listdir(results_dir)):
        p = os.path.join(results_dir, name, "results.json")
        if not os.path.isfile(p):
            continue
        with open(p, encoding="utf-8") as fh:
            data = json.load(fh)
        for route in data.get("routes", []):
            for step in route["steps"]:
                if step["yield"]["status"] != "ok":
                    continue
                yd = step["yield"].get("data") or {}
                tag = (f"{name}_r{route['route_id']}_s{step['step_no']}")
                for role, smi in (
                        *[("reactant", s) for s in step["reactants"]],
                        ("product", step["product"])):
                    entry = out.setdefault(smi, {
                        "smiles": smi, "roles": set(), "steps": [],
                        "predicted_yield": yd.get("predicted_yield"),
                        "reaction_class": step["reaction_class"]["name"],
                    })
                    entry["roles"].add(role)
                    entry["steps"].append(tag)
    for v in out.values():
        v["roles"] = sorted(v["roles"])
    return list(out.values())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    ap.add_argument("--outdir", default="mopac")
    ap.add_argument("--max-atoms", type=int, default=70,
                    help="이 수를 넘으면 구조 최적화 대신 1SCF 단일점 계산")
    ap.add_argument("--limit", type=int, default=12, help="최대 분자 수")
    args = ap.parse_args()

    results_dir = os.path.abspath(args.results)
    outdir = os.path.abspath(args.outdir)
    os.makedirs(outdir, exist_ok=True)

    mols = collect_molecules(results_dir)
    # 작은 분자부터 처리하여 계산 시간을 예측 가능하게 한다
    mols.sort(key=lambda m: len(m["smiles"]))
    mols = mols[:args.limit]

    index = []
    print(f"대상 분자 {len(mols)}개\n")
    for i, item in enumerate(mols, start=1):
        smi = item["smiles"]
        mol = build_3d(smi)
        if mol is None:
            print(f"  [{i:2d}] 3차원 구조 생성 실패: {smi[:50]}")
            continue
        n_atoms = mol.GetNumAtoms()
        charge = Chem.GetFormalCharge(mol)

        # 주의: MOPAC 의 CHARGES 키워드는 부분 전하를 출력하는 것이 아니라
        # 전하 상태만 확인하고 즉시 종료시킨다. Mulliken 전하는 MULLIK 을 쓴다.
        if n_atoms > args.max_atoms:
            kw = f"PM7 1SCF MULLIK BONDS CHARGE={charge}"
            mode = "단일점"
        else:
            kw = f"PM7 MULLIK BONDS GNORM=2.0 CHARGE={charge}"
            mode = "구조 최적화"

        base = f"mol_{i:02d}"
        path = os.path.join(outdir, base + ".mop")
        title = f"{base} | {'/'.join(item['roles'])} | atoms={n_atoms} charge={charge}"
        write_mop(mol, path, title, kw)

        index.append({
            "file": base + ".mop",
            "smiles": smi,
            "roles": item["roles"],
            "steps": item["steps"],
            "n_atoms": n_atoms,
            "charge": charge,
            "mode": mode,
            "reaction_class": item["reaction_class"],
            "predicted_yield": item["predicted_yield"],
        })
        print(f"  [{i:2d}] {base}.mop  원자 {n_atoms:3d}  전하 {charge:+d}  "
              f"{mode}  {'/'.join(item['roles'])}")

    with open(os.path.join(outdir, "index.json"), "w", encoding="utf-8") as fh:
        json.dump(index, fh, ensure_ascii=False, indent=2)

    print(f"\n입력 파일 {len(index)}개 생성: {outdir}")
    print("index.json 에 각 파일의 분자·역할·예측 수율이 기록되었다.")


if __name__ == "__main__":
    main()

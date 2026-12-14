"""
chem.py — 구조 처리 · 이미지 렌더링 · 반응 유형 분류

이 모듈은 외부 예측 모델(AiZynthFinder / Parrot / rxn_yields)에 의존하지 않는다.
RDKit만 있으면 동작하므로, 예측 모델 설치가 실패해도 보고서의 구조 이미지와
반응 분류 결과는 항상 생성된다. (재현성 확보 목적)

핵심 기능
  1. SMILES 검증 및 물성 계산
  2. 구조 이미지(PNG/SVG) 렌더링  -> 보고서 가독성 점수용
  3. 반응 유형 자동 분류          -> 산출율 모델 적용 가능 여부 판정
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field, asdict
from typing import Iterable

from rdkit import Chem, RDLogger
from rdkit.Chem import AllChem, Descriptors, Draw, rdMolDescriptors
from rdkit.Chem.Draw import rdMolDraw2D

RDLogger.DisableLog("rdApp.*")


# ---------------------------------------------------------------------------
# 1. 분자 기본 처리
# ---------------------------------------------------------------------------

def parse(smiles: str):
    """SMILES -> Mol. 실패하면 None."""
    if not smiles:
        return None
    return Chem.MolFromSmiles(smiles.strip())


def canonical(smiles: str) -> str | None:
    m = parse(smiles)
    return Chem.MolToSmiles(m) if m else None


def properties(smiles: str) -> dict:
    """보고서 '대상 물질' 절에 쓸 기본 물성."""
    m = parse(smiles)
    if m is None:
        return {"smiles": smiles, "valid": False}
    return {
        "smiles": Chem.MolToSmiles(m),
        "valid": True,
        "formula": rdMolDescriptors.CalcMolFormula(m),
        "mw": round(Descriptors.MolWt(m), 2),
        "logp": round(Descriptors.MolLogP(m), 2),
        "tpsa": round(Descriptors.TPSA(m), 2),
        "hbd": rdMolDescriptors.CalcNumHBD(m),
        "hba": rdMolDescriptors.CalcNumHBA(m),
        "rotatable_bonds": rdMolDescriptors.CalcNumRotatableBonds(m),
        "rings": rdMolDescriptors.CalcNumRings(m),
        "aromatic_rings": rdMolDescriptors.CalcNumAromaticRings(m),
        "stereocenters": len(Chem.FindMolChiralCenters(m, includeUnassigned=True,
                                                       useLegacyImplementation=False)),
        "heavy_atoms": m.GetNumHeavyAtoms(),
    }


# ---------------------------------------------------------------------------
# 2. 구조 이미지 렌더링 (보고서 가독성 30점 대응)
# ---------------------------------------------------------------------------

def draw_molecule(smiles: str, out_path: str, legend: str = "",
                  width: int = 500, height: int = 400) -> str | None:
    """단일 분자 구조를 PNG로 저장."""
    m = parse(smiles)
    if m is None:
        return None
    AllChem.Compute2DCoords(m)
    drawer = rdMolDraw2D.MolDraw2DCairo(width, height)
    opts = drawer.drawOptions()
    opts.addStereoAnnotation = True
    opts.legendFontSize = 18
    rdMolDraw2D.PrepareAndDrawMolecule(drawer, m, legend=legend)
    drawer.FinishDrawing()
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(drawer.GetDrawingText())
    return out_path


def draw_grid(smiles_list: Iterable[str], out_path: str,
              legends: Iterable[str] | None = None,
              mols_per_row: int = 3, sub_size=(360, 300)) -> str | None:
    """여러 분자를 격자 이미지 한 장으로. (중간체 모음 그림용)"""
    mols, labels = [], []
    legends = list(legends) if legends else []
    for i, smi in enumerate(smiles_list):
        m = parse(smi)
        if m is None:
            continue
        AllChem.Compute2DCoords(m)
        mols.append(m)
        labels.append(legends[i] if i < len(legends) else "")
    if not mols:
        return None
    img = Draw.MolsToGridImage(mols, molsPerRow=mols_per_row, subImgSize=sub_size,
                               legends=labels, useSVG=False, returnPNG=False)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    img.save(out_path)
    return out_path


def draw_reaction(rxn_smiles: str, out_path: str,
                  width: int = 1100, height: int = 320) -> str | None:
    """반응식(reactants>>product)을 화살표 포함 한 장의 그림으로 저장."""
    try:
        rxn = AllChem.ReactionFromSmarts(rxn_smiles, useSmiles=True)
        if rxn is None:
            return None
        drawer = rdMolDraw2D.MolDraw2DCairo(width, height)
        drawer.DrawReaction(rxn)
        drawer.FinishDrawing()
        os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
        with open(out_path, "wb") as fh:
            fh.write(drawer.GetDrawingText())
        return out_path
    except Exception:
        return None


# ---------------------------------------------------------------------------
# 3. 반응 유형 분류기
# ---------------------------------------------------------------------------
# 산출율 모델(rxn_yields / Yield-BERT)은 Buchwald-Hartwig 아민화와
# Suzuki-Miyaura 커플링 HTE 데이터로 학습되었다. 따라서 어떤 단계가
# 이 두 반응에 해당하는지 판정해야 예측값에 신뢰도를 부여할 수 있다.
#
# 분류는 '생성물에서 새로 만들어진 결합'이 아니라, 반응물 조합의 작용기
# 패턴으로 판정한다(템플릿 기반 역합성 출력에는 원자 매핑이 없는 경우가
# 많기 때문). 각 판정에는 근거(evidence)를 남겨 보고서에서 검증 가능하게 한다.

SMARTS = {
    # 붕소 친핵체: 보론산 / 보론산 에스터 / 트리플루오로보레이트 / 피나콜 보로네이트
    "aryl_boron": "[c][B]",
    "boronic_acid": "[c][B]([OX2H1])[OX2H1]",
    "boronate_ester": "[c][B]1[OX2][#6][#6][OX2]1",
    "trifluoroborate": "[c][B-]([F])([F])[F]",
    # 할로젠화 아릴 / 헤테로아릴 (+ 트리플레이트)
    "aryl_halide": "[c][F,Cl,Br,I]",
    "aryl_bromide_iodide": "[c][Br,I]",
    "aryl_triflate": "[c][OX2][SX4](=O)(=O)C(F)(F)F",
    # 질소 친핵체
    "primary_amine": "[NX3;H2;!$(NC=O);!$(N[a])]",
    "secondary_amine": "[NX3;H1;!$(NC=O);!$(N[a])]",
    "aryl_amine_NH": "[NX3;H1,H2][a]",
    "amide_NH": "[NX3;H1,H2][CX3]=[OX1]",
    "azole_NH": "[nX3;H1]",
    # 카보닐
    "carboxylic_acid": "[CX3](=O)[OX2H1]",
    "acid_chloride": "[CX3](=O)[Cl]",
    "ester": "[CX3](=O)[OX2][#6]",
    "aldehyde": "[CX3H1](=O)[#6]",
    "ketone": "[#6][CX3](=O)[#6]",
    "amide": "[CX3](=O)[NX3]",
    "nitrile": "[NX1]#[CX2]",
    "nitro": "[NX3](=O)=O",
    # 기타
    "terminal_alkyne": "[CX2;H1]#[CX2]",
    "alkene": "[CX3]=[CX3]",
    "boc": "[NX3]C(=O)OC(C)(C)C",
    "benzyl_ether": "[OX2][CH2]c1ccccc1",
    "alkyl_halide": "[CX4][Cl,Br,I]",
    "tetrazole": "c1nnn[nH]1",
    "sulfonyl_chloride": "[SX4](=O)(=O)[Cl]",
    # 이탈기 판정을 위한 보조 패턴
    "aryl_halide_strong": "[c][Cl,Br,I]",      # F 제외: F는 활성화된 경우만 이탈기
    "aryl_fluoride": "[c][F]",
    "cbz": "[NX3]C(=O)OCc1ccccc1",
    "alcohol": "[CX4][OX2H1]",
    "thionyl_chloride": "O=S(Cl)Cl",
    "benzyl_carbamate_any": "[#7]C(=O)OCc1ccccc1",
}

_COMPILED = {k: Chem.MolFromSmarts(v) for k, v in SMARTS.items()}


def _has(mol, key: str) -> bool:
    patt = _COMPILED.get(key)
    return bool(patt is not None and mol is not None and mol.HasSubstructMatch(patt))


def _count(mol, key: str) -> int:
    patt = _COMPILED.get(key)
    if patt is None or mol is None:
        return 0
    return len(mol.GetSubstructMatches(patt))


def azine_activated_halides(mol) -> list[dict]:
    """SNAr가 일어나기 쉬운 활성 할로젠 자리를 찾아 근거와 함께 반환.

    Buchwald-Hartwig와 SNAr는 둘 다 '아릴할라이드 + 아민 -> 아릴아민'이라
    생성물만으로는 구분되지 않는다. 피리미딘/피리딘 등 전자 부족 고리에서
    고리 질소의 ortho(1,2) 또는 para(1,4) 위치에 할로젠이 있으면 음전하가
    질소에 비편재화되어 Meisenheimer 중간체가 안정화되므로 SNAr가 가능하다.

    SMARTS 패턴을 일일이 열거하는 대신 고리 그래프를 직접 분석하므로
    치환 패턴과 무관하게 판정된다.
    """
    out: list[dict] = []
    if mol is None:
        return out
    ring_info = mol.GetRingInfo()
    for atom in mol.GetAtoms():
        if atom.GetSymbol() not in ("F", "Cl", "Br", "I"):
            continue
        nbrs = atom.GetNeighbors()
        if not nbrs:
            continue
        carbon = nbrs[0]
        if not (carbon.GetIsAromatic() and carbon.GetSymbol() == "C"):
            continue
        for ring in ring_info.AtomRings():
            if carbon.GetIdx() not in ring or len(ring) != 6:
                continue
            order = list(ring)
            pos_c = order.index(carbon.GetIdx())
            for i, aidx in enumerate(order):
                a = mol.GetAtomWithIdx(aidx)
                if not (a.GetIsAromatic() and a.GetSymbol() == "N"):
                    continue
                dist = min((i - pos_c) % 6, (pos_c - i) % 6)
                if dist in (1, 3):
                    out.append({
                        "halogen": atom.GetSymbol(),
                        "relation": "ortho" if dist == 1 else "para",
                        "note": (f"{atom.GetSymbol()}가 고리 질소의 "
                                 f"{'ortho' if dist == 1 else 'para'} 위치에 있어 "
                                 "Meisenheimer 중간체가 안정화됨"),
                    })
    # 강한 전자끌개(니트로)가 같은 벤젠 고리에 있는 경우도 활성화로 본다
    q = Chem.MolFromSmarts("[F,Cl,Br,I][c]1[c,n][c,n][c]([NX3](=O)=O)[c,n][c,n]1")
    if q is not None and mol.HasSubstructMatch(q):
        out.append({"halogen": "-", "relation": "para",
                    "note": "니트로기가 할로젠에 대해 para 위치에 있어 고리가 강하게 활성화됨"})
    # 중복 제거
    seen, uniq = set(), []
    for item in out:
        key = (item["halogen"], item["relation"])
        if key not in seen:
            seen.add(key)
            uniq.append(item)
    return uniq


def _is_electron_poor_azine_halide(mol) -> bool:
    return bool(azine_activated_halides(mol))


def _count_all(mols, key: str) -> int:
    return sum(_count(m, key) for m in mols)


def _consumed(reactants, product, key: str) -> int:
    """반응물에 있던 작용기가 생성물에서 몇 개 줄었는지.

    분자 골격에 붙어 있을 뿐 반응에 참여하지 않는 치환기(예: 방향족 플루오린)를
    이탈기로 오인하지 않기 위한 핵심 검증이다. 값이 1 이상이면 실제로 소비된 것.
    """
    r = _count_all(reactants, key)
    p = _count(product, key) if product is not None else 0
    return r - p


@dataclass
class ReactionClass:
    name: str                        # 사람이 읽는 반응명 (한국어)
    key: str                         # 기계용 키
    confidence: str                  # high / medium / low
    yield_model_domain: str          # buchwald_hartwig / suzuki_miyaura / out_of_domain
    evidence: list = field(default_factory=list)
    alternatives: list = field(default_factory=list)
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def classify_reaction(rxn_smiles: str) -> ReactionClass:
    """reaction SMILES('A.B>>C' 또는 'A.B>reagent>C')를 반응 유형으로 분류.

    반환값의 yield_model_domain 이
      - 'buchwald_hartwig' / 'suzuki_miyaura' 이면 rxn_yields 모델의 학습 도메인 안
      - 'out_of_domain' 이면 도메인 밖 -> 예측값을 참고치로만 사용해야 함
    """
    if ">>" in rxn_smiles:
        left, right = rxn_smiles.split(">>")[0], rxn_smiles.split(">>")[-1]
    else:
        parts = rxn_smiles.split(">")
        left, right = parts[0], parts[-1]

    reactants = [parse(s) for s in left.split(".") if s]
    reactants = [m for m in reactants if m is not None]
    product = parse(right.split(".")[0]) if right else None

    if not reactants:
        return ReactionClass("분류 불가", "unknown", "low", "out_of_domain",
                             notes="반응물 SMILES를 파싱하지 못했습니다.")

    ev: list[str] = []
    any_ = lambda key: any(_has(m, key) for m in reactants)   # noqa: E731

    has_boron = any_("aryl_boron") or any_("trifluoroborate")
    has_ar_x = any_("aryl_halide") or any_("aryl_triflate")
    azine_hits: list[dict] = []
    for m in reactants:
        azine_hits.extend(azine_activated_halides(m))
    azine_x = bool(azine_hits)

    # 이탈기가 '실제로 소비되었는지' 검증한다.
    # 골격 치환기(예: 아베마시클립의 방향족 F)를 이탈기로 오인하면
    # 탈보호·알킬화 반응이 C–N 커플링으로 잘못 분류된다.
    boron_used = (_consumed(reactants, product, "aryl_boron") > 0
                  or _consumed(reactants, product, "trifluoroborate") > 0)
    ar_x_used = (_consumed(reactants, product, "aryl_halide_strong") > 0
                 or _consumed(reactants, product, "aryl_triflate") > 0)
    # 방향족 F는 활성화(아진 ortho/para)된 경우에만 이탈기로 인정
    ar_f_used = (_consumed(reactants, product, "aryl_fluoride") > 0 and azine_x)
    alkyl_x_used = _consumed(reactants, product, "alkyl_halide") > 0

    # --- Suzuki-Miyaura 커플링 ---------------------------------------------
    if boron_used and (ar_x_used or ar_f_used):
        if any_("boronic_acid"):
            ev.append("반응물에 아릴 보론산(c-B(OH)2) 존재")
        if any_("boronate_ester"):
            ev.append("반응물에 보론산 피나콜 에스터 존재")
        if any_("trifluoroborate"):
            ev.append("반응물에 트리플루오로보레이트 염 존재")
        ev.append("붕소 친핵체와 할로젠화 아릴이 모두 생성물에서 소비됨")
        return ReactionClass(
            "Suzuki–Miyaura 크로스 커플링", "suzuki_miyaura", "high",
            "suzuki_miyaura", ev,
            notes="아릴-아릴 C–C 결합 형성. rxn_yields의 Suzuki HTE 학습 도메인에 해당.")

    # --- Miyaura 보릴화 (붕소 도입) ----------------------------------------
    if (ar_x_used and product is not None and _has(product, "aryl_boron")
            and not boron_used):
        ev.append("할로젠화 아릴이 생성물에서 보로네이트로 전환됨")
        return ReactionClass(
            "Miyaura 보릴화", "miyaura_borylation", "high", "out_of_domain", ev,
            notes="Suzuki 커플링의 전 단계. 산출율 모델 학습 도메인 밖.")

    n_nucleophile = (any_("primary_amine") or any_("secondary_amine")
                     or any_("aryl_amine_NH") or any_("amide_NH") or any_("azole_NH"))

    # --- 벤질/알킬 할라이드에 의한 N-알킬화 --------------------------------
    # 아릴 할라이드보다 먼저 판정한다. 한 분자에 두 종류가 함께 있을 때
    # (예: 2-클로로-5-(클로로메틸)피리딘) 실제로 반응하는 쪽은 알킬 자리다.
    if alkyl_x_used and n_nucleophile:
        ev.append("알킬(또는 벤질) 할라이드가 생성물에서 소비됨")
        if not ar_x_used:
            ev.append("아릴 할라이드는 생성물에 그대로 남아 반응에 참여하지 않음")
        return ReactionClass(
            "N-알킬화", "n_alkylation", "high", "out_of_domain", ev,
            notes="질소 친핵체의 알킬화. 산출율 모델 학습 도메인 밖.")

    # --- C–N 결합 형성: Buchwald-Hartwig vs SNAr ---------------------------
    if (ar_x_used or ar_f_used) and n_nucleophile:
        if any_("aryl_amine_NH"):
            ev.append("반응물에 방향족 아민(Ar–NH–) 존재")
        if any_("primary_amine") or any_("secondary_amine"):
            ev.append("반응물에 1차/2차 알킬 아민 존재")
        if any_("azole_NH"):
            ev.append("반응물에 아졸 N–H 존재")
        ev.append("할로젠화 아릴의 할로젠이 생성물에서 소비됨")

        if azine_x:
            for hit in azine_hits:
                ev.append(hit["note"])
            return ReactionClass(
                "친핵성 방향족 치환(SNAr) — Buchwald–Hartwig 아민화와 경쟁", "snar",
                "medium", "buchwald_hartwig", ev,
                alternatives=["buchwald_hartwig"],
                notes=("생성물이 동일하여 SNAr와 Pd 촉매 Buchwald–Hartwig 아민화를 "
                       "구조만으로 구분할 수 없습니다. 두 경로 모두 보고서에 제시하고, "
                       "산출율은 Buchwald–Hartwig 모델로 예측하되 전제 조건을 명시합니다."))

        if any_("aryl_bromide_iodide") or any_("aryl_triflate"):
            ev.append("브로민/아이오딘 또는 트리플레이트 — Pd 산화적 첨가에 유리")
        return ReactionClass(
            "Buchwald–Hartwig 아민화", "buchwald_hartwig", "high",
            "buchwald_hartwig", ev,
            notes="Pd 촉매 C–N 크로스 커플링. rxn_yields의 Buchwald–Hartwig HTE 학습 도메인에 해당.")

    # --- 보호기 제거 --------------------------------------------------------
    if _consumed(reactants, product, "cbz") > 0 or \
            _consumed(reactants, product, "benzyl_carbamate_any") > 0:
        ev.append("반응물의 Cbz(벤질옥시카보닐)기가 생성물에서 제거됨")
        return ReactionClass(
            "Cbz 탈보호", "cbz_deprotection", "high", "out_of_domain", ev,
            notes="수소첨가 분해(H2, Pd/C) 또는 산 조건. 산출율 모델 학습 도메인 밖.")

    # --- 아마이드 결합 형성 -------------------------------------------------
    if (any_("carboxylic_acid") or any_("acid_chloride")) and \
       (any_("primary_amine") or any_("secondary_amine") or any_("aryl_amine_NH")):
        ev.append("카복실산(또는 산 염화물) + 아민 조합")
        if product is not None and _has(product, "amide"):
            ev.append("생성물에 아마이드 결합 존재")
        return ReactionClass("아마이드 커플링", "amide_coupling", "high",
                             "out_of_domain", ev,
                             notes="축합제(HATU/EDC 등) 또는 산 염화물 경로. 산출율 모델 도메인 밖.")

    # --- 기타 주요 반응 -----------------------------------------------------
    if has_ar_x and any_("terminal_alkyne"):
        return ReactionClass("Sonogashira 커플링", "sonogashira", "high",
                             "out_of_domain", ["할로젠화 아릴 + 말단 알카인"])

    if has_ar_x and any_("alkene"):
        return ReactionClass("Heck 반응", "heck", "medium", "out_of_domain",
                             ["할로젠화 아릴 + 알켄"])

    if any_("aldehyde") and (any_("primary_amine") or any_("secondary_amine")):
        return ReactionClass("환원적 아민화", "reductive_amination", "high",
                             "out_of_domain", ["알데하이드 + 아민"])

    if any_("alkyl_halide") and (any_("primary_amine") or any_("secondary_amine")
                                 or any_("azole_NH")):
        return ReactionClass("N-알킬화", "n_alkylation", "medium", "out_of_domain",
                             ["알킬 할라이드 + 질소 친핵체"])

    if any(_has(m, "boc") for m in reactants) and product is not None \
            and not _has(product, "boc"):
        return ReactionClass("Boc 탈보호", "boc_deprotection", "high", "out_of_domain",
                             ["반응물의 Boc기가 생성물에서 제거됨"])

    if any_("nitro") and product is not None and not _has(product, "nitro") \
            and _has(product, "aryl_amine_NH"):
        return ReactionClass("니트로기 환원", "nitro_reduction", "high", "out_of_domain",
                             ["니트로기 -> 아민 전환"])

    if any_("ester") and product is not None and _has(product, "carboxylic_acid"):
        return ReactionClass("에스터 가수분해", "ester_hydrolysis", "high",
                             "out_of_domain", ["에스터 -> 카복실산 전환"])

    if any_("nitrile") and product is not None and _has(product, "tetrazole"):
        return ReactionClass("테트라졸 고리 형성", "tetrazole_formation", "high",
                             "out_of_domain", ["나이트릴 + 아자이드 -> 테트라졸"])

    # --- 알코올의 할로젠화 (SOCl2 등) --------------------------------------
    if any_("thionyl_chloride") and product is not None and _has(product, "alkyl_halide") \
            and _consumed(reactants, product, "alcohol") > 0:
        return ReactionClass(
            "알코올의 염소화", "chlorination", "high", "out_of_domain",
            ["티오닐 클로라이드 존재", "알코올이 알킬 염화물로 전환됨"],
            notes="SOCl2를 쓰는 할로젠화. 산출율 모델 학습 도메인 밖.")

    # --- 카보닐 환원 --------------------------------------------------------
    if (_consumed(reactants, product, "carboxylic_acid") > 0
            or _consumed(reactants, product, "ester") > 0
            or _consumed(reactants, product, "aldehyde") > 0) \
            and product is not None and _has(product, "alcohol"):
        return ReactionClass(
            "카보닐 환원", "carbonyl_reduction", "medium", "out_of_domain",
            ["카복실산/에스터/알데하이드가 생성물에서 알코올로 전환됨"],
            notes="LiAlH4, NaBH4 등 환원제 사용. 산출율 모델 학습 도메인 밖.")

    return ReactionClass("기타/미분류", "other", "low", "out_of_domain",
                         notes="정의된 SMARTS 패턴에 해당하지 않습니다. 수작업 확인 필요.")


def domain_summary(classes: Iterable[ReactionClass]) -> dict:
    """경로 전체에서 산출율 모델 적용 가능 단계 비율 요약."""
    classes = list(classes)
    total = len(classes)
    in_domain = [c for c in classes if c.yield_model_domain != "out_of_domain"]
    return {
        "total_steps": total,
        "in_domain_steps": len(in_domain),
        "out_of_domain_steps": total - len(in_domain),
        "coverage": round(len(in_domain) / total, 3) if total else 0.0,
        "domains": sorted({c.yield_model_domain for c in in_domain}),
    }


if __name__ == "__main__":  # 간단 자가 테스트
    tests = [
        ("Suzuki", "CC1(C)OB(c2ccc(C)cc2)OC1(C)C.Brc1ccccn1>>Cc1ccc(-c2ccccn2)cc1"),
        ("BH", "Nc1ccc(C)cc1.Brc1ccccc1>>Cc1ccc(Nc2ccccc2)cc1"),
        ("SNAr", "Nc1ccc(CN2CCN(CC)CC2)cn1.Clc1ncc(F)c(-c2ccccc2)n1>>CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4ccccc4)n3)nc2)CC1"),
        ("amide", "OC(=O)c1ccccc1.NCc1ccccc1>>O=C(NCc1ccccc1)c1ccccc1"),
        ("boc", "CC(C)(C)OC(=O)N1CCNCC1>>C1CNCCN1"),
    ]
    for label, rxn in tests:
        c = classify_reaction(rxn)
        print(f"[{label:7s}] -> {c.key:22s} domain={c.yield_model_domain:18s} conf={c.confidence}")
        for e in c.evidence:
            print(f"            · {e}")

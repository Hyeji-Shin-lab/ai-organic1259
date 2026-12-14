"""
yield_drfp.py — DRFP 반응 지문 + XGBoost 기반 산출율 예측

핵심 설계: 학습 입력 형식과 예측 입력 형식을 일치시킨다
------------------------------------------------------
수율 예측 모델은 고속실험(HTE) 데이터로 학습되었고, 그 반응 SMILES에는
반응물뿐 아니라 **촉매·리간드·염기·첨가제·용매가 모두 포함**되어 있다.

    아릴할라이드 . 아민 . Pd촉매 . 리간드 . 염기 . 첨가제 >> 생성물

따라서 역합성이 내놓은 `반응물>>생성물` 형태를 그대로 넣으면 학습 분포를
벗어난 입력이 되어 예측값을 신뢰할 수 없다. 이 모듈은 조건 성분을 붙여
학습 형식과 동일한 입력을 만든 뒤 예측한다.

부수 효과로 **리간드·염기 조합을 바꿔가며 수율을 비교**할 수 있어,
조건 예측 모델이 없어도 조건별 수율 경향을 제시할 수 있다.

사용법
------
    python yield_drfp.py --validate          # 성능 재현 측정(학습/검증 분리)
    python yield_drfp.py --train-suzuki      # Suzuki 모델 학습
    python yield_drfp.py --screen-demo       # 조건 스크리닝 예시
"""

from __future__ import annotations

import argparse
import json
import os
import pickle
import time
from collections import Counter

DRFP_N_BITS = 2048
DRFP_RADIUS = 3
DRFP_RINGS = True

# Doyle의 Buchwald-Hartwig 고속실험에서 아민은 4-메틸아닐린으로 고정되어 있었고,
# Pd 전촉매도 단일 화합물을 사용했다. 학습 형식을 재현하려면 이 두 성분이 필요하다.
METHYLANILINE = "Cc1ccc(N)cc1"
PD_PRECATALYST = "O=S(=O)(O[Pd]1~[NH2]C2C=CC=CC=2C2C=CC=CC1=2)C(F)(F)F"


def _default_root() -> str:
    """학습 데이터가 있는 루트를 찾는다.

    환경변수 COURSE_ROOT 가 있으면 그것을 쓰고, 없으면 현재 폴더에서
    위로 올라가며 repos/drfp_install 을 찾는다. 특정 컴퓨터의 절대 경로를
    코드에 박아두면 다른 환경에서 재현되지 않기 때문이다.
    """
    env = os.environ.get("COURSE_ROOT")
    if env:
        return env
    here = os.path.abspath(os.getcwd())
    for _ in range(5):
        if os.path.isdir(os.path.join(here, "repos", "drfp_install")):
            return here
        parent = os.path.dirname(here)
        if parent == here:
            break
        here = parent
    return os.getcwd()


def model_paths(root: str | None = None) -> dict:
    root = root or _default_root()
    # 산출물은 현재 작업 폴더(저장소 루트)의 results/_models 아래에 둔다.
    # 스킬이 .agents/skills/ 아래로 설치되어도 결과 위치가 바뀌지 않도록
    # 스크립트 위치가 아니라 작업 폴더를 기준으로 삼는다.
    out = os.environ.get("RESULTS_DIR") or os.path.join(os.getcwd(), "results")
    out = os.path.abspath(os.path.join(out, "_models"))
    return {
        "bh_xgb_pretrained": os.path.join(root, "repos", "drfp_install", "models",
                                          "buchwald-hartwig-xgb-model.json"),
        "bh_xlsx": os.path.join(root, "repos", "drfp_install", "data",
                                "Dreher_and_Doyle_input_data.xlsx"),
        "suzuki_splits": os.path.join(root, "repos", "drfp_install", "data",
                                      "Suzuki-Miyaura", "random_splits"),
        "out_dir": out,
        "bh_own": os.path.join(out, "bh-xgb-own.json"),
        "suzuki_own": os.path.join(out, "suzuki-xgb-own.json"),
        "components": os.path.join(out, "condition_components.json"),
    }


# ---------------------------------------------------------------------------
# 인코딩
# ---------------------------------------------------------------------------

def encode(rxn_smiles):
    from drfp import DrfpEncoder
    items = [rxn_smiles] if isinstance(rxn_smiles, str) else list(rxn_smiles)
    items = [s.replace("~", ".") for s in items]      # HTE 표기의 착물 구분자 처리
    kwargs = dict(n_folded_length=DRFP_N_BITS, radius=DRFP_RADIUS)
    try:
        fps = DrfpEncoder.encode(items, rings=DRFP_RINGS, **kwargs)
    except TypeError:
        try:
            fps = DrfpEncoder.encode(items, include_rings=DRFP_RINGS, **kwargs)
        except TypeError:
            fps = DrfpEncoder.encode(items, **kwargs)
    import numpy as np
    return np.array(fps, dtype="float32")


# ---------------------------------------------------------------------------
# 반응물 / 조건 성분 분리
# ---------------------------------------------------------------------------

def split_reactants_conditions(components: list[str]) -> tuple[list[str], list[str]]:
    """반응 왼쪽의 성분들을 '실제 반응물'과 '조건 성분'으로 나눈다.

    아릴 할라이드와 붕소 화합물, 아릴 아민을 반응물로 보고 나머지(촉매·리간드·
    염기·용매·내부표준)를 조건으로 분류한다.
    """
    from rdkit import Chem, RDLogger
    RDLogger.DisableLog("rdApp.*")

    ar_x = Chem.MolFromSmarts("[c][F,Cl,Br,I]")
    boron = Chem.MolFromSmarts("[#5]")
    ar_nh2 = Chem.MolFromSmarts("[NX3;H2][c]")

    reactants, conditions = [], []
    for smi in components:
        m = Chem.MolFromSmiles(smi)
        if m is None:
            conditions.append(smi)
            continue
        if m.HasSubstructMatch(boron) and not m.HasSubstructMatch(
                Chem.MolFromSmarts("[#46]")):
            reactants.append(smi)
        elif m.HasSubstructMatch(ar_x) or m.HasSubstructMatch(ar_nh2):
            reactants.append(smi)
        else:
            conditions.append(smi)
    return reactants, conditions


def common_condition_block(rxns: list[str], top: int = 1) -> list[str]:
    """학습 데이터에서 가장 자주 쓰인 조건 성분 묶음을 뽑아낸다."""
    counter: Counter = Counter()
    for rxn in rxns[:2000]:
        left = rxn.split(">>")[0]
        comps = [c for c in left.replace("~", ".").split(".") if c]
        _, cond = split_reactants_conditions(comps)
        if cond:
            counter[tuple(sorted(cond))] += 1
    if not counter:
        return []
    return list(counter.most_common(top)[0][0])


# ---------------------------------------------------------------------------
# Buchwald-Hartwig: 학습 형식 재현
# ---------------------------------------------------------------------------

def load_bh_components(xlsx: str, max_each: int = 6) -> dict:
    """Doyle 데이터에서 실제로 쓰인 리간드·염기·첨가제 목록을 추출한다."""
    import pandas as pd
    df = pd.ExcelFile(xlsx).parse(0)
    out = {}
    for col, key in (("Ligand", "ligands"), ("Base", "bases"),
                     ("Additive", "additives")):
        vals = [str(v) for v in df[col].dropna().unique().tolist()]
        out[key] = vals[:max_each]
    out["n_rows"] = int(len(df))
    return out


def build_bh_rxn(aryl_halide: str, amine: str, product: str,
                 ligand: str, base: str, additive: str) -> str:
    """학습 데이터와 동일한 순서로 조건이 포함된 반응 SMILES를 만든다."""
    parts = [aryl_halide, amine, PD_PRECATALYST, ligand, base]
    if additive:
        parts.append(additive)
    return ".".join(parts) + ">>" + product


def identify_bh_partners(rxn_smiles: str) -> tuple[str | None, str | None, str | None]:
    """우리 경로의 C-N 커플링 단계에서 아릴할라이드와 아민을 가려낸다."""
    from rdkit import Chem, RDLogger
    RDLogger.DisableLog("rdApp.*")

    left, right = rxn_smiles.split(">>")[0], rxn_smiles.split(">>")[-1]
    comps = [c for c in left.split(".") if c]
    product = right.split(".")[0]

    ar_x = Chem.MolFromSmarts("[c][F,Cl,Br,I]")
    n_nuc = Chem.MolFromSmarts("[NX3;H1,H2;!$(N[CX3]=O)]")

    halide = amine = None
    for smi in comps:
        m = Chem.MolFromSmiles(smi)
        if m is None:
            continue
        if halide is None and m.HasSubstructMatch(ar_x):
            halide = smi
            continue
        if amine is None and m.HasSubstructMatch(n_nuc):
            amine = smi
    return halide, amine, product


# ---------------------------------------------------------------------------
# 모델 적재 / 학습
# ---------------------------------------------------------------------------

_CACHE: dict = {}


def _load(path: str):
    import xgboost as xgb
    if path in _CACHE:
        return _CACHE[path]
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    m = xgb.XGBRegressor()
    m.load_model(path)
    _CACHE[path] = m
    return m


def train_bh(paths: dict) -> dict:
    """Doyle 데이터로 Buchwald-Hartwig 수율 모델을 직접 학습한다.

    사전 학습 모델과 달리 학습/검증 분리를 우리가 통제하므로,
    보고서에 적을 수 있는 정직한 일반화 성능이 나온다.
    """
    import numpy as np
    import pandas as pd
    import xgboost as xgb
    from sklearn.metrics import mean_absolute_error, r2_score
    from sklearn.model_selection import train_test_split
    from rdkit import Chem, RDLogger
    RDLogger.DisableLog("rdApp.*")

    df = pd.ExcelFile(paths["bh_xlsx"]).parse(0).dropna(
        subset=["Ligand", "Base", "Aryl halide", "Output"])

    # 생성물은 아릴할라이드와 4-메틸아닐린의 커플링 산물이다.
    rxns, ys = [], []
    for _, row in df.iterrows():
        ah = str(row["Aryl halide"])
        m = Chem.MolFromSmiles(ah)
        if m is None:
            continue
        # 할로젠을 4-메틸아닐린의 질소로 치환한 생성물을 구성
        prod = _couple(ah, METHYLANILINE)
        if prod is None:
            continue
        rxns.append(build_bh_rxn(ah, METHYLANILINE, prod, str(row["Ligand"]),
                                 str(row["Base"]),
                                 str(row["Additive"]) if pd.notna(row.get("Additive")) else ""))
        ys.append(float(row["Output"]))

    print(f"  학습 반응 {len(rxns)}건 인코딩 중...")
    X = encode(rxns)
    y = np.array(ys, dtype="float32")
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=42)
    model = xgb.XGBRegressor(n_estimators=500, max_depth=8, learning_rate=0.1,
                             subsample=0.9, colsample_bytree=0.8, n_jobs=2)
    model.fit(X_tr, y_tr)
    pred = model.predict(X_te)
    os.makedirs(paths["out_dir"], exist_ok=True)
    model.save_model(paths["bh_own"])
    return {"status": "ok", "n_total": len(rxns), "n_test": int(len(y_te)),
            "r2": round(float(r2_score(y_te, pred)), 4),
            "mae": round(float(mean_absolute_error(y_te, pred)), 2),
            "note": "학습 70% / 검증 30% 무작위 분할. 검증 세트 성능.",
            "model_path": paths["bh_own"]}


def _couple(aryl_halide: str, amine: str) -> str | None:
    """아릴할라이드 + 아릴아민 -> 아릴아민 생성물 (할로젠 자리에 N 결합)."""
    from rdkit import Chem
    from rdkit.Chem import AllChem
    rxn = AllChem.ReactionFromSmarts(
        "[c:1][F,Cl,Br,I].[NX3;H2:2][c:3]>>[c:1][NX3;H1:2][c:3]")
    try:
        a = Chem.MolFromSmiles(aryl_halide)
        b = Chem.MolFromSmiles(amine)
        if a is None or b is None:
            return None
        prods = rxn.RunReactants((a, b))
        if not prods:
            return None
        p = prods[0][0]
        Chem.SanitizeMol(p)
        return Chem.MolToSmiles(p)
    except Exception:
        return None


def train_suzuki(paths: dict) -> dict:
    """공개 Suzuki-Miyaura 고속실험 데이터로 수율 모델을 학습한다."""
    import numpy as np
    import pandas as pd
    import xgboost as xgb
    from sklearn.metrics import mean_absolute_error, r2_score
    from sklearn.model_selection import train_test_split

    sdir = paths["suzuki_splits"]
    f = os.path.join(sdir, "random_split_0.tsv")
    if not os.path.isfile(f):
        return {"status": "failed", "reason": f"파일 없음: {f}"}

    df = pd.read_csv(f, sep="\t")
    cols = {c.lower(): c for c in df.columns}
    rxn_col = cols.get("rxn")
    y_col = cols.get("y") or next((cols[c] for c in cols if "yield" in c), None)
    if not rxn_col or not y_col:
        return {"status": "failed", "reason": f"컬럼 인식 실패: {list(df.columns)}"}

    rxns = df[rxn_col].astype(str).tolist()
    ys = pd.to_numeric(df[y_col], errors="coerce").fillna(0).to_numpy(dtype="float32")
    if float(ys.max()) <= 1.5:          # 0~1 정규화 수율이면 백분율로 환산
        ys = ys * 100.0

    print(f"  Suzuki 반응 {len(rxns)}건 인코딩 중...")
    X = encode(rxns)
    X_tr, X_te, y_tr, y_te = train_test_split(X, ys, test_size=0.3, random_state=42)
    model = xgb.XGBRegressor(n_estimators=500, max_depth=8, learning_rate=0.1,
                             subsample=0.9, colsample_bytree=0.8, n_jobs=2)
    model.fit(X_tr, y_tr)
    pred = model.predict(X_te)

    os.makedirs(paths["out_dir"], exist_ok=True)
    model.save_model(paths["suzuki_own"])

    block = common_condition_block(rxns)
    comp_file = paths["components"]
    existing = {}
    if os.path.isfile(comp_file):
        try:
            existing = json.load(open(comp_file, encoding="utf-8"))
        except Exception:
            existing = {}
    existing["suzuki_condition_block"] = block
    with open(comp_file, "w", encoding="utf-8") as fh:
        json.dump(existing, fh, ensure_ascii=False, indent=2)

    return {"status": "ok", "n_total": len(rxns), "n_test": int(len(y_te)),
            "r2": round(float(r2_score(y_te, pred)), 4),
            "mae": round(float(mean_absolute_error(y_te, pred)), 2),
            "note": "학습 70% / 검증 30% 무작위 분할. 검증 세트 성능.",
            "condition_block_size": len(block),
            "model_path": paths["suzuki_own"]}


# ---------------------------------------------------------------------------
# 예측
# ---------------------------------------------------------------------------

def predict(rxn_smiles: str, domain: str = "buchwald_hartwig",
            root: str | None = None) -> dict:
    """조건을 포함한 학습 형식으로 변환하여 수율을 예측한다."""
    t0 = time.time()
    paths = model_paths(root)

    if domain == "buchwald_hartwig":
        return _predict_bh(rxn_smiles, paths, t0)
    if domain == "suzuki_miyaura":
        return _predict_suzuki(rxn_smiles, paths, t0)
    return {"predicted_yield": None, "status": "skipped",
            "reason": f"학습 도메인 밖: {domain}"}


def _predict_bh(rxn_smiles: str, paths: dict, t0: float) -> dict:
    model_path = paths["bh_own"] if os.path.isfile(paths["bh_own"]) \
        else paths["bh_xgb_pretrained"]
    which = "자체 학습 모델" if model_path == paths["bh_own"] else "사전 학습 모델"
    try:
        model = _load(model_path)
    except FileNotFoundError:
        return {"predicted_yield": None, "status": "failed",
                "reason": f"모델 파일 없음: {model_path}"}

    halide, amine, product = identify_bh_partners(rxn_smiles)
    if not (halide and amine and product):
        return {"predicted_yield": None, "status": "failed",
                "reason": "반응물에서 아릴할라이드/아민을 식별하지 못했습니다."}

    try:
        comps = load_bh_components(paths["bh_xlsx"])
        ligands, bases = comps["ligands"], comps["bases"]
        additive = comps["additives"][0] if comps["additives"] else ""
    except Exception as exc:                          # noqa: BLE001
        return {"predicted_yield": None, "status": "failed",
                "reason": f"조건 성분을 읽지 못했습니다: {exc}"}

    grid, rxns = [], []
    for lg in ligands:
        for bs in bases:
            grid.append((lg, bs))
            rxns.append(build_bh_rxn(halide, amine, product, lg, bs, additive))

    X = encode(rxns)
    preds = [float(v) for v in model.predict(X)]
    preds = [max(0.0, min(100.0, v)) for v in preds]

    best_i = max(range(len(preds)), key=lambda i: preds[i])
    ordered = sorted(preds, reverse=True)
    median = ordered[len(ordered) // 2]

    return {
        "predicted_yield": round(preds[best_i], 1),
        "status": "ok",
        "source": f"DRFP + XGBoost ({which}, Buchwald-Hartwig)",
        "input_format": "학습 형식 재현 — 아릴할라이드·아민·Pd촉매·리간드·염기·첨가제 포함",
        "condition_screen": {
            "n_conditions": len(preds),
            "best_yield": round(preds[best_i], 1),
            "median_yield": round(median, 1),
            "worst_yield": round(min(preds), 1),
            "best_ligand": grid[best_i][0],
            "best_base": grid[best_i][1],
            "additive": additive,
        },
        "identified": {"aryl_halide": halide, "amine": amine},
        "runtime_s": round(time.time() - t0, 2),
    }


def _predict_suzuki(rxn_smiles: str, paths: dict, t0: float) -> dict:
    if not os.path.isfile(paths["suzuki_own"]):
        return {"predicted_yield": None, "status": "failed",
                "reason": "Suzuki 모델이 학습되지 않았습니다 (--train-suzuki 필요)."}
    model = _load(paths["suzuki_own"])

    block = []
    if os.path.isfile(paths["components"]):
        try:
            block = json.load(open(paths["components"],
                                   encoding="utf-8")).get("suzuki_condition_block", [])
        except Exception:
            block = []

    left, right = rxn_smiles.split(">>")[0], rxn_smiles.split(">>")[-1]
    comps = [c for c in left.split(".") if c] + list(block)
    conditioned = ".".join(comps) + ">>" + right.split(".")[0]

    X = encode(conditioned)
    v = max(0.0, min(100.0, float(model.predict(X)[0])))
    return {
        "predicted_yield": round(v, 1),
        "status": "ok",
        "source": "DRFP + XGBoost (자체 학습 모델, Suzuki-Miyaura)",
        "input_format": ("학습 형식 재현 — 학습 데이터에서 가장 흔한 조건 성분 "
                         f"{len(block)}종을 반응물에 추가"),
        "runtime_s": round(time.time() - t0, 2),
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--train-bh", action="store_true")
    ap.add_argument("--train-suzuki", action="store_true")
    ap.add_argument("--validate", action="store_true")
    ap.add_argument("--rxn")
    ap.add_argument("--domain", default="buchwald_hartwig")
    ap.add_argument("--root", default=None)
    args = ap.parse_args()

    paths = model_paths(args.root)
    out: dict = {"paths_checked": {}}
    for k in ("bh_xgb_pretrained", "bh_xlsx", "suzuki_splits"):
        ok = os.path.exists(paths[k])
        out["paths_checked"][k] = ok
        print(f"  {'OK  ' if ok else '없음'} {k}")
    print()

    if args.train_bh or args.validate:
        print("=== Buchwald-Hartwig 모델 자체 학습 (학습/검증 분리) ===")
        try:
            r = train_bh(paths)
            print(json.dumps(r, ensure_ascii=False, indent=2))
            out["bh_training"] = r
        except Exception as exc:                      # noqa: BLE001
            print(f"  실패: {type(exc).__name__}: {exc}")
            out["bh_training"] = {"status": "failed", "error": str(exc)}
        print()

    if args.train_suzuki or args.validate:
        print("=== Suzuki-Miyaura 모델 학습 ===")
        try:
            r = train_suzuki(paths)
            print(json.dumps(r, ensure_ascii=False, indent=2))
            out["suzuki_training"] = r
        except Exception as exc:                      # noqa: BLE001
            print(f"  실패: {type(exc).__name__}: {exc}")
            out["suzuki_training"] = {"status": "failed", "error": str(exc)}
        print()

    if args.rxn:
        r = predict(args.rxn, args.domain, args.root)
        print(json.dumps(r, ensure_ascii=False, indent=2))
        out["prediction"] = r

    os.makedirs(paths["out_dir"], exist_ok=True)
    dest = os.path.join(paths["out_dir"], "yield_model_report.json")
    with open(dest, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
    print(f"요약 저장: {dest}")


if __name__ == "__main__":
    main()

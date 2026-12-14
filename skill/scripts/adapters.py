"""
adapters.py — 외부 예측 모델 래퍼

세 가지 예측 과제를 각각 독립 어댑터로 감싼다.

  1. 합성 경로   : AiZynthFinder  (보조: Synthex)
  2. 합성 조건   : Parrot         (보조: ASKCOS context_recommender)
  3. 산출율      : rxn_yields     (보조: DRFP)

설계 원칙
---------
* 모델이 설치되지 않았거나 실행에 실패해도 파이프라인 전체가 멈추지 않는다.
* 대신 status / backend 필드에 '무엇이 실패했는지'를 정확히 남긴다.
  이 기록이 보고서의 "AI 모델의 성능 및 한계점" 절의 1차 자료가 된다.
* 규칙 기반 대체값은 절대로 AI 예측값처럼 보이게 하지 않는다.
  backend='rule_based_fallback' 으로 명시하여 보고서에서 구분 표기한다.
"""

from __future__ import annotations

import importlib
import json
import os
import shlex
import subprocess
import time
from dataclasses import dataclass, field, asdict
from typing import Any

import chem


# ---------------------------------------------------------------------------
# 공통 자료 구조
# ---------------------------------------------------------------------------

@dataclass
class StageResult:
    stage: str                       # route / conditions / yield
    backend: str                     # 실제로 사용된 백엔드 이름
    status: str                      # ok | fallback | failed | skipped
    data: Any = None
    error: str | None = None
    runtime_s: float = 0.0
    log: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _module_available(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError, ModuleNotFoundError):
        return False


def probe_environment() -> dict:
    """어떤 백엔드가 실제로 설치돼 있는지 조사. 보고서 재현 환경 기록용."""
    mods = ["rdkit", "aizynthfinder", "synthex", "parrot", "rxn_yields",
            "drfp", "simpletransformers", "torch", "xgboost"]
    info = {m: _module_available(m) for m in mods}
    info["AIZYNTH_CONFIG"] = os.environ.get("AIZYNTH_CONFIG_FILE", "")
    info["PARROT_CMD"] = os.environ.get("PARROT_CMD", "")
    info["RXN_YIELDS_MODEL_DIR"] = os.environ.get("RXN_YIELDS_MODEL_DIR", "")
    try:
        import torch  # noqa: F401
        info["cuda_available"] = bool(torch.cuda.is_available())
        info["gpu_name"] = (torch.cuda.get_device_name(0)
                            if torch.cuda.is_available() else "")
    except Exception:
        info["cuda_available"] = False
        info["gpu_name"] = ""
    return info


# ===========================================================================
# 1. 합성 경로 예측  —  AiZynthFinder
#    https://github.com/MolecularAI/aizynthfinder
#    보조: Synthex  https://github.com/schwallergroup/synthex/tree/submission
# ===========================================================================

def _tree_to_steps(tree: dict) -> list[dict]:
    """AiZynthFinder의 중첩 reaction tree를 선형 단계 목록으로 변환.

    트리 구조: {'type':'mol','smiles':...,'children':[{'type':'reaction',
                'children':[{'type':'mol',...}, ...]}]}
    말단(leaf) 분자는 구입 가능한 출발물질이다.
    역합성 트리를 깊이 우선으로 순회하며 각 reaction 노드를
    'reactants>>product' 형태의 reaction SMILES로 만든다.
    반환 순서는 '실제 합성 순서'(= 역합성의 역순)로 뒤집어 준다.
    """
    steps: list[dict] = []

    def walk(mol_node: dict, depth: int):
        for rxn_node in mol_node.get("children", []) or []:
            if rxn_node.get("type") != "reaction":
                continue
            precursors = [c.get("smiles") for c in rxn_node.get("children", []) or []
                          if c.get("type") == "mol" and c.get("smiles")]
            product = mol_node.get("smiles")
            if precursors and product:
                steps.append({
                    "depth": depth,
                    "product": product,
                    "reactants": precursors,
                    "rxn_smiles": ".".join(precursors) + ">>" + product,
                    "metadata": rxn_node.get("metadata", {}) or {},
                })
            for child in rxn_node.get("children", []) or []:
                if child.get("type") == "mol":
                    walk(child, depth + 1)

    walk(tree, 0)
    steps.sort(key=lambda s: -s["depth"])        # 깊은 단계 = 먼저 수행
    for i, s in enumerate(steps, start=1):
        s["step_no"] = i
    return steps


def _leaf_smiles(tree: dict) -> list[str]:
    """트리의 말단 분자(= 구입 가능 출발물질) 목록."""
    leaves: list[str] = []

    def walk(node: dict):
        kids = node.get("children") or []
        if node.get("type") == "mol" and not kids:
            if node.get("smiles"):
                leaves.append(node["smiles"])
        for k in kids:
            walk(k)

    walk(tree)
    return leaves


def predict_route(smiles: str, n_routes: int = 5,
                  config_file: str | None = None,
                  time_limit: int | None = None,
                  iteration_limit: int | None = None,
                  max_transforms: int | None = None) -> StageResult:
    """AiZynthFinder로 역합성 경로를 탐색한다.

    탐색 예산(시간/반복/최대 단계 수)을 지정할 수 있다. 기본값으로는 수십 초 만에
    탐색이 끝나 해를 찾지 못하는 경우가 많으므로, 복잡한 분자에서는 예산을 늘린다.
    설정 속성 이름은 배포 버전마다 다를 수 있어 방어적으로 적용한다.
    """
    t0 = time.time()
    log: list[str] = []
    # 우선순위: 명시 인자 > 환경변수 > 작업 폴더의 config.yml
    config_file = (config_file
                   or os.environ.get("AIZYNTH_CONFIG_FILE", "")
                   or (os.path.abspath("config.yml")
                       if os.path.isfile("config.yml") else ""))

    if not _module_available("aizynthfinder"):
        return StageResult("route", "unavailable", "failed", None,
                           "aizynthfinder 패키지를 import할 수 없습니다. "
                           "env/SETUP.md의 설치 절차를 확인하세요.",
                           round(time.time() - t0, 2), log)

    if not config_file or not os.path.exists(config_file):
        return StageResult("route", "aizynthfinder", "failed", None,
                           f"config.yml을 찾을 수 없습니다 (AIZYNTH_CONFIG_FILE='{config_file}'). "
                           "download_public_data 로 모델/재고 데이터를 먼저 받아야 합니다.",
                           round(time.time() - t0, 2), log)

    try:
        from aizynthfinder.aizynthfinder import AiZynthFinder

        finder = AiZynthFinder(configfile=config_file)

        # --- 탐색 예산 적용 (속성 경로가 버전마다 달라 여러 후보를 시도) ---
        budget = {"time_limit": time_limit, "iteration_limit": iteration_limit,
                  "max_transforms": max_transforms}
        for key, value in budget.items():
            if value is None:
                continue
            applied = False
            for holder in (getattr(finder.config, "search", None), finder.config):
                if holder is not None and hasattr(holder, key):
                    try:
                        setattr(holder, key, value)
                        applied = True
                        break
                    except Exception:
                        continue
            log.append(f"{key}={value} {'적용' if applied else '적용 실패(속성 없음)'}")

        # 설정 파일의 키 이름은 배포 버전마다 다를 수 있어 방어적으로 선택한다.
        for selector, candidates in (
            (finder.stock, ["zinc", "stock"]),
            (finder.expansion_policy, ["uspto"]),
        ):
            for key in candidates:
                try:
                    selector.select(key)
                    log.append(f"선택됨: {key}")
                    break
                except Exception:
                    continue
        try:
            finder.filter_policy.select("uspto")
            log.append("filter_policy=uspto 적용")
        except Exception:
            log.append("filter_policy 미적용 (선택 사항)")

        finder.target_smiles = smiles
        finder.tree_search()
        finder.build_routes()
        stats = finder.extract_statistics()

        collection = finder.routes
        trees = []
        try:
            trees = list(collection.dicts)
        except Exception:
            for rt in collection:
                node = rt.get("reaction_tree") if isinstance(rt, dict) else None
                if node is not None and hasattr(node, "to_dict"):
                    trees.append(node.to_dict())

        scores: list = []
        try:
            scores = [dict(s) if isinstance(s, dict) else {"score": s}
                      for s in collection.scores]
        except Exception:
            scores = [{} for _ in trees]

        routes = []
        for i, tree in enumerate(trees[:n_routes]):
            steps = _tree_to_steps(tree)
            routes.append({
                "route_id": i + 1,
                "n_steps": len(steps),
                "steps": steps,
                "starting_materials": _leaf_smiles(tree),
                "scores": scores[i] if i < len(scores) else {},
                "tree": tree,
            })

        if not routes:
            return StageResult(
                "route", "aizynthfinder", "failed", {"statistics": stats},
                "탐색은 수행되었으나 해(solved route)를 찾지 못했습니다. "
                "대상 분자가 USPTO 템플릿 라이브러리와 ZINC 재고로는 분해되지 않는 경우입니다.",
                round(time.time() - t0, 2), log)

        return StageResult("route", "aizynthfinder", "ok",
                           {"routes": routes, "statistics": stats,
                            "target": smiles},
                           None, round(time.time() - t0, 2), log)

    except Exception as exc:                      # noqa: BLE001
        return StageResult("route", "aizynthfinder", "failed", None,
                           f"{type(exc).__name__}: {exc}",
                           round(time.time() - t0, 2), log)


# ===========================================================================
# 2. 합성 조건 예측  —  Parrot
#    https://github.com/wangxr0526/Parrot
#    보조: ASKCOS context_recommender
#    https://gitlab.com/mlpds_mit/askcosv2/context_recommender
# ===========================================================================

# 규칙 기반 대체 조건표.
# AI 모델이 없을 때 '공란'으로 두면 보고서가 비어버리므로 문헌 표준 조건을
# 제시하되, backend='rule_based_fallback'으로 명확히 구분 표기한다.
FALLBACK_CONDITIONS: dict[str, dict] = {
    "suzuki_miyaura": {
        "catalyst": "Pd(PPh3)4 또는 Pd(dppf)Cl2",
        "ligand": "SPhos / XPhos (전자 부족 기질에서)",
        "base": "K2CO3, Cs2CO3 또는 K3PO4",
        "solvent": "1,4-다이옥세인/물 (4:1) 또는 톨루엔/에탄올/물",
        "temperature_c": "80–100",
        "atmosphere": "질소 또는 아르곤",
        "basis": "Suzuki–Miyaura 커플링의 표준 조건 범위",
    },
    "buchwald_hartwig": {
        "catalyst": "Pd2(dba)3 또는 Pd(OAc)2",
        "ligand": "XPhos, RuPhos, BINAP 또는 XantPhos",
        "base": "NaOtBu, Cs2CO3 또는 K3PO4",
        "solvent": "톨루엔 또는 1,4-다이옥세인",
        "temperature_c": "80–110",
        "atmosphere": "질소 또는 아르곤 (무수·무산소)",
        "basis": "Buchwald–Hartwig 아민화의 표준 조건 범위",
    },
    "snar": {
        "catalyst": "없음 (금속 비촉매)",
        "ligand": "-",
        "base": "DIPEA, K2CO3 또는 TsOH 촉매 조건",
        "solvent": "DMSO, NMP, 2-프로판올 또는 1,4-다이옥세인",
        "temperature_c": "80–140",
        "atmosphere": "대기 또는 질소",
        "basis": "활성화된 헤테로아릴 할라이드의 친핵성 방향족 치환 표준 조건",
    },
    "amide_coupling": {
        "catalyst": "-",
        "ligand": "-",
        "base": "DIPEA 또는 트라이에틸아민",
        "solvent": "DMF, DCM 또는 아세토나이트릴",
        "temperature_c": "0–25",
        "atmosphere": "대기",
        "basis": "HATU/EDC·HOBt 등 축합제를 쓰는 아마이드 커플링 표준 조건",
    },
    "reductive_amination": {
        "catalyst": "-", "ligand": "-",
        "base": "아세트산 (촉매량)",
        "solvent": "DCE, 메탄올 또는 THF",
        "temperature_c": "0–25",
        "atmosphere": "대기",
        "basis": "NaBH(OAc)3 / NaBH3CN 환원적 아민화 표준 조건",
    },
    "boc_deprotection": {
        "catalyst": "-", "ligand": "-",
        "base": "-",
        "solvent": "DCM 또는 1,4-다이옥세인",
        "temperature_c": "0–25",
        "atmosphere": "대기",
        "basis": "TFA/DCM 또는 HCl/다이옥세인 산성 탈보호 표준 조건",
    },
    "miyaura_borylation": {
        "catalyst": "Pd(dppf)Cl2",
        "ligand": "dppf",
        "base": "KOAc",
        "solvent": "1,4-다이옥세인 또는 DMSO",
        "temperature_c": "80–100",
        "atmosphere": "질소 또는 아르곤",
        "basis": "비스(피나콜라토)다이보론을 쓰는 Miyaura 보릴화 표준 조건",
    },
    "n_alkylation": {
        "catalyst": "-", "ligand": "-",
        "base": "K2CO3 또는 Cs2CO3",
        "solvent": "DMF 또는 아세토나이트릴",
        "temperature_c": "25–80",
        "atmosphere": "대기",
        "basis": "질소 친핵체의 알킬화 표준 조건",
    },
    "nitro_reduction": {
        "catalyst": "Pd/C (수소첨가) 또는 Fe/NH4Cl",
        "ligand": "-", "base": "-",
        "solvent": "에탄올 또는 에틸 아세테이트",
        "temperature_c": "25–80",
        "atmosphere": "수소 (1–4 bar) 또는 대기",
        "basis": "방향족 니트로기 환원 표준 조건",
    },
    "ester_hydrolysis": {
        "catalyst": "-", "ligand": "-",
        "base": "LiOH, NaOH 또는 KOH",
        "solvent": "THF/메탄올/물",
        "temperature_c": "0–60",
        "atmosphere": "대기",
        "basis": "에스터의 염기 가수분해 표준 조건",
    },
}


def _fallback_conditions(rxn_class) -> dict:
    tmpl = FALLBACK_CONDITIONS.get(rxn_class.key)
    if tmpl is None and rxn_class.alternatives:
        tmpl = FALLBACK_CONDITIONS.get(rxn_class.alternatives[0])
    if tmpl is None:
        return {"catalyst": "미상", "ligand": "미상", "base": "미상",
                "solvent": "미상", "temperature_c": "미상",
                "atmosphere": "미상",
                "basis": "해당 반응 유형에 대한 참조 조건이 정의돼 있지 않음"}
    return dict(tmpl)


def predict_conditions(rxn_smiles: str, rxn_class=None,
                       top_k: int = 3) -> StageResult:
    """Parrot으로 촉매·용매·시약·온도를 예측한다.

    Parrot은 Linux에서 테스트된 패키지이므로 Windows에서는 WSL/Docker가 필요하다.
    실행 방식이 환경마다 달라, 환경변수 PARROT_CMD 로 명령 템플릿을 받는다.
      예: PARROT_CMD="python /opt/Parrot/inference.py --smiles {rxn}"
    표준출력의 JSON을 파싱하며, 실패하면 규칙 기반 조건표로 대체한다.
    """
    t0 = time.time()
    rxn_class = rxn_class or chem.classify_reaction(rxn_smiles)
    cmd_tmpl = os.environ.get("PARROT_CMD", "")

    if cmd_tmpl:
        try:
            cmd = cmd_tmpl.replace("{rxn}", rxn_smiles)
            proc = subprocess.run(shlex.split(cmd), capture_output=True,
                                  text=True, timeout=900, check=False)
            if proc.returncode == 0 and proc.stdout.strip():
                try:
                    payload = json.loads(proc.stdout.strip().splitlines()[-1])
                    return StageResult("conditions", "parrot", "ok",
                                       {"predictions": payload,
                                        "reaction_class": rxn_class.to_dict()},
                                       None, round(time.time() - t0, 2))
                except json.JSONDecodeError:
                    return StageResult(
                        "conditions", "parrot", "fallback",
                        {"raw_stdout": proc.stdout[-4000:],
                         "conditions": _fallback_conditions(rxn_class),
                         "reaction_class": rxn_class.to_dict()},
                        "Parrot 출력이 JSON이 아니어서 파싱에 실패했습니다. "
                        "규칙 기반 조건으로 대체했습니다.",
                        round(time.time() - t0, 2))
            err = (proc.stderr or "")[-2000:]
            return StageResult(
                "conditions", "rule_based_fallback", "fallback",
                {"conditions": _fallback_conditions(rxn_class),
                 "reaction_class": rxn_class.to_dict()},
                f"Parrot 실행 실패(returncode={proc.returncode}): {err}",
                round(time.time() - t0, 2))
        except subprocess.TimeoutExpired:
            return StageResult(
                "conditions", "rule_based_fallback", "fallback",
                {"conditions": _fallback_conditions(rxn_class),
                 "reaction_class": rxn_class.to_dict()},
                "Parrot 실행이 제한 시간을 초과했습니다.",
                round(time.time() - t0, 2))
        except Exception as exc:                  # noqa: BLE001
            return StageResult(
                "conditions", "rule_based_fallback", "fallback",
                {"conditions": _fallback_conditions(rxn_class),
                 "reaction_class": rxn_class.to_dict()},
                f"{type(exc).__name__}: {exc}", round(time.time() - t0, 2))

    return StageResult(
        "conditions", "rule_based_fallback", "fallback",
        {"conditions": _fallback_conditions(rxn_class),
         "reaction_class": rxn_class.to_dict()},
        "PARROT_CMD 환경변수가 설정되지 않아 조건 예측 모델을 호출하지 않았습니다. "
        "문헌 표준 조건표로 대체했습니다.",
        round(time.time() - t0, 2))


# ===========================================================================
# 3. 산출율 예측  —  rxn_yields (Yield-BERT)
#    https://github.com/rxn4chemistry/rxn_yields
#    보조 표현자: DRFP  https://github.com/reymond-group/drfp
# ===========================================================================

def predict_yield(rxn_smiles: str, rxn_class=None) -> StageResult:
    """rxn_yields(Yield-BERT)로 수율을 예측한다.

    중요: 이 모델은 Buchwald-Hartwig / Suzuki-Miyaura 고속실험(HTE) 데이터로
    학습되었다. 그 밖의 반응에 대한 출력은 외삽이므로, 도메인 밖이면
    예측을 수행하지 않고 그 사실 자체를 기록한다. (허위 정밀도 방지)
    """
    t0 = time.time()
    rxn_class = rxn_class or chem.classify_reaction(rxn_smiles)
    domain = rxn_class.yield_model_domain
    model_dir = os.environ.get("RXN_YIELDS_MODEL_DIR", "")

    base_payload = {
        "reaction_class": rxn_class.to_dict(),
        "domain": domain,
    }

    if domain == "out_of_domain":
        return StageResult(
            "yield", "rxn_yields", "skipped",
            dict(base_payload, predicted_yield=None,
                 reason="학습 도메인(Buchwald–Hartwig / Suzuki–Miyaura) 밖의 반응"),
            "이 단계는 산출율 모델의 학습 도메인에 속하지 않아 예측을 수행하지 않았습니다.",
            round(time.time() - t0, 2))

    # --- 1순위: DRFP + XGBoost ---------------------------------------------
    # 학습이 필요 없는 반응 지문과 사전 학습된 XGBoost 모델을 사용한다.
    # 설치가 가볍고 CPU만으로 동작하여 다른 GPU/CPU 작업과 충돌이 적다.
    try:
        import yield_drfp

        res = yield_drfp.predict(rxn_smiles, domain=domain)
        if res.get("status") == "ok":
            payload = dict(base_payload)
            payload.update({k: v for k, v in res.items()
                            if k not in ("status", "reason")})
            return StageResult("yield", "drfp_xgboost", "ok", payload,
                               None, round(time.time() - t0, 2))
        drfp_error = res.get("reason") or "DRFP 예측이 결과를 내지 못함"
    except Exception as exc:                      # noqa: BLE001
        drfp_error = f"{type(exc).__name__}: {exc}"

    # --- 2순위: rxn_yields (Yield-BERT) ------------------------------------
    if not model_dir or not os.path.isdir(model_dir):
        return StageResult(
            "yield", "unavailable", "failed",
            dict(base_payload, predicted_yield=None),
            f"DRFP 경로 실패({drfp_error}); Yield-BERT 체크포인트도 찾을 수 없습니다 "
            f"(RXN_YIELDS_MODEL_DIR='{model_dir}').",
            round(time.time() - t0, 2))

    try:
        from simpletransformers.classification import ClassificationModel

        use_cuda = False
        try:
            import torch
            use_cuda = bool(torch.cuda.is_available())
        except Exception:
            pass

        model = ClassificationModel(
            "bert", model_dir, num_labels=1,
            args={"regression": True, "silent": True},
            use_cuda=use_cuda,
        )
        preds = model.predict([rxn_smiles])[0]
        value = float(preds[0]) if hasattr(preds, "__len__") else float(preds)
        # Yield-BERT는 0–1로 정규화된 수율을 회귀한다. 백분율로 환산한다.
        pct = value * 100.0 if value <= 1.5 else value
        pct = max(0.0, min(100.0, pct))

        return StageResult(
            "yield", "rxn_yields", "ok",
            dict(base_payload,
                 predicted_yield=round(pct, 1),
                 raw_output=round(value, 4),
                 device="GPU" if use_cuda else "CPU"),
            None, round(time.time() - t0, 2))

    except Exception as exc:                      # noqa: BLE001
        return StageResult(
            "yield", "rxn_yields", "failed",
            dict(base_payload, predicted_yield=None),
            f"{type(exc).__name__}: {exc}", round(time.time() - t0, 2))


def drfp_fingerprint(rxn_smiles: str, n_bits: int = 2048) -> StageResult:
    """DRFP 반응 지문 생성 (보조 표현자 / 유사도 분석용)."""
    t0 = time.time()
    if not _module_available("drfp"):
        return StageResult("yield_aux", "unavailable", "skipped", None,
                           "drfp 패키지가 설치돼 있지 않습니다.",
                           round(time.time() - t0, 2))
    try:
        from drfp import DrfpEncoder
        fps = DrfpEncoder.encode([rxn_smiles], n_folded_length=n_bits)
        vec = fps[0]
        return StageResult("yield_aux", "drfp", "ok",
                           {"n_bits": n_bits, "on_bits": int(vec.sum())},
                           None, round(time.time() - t0, 2))
    except Exception as exc:                      # noqa: BLE001
        return StageResult("yield_aux", "drfp", "failed", None,
                           f"{type(exc).__name__}: {exc}",
                           round(time.time() - t0, 2))


if __name__ == "__main__":
    print(json.dumps(probe_environment(), indent=2, ensure_ascii=False))

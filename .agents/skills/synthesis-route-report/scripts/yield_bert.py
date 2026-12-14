"""
yield_bert.py — rxn_yields(Yield-BERT) 체크포인트로 수율을 예측한다.

원 저장소는 `simpletransformers` 를 쓰지만 그 패키지는 구버전 의존성을 요구한다.
체크포인트 자체는 표준 HuggingFace 형식(config.json / pytorch_model.bin / vocab.txt)
이므로, `transformers` 만으로 직접 불러 회귀 예측을 수행할 수 있다.
이렇게 하면 기존 환경을 깨뜨리지 않고 Yield-BERT 결과를 얻을 수 있다.

DRFP + XGBoost 예측과 같은 입력(조건이 포함된 반응 SMILES)을 사용하므로
두 모델의 결과를 그대로 비교할 수 있다.

실행 예:
    python yield_bert.py --checkpoint-root <rxn_yields_clean/trained_models> \
        --results results --out results/_models/yield_bert_predictions.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def find_checkpoint(root: str, domain: str) -> str | None:
    """도메인별 체크포인트 폴더를 찾는다 (가장 첫 분할을 사용)."""
    sub = {"buchwald_hartwig": "buchwald_hartwig",
           "suzuki_miyaura": "suzuki_miyaura"}.get(domain)
    if not sub:
        return None
    base = os.path.join(root, sub)
    if not os.path.isdir(base):
        return None
    for split in sorted(os.listdir(base)):
        sp = os.path.join(base, split)
        if not os.path.isdir(sp):
            continue
        for ck in sorted(os.listdir(sp)):
            cp = os.path.join(sp, ck)
            if os.path.isdir(cp) and os.path.isfile(os.path.join(cp, "config.json")):
                return cp
    return None


_MODELS: dict = {}


def load(checkpoint: str):
    if checkpoint in _MODELS:
        return _MODELS[checkpoint]
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(checkpoint)
    model = AutoModelForSequenceClassification.from_pretrained(checkpoint)
    model.eval()
    torch.set_num_threads(2)          # 다른 작업과 CPU 경합을 줄인다
    _MODELS[checkpoint] = (tok, model)
    return _MODELS[checkpoint]


def predict(rxn_smiles: str, checkpoint: str) -> float:
    import torch
    tok, model = load(checkpoint)
    enc = tok(rxn_smiles, truncation=True, max_length=512, return_tensors="pt")
    with torch.no_grad():
        out = model(**enc)
    v = float(out.logits.squeeze().item())
    # Yield-BERT 는 0~1 로 정규화된 수율을 회귀한다. 백분율로 환산한다.
    pct = v * 100.0 if abs(v) <= 1.5 else v
    return max(0.0, min(100.0, pct))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkpoint-root", required=True,
                    help="rxn_yields trained_models 폴더")
    ap.add_argument("--results", default="results")
    ap.add_argument("--out", default=os.path.join("results", "_models",
                                                  "yield_bert_predictions.json"))
    args = ap.parse_args()

    import yield_drfp

    root = os.path.abspath(args.results)
    ck = {d: find_checkpoint(args.checkpoint_root, d)
          for d in ("buchwald_hartwig", "suzuki_miyaura")}
    print("=== 체크포인트 ===")
    for d, p in ck.items():
        print(f"  {d}: {p or '찾지 못함'}")
    print()

    records = []
    for name in sorted(os.listdir(root)):
        p = os.path.join(root, name, "results.json")
        if not os.path.isfile(p):
            continue
        with open(p, encoding="utf-8") as fh:
            data = json.load(fh)
        for route in data.get("routes", []):
            for step in route["steps"]:
                dom = step["reaction_class"]["yield_model_domain"]
                if dom == "out_of_domain" or not ck.get(dom):
                    continue
                yd = step["yield"].get("data") or {}
                drfp_val = yd.get("predicted_yield")

                # DRFP 와 **동일한 조건 격자**로 예측해야 공정한 비교가 된다.
                # 한쪽만 조건을 바꿔가며 최고값을 취하면 모델 차이가 아니라
                # 입력 설계 차이를 비교하게 된다.
                try:
                    paths = yield_drfp.model_paths()
                    if dom == "buchwald_hartwig":
                        halide, amine, product = yield_drfp.identify_bh_partners(
                            step["rxn_smiles"])
                        if not (halide and amine and product):
                            raise ValueError("아릴할라이드/아민 식별 실패")
                        comps = yield_drfp.load_bh_components(paths["bh_xlsx"])
                        additive = comps["additives"][0] if comps["additives"] else ""
                        inputs = [
                            yield_drfp.build_bh_rxn(halide, amine, product,
                                                    lg, bs, additive)
                            for lg in comps["ligands"] for bs in comps["bases"]
                        ]
                    else:
                        # Suzuki 도 학습 데이터의 대표 조건 성분을 붙인다
                        block = []
                        cf = paths["components"]
                        if os.path.isfile(cf):
                            with open(cf, encoding="utf-8") as fh2:
                                block = json.load(fh2).get(
                                    "suzuki_condition_block", [])
                        left, right = (step["rxn_smiles"].split(">>")[0],
                                       step["rxn_smiles"].split(">>")[-1])
                        comps_l = [c for c in left.split(".") if c] + list(block)
                        inputs = [".".join(comps_l) + ">>" + right.split(".")[0]]
                except Exception as exc:                  # noqa: BLE001
                    print(f"  입력 구성 실패 ({name} 경로{route['route_id']} "
                          f"단계{step['step_no']}): {exc}")
                    continue

                try:
                    vals = [predict(x, ck[dom]) for x in inputs]
                except Exception as exc:                  # noqa: BLE001
                    print(f"  예측 실패: {type(exc).__name__}: {exc}")
                    continue

                ordered = sorted(vals, reverse=True)
                v = ordered[0]
                median = ordered[len(ordered) // 2]

                rec = {
                    "target": name,
                    "route_id": route["route_id"],
                    "step_no": step["step_no"],
                    "domain": dom,
                    "reaction_class": step["reaction_class"]["name"],
                    "n_conditions": len(inputs),
                    "yield_bert_best": round(v, 1),
                    "yield_bert_median": round(median, 1),
                    "yield_bert_worst": round(min(vals), 1),
                    "drfp_xgboost_best": drfp_val,
                    "difference": (round(v - drfp_val, 1)
                                   if drfp_val is not None else None),
                    "note": "두 모델 모두 동일한 조건 격자에서 최고값을 비교",
                }
                records.append(rec)
                print(f"  {name} 경로{route['route_id']} 단계{step['step_no']} "
                      f"[{dom}] 조건 {len(inputs)}종 → Yield-BERT 최고 "
                      f"{rec['yield_bert_best']}% (중앙 {rec['yield_bert_median']}%) / "
                      f"DRFP 최고 {drfp_val}%")

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    summary = {"n_predictions": len(records), "checkpoints": ck,
               "predictions": records}
    if records:
        diffs = [abs(r["difference"]) for r in records
                 if r["difference"] is not None]
        if diffs:
            summary["mean_abs_difference"] = round(sum(diffs) / len(diffs), 2)
            summary["max_abs_difference"] = round(max(diffs), 2)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)

    print()
    print(f"예측 {len(records)}건 저장: {args.out}")
    if "mean_abs_difference" in summary:
        print(f"두 모델 예측 차이 평균 {summary['mean_abs_difference']}%p, "
              f"최대 {summary['max_abs_difference']}%p")


if __name__ == "__main__":
    main()

"""
validate_yield_models.py — 두 산출율 모델을 '정답을 아는 반응'으로 검증한다.

왜 필요한가
-----------
우리 약물 분자에 대해 Yield-BERT 와 DRFP+XGBoost 의 예측이 크게 엇갈렸다.
이 차이가 (a) 모델 자체의 성질인지, (b) 입력 구성이나 출력 환산의 오류인지
구분해야 한다.

구분 방법은 학습 데이터에 있던 반응을 그대로 넣어 보는 것이다.
그 반응들은 실측 수율이 알려져 있으므로, 두 모델이 실측을 재현하는지 보면
모델과 코드가 정상인지 판정할 수 있다.

  - 둘 다 실측과 잘 맞음  -> 모델·코드 정상. 약물 분자에서의 괴리는
                            학습 범위 밖 외삽 때문이다. (보고서의 핵심 한계)
  - 한쪽만 어긋남        -> 그 모델의 입력 구성이나 출력 환산을 의심해야 한다.

실행:
    python validate_yield_models.py --checkpoint-root <trained_models> --n 40
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkpoint-root", required=True)
    ap.add_argument("--n", type=int, default=40, help="검증에 쓸 반응 수")
    ap.add_argument("--out", default=os.path.join("results", "_models",
                                                  "yield_model_validation.json"))
    args = ap.parse_args()

    import pandas as pd

    import yield_bert
    import yield_drfp

    paths = yield_drfp.model_paths()
    df = pd.ExcelFile(paths["bh_xlsx"]).parse(0).dropna(
        subset=["Ligand", "Base", "Aryl halide", "Output"])

    # 수율이 고르게 분포하도록 정렬 후 균등 간격으로 뽑는다
    df = df.sort_values("Output").reset_index(drop=True)
    step = max(1, len(df) // args.n)
    sample = df.iloc[::step].head(args.n)

    ck = yield_bert.find_checkpoint(args.checkpoint_root, "buchwald_hartwig")
    print(f"Yield-BERT 체크포인트: {ck}")
    if not ck:
        print("체크포인트를 찾지 못했습니다.")
        sys.exit(1)

    xgb_model = yield_drfp._load(
        paths["bh_own"] if os.path.isfile(paths["bh_own"])
        else paths["bh_xgb_pretrained"])
    which_xgb = ("자체 학습" if os.path.isfile(paths["bh_own"]) else "사전 학습")
    print(f"DRFP+XGBoost 모델: {which_xgb}")
    print()

    rows = []
    rxns = []
    for _, r in sample.iterrows():
        ah = str(r["Aryl halide"])
        prod = yield_drfp._couple(ah, yield_drfp.METHYLANILINE)
        if prod is None:
            continue
        add = str(r["Additive"]) if pd.notna(r.get("Additive")) else ""
        rxn = yield_drfp.build_bh_rxn(ah, yield_drfp.METHYLANILINE, prod,
                                      str(r["Ligand"]), str(r["Base"]), add)
        rxns.append(rxn)
        rows.append({"actual": float(r["Output"])})

    print(f"검증 반응 {len(rxns)}건 예측 중...")

    X = yield_drfp.encode(rxns)
    xgb_pred = [max(0.0, min(100.0, float(v))) for v in xgb_model.predict(X)]

    bert_pred = []
    for i, rxn in enumerate(rxns):
        bert_pred.append(yield_bert.predict(rxn, ck))
        if (i + 1) % 10 == 0:
            print(f"  {i + 1}/{len(rxns)}")

    for row, b, x in zip(rows, bert_pred, xgb_pred):
        row["yield_bert"] = round(b, 1)
        row["drfp_xgboost"] = round(x, 1)

    def stats(key):
        err = [abs(r[key] - r["actual"]) for r in rows]
        mae = sum(err) / len(err)
        mean_a = sum(r["actual"] for r in rows) / len(rows)
        ss_res = sum((r[key] - r["actual"]) ** 2 for r in rows)
        ss_tot = sum((r["actual"] - mean_a) ** 2 for r in rows)
        r2 = 1 - ss_res / ss_tot if ss_tot else float("nan")
        return {"mae": round(mae, 2), "r2": round(r2, 4)}

    summary = {
        "n": len(rows),
        "note": "학습 데이터(Dreher & Doyle 고속실험)에서 뽑은 반응. 실측 수율이 알려져 있다.",
        "yield_bert": stats("yield_bert"),
        "drfp_xgboost": stats("drfp_xgboost"),
        "samples": rows[:15],
    }

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)

    print()
    print("=== 실측 대비 성능 (학습 분포 내부) ===")
    print(f"  Yield-BERT      : 평균오차 {summary['yield_bert']['mae']}%p, "
          f"R² {summary['yield_bert']['r2']}")
    print(f"  DRFP + XGBoost  : 평균오차 {summary['drfp_xgboost']['mae']}%p, "
          f"R² {summary['drfp_xgboost']['r2']}")
    print()
    print("실측 / BERT / DRFP (앞 10건)")
    for r in rows[:10]:
        print(f"  {r['actual']:6.1f} / {r['yield_bert']:6.1f} / {r['drfp_xgboost']:6.1f}")
    print()
    print(f"저장: {args.out}")


if __name__ == "__main__":
    main()

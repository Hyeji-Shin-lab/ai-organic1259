"""
selftest.py — 모델 없이 파이프라인 자체를 검증하는 자가 테스트

AiZynthFinder 모델 데이터(약 750MB)를 내려받기 전에도, 또는 예측 모델
설치가 끝나기 전에도 다음을 확인할 수 있다.

  * 구조/반응식 이미지가 정상 렌더링되는지
  * 반응 유형 분류기가 의도대로 동작하는지
  * summary.md 표가 제대로 만들어지는지

여기 쓰이는 경로는 **문헌에 보고된 수렴형 합성 경로를 사람이 입력한 것**이며
AI 예측 결과가 아니다. 보고서에는 절대 AI 예측으로 기재하지 말 것.
파이프라인 배선 점검 전용이다.

사용법:
    python selftest.py --outdir ../../results/_selftest
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import chem       # noqa: E402
import pipeline   # noqa: E402

ABEMACICLIB = ("CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)c5c4)n3)nc2)CC1")

# 문헌 보고 수렴형 경로 (사람이 입력 — AI 예측 아님)
AMINOPYRIDINE = "CCN1CCN(Cc2ccc(N)nc2)CC1"
PYRIMIDINE_CL = "Clc1ncc(F)c(-c2cc(F)c3nc(C)n(C(C)C)c3c2)n1"
BENZIMIDAZOLE_BPIN = "CC1(C)OB(c2cc(F)c3nc(C)n(C(C)C)c3c2)OC1(C)C"
DICHLOROPYRIMIDINE = "Clc1ncc(F)c(Cl)n1"
ALDEHYDE = "O=Cc1ccc(N)nc1"
ETHYLPIPERAZINE = "CCN1CCNCC1"

MOCK_ROUTE = {
    "route_id": 1,
    "n_steps": 3,
    "starting_materials": [BENZIMIDAZOLE_BPIN, DICHLOROPYRIMIDINE,
                           ALDEHYDE, ETHYLPIPERAZINE],
    "scores": {"state score": 0.99, "number of reactions": 3},
    "steps": [
        {
            "step_no": 1,
            "depth": 2,
            "product": PYRIMIDINE_CL,
            "reactants": [BENZIMIDAZOLE_BPIN, DICHLOROPYRIMIDINE],
            "rxn_smiles": f"{BENZIMIDAZOLE_BPIN}.{DICHLOROPYRIMIDINE}>>{PYRIMIDINE_CL}",
            "metadata": {"classification": "Suzuki coupling (문헌 입력)"},
        },
        {
            "step_no": 2,
            "depth": 1,
            "product": AMINOPYRIDINE,
            "reactants": [ALDEHYDE, ETHYLPIPERAZINE],
            "rxn_smiles": f"{ALDEHYDE}.{ETHYLPIPERAZINE}>>{AMINOPYRIDINE}",
            "metadata": {"classification": "reductive amination (문헌 입력)"},
        },
        {
            "step_no": 3,
            "depth": 0,
            "product": ABEMACICLIB,
            "reactants": [AMINOPYRIDINE, PYRIMIDINE_CL],
            "rxn_smiles": f"{AMINOPYRIDINE}.{PYRIMIDINE_CL}>>{ABEMACICLIB}",
            "metadata": {"classification": "C-N coupling (문헌 입력)"},
        },
    ],
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default="../../results/_selftest")
    args = ap.parse_args()

    outdir = os.path.abspath(args.outdir)
    os.makedirs(outdir, exist_ok=True)

    print("[1] 구조 검증")
    for label, smi in (("아베마시클립", ABEMACICLIB),
                       ("아미노피리딘 조각", AMINOPYRIDINE),
                       ("피리미딘 조각", PYRIMIDINE_CL),
                       ("벤즈이미다졸 보로네이트", BENZIMIDAZOLE_BPIN)):
        p = chem.properties(smi)
        status = "OK " if p.get("valid") else "실패"
        print(f"    {status} {label:22s} {p.get('formula', '-'):16s} MW={p.get('mw', '-')}")

    print("[2] 대상 물질 구조 이미지")
    fig = chem.draw_molecule(ABEMACICLIB, os.path.join(outdir, "target.png"),
                             legend="Abemaciclib")
    print(f"    {'OK ' if fig else '실패'} {fig}")

    print("[3] 반응 유형 분류 + 조건 + 산출율 + 반응식 이미지")
    route_dir = os.path.join(outdir, "route_1")
    analyzed = pipeline.analyze_route(MOCK_ROUTE, outdir, route_dir)
    for s in analyzed["steps"]:
        rc = s["reaction_class"]
        print(f"    단계 {s['step_no']}: {rc['name']}  "
              f"[도메인={rc['yield_model_domain']}] "
              f"이미지={'OK' if s['figure'] else '실패'}")

    ds = analyzed["domain_summary"]
    print(f"    산출율 모델 적용 가능: {ds['in_domain_steps']}/{ds['total_steps']} "
          f"({ds['coverage']:.0%}) 도메인={ds['domains']}")

    print("[4] summary.md 생성")
    result = {
        "meta": {
            "generated_at": "selftest",
            "platform": "selftest",
            "python": "selftest",
            "device": "CPU (CUDA 비활성화)",
            "environment": {"note": "자가 테스트 — 실제 모델 미사용"},
            "total_runtime_s": 0,
        },
        "target": {"name": "Abemaciclib (자가 테스트)",
                   "properties": chem.properties(ABEMACICLIB),
                   "figure": "target.png"},
        "stages": {"route": {"backend": "selftest(문헌 입력)", "status": "ok",
                             "runtime_s": 0, "error": None}},
        "routes": [analyzed],
        "failures": [],
    }
    path = pipeline.write_summary(result, outdir)
    size = os.path.getsize(path)
    print(f"    OK  {path} ({size} bytes)")

    with open(os.path.join(outdir, "results.json"), "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2)

    pngs = [f for root, _, files in os.walk(outdir) for f in files if f.endswith(".png")]
    print(f"\n자가 테스트 완료 — PNG {len(pngs)}개 생성, summary.md 작성됨")


if __name__ == "__main__":
    main()

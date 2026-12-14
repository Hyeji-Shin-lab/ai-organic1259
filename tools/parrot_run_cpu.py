"""
parrot_run_cpu.py — Parrot 조건 예측을 CPU에서, pandarallel 없이 실행한다.

왜 필요한가
-----------
Parrot의 `inference.py` 는 `pandarallel` 로 전처리를 병렬화한다. 그런데
pandarallel 1.6.5 는 최신 pandas(3.x)에서 다음 오류로 import 자체가 실패한다.

    ImportError: cannot import name 'ExpandingGroupby' from pandas.core.window.expanding

pandarallel 은 더 이상 갱신되지 않으므로 업그레이드로는 해결되지 않고,
pandas 를 낮추면 같은 환경을 쓰는 다른 작업이 깨질 수 있다.

이 스크립트는 저장소 파일을 고치지 않고, pandarallel 을 **빈 모듈로 대체**한 뒤
`parallel_apply` 를 평범한 `apply` 로 연결하여 `inference.main()` 을 호출한다.
예측 대상이 수십 건 규모이므로 병렬화는 어차피 필요 없다.

실행:
    cd C:\\Users\\DS\\ai-organic1259\\repos\\Parrot
    .\\.venv311\\Scripts\\python.exe <이 파일 경로> --input <입력.txt> --output <출력.csv>
"""

from __future__ import annotations

import argparse
import os
import sys
import types
from argparse import Namespace

# 추론 전용 설정. 학습용 설정에는 inference_args(빔 서치 폭)가 없어
# inference.main() 이 KeyError 로 멈춘다.
DEFAULT_CONFIG = os.path.join("configs", "config_inference_use_uspto.yaml")


def patch_pandarallel() -> None:
    """pandarallel 을 무력화하고 parallel_apply 를 apply 로 대체한다."""
    import pandas as pd

    fake = types.ModuleType("pandarallel")

    class _Dummy:
        @staticmethod
        def initialize(*_args, **_kwargs):
            print("[알림] pandarallel 대신 단일 프로세스 apply 를 사용합니다.")

    fake.pandarallel = _Dummy()
    sys.modules["pandarallel"] = fake

    if not hasattr(pd.Series, "parallel_apply"):
        pd.Series.parallel_apply = pd.Series.apply
    if not hasattr(pd.DataFrame, "parallel_apply"):
        pd.DataFrame.parallel_apply = pd.DataFrame.apply


def patch_transformers() -> None:
    """최신 transformers 에서 제거된 이름을 되살린다.

    simpletransformers 와 Parrot 은 `transformers.optimization.AdamW` 를 import
    하지만, 최신 transformers 에는 그 이름이 없다(torch 구현을 쓰도록 바뀜).
    추론만 수행하므로 torch 의 AdamW 를 같은 이름으로 연결해 주면 충분하다.
    """
    import transformers
    import transformers.optimization as topt

    if not hasattr(topt, "AdamW"):
        from torch.optim import AdamW
        topt.AdamW = AdamW
        transformers.AdamW = AdamW
        print("[알림] transformers.optimization.AdamW 를 torch 구현으로 대체했습니다.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="반응 SMILES 목록 txt")
    ap.add_argument("--output", required=True, help="예측 결과 csv")
    ap.add_argument("--config", default=DEFAULT_CONFIG)
    ap.add_argument("--batch-size", type=int, default=8)
    args = ap.parse_args()

    if not os.path.isfile("inference.py"):
        print("Parrot 저장소 루트에서 실행해야 합니다.")
        print(f"현재 위치: {os.getcwd()}")
        sys.exit(1)

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    sys.path.insert(0, os.getcwd())

    patch_pandarallel()
    patch_transformers()

    import inference

    parser_args = Namespace(
        gpu=-1,                      # CPU 강제 (torch 가 CPU 전용 빌드)
        config_path=args.config,
        input_path=os.path.abspath(args.input),
        output_path=os.path.abspath(args.output),
        inference_batch_size=args.batch_size,
        num_workers=1,
    )

    print(f"입력 : {parser_args.input_path}")
    print(f"출력 : {parser_args.output_path}")
    print(f"설정 : {parser_args.config_path}")
    print("장치 : CPU")
    print()

    inference.main(parser_args, debug=False)


if __name__ == "__main__":
    main()

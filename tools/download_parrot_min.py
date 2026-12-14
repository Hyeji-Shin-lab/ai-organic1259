"""
download_parrot_min.py — Parrot 추론에 꼭 필요한 파일만 내려받는다.

저장소가 제공하는 download_data.py 는 사전학습 가중치까지 5개를 모두 받지만,
조건 예측 추론에는 두 가지만 있으면 된다.

  1. 학습된 조건 예측 모델      outputs/Parrot_train_in_USPTO_Condition_enhance
  2. 라벨 매핑 pkl 이 든 데이터셋 dataset/source_dataset/USPTO_condition_final

압축 해제는 파이썬 zipfile 로 처리한다. 윈도우에는 unzip 명령이 없기 때문이다.

실행:
    cd C:\\Users\\DS\\ai-organic1259\\repos\\Parrot
    .\\.venv311\\Scripts\\python.exe <이 파일 경로>
"""

from __future__ import annotations

import os
import sys
import zipfile

FILES = [
    ("https://drive.google.com/uc?id=1gFV2KdVKaLCTeb3nrzopyYHXbM0G_cr_",
     os.path.join("outputs", "Parrot_train_in_USPTO_Condition_enhance.zip"),
     "학습된 조건 예측 모델"),
    ("https://drive.google.com/uc?id=1aX70qzZrJ9TZ9KpqnvUVR8WBxiTwXOsI",
     os.path.join("dataset", "source_dataset", "USPTO_condition_final.zip"),
     "라벨 매핑 데이터셋"),
]


def main() -> None:
    try:
        import gdown
    except ImportError:
        print("gdown 이 없습니다. 먼저 설치하세요:")
        print("  .\\.venv311\\Scripts\\python.exe -m pip install gdown")
        sys.exit(1)

    work = os.path.abspath(os.path.dirname(os.path.abspath(__file__)))
    # 저장소 루트에서 실행하는 것을 전제로 한다
    if not os.path.isdir("models") or not os.path.isfile("inference.py"):
        print("Parrot 저장소 루트에서 실행해야 합니다.")
        print(f"현재 위치: {os.getcwd()}")
        sys.exit(1)

    for url, rel, label in FILES:
        path = os.path.abspath(rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)

        if os.path.exists(path):
            print(f"[건너뜀] {label}: 이미 있음 ({os.path.getsize(path) / 1e6:.0f} MB)")
        else:
            print(f"[내려받는 중] {label} -> {rel}")
            gdown.download(url, path, quiet=False)
            if not os.path.exists(path):
                print(f"  실패: {rel}")
                continue
            print(f"  완료 ({os.path.getsize(path) / 1e6:.0f} MB)")

        target_dir = os.path.dirname(path)
        print(f"[압축 해제] -> {target_dir}")
        try:
            with zipfile.ZipFile(path) as zf:
                zf.extractall(target_dir)
            print("  완료")
        except zipfile.BadZipFile:
            print("  실패: 손상된 zip 입니다. 파일을 지우고 다시 받으세요.")

    print()
    print("=== 확인 ===")
    checks = [
        os.path.join("outputs", "Parrot_train_in_USPTO_Condition_enhance"),
        os.path.join("dataset", "source_dataset", "USPTO_condition_final"),
    ]
    for c in checks:
        print(f"  {'있음' if os.path.isdir(c) else '없음'}  {c}")
        if os.path.isdir(c):
            names = sorted(os.listdir(c))[:6]
            for n in names:
                print(f"      - {n}")


if __name__ == "__main__":
    main()

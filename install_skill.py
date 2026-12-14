"""
install_skill.py — 스킬을 하네스가 인식하는 위치에 설치한다.

opencode 등의 하네스는 작업 폴더의 `.agents/skills/<이름>/` 을 훑어
`instructions.md` 의 프런트매터로 스킬을 인식한다. 이 스크립트는 저장소의
`skill/` 내용을 그 규격에 맞게 복사한다.

    python install_skill.py              # .agents/skills/ 에 설치
    python install_skill.py --dest <경로>  # 다른 위치에 설치

설치 후 구조:

    .agents/skills/synthesis-route-report/
    ├── instructions.md    <- 하네스가 읽는 진입점 (프런트매터 포함)
    ├── skill.md           <- 전체 작업 지시서
    ├── scripts/           <- 실행 코드
    └── references/        <- 모델 자료, 보고서 목차

기존 파일은 덮어쓴다. 삭제는 하지 않는다.
"""

from __future__ import annotations

import argparse
import os
import shutil

SKILL_NAME = "synthesis-route-report"


def copy_tree(src: str, dst: str) -> int:
    n = 0
    for root, _dirs, files in os.walk(src):
        if "__pycache__" in root:
            continue
        rel = os.path.relpath(root, src)
        target = dst if rel == "." else os.path.join(dst, rel)
        os.makedirs(target, exist_ok=True)
        for f in files:
            if f.endswith((".pyc", ".pyo")):
                continue
            shutil.copy2(os.path.join(root, f), os.path.join(target, f))
            n += 1
    return n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default=os.path.join(".agents", "skills"),
                    help="스킬을 설치할 상위 폴더")
    ap.add_argument("--source", default="skill", help="스킬 원본 폴더")
    args = ap.parse_args()

    src = os.path.abspath(args.source)
    dest = os.path.abspath(os.path.join(args.dest, SKILL_NAME))
    if not os.path.isdir(src):
        raise SystemExit(f"원본 폴더가 없습니다: {src}")

    os.makedirs(dest, exist_ok=True)
    count = 0

    # 하네스 진입점
    ins = os.path.join(src, "instructions.md")
    if os.path.isfile(ins):
        shutil.copy2(ins, os.path.join(dest, "instructions.md"))
        count += 1

    # 전체 지시서는 skill.md 라는 이름으로 둔다 (기존 수업 스킬과 같은 규격)
    sk = os.path.join(src, "SKILL.md")
    if os.path.isfile(sk):
        shutil.copy2(sk, os.path.join(dest, "skill.md"))
        count += 1

    for sub in ("scripts", "references"):
        s = os.path.join(src, sub)
        if os.path.isdir(s):
            count += copy_tree(s, os.path.join(dest, sub))

    print(f"설치 완료: {dest}")
    print(f"  파일 {count}개 복사")
    print()
    print("하네스에서 인식되는지 확인하려면 저장소 루트에서 opencode 를 실행한 뒤")
    print(f"  '{SKILL_NAME} 스킬로 보고서를 작성해줘' 라고 입력한다.")


if __name__ == "__main__":
    main()

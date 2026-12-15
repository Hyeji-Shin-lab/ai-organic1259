"""
run_project.py — 물질 정보 하나로 예측 전체를 수행하는 진입점.

이 스크립트 하나면 보고서 작성 직전까지 끝난다.

    python run_project.py --name abemaciclib --smiles "CCN1CCN(...)CC1"

수행 순서
---------
  1. config.yml 확인 (없으면 setup_config.py 로 자동 생성)
  2. 산출율 모델 확인 (없으면 공개 고속실험 데이터로 학습)
  3. 합성 경로 예측 + 반응 분류 + 조건 + 산출율  (pipeline.py)
  4. Parrot 조건 예측 입력 생성                  (make_parrot_input.py)
  5. 결과 통합 요약 생성                          (collect_findings.py)
  6. 보고서 작성 지시서 생성                      (make_brief.py)

각 단계는 실패해도 전체를 멈추지 않는다. 무엇이 되고 무엇이 안 되었는지
마지막에 요약하며, 그 기록 자체가 보고서의 한계점 자료가 된다.

선택 단계(별도 환경이 필요하여 이 스크립트에 포함하지 않음)
  * Parrot 조건 예측 본 실행  : tools/parrot_run_cpu.py  (Python 3.8 환경)
  * Yield-BERT 산출율 예측    : skill/scripts/yield_bert.py
  * MOPAC 양자 계산           : skill/scripts/make_mopac.py -> mopac -> parse_mopac.py
자세한 절차는 skill/SKILL.md 를 참고한다.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "skill", "scripts")
if not os.path.isdir(SCRIPTS):
    # 스킬이 .agents 아래에 설치된 경우
    alt = os.path.join(HERE, ".agents", "skills", "synthesis-route-report", "scripts")
    if os.path.isdir(alt):
        SCRIPTS = alt


REQUIRED = ["rdkit", "numpy", "pandas", "sklearn", "xgboost", "aizynthfinder"]


def check_environment() -> None:
    """필요한 패키지가 현재 파이썬에 있는지 먼저 확인한다.

    패키지가 없는 파이썬으로 실행하면 뒤쪽 단계에서 엉뚱한 오류가 줄줄이
    나므로, 시작하자마자 멈추고 무엇을 해야 하는지 알려준다.
    """
    import importlib.util

    missing = [m for m in REQUIRED if importlib.util.find_spec(m) is None]
    if not missing:
        return

    print("=" * 60)
    print("  실행을 멈춥니다 — 이 파이썬에는 필요한 패키지가 없습니다")
    print("=" * 60)
    print()
    print("현재 파이썬 : %s" % sys.executable)
    print("없는 패키지 : %s" % ", ".join(missing))
    print()

    # 같은 저장소 안에 쓸 만한 가상환경이 있는지 찾아서 알려준다.
    found = []
    root = os.path.dirname(HERE)
    for base in (HERE, root):
        if not os.path.isdir(base):
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            depth = dirpath[len(base):].count(os.sep)
            if depth > 3:
                dirnames[:] = []
                continue
            if "pyvenv.cfg" in filenames:
                for sub in ("Scripts", "bin"):
                    for exe in ("python.exe", "python"):
                        cand = os.path.join(dirpath, sub, exe)
                        if os.path.isfile(cand) and cand not in found:
                            found.append(cand)
                dirnames[:] = []

    # 후보마다 site-packages 를 들여다보고 실제로 패키지가 있는 것만 추천한다.
    def installed(exe):
        venv = os.path.dirname(os.path.dirname(exe))
        names = set()
        for sub in ("Lib/site-packages", "lib"):
            d = os.path.join(venv, *sub.split("/"))
            if not os.path.isdir(d):
                continue
            try:
                entries = os.listdir(d)
            except OSError:
                continue
            for e in entries:
                if e.startswith("python") and os.path.isdir(os.path.join(d, e)):
                    sp = os.path.join(d, e, "site-packages")
                    if os.path.isdir(sp):
                        try:
                            entries = entries + os.listdir(sp)
                        except OSError:
                            pass
            names.update(x.lower().split("-")[0] for x in entries)
        got = []
        for m in REQUIRED:
            key = "scikit_learn" if m == "sklearn" else m
            if m.lower() in names or key.lower() in names:
                got.append(m)
        return got

    ranked = sorted(((len(installed(f)), f) for f in found), reverse=True)
    complete = [f for n, f in ranked if n == len(REQUIRED)]

    if complete:
        print("필요한 패키지를 모두 갖춘 파이썬:")
        for f in complete:
            print("    %s" % f)
        print()
        print("아래처럼 그 파이썬으로 실행하십시오.")
        print('    & "%s" run_project.py --name <물질명> --smiles "<SMILES>"' % complete[0])
    elif ranked:
        print("완전히 갖춘 환경을 찾지 못했습니다. 가장 가까운 후보:")
        for n, f in ranked[:3]:
            print("    [%d/%d] %s" % (n, len(REQUIRED), f))
        print()
        print("env/SETUP.md 를 보고 부족한 패키지를 설치하십시오.")
    else:
        print("가상환경을 찾지 못했습니다. env/SETUP.md 를 보고 환경을 먼저 구성하십시오.")
        print("필요한 패키지: %s" % ", ".join(REQUIRED))
    print()
    sys.exit(1)


def run(label: str, args: list[str], optional: bool = False) -> tuple[bool, str]:
    print(f"\n{'=' * 60}")
    print(f"  {label}")
    print(f"{'=' * 60}")
    try:
        proc = subprocess.run([sys.executable] + args, cwd=HERE, check=False)
        ok = proc.returncode == 0
    except Exception as exc:                      # noqa: BLE001
        print(f"  실행 실패: {type(exc).__name__}: {exc}")
        return False, f"{type(exc).__name__}: {exc}"
    if not ok:
        msg = f"종료 코드 {proc.returncode}"
        print(f"  {'건너뜀' if optional else '실패'}: {msg}")
        return False, msg
    return True, ""


def main() -> None:
    ap = argparse.ArgumentParser(
        description="물질 정보를 입력받아 합성 경로·조건·산출율을 예측한다.")
    ap.add_argument("--name", help="물질 이름")
    ap.add_argument("--smiles", help="대상 물질 SMILES")
    ap.add_argument("--targets", help="여러 물질을 담은 JSON 경로")
    ap.add_argument("--outdir", default="results")
    ap.add_argument("--n-routes", type=int, default=3)
    ap.add_argument("--time-limit", type=int, default=300)
    ap.add_argument("--iteration-limit", type=int, default=500)
    ap.add_argument("--skip-yield-training", action="store_true")
    args = ap.parse_args()

    check_environment()

    if not args.targets and not (args.name and args.smiles):
        ap.error("--name 과 --smiles 를 함께 주거나 --targets 를 지정하세요.")

    results: list[tuple[str, bool, str]] = []

    # --- 1. 설정 파일 ---
    config = os.path.join(HERE, "config.yml")
    if os.path.isfile(config):
        print(f"설정 파일 확인: {config}")
        results.append(("설정 파일", True, "이미 존재"))
    else:
        ok, err = run("1. 설정 파일 생성 (AiZynthFinder 데이터 탐색)",
                      [os.path.join(HERE, "setup_config.py")])
        results.append(("설정 파일 생성", ok, err))
        if not ok:
            print("\n설정 파일이 없으면 경로 예측을 할 수 없습니다.")
            print("데이터 위치를 알고 있다면:")
            print("  python setup_config.py --data-dir <폴더>")
            print("데이터가 없다면:")
            print("  download_public_data <폴더>")

    # --- 2. 산출율 모델 ---
    models_dir = os.path.join(HERE, args.outdir, "_models")
    have_models = any(os.path.isfile(os.path.join(models_dir, f))
                      for f in ("bh-xgb-own.json", "suzuki-xgb-own.json"))
    if args.skip_yield_training or have_models:
        print(f"\n산출율 모델 확인: {'이미 학습됨' if have_models else '학습 건너뜀'}")
        results.append(("산출율 모델", have_models, "" if have_models else "건너뜀"))
    else:
        ok, err = run("2. 산출율 모델 학습 (공개 고속실험 데이터)",
                      [os.path.join(SCRIPTS, "yield_drfp.py"), "--validate"],
                      optional=True)
        results.append(("산출율 모델 학습", ok, err))

    # --- 3. 경로 예측 파이프라인 ---
    pipe = [os.path.join(SCRIPTS, "pipeline.py"), "--outdir", args.outdir,
            "--n-routes", str(args.n_routes),
            "--time-limit", str(args.time_limit),
            "--iteration-limit", str(args.iteration_limit)]
    if os.path.isfile(config):
        pipe += ["--config", config]
    if args.targets:
        pipe += ["--targets", args.targets]
    else:
        pipe += ["--name", args.name, "--smiles", args.smiles]
    ok, err = run("3. 합성 경로 예측 + 반응 분류 + 조건 + 산출율", pipe)
    results.append(("경로 예측", ok, err))

    # --- 4. Parrot 입력 생성 ---
    ok, err = run("4. 조건 예측 모델 입력 생성",
                  [os.path.join(SCRIPTS, "make_parrot_input.py"),
                   "--results", args.outdir, "--out", "parrot_input.txt"],
                  optional=True)
    results.append(("Parrot 입력 생성", ok, err))

    # --- 5. 통합 요약 ---
    ok, err = run("5. 결과 통합 요약 생성",
                  [os.path.join(SCRIPTS, "collect_findings.py"),
                   "--results", args.outdir])
    results.append(("통합 요약", ok, err))

    # --- 6. 보고서 지시서 ---
    # 지시서는 기본 결과 폴더일 때만 report/BRIEF.md 에 쓴다.
    # 테스트용으로 --outdir 을 따로 준 실행이 진짜 지시서를 덮어쓰면 안 된다.
    if os.path.basename(os.path.normpath(args.outdir)) == "results":
        brief_out = os.path.join("report", "BRIEF.md")
    else:
        brief_out = os.path.join(args.outdir, "BRIEF.md")
        print("  (결과 폴더가 기본값이 아니므로 지시서를 %s 에 씁니다.\n"
              "   report/BRIEF.md 는 건드리지 않습니다.)" % brief_out)

    ok, err = run("6. 보고서 작성 지시서 생성",
                  [os.path.join(SCRIPTS, "make_brief.py"),
                   "--results", args.outdir,
                   "--out", brief_out])
    results.append(("보고서 지시서", ok, err))

    # --- 요약 ---
    print(f"\n{'=' * 60}")
    print("  실행 요약")
    print(f"{'=' * 60}")
    for label, ok_, err_ in results:
        mark = "성공" if ok_ else "실패"
        print(f"  [{mark}] {label}" + (f"  — {err_}" if err_ else ""))

    brief = os.path.join(HERE, "report", "BRIEF.md")
    print()
    if os.path.isfile(brief):
        print("다음 단계: 보고서 작성")
        print(f"  1) {os.path.relpath(brief, HERE)} 를 읽는다")
        print("  2) report/report.md 에 보고서를 쓴다")
        print("  3) 아래 명령으로 docx 를 만든다")
        print(f"     python {os.path.relpath(os.path.join(SCRIPTS, 'make_report.py'), HERE)}"
              " --md report/report.md --out \"report/보고서.docx\""
              " --figures-root results --max-pages 20")
    else:
        print("보고서 지시서가 생성되지 않았습니다. 위 실패 항목을 확인하세요.")


if __name__ == "__main__":
    main()

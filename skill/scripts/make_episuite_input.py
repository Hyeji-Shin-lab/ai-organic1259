"""EPI Suite 배치 모드용 SMILES 입력 파일을 만든다.

MOPAC 인덱스(mopac/index.json)에 있는 분자들의 SMILES 를 한 줄에 하나씩
적은 텍스트 파일과, 줄 번호 대응표를 생성한다.

EPI Suite 는 출력에서 SMILES 표기를 바꾸므로(Cl->CL 등) 결과를 되읽을 때는
문자열이 아니라 줄 순서로 연결해야 한다. 그래서 대응표를 함께 남긴다.

사용법:
    python skill/scripts/make_episuite_input.py --results results
"""
import argparse, json, os


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--index", default="mopac/index.json",
                    help="MOPAC 인덱스 (분자 목록과 SMILES)")
    ap.add_argument("--outdir", default="episuite")
    a = ap.parse_args()

    if not os.path.isfile(a.index):
        raise SystemExit(
            "분자 목록을 찾을 수 없음: %s\n"
            "먼저 make_mopac.py 를 실행해 분자 목록을 만들어야 한다." % a.index)

    d = json.load(open(a.index, encoding="utf-8"))
    items = d if isinstance(d, list) else d.get("molecules", d.get("items", []))
    if not items:
        raise SystemExit("분자 목록이 비어 있음: " + a.index)

    os.makedirs(a.outdir, exist_ok=True)
    txt = os.path.join(a.outdir, "episuite_input.txt")
    idx = os.path.join(a.outdir, "index.md")

    # EPI Suite 는 윈도우 프로그램이므로 CRLF 로 쓴다. SMILES 는 ASCII 다.
    with open(txt, "w", encoding="ascii", newline="\r\n") as fh:
        for m in items:
            fh.write(m["smiles"] + "\n")

    rows = ["| 줄 | 분자 | SMILES | 반응 유형 | 관련 단계 |",
            "|---|---|---|---|---|"]
    for i, m in enumerate(items, 1):
        rows.append("| %d | %s | `%s` | %s | %s |" % (
            i, os.path.splitext(m["file"])[0], m["smiles"],
            m.get("reaction_class") or "—",
            ", ".join(m.get("steps", [])) or "—"))

    with open(idx, "w", encoding="utf-8") as fh:
        fh.write("# EPI Suite 입력 분자 목록\n\n"
                 "`episuite_input.txt` 의 줄 번호가 아래 표의 줄 번호와 같다.\n"
                 "EPI Suite 는 출력에서 SMILES 표기를 바꾸므로, 결과는 반드시\n"
                 "줄 순서로 연결해야 한다(`parse_episuite.py` 가 처리한다).\n\n"
                 + "\n".join(rows) + "\n")

    print("%d개 분자의 SMILES 기록: %s" % (len(items), txt))
    print("대응표: %s" % idx)
    print()
    print("다음 단계: EPI Suite 를 실행하고")
    print("  Batch Mode > Batch File Input Using SMILE Strings > StringFormat")
    print("  > 위 입력 파일 선택 > Summary Output > Start Batch")
    print("결과 EPIBAT01.OUT 을 %s 로 옮긴 뒤 parse_episuite.py 를 실행한다." % a.outdir)


if __name__ == "__main__":
    main()

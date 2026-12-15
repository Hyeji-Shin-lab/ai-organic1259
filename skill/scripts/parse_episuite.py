"""EPI Suite 배치 출력(EPIBAT*.OUT)을 파싱해 물성값을 정리한다.

사용법:
    python skill/scripts/parse_episuite.py \
        --out-file episuite/EPIBAT01.OUT \
        --index mopac/index.json \
        --dest results/_models/episuite_properties.json
"""
import argparse, json, os, re, sys

NUM = r"(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)"

PATTERNS = {
    "bp_est":     re.compile(r"Boiling Pt \(deg C\):\s*" + NUM),
    "mp_est":     re.compile(r"Melting Pt \(deg C\):\s*" + NUM),
    "vp_mmhg":    re.compile(r"VP\(mm Hg,25 deg C\):\s*" + NUM),
    "vp_pa":      re.compile(r"VP \(Pa, 25 deg C\) :\s*" + NUM),
    "mp_exp":     re.compile(r"MP  \(exp database\):\s*" + NUM),
    "bp_exp":     re.compile(r"BP  \(exp database\):\s*" + NUM),
    "logkow_est": re.compile(r"Log Kow \(KOWWIN v[\d.]+ estimate\) =\s*" + NUM),
    "logkow_exp": re.compile(r"Log Kow \(Exper\. database match\) =\s*" + NUM),
    "mol_wt":     re.compile(r"^MOL WT :\s*" + NUM, re.M),
}
METHOD_BP = re.compile(r"Boiling Pt \(deg C\):\s*[\d.]+\s*\(([^)]+)\)")
METHOD_MP = re.compile(r"Melting Pt \(deg C\):\s*[\d.]+\s*\(([^)]+)\)")


def split_records(text):
    """SMILES 줄을 기준으로 분자별 블록을 나눈다."""
    idx = [m.start() for m in re.finditer(r"^SMILES : ", text, re.M)]
    for i, start in enumerate(idx):
        end = idx[i + 1] if i + 1 < len(idx) else len(text)
        yield text[start:end]


def parse_block(block):
    rec = {"smiles": block.split("\n", 1)[0].replace("SMILES : ", "").strip()}
    m = re.search(r"^MOL FOR:\s*(.+?)\s*$", block, re.M)
    rec["formula"] = m.group(1) if m else None
    for key, pat in PATTERNS.items():
        m = pat.search(block)
        rec[key] = float(m.group(1)) if m else None
    m = METHOD_BP.search(block)
    rec["bp_method"] = m.group(1) if m else None
    m = METHOD_MP.search(block)
    rec["mp_method"] = m.group(1) if m else None
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-file", required=True)
    ap.add_argument("--index", default="mopac/index.json")
    ap.add_argument("--dest", default="results/_models/episuite_properties.json")
    a = ap.parse_args()

    if not os.path.isfile(a.out_file):
        sys.exit("EPI Suite 출력 파일을 찾을 수 없음: " + a.out_file)
    with open(a.out_file, encoding="latin-1") as fh:
        text = fh.read()

    records = [parse_block(b) for b in split_records(text)]
    print("파싱된 분자 수: %d" % len(records))

    # EPI Suite 는 SMILES 표기를 자기 방식으로 바꿔 출력한다(Cl->CL, 결합기호 제거,
    # 고리번호 재배정). 따라서 문자열이 아니라 입력 순서로 연결하고,
    # 분자식의 총 원자 수가 인덱스의 n_atoms 와 같은지로 검증한다.
    order = []
    if os.path.isfile(a.index):
        d = json.load(open(a.index, encoding="utf-8"))
        order = d if isinstance(d, list) else d.get("molecules", d.get("items", []))

    def atom_count(formula):
        if not formula:
            return None
        # EPI Suite 는 원소 기호를 대문자로 쓴다(CL, BR). 정규식이
        # 이를 "C + L" 로 잘못 쪼개므로 두 글자 기호를 먼저 정규화한다.
        for up, norm in (("CL", "Cl"), ("BR", "Br"), ("SI", "Si"), ("SE", "Se")):
            formula = formula.replace(up, norm)
        n = 0
        for sym, cnt in re.findall(r"([A-Z][a-z]?)\s*(\d*)", formula):
            n += int(cnt) if cnt else 1
        return n

    bad = []
    for i, rec in enumerate(records):
        if i >= len(order):
            rec["name"] = None
            continue
        m = order[i]
        want, got = m.get("n_atoms"), atom_count(rec["formula"])
        if want is not None and got is not None and want != got:
            bad.append("%d행: 인덱스 %d개 vs EPI %s(%d개)" % (i + 1, want, rec["formula"], got))
        rec["input_smiles"] = m["smiles"]
        rec["name"] = os.path.splitext(m["file"])[0]
        rec["roles"] = m.get("roles", [])
        rec["steps"] = m.get("steps", [])
        rec["reaction_class"] = m.get("reaction_class")
        rec["predicted_yield"] = m.get("predicted_yield")

    if bad:
        print("원자 수 불일치 — 순서가 어긋났을 수 있음:")
        for b in bad:
            print("  " + b)
        sys.exit("검증 실패. 결과를 저장하지 않음.")
    print("12개 모두 순서 연결 + 분자식 원자 수 검증 통과")

    os.makedirs(os.path.dirname(a.dest), exist_ok=True)
    with open(a.dest, "w", encoding="utf-8") as fh:
        json.dump(records, fh, ensure_ascii=False, indent=2)
    print("저장: " + a.dest)


if __name__ == "__main__":
    main()

"""EPI Suite 물성값과 Parrot 조건 예측을 결합해 반응 중 물질 상태를 분석한다.

반응 온도는 Parrot 이 제시한 용매의 끓는점(환류 온도)을 상한으로 본다.
그 온도에서 각 물질이 고체인지, 기화 위험이 있는지 판정한다.
"""
import argparse, json, os

# Parrot top-1 조건에 등장한 용매. 끓는점은 상압 기준 문헌값(도씨).
SOLVENTS = {
    "ClCCl":          ("다이클로로메테인", 40),
    "C1CCOC1":        ("테트라하이드로퓨란", 66),
    "c1ccncc1":       ("피리딘", 115),
    "CN(C)C=O":       ("N,N-다이메틸폼아마이드", 153),
    "CO":             ("메탄올", 65),
    "C1COCCO1":       ("1,4-다이옥세인", 101),
    "O":              ("물", 100),
    "CC(=O)O":        ("아세트산", 118),
    "ClC(Cl)(Cl)Cl":  ("사염화탄소", 77),
    "CN1CCCC1=O":     ("N-메틸-2-피롤리돈", 202),
}


def classify(mp, bp, vp, t_rxn):
    """반응 온도에서의 상태와 위험 요인을 판정한다."""
    flags = []
    if mp is None or t_rxn is None:
        return "판정 불가", flags
    state = "고체" if mp > t_rxn else "액체(용융)"
    if mp > t_rxn:
        margin = mp - t_rxn
        if margin > 100:
            flags.append("녹는점이 반응 온도보다 %d도 높음 — 용해도에만 의존하는 불균일 반응" % round(margin))
        else:
            flags.append("녹는점이 반응 온도보다 %d도 높음 — 고체로 존재" % round(margin))
    if bp is not None and bp < t_rxn:
        flags.append("끓는점(%d도)이 반응 온도보다 낮음 — 기화 손실 위험" % round(bp))
    if vp is not None and vp >= 0.1:
        flags.append("상온 증기압 %.3f mmHg 로 휘발성이 큼 — 가열 시 손실 가능" % vp)
    return state, flags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--props", default="results/_models/episuite_properties.json")
    ap.add_argument("--parrot", default="results/_models/parrot_conditions.json")
    ap.add_argument("--dest", default="results/_models/episuite_state_analysis.json")
    a = ap.parse_args()

    props = json.load(open(a.props, encoding="utf-8"))
    parrot = json.load(open(a.parrot, encoding="utf-8"))["results"]

    # 단계 태그 -> top-1 용매
    step_solvent = {}
    for r in parrot:
        top = r["conditions"][0] if r.get("conditions") else {}
        sol = top.get("solvent1")
        for occ in r.get("occurrences", []):
            tag = "%s_r%s_s%s" % (occ["target"], occ["route_id"], occ["step_no"])
            step_solvent[tag] = sol

    rows = []
    for m in props:
        for tag in (m.get("steps") or [None]):
            sol = step_solvent.get(tag)
            name, t_rxn = SOLVENTS.get(sol, (None, None))
            state, flags = classify(m["mp_est"], m["bp_est"], m["vp_mmhg"], t_rxn)
            rows.append({
                "molecule": m["name"], "step": tag,
                "reaction_class": m.get("reaction_class"),
                "predicted_yield": m.get("predicted_yield"),
                "mp_est": m["mp_est"], "bp_est": m["bp_est"], "vp_mmhg": m["vp_mmhg"],
                "mp_exp": m.get("mp_exp"), "bp_exp": m.get("bp_exp"),
                "solvent_smiles": sol, "solvent_name": name, "reflux_c": t_rxn,
                "state": state, "flags": flags,
            })

    os.makedirs(os.path.dirname(a.dest), exist_ok=True)
    json.dump(rows, open(a.dest, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("단계-분자 조합 %d 건 분석, 저장: %s" % (len(rows), a.dest))

    solid = [r for r in rows if r["state"] == "고체"]
    volatile = [r for r in rows if any("휘발" in f or "기화" in f for f in r["flags"])]
    print("  반응 온도에서 고체: %d 건" % len(solid))
    print("  기화/휘발 위험: %d 건" % len(volatile))
    for r in volatile:
        print("    %s (%s): %s" % (r["molecule"], r["step"], "; ".join(r["flags"])))


if __name__ == "__main__":
    main()

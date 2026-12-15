"""추가 분석 결과를 보고서용 해설 문서로 정리한다.

results/_models/ 의 JSON 을 읽어 두 문서를 만든다.
  - askcos_notes.md    : ASKCOS 조건 예측과 Parrot 과의 대조
  - episuite_notes.md  : 물성 기반 반응 중 물질 상태 분석

사용법:
    python skill/scripts/make_analysis_notes.py --results results
"""
import argparse, collections, json, os

SOLVENT_NAMES = {
    "ClCCl": "다이클로로메테인", "C1CCOC1": "테트라하이드로퓨란",
    "c1ccncc1": "피리딘", "CN(C)C=O": "N,N-다이메틸폼아마이드",
    "CO": "메탄올", "C1COCCO1": "1,4-다이옥세인", "O": "물",
    "CC(=O)O": "아세트산", "ClC(Cl)(Cl)Cl": "사염화탄소",
    "CN1CCCC1=O": "N-메틸-2-피롤리돈", "CCO": "에탄올",
    "CC#N": "아세토나이트릴", "CS(C)=O": "다이메틸설폭사이드",
    "Cc1ccccc1": "톨루엔", "CCOC(C)=O": "에틸 아세테이트",
}


def load_labels(path="targets/molecule_labels.json"):
    """mol_NN -> 보고서에 쓸 화학적 표현. 없으면 빈 사전."""
    if os.path.isfile(path):
        return json.load(open(path, encoding="utf-8"))
    return {}


LABELS = {}


def say(name):
    """내부 식별자를 보고서에 쓸 수 있는 표현으로 바꾼다."""
    v = LABELS.get(name)
    return ("%s (%s)" % (v["label"], name)) if v else name


def load(path):
    return json.load(open(path, encoding="utf-8")) if os.path.isfile(path) else None


def fmt(v, d=1):
    return "—" if v is None else ("%.*f" % (d, v))


def askcos_notes(ak, pa):
    L = ["# ASKCOS 조건 예측과 Parrot 과의 대조", "",
         "공지가 지정한 합성 조건 예측 모델 두 종을 모두 실행하여 같은 반응에",
         "대해 서로 다른 모델이 무엇을 제시하는지 비교하였다.", "",
         "## 실행 내용", ""]
    res = ak["results"]
    models = collections.Counter(x.get("model", "GRAPH") for x in res)
    L += ["- 모델: ASKCOS context_recommender v2 (%s)" % ak.get("source", ""),
          "- 실행 방식: Docker 컨테이너로 서비스를 띄우고 HTTP 로 질의",
          "- 대상: 탐색된 모든 경로에서 중복을 제거한 반응 %d 건" % len(res),
          "- 각 반응마다 상위 3개 조건을 받았다.", ""]

    L += ["### GRAPH 모델의 분자 크기 한계 (실제로 겪은 모델 실패)", "",
          "ASKCOS v2 에는 GRAPH 와 FP 두 모델이 있다. GRAPH 를 먼저 질의하였으나",
          "일부 반응에서 서버가 500 오류를 냈다. 컨테이너 로그를 확인한 결과",
          "원인은 그래프 인코딩 단계의 배열 범위 초과였다.", "",
          "```",
          "IndexError: index 65 is out of bounds for axis 0 with size 65",
          "  encode_features_atommapped(f, s, isrand)",
          "```", "",
          "원자 수가 많은 분자에서 고정 크기 배열을 넘어선 것이다. 큰 분자가",
          "몰려 있는 아베마시클립 관련 단계가 여기 해당하였다. 그래프 인코딩을",
          "하지 않는 FP 모델로 전환하여 나머지를 처리하였다.", ""]
    L += ["| 응답 모델 | 반응 수 |", "|---|---|"]
    for m, n in models.most_common():
        L.append("| %s | %d |" % (m, n))
    L += ["", "이는 모델의 구조적 한계이지 설치나 입력의 문제가 아니다.", ""]

    tops = [x["conditions"][0] for x in res if x.get("conditions")]
    temps = sorted(c["temperature_c"] for c in tops if c.get("temperature_c") is not None)
    if temps:
        L += ["## 예측 반응 온도", "",
              "Parrot 은 촉매·용매·시약만 제시하고 온도를 주지 않는다.",
              "ASKCOS 는 **반응 온도를 숫자로** 예측한다는 점이 다르다.", "",
              "| 항목 | 값 |", "|---|---|",
              "| 예측값이 있는 반응 | %d 건 |" % len(temps),
              "| 최저 | %.0f도 |" % temps[0],
              "| 중앙값 | %.0f도 |" % temps[len(temps) // 2],
              "| 최고 | %.0f도 |" % temps[-1],
              "| 0도 미만 | %d 건 |" % sum(1 for t in temps if t < 0),
              "| 0~50도 | %d 건 |" % sum(1 for t in temps if 0 <= t < 50),
              "| 50도 이상 | %d 건 |" % sum(1 for t in temps if t >= 50), ""]

    if pa:
        pc = collections.Counter()
        for r in pa["results"]:
            t = r["conditions"][0] if r.get("conditions") else {}
            if t.get("solvent1"):
                pc[t["solvent1"]] += 1
        ac = collections.Counter()
        for c in tops:
            for g in c.get("agents", []):
                sm = g.get("smiles")
                if sm in SOLVENT_NAMES:
                    ac[sm] += 1
        keys = [k for k, _ in (pc + ac).most_common(8)]
        L += ["## 두 모델이 제시한 용매 비교", "",
              "| 용매 | Parrot (top-1) | ASKCOS (top-1) |", "|---|---|---|"]
        for k in keys:
            L.append("| %s | %d회 | %d회 |"
                     % (SOLVENT_NAMES.get(k, k), pc.get(k, 0), ac.get(k, 0)))
        L += ["", "두 모델이 독립적으로 학습되었음에도 자주 제시하는 용매가",
              "겹친다면, 그 조건은 상대적으로 신뢰할 만하다고 볼 근거가 된다.",
              "반대로 한쪽에만 나타나는 용매는 검토가 필요하다.", ""]
    return "\n".join(L) + "\n"


def episuite_notes(props, rows):
    L = ["# EPI Suite 물성 기반 반응 중 물질 상태 분석", "",
         "공지의 추가 점수 항목 \"EPIsuite를 이용한 BP, MP 등을 바탕으로 생성된",
         "물질의 상태 분석(예: 고체화 되거나 기화되서 반응이 어려워지는 경우)\"",
         "에 해당한다.", "",
         "## 실행 내용", "",
         "- 프로그램: EPI Suite 4.11 (US EPA) + 2017년 7월 업데이트 40개 파일 적용",
         "- 사용 모듈: MPBPWIN v1.43 (녹는점·끓는점·증기압 추정)",
         "- 실행 방식: Batch Mode > Batch File Input Using SMILE Strings, StringFormat",
         "- 파싱: `skill/scripts/parse_episuite.py` — EPI Suite 가 SMILES 표기를 바꿔",
         "  출력하므로 입력 순서로 연결하고 분자식 원자 수로 검증한다.",
         "- 상태 판정: `skill/scripts/analyze_state.py`", "",
         "**반응 온도의 근거**: ASKCOS 가 예측한 반응 온도를 우선 사용한다.",
         "ASKCOS 예측값이 없는 단계만 Parrot 이 제시한 용매의 끓는점(환류 온도)을",
         "상한으로 보아 추정한다. 어느 쪽을 썼는지는 자료에 기록되어 있다.", "",
         "## 자료 A — 중간체의 추정 물성", "",
         "| 물질 | 분자량 | 녹는점(도) | 끓는점(도) | 증기압(mmHg, 25도) | 반응 유형 |",
         "|---|---|---|---|---|---|"]
    for m in props:
        L.append("| %s | %s | %s | %s | %s | %s |" % (
            say(m["name"]), fmt(m["mol_wt"]), fmt(m["mp_est"]), fmt(m["bp_est"]),
            fmt(m["vp_mmhg"], 4), m.get("reaction_class") or "—"))

    L += ["", "## 자료 B — 반응 온도에서의 물질 상태", "",
          "| 물질 | 단계 | 예측 용매 | 반응 온도 | 온도 근거 | 녹는점 | 상태 |",
          "|---|---|---|---|---|---|---|"]
    for x in sorted(rows, key=lambda z: z["molecule"]):
        L.append("| %s | %s | %s | %s도 | %s | %s | %s |" % (
            say(x["molecule"]), x["step"] or "—", x.get("solvent_name") or "—",
            fmt(x.get("reaction_temp_c"), 0), x.get("temp_source") or "—",
            fmt(x["mp_est"], 0), x["state"]))

    solid = [r for r in rows if r["state"] == "고체"]
    conf = [r for r in rows if r.get("condition_conflict")]
    vol = [r for r in rows if any("휘발" in f for f in r["flags"])]
    gaps = [r["mp_est"] - r["reaction_temp_c"] for r in rows
            if r.get("mp_est") is not None and r.get("reaction_temp_c") is not None]

    L += ["", "## 주요 발견", ""]
    if vol:
        v = vol[0]
        L += ["### 1. 휘발성 반응물과 고체 반응물을 함께 가열하는 단계가 있다", "",
              "%s 가 참여하는 단계에서, 이 물질의 상온 증기압은 %.4f mmHg 로"
              % (say(v["molecule"]), v["vp_mmhg"]),
              "12종 중 가장 크다. 나머지 대부분은 소수점 넷째 자리까지 0이다.",
              "같은 단계의 짝 반응물은 녹는점이 반응 온도보다 훨씬 높아 고체로",
              "남는다. 가열하면 한쪽은 기상으로 빠져나가려 하고 다른 쪽은 녹지",
              "않은 채 남는 조합이다.", "",
              "문헌에 보고된 이 단계의 분리 수율이 66% 에 그친 것과 연결지어",
              "해석할 수 있다. 다만 이는 가능한 설명 중 하나이며 실험으로",
              "규명한 것은 아니다.", ""]
    if gaps:
        L += ["### 2. %d건 중 %d건이 반응 온도에서 고체다" % (len(rows), len(solid)), "",
              "녹는점이 반응 온도보다 평균 **%.0f도** 높다(범위 %+.0f ~ %+.0f도)."
              % (sum(gaps) / len(gaps), min(gaps), max(gaps)),
              "", "반응이 불가능하다는 뜻이 아니라 **용해도에 의존하는 불균일계**라는",
              "뜻이다. 경로·조건·산출율 모델은 모두 반응물이 균일하게 녹아 있다고",
              "전제하지만 실제로는 용해도가 율속이 될 수 있다. 공용매 추가나",
              "가압 가열을 검토해야 하는 지점이다.", ""]
    if conf:
        L += ["### 3. 두 조건 모델이 상충하는 단계가 있다", "",
              "ASKCOS 가 예측한 반응 온도가 Parrot 이 제시한 용매의 끓는점보다",
              "높은 경우가 **%d건** 있었다. 상압에서는 양립할 수 없는 조건이다." % len(conf),
              "", "| 물질 | 단계 | Parrot 용매(끓는점) | ASKCOS 예측 온도 |",
              "|---|---|---|---|"]
        for r in conf:
            L.append("| %s | %s | %s (%.0f도) | %.0f도 |" % (
                say(r["molecule"]), r["step"], r["solvent_name"],
                r["reflux_c"], r["askcos_temp_c"]))
        L += ["", "밀폐 가열을 전제한 것이거나, 두 모델 중 하나가 틀린 것이다.",
              "어느 쪽이든 **이 단계는 조건을 그대로 쓰면 안 되고 실험자가",
              "판단해야 한다.** 조건 예측 모델을 하나만 돌렸다면 드러나지 않았을",
              "문제이며, 두 모델을 교차 검증한 데서 얻은 결과다.", ""]

    have = [m for m in props if m.get("mp_exp") is not None]
    if have:
        m = have[0]
        L += ["### 4. 추정값의 정확도 — 표본 %d건의 한계" % len(have), "",
              "%d종 중 EPI Suite 내장 실험 데이터베이스에 측정값이 있는 것은"
              % len(props), "**%d종뿐**이다." % len(have), "",
              "| 물성 | 추정 | 실측 | 오차 |", "|---|---|---|---|",
              "| 녹는점 | %.1f도 | %.1f도 | **%+.1f도** |"
              % (m["mp_est"], m["mp_exp"], m["mp_est"] - m["mp_exp"])]
        if m.get("bp_exp"):
            L.append("| 끓는점 | %.1f도 | %.1f도 | %+.1f도 (%.1f%%) |" % (
                m["bp_est"], m["bp_exp"], m["bp_est"] - m["bp_exp"],
                abs(m["bp_est"] - m["bp_exp"]) / m["bp_exp"] * 100))
        L += ["", "끓는점은 쓸 만하나 녹는점 오차가 크다. 녹는점 추정이 끓는점보다",
              "어렵다는 것은 알려진 사실이며, 위 상태 판정도 이 정도의 불확실성을",
              "안고 있다고 보아야 한다.", "",
              "표본이 적으므로 이 오차를 전체의 정확도로 일반화할 수 없다.",
              "보고서에 쓸 때 **\"측정값이 있는 %d종에 한한 비교\"** 라고 명시할 것."
              % len(have), ""]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    a = ap.parse_args()
    md = os.path.join(a.results, "_models")
    global LABELS
    LABELS = load_labels()

    ak, pa = load(os.path.join(md, "askcos_conditions.json")), load(
        os.path.join(md, "parrot_conditions.json"))
    if ak:
        with open(os.path.join(md, "askcos_notes.md"), "w", encoding="utf-8") as fh:
            fh.write(askcos_notes(ak, pa))
        print("생성: %s/askcos_notes.md" % md)

    props = load(os.path.join(md, "episuite_properties.json"))
    rows = load(os.path.join(md, "episuite_state_analysis.json"))
    if props and rows:
        with open(os.path.join(md, "episuite_notes.md"), "w", encoding="utf-8") as fh:
            fh.write(episuite_notes(props, rows))
        print("생성: %s/episuite_notes.md" % md)


if __name__ == "__main__":
    main()

"""ASKCOS context_recommender 서비스에 반응을 질의해 조건을 받아온다.

전제: 서비스가 localhost:9901 에서 돌고 있어야 한다(README 3단계).
표준 라이브러리만 쓴다.

사용법:
    python skill/scripts/run_askcos.py --results results
"""
import argparse, json, os, sys, time, urllib.error, urllib.request

BASE = "http://localhost:9901"
HEALTH = BASE + "/health"
# GRAPH 모델이 먼저다. 다만 원자 수가 많은 분자에서
# "IndexError: index 65 is out of bounds" 로 500 을 낸다(ASKCOS 쪽 버그).
# 그때는 그래프 인코딩을 하지 않는 FP 모델로 넘어간다.
MODELS = [("GRAPH", BASE + "/api/v2/condition/GRAPH"),
          ("FP", BASE + "/api/v2/condition/FP")]


def post(url, payload, timeout=120):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--map", default="parrot_input.txt.map.json",
                    help="반응 목록과 단계 대응표 (make_parrot_input.py 가 만든다)")
    ap.add_argument("--results", default="results")
    ap.add_argument("--n-conditions", type=int, default=3)
    ap.add_argument("--dest", default=None)
    a = ap.parse_args()

    # 서비스 확인
    try:
        with urllib.request.urlopen(HEALTH, timeout=10) as r:
            print("서비스 확인: " + r.read().decode("utf-8").strip())
    except Exception as e:
        sys.exit("ASKCOS 서비스에 연결할 수 없습니다(%s).\n"
                 "docker 컨테이너가 떠 있는지 확인하십시오:\n"
                 "    docker ps | Select-String context_recommender" % e)

    if not os.path.isfile(a.map):
        sys.exit("반응 목록이 없습니다: %s\n"
                 "먼저 실행하십시오: python skill/scripts/make_parrot_input.py --results %s"
                 % (a.map, a.results))

    entries = json.load(open(a.map, encoding="utf-8"))
    dest = a.dest or os.path.join(a.results, "_models", "askcos_conditions.json")

    # 이미 성공한 반응은 다시 묻지 않는다. 서비스가 불안정하므로
    # 여러 번 나누어 실행할 수 있어야 한다.
    done = {}
    if os.path.isfile(dest):
        try:
            prev = json.load(open(dest, encoding="utf-8"))
            for r in prev.get("results", []):
                if r.get("conditions"):
                    done[r["rxn_smiles"]] = r
        except Exception:
            pass
    if done:
        print("이미 받아둔 반응 %d 건은 건너뜁니다." % len(done))

    todo = [e for e in entries if e["rxn_smiles"] not in done]
    print("질의할 반응: %d 건 (전체 %d)" % (len(todo), len(entries)))

    out, failed = list(done.values()), []
    t0 = time.time()
    for i, e in enumerate(todo, 1):
        rxn = e["rxn_smiles"]
        res, used, last_err = None, None, None
        for name, url in MODELS:
            try:
                res = post(url, {"smiles": rxn, "reagents": [],
                                 "n_conditions": a.n_conditions})
                used = name
                break
            except Exception as exc:
                last_err = "%s: %s" % (name, str(exc)[:120])
        if res is None:
            failed.append({"rxn_smiles": rxn, "error": last_err})
            print("  [%2d/%d] 실패 — %s" % (i, len(todo), last_err))
            continue

        conds = []
        for rank, c in enumerate(res if isinstance(res, list) else [], 1):
            agents = c.get("agents") or []
            conds.append({
                "rank": "top-%d" % rank,
                "agents": [{"smiles": g.get("smi_or_name"), "role": g.get("role")}
                           for g in agents],
                "temperature_c": (round(c["temperature"] - 273.15, 1)
                                  if isinstance(c.get("temperature"), (int, float))
                                  else None),
                "score": c.get("score"),
            })
        out.append({"rxn_smiles": rxn, "conditions": conds, "model": used,
                    "occurrences": e.get("occurrences", [])})
        print("  [%2d/%d] 조건 %d개 (%s)" % (i, len(todo), len(conds), used))

    os.makedirs(os.path.dirname(dest), exist_ok=True)
    json.dump({"n_reactions": len(entries), "n_succeeded": len(out),
               "n_failed": len(failed),
               "source": "ASKCOS context_recommender v2 (GRAPH 우선, 실패 시 FP)",
               "endpoint": BASE, "failures": failed, "results": out},
              open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    print()
    print("성공 %d / 실패 %d, %.0f초 소요" % (len(out), len(failed), time.time() - t0))
    print("저장: " + dest)
    if out:
        temps = [c["temperature_c"] for r in out for c in r["conditions"]
                 if c["temperature_c"] is not None]
        if temps:
            print("예측 온도 범위: %.0f ~ %.0f도 (중앙값 %.0f도)"
                  % (min(temps), max(temps), sorted(temps)[len(temps) // 2]))


if __name__ == "__main__":
    main()

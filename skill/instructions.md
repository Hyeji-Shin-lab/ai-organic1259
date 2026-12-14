---
name: synthesis-route-report
description: 물질 정보(이름과 SMILES)를 입력받아 AI 모델로 합성 경로·합성 조건·산출율을 예측하고, 구조 이미지가 포함된 한국어 보고서(docx)를 생성한다
tools: [shell, read, write]
---

# 합성 경로 예측 및 보고서 작성

물질 정보가 주어지면 **합성 경로 → 반응 유형 분류 → 합성 조건 → 산출율** 순으로
예측하고, 결과를 종합한 보고서를 만든다.

자세한 지침은 같은 폴더의 `skill.md`에 있다. **보고서를 쓰기 전에 반드시 `skill.md`를
끝까지 읽어라.** 특히 문체 지침과 금지 사항을 지켜야 한다.

---

## 실행 전제

저장소 루트에서 실행한다. 파이썬은 필요한 패키지가 설치된 것을 쓴다
(아래 예시의 `PY` 를 그 파이썬 실행 파일 경로로 바꾼다).

**처음 한 번은 설정 파일을 만들어야 한다.** AiZynthFinder 는 데이터 파일의
절대 경로를 요구하므로, 컴퓨터마다 설정이 달라진다.

```
%PY% setup_config.py
```

데이터 폴더를 자동으로 찾아 `config.yml` 을 만든다. 찾지 못하면
`--data-dir <폴더>` 로 위치를 알려준다. 데이터가 아예 없으면
`download_public_data <폴더>` 로 먼저 내려받는다.

---

## 사용법

### 1. 새로운 물질의 합성 정보를 예측할 때

```bash
%PY% .agents/skills/synthesis-route-report/scripts/pipeline.py \
     --name <물질명> --smiles "<SMILES>" \
     --outdir results \
     --n-routes 3 --time-limit 300 --iteration-limit 500
```

산출율 모델이 아직 학습되지 않았으면 최초 1회 다음을 먼저 실행한다.

```bash
%PY% .agents/skills/synthesis-route-report/scripts/yield_drfp.py --validate
```

### 2. 결과를 하나로 모을 때

```bash
%PY% .agents/skills/synthesis-route-report/scripts/collect_findings.py --results results
```

`results/FINDINGS.md`가 만들어진다. **보고서 작성의 1차 자료다.**

### 3. 보고서를 작성할 때

`results/FINDINGS.md`와 각 물질의 `results/<물질명>/summary.md`를 모두 읽고,
`report/report.md`에 한국어 마크다운으로 작성한다.
목차는 `references/report_outline.md`, 문체는 `skill.md` 4절을 따른다.

그림은 `results/` 기준 상대 경로로 넣는다.

```markdown
![아베마시클립의 화학 구조](abemaciclib-literature/target.png)
```

### 4. docx로 변환할 때

```bash
%PY% .agents/skills/synthesis-route-report/scripts/make_report.py \
     --md report/report.md --out "report/보고서.docx" \
     --figures-root results --max-pages 20
```

---

## 반드시 지킬 것

1. 파이프라인을 실행하지 않고 보고서를 쓰지 않는다. 수치는 `FINDINGS.md`에서 가져온다.
2. 없는 수치를 만들어내지 않는다. 산출율이 "예측 미수행"인 단계에 임의의 값을 쓰지 않는다.
3. 조건 예측 출처가 `rule_based_fallback`이면 "문헌 표준 조건 참조값"으로 명시한다.
4. 사람이 입력한 경로(`사람 입력 경로`로 기록됨)를 AI 예측으로 서술하지 않는다.
5. 모델이 실패한 사실을 숨기지 않는다. 실패 기록은 한계점 절의 근거다.

---

## 산출물

| 파일 | 내용 |
|---|---|
| `results/<물질명>/target.png` | 대상 물질 구조 |
| `results/<물질명>/route_N/step_XX.png` | 단계별 반응식 그림 |
| `results/<물질명>/summary.md` | 물질별 상세 자료 |
| `results/FINDINGS.md` | 전체 통합 요약 |
| `report/보고서.docx` | 최종 보고서 |

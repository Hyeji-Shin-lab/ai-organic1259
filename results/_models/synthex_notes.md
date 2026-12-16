# Synthex 실행 인수인계 기록

실행일: 2026-12-17

## 설치

- Python 3.11.9 확인
- `uv` 설치 완료 (`uv 0.13.16`)
- `C:\Users\DS\synthex`에 `submission` 브랜치 복제 완료
- `uv sync --python 3.11 --frozen` 성공
- `uv sync --python 3.11 --frozen --extra manuscript` 성공

## 오프라인 데모

실행 명령:

```powershell
uv run python demo/run_demo.py
```

실행은 시작되었으나 다음 오류로 실패했다.

```text
ValueError: checkpoint digest mismatch: strategies.json
```

따라서 문서에서 기대한 `SynthEx offline demo: PASS`는 출력되지 않았다. 추측으로 파일을 수정하거나 체크포인트를 재생성하지 않았다.

## 설정 검증

`.env.example`을 확인한 결과 필요한 환경 변수는 다음과 같다.

- `GEMINI_API_KEY`
- `SYNTHEX_AIZYNTHFINDER_CONFIG`
- `SYNTHEX_ASSET_MANIFEST`

비밀값과 자산 매니페스트 형식을 임의로 채우지 않고 `.env`도 만들지 않았다. 다음 검증 명령은 환경 변수가 없어 중단됐다.

```powershell
uv run synthex config validate configs/synthex.manuscript.yml --assets
```

오류:

```text
synthex: error: required environment variable 'SYNTHEX_AIZYNTHFINDER_CONFIG' is not set
```

## 실제 Gemini 실행

실행하지 않았다. Gemini API 키가 제공되지 않았고, 인수인계 문서도 API 인증 전 단계까지만 수행하도록 안내한다.

## 다음 조치

1. `strategies.json` 체크포인트 digest 불일치 원인을 upstream 실행 환경 또는 배포 파일 기준으로 확인한다.
2. 사용자가 발급한 Gemini API 키와 `.env.example`에 정의된 자산 매니페스트 값을 제공하면 `.env`를 구성한다.
3. 설정 검증을 통과한 뒤에만 manuscript 대상 계획 실행을 진행한다.

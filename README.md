# 치이카와 개발팀 (chiikawa-team)

Claude Code 서브에이전트 5명이 **리서치 → 기획 → 스펙 → 개발 → QA**를 순서대로 수행하는 개인 AI 개발팀입니다.
`/dev-team <기능 설명>` 한 줄이면 각 담당이 `docs/` 파일로 바통을 넘기며 코드와 테스트, QA 리포트까지 만듭니다.

## 팀 구성

| 이름 | 역할 | 사용 AI | 출력 파일 |
|---|---|---|---|
| 치이카와 (chiikawa) | 리서치: 기술·관례·주의점 조사 | Claude + ChatGPT via Codex (외부 검토 1회) | `docs/01-research.md` |
| 하치와레 (hachiware) | 기획: 기획안 3개, 추천안, 리스크 | Claude | `docs/02-plan.md` |
| 우사기 (usagi) | 스펙: 구현 가능한 최종 개발 스펙서 | Claude + Gemini via agy (외부 검토 1회) | `docs/03-spec.md` |
| 랏코 (rakko) | 개발: 스펙대로 구현, 실패 시 재작업 | Claude | `src/`, `docs/04-dev-log.md` |
| 쿠리만쥬 (kurimanju) | QA: 테스트 케이스 설계, pytest 실행, 판정 | Claude | `docs/test-cases.md`, `tests/`, `docs/qa-report.md` |

에이전트 정의는 `.claude/agents/`, 파이프라인 규칙은 `.claude/skills/dev-team/SKILL.md`에 있습니다.

## 파이프라인

```mermaid
flowchart LR
    U([사용자 요청]) --> C[치이카와<br/>01-research.md]
    C --> H[하치와레<br/>02-plan.md]
    H --> S[우사기<br/>03-spec.md]
    S -->|--plan-only면 여기서 종료| R[랏코<br/>src/ + 04-dev-log.md]
    R --> K[쿠리만쥬<br/>tests/ + qa-report.md]
    K -->|STATUS: PASS| P([완료])
    K -->|STATUS: FAIL<br/>재작업 최대 3회| R
    K -->|STATUS: ENV_ERROR| E([즉시 중단<br/>설치 명령어 안내])
    R -->|스펙이 틀렸다| X([중단 후 사용자에게 보고])
```

- 각 단계가 끝나면 출력 파일이 실제로 생겼는지 확인한 뒤 다음 담당에게 넘깁니다.
- 재작업 3회 뒤에도 `FAIL`이면 남은 실패 항목을 보고하고 멈춥니다. `ENV_ERROR`는 재작업 횟수에 세지 않습니다.
- 패키지는 설치하지 않고, 필요한 설치 명령어만 보고합니다.

## QA 설계 포인트

- **테스트 케이스 표** (`docs/test-cases.md`): `TC ID | 분류 | 테스트 항목 | 사전 조건 | 입력값 | 기대 결과 | 실제 결과 | 판정(Pass/Fail) | 관련 스펙 항목`
  - TC 하나에 입력 1세트만 넣습니다. 실행 절차는 TC로 넣지 않습니다.
  - 스펙상 의도했지만 애매한 동작은 `(설계 확인 필요)`로 표시합니다.
  - 스펙 완료 기준의 모든 항목이 최소 1개 TC에 연결되어야 합니다.
- **pytest 자동화**: TC 하나에 테스트 함수 하나를 두고, 함수 이름에 TC ID를 넣습니다(`test_tc001_...`). 테스트를 통과시키려고 기대값을 바꾸지 않습니다.
- **qa-report 형식**: 테스트 요약(전체/통과/실패, 일시, 명령어)을 적고, 실패 항목마다 발생 위치, 재현 명령어, 기대 vs 실제, 추정 원인을 적습니다.
- **STATUS 판정**: 파일 마지막 줄이 항상 `STATUS: PASS` / `STATUS: FAIL` / `STATUS: ENV_ERROR` 중 하나입니다.
  - `ENV_ERROR`는 pytest가 없는 경우처럼 코드가 아닌 환경 문제일 때입니다.
  - 코드 실패와 환경 문제가 함께 있으면 `ENV_ERROR`를 우선합니다.
- **외부 AI 장애 대비책**: `tools/ask_gpt.py`와 `tools/ask_gemini.py`는 실패해도 예외를 내지 않습니다. `GPT_UNAVAILABLE: 이유` 또는 `GEMINI_UNAVAILABLE: 이유` 한 줄만 출력합니다.
  - 에이전트는 재시도하지 않고 혼자 작업을 마칩니다.
  - 스펙서에는 `### 외부 검토: Gemini` 섹션을 항상 두고, 검토하지 못했으면 `생략 (이유)`를 적습니다.
- **hook 자동 검사** (`.claude/settings.json`, `tools/hooks/`):
  - PostToolUse: `.py` 파일을 저장할 때마다 `python -m py_compile`로 검사합니다. 문법 오류가 있으면 Claude에게 돌려줘 바로 고치게 합니다.
  - Stop: 응답이 끝날 때 `src/`나 `tests/`가 바뀌었으면 `pytest`를 한 번 돌리고 통과/실패 수만 보여 줍니다.
- **버그 주입으로 재작업 루프 검증**: `divide`의 0 나누기 처리를 일부러 망가뜨린 뒤 QA부터 다시 돌렸습니다. 결과는 `FAIL`(5건) → 랏코 재작업 1회차 → 재검증 `PASS` 순서였습니다.

## 사용법

```text
/dev-team 숫자 2개를 입력받아 사칙연산하는 간단한 파이썬 모듈과 예외 처리를 만들어 줘.
/dev-team --plan-only 간단한 투두리스트 CLI 앱      # 리서치·기획·스펙까지만
```

각 문서의 `## [대사]`(캐릭터 대사)와 `## [결과물]`(업무 내용)은 분리되어 있습니다. 대사만 말풍선 글자로 보려면 아래 명령을 씁니다.

```bash
python tools/speak.py --all              # 01~04, qa-report 순서로 대사만 출력
python tools/speak.py docs/02-plan.md    # 한 파일만
python tools/speak.py --tts --all        # 등록된 소리가 없는 대사는 edge-tts로 읽기 (pip install edge-tts)
```

명대사와 기합 소리는 `sounds/lines.json`에 `"대사 문구": "파일명.mp3"`로 등록합니다. 등록했는데 파일이 없으면 `SOUND_MISSING: 파일명`을 출력합니다.

테스트 실행:

```bash
python -m pytest tests/ -v
```

필요 환경: Python 3.12, pytest 7 이상(`pytest.ini`의 `pythonpath` 때문).
선택 사항: `edge-tts`, Codex CLI, Antigravity CLI(`agy`).

## 실행 예시: 사칙연산 모듈

| 항목 | 결과 |
|---|---|
| 산출물 | `src/calculator.py`, `tests/test_calculator.py` |
| 테스트 케이스 | TC-001 ~ TC-051 (51건) |
| pytest | 54 passed (계산기 51 + 음성 도구 3) |
| 최종 판정 | `STATUS: PASS` |
| 재작업 횟수 | 1회 (버그 주입 검증 → 재작업 1회차에서 수정) |
| 외부 검토 | ChatGPT 반영, Gemini 생략 (`GEMINI_UNAVAILABLE: agy CLI를 찾을 수 없음`) |

## 비고

- 캐릭터 설정은 **비상업 개인 팬 프로젝트**로 사용했습니다. 원작 캐릭터에 대한 권리는 원저작자에게 있습니다.
- 음성 파일(`sounds/*.mp3`)과 TTS 캐시(`.cache/`)는 저장소에 포함하지 않습니다. `sounds/lines.json` 매핑만 포함합니다.

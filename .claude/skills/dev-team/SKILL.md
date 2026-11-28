---
name: dev-team
description: 사용자가 /dev-team으로 개발 요청을 주면 치이카와 개발팀 서브에이전트 5명(chiikawa → hachiware → usagi → rakko → kurimanju)을 순서대로 호출해 리서치부터 QA까지 진행한다. --plan-only를 주면 스펙서까지만 만든다.
---

# /dev-team: 치이카와 개발팀 파이프라인

`$ARGUMENTS`(사용자 요청)를 아래 순서로 처리한다. 바통 터치는 파일로 한다.

| 순서 | 에이전트 | 읽는 파일 | 쓰는 파일 |
|---|---|---|---|
| 1 | chiikawa | 사용자 요청 | docs/01-research.md |
| 2 | hachiware | docs/01-research.md | docs/02-plan.md |
| 3 | usagi | docs/01-research.md, docs/02-plan.md | docs/03-spec.md |
| 4 | rakko | docs/03-spec.md (재작업 시 docs/qa-report.md도) | src/, docs/04-dev-log.md (재작업 시 "재작업 N회차" 섹션 덧붙임) |
| 5 | kurimanju | docs/03-spec.md, src/, docs/04-dev-log.md | docs/test-cases.md, tests/, docs/qa-report.md |

## 옵션
- `--plan-only`: `$ARGUMENTS`에 이 플래그가 있으면 플래그를 지운 나머지를 요청으로 쓰고, **1~3단계(chiikawa, hachiware, usagi)만 실행한 뒤 멈춘다.** rakko와 kurimanju는 호출하지 않는다.

## 진행 규칙
1. 요청(플래그를 뺀 나머지)이 비어 있으면 시작하지 말고 무엇을 만들지 물어본다.
2. Agent 도구로 한 번에 한 명씩, 위 순서대로 호출한다. 프롬프트에는 읽을 파일과 쓸 파일 경로를 명시한다. chiikawa에게는 사용자 요청 원문을 그대로 넘긴다.
3. 각 단계가 끝나면 그 단계의 출력 파일이 실제로 생겼는지 Glob/Read로 확인한다. 없거나 에이전트가 "멈춤"을 보고하면 다음 단계로 넘어가지 말고 사용자에게 보고한다.
   - rakko 단계는 `src/` 아래 파일과 `docs/04-dev-log.md`를 모두 확인한다. 재작업 후에는 `docs/04-dev-log.md`에 `# 재작업 N회차` 섹션이 새로 붙었는지 확인한다.
4. rakko가 "스펙이 틀렸다"고 보고하면 진행을 멈추고 사용자에게 그 내용을 전달한다.
5. kurimanju가 쓴 `docs/qa-report.md`의 마지막 줄이 `STATUS: FAIL`이면 rakko를 재작업 모드로 호출(`docs/qa-report.md` 포함)하고 kurimanju를 다시 호출한다. 재작업은 **최대 3회**까지. 그래도 `STATUS: FAIL`이면 멈추고 남은 실패 항목을 보고한다.
   - 마지막 줄이 `STATUS: ENV_ERROR`이면 코드 문제가 아니므로 rakko를 호출하지 않고 **바로 멈춘 뒤** 리포트의 환경 문제와 해결 명령어를 사용자에게 알린다. 재작업 횟수에 세지 않는다.
6. 패키지를 설치하지 않는다. 필요한 설치 명령어는 최종 보고에 적는다.

## 최종 보고 (한국어, 짧게)
- `--plan-only`일 때: 생성된 `docs/01-research.md`, `docs/02-plan.md`, `docs/03-spec.md` 경로와 추천안 한 줄 요약
- 전체 실행일 때:
  - 최종 판정 (`STATUS: PASS`/`STATUS: FAIL`/`STATUS: ENV_ERROR`, 재작업 횟수)
  - 생성된 파일 목록
  - 실행 방법 (예: `python -m pytest tests/ -v`)
  - 사용자가 직접 해야 할 일 (설치 명령어 등)

# 01. 리서치

## [대사]
치이카와: 와아... 투두리스트 CLI... 해, 해볼게요...!
치이카와: 혹시... 표준 라이브러리면 충분하지 않을까...? 세 번 확인했어요...
치이카와: 하, 하치와레... 기획 부탁해...!

## [결과물]
요청 원문: "간단한 투두리스트 CLI 앱"

### [핵심 요약]
- 저장소에 앱 코드가 없다. 처음부터 만든다(`tools/`, `.claude/`, `docs/`만 있음).
- 외부 의존성 없이 표준 라이브러리로 충분하다. CLI는 `argparse` 서브커맨드, 저장은 `json` + `pathlib`.
- 최소 기능은 `add` / `list` / `done` / `remove`. 우선순위·마감일·색상 출력은 요청에 없으므로 제외한다.
- 테스트는 pytest `tmp_path`(파일 격리) + `capsys`(출력 캡처). 진입점을 `main(argv=None)`로 만들어 subprocess 없이 직접 호출한다.
- 데이터 손실 방지가 핵심 위험이다: 손상 JSON을 덮어쓰지 않기, 임시 파일 + `os.replace`로 쓰기.

### [팩트/데이터]
- [사실] 저장소에 투두 관련 코드·테스트가 없다. 파일은 `tools/ask_gpt.py`, `tools/ask_gemini.py`, `.claude/agents/*.md`, `.claude/skills/dev-team/SKILL.md`, `docs/*.md`뿐이다. — 출처: `C:\dev\chiikawa-team` Glob 결과
- [사실] `add_subparsers()`의 `required` 기본값은 `False`이고 3.7에서 추가됐다. 서브커맨드를 필수로 하려면 `required=True`를 명시한다. — 출처: https://docs.python.org/3/library/argparse.html
- [사실] `parse_args()`는 잘못된 인자를 받으면 `sys.stderr`에 메시지를 쓰고 종료 코드 2로 종료한다(`SystemExit`). `exit_on_error`(3.9+, 기본 `True`)로 이 동작을 끌 수 있다. — 출처: https://docs.python.org/3/library/argparse.html
- [사실] `os.replace(src, dst)`는 `dst`가 파일이면 조용히 덮어쓴다. 성공 시 원자적이다(POSIX 요구사항). 다른 파일시스템 간에는 실패할 수 있다. Windows에서 `os.rename`은 `dst`가 있으면 `FileExistsError`를 내므로, 크로스 플랫폼 덮어쓰기에는 `replace()`를 쓰라고 문서가 권한다. — 출처: https://docs.python.org/3/library/os.html#os.replace
- [사실] pytest `tmp_path`는 테스트마다 고유한 임시 디렉터리를 `pathlib.Path`로 준다. — 출처: https://docs.pytest.org/en/stable/how-to/tmp_path.html
- [사실] pytest `capsys`로 stdout/stderr를 캡처하고 `capsys.readouterr()`로 확인한다. — 출처: https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html
- [사실] `json.dump(..., ensure_ascii=False)`를 쓰면 한글이 `\uXXXX`로 이스케이프되지 않는다. — 출처: https://docs.python.org/3/library/json.html
- [사실] `open()`의 기본 인코딩은 로케일 의존이다(Windows에서는 cp949일 수 있음). — 출처: https://docs.python.org/3/library/functions.html#open
- [추측] 저장 형식은 `[{"id": 1, "title": "...", "done": false}]` JSON 배열 하나면 충분하다. — 근거: "간단한" 요구. SQLite는 과하다.
- [추측] 기본 저장 경로는 현재 디렉터리의 `todos.json`, 테스트를 위해 경로 주입(`--file` 옵션 또는 함수 인자)이 필요하다. — 근거: `tmp_path` 격리.
- [추측] 사용 형태는 `python todo.py add "우유 사기"`, `list`, `done 1`, `remove 1`. — 근거: 일반적인 CLI 투두 관례(별도 출처 없음).

참고 명령어(설치하지 않음, 필요 시):
```
pip install pytest
python -m pytest -q
```

### [주의사항]
- **인코딩**: 파일 읽기·쓰기에 항상 `encoding="utf-8"`을 명시한다(`Path.read_text/write_text` 포함). [추측] 파이프로 출력할 때 오래된 콘솔에서는 `UnicodeEncodeError`가 날 수 있다. 그때는 `PYTHONIOENCODING=utf-8`을 쓴다.
- **파일 없음**: 첫 실행에는 `todos.json`이 없다. `FileNotFoundError`는 빈 목록으로 처리한다.
- **손상/잘못된 데이터**: `json.JSONDecodeError`, 최상위가 리스트가 아님, 항목에 `id`/`title`/`done`이 없거나 타입이 틀림 → 덮어쓰지 말고 stderr 메시지 + 0이 아닌 종료 코드. 빈 목록으로 조용히 덮어쓰면 데이터가 사라진다.
- **안전한 쓰기**: 임시 파일을 **같은 디렉터리**에 쓰고 `os.replace`로 교체한다. 쓰기에 실패하면 임시 파일을 지운다.
- **ID 규칙**: 삭제 후 `len(list)+1`을 쓰면 ID가 중복된다. `max(id)+1`을 쓰고, 빈 목록이면 1부터 시작한다. ID는 양의 정수이고 중복되지 않는다.
- **없는 ID**: `done`/`remove`에 없는 ID를 주면 stderr 메시지 + 0이 아닌 종료 코드(무시하지 않음). ID는 `type=int`로 받아 argparse가 형식을 검증한다.
- **종료 코드 구분**: argparse 오류는 2. 앱 오류(없는 ID, 손상 파일, 빈 제목)는 1로 따로 정한다 — [추측] 관례, 기획에서 확정할 것.
- **입력 검증**: `add ""`나 공백뿐인 제목은 거부한다.
- **테스트 가능성**: `if __name__ == "__main__": sys.exit(main())`, `main(argv=None)` 안에서 `parser.parse_args(argv)`. argparse 오류는 `pytest.raises(SystemExit)`로 확인한다.
- **동시 실행**: 두 프로세스가 동시에 쓰면 마지막 쓰기만 남는다. [추측] 단일 사용자 CLI이므로 범위 밖.
- **범위 밖**: 우선순위, 마감일, 태그, 색상 출력, 수정(edit), 외부 라이브러리(`click`, `typer`, `rich`).

### [외부 검토: ChatGPT]
- 받은 지적: (1) 없는 ID에 대한 `done`/`remove` 동작을 정할 것 (2) 최상위가 리스트가 아니거나 필드·타입이 잘못된 경우도 검증할 것 (3) 빈 목록일 때 ID 시작값과 형식을 명시할 것 (4) 임시 파일은 같은 디렉터리에, 실패 시 정리할 것 (5) argparse 오류(2)와 앱 오류의 종료 코드를 구분할 것.
- 반영: 5개 모두 [주의사항]에 넣었다. 데이터 손실과 테스트 기준에 직접 관련된다.
- 반영하지 않음: 없음. 단, 앱 오류 종료 코드 1은 출처가 없는 관례라서 [추측]으로 표시하고 기획에서 확정하도록 남겼다.

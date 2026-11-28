# 03. 최종 개발 스펙서

## [대사]
[기합: 야하]
*하치와레의 기획안에서 안 A만 쏙 뽑아 스펙서를 랏코 책상에 탁 내려놓는다*

## [결과물]
기준: `docs/02-plan.md` 추천안 **안 A (단일 파일 + JSON 저장)**
요청 원문: "간단한 투두리스트 CLI 앱"

### 1. 목적
- 할 일을 추가(`add`), 조회(`list`), 완료 표시(`done`), 삭제(`remove`)하는 CLI 앱을 만든다. 데이터는 JSON 파일 하나에 저장한다.
- Python 3 표준 라이브러리(`argparse`, `json`, `os`, `pathlib`, `sys`)만 쓴다. 패키지를 설치하지 않는다.
- 범위 밖: 우선순위, 마감일, 태그, 색상 출력, edit, 동시 실행 대응, 중복 제목 차단, `click`/`typer`/`rich`.

### 2. 파일 구조
```
src/
  todo.py            # 앱 전체 (argparse + JSON 입출력 + main)
tests/
  test_todo.py       # pytest 테스트 전체
```
- 이 두 파일만 만든다. `__init__.py`, `conftest.py`, `pytest.ini`, `requirements.txt`는 만들지 않는다.
- `tests/test_todo.py` 맨 위에서 `sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))`를 실행한 다음 `import todo`를 한다.
- 실행 방법
  - 앱: `python src/todo.py add "우유 사기"`
  - 테스트: `python -m pytest -q`

### 3. 함수/클래스 시그니처
클래스는 만들지 않는다. `src/todo.py`에는 아래 상수와 함수만 둔다.

```python
DEFAULT_FILE = "todos.json"

def build_parser() -> argparse.ArgumentParser: ...
def load_todos(path: pathlib.Path) -> list[dict]: ...
def save_todos(path: pathlib.Path, todos: list[dict]) -> None: ...
def main(argv: list[str] | None = None) -> int: ...

if __name__ == "__main__":
    sys.exit(main())
```

| 함수 | 역할 |
|---|---|
| `build_parser()` | 최상위 옵션 `--file`(기본값 `DEFAULT_FILE`)을 만들고 `add_subparsers(dest="command", required=True)`를 호출한다. 서브커맨드는 `add title`(str), `list`, `done id`(`type=int`), `remove id`(`type=int`)이다. |
| `load_todos(path)` | 파일이 없으면(`FileNotFoundError`) `[]`를 반환한다. 파일이 있으면 `encoding="utf-8"`로 읽어 `json.load`로 파싱한 뒤 구조를 검증한다. 손상 JSON이면 `json.JSONDecodeError`를 그대로 던진다. 구조가 틀리면 `ValueError`를 던진다(아래 검증 규칙). |
| `save_todos(path, todos)` | 같은 디렉터리의 임시 파일 `path.with_name(path.name + ".tmp")`에 `encoding="utf-8"`, `json.dump(todos, f, ensure_ascii=False, indent=2)`로 쓴다. 그다음 `os.replace(tmp, path)`로 교체한다. 쓰기나 교체 중 예외가 나면 임시 파일을 지우고(있을 때만) 예외를 다시 던진다. |
| `main(argv)` | `build_parser().parse_args(argv)`로 인자를 파싱하고 명령을 실행한 뒤 종료 코드 `0` 또는 `1`을 반환한다. argparse 오류는 `SystemExit(2)`가 그대로 올라가게 둔다. |

**항목 형식**: `{"id": int, "title": str, "done": bool}`

**`load_todos` 구조 검증 규칙** (하나라도 어기면 `ValueError`):
- 최상위 값이 `list`이다.
- 각 항목이 `dict`이고 `id`, `title`, `done` 키를 모두 가진다.
- `id`는 `int`이고 `bool`이 아니며 1 이상이다. (`True`는 `int`의 하위 타입이므로 따로 막는다.)
- `title`은 `str`이다.
- `done`은 `bool`이다.
- `id`가 서로 겹치지 않는다.
- 추가 키는 허용하고 무시한다.

### 4. 입출력 규칙과 예시

#### 공통 규칙
- `--file <경로>`는 서브커맨드 **앞에** 쓴다. 예: `main(["--file", str(p), "list"])`
- 정상 출력은 `print()`로 stdout에 쓴다. 오류 출력은 `print(..., file=sys.stderr)`로 쓴다.
- 새 ID는 `max(기존 id) + 1`이다. 목록이 비어 있으면 `1`이다. 가장 큰 ID를 삭제하면 그 값이 다시 발급될 수 있다. 이는 `max+1` 규칙에 따른 정상 동작이다.
- `add`는 `title.strip()`한 값을 저장한다. 같은 제목을 다시 추가해도 허용한다.
- `list`는 파일에 저장된 순서대로 출력한다.
- 항목 출력 형식: 미완료는 `{id}. [ ] {title}`, 완료는 `{id}. [x] {title}`이다.
- 읽기만 하는 명령(`list`, 이미 완료된 항목에 대한 `done`)은 파일을 쓰지 않는다.

#### 명령별 출력 (stdout, 종료 코드 0)
| 명령 | stdout | 파일 변화 |
|---|---|---|
| `add <title>` | `추가됨: {id}. {title}` | 항목 추가(`done: false`). 파일이 없으면 새로 만든다 |
| `list` (항목 있음) | 항목마다 한 줄 | 없음 |
| `list` (항목 없음 / 파일 없음) | `할 일이 없습니다` | 없음(파일을 만들지 않음) |
| `done <id>` | `완료: {id}. {title}` | 해당 항목 `done: true` |
| `done <id>` (이미 완료됨) | `이미 완료됨: {id}. {title}` | 없음 |
| `remove <id>` | `삭제됨: {id}. {title}` | 해당 항목 제거 |

#### 예시 (파일이 없는 상태에서 순서대로 실행)
```
$ python src/todo.py list
할 일이 없습니다

$ python src/todo.py add "우유 사기"
추가됨: 1. 우유 사기

$ python src/todo.py add "  빵 사기  "
추가됨: 2. 빵 사기

$ python src/todo.py done 1
완료: 1. 우유 사기

$ python src/todo.py done 1
이미 완료됨: 1. 우유 사기

$ python src/todo.py list
1. [x] 우유 사기
2. [ ] 빵 사기

$ python src/todo.py remove 1
삭제됨: 1. 우유 사기

$ python src/todo.py add "계란 사기"
추가됨: 3. 계란 사기
```
이 시점의 `todos.json`:
```json
[
  {
    "id": 2,
    "title": "빵 사기",
    "done": false
  },
  {
    "id": 3,
    "title": "계란 사기",
    "done": false
  }
]
```

### 5. 예외 처리 규칙
| 상황 | 출력 위치 | 메시지 (원문 그대로) | 반환/종료 코드 | 파일 |
|---|---|---|---|---|
| 파일 없음 | - | (오류 아님, 빈 목록 취급) | 명령에 따름 | `list`는 만들지 않음 |
| 손상 JSON (`json.JSONDecodeError`) | stderr | `오류: 저장 파일이 손상되었습니다: {path}` | `main`이 `1` 반환 | **변경 금지**(바이트 단위로 같음) |
| 구조 오류 (최상위가 리스트 아님, 필드 누락, 타입 오류, `id` 중복·1 미만) | stderr | `오류: 저장 파일이 손상되었습니다: {path}` | `1` | **변경 금지** |
| `add` 제목이 빈 문자열 또는 공백만 있음 | stderr | `오류: 제목이 비어 있습니다` | `1` | 변경 없음(없으면 만들지 않음) |
| `done`/`remove`에 없는 ID | stderr | `오류: ID {id}인 할 일이 없습니다` | `1` | 변경 없음 |
| ID가 정수가 아님 (`done abc`) | stderr (argparse) | argparse 기본 메시지 | `SystemExit`, `code == 2` | 변경 없음 |
| 서브커맨드 없음 (`main(["--file", p])`) | stderr (argparse) | argparse 기본 메시지 | `SystemExit`, `code == 2` | 변경 없음 |

- `main`은 `load_todos` 호출을 `except ValueError`로 감싼다. `json.JSONDecodeError`는 `ValueError`의 하위 클래스이므로 이 하나로 손상 JSON과 구조 오류를 함께 잡는다. 이 경우 어떤 명령이든 저장하지 않는다.
- `{path}`는 `--file`로 받은 경로 문자열을 그대로 쓴다.
- 빈 제목 검사는 파일을 읽기 전에 한다. 따라서 파일이 손상돼 있어도 빈 제목이면 제목 오류가 먼저 나온다.
- 그 밖의 예외(`PermissionError` 등)는 잡지 않는다. 단, `save_todos`는 예외를 다시 던지기 전에 임시 파일을 지운다.
- Windows 콘솔에서 파이프로 출력할 때 한글이 깨지면 `PYTHONIOENCODING=utf-8`을 설정하도록 안내한다. 코드에서는 따로 처리하지 않는다.

### 6. 완료 기준 체크리스트
모든 테스트는 `p = tmp_path / "todos.json"`을 `--file str(p)`로 넘겨 `todo.main([...])`을 직접 호출하고, 출력은 `capsys.readouterr()`로 확인한다. 파일 내용은 `p.read_text(encoding="utf-8")`로 읽는다.

**필수 테스트 목록** (`tests/test_todo.py`에 아래 이름 그대로 만든다)

정상 동작
- [ ] `test_list_empty_when_no_file`: 파일이 없을 때 `list`는 `0`을 반환하고, stdout에 `할 일이 없습니다`가 있으며, `p.exists()`가 `False`이다.
- [ ] `test_add_and_list`: `add "우유 사기"`는 `0`을 반환하고 stdout에 `추가됨: 1. 우유 사기`가 있다. 이어서 `list`를 실행하면 stdout에 `1. [ ] 우유 사기`가 있다.
- [ ] `test_add_saves_utf8_without_escape`: `add "우유 사기"` 후 파일 원문에 `우유 사기`가 있고 `\u`가 없다.
- [ ] `test_add_strips_title`: `add "  빵 사기  "` 후 `json.loads`로 읽은 첫 항목의 `title`이 `"빵 사기"`이다.
- [ ] `test_add_duplicate_title_allowed`: 같은 제목으로 `add`를 두 번 하면 둘 다 `0`을 반환하고 파일에 항목이 2개(id `1`, `2`) 있다.
- [ ] `test_done_marks_item`: `add` 후 `done 1`은 `0`을 반환하고 stdout에 `완료: 1. 우유 사기`가 있다. 파일 항목의 `done`이 `True`이고, `list` 출력에 `1. [x] 우유 사기`가 있다.
- [ ] `test_done_twice_is_idempotent`: 같은 ID로 `done`을 두 번 실행하면 두 번째도 `0`을 반환하고, stdout에 `이미 완료됨: 1. 우유 사기`가 있으며, `done`이 계속 `True`이다.
- [ ] `test_remove_item`: 항목 2개를 추가한 뒤 `remove 1`은 `0`을 반환하고 stdout에 `삭제됨: 1. `이 있다. 파일의 id 목록이 `[2]`이다.
- [ ] `test_id_not_reused_after_middle_remove`: 항목 3개를 추가하고 `remove 2`를 한 뒤 `add`를 하면 stdout에 `추가됨: 4. `가 있고, 파일의 id 목록이 `[1, 3, 4]`이다.
- [ ] `test_no_tmp_file_left`: `add` 후 `(tmp_path / "todos.json.tmp").exists()`가 `False`이다.

앱 오류 (종료 코드 1)
- [ ] `test_add_empty_title_rejected`: `add ""`와 `add "   "`는 각각 `1`을 반환하고, stderr에 `오류: 제목이 비어 있습니다`가 있으며, `p.exists()`가 `False`이다.
- [ ] `test_done_missing_id`: 항목 1개가 있을 때 `done 99`는 `1`을 반환하고, stderr에 `오류: ID 99인 할 일이 없습니다`가 있으며, 파일 바이트가 실행 전과 같다.
- [ ] `test_remove_missing_id`: 항목 1개가 있을 때 `remove 99`는 `1`을 반환하고, stderr에 `오류: ID 99인 할 일이 없습니다`가 있으며, 파일 바이트가 실행 전과 같다.
- [ ] `test_corrupt_json_not_overwritten`: 파일 내용이 `{not json`일 때 `list`, `add "x"`, `done 1`, `remove 1`은 각각 `1`을 반환하고, stderr에 `오류: 저장 파일이 손상되었습니다`가 있으며, 파일 바이트가 실행 전과 같다. (`pytest.mark.parametrize`로 명령을 나눠도 된다.)
- [ ] `test_invalid_structure_not_overwritten`: 파일 내용이 아래 각각일 때 `add "x"`는 `1`을 반환하고, stderr에 `오류: 저장 파일이 손상되었습니다`가 있으며, 파일 바이트가 실행 전과 같다. (`pytest.mark.parametrize` 사용)
  - `{"id": 1}` (최상위가 리스트 아님)
  - `[1]` (항목이 dict 아님)
  - `[{"id": 1, "title": "a"}]` (`done` 없음)
  - `[{"id": "1", "title": "a", "done": false}]` (`id`가 str)
  - `[{"id": true, "title": "a", "done": false}]` (`id`가 bool)
  - `[{"id": 0, "title": "a", "done": false}]` (`id`가 1 미만)
  - `[{"id": 1, "title": 5, "done": false}]` (`title`이 str 아님)
  - `[{"id": 1, "title": "a", "done": "no"}]` (`done`이 bool 아님)
  - `[{"id": 1, "title": "a", "done": false}, {"id": 1, "title": "b", "done": false}]` (`id` 중복)

argparse 오류 (종료 코드 2)
- [ ] `test_non_int_id_exits_2`: `main(["--file", str(p), "done", "abc"])`는 `pytest.raises(SystemExit)`를 일으키고 `excinfo.value.code == 2`이다.
- [ ] `test_no_subcommand_exits_2`: `main(["--file", str(p)])`는 `pytest.raises(SystemExit)`를 일으키고 `excinfo.value.code == 2`이다.

전체
- [ ] `python -m pytest -q`를 실행하면 위 테스트가 모두 통과한다.

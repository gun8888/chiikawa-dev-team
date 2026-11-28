# 03. 최종 개발 스펙서

## [대사]
[기합: 야하]
*하치와레의 기획안 A만 쏙 뽑아 스펙서를 랏코 책상에 탁 내려놓는다*

## [결과물]
요청 원문: "숫자 2개를 입력받아 사칙연산하는 간단한 파이썬 모듈과 예외 처리를 만들어 줘."
입력: `docs/01-research.md`, `docs/02-plan.md` (추천안: 안 A, 단일 모듈 + 대화형 입력)
환경: Python 3 표준 라이브러리만 사용(`math`, `sys`). 테스트는 pytest 7 이상(테스트 전용, 이 단계에서 설치하지 않음).

### 1. 목적
- 대화형으로 숫자 2개와 연산자 1개를 입력받아 `+ - * /` 중 하나를 계산하고 결과를 한 줄 출력한다.
- 숫자가 아닌 입력, inf/nan, 지원하지 않는 연산자, 0으로 나누기, 결과 오버플로, EOF/Ctrl+C를 트레이스백 없이 처리한다.
- 계산 함수는 순수 함수로 두어 pytest로 직접 호출해 검증한다. `input()`/`print()`는 `main()`에만 둔다.
- 범위 밖: 수식 파서, 거듭제곱·나머지·정수 나누기, `Decimal`/`Fraction`, 반올림, 반복 입력(REPL), 명령행 인자, 사용자 정의 예외, GUI, 외부 라이브러리, `eval()`.

### 2. 파일 구조
| 경로 | 내용 |
|---|---|
| `src/calculator.py` | 계산 함수 4개, `calculate`, `parse_number`, `format_result`, `main`, `OPERATORS` |
| `tests/test_calculator.py` | 6번 체크리스트 전체를 옮긴 pytest 테스트 |
| `pytest.ini` | 저장소 루트. 내용은 아래 2줄뿐 (`src/`를 import 경로에 넣기 위함) |

```
[pytest]
pythonpath = src
```

- 테스트 import: `import calculator` (또는 `from calculator import ...`).
- 실행: `python src/calculator.py`
- 테스트: `python -m pytest -q` (저장소 루트에서)
- `src/__init__.py`, `conftest.py`, `pyproject.toml`, `setup.py`는 만들지 않는다.

### 3. 함수/클래스 시그니처
클래스는 만들지 않는다. 모두 `src/calculator.py`의 모듈 수준 정의다.

```python
def add(a: float, b: float) -> float: ...       # return a + b
def subtract(a: float, b: float) -> float: ...  # return a - b
def multiply(a: float, b: float) -> float: ...  # return a * b
def divide(a: float, b: float) -> float: ...    # return a / b  (b == 0 검사를 따로 넣지 않음)

OPERATORS: dict[str, Callable[[float, float], float]] = {
    "+": add, "-": subtract, "*": multiply, "/": divide,
}

def calculate(a: float, op: str, b: float) -> float: ...
def parse_number(text: str) -> float: ...
def format_result(value: float) -> str: ...
def main() -> int: ...

if __name__ == "__main__":
    sys.exit(main())
```

- 계산 함수 4개: 타입 검사 없음. 인자를 숫자로 받는다고 docstring에만 적는다(`add(True, 1) == 2`는 파이썬 기본 동작 그대로).
- `calculate(a, op, b)`:
  1. `op`가 `OPERATORS`에 없으면 `ValueError(f"지원하지 않는 연산자: {op}")`. `op`는 정확히 일치해야 한다(공백 제거는 `main()` 책임, `calculate`는 `strip()`하지 않음).
  2. `OPERATORS[op](a, b)`를 호출한다. `ZeroDivisionError`는 잡지 않고 그대로 올린다.
  3. 결과가 `math.isfinite()` 거짓이면 `OverflowError("결과가 너무 큽니다")`.
  4. 결과를 그대로 반환한다(정수 변환 안 함).
- `parse_number(text)`:
  1. `stripped = text.strip()`
  2. `float(stripped)`에서 `ValueError`가 나면 `raise ValueError(f"숫자가 아닙니다: {stripped}") from 원래예외`.
  3. 변환 결과가 `math.isfinite()` 거짓(`inf`, `-inf`, `nan`, `1e400` 등)이면 `ValueError(f"숫자가 아닙니다: {stripped}")`.
  4. `float`를 반환한다.
- `format_result(value)`: `value.is_integer()`이면 `str(int(value))`, 아니면 `str(value)`. 반올림하지 않는다.
- `main()`: 5번 표대로 처리하고 종료 코드(`int`)를 반환한다. `sys.exit()`를 직접 부르지 않는다.

### 4. 입출력 규칙과 예시
`main()` 진행 순서(각 입력 직후 바로 검증, 실패하면 다음 입력을 묻지 않음):
1. `a = parse_number(input("첫 번째 숫자: "))`
2. `op = input("연산자 (+ - * /): ").strip()`
3. `b = parse_number(input("두 번째 숫자: "))`
4. `result = calculate(a, op, b)` (연산자 검증은 이 단계에서 일어난다)
5. `print(format_result(result))` → stdout, `return 0`

- 한 번 실행에 한 번 계산하고 끝낸다. 오류가 나도 다시 묻지 않는다.
- 정상 결과는 stdout에 결과값만 한 줄. 오류·종료 메시지는 stderr에 한 줄.
- 프롬프트 문자열은 위 3개 그대로(`input()`이 stdout에 출력).

함수 예시:
| 호출 | 기대 결과 |
|---|---|
| `add(2, 3)` | `5` |
| `subtract(2.5, 0.5)` | `2.0` |
| `multiply(-2, 3)` | `-6` |
| `divide(7, 2)` | `3.5` |
| `add(0.1, 0.2)` | `pytest.approx(0.3)` |
| `calculate(3.0, "+", 4.0)` | `7.0` |
| `calculate(1.0, "/", 4.0)` | `0.25` |
| `parse_number("  3.5 ")` | `3.5` |
| `parse_number("-5")` | `-5.0` |
| `parse_number("1e3")` | `1000.0` |
| `parse_number("1_000")` | `1000.0` |
| `format_result(5.0)` | `"5"` |
| `format_result(3.5)` | `"3.5"` |
| `format_result(-6.0)` | `"-6"` |
| `format_result(-0.0)` | `"0"` |
| `format_result(0.1 + 0.2)` | `"0.30000000000000004"` |

`main()` 예시 (입력은 `input()` 3회 순서):
| 입력 | stdout 마지막 줄 | stderr | 반환값 |
|---|---|---|---|
| `"2"`, `"+"`, `"3"` | `5` | 없음 | `0` |
| `"7"`, `"/"`, `"2"` | `3.5` | 없음 | `0` |
| `" 4 "`, `" * "`, `" 2.5 "` | `10` | 없음 | `0` |
| `"10"`, `"-"`, `"15"` | `-5` | 없음 | `0` |

### 5. 예외 처리 규칙
함수 단계:
| 상황 | 발생 위치 | 예외 | 메시지 |
|---|---|---|---|
| 숫자 아닌 문자열 (`"abc"`, `""`, `"1,000"`) | `parse_number` | `ValueError` | `숫자가 아닙니다: <strip한 입력>` |
| inf/nan 입력 (`"inf"`, `"-Infinity"`, `"nan"`, `"1e400"`) | `parse_number` | `ValueError` | `숫자가 아닙니다: <strip한 입력>` |
| 지원하지 않는 연산자 (`"%"`, `"x"`, `"**"`, `""`, `" +"`) | `calculate` | `ValueError` | `지원하지 않는 연산자: <op>` |
| 0으로 나누기 (`0`, `0.0`, `-0.0`) | `divide` (파이썬 기본) | `ZeroDivisionError` | 파이썬 기본 메시지 그대로(검증하지 않음) |
| 결과가 inf/nan (`1e308 * 10`, `-1e308 - 1e308`) | `calculate` | `OverflowError` | `결과가 너무 큽니다` |

`main()` 단계 (넓은 `except Exception:` 금지, 아래 예외만 잡는다):
| 잡는 예외 | stderr 출력 | 반환값 |
|---|---|---|
| `ValueError` | `오류: {예외 메시지}` (예: `오류: 숫자가 아닙니다: abc`, `오류: 지원하지 않는 연산자: %`) | `1` |
| `ZeroDivisionError` | `오류: 0으로 나눌 수 없습니다` | `1` |
| `OverflowError` | `오류: 결과가 너무 큽니다` | `1` |
| `EOFError`, `KeyboardInterrupt` | `종료합니다` | `1` |

- 오류 시 stdout에는 프롬프트 외의 결과를 출력하지 않는다. 트레이스백을 출력하지 않는다.

### 6. 완료 기준 체크리스트
계산 함수
- [ ] `add(2, 3) == 5`, `subtract(2.5, 0.5) == 2.0`, `multiply(-2, 3) == -6`, `divide(7, 2) == 3.5`
- [ ] `add(0.1, 0.2) == pytest.approx(0.3)`
- [ ] `divide(1, 0)`, `divide(1.0, 0.0)`, `divide(1.0, -0.0)`가 각각 `ZeroDivisionError`를 낸다
- [ ] `add(True, 1) == 2` (타입 검사 없음)

calculate
- [ ] `calculate(3.0, "+", 4.0) == 7.0`, `calculate(3.0, "-", 4.0) == -1.0`, `calculate(3.0, "*", 4.0) == 12.0`, `calculate(1.0, "/", 4.0) == 0.25`
- [ ] `calculate(1.0, op, 2.0)`가 `op`이 `"%"`, `"x"`, `"**"`, `""`, `" +"`일 때 `pytest.raises(ValueError, match="지원하지 않는 연산자")`를 만족한다
- [ ] `calculate(1.0, "/", 0.0)`이 `ZeroDivisionError`를 낸다
- [ ] `calculate(1e308, "*", 10.0)`, `calculate(-1e308, "-", 1e308)`가 `pytest.raises(OverflowError, match="결과가 너무 큽니다")`를 만족한다
- [ ] `set(calculator.OPERATORS) == {"+", "-", "*", "/"}`
- [ ] `src/calculator.py` 소스에 `eval(` 문자열이 없다

parse_number
- [ ] `parse_number("  3.5 ") == 3.5`, `parse_number("-5") == -5.0`, `parse_number("1e3") == 1000.0`, `parse_number("1_000") == 1000.0`
- [ ] `"abc"`, `""`, `"1,000"`이 `pytest.raises(ValueError, match="숫자가 아닙니다")`를 만족한다
- [ ] `"inf"`, `"-Infinity"`, `"nan"`, `"1e400"`이 `pytest.raises(ValueError, match="숫자가 아닙니다")`를 만족한다
- [ ] `parse_number(" abc ")`의 예외 메시지가 정확히 `숫자가 아닙니다: abc`다

format_result
- [ ] `format_result(5.0) == "5"`, `format_result(-6.0) == "-6"`, `format_result(3.5) == "3.5"`, `format_result(-0.0) == "0"`
- [ ] `format_result(0.1 + 0.2) == "0.30000000000000004"`

main (`monkeypatch`로 `builtins.input`을 입력 목록 순서대로 반환하게 바꾸고 `capsys`로 출력 확인)
- [ ] 입력 `"2"`, `"+"`, `"3"` → 반환값 `0`, stdout 마지막 줄 `5`, stderr 빈 문자열
- [ ] 입력 `"7"`, `"/"`, `"2"` → 반환값 `0`, stdout 마지막 줄 `3.5`
- [ ] 입력 `" 4 "`, `" * "`, `" 2.5 "` → 반환값 `0`, stdout 마지막 줄 `10`
- [ ] 입력 `"abc"` → 반환값 `1`, stderr가 `오류: 숫자가 아닙니다: abc`를 포함, `input()`은 1회만 호출됨
- [ ] 입력 `"inf"` → 반환값 `1`, stderr가 `오류: 숫자가 아닙니다: inf`를 포함
- [ ] 입력 `"1"`, `"%"`, `"2"` → 반환값 `1`, stderr가 `오류: 지원하지 않는 연산자: %`를 포함
- [ ] 입력 `"1"`, `"/"`, `"0"` → 반환값 `1`, stderr가 `오류: 0으로 나눌 수 없습니다`를 포함
- [ ] 입력 `"1e308"`, `"*"`, `"10"` → 반환값 `1`, stderr가 `오류: 결과가 너무 큽니다`를 포함
- [ ] `input()`이 `EOFError`를 내면 반환값 `1`, stderr가 `종료합니다`를 포함
- [ ] `input()`이 `KeyboardInterrupt`를 내면 반환값 `1`, stderr가 `종료합니다`를 포함
- [ ] 위 오류 케이스 모두 stderr에 `Traceback`이 없다

실행
- [ ] 저장소 루트에서 `python -m pytest -q`가 전부 통과한다

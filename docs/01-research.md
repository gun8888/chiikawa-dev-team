# 01. 리서치

## [대사]
치이카와: 와아... 숫자 두 개로 사칙연산... 해, 해볼게요...!
치이카와: 혹시... 0으로 나누기랑 이상한 입력이 제일 무서운 거 아닐까...? 세 번 확인했어요...
치이카와: 하, 하치와레... 기획 부탁해...!

## [결과물]
요청 원문: "숫자 2개를 입력받아 사칙연산하는 간단한 파이썬 모듈과 예외 처리를 만들어 줘."

### [핵심 요약]
- 저장소에 계산기 관련 코드가 없다. 처음부터 만든다. 이전 투두 CLI 코드도 저장소에 없다(문서만 있음).
- 외부 의존성 없이 표준 라이브러리로 충분하다. 계산은 내장 연산자 `+ - * /`, 입력 변환은 `float()`만 쓴다.
- 구조: 계산 함수(`add/subtract/multiply/divide(a, b)`)와 입력·출력(`input()`/`print()`)을 분리한다. 그래야 pytest로 직접 호출해서 테스트할 수 있다.
- 처리해야 할 예외는 세 가지다: 숫자가 아닌 입력(`ValueError`), 0으로 나누기(`ZeroDivisionError`), 지원하지 않는 연산자(직접 `ValueError` 발생).
- 테스트는 pytest의 `approx`(부동소수점 비교)와 `raises`(예외 검증)를 쓴다. pytest는 표준 라이브러리가 아니라 테스트 전용 의존성이다.

### [팩트/데이터]
- [사실] 저장소에 계산기·사칙연산 관련 코드나 테스트가 없다. 파일은 `tools/ask_gpt.py`, `tools/ask_gemini.py`, `.claude/agents/*.md`, `.claude/skills/dev-team/SKILL.md`, `docs/01~03*.md`뿐이다. — 출처: `C:\dev\chiikawa-team` Glob 결과
- [사실] `ZeroDivisionError`는 "나누기나 나머지 연산의 두 번째 인자가 0일 때" 발생하고, `ArithmeticError`의 하위 클래스다(`OverflowError`도 같은 부모를 둔다). — 출처: https://docs.python.org/3/library/exceptions.html
- [사실] `ValueError`는 타입은 맞지만 값이 부적절할 때, `TypeError`는 타입이 부적절할 때 쓴다. 문서는 "잘못된 타입은 `TypeError`, 잘못된 값은 `ValueError`"로 구분하라고 한다. — 출처: https://docs.python.org/3/library/exceptions.html
- [사실] `float()`는 문자열 앞뒤 공백, 부호(`+`/`-`), 지수 표기(`1e-003`), 밑줄 자릿수 구분(3.6+, 예: `1_000`)을 허용한다. `"inf"`, `"Infinity"`, `"nan"`도 대소문자 구분 없이 받아들인다. — 출처: https://docs.python.org/3/library/functions.html#float
- [사실] `float()`는 값이 float 범위를 넘으면 `OverflowError`를 낸다. — 출처: https://docs.python.org/3/library/functions.html#float
- [추측] `float("abc")`처럼 형식이 틀린 문자열은 `ValueError: could not convert string to float: 'abc'`를 낸다. — 근거: CPython 동작. 가져온 문서 부분에는 명시가 없었다.
- [사실] `input()`은 EOF(Windows `Ctrl+Z` 후 Enter, 파이프 입력 끝)를 만나면 `EOFError`를 낸다. — 출처: https://docs.python.org/3/library/functions.html#input
- [사실] `0.1 + 0.1 + 0.1 == 0.3`은 `False`다. 근삿값 비교에는 `math.isclose()`를 쓰고, 정확한 십진 연산이 필요하면 `decimal` 모듈을 쓴다. — 출처: https://docs.python.org/3/tutorial/floatingpoint.html
- [사실] `pytest.approx`의 기본 허용 오차는 상대 `1e-6`, 0 근처에서는 절대 `1e-12`다. — 출처: https://docs.pytest.org/en/stable/reference/reference.html
- [사실] `pytest.raises(..., match=...)`의 `match`는 예외 메시지 문자열에 `re.search()`로 적용하는 정규식이다. 예외 종류는 첫 번째 인자로 검사한다. — 출처: https://docs.pytest.org/en/stable/reference/reference.html
- [추측] `float("1e400")`은 예외 없이 `inf`가 되고, `inf - inf`는 `nan`이 된다(예외 없음). 그래서 `OverflowError`만으로는 무한대·NaN을 막지 못한다. — 근거: IEEE 754 동작. 문서로 확인하지 않았다.
- [추측] 사용 형태는 `python calculator.py` 실행 → 숫자 1, 연산자(`+ - * /`), 숫자 2를 입력 → 결과 출력. — 근거: "입력받아"라는 표현. 명령행 인자 방식인지 대화형 입력인지는 기획에서 정할 것.

참고 명령어(설치하지 않음, 필요 시):
```
pip install pytest
python -m pytest -q
```

### [주의사항]
- **0으로 나누기**: 파이썬이 `ZeroDivisionError`를 자동으로 낸다. 직접 `if b == 0` 검사를 중복으로 넣을지, 메시지를 바꾸려고 다시 감쌀지는 기획에서 정할 것. `0.0`과 `-0.0`도 0으로 취급된다.
- **숫자 아닌 입력**: `float()`의 `ValueError`를 잡아 사용자에게 읽을 수 있는 메시지를 보여 준다. 함수 단계에서 그대로 올릴지, 입력부에서만 잡을지 경계를 정할 것. 넓은 `except Exception:`으로 다 삼키지 않는다.
- **inf / nan**: `float()`는 `"inf"`, `"nan"`을 정상 숫자로 받는다. 유한한 숫자만 허용하려면 `math.isfinite()`로 따로 거부해야 한다. 허용 여부를 기획에서 정할 것.
- **bool**: `bool`은 `int`의 하위 클래스라서 `add(True, 1)`은 타입 검사 없이 `2`가 된다. 함수에 타입 검사를 넣을지는 기획에서 정할 것(간단한 모듈이면 생략 가능).
- **연산자 검증**: `+ - * /` 이외의 문자는 거부한다(`ValueError`). `eval()`로 수식을 계산하면 임의 코드 실행 위험이 있으므로 쓰지 않는다. 연산자→함수 매핑은 `dict`면 충분하다.
- **EOF / Ctrl+C**: 대화형 입력이면 `EOFError`, `KeyboardInterrupt`에서 트레이스백 대신 조용히 종료할지 정할 것.
- **부동소수점 오차**: 테스트에서 `==` 대신 `pytest.approx`를 쓴다. 정수 입력을 `int`로 유지할지(`2 + 3` → `5` vs `5.0`) 출력 형식을 정할 것.
- **테스트 가능성**: 계산 함수는 순수 함수로 두고, `input()`/`print()`는 `main()`에만 둔다. `if __name__ == "__main__": main()`.
- **범위 밖**: 수식 파서, 거듭제곱·나머지·정수 나누기, `Decimal`/`Fraction` 정밀 연산, GUI, 외부 라이브러리.

### [외부 검토: ChatGPT]
- 받은 지적: (1) `float()`가 `inf`/`nan`을 받으므로 유한값만 원하면 별도 검증 필요 (2) `bool`은 타입 검사 없이 통과하므로 거부하려면 명시 필요 (3) pytest는 표준 라이브러리가 아니므로 테스트 의존성을 따로 밝힐 것 (4) `raises`의 `match`는 메시지 정규식 검사이며 종류 검사가 아님 (5) 근삿값 비교의 허용 오차 기준을 정할 것.
- 반영: (1)~(4)는 [핵심 요약]·[팩트/데이터]·[주의사항]에 넣었다. (5)는 `pytest.approx` 기본 허용 오차를 출처와 함께 적었다.
- 반영하지 않음: 없음. 단, inf/nan·bool 거부 여부는 요청 범위 판단이 필요해 결정을 기획에 넘겼다.

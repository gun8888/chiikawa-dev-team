| TC ID | 분류 | 테스트 항목 | 사전 조건 | 입력값 | 기대 결과 | 실제 결과 | 판정(Pass/Fail) | 관련 스펙 항목 |
|---|---|---|---|---|---|---|---|---|
| TC-001 | 정상 | add 정수 덧셈 | `import calculator` | `add(2, 3)` | `5` | `5` | Pass | 6. 계산 함수 |
| TC-002 | 정상 | subtract 실수 뺄셈 | `import calculator` | `subtract(2.5, 0.5)` | `2.0` | `2.0` | Pass | 6. 계산 함수 |
| TC-003 | 정상 | multiply 음수 곱셈 | `import calculator` | `multiply(-2, 3)` | `-6` | `-6` | Pass | 6. 계산 함수 |
| TC-004 | 정상 | divide 나눗셈 | `import calculator` | `divide(7, 2)` | `3.5` | `3.5` | Pass | 6. 계산 함수 |
| TC-005 | 경계값 | add 부동소수 오차 | `import calculator` | `add(0.1, 0.2)` | `pytest.approx(0.3)` | `0.30000000000000004` (approx 일치) | Pass | 6. 계산 함수 |
| TC-006 | 예외 | divide 정수 0 나누기 | `import calculator` | `divide(1, 0)` | `ZeroDivisionError` | `ZeroDivisionError: division by zero` (재작업 1회차 후) | Pass | 5. 예외 처리 규칙 / 6. 계산 함수 |
| TC-007 | 예외 | divide 실수 0.0 나누기 | `import calculator` | `divide(1.0, 0.0)` | `ZeroDivisionError` | `ZeroDivisionError: division by zero` (재작업 1회차 후) | Pass | 5. 예외 처리 규칙 / 6. 계산 함수 |
| TC-008 | 경계값 | divide -0.0 나누기 | `import calculator` | `divide(1.0, -0.0)` | `ZeroDivisionError` | `ZeroDivisionError: division by zero` (재작업 1회차 후) | Pass | 5. 예외 처리 규칙 / 6. 계산 함수 |
| TC-009 | 경계값 | add에 bool 전달, 타입 검사 없음 (설계 확인 필요) | `import calculator` | `add(True, 1)` | `2` | `2` | Pass | 3. 시그니처 / 6. 계산 함수 |
| TC-010 | 정상 | calculate 덧셈 | `import calculator` | `calculate(3.0, "+", 4.0)` | `7.0` | `7.0` | Pass | 6. calculate |
| TC-011 | 정상 | calculate 뺄셈 | `import calculator` | `calculate(3.0, "-", 4.0)` | `-1.0` | `-1.0` | Pass | 6. calculate |
| TC-012 | 정상 | calculate 곱셈 | `import calculator` | `calculate(3.0, "*", 4.0)` | `12.0` | `12.0` | Pass | 6. calculate |
| TC-013 | 정상 | calculate 나눗셈 | `import calculator` | `calculate(1.0, "/", 4.0)` | `0.25` | `0.25` | Pass | 6. calculate |
| TC-014 | 예외 | 지원하지 않는 연산자 `%` | `import calculator` | `calculate(1.0, "%", 2.0)` | `ValueError` (`지원하지 않는 연산자`) | `ValueError: 지원하지 않는 연산자: %` | Pass | 5. 예외 처리 규칙 / 6. calculate |
| TC-015 | 예외 | 지원하지 않는 연산자 `x` | `import calculator` | `calculate(1.0, "x", 2.0)` | `ValueError` (`지원하지 않는 연산자`) | `ValueError: 지원하지 않는 연산자: x` | Pass | 5. 예외 처리 규칙 / 6. calculate |
| TC-016 | 예외 | 지원하지 않는 연산자 `**` | `import calculator` | `calculate(1.0, "**", 2.0)` | `ValueError` (`지원하지 않는 연산자`) | `ValueError: 지원하지 않는 연산자: **` | Pass | 5. 예외 처리 규칙 / 6. calculate |
| TC-017 | 경계값 | 빈 연산자 | `import calculator` | `calculate(1.0, "", 2.0)` | `ValueError` (`지원하지 않는 연산자`) | `ValueError: 지원하지 않는 연산자: ` | Pass | 5. 예외 처리 규칙 / 6. calculate |
| TC-018 | 경계값 | 공백 붙은 연산자, calculate는 strip 안 함 (설계 확인 필요) | `import calculator` | `calculate(1.0, " +", 2.0)` | `ValueError` (`지원하지 않는 연산자`) | `ValueError: 지원하지 않는 연산자:  +` | Pass | 3. 시그니처 / 6. calculate |
| TC-019 | 예외 | calculate 0 나누기 전파 | `import calculator` | `calculate(1.0, "/", 0.0)` | `ZeroDivisionError` | `ZeroDivisionError: division by zero` (재작업 1회차 후) | Pass | 5. 예외 처리 규칙 / 6. calculate |
| TC-020 | 경계값 | 곱셈 오버플로 | `import calculator` | `calculate(1e308, "*", 10.0)` | `OverflowError` (`결과가 너무 큽니다`) | `OverflowError: 결과가 너무 큽니다` | Pass | 5. 예외 처리 규칙 / 6. calculate |
| TC-021 | 경계값 | 뺄셈 오버플로 | `import calculator` | `calculate(-1e308, "-", 1e308)` | `OverflowError` (`결과가 너무 큽니다`) | `OverflowError: 결과가 너무 큽니다` | Pass | 5. 예외 처리 규칙 / 6. calculate |
| TC-022 | 정상 | OPERATORS 키 구성 | `import calculator` | `set(calculator.OPERATORS)` | `{"+", "-", "*", "/"}` | `{"+", "-", "*", "/"}` | Pass | 3. 시그니처 / 6. calculate |
| TC-023 | 정상 | 소스에 eval 미사용 | `src/calculator.py` 존재 | 소스 텍스트에서 `eval(` 검색 | 없음 | 없음 | Pass | 1. 목적 / 6. calculate |
| TC-024 | 정상 | 앞뒤 공백 제거 | `import calculator` | `parse_number("  3.5 ")` | `3.5` | `3.5` | Pass | 6. parse_number |
| TC-025 | 정상 | 음수 문자열 | `import calculator` | `parse_number("-5")` | `-5.0` | `-5.0` | Pass | 6. parse_number |
| TC-026 | 정상 | 지수 표기 | `import calculator` | `parse_number("1e3")` | `1000.0` | `1000.0` | Pass | 6. parse_number |
| TC-027 | 경계값 | 밑줄 구분자 숫자 허용 (설계 확인 필요) | `import calculator` | `parse_number("1_000")` | `1000.0` | `1000.0` | Pass | 6. parse_number |
| TC-028 | 예외 | 문자 입력 | `import calculator` | `parse_number("abc")` | `ValueError` (`숫자가 아닙니다`) | `ValueError: 숫자가 아닙니다: abc` | Pass | 5. 예외 처리 규칙 / 6. parse_number |
| TC-029 | 경계값 | 빈 문자열 | `import calculator` | `parse_number("")` | `ValueError` (`숫자가 아닙니다`) | `ValueError: 숫자가 아닙니다: ` | Pass | 5. 예외 처리 규칙 / 6. parse_number |
| TC-030 | 예외 | 쉼표 구분자 거부 (설계 확인 필요) | `import calculator` | `parse_number("1,000")` | `ValueError` (`숫자가 아닙니다`) | `ValueError: 숫자가 아닙니다: 1,000` | Pass | 5. 예외 처리 규칙 / 6. parse_number |
| TC-031 | 예외 | inf 거부 | `import calculator` | `parse_number("inf")` | `ValueError` (`숫자가 아닙니다`) | `ValueError: 숫자가 아닙니다: inf` | Pass | 5. 예외 처리 규칙 / 6. parse_number |
| TC-032 | 예외 | -Infinity 거부 | `import calculator` | `parse_number("-Infinity")` | `ValueError` (`숫자가 아닙니다`) | `ValueError: 숫자가 아닙니다: -Infinity` | Pass | 5. 예외 처리 규칙 / 6. parse_number |
| TC-033 | 예외 | nan 거부 | `import calculator` | `parse_number("nan")` | `ValueError` (`숫자가 아닙니다`) | `ValueError: 숫자가 아닙니다: nan` | Pass | 5. 예외 처리 규칙 / 6. parse_number |
| TC-034 | 경계값 | 1e400(float 범위 초과) 거부 | `import calculator` | `parse_number("1e400")` | `ValueError` (`숫자가 아닙니다`) | `ValueError: 숫자가 아닙니다: 1e400` | Pass | 5. 예외 처리 규칙 / 6. parse_number |
| TC-035 | 예외 | 예외 메시지에 strip한 입력 사용 | `import calculator` | `parse_number(" abc ")` | 메시지 정확히 `숫자가 아닙니다: abc` | `숫자가 아닙니다: abc` | Pass | 3. 시그니처 / 6. parse_number |
| TC-036 | 정상 | 정수값 포맷 | `import calculator` | `format_result(5.0)` | `"5"` | `"5"` | Pass | 6. format_result |
| TC-037 | 정상 | 음의 정수값 포맷 | `import calculator` | `format_result(-6.0)` | `"-6"` | `"-6"` | Pass | 6. format_result |
| TC-038 | 정상 | 소수값 포맷 | `import calculator` | `format_result(3.5)` | `"3.5"` | `"3.5"` | Pass | 6. format_result |
| TC-039 | 경계값 | -0.0 포맷 | `import calculator` | `format_result(-0.0)` | `"0"` | `"0"` | Pass | 6. format_result |
| TC-040 | 경계값 | 반올림 없이 출력 (설계 확인 필요) | `import calculator` | `format_result(0.1 + 0.2)` | `"0.30000000000000004"` | `"0.30000000000000004"` | Pass | 6. format_result |
| TC-041 | 정상 | main 덧셈 | `input` monkeypatch, `capsys` | `"2"`, `"+"`, `"3"` | 반환 `0`, stdout 마지막 줄 `5`, stderr `""` | 반환 `0`, stdout `5`, stderr `""` | Pass | 4. 입출력 규칙 / 6. main |
| TC-042 | 정상 | main 나눗셈 | `input` monkeypatch, `capsys` | `"7"`, `"/"`, `"2"` | 반환 `0`, stdout 마지막 줄 `3.5` | 반환 `0`, stdout `3.5` | Pass | 4. 입출력 규칙 / 6. main |
| TC-043 | 경계값 | main 입력 공백 제거 | `input` monkeypatch, `capsys` | `" 4 "`, `" * "`, `" 2.5 "` | 반환 `0`, stdout 마지막 줄 `10` | 반환 `0`, stdout `10` | Pass | 4. 입출력 규칙 / 6. main |
| TC-044 | 정상 | main 음수 결과 | `input` monkeypatch, `capsys` | `"10"`, `"-"`, `"15"` | 반환 `0`, stdout 마지막 줄 `-5` | 반환 `0`, stdout `-5` | Pass | 4. 입출력 규칙 |
| TC-045 | 예외 | main 숫자 아닌 첫 입력, 즉시 종료 | `input` monkeypatch, `capsys` | `"abc"` | 반환 `1`, stderr에 `오류: 숫자가 아닙니다: abc`, `input()` 1회, `Traceback` 없음 | 반환 `1`, stderr `오류: 숫자가 아닙니다: abc`, `input()` 1회 | Pass | 5. 예외 처리 규칙 / 6. main |
| TC-046 | 예외 | main inf 입력 | `input` monkeypatch, `capsys` | `"inf"` | 반환 `1`, stderr에 `오류: 숫자가 아닙니다: inf`, `Traceback` 없음 | 반환 `1`, stderr `오류: 숫자가 아닙니다: inf` | Pass | 5. 예외 처리 규칙 / 6. main |
| TC-047 | 예외 | main 지원하지 않는 연산자 | `input` monkeypatch, `capsys` | `"1"`, `"%"`, `"2"` | 반환 `1`, stderr에 `오류: 지원하지 않는 연산자: %`, `Traceback` 없음 | 반환 `1`, stderr `오류: 지원하지 않는 연산자: %` | Pass | 5. 예외 처리 규칙 / 6. main |
| TC-048 | 예외 | main 0으로 나누기 | `input` monkeypatch, `capsys` | `"1"`, `"/"`, `"0"` | 반환 `1`, stderr에 `오류: 0으로 나눌 수 없습니다`, `Traceback` 없음 | 반환 `1`, stderr `오류: 0으로 나눌 수 없습니다` (재작업 1회차 후) | Pass | 5. 예외 처리 규칙 / 6. main |
| TC-049 | 예외 | main 결과 오버플로 | `input` monkeypatch, `capsys` | `"1e308"`, `"*"`, `"10"` | 반환 `1`, stderr에 `오류: 결과가 너무 큽니다`, `Traceback` 없음 | 반환 `1`, stderr `오류: 결과가 너무 큽니다` | Pass | 5. 예외 처리 규칙 / 6. main |
| TC-050 | 예외 | main EOF | `input`이 `EOFError` 발생 | `EOFError` | 반환 `1`, stderr에 `종료합니다`, `Traceback` 없음 | 반환 `1`, stderr `종료합니다` | Pass | 5. 예외 처리 규칙 / 6. main |
| TC-051 | 예외 | main Ctrl+C | `input`이 `KeyboardInterrupt` 발생 | `KeyboardInterrupt` | 반환 `1`, stderr에 `종료합니다`, `Traceback` 없음 | 반환 `1`, stderr `종료합니다` | Pass | 5. 예외 처리 규칙 / 6. main |

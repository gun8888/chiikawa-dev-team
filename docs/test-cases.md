| TC ID | 분류(정상/경계값/예외) | 테스트 항목 | 사전 조건 | 입력값 | 기대 결과 | 관련 스펙 항목 |
|---|---|---|---|---|---|---|
| TC-001 | 정상 | 계산 함수 4개 기본 동작 | 없음 | `add(2,3)`, `subtract(2.5,0.5)`, `multiply(-2,3)`, `divide(7,2)` | `5`, `2.0`, `-6`, `3.5` | 6. 계산 함수 / 4. 함수 예시 |
| TC-002 | 경계값 | 부동소수점 덧셈 | 없음 | `add(0.1, 0.2)` | `pytest.approx(0.3)` | 6. 계산 함수 |
| TC-003 | 예외 | divide 0 나누기 | 없음 | `divide(1,0)`, `divide(1.0,0.0)`, `divide(1.0,-0.0)` | 각각 `ZeroDivisionError` | 5. 예외 처리 / 6. 계산 함수 |
| TC-004 | 경계값 | 타입 검사 없음 | 없음 | `add(True, 1)` | `2` | 3. 시그니처 / 6. 계산 함수 |
| TC-005 | 정상 | calculate 4개 연산자 | 없음 | `(3.0,"+",4.0)`, `(3.0,"-",4.0)`, `(3.0,"*",4.0)`, `(1.0,"/",4.0)` | `7.0`, `-1.0`, `12.0`, `0.25` | 6. calculate |
| TC-006 | 예외 | 지원하지 않는 연산자 | 없음 | op = `"%"`, `"x"`, `"**"`, `""`, `" +"` | `ValueError`, match `지원하지 않는 연산자` | 5. 예외 처리 / 6. calculate |
| TC-007 | 예외 | calculate 0 나누기 | 없음 | `calculate(1.0,"/",0.0)` | `ZeroDivisionError` | 3. calculate / 6. calculate |
| TC-008 | 예외 | 결과 오버플로 | 없음 | `(1e308,"*",10.0)`, `(-1e308,"-",1e308)` | `OverflowError`, match `결과가 너무 큽니다` | 5. 예외 처리 / 6. calculate |
| TC-009 | 정상 | OPERATORS 키 집합 | 없음 | `set(OPERATORS)` | `{"+","-","*","/"}` | 3. 시그니처 / 6. calculate |
| TC-010 | 정상 | 소스에 eval 없음 | `src/calculator.py` 존재 | 소스 텍스트 | `eval(` 미포함 | 1. 목적 / 6. calculate |
| TC-011 | 정상 | parse_number 정상 변환 | 없음 | `"  3.5 "`, `"-5"`, `"1e3"`, `"1_000"` | `3.5`, `-5.0`, `1000.0`, `1000.0` | 6. parse_number |
| TC-012 | 예외 | 숫자 아닌 문자열 | 없음 | `"abc"`, `""`, `"1,000"` | `ValueError`, match `숫자가 아닙니다` | 5. 예외 처리 / 6. parse_number |
| TC-013 | 예외 | inf/nan 입력 | 없음 | `"inf"`, `"-Infinity"`, `"nan"`, `"1e400"` | `ValueError`, match `숫자가 아닙니다` | 5. 예외 처리 / 6. parse_number |
| TC-014 | 경계값 | 오류 메시지는 strip된 입력 | 없음 | `" abc "` | 메시지 정확히 `숫자가 아닙니다: abc` | 3. parse_number / 6. parse_number |
| TC-015 | 정상 | format_result 정수/소수/음수/-0.0 | 없음 | `5.0`, `-6.0`, `3.5`, `-0.0` | `"5"`, `"-6"`, `"3.5"`, `"0"` | 6. format_result |
| TC-016 | 경계값 | format_result 반올림 없음 | 없음 | `0.1 + 0.2` | `"0.30000000000000004"` | 6. format_result |
| TC-017 | 정상 | main 덧셈 | input 모킹 | `"2"`, `"+"`, `"3"` | 반환 `0`, stdout 마지막 줄 `5`, stderr `""` | 4. 입출력 / 6. main |
| TC-018 | 정상 | main 나눗셈 | input 모킹 | `"7"`, `"/"`, `"2"` | 반환 `0`, stdout 마지막 줄 `3.5` | 4. 입출력 / 6. main |
| TC-019 | 경계값 | main 공백 포함 입력 | input 모킹 | `" 4 "`, `" * "`, `" 2.5 "` | 반환 `0`, stdout 마지막 줄 `10` | 4. 입출력 / 6. main |
| TC-020 | 예외 | main 숫자 아닌 입력 | input 모킹 | `"abc"` | 반환 `1`, stderr에 `오류: 숫자가 아닙니다: abc`, input 1회 호출 | 5. 예외 처리 / 6. main |
| TC-021 | 예외 | main inf 입력 | input 모킹 | `"inf"` | 반환 `1`, stderr에 `오류: 숫자가 아닙니다: inf` | 5. 예외 처리 / 6. main |
| TC-022 | 예외 | main 미지원 연산자 | input 모킹 | `"1"`, `"%"`, `"2"` | 반환 `1`, stderr에 `오류: 지원하지 않는 연산자: %` | 5. 예외 처리 / 6. main |
| TC-023 | 예외 | main 0 나누기 | input 모킹 | `"1"`, `"/"`, `"0"` | 반환 `1`, stderr에 `오류: 0으로 나눌 수 없습니다` | 5. 예외 처리 / 6. main |
| TC-024 | 예외 | main 오버플로 | input 모킹 | `"1e308"`, `"*"`, `"10"` | 반환 `1`, stderr에 `오류: 결과가 너무 큽니다` | 5. 예외 처리 / 6. main |
| TC-025 | 예외 | main EOF | input이 `EOFError` | 없음 | 반환 `1`, stderr에 `종료합니다` | 5. 예외 처리 / 6. main |
| TC-026 | 예외 | main Ctrl+C | input이 `KeyboardInterrupt` | 없음 | 반환 `1`, stderr에 `종료합니다` | 5. 예외 처리 / 6. main |
| TC-027 | 예외 | 오류 시 트레이스백·결과 출력 없음 | TC-020~026 입력 | 각 오류 입력 | stderr에 `Traceback` 없음, stdout에 결과 없음 | 5. 예외 처리 / 6. main |
| TC-028 | 정상 | 전체 테스트 실행 | 저장소 루트 | `python -m pytest -q` | 전부 통과 | 6. 실행 |

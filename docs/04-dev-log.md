# 04. 개발 로그

## [대사]
랏코: 우사기... 기합 소리 잘 들었다. 아직 멀었지만, 안 A만 골라낸 건 좋은 눈이다.
랏코: 토벌(구현)은 끝났다. 스펙대로 한 치도 벗어나지 않았다.
랏코: 쿠리만쥬, 검증 부탁한다.

## [결과물]
### 변경 파일
- src/calculator.py  (새로 만듦)
- pytest.ini  (새로 만듦, 저장소 루트, 스펙의 2줄 그대로)

### 변경 요약
- `src/calculator.py`: 스펙 3절 시그니처 그대로 `add`, `subtract`, `multiply`, `divide`, `OPERATORS`, `calculate`, `parse_number`, `format_result`, `main` 구현. 클래스·사용자 정의 예외·`eval()` 없음. 표준 라이브러리 `math`, `sys`, `collections.abc.Callable`(타입 힌트용)만 사용.
- `main()`은 `ValueError`, `ZeroDivisionError`, `OverflowError`, `EOFError`/`KeyboardInterrupt`만 잡아 stderr에 한 줄 출력 후 `1` 반환. 정상 시 stdout에 결과 한 줄, `0` 반환. `sys.exit()`는 `__main__` 블록에서만 호출.
- `tests/`는 만들지 않음(쿠리만쥬 담당).
- 실행 확인 (Python 3.12.10, `python src/calculator.py`에 표준입력 주입):
  - `2 + 3` -> `5`, rc=0 / ` 4 `,` * `,` 2.5 ` -> `10`, rc=0
  - `1 / 0` -> `오류: 0으로 나눌 수 없습니다`, rc=1
  - `abc` -> `오류: 숫자가 아닙니다: abc`, rc=1 (첫 입력에서 바로 종료)
  - `1e308 * 10` -> `오류: 결과가 너무 큽니다`, rc=1
  - `1 % 2` -> `오류: 지원하지 않는 연산자: %`, rc=1
  - 입력 도중 EOF -> `종료합니다`, rc=1
  - `format_result(-0.0) == "0"`, `parse_number(" abc ")` 메시지, inf/nan/`1e400`/`1,000`/빈 문자열 거부, `calculate(-1e308, "-", 1e308)` OverflowError 확인.
  - 참고: Windows 콘솔(cp949) 파이프에서는 한글 출력이 깨져 보이나 코드 문제는 아님. pytest `capsys`에는 영향 없음.
- 스펙 문제 보고: 없음.

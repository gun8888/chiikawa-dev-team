"""숫자 2개와 연산자 1개를 입력받아 사칙연산 결과를 출력하는 모듈."""

import math
import sys
from collections.abc import Callable


def add(a: float, b: float) -> float:
    """두 숫자 a, b의 합을 반환한다."""
    return a + b


def subtract(a: float, b: float) -> float:
    """두 숫자 a, b의 차(a - b)를 반환한다."""
    return a - b


def multiply(a: float, b: float) -> float:
    """두 숫자 a, b의 곱을 반환한다."""
    return a * b


def divide(a: float, b: float) -> float:
    """두 숫자 a, b의 몫(a / b)을 반환한다. b가 0이면 ZeroDivisionError."""
    return a / b


OPERATORS: dict[str, Callable[[float, float], float]] = {
    "+": add, "-": subtract, "*": multiply, "/": divide,
}


def calculate(a: float, op: str, b: float) -> float:
    if op not in OPERATORS:
        raise ValueError(f"지원하지 않는 연산자: {op}")
    result = OPERATORS[op](a, b)
    if not math.isfinite(result):
        raise OverflowError("결과가 너무 큽니다")
    return result


def parse_number(text: str) -> float:
    stripped = text.strip()
    try:
        value = float(stripped)
    except ValueError as e:
        raise ValueError(f"숫자가 아닙니다: {stripped}") from e
    if not math.isfinite(value):
        raise ValueError(f"숫자가 아닙니다: {stripped}")
    return value


def format_result(value: float) -> str:
    return str(int(value)) if value.is_integer() else str(value)


def main() -> int:
    try:
        a = parse_number(input("첫 번째 숫자: "))
        op = input("연산자 (+ - * /): ").strip()
        b = parse_number(input("두 번째 숫자: "))
        result = calculate(a, op, b)
    except ValueError as e:
        print(f"오류: {e}", file=sys.stderr)
        return 1
    except ZeroDivisionError:
        print("오류: 0으로 나눌 수 없습니다", file=sys.stderr)
        return 1
    except OverflowError:
        print("오류: 결과가 너무 큽니다", file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("종료합니다", file=sys.stderr)
        return 1
    print(format_result(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())

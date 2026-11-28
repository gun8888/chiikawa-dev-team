"""docs/test-cases.md의 TC를 1:1로 옮긴 pytest 테스트."""

from pathlib import Path

import pytest

import calculator
from calculator import (
    add, subtract, multiply, divide, calculate, parse_number, format_result, main,
)


# --- 계산 함수 ---
def test_tc001_add():
    assert add(2, 3) == 5


def test_tc002_subtract():
    assert subtract(2.5, 0.5) == 2.0


def test_tc003_multiply():
    assert multiply(-2, 3) == -6


def test_tc004_divide():
    assert divide(7, 2) == 3.5


def test_tc005_add_float_approx():
    assert add(0.1, 0.2) == pytest.approx(0.3)


def test_tc006_divide_int_zero():
    with pytest.raises(ZeroDivisionError):
        divide(1, 0)


def test_tc007_divide_float_zero():
    with pytest.raises(ZeroDivisionError):
        divide(1.0, 0.0)


def test_tc008_divide_negative_zero():
    with pytest.raises(ZeroDivisionError):
        divide(1.0, -0.0)


def test_tc009_add_bool_no_type_check():
    assert add(True, 1) == 2


# --- calculate ---
def test_tc010_calculate_add():
    assert calculate(3.0, "+", 4.0) == 7.0


def test_tc011_calculate_subtract():
    assert calculate(3.0, "-", 4.0) == -1.0


def test_tc012_calculate_multiply():
    assert calculate(3.0, "*", 4.0) == 12.0


def test_tc013_calculate_divide():
    assert calculate(1.0, "/", 4.0) == 0.25


def test_tc014_calculate_op_percent():
    with pytest.raises(ValueError, match="지원하지 않는 연산자"):
        calculate(1.0, "%", 2.0)


def test_tc015_calculate_op_x():
    with pytest.raises(ValueError, match="지원하지 않는 연산자"):
        calculate(1.0, "x", 2.0)


def test_tc016_calculate_op_power():
    with pytest.raises(ValueError, match="지원하지 않는 연산자"):
        calculate(1.0, "**", 2.0)


def test_tc017_calculate_op_empty():
    with pytest.raises(ValueError, match="지원하지 않는 연산자"):
        calculate(1.0, "", 2.0)


def test_tc018_calculate_op_leading_space():
    with pytest.raises(ValueError, match="지원하지 않는 연산자"):
        calculate(1.0, " +", 2.0)


def test_tc019_calculate_divide_zero():
    with pytest.raises(ZeroDivisionError):
        calculate(1.0, "/", 0.0)


def test_tc020_calculate_overflow_multiply():
    with pytest.raises(OverflowError, match="결과가 너무 큽니다"):
        calculate(1e308, "*", 10.0)


def test_tc021_calculate_overflow_subtract():
    with pytest.raises(OverflowError, match="결과가 너무 큽니다"):
        calculate(-1e308, "-", 1e308)


def test_tc022_operators_keys():
    assert set(calculator.OPERATORS) == {"+", "-", "*", "/"}


def test_tc023_no_eval_in_source():
    assert "eval(" not in Path(calculator.__file__).read_text(encoding="utf-8")


# --- parse_number ---
def test_tc024_parse_strip():
    assert parse_number("  3.5 ") == 3.5


def test_tc025_parse_negative():
    assert parse_number("-5") == -5.0


def test_tc026_parse_exponent():
    assert parse_number("1e3") == 1000.0


def test_tc027_parse_underscore():
    assert parse_number("1_000") == 1000.0


def test_tc028_parse_abc():
    with pytest.raises(ValueError, match="숫자가 아닙니다"):
        parse_number("abc")


def test_tc029_parse_empty():
    with pytest.raises(ValueError, match="숫자가 아닙니다"):
        parse_number("")


def test_tc030_parse_comma():
    with pytest.raises(ValueError, match="숫자가 아닙니다"):
        parse_number("1,000")


def test_tc031_parse_inf():
    with pytest.raises(ValueError, match="숫자가 아닙니다"):
        parse_number("inf")


def test_tc032_parse_negative_infinity():
    with pytest.raises(ValueError, match="숫자가 아닙니다"):
        parse_number("-Infinity")


def test_tc033_parse_nan():
    with pytest.raises(ValueError, match="숫자가 아닙니다"):
        parse_number("nan")


def test_tc034_parse_1e400():
    with pytest.raises(ValueError, match="숫자가 아닙니다"):
        parse_number("1e400")


def test_tc035_parse_message_exact():
    with pytest.raises(ValueError) as exc:
        parse_number(" abc ")
    assert str(exc.value) == "숫자가 아닙니다: abc"


# --- format_result ---
def test_tc036_format_int():
    assert format_result(5.0) == "5"


def test_tc037_format_negative_int():
    assert format_result(-6.0) == "-6"


def test_tc038_format_fraction():
    assert format_result(3.5) == "3.5"


def test_tc039_format_negative_zero():
    assert format_result(-0.0) == "0"


def test_tc040_format_no_rounding():
    assert format_result(0.1 + 0.2) == "0.30000000000000004"


# --- main ---
def run_main(monkeypatch, capsys, inputs):
    """inputs 항목을 순서대로 input()에 돌려준다. 예외 인스턴스면 raise."""
    calls = []

    def fake_input(prompt=""):
        item = inputs[len(calls)]
        calls.append(prompt)
        if isinstance(item, BaseException):
            raise item
        return item

    monkeypatch.setattr("builtins.input", fake_input)
    rc = main()
    out, err = capsys.readouterr()
    return rc, out, err, calls


def last_line(out):
    return out.strip().splitlines()[-1]


def test_tc041_main_add(monkeypatch, capsys):
    rc, out, err, _ = run_main(monkeypatch, capsys, ["2", "+", "3"])
    assert (rc, last_line(out), err) == (0, "5", "")


def test_tc042_main_divide(monkeypatch, capsys):
    rc, out, err, _ = run_main(monkeypatch, capsys, ["7", "/", "2"])
    assert (rc, last_line(out), err) == (0, "3.5", "")


def test_tc043_main_whitespace(monkeypatch, capsys):
    rc, out, err, _ = run_main(monkeypatch, capsys, [" 4 ", " * ", " 2.5 "])
    assert (rc, last_line(out), err) == (0, "10", "")


def test_tc044_main_subtract_negative(monkeypatch, capsys):
    rc, out, err, _ = run_main(monkeypatch, capsys, ["10", "-", "15"])
    assert (rc, last_line(out), err) == (0, "-5", "")


def test_tc045_main_not_number(monkeypatch, capsys):
    rc, out, err, calls = run_main(monkeypatch, capsys, ["abc", "+", "1"])
    assert rc == 1
    assert "오류: 숫자가 아닙니다: abc" in err
    assert len(calls) == 1
    assert "Traceback" not in err


def test_tc046_main_inf(monkeypatch, capsys):
    rc, out, err, _ = run_main(monkeypatch, capsys, ["inf", "+", "1"])
    assert rc == 1
    assert "오류: 숫자가 아닙니다: inf" in err
    assert "Traceback" not in err


def test_tc047_main_bad_operator(monkeypatch, capsys):
    rc, out, err, _ = run_main(monkeypatch, capsys, ["1", "%", "2"])
    assert rc == 1
    assert "오류: 지원하지 않는 연산자: %" in err
    assert "Traceback" not in err


def test_tc048_main_divide_zero(monkeypatch, capsys):
    rc, out, err, _ = run_main(monkeypatch, capsys, ["1", "/", "0"])
    assert rc == 1
    assert "오류: 0으로 나눌 수 없습니다" in err
    assert "Traceback" not in err


def test_tc049_main_overflow(monkeypatch, capsys):
    rc, out, err, _ = run_main(monkeypatch, capsys, ["1e308", "*", "10"])
    assert rc == 1
    assert "오류: 결과가 너무 큽니다" in err
    assert "Traceback" not in err


def test_tc050_main_eof(monkeypatch, capsys):
    rc, out, err, _ = run_main(monkeypatch, capsys, [EOFError()])
    assert rc == 1
    assert "종료합니다" in err
    assert "Traceback" not in err


def test_tc051_main_keyboard_interrupt(monkeypatch, capsys):
    rc, out, err, _ = run_main(monkeypatch, capsys, [KeyboardInterrupt()])
    assert rc == 1
    assert "종료합니다" in err
    assert "Traceback" not in err

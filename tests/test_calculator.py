"""docs/03-spec.md 6절 체크리스트 기반 테스트. TC ID는 docs/test-cases.md 참조."""

from pathlib import Path

import pytest

import calculator
from calculator import add, calculate, divide, format_result, multiply, parse_number, subtract


def test_tc001_basic_ops():
    assert add(2, 3) == 5
    assert subtract(2.5, 0.5) == 2.0
    assert multiply(-2, 3) == -6
    assert divide(7, 2) == 3.5


def test_tc002_float_add():
    assert add(0.1, 0.2) == pytest.approx(0.3)


@pytest.mark.parametrize("a, b", [(1, 0), (1.0, 0.0), (1.0, -0.0)])
def test_tc003_divide_by_zero(a, b):
    with pytest.raises(ZeroDivisionError):
        divide(a, b)


def test_tc004_no_type_check():
    assert add(True, 1) == 2


@pytest.mark.parametrize("a, op, b, expected", [
    (3.0, "+", 4.0, 7.0), (3.0, "-", 4.0, -1.0), (3.0, "*", 4.0, 12.0), (1.0, "/", 4.0, 0.25),
])
def test_tc005_calculate_ops(a, op, b, expected):
    assert calculate(a, op, b) == expected


@pytest.mark.parametrize("op", ["%", "x", "**", "", " +"])
def test_tc006_unsupported_operator(op):
    with pytest.raises(ValueError, match="지원하지 않는 연산자"):
        calculate(1.0, op, 2.0)


def test_tc007_calculate_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        calculate(1.0, "/", 0.0)


@pytest.mark.parametrize("a, op, b", [(1e308, "*", 10.0), (-1e308, "-", 1e308)])
def test_tc008_overflow(a, op, b):
    with pytest.raises(OverflowError, match="결과가 너무 큽니다"):
        calculate(a, op, b)


def test_tc009_operators_keys():
    assert set(calculator.OPERATORS) == {"+", "-", "*", "/"}


def test_tc010_no_eval():
    assert "eval(" not in Path(calculator.__file__).read_text(encoding="utf-8")


@pytest.mark.parametrize("text, expected", [("  3.5 ", 3.5), ("-5", -5.0), ("1e3", 1000.0), ("1_000", 1000.0)])
def test_tc011_parse_number_ok(text, expected):
    assert parse_number(text) == expected


@pytest.mark.parametrize("text", ["abc", "", "1,000"])
def test_tc012_parse_number_not_number(text):
    with pytest.raises(ValueError, match="숫자가 아닙니다"):
        parse_number(text)


@pytest.mark.parametrize("text", ["inf", "-Infinity", "nan", "1e400"])
def test_tc013_parse_number_non_finite(text):
    with pytest.raises(ValueError, match="숫자가 아닙니다"):
        parse_number(text)


def test_tc014_parse_number_message_stripped():
    with pytest.raises(ValueError) as exc:
        parse_number(" abc ")
    assert str(exc.value) == "숫자가 아닙니다: abc"


@pytest.mark.parametrize("value, expected", [(5.0, "5"), (-6.0, "-6"), (3.5, "3.5"), (-0.0, "0")])
def test_tc015_format_result(value, expected):
    assert format_result(value) == expected


def test_tc016_format_result_no_rounding():
    assert format_result(0.1 + 0.2) == "0.30000000000000004"


def run_main(monkeypatch, capsys, inputs):
    """inputs의 원소를 순서대로 input()에 돌려준다. 예외 인스턴스/클래스면 raise."""
    calls = []

    def fake_input(prompt=""):
        item = inputs[len(calls)]
        calls.append(prompt)
        if isinstance(item, type) and issubclass(item, BaseException):
            raise item
        return item

    monkeypatch.setattr("builtins.input", fake_input)
    rc = calculator.main()
    out, err = capsys.readouterr()
    return rc, out, err, calls


def last_line(out):
    return out.rstrip("\n").splitlines()[-1]


def test_tc017_main_add(monkeypatch, capsys):
    rc, out, err, _ = run_main(monkeypatch, capsys, ["2", "+", "3"])
    assert rc == 0 and last_line(out) == "5" and err == ""


def test_tc018_main_divide(monkeypatch, capsys):
    rc, out, _, _ = run_main(monkeypatch, capsys, ["7", "/", "2"])
    assert rc == 0 and last_line(out) == "3.5"


def test_tc019_main_whitespace(monkeypatch, capsys):
    rc, out, _, _ = run_main(monkeypatch, capsys, [" 4 ", " * ", " 2.5 "])
    assert rc == 0 and last_line(out) == "10"


def test_tc020_main_not_number(monkeypatch, capsys):
    rc, _, err, calls = run_main(monkeypatch, capsys, ["abc"])
    assert rc == 1 and "오류: 숫자가 아닙니다: abc" in err and len(calls) == 1


def test_tc021_main_inf(monkeypatch, capsys):
    rc, _, err, _ = run_main(monkeypatch, capsys, ["inf"])
    assert rc == 1 and "오류: 숫자가 아닙니다: inf" in err


def test_tc022_main_bad_operator(monkeypatch, capsys):
    rc, _, err, _ = run_main(monkeypatch, capsys, ["1", "%", "2"])
    assert rc == 1 and "오류: 지원하지 않는 연산자: %" in err


def test_tc023_main_divide_by_zero(monkeypatch, capsys):
    rc, _, err, _ = run_main(monkeypatch, capsys, ["1", "/", "0"])
    assert rc == 1 and "오류: 0으로 나눌 수 없습니다" in err


def test_tc024_main_overflow(monkeypatch, capsys):
    rc, _, err, _ = run_main(monkeypatch, capsys, ["1e308", "*", "10"])
    assert rc == 1 and "오류: 결과가 너무 큽니다" in err


def test_tc025_main_eof(monkeypatch, capsys):
    rc, _, err, _ = run_main(monkeypatch, capsys, [EOFError])
    assert rc == 1 and "종료합니다" in err


def test_tc026_main_keyboard_interrupt(monkeypatch, capsys):
    rc, _, err, _ = run_main(monkeypatch, capsys, [KeyboardInterrupt])
    assert rc == 1 and "종료합니다" in err


@pytest.mark.parametrize("inputs", [
    ["abc"], ["inf"], ["1", "%", "2"], ["1", "/", "0"], ["1e308", "*", "10"], [EOFError], [KeyboardInterrupt],
])
def test_tc027_main_error_no_traceback(monkeypatch, capsys, inputs):
    rc, out, err, _ = run_main(monkeypatch, capsys, inputs)
    assert rc == 1
    assert "Traceback" not in err
    assert len(err.strip().splitlines()) == 1
    assert out == ""  # 모킹한 input은 프롬프트를 출력하지 않으므로 결과 출력이 없어야 함

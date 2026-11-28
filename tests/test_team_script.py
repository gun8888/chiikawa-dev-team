import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from team_script import MIN_SECS, Step, build, duration  # noqa: E402

DOC1 = """## [대사]
치이카와: 와아... 해볼게요...!
[기합: 야하]
*스펙서를 탁 내려놓는다*
하치와레: (속마음) 어떻게든 되겠지!
*그냥 지나간다*
## [결과물]
랏코: 이건 안 나와
"""
DOC2 = """## [대사]
[기합: 우라]
랏코: 좋다.
"""
TABLE = {"야하": "yaha.mp3", "어떻게든 되겠지!": "hachiware_nantoka.mp3"}


def test_order_and_kinds_across_docs():
    steps = build([DOC1, DOC2], TABLE)
    assert [(s.name, s.text) for s in steps] == [
        ("치이카와", "와아... 해볼게요...!"), ("우사기", "야하!"),
        ("하치와레", "어떻게든 되겠지!"), ("우사기", "우라!"), ("랏코", "좋다."),
    ]


def test_kiai_takes_following_action_only():
    steps = build([DOC1, DOC2], TABLE)
    assert steps[1].kiai and steps[1].action == "스펙서를 탁 내려놓는다"
    assert steps[3].kiai and steps[3].action == ""  # 다음 줄이 대사면 행동 묘사 없음
    assert not steps[2].kiai and steps[2].action == ""  # 일반 대사 뒤 묘사는 붙이지 않는다


def test_sounds_and_inner():
    steps = build([DOC1, DOC2], TABLE)
    assert steps[1].sounds == ["yaha.mp3"]
    assert steps[2].sounds == ["hachiware_nantoka.mp3"] and steps[2].inner
    assert steps[3].sounds == [] and steps[0].sounds == []


def test_duration():
    short = Step("랏코", "응", "", False, False, [])
    long = Step("랏코", "가" * 100, "", False, False, [])
    assert duration(short) == MIN_SECS
    assert duration(long) > duration(Step("랏코", "가" * 50, "", False, False, []))
    assert duration(long, sound_secs=2.3) == 2.3  # 소리가 있으면 그 길이
    assert duration(long, sound_secs=0.4) == MIN_SECS


def test_desktop_parse_args():
    import pytest
    pytest.importorskip("PySide6")
    from desktop_team import SCALE, parse_args
    assert parse_args([]) == (False, SCALE)
    assert parse_args(["--all", "--scale", "0.5"]) == (True, 0.5)
    assert parse_args(["--scale", "1", "--all"]) == (True, 1.0)
    assert parse_args(["--scale"]) is None
    assert parse_args(["--scale", "abc"]) is None
    assert parse_args(["--scale", "0"]) is None
    assert parse_args(["--bogus"]) is None

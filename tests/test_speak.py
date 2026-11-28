import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from speak import extract_lines, match_sounds, parse  # noqa: E402

DOC = """# 제목
## [대사]
치이카와: 와아... 해볼게요...!
치이카와: (속마음) "분명... 할 수 있어...!"
[기합: 야하]
*스펙서를 탁 내려놓는다*

## [결과물]
치이카와: 이건 읽으면 안 돼
"""


def test_extract_only_dialogue_section():
    lines = extract_lines(DOC)
    assert len(lines) == 4
    assert all("읽으면 안 돼" not in l for l in lines)


def test_parse_kinds():
    assert parse("치이카와: 와아... 해볼게요...!") == ("say", "치이카와", "와아... 해볼게요...!", False)
    assert parse('치이카와: (속마음) "분명... 할 수 있어...!"') == ("say", "치이카와", "분명... 할 수 있어...!", True)
    assert parse("[기합: 야하]") == ("kiai", None, "야하", False)
    assert parse("*스펙서를 탁 내려놓는다*")[0] == "skip"


def test_match_sounds_prefers_longer_phrase_in_order():
    table = {"하아~~~...": "kurimanju_haa.mp3", "하아": "haa.mp3", "야하": "yaha.mp3"}
    assert match_sounds("하아~~~...", table) == ["kurimanju_haa.mp3"]
    assert match_sounds("야하! 그리고 하아", table) == ["yaha.mp3", "haa.mp3"]
    assert match_sounds("아무 말", table) == []

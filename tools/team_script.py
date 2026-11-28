"""바탕화면 팀 화면의 대사 재생 순서(화면 코드와 분리해 pytest로 검사한다)."""
from collections import namedtuple

from speak import ALL_DOCS, ROOT, extract_lines, match_sounds, parse

MIN_SECS = 1.5
SECS_PER_CHAR = 0.12

# kiai면 text는 기합, action은 바로 다음 *행동 묘사* 줄
Step = namedtuple("Step", "name text action kiai inner sounds")


def build(texts, table):
    """문서 본문 목록 → 화면에 보여 줄 줄 목록(문서 순서, 문서 안 순서 그대로)."""
    steps = []
    for text in texts:
        lines = extract_lines(text)
        for i, line in enumerate(lines):
            kind, name, said, inner = parse(line)
            if kind == "kiai":
                nxt = lines[i + 1] if i + 1 < len(lines) else ""
                action = nxt.strip("*").strip() if len(nxt) > 1 and nxt[0] == nxt[-1] == "*" else ""
                shout = said if said.endswith(("!", "?", "~")) else said + "!"
                steps.append(Step("우사기", shout, action, True, False, [table[said]] if said in table else []))
            elif kind == "say":
                steps.append(Step(name, said, "", False, inner, match_sounds(said, table)))
    return steps


def duration(step, sound_secs=0):
    """소리 길이(초)가 있으면 그 길이, 없으면 글자 수에 비례. 최소 MIN_SECS."""
    return max(MIN_SECS, sound_secs or len(step.text) * SECS_PER_CHAR)


def read_docs(paths=ALL_DOCS):
    return [(ROOT / p).read_text(encoding="utf-8") for p in paths if (ROOT / p).exists()]

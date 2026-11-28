"""docs의 `## [대사]` 섹션을 말풍선용 글자로 보여 주고, 등록된 명대사는 소리 파일을 재생한다.

    python tools/speak.py docs/02-plan.md
    python tools/speak.py --all
    python tools/speak.py --tts --all     # 등록된 소리가 없는 대사는 edge-tts로 읽는다
"""
import asyncio
import hashlib
import json
import re
import sys
from pathlib import Path

# --tts 목소리 설정: 숫자만 바꿔서 조절한다. rate/volume은 %, pitch는 Hz.
VOICES = {
    "치이카와": {"voice": "ko-KR-SunHiNeural", "rate": -25, "pitch": 40},
    "하치와레": {"voice": "ko-KR-SunHiNeural", "rate": 10, "pitch": 15},
    "랏코": {"voice": "ko-KR-InJoonNeural", "rate": 0, "pitch": -10},
    "쿠리만쥬": {"voice": "ko-KR-InJoonNeural", "rate": -40, "pitch": -25},
}
KIAI_VOICE = {"voice": "ko-KR-SunHiNeural", "rate": 30, "pitch": 60}  # --tts에서 소리 파일 없는 우사기 기합
INNER_VOLUME = -60  # --tts에서 (속마음) 줄의 볼륨 %

ROOT = Path(__file__).resolve().parent.parent
SOUNDS = ROOT / "sounds"
ALL_DOCS = ["docs/01-research.md", "docs/02-plan.md", "docs/03-spec.md",
            "docs/04-dev-log.md", "docs/qa-report.md"]
CACHE = ROOT / ".cache" / "voice"


def extract_lines(text):
    """`## [대사]` 아래부터 다음 `## ` 제목 전까지의 줄. 문서에 섹션이 여러 개면 모두 모은다."""
    out, inside = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line.strip() == "## [대사]"
        elif inside and line.strip():
            out.append(line.strip())
    return out


def parse(line):
    """한 줄을 (종류, 이름, 대사, 속마음 여부)로 바꾼다. 종류: say / kiai / skip."""
    m = re.fullmatch(r"\[기합:\s*(.+?)\]", line)
    if m:
        return "kiai", None, m.group(1), False
    if line.startswith("*") and line.endswith("*"):
        return "skip", None, line, False
    name, sep, said = line.partition(":")
    if not sep or name.strip() not in VOICES:
        return "skip", None, line, False
    said = re.sub(r"\*[^*]*\*", "", said).strip()  # 줄 안의 *행동 묘사*도 뺀다
    inner = said.startswith("(속마음)") or (said.startswith("(") and said.endswith(")"))
    if said.startswith("(속마음)"):
        said = said[len("(속마음)"):]
    elif inner:
        said = said[1:-1]
    return "say", name.strip(), said.strip().strip('"“”').strip(), inner


def match_sounds(said, table):
    """대사에 들어 있는 등록 문구의 소리 파일들(대사 속 순서). 긴 문구 안에 든 짧은 문구는 뺀다."""
    found = []
    for phrase in sorted((p for p in table if p in said), key=len, reverse=True):
        if not any(phrase in longer for longer, _ in found):
            found.append((phrase, table[phrase]))
    return [f for _, f in sorted(found, key=lambda pf: said.index(pf[0]))]


def play(path):
    """Windows 내장 MCI(winmm)로 mp3를 끝까지 재생한다. 추가 설치 없음. 실패하면 이유를 돌려준다."""
    if sys.platform != "win32":
        return "Windows에서만 재생할 수 있습니다"
    import ctypes
    mci = ctypes.windll.winmm.mciSendStringW
    if mci(f'open "{path}" type mpegvideo alias speak', None, 0, None):
        return f"재생 실패: {path}"
    mci("play speak wait", None, 0, None)
    mci("close speak", None, 0, None)
    return None


class Voice:
    """--tts 전용 edge-tts 음성. 쓸 수 없으면 reason에 이유가 남고 조용히 넘어간다."""

    def __init__(self):
        self.reason = None
        try:
            import edge_tts
            self.edge_tts = edge_tts
        except ImportError:
            self.fail("edge-tts가 설치되어 있지 않습니다 (pip install edge-tts)")

    def speak(self, text, cfg, volume=0):
        if self.reason or not text:
            return
        key = f"{text}|{cfg['voice']}|{cfg['rate']}|{cfg['pitch']}|{volume}"
        path = CACHE / (hashlib.sha1(key.encode("utf-8")).hexdigest() + ".mp3")
        if not path.exists():
            CACHE.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".part")
            try:
                asyncio.run(self.edge_tts.Communicate(
                    text, cfg["voice"], rate=f"{cfg['rate']:+d}%",
                    pitch=f"{cfg['pitch']:+d}Hz", volume=f"{volume:+d}%").save(str(tmp)))
                tmp.replace(path)
            except Exception as e:  # 네트워크 끊김 등: 이후는 글자로만 보여 준다
                tmp.unlink(missing_ok=True)
                self.fail(f"음성 생성 실패 ({type(e).__name__}: {e})")
                return
        err = play(path)
        if err:
            self.fail(err)

    def fail(self, reason):
        self.reason = reason
        print(f"VOICE_UNAVAILABLE: {reason}")


def play_mapped(files):
    """등록된 소리 파일을 재생한다. 하나라도 재생했으면 True."""
    played = False
    for name in files:
        path = SOUNDS / name
        if not path.exists():
            print(f"SOUND_MISSING: {name}")
        elif err := play(path):
            print(f"SOUND_ERROR: {err}")
        else:
            played = True
    return played


def read_doc(path, table, voice):
    file = Path(path) if Path(path).is_absolute() else ROOT / path
    if not file.exists():
        print(f"(건너뜀: {path} 없음)")
        return
    print(f"== {path}")
    for line in extract_lines(file.read_text(encoding="utf-8")):
        kind, name, said, inner = parse(line)
        if kind == "skip":
            continue
        if kind == "kiai":
            print(f"우사기: {said}")
            if not play_mapped([table[said]] if said in table else []) and voice:
                voice.speak(said, KIAI_VOICE)
        else:
            print(f"{name}: {'(속마음) ' if inner else ''}{said}")
            if not play_mapped(match_sounds(said, table)) and voice:
                voice.speak(said, VOICES[name], INNER_VOLUME if inner else 0)


def load_table():
    file = SOUNDS / "lines.json"
    if not file.exists():
        return {}
    try:
        return json.loads(file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"SOUND_TABLE_ERROR: {file} ({e}) — 소리 없이 진행합니다")
        return {}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # 파이프 출력이 cp949로 깨지지 않게
    tts = "--tts" in argv
    if tts:
        argv.remove("--tts")
    if argv == ["--all"]:
        docs = ALL_DOCS
    elif len(argv) == 1 and not argv[0].startswith("-"):
        docs = argv
    else:
        print("사용법: python tools/speak.py [--tts] <문서.md> | --all")
        return 2
    table = load_table()
    voice = Voice() if tts else None
    for d in docs:
        read_doc(d, table, voice)
    return 0


if __name__ == "__main__":
    sys.exit(main())

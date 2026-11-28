"""Stop hook: src/ 또는 tests/의 .py 파일이 지난 실행 이후 바뀌었으면 pytest를 한 번 돌리고 요약만 보여 준다.

바뀌었는지는 파일 경로·크기·수정 시각의 해시를 .cache/hooks/stop_state.txt에 저장해 비교한다.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
STATE = ROOT / ".cache" / "hooks" / "stop_state.txt"


def snapshot():
    h = hashlib.sha1()
    for folder in ("src", "tests"):
        for f in sorted((ROOT / folder).rglob("*.py")):
            st = f.stat()
            h.update(f"{f.relative_to(ROOT)}|{st.st_size}|{st.st_mtime_ns}\n".encode("utf-8"))
    return h.hexdigest()


def summarize(output):
    """pytest -q 마지막 요약 줄에서 통과/실패/오류 수를 뽑는다."""
    counts = {k: int(n) for n, k in re.findall(r"(\d+) (passed|failed|error|errors)", output)}
    errors = counts.get("error", 0) + counts.get("errors", 0)
    text = f"통과 {counts.get('passed', 0)} / 실패 {counts.get('failed', 0)}"
    return text + (f" / 오류 {errors}" if errors else "")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    current = snapshot()
    if STATE.exists() and STATE.read_text(encoding="utf-8").strip() == current:
        return 0  # 변경 없음: 실행하지 않는다
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "tests/", "-q"], cwd=ROOT,
                           capture_output=True, env=env, timeout=110)
        out = r.stdout.decode("utf-8", errors="replace")
        msg = f"pytest (src/·tests/ 변경 감지): {summarize(out)}"
        if r.returncode not in (0, 1):  # 2~5: 수집 오류, pytest 없음 등
            last = (out.strip().splitlines() or [r.stderr.decode('utf-8', errors='replace').strip()])[-1]
            msg = f"pytest 실행 문제 (종료 코드 {r.returncode}): {last}"
    except subprocess.TimeoutExpired:
        msg = "pytest 시간 초과 (110초)"
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(current, encoding="utf-8")
    print(json.dumps({"systemMessage": msg}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

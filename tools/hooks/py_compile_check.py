"""PostToolUse hook: Write/Edit로 저장된 .py 파일을 `python -m py_compile`로 검사한다.

문법 오류가 있으면 종료 코드 2로 끝내서 오류 메시지(stderr)를 Claude에게 돌려준다.
"""
import json
import os
import subprocess
import sys
from pathlib import Path


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return 0  # 입력을 못 읽으면 작업을 막지 않는다
    path = (data.get("tool_input") or {}).get("file_path") or ""
    if not path.endswith(".py") or not Path(path).is_file():
        return 0
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    r = subprocess.run([sys.executable, "-m", "py_compile", path],
                       capture_output=True, env=env, timeout=30)
    if r.returncode == 0:
        return 0
    msg = (r.stderr or r.stdout).decode("utf-8", errors="replace").strip()
    print(f"py_compile 문법 오류: {path}\n{msg}\n이 파일의 문법 오류를 바로 고쳐 주세요.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())

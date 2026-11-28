"""Ask ChatGPT via Codex CLI. Usage: python tools/ask_gpt.py "질문"

Prints only the final answer, or one line `GPT_UNAVAILABLE: <reason>` (exit code 0).
"""
import os
import subprocess
import sys
import tempfile

# Windows consoles/pipes default to cp949; force UTF-8 so Korean prints in Git Bash and cmd
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

PREFIX = "파일을 만들거나 수정하지 말고, 명령어도 실행하지 말고, 텍스트로만 답해.\n\n"
TIMEOUT = 90


def unavailable(reason):
    print(f"GPT_UNAVAILABLE: {reason}")
    sys.exit(0)


def classify(err):
    low = err.lower()
    if any(k in low for k in ("login", "log in", "not authenticated", "unauthorized", "401")):
        return "로그인 필요"
    if any(k in low for k in ("rate limit", "usage limit", "quota", "429")):
        return "사용 한도 초과"
    lines = [l for l in err.strip().splitlines() if l.strip()]
    return lines[-1][:200] if lines else "알 수 없는 오류"


def main():
    if len(sys.argv) < 2 or not sys.argv[1].strip():
        print('사용법: python tools/ask_gpt.py "질문"', file=sys.stderr)
        sys.exit(2)
    prompt = PREFIX + " ".join(sys.argv[1:])

    fd, out_path = tempfile.mkstemp(suffix=".txt")
    os.close(fd)
    # prompt goes via stdin ("-") so codex.cmd on Windows doesn't mangle quotes/special chars
    args = ["exec", "--skip-git-repo-check", "-s", "read-only", "--color", "never",
            "-o", out_path, "-"]
    try:
        for exe in ("codex", "codex.cmd"):
            try:
                proc = subprocess.run([exe, *args], input=prompt.encode("utf-8"),
                                      capture_output=True, timeout=TIMEOUT)
                break
            except FileNotFoundError:
                continue
        else:
            unavailable("codex CLI를 찾을 수 없음")

        with open(out_path, encoding="utf-8", errors="replace") as f:
            answer = f.read().strip()
        if proc.returncode != 0 or not answer:
            err = proc.stderr.decode("utf-8", "replace") + proc.stdout.decode("utf-8", "replace")
            unavailable(classify(err))
        print(answer)
    except subprocess.TimeoutExpired:
        unavailable(f"{TIMEOUT}초 타임아웃")
    finally:
        os.remove(out_path)


if __name__ == "__main__":
    main()

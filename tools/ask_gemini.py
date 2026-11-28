"""Ask Gemini via Antigravity CLI (agy). Usage: python tools/ask_gemini.py "질문"

Prints only the final answer, or one line `GEMINI_UNAVAILABLE: <reason>` (exit code 0).
"""
import subprocess
import sys

# Windows consoles/pipes default to cp949; force UTF-8 so Korean prints in Git Bash and cmd
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

from ask_gpt import PREFIX, TIMEOUT, classify

# shortcut: not checked with `agy models` (agy not installed here); replace with a name it lists
MODEL = "gemini-3-pro"


def unavailable(reason):
    print(f"GEMINI_UNAVAILABLE: {reason}")
    sys.exit(0)


def main():
    if len(sys.argv) < 2 or not sys.argv[1].strip():
        print('사용법: python tools/ask_gemini.py "질문"', file=sys.stderr)
        sys.exit(2)
    prompt = PREFIX + " ".join(sys.argv[1:])

    try:
        for exe in ("agy", "agy.cmd"):
            try:
                proc = subprocess.run([exe, "-p", prompt, "--model", MODEL],
                                      capture_output=True, timeout=TIMEOUT)
                break
            except FileNotFoundError:
                continue
        else:
            unavailable("agy CLI를 찾을 수 없음")
    except subprocess.TimeoutExpired:
        unavailable(f"{TIMEOUT}초 타임아웃")

    answer = proc.stdout.decode("utf-8", "replace").strip()
    if proc.returncode != 0 or not answer:
        unavailable(classify(proc.stderr.decode("utf-8", "replace") + answer))
    print(answer)


if __name__ == "__main__":
    main()

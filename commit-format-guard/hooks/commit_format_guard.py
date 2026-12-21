import json
import re
import shlex
import sys

ALLOWED_TYPES = ("feat", "fix", "refactor", "docs", "style", "test", "chore", "perf", "build", "ci")
PATTERN = re.compile(r"^(" + "|".join(ALLOWED_TYPES) + r"): \S.*")
# git과 commit 사이의 전역 옵션(-C 경로, -c 키=값, --no-pager 등)까지 허용
GIT_COMMIT = re.compile(
    r"""\bgit(?:\s+(?:-[cC]\s+(?:[^\s"']|"[^"]*"|'[^']*')+|--?[\w-]+(?:=\S+)?))*\s+commit\b"""
)


def extract_message(command: str):
    """커밋 제목(첫 줄)을 추출. 확인이 불가능하면 None 반환."""
    heredoc = re.search(r"<<-?\s*['\"]?(\w+)['\"]?\s*\n(.*?)\n\s*\1\b", command, re.S)
    # PowerShell here-string: @'...'@ 또는 @"..."@
    herestring = re.search(r"@(['\"])[ \t]*\r?\n(.*?)\r?\n\1@", command, re.S)
    body = heredoc or herestring
    if body:
        lines = [l for l in body.group(2).splitlines() if l.strip()]
        return lines[0].strip() if lines else None

    try:
        tokens = shlex.split(command)
    except ValueError:
        return None

    for i, tok in enumerate(tokens):
        value = None
        if tok in ("-m", "--message") or re.fullmatch(r"-[a-zA-Z]*m", tok):
            if i + 1 < len(tokens):
                value = tokens[i + 1]
        elif tok.startswith("--message="):
            value = tok.split("=", 1)[1]
        if value is not None:
            if "$(" in value or "`" in value:
                return None
            lines = [l for l in value.splitlines() if l.strip()]
            return lines[0].strip() if lines else None
    return None


def main():
    # Windows 기본 인코딩(cp949) 때문에 한글이 깨지지 않도록 UTF-8로 고정
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        data = json.load(sys.stdin.buffer)
    except Exception:
        sys.exit(0)

    if data.get("tool_name") not in ("Bash", "PowerShell"):
        sys.exit(0)

    command = (data.get("tool_input") or {}).get("command", "")
    if not GIT_COMMIT.search(command):
        sys.exit(0)

    title = extract_message(command)
    if title is None:
        sys.exit(0)

    if not PATTERN.match(title):
        print(
            f"commit blocked: 제목이 'type: 제목' 형식이 아닙니다 -> {title!r}\n"
            f"허용 type: {', '.join(ALLOWED_TYPES)}\n"
            f'예: git commit -m "feat: 로그인 기능 추가" -m "본문"',
            file=sys.stderr,
        )
        sys.exit(2)

    sys.exit(0)


if __name__ == "__main__":
    main()
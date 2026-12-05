"""Hook that protects a working tree shared by several sessions.

PreToolUse  Bash/PowerShell: block broad staging (git add -A/./-u, git commit -a).
PreToolUse  Edit/Write: block when the file changed since this session last saw it;
            shared files (scripts/, .claude/) also need a recent git status.
PostToolUse: remember file hashes and when git status last ran.

Exit code 2 blocks the tool call. Internal errors never block.
"""
import hashlib
import json
import os
import shlex
import sys
import tempfile
import time

REPO_ROOT = os.environ.get("CLAUDE_GUARD_ROOT") or os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
STATUS_MAX_AGE = 600
SHELL_TOOLS = ("Bash", "PowerShell")
EDIT_TOOLS = ("Edit", "Write")
SEPARATORS = ";&|\n()"
BROAD_PATHS = {".", "./", "*", ":/", ".\\"}


def state_dir(session):
    base = os.environ.get("CLAUDE_GUARD_STATE") or os.path.join(tempfile.gettempdir(), "claude-repo-guard")
    safe = "".join(c for c in session if c.isalnum() or c in "-_") or "unknown"
    path = os.path.join(base, safe)
    os.makedirs(path, exist_ok=True)
    return path


def tokenize(command):
    lexer = shlex.shlex(command, posix=True, punctuation_chars=SEPARATORS)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    lexer.escape = ""  # keep Windows backslashes
    try:
        return list(lexer)
    except ValueError:
        return command.replace("\n", " ; ").split()


def git_calls(command):
    """Yield (subcommand, arguments) for each git invocation in a shell command."""
    tokens = tokenize(command)
    for index, token in enumerate(tokens):
        if os.path.basename(token).lower() not in ("git", "git.exe"):
            continue
        rest = []
        for item in tokens[index + 1:]:
            if item and all(c in SEPARATORS for c in item):
                break
            rest.append(item)
        while rest and rest[0].startswith("-"):
            rest = rest[2:] if rest[0] in ("-C", "-c") else rest[1:]
        if rest:
            yield rest[0], rest[1:]


def has_short_flag(argument, letters):
    return argument.startswith("-") and not argument.startswith("--") and any(c in argument[1:] for c in letters)


def broad_staging(command):
    for name, arguments in git_calls(command):
        for argument in arguments:
            if argument == "--":
                continue
            if name in ("add", "stage") and (
                argument in BROAD_PATHS or argument in ("--all", "--update") or has_short_flag(argument, "Au")
            ):
                return f"git {name} {argument}"
            if name == "commit":
                if argument == "--all" or has_short_flag(argument.split("m")[0] if "m" in argument else argument, "a"):
                    return f"git commit {argument}"
    return None


def repo_relative(path):
    full = os.path.realpath(path)
    root = os.path.realpath(REPO_ROOT)
    if not os.path.normcase(full).startswith(os.path.normcase(root) + os.sep):
        return None
    return os.path.relpath(full, root).replace(os.sep, "/")


def file_hash(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def record_path(session, path):
    key = os.path.normcase(os.path.realpath(path)).encode("utf-8")
    return os.path.join(state_dir(session), hashlib.sha1(key).hexdigest())


def is_shared(relative):
    parts = relative.split("/")
    return "scripts" in parts[:-1] or parts[0] == ".claude"


def check(event):
    """Return a reason to block the call, or None."""
    tool = event.get("tool_name")
    tool_input = event.get("tool_input") or {}
    session = event.get("session_id") or ""
    if tool in SHELL_TOOLS:
        found = broad_staging(tool_input.get("command") or "")
        if found:
            return f"禁止寬範圍的 `{found}`:這個工作目錄有多個 session 共用,請逐一指定檔案。"
        return None
    path = tool_input.get("file_path") or ""
    if tool not in EDIT_TOOLS or not os.path.isfile(path):
        return None
    relative = repo_relative(path)
    if relative is None:
        return None
    record = record_path(session, path)
    if os.path.isfile(record):
        with open(record, encoding="ascii") as handle:
            if handle.read() != file_hash(path):
                return f"{relative} 在你上次讀取後被改過(可能是另一個 session)。先重讀再編輯。"
    if is_shared(relative):
        stamp = os.path.join(state_dir(session), "git_status")
        if not os.path.isfile(stamp) or time.time() - os.path.getmtime(stamp) > STATUS_MAX_AGE:
            return f"{relative} 是共用檔案。先執行 git status 並重讀該檔案,再編輯。"
    return None


def remember(event):
    tool = event.get("tool_name")
    tool_input = event.get("tool_input") or {}
    session = event.get("session_id") or ""
    if tool in SHELL_TOOLS:
        if any(name == "status" for name, _ in git_calls(tool_input.get("command") or "")):
            with open(os.path.join(state_dir(session), "git_status"), "w", encoding="ascii") as handle:
                handle.write(str(time.time()))
        return
    path = tool_input.get("file_path") or ""
    if tool in ("Read",) + EDIT_TOOLS and os.path.isfile(path) and repo_relative(path):
        with open(record_path(session, path), "w", encoding="ascii") as handle:
            handle.write(file_hash(path))


def main():
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        event = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        if event.get("hook_event_name") == "PostToolUse":
            remember(event)
            return 0
        reason = check(event)
    except Exception as error:  # a broken guard must not stop other work
        print(f"shared_repo_guard error: {error}", file=sys.stderr)
        return 1
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

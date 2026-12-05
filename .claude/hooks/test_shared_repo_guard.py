"""Offline tests: feed synthetic hook events to shared_repo_guard.py."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shared_repo_guard.py")


class GuardTest(unittest.TestCase):
    def setUp(self):
        # New directories under TEMP for every run; nothing is deleted afterwards.
        self.state = tempfile.mkdtemp(prefix="guard-test-state-")
        self.work = tempfile.mkdtemp(prefix="guard-test-repo-")
        os.mkdir(os.path.join(self.work, "scripts"))

    def run_hook(self, event, tool, **tool_input):
        payload = {"hook_event_name": event, "tool_name": tool, "session_id": "t", "tool_input": tool_input}
        env = dict(os.environ, CLAUDE_GUARD_STATE=self.state, CLAUDE_GUARD_ROOT=self.work)
        done = subprocess.run([sys.executable, "-I", "-B", HOOK], input=json.dumps(payload).encode("utf-8"),
                              capture_output=True, env=env)
        return done.returncode

    def write(self, name, text):
        path = os.path.join(self.work, name)
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(text)
        return path

    def test_broad_staging_blocked(self):
        for command in ("git add -A", "git add .", "git add -u", "git add --all", "cd x && git add -A",
                        "git status\ngit add .", "git -C repo add -A", "git commit -a -m x",
                        'git commit -am "msg"', "git commit --all"):
            with self.subTest(command=command):
                self.assertEqual(self.run_hook("PreToolUse", "Bash", command=command), 2)

    def test_explicit_staging_allowed(self):
        for command in ("git add fin-agent/SKILL.md", "git add a.py b.py\nls .", 'git commit -m "no git add -A here"',
                        "git commit -m update", "git commit --amend --no-edit", "git status", "grep -a x ."):
            with self.subTest(command=command):
                self.assertEqual(self.run_hook("PreToolUse", "Bash", command=command), 0)

    def test_changed_file_needs_reread(self):
        path = self.write("note.md", "one")
        self.run_hook("PostToolUse", "Read", file_path=path)
        self.assertEqual(self.run_hook("PreToolUse", "Edit", file_path=path), 0)
        self.write("note.md", "changed elsewhere")
        self.assertEqual(self.run_hook("PreToolUse", "Edit", file_path=path), 2)
        self.run_hook("PostToolUse", "Read", file_path=path)
        self.assertEqual(self.run_hook("PreToolUse", "Edit", file_path=path), 0)

    def test_shared_file_needs_git_status(self):
        path = self.write(os.path.join("scripts", "tool.py"), "x = 1")
        self.run_hook("PostToolUse", "Read", file_path=path)
        self.assertEqual(self.run_hook("PreToolUse", "Edit", file_path=path), 2)
        self.run_hook("PostToolUse", "Bash", command="git status --porcelain")
        self.assertEqual(self.run_hook("PreToolUse", "Edit", file_path=path), 0)

    def test_new_file_allowed(self):
        path = os.path.join(self.work, "scripts", "new.py")
        self.assertEqual(self.run_hook("PreToolUse", "Write", file_path=path), 0)


if __name__ == "__main__":
    unittest.main()

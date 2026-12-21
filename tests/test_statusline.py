"""Run with: python3 -m unittest discover tests"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FULL = {
    "model": {"display_name": "Opus 5.5"},
    "effort": {"level": "high"},
    "context_window": {"used_percentage": 42},
    "rate_limits": {"five_hour": {"used_percentage": 23, "resets_at": time.time() + 7530},
                    "seven_day": {"used_percentage": 61}},
    "cost": {"total_cost_usd": 1.234},
}


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve() / "my home"  # a space, on purpose
        self.home.mkdir()
        self.env = {"PATH": os.environ["PATH"], "HOME": str(self.home), "LANG": "C"}

    def sh(self, *command, cwd=None, code=0, **env):
        done = subprocess.run(command, cwd=cwd or self.home, env={**self.env, **env}, capture_output=True, encoding="utf-8")
        self.assertEqual(done.returncode, code, done.stderr)
        return done.stdout


class StatusLine(Base):
    def line(self, data, *args, columns=160):
        done = subprocess.run([sys.executable, ROOT / "statusline.py", *args], input=json.dumps({"cwd": str(self.home), **data}),
                              env={**self.env, "COLUMNS": str(columns)}, capture_output=True, encoding="utf-8")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        return re.sub(r"\033\[[0-9;]*m", "", done.stdout)

    def test_full(self):
        out = self.line(FULL)
        for part in ("● ~\n", "Opus 5.5 high", "ctx ━", "42%", "5h 23% (2h05m)", "7d 61%", "$1.23"):
            self.assertIn(part, out)
        self.assertRegex(out, r"mem \d+/\d+G")

    def test_missing_and_null_fields(self):
        self.assertIn("Claude", self.line({}))
        self.line({"context_window": {"used_percentage": None}, "rate_limits": None, "cost": None})

    def test_hide(self):
        out = self.line(FULL, "--hide", "limits,mem,cost,glint")
        self.assertTrue(out.endswith("42%\n"), out)

    def test_narrow_lines_fit(self):
        for row in self.line(FULL, columns=44).splitlines():
            self.assertLessEqual(len(row), 40)

    def test_git(self):
        repo = self.home / "app"
        self.sh("git", "init", "-qb", "trunk", str(repo))
        (repo / "a").write_text("a")
        (repo / "b").write_text("b")
        self.sh("git", "add", "a", cwd=repo)
        self.assertIn("● ~/app on trunk ±1 ?1\n", self.line({"cwd": str(repo)}))


class Installer(Base):
    def setUp(self):
        super().setUp()
        self.config = self.home / ".claude"
        self.config.mkdir()
        self.settings = self.config / "settings.json"

    def install(self, *args, **kw):
        return self.sh("sh", str(ROOT / "install.sh"), *args, **kw)

    def read(self):
        return json.loads(self.settings.read_text(encoding="utf-8"))

    def test_install_twice_then_uninstall(self):
        old = {"model": "opus", "statusLine": {"type": "command", "command": "mine.sh"}, "theme": "light", "note": "שלום"}
        self.settings.write_text(json.dumps(old), encoding="utf-8")
        self.install()
        self.install()
        now = self.read()
        self.assertEqual((now["model"], now["note"], now["theme"]), ("opus", "שלום", "custom:glintline"))
        out = subprocess.run(now["statusLine"]["command"], shell=True, input="{}", env=self.env, capture_output=True, encoding="utf-8")
        self.assertIn("●", out.stdout, out.stderr)
        self.install("--uninstall")
        self.assertEqual(self.read(), old)
        self.assertFalse((self.config / "glintline-statusline").exists())

    def test_update_keeps_options(self):
        self.install()
        data = self.read()
        data["statusLine"]["command"] += " --hide mem"
        self.settings.write_text(json.dumps(data))
        self.install()
        self.assertEqual(self.read(), data)

    def test_no_settings_and_no_theme(self):
        self.install("--no-theme")
        self.assertEqual(list(self.read()), ["statusLine"])
        self.assertTrue((self.config / "themes/glintline.json").exists())
        self.install("--uninstall")
        self.assertEqual(self.read(), {})

    def test_broken_settings_are_left_alone(self):
        self.settings.write_text("{ nope")
        self.install(code=1)
        self.assertEqual(self.settings.read_text(), "{ nope")

    def test_files_with_settings_are_private(self):
        self.settings.write_text('{"env": {"KEY": "x"}, "statusLine": {"type": "command", "command": "mine.sh"}}')
        self.settings.chmod(0o600)
        self.install()
        files = [*self.config.glob("settings.json*"), self.config / "glintline-statusline/previous.json"]
        self.assertEqual(len(files), 3)
        for file in files:
            self.assertEqual(file.stat().st_mode & 0o077, 0, file)

    def test_symlinked_settings_stay_a_symlink(self):
        real = self.home / "dotfiles.json"
        real.write_text("{}")
        self.settings.symlink_to(real)
        self.install()
        self.assertTrue(self.settings.is_symlink())
        self.assertIn("statusLine", json.loads(real.read_text()))

    def test_piped_like_curl(self):
        script = (ROOT / "install.sh").read_text(encoding="utf-8")
        done = subprocess.run(["sh"], input=script, cwd=self.home, capture_output=True, encoding="utf-8",
                              env={**self.env, "GLINTLINE_RAW": ROOT.as_uri()})
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("statusLine", self.read())


if __name__ == "__main__":
    unittest.main()

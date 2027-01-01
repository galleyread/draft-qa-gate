"""Tests for install.sh. They need no network and never touch your real HOME.

Run from the repository root:
    python3 -B -m unittest discover -s tests
"""

import os
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INSTALLER = ROOT / "install.sh"
SKILL = ROOT / "skills" / "draft-qa-gate"


def snapshot(folder):
    """Return {relative path: bytes} for every file in a folder."""
    return {
        str(path.relative_to(folder)): path.read_bytes()
        for path in folder.rglob("*")
        if path.is_file()
    }


class InstallerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="dqg-test-")
        self.addCleanup(temp.cleanup)
        # A space in every path, to catch missing quotes. resolve() because
        # macOS temp folders sit behind a symlink.
        self.base = Path(temp.name).resolve() / "with space"
        self.home = self.base / "home"
        self.project = self.base / "my project"
        self.tmp = self.base / "tmp"
        self.bin = self.base / "bin"
        for folder in (self.home, self.project, self.tmp, self.bin):
            folder.mkdir(parents=True)
        self.personal = self.home / ".claude/skills/draft-qa-gate"

    def run_installer(self, *args, source=None, piped=False, shell="sh", script=None):
        env = {
            "HOME": str(self.home),
            "TMPDIR": str(self.tmp),
            "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}",
        }
        if source is not None:
            env["DRAFT_QA_GATE_SOURCE"] = str(source)
        if piped:
            command = [shell, "-s", "--", *args]
            stdin = script if script is not None else INSTALLER.read_text()
        else:
            command, stdin = [shell, str(INSTALLER), *args], None
        return subprocess.run(
            command, input=stdin, env=env, cwd=self.project,
            capture_output=True, text=True, timeout=60,
        )

    def assert_installed(self, result, target):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(snapshot(target), snapshot(SKILL))
        self.assertEqual([p.name for p in target.parent.iterdir()], [target.name])
        self.assertEqual(list(self.tmp.iterdir()), [], "temp files left behind")

    def assert_refused(self, result, message, code=1):
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertIn(message, result.stderr)
        self.assertEqual(list(self.tmp.iterdir()), [], "temp files left behind")

    def old_install(self):
        self.personal.mkdir(parents=True)
        (self.personal / "SKILL.md").write_text("---\nname: draft-qa-gate\n---\nold\n")
        (self.personal / "stale.md").write_text("gone in the new version\n")
        return snapshot(self.personal)

    def copy_source(self):
        source = self.base / "source"
        shutil.copytree(SKILL, source / "skills/draft-qa-gate")
        return source

    def archive(self):
        path = self.base / "source.tar.gz"
        with tarfile.open(path, "w:gz") as tar:
            tar.add(SKILL, "draft-qa-gate-main/skills/draft-qa-gate")
        return path

    def stub(self, name, body):
        path = self.bin / name
        path.write_text("#!/bin/sh\n" + body)
        path.chmod(0o755)

    # Where it installs

    def test_personal_install_from_checkout(self):
        self.assert_installed(self.run_installer(), self.personal)

    def test_project_install(self):
        result = self.run_installer("--project")
        self.assert_installed(result, self.project / ".claude/skills/draft-qa-gate")
        self.assertFalse((self.home / ".claude").exists())

    def test_custom_folder(self):
        result = self.run_installer("--dir", ".agents/skills")
        self.assert_installed(result, self.project / ".agents/skills/draft-qa-gate")

    def test_piped_into_each_shell(self):
        for shell in ("sh", "bash"):
            with self.subTest(shell=shell):
                target = self.project / shell
                result = self.run_installer(
                    "--dir", str(target), source=ROOT, piped=True, shell=shell
                )
                self.assert_installed(result, target / "draft-qa-gate")

    def test_local_archive(self):
        self.assert_installed(self.run_installer(source=self.archive()), self.personal)

    # Downloading, with a stand-in for curl

    def test_download(self):
        log = self.base / "curl.log"
        self.stub(
            "curl",
            f'printf "%s\\n" "$@" > "{log}"\n'
            'while [ "$1" != -o ]; do shift; done\n'
            f'cp "{self.archive()}" "$2"\n',
        )
        self.assert_installed(self.run_installer(piped=True), self.personal)
        arguments = log.read_text().splitlines()
        self.assertIn("=https", arguments)
        self.assertTrue(
            arguments[-1].startswith("https://github.com/galleyread/draft-qa-gate/")
        )

    def test_failed_download_keeps_previous_install(self):
        before = self.old_install()
        self.stub("curl", "exit 22\n")
        self.assert_refused(self.run_installer(piped=True), "download failed")
        self.assertEqual(snapshot(self.personal), before)

    def test_corrupt_download_keeps_previous_install(self):
        before = self.old_install()
        self.stub(
            "curl", 'while [ "$1" != -o ]; do shift; done\necho "not an archive" > "$2"\n'
        )
        self.assert_refused(self.run_installer(piped=True), "could not unpack")
        self.assertEqual(snapshot(self.personal), before)

    # Updating

    def test_update_replaces_old_files(self):
        self.old_install()
        result = self.run_installer()
        self.assert_installed(result, self.personal)
        self.assertIn("Updated", result.stdout)

    def test_failed_swap_restores_previous_install(self):
        before = self.old_install()
        # Fail only the move that puts the new version in place.
        self.stub(
            "mv", 'case $1 in */new) exit 1 ;; esac\nPATH=${PATH#*:}\nexec mv "$@"\n'
        )
        self.assert_refused(self.run_installer(), "could not install")
        self.assertEqual(snapshot(self.personal), before)
        self.assertEqual(len(list(self.personal.parent.iterdir())), 1)

    # Bad sources

    def test_incomplete_source(self):
        before = self.old_install()
        source = self.copy_source()
        (source / "skills/draft-qa-gate/references/review-briefs.md").write_text("")
        self.assert_refused(self.run_installer(source=source), "missing references/")
        self.assertEqual(snapshot(self.personal), before)

    def test_wrong_skill_in_source(self):
        source = self.copy_source()
        (source / "skills/draft-qa-gate/SKILL.md").write_text("---\nname: other\n---\n")
        self.assert_refused(self.run_installer(source=source), "no valid")
        self.assertFalse((self.home / ".claude").exists())

    def test_symlink_in_source(self):
        source = self.copy_source()
        (source / "skills/draft-qa-gate/extra.md").symlink_to("/etc/hosts")
        self.assert_refused(self.run_installer(source=source), "contains links")

    def test_missing_source(self):
        result = self.run_installer(source=self.base / "nowhere")
        self.assert_refused(result, "does not exist")

    # Destinations that belong to something else

    def test_refuses_unrelated_folder(self):
        self.personal.mkdir(parents=True)
        (self.personal / "notes.txt").write_text("mine")
        self.assert_refused(self.run_installer(), "is not a draft-qa-gate install")
        self.assertEqual(snapshot(self.personal), {"notes.txt": b"mine"})

    def test_refuses_file(self):
        self.personal.parent.mkdir(parents=True)
        self.personal.write_text("mine")
        self.assert_refused(self.run_installer(), "is not a folder")
        self.assertEqual(self.personal.read_text(), "mine")

    def test_refuses_symlinks(self):
        for link in (".claude", ".claude/skills", ".claude/skills/draft-qa-gate"):
            with self.subTest(link=link):
                home = self.base / link.replace("/", "-")
                elsewhere = home / "elsewhere"
                elsewhere.mkdir(parents=True)
                (elsewhere / "SKILL.md").write_text("name: draft-qa-gate\n")
                before = snapshot(elsewhere)
                path = home / link
                path.parent.mkdir(parents=True, exist_ok=True)
                path.symlink_to(elsewhere)
                self.home = home
                self.assert_refused(self.run_installer(), "is a symlink")
                self.assertTrue(path.is_symlink())
                self.assertEqual(snapshot(elsewhere), before)

    # Options and partial scripts

    def test_help(self):
        result = self.run_installer("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--project", result.stdout)
        self.assertFalse((self.home / ".claude").exists())

    def test_bad_options(self):
        self.assert_refused(self.run_installer("--global"), "unknown option", code=2)
        self.assert_refused(self.run_installer("--dir"), "needs a folder")
        self.assert_refused(self.run_installer("--project", "--dir", "x"), "not both")
        self.assertFalse((self.home / ".claude").exists())

    def test_partial_script_does_nothing(self):
        script = INSTALLER.read_text()
        newlines = [i for i, char in enumerate(script) if char == "\n"]
        last_line = range(len(script) - 40, len(script) - 1)
        for end in [*newlines[:-1:4], *last_line]:
            self.run_installer(source=ROOT, piped=True, script=script[:end])
            self.assertEqual(
                list(self.home.iterdir()), [], f"ran after {end} characters"
            )


if __name__ == "__main__":
    unittest.main()

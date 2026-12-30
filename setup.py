"""Prepare a local environment and optionally register the skill for a project or user."""

import argparse
import filecmp
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "skills" / "stylophone-composer"
ENV = ROOT / ".venv-stylophone"
PYTHON = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def register(agent, user):
    if agent == "codex":
        base = (
            Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
            if user
            else ROOT / ".agents"
        )
    else:
        base = Path.home() / ".claude" if user else ROOT / ".claude"
    dest = base / "skills" / SOURCE.name
    if dest.exists():

        def files(path):
            return {
                p.relative_to(path)
                for p in path.rglob("*")
                if p.is_file() and "__pycache__" not in p.parts
            }

        expected = files(SOURCE)
        if files(dest) != expected or not all(
            filecmp.cmp(SOURCE / p, dest / p, shallow=False) for p in expected
        ):
            raise SystemExit(
                f"An existing skill at {dest} differs from this copy. Your files are unchanged. "
                "Review the changes and move the existing copy before reinstalling."
            )
        print("Skill already registered at", dest)
        return
    shutil.copytree(SOURCE, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    print("Skill registered at", dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=["codex", "claude", "both"])
    parser.add_argument(
        "--user",
        action="store_true",
        help="Install the skill for all projects under the current user account",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run the skill checks and render the register demo",
    )
    args = parser.parse_args()
    if args.user and not args.agent:
        parser.error("--user requires --agent")
    if sys.version_info < (3, 10):  # noqa: UP036 - explain the minimum before installing
        parser.error("Use Python 3.10 or newer.")
    if not PYTHON.exists():
        venv.EnvBuilder(with_pip=True).create(ENV)
    deps = ["-r", str(SOURCE / "scripts" / "requirements.txt")]
    subprocess.run([str(PYTHON), "-m", "pip", "install", *deps], check=True)
    if args.test:
        base = ROOT / "output" / "test"
        subprocess.run(
            [str(PYTHON), "-B", str(SOURCE / "scripts" / "verify.py"), str(base)],
            check=True,
        )
        subprocess.run(
            [
                str(PYTHON),
                "-B",
                str(SOURCE / "scripts" / "stylo.py"),
                "--demo",
                "--out",
                str(base / "registers"),
                "--mp3",
            ],
            check=True,
        )
    if args.agent:
        for agent in ["codex", "claude"] if args.agent == "both" else [args.agent]:
            register(agent, args.user)
    print(
        "Ready. To hear the voices, run python compose.py --demo --out output/voices --mp3"
    )


if __name__ == "__main__":
    main()

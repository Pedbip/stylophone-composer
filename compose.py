"""Launch the skill with the project interpreter without activating the environment."""

import os
import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    python = (
        root
        / ".venv-stylophone"
        / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    )
    if not python.exists():
        sys.exit("Run python setup.py from the repository root before first use.")
    cli = root / "skills" / "stylophone-composer" / "scripts" / "stylo.py"
    sys.exit(subprocess.call([str(python), "-B", str(cli), *sys.argv[1:]]))

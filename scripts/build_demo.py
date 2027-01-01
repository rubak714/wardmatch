"""Put the live page together in a folder.

    python scripts/build_demo.py ../my-website/demo/wardmatch

The page gets a copy of the real rules and price lists, so it says the same as the app.
"""

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent


def build(out):
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(ROOT / "website", out, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(ROOT / "data" / "raw", out / "data" / "raw")
    # No __init__.py: GitHub Pages leaves out files that start with "_", and Python works without it.
    (out / "wardmatch").mkdir()
    for name in ("attributes", "clean", "match"):
        shutil.copy(ROOT / "wardmatch" / f"{name}.py", out / "wardmatch")


if __name__ == "__main__":
    build(Path(sys.argv[1]))

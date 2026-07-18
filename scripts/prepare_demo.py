from __future__ import annotations

import shutil
import sys
from pathlib import Path


def main() -> int:
    source = Path(sys.argv[1]).resolve()
    destination = Path(sys.argv[2]).resolve()
    if not source.is_dir():
        raise SystemExit(f"Source fixture does not exist: {source}")
    if destination.exists():
        shutil.rmtree(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

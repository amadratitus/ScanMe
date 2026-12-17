"""Backward-compatible source checkout launcher."""
from pathlib import Path

if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
    from scanme.cli import main
    raise SystemExit(main())
else:
    __path__ = [str(Path(__file__).resolve().parent / "src" / "scanme")]
    from scanme._version import __version__
    from scanme.generator import generate
    from scanme.cli import main

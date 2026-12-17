"""Offline QR generation."""
from ._version import __version__
from .generator import generate

def main(argv=None):
    from .cli import main as run
    return run(argv)

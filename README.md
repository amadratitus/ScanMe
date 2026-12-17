# ScanMe

Offline QR generator. Python 3.9+.

## Install

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows: `.venv\Scripts\Activate.ps1`.

## Interactive mode

```bash
python main.py
```

Choose a payload and style. Press Enter for recommended settings or choose advanced options. Type `back` or `cancel` to return, or `exit` or `quit` to close. Ctrl+C cancels an operation (exits at the menu); Ctrl+D exits on Unix. Password prompts accept literal passwords; use Ctrl+C to cancel. Bare website domains are expanded to HTTPS.

## Direct commands

```bash
python main.py --url https://example.com
python main.py --url https://example.com --preset modern
python main.py --url https://example.com --preset dots --logo logo.png
python main.py --url https://example.com --format pdf --title Welcome
python main.py --batch examples/batch.csv --output output/batch
python main.py --decode output/scanme.png
python main.py --help
```

Presets: `classic` (default), `modern` (rounded), `dots` (circular). Explicit `--style` and `--finder` override presets. Logos require H correction. Default output: `output/scanme.png` and `.svg`; use `--overwrite` to replace. Verification checks PNG only. Batch accepts CSV/JSON with `name,type,data` (url or text). PDF titles support Western European characters.

Legacy: `python scanme.py`. Install CLI: `python -m pip install -e .`, then `scanme`.

QR contents are not encrypted. Keep credentials and private codes out of Git; test before printing.

## Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT. See [LICENSE](LICENSE).

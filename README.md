# ScanMe

Generate. Scan. Connect.

A lightweight offline static QR code generator for URLs and text. No accounts, tracking or external APIs. Python 3.9+.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

## Usage

```bash
python scanme.py --url https://example.com
python scanme.py --text "Hello world" --name hello
python scanme.py --url https://example.com --foreground '#17262B' --background '#FFFFFF' --size 1200 --format png svg --error-correction H --output output --overwrite
python scanme.py --help
```

Default: teal (#0E6A73), white background, high error correction, four-module quiet zone, PNG and SVG. PNG size is rounded down to a whole module multiple; 300 DPI metadata is included. SVG scales without loss. Existing files are protected unless `--overwrite` is supplied. The contrast check is a heuristic, not a guarantee of scanning reliability. Test printed codes with your phone. Static codes do not expire, but destinations may change.

![Example QR code](examples/classic.png)

## Tests

```bash
python -m unittest discover -s tests -v
```

## Privacy

Generation is offline. QR contents are readable by anyone who scans them. Command arguments may appear in shell history. Never commit private URLs or credentials. Generated files in `output/` are ignored by Git.

## Roadmap

- 1.1: rounded/circular modules and optional logos
- 1.2: specialised payload helpers (Wi-Fi, vCard, email, SMS, location)
- 1.3: printable cards and PDF
- 1.4: batch generation and integrated decoding verification

## License

MIT. See LICENSE. Third-party dependencies retain their own licenses.

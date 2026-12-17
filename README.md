# ScanMe

Offline QR code generator. Python 3.9+.

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows PowerShell: `.venv\Scripts\Activate.ps1`.

## Usage

```bash
python scanme.py --url https://example.com
python scanme.py --text 'Hello' --name text
python scanme.py --wifi Guest --security nopass --name wifi
python scanme.py --email hello@example.com --subject Hello --name email
python scanme.py --tel +12025550100 --name phone
python scanme.py --sms +12025550100 --body Hello --name sms
python scanme.py --location 45 9 --name location
python scanme.py --vcard 'Example Person' --contact-email hello@example.com --name contact
```

## Styling

```bash
python scanme.py --url https://example.com --style rounded --finder rounded --foreground '#0E6A73' --name rounded
python scanme.py --url https://example.com --logo logo.png --name branded
```

Logos require H error correction. Styles: square, rounded, circular.

## PDF cards

```bash
python scanme.py --url https://example.com --format png svg pdf --paper A6 --title Welcome --caption 'Scan me' --frame rounded --name card
```

Paper: A4, A5, A6 or `--page-size WIDTH_MM HEIGHT_MM`. PDF options: `--orientation`, `--margin` (mm), `--align`, `--frame`. Titles and captions support Western European characters. PNG/SVG remain QR-only.

## Options and tests

```bash
python scanme.py --help
python scanme.py --version
python -m unittest discover -s tests -v
```

Default output: `output/`, PNG/SVG, 1200 px target, H correction. Use `--overwrite` to replace files. QR payloads are not encrypted; avoid publishing private codes or credentials. Test codes before printing.

## Roadmap

- 1.4: batch generation and integrated decoding verification.

## License

MIT. See [LICENSE](LICENSE).

# ScanMe

Offline QR code generator. Python 3.9+.

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows PowerShell: `.venv\Scripts\Activate.ps1`.

Legacy: `python scanme.py`. Optional installed CLI: `python -m pip install -e .`, then `scanme` or `python -m scanme` (from outside the checkout).

## Usage

```bash
python main.py --url https://example.com
python main.py --text 'Hello' --name text
python main.py --wifi Guest --security nopass --name wifi
python main.py --email hello@example.com --subject Hello --name email
python main.py --tel +12025550100 --name phone
python main.py --sms +12025550100 --body Hello --name sms
python main.py --location 45 9 --name location
python main.py --vcard 'Example Person' --contact-email hello@example.com --name contact
```

## Styling

```bash
python main.py --url https://example.com --style rounded --finder rounded --foreground '#0E6A73' --name rounded
python main.py --url https://example.com --logo logo.png --name branded
```

Logos require H error correction. Styles: square, rounded, circular.

## PDF cards

```bash
python main.py --url https://example.com --format png svg pdf --paper A6 --title Welcome --caption 'Scan me' --frame rounded --name card
```

Paper: A4, A5, A6 or `--page-size WIDTH_MM HEIGHT_MM`. PDF options: `--orientation`, `--margin` (mm), `--align`, `--frame`. Titles and captions support Western European characters. PNG/SVG remain QR-only.

## Options and tests

```bash
python main.py --help
python main.py --version
python -m unittest discover -s tests -v
```

Default output: `output/`, PNG/SVG, 1200 px target, H correction. Use `--overwrite` to replace files. QR payloads are not encrypted; avoid publishing private codes or credentials. Test codes before printing.

## Batch and verification

```bash
python main.py --batch examples/batch.csv --output output/batch
python main.py --batch examples/batch.json --output output/json
python -m pip install -r requirements-verify.txt
python main.py --url https://example.com --verify
python main.py --decode output/scanme.png --expected https://example.com
```

Batch rows: `name,type,data`; type is `url` or `text` (including pre-encoded specialised payloads). Styling and PDF options apply to all rows. Failed rows do not stop the batch; exit status is 1 if any fail. See `batch-report.json` in the output directory. Reports omit payloads. Existing reports require `--overwrite`.

Verification checks PNG only; `--decode` reads raster images and prints the payload unless `--expected` is supplied. Failed verification leaves generated files for inspection. Keep batch inputs private.

## License

MIT. See [LICENSE](LICENSE).

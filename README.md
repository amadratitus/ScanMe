# ScanMe

Generate. Scan. Connect.

A lightweight offline static QR code generator for URLs, text, Wi-Fi, contacts, email, telephone, SMS and geographic locations. No accounts, tracking or external APIs. Python 3.9+.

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

## Visual customisation (1.1)

```bash
python scanme.py --url https://example.com --style rounded --finder rounded --name rounded
python scanme.py --url https://example.com --style circular --name circular
python scanme.py --url https://example.com --logo logo.png --name branded
```

Styles: `square` (default), `rounded`, `circular`. Finder styles: `square` (default), `rounded`. Logos are local raster images, embedded in SVG as PNG data. High error correction is required for logos. The centre tile is limited to approximately 15% of symbol width (minimum three modules); logos overlapping reserved patterns are rejected. Styled codes require at least six pixels per module. Test every customised code on your target scanner before publishing. Logo files may contain private imagery; do not commit them accidentally.

![Rounded](examples/rounded.png) ![Circular](examples/circular.png)

## Specialised payloads (1.2)

```bash
python scanme.py --wifi Guest --security nopass --name wifi
python scanme.py --wifi Example --password example-password --security WPA --hidden --name private-wifi
python scanme.py --email hello@example.com --subject 'Hello' --body 'Nice to meet you' --name email
python scanme.py --tel +12025550100 --name telephone
python scanme.py --sms +12025550100 --body 'Hello' --name sms
python scanme.py --location 45.0 9.0 --name location
python scanme.py --vcard 'Example Person' --given Example --family Person --contact-email hello@example.com --contact-phone +12025550100 --organization Example --website https://example.com --name contact
```

Choose exactly one payload type. Wi-Fi supports WPA, WEP and open networks (`nopass`); enterprise authentication is not supported. vCard uses version 3.0. SMS uses the `sms:` URI with an optional body. Scanner and operating-system support varies. All existing styling and output options apply. Longer payloads may require a larger QR symbol or omission of a centre logo.

Wi-Fi passwords are encoded in plaintext, not encrypted. Command-line passwords can be exposed in shell history and process listings. For sensitive data, avoid shared machines and never publish generated private codes. Examples use fictional credentials only.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Privacy

Generation is offline. QR contents are readable by anyone who scans them. Command arguments may appear in shell history. Never commit private URLs or credentials. Generated files in `output/` are ignored by Git.

## Roadmap

- 1.1: released — rounded/circular modules, rounded finders and optional logos
- 1.2: released — specialised payload helpers (Wi-Fi, vCard, email, telephone, SMS, location)
- 1.3: printable cards and PDF
- 1.4: batch generation and integrated decoding verification

## License

MIT. See LICENSE. Third-party dependencies retain their own licenses.

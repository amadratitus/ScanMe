"""ScanMe: offline static QR code generator."""
import argparse
import sys
from .interactive import PRESETS, wizard
from pathlib import Path
from urllib.parse import urlsplit
import qrcode
from . import __version__, payloads
from .generator import generate, color, LEVELS

class InteractiveParser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)

def main(argv=None, *, interactive=False):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv == ["--interactive"]:
        return wizard(lambda args: main(args, interactive=True))
    p = (InteractiveParser if interactive else argparse.ArgumentParser)(description=__doc__)
    p.add_argument('--version', action='version', version=__version__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--url'); group.add_argument('--text')
    group.add_argument('--batch', type=Path)
    group.add_argument('--decode', type=Path)
    p.add_argument('--verify', action='store_true', help='Verify generated PNG against its payload')
    p.add_argument('--expected', help='Expected payload for --decode')
    group.add_argument('--wifi', metavar='SSID')
    group.add_argument('--email', metavar='ADDRESS')
    group.add_argument('--tel', metavar='NUMBER')
    group.add_argument('--sms', metavar='NUMBER')
    group.add_argument('--location', nargs=2, type=float, metavar=('LAT', 'LON'))
    group.add_argument('--vcard', metavar='FULL_NAME')
    p.add_argument('--password', default=None)
    p.add_argument('--security', choices=('WPA','WEP','nopass'), default=None)
    p.add_argument('--hidden', action='store_true')
    p.add_argument('--subject', default=None)
    p.add_argument('--body', default=None)
    p.add_argument('--given', default=None)
    p.add_argument('--family', default=None)
    p.add_argument('--contact-phone', default=None)
    p.add_argument('--contact-email', default=None)
    p.add_argument('--organization', default=None)
    p.add_argument('--website', default=None)
    p.add_argument('--foreground', type=color, default='#0E6A73')
    p.add_argument('--background', type=color, default='#FFFFFF')
    p.add_argument('--size', type=int, default=1200)
    p.add_argument('--border', type=int, default=4)
    p.add_argument('--error-correction', choices=LEVELS, default='H')
    p.add_argument('--format', nargs='+', choices=('png','svg','pdf'), default=['png','svg'])
    p.add_argument('--output', type=Path, default=Path('output'))
    p.add_argument('--name', default='scanme'); p.add_argument('--overwrite', action='store_true')
    p.add_argument('--interactive', action='store_true', help='Launch guided menu (used alone)')
    p.add_argument('--preset', choices=PRESETS, help='Apply a module and finder style together')
    p.add_argument('--style', choices=('square','rounded','circular'))
    p.add_argument('--finder', choices=('square','rounded'))
    p.add_argument('--logo', type=Path, help='Local raster logo; requires H correction')
    p.add_argument('--paper', choices=('A4','A5','A6'), default='A6')
    p.add_argument('--page-size', nargs=2, type=float, metavar=('WIDTH_MM','HEIGHT_MM'))
    p.add_argument('--orientation', choices=('portrait','landscape'), default='portrait')
    p.add_argument('--margin', type=float, default=10, help='PDF margin in mm')
    p.add_argument('--title', default='')
    p.add_argument('--caption', default='')
    p.add_argument('--frame', choices=('none','square','rounded'), default='none')
    p.add_argument('--align', choices=('left','center','right'), default='center')
    a = p.parse_args(argv)
    if a.interactive:
        p.error("Use --interactive without other arguments.")
    style, finder = PRESETS[a.preset or "classic"]
    a.style = a.style or style
    a.finder = a.finder or finder
    try:
        if a.decode is not None:
            if a.verify:
                raise ValueError("--verify is for generation; use --expected with --decode.")
            from .verification import decode, verify
            if a.expected is not None:
                verify(a.decode, a.expected)
                print('Verified.')
            else:
                print(decode(a.decode))
            return 0
        if a.expected is not None:
            raise ValueError('--expected requires --decode.')
        if a.verify and 'png' not in a.format:
            raise ValueError('--verify requires PNG output.')
        if a.verify:
            from .verification import require_decoder
            require_decoder()
        def validate_url(value):
            u = urlsplit(value)
            if u.scheme not in ('http','https') or not u.hostname or any(c.isspace() for c in value):
                raise ValueError('Provide a valid HTTP or HTTPS URL.')
        if a.url is not None:
            validate_url(a.url)
        for used, allowed, label in [
            (a.password is not None or a.security is not None or a.hidden, a.wifi is not None, 'Wi-Fi options'),
            (a.subject is not None, a.email is not None, '--subject'),
            (a.body is not None, a.email is not None or a.sms is not None, '--body'),
            (any(v is not None for v in (a.given,a.family,a.contact_phone,a.contact_email,a.organization,a.website)), a.vcard is not None, 'Contact options'),
        ]:
            if used and not allowed: raise ValueError(label + ' require the matching payload type.')
        if a.wifi is not None:
            data = payloads.wifi(a.wifi, a.password or '', a.security or 'WPA', a.hidden)
        elif a.email is not None:
            data = payloads.email(a.email, a.subject or '', a.body or '')
        elif a.tel is not None:
            data = payloads.telephone(a.tel)
        elif a.sms is not None:
            data = payloads.sms(a.sms, a.body or '')
        elif a.location is not None:
            data = payloads.location(*a.location)
        elif a.vcard is not None:
            data = payloads.vcard(a.vcard, a.given or '', a.family or '', a.contact_phone or '', a.contact_email or '', a.organization or '', a.website or '')
        else:
            data = a.url if a.url is not None else a.text
        def render(data, name):
            paths = generate(data, a.output, name, a.foreground, a.background, a.size, a.border, a.error_correction, a.format, a.overwrite, a.style, a.finder, a.logo, paper=a.paper, orientation=a.orientation, margin=a.margin, title=a.title, caption=a.caption, frame=a.frame, align=a.align, page_size=a.page_size)
            if a.verify:
                from .verification import verify
                verify(next(path for path in paths if path.suffix == '.png'), data)
            return paths
        if a.batch is not None:
            from . import batch
            def generate_row(row):
                if row['type'] not in ('url', 'text'):
                    raise ValueError('Batch type must be url or text.')
                if row['type'] == 'url':
                    validate_url(row['data'])
                render(row['data'], row['name'])
            results = batch.run(batch.load(a.batch), generate_row, a.output / 'batch-report.json', a.overwrite)
            failed = sum(r['status'] == 'failed' for r in results)
            print(f'Batch: {len(results)-failed} succeeded, {failed} failed. Report: {a.output / "batch-report.json"}')
            return int(bool(failed))
        paths = render(data, a.name)
    except (ValueError, OSError, qrcode.exceptions.DataOverflowError, argparse.ArgumentTypeError) as exc:
        p.error(str(exc))
    for path in paths:
        print(f'Created: {path}')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())

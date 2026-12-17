#!/usr/bin/env python3
"""ScanMe: offline static QR code generator."""
import argparse
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
import re
import base64
from io import BytesIO
import qrcode
import payloads
from PIL import Image, ImageDraw

__version__ = '1.4.0'
LEVELS = {k: getattr(qrcode.constants, 'ERROR_CORRECT_' + k) for k in 'LMQH'}

def color(value):
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', value):
        raise argparse.ArgumentTypeError('Use a six-digit hex colour, e.g. #0E6A73')
    return value

def luminance(value):
    channels = [int(value[i:i+2], 16)/255 for i in (1,3,5)]
    return sum(w*(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4) for w,v in zip((.2126,.7152,.0722), channels))

def generate(data, output=Path('output'), name='scanme', foreground='#0E6A73', background='#FFFFFF', size=1200, border=4, correction='H', formats=('png','svg'), overwrite=False, style="square", finder="square", logo=None, *, paper="A6", orientation="portrait", margin=10, title="", caption="", frame="none", align="center", page_size=None):
    if not data.strip():
        raise ValueError('Input must not be empty.')
    color(foreground); color(background)
    if (luminance(background)+.05)/(luminance(foreground)+.05) < 4.5:
        raise ValueError('Use a dark foreground and light background with contrast of at least 4.5:1.')
    if not 4 <= border <= 100 or not 1 <= size <= 8192:
        raise ValueError('Border must be 4–100 modules and size 1–8192 pixels.')
    if not re.fullmatch(r'[A-Za-z0-9_-]+', name):
        raise ValueError('Name may contain only letters, digits, underscores and hyphens.')
    if correction not in LEVELS or not formats or any(f not in ('png','svg','pdf') for f in formats):
        raise ValueError('Invalid error correction or output format.')
    qr = qrcode.QRCode(error_correction=LEVELS[correction], border=border)
    qr.add_data(data); qr.make(fit=True)
    matrix = qr.get_matrix(); n = len(matrix)
    scale = size // n
    if scale < 1:
        raise ValueError(f'Size must be at least {n} pixels for this QR code.')
    if style not in ('square', 'rounded', 'circular') or finder not in ('square', 'rounded'):
        raise ValueError('Invalid module or finder style.')
    if (style != 'square' or finder != 'square' or logo) and scale < 6:
        raise ValueError('Styled codes require at least six pixels per module.')
    if logo and correction != 'H':
        raise ValueError('Logos require high (H) error correction.')
    logo_image = None
    if logo:
        # Limit the cleared centre to roughly 15% of the symbol width.
        side = max(3, int(qr.modules_count * .15))
        if side % 2 == 0:
            side -= 1
        start = (n - side) // 2
        with Image.open(logo) as source:
            logo_image = source.convert('RGBA')
            logo_image.thumbnail(((side-2)*scale, (side-2)*scale), Image.Resampling.LANCZOS)
        tile = Image.new('RGB', (side*scale, side*scale), background)
        tile.paste(logo_image, ((tile.width-logo_image.width)//2, (tile.height-logo_image.height)//2), logo_image)
        logo_image = tile
    output = Path(output)
    paths = [output / f'{name}.{f}' for f in dict.fromkeys(formats)]
    if not overwrite and any(p.exists() for p in paths):
        raise FileExistsError('Output exists; use --overwrite or choose another name.')
    output.mkdir(parents=True, exist_ok=True)
    # Keep finder, timing, alignment, format and version modules square.
    # qrcode exposes the reserved pattern matrix before mapping payload bits.
    reserved = qrcode.QRCode(version=qr.version)
    reserved.modules_count = qr.modules_count
    reserved.modules = [[None]*qr.modules_count for _ in range(qr.modules_count)]
    reserved.setup_position_probe_pattern(0,0)
    reserved.setup_position_probe_pattern(qr.modules_count-7,0)
    reserved.setup_position_probe_pattern(0,qr.modules_count-7)
    reserved.setup_position_adjust_pattern()
    reserved.setup_timing_pattern()
    reserved = reserved.modules
    if logo_image is not None and any(reserved[y-border][x-border] is not None or x-border == 8 or y-border == 8 for y in range(start,start+side) for x in range(start,start+side)):
        raise ValueError('Logo would overlap a reserved QR pattern; use a shorter payload or omit the logo.')
    origins = [(border,border),(n-border-7,border),(border,n-border-7)]
    def in_finder(x,y):
        return any(ox <= x < ox+7 and oy <= y < oy+7 for ox,oy in origins)
    def module_style(x,y):
        xx, yy = x-border, y-border
        if xx == 8 or yy == 8 or (qr.version >= 7 and ((xx < 6 and yy >= qr.modules_count-11) or (yy < 6 and xx >= qr.modules_count-11))):
            return 'square'
        if reserved is None or reserved[yy][xx] is not None:
            return 'square'
        return style
    root = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', viewBox=f'0 0 {n} {n}', width=str(n*scale), height=str(n*scale))
    ET.SubElement(root,'rect',width=str(n),height=str(n),fill=background)
    image = Image.new('RGB', (n*scale,n*scale), background)
    draw = ImageDraw.Draw(image)
    def rect(x,y,w,h,fill,r=0):
        attrs = dict(x=str(x),y=str(y),width=str(w),height=str(h),fill=fill)
        if r: attrs['rx'] = str(r)
        ET.SubElement(root,'rect',attrs)
        bounds = (round(x*scale),round(y*scale),round((x+w)*scale)-1,round((y+h)*scale)-1)
        if r: draw.rounded_rectangle(bounds,radius=round(r*scale),fill=fill)
        else: draw.rectangle(bounds,fill=fill)
    for y,row in enumerate(matrix):
        for x,dark in enumerate(row):
            if not dark or (finder == 'rounded' and in_finder(x,y)):
                continue
            kind = module_style(x,y)
            if kind == 'circular':
                ET.SubElement(root,'circle',cx=str(x+.5),cy=str(y+.5),r='.46',fill=foreground)
                draw.ellipse((round((x+.04)*scale),round((y+.04)*scale),round((x+.96)*scale)-1,round((y+.96)*scale)-1),fill=foreground)
            else:
                rect(x,y,1,1,foreground,.28 if kind == 'rounded' else 0)
    if finder == 'rounded':
        for x,y in origins:
            rect(x,y,7,7,foreground,1)
            rect(x+1,y+1,5,5,background,.7)
            rect(x+2,y+2,3,3,foreground,.45)
    if logo_image is not None:
        image.paste(logo_image,(start*scale,start*scale))
        buffer = BytesIO(); logo_image.save(buffer,format='PNG')
        ET.SubElement(root,'image',x=str(start),y=str(start),width=str(side),height=str(side),href='data:image/png;base64,'+base64.b64encode(buffer.getvalue()).decode('ascii'))
    pdf = None
    if 'pdf' in formats:
        from printing import make_pdf
        pdf = make_pdf(image, foreground, paper, orientation, margin, title, caption, frame, align, page_size)
    for path in paths:
        if path.suffix == '.pdf':
            path.write_bytes(pdf)
        elif path.suffix == '.png':
            image.save(path,dpi=(300,300))
        else:
            ET.ElementTree(root).write(path,encoding='utf-8',xml_declaration=True)
    return paths

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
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
    p.add_argument('--style', choices=('square','rounded','circular'), default='square')
    p.add_argument('--finder', choices=('square','rounded'), default='square')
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
    try:
        if a.decode is not None:
            from verification import decode, verify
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
                from verification import verify
                verify(next(path for path in paths if path.suffix == '.png'), data)
            return paths
        if a.batch is not None:
            import batch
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

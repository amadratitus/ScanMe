#!/usr/bin/env python3
"""ScanMe: offline static QR code generator."""
import argparse
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
import re
import qrcode
from PIL import Image, ImageDraw

__version__ = '1.0.0'
LEVELS = {k: getattr(qrcode.constants, 'ERROR_CORRECT_' + k) for k in 'LMQH'}

def color(value):
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', value):
        raise argparse.ArgumentTypeError('Use a six-digit hex colour, e.g. #0E6A73')
    return value

def luminance(value):
    channels = [int(value[i:i+2], 16)/255 for i in (1,3,5)]
    return sum(w*(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4) for w,v in zip((.2126,.7152,.0722), channels))

def generate(data, output=Path('output'), name='scanme', foreground='#0E6A73', background='#FFFFFF', size=1200, border=4, correction='H', formats=('png','svg'), overwrite=False):
    if not data.strip():
        raise ValueError('Input must not be empty.')
    color(foreground); color(background)
    if (luminance(background)+.05)/(luminance(foreground)+.05) < 4.5:
        raise ValueError('Use a dark foreground and light background with contrast of at least 4.5:1.')
    if not 4 <= border <= 100 or not 1 <= size <= 8192:
        raise ValueError('Border must be 4–100 modules and size 1–8192 pixels.')
    if not re.fullmatch(r'[A-Za-z0-9_-]+', name):
        raise ValueError('Name may contain only letters, digits, underscores and hyphens.')
    if correction not in LEVELS or not formats or any(f not in ('png','svg') for f in formats):
        raise ValueError('Invalid error correction or output format.')
    qr = qrcode.QRCode(error_correction=LEVELS[correction], border=border)
    qr.add_data(data); qr.make(fit=True)
    matrix = qr.get_matrix(); n = len(matrix)
    scale = size // n
    if scale < 1:
        raise ValueError(f'Size must be at least {n} pixels for this QR code.')
    output = Path(output)
    paths = [output / f'{name}.{f}' for f in dict.fromkeys(formats)]
    if not overwrite and any(p.exists() for p in paths):
        raise FileExistsError('Output exists; use --overwrite or choose another name.')
    output.mkdir(parents=True, exist_ok=True)
    for path in paths:
        if path.suffix == '.png':
            image = Image.new('RGB', (n*scale,n*scale), background)
            draw = ImageDraw.Draw(image)
            for y,row in enumerate(matrix):
                for x,dark in enumerate(row):
                    if dark:
                        draw.rectangle((x*scale,y*scale,(x+1)*scale-1,(y+1)*scale-1), fill=foreground)
            image.save(path, dpi=(300,300))
        else:
            root = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', viewBox=f'0 0 {n} {n}', width=str(n*scale), height=str(n*scale), attrib={'shape-rendering':'crispEdges'})
            ET.SubElement(root,'rect',width=str(n),height=str(n),fill=background)
            d = ' '.join(f'M{x} {y}h1v1h-1z' for y,row in enumerate(matrix) for x,dark in enumerate(row) if dark)
            ET.SubElement(root,'path',d=d,fill=foreground)
            ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)
    return paths

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--version', action='version', version=__version__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--url'); group.add_argument('--text')
    p.add_argument('--foreground', type=color, default='#0E6A73')
    p.add_argument('--background', type=color, default='#FFFFFF')
    p.add_argument('--size', type=int, default=1200)
    p.add_argument('--border', type=int, default=4)
    p.add_argument('--error-correction', choices=LEVELS, default='H')
    p.add_argument('--format', nargs='+', choices=('png','svg'), default=['png','svg'])
    p.add_argument('--output', type=Path, default=Path('output'))
    p.add_argument('--name', default='scanme'); p.add_argument('--overwrite', action='store_true')
    a = p.parse_args(argv)
    try:
        if a.url is not None:
            u = urlsplit(a.url)
            if u.scheme not in ('http','https') or not u.hostname or any(c.isspace() for c in a.url):
                raise ValueError('Provide a valid HTTP or HTTPS URL.')
        paths = generate(a.url if a.url is not None else a.text, a.output, a.name, a.foreground, a.background, a.size, a.border, a.error_correction, a.format, a.overwrite)
    except (ValueError, OSError, qrcode.exceptions.DataOverflowError, argparse.ArgumentTypeError) as exc:
        p.error(str(exc))
    for path in paths:
        print(f'Created: {path}')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())

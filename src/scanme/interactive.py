"""Guided CLI with immediate validation and optional advanced settings."""
from getpass import getpass
from argparse import ArgumentTypeError
from pathlib import Path
from urllib.parse import urlsplit
import math
import sys
import re
from PIL import Image
from . import payloads
from .generator import color, luminance
from ._version import __version__

PRESETS = {'classic': ('square', 'square'), 'modern': ('rounded', 'rounded'),
           'dots': ('circular', 'rounded')}

class Cancel(Exception):
    pass

class Exit(Exception):
    pass

def required(value):
    if not value.strip():
        raise ValueError('Enter a non-empty value.')
    return value

def website(value):
    value = value.strip()
    if '://' not in value:
        value = 'https://' + value
    u = urlsplit(value)
    if (u.scheme not in ('http', 'https') or not u.hostname or
            any(c.isspace() for c in value) or
            ('.' not in u.hostname and u.hostname != 'localhost' and ':' not in u.hostname)):
        raise ValueError('Enter a valid website address, e.g. example.com.')
    _ = u.port
    return value

def file_path(value, extensions=None, image=False):
    p = Path(value).expanduser()
    if not p.is_file():
        raise ValueError('File not found. Enter an existing file path.')
    if extensions and p.suffix.lower() not in extensions:
        raise ValueError('Choose a file of type ' + ', '.join(sorted(extensions)) + '.')
    if image:
        with Image.open(p) as im:
            im.verify()
    return str(p)

def number(value, low, high):
    n = float(value)
    if not math.isfinite(n) or not low <= n <= high:
        raise ValueError(f'Enter a number between {low} and {high}.')
    return value

def filename(value):
    if not re.fullmatch(r'[A-Za-z0-9_-]+', value):
        raise ValueError('Use letters, digits, underscores or hyphens.')
    return value

def ask(label, default=None, choices=None, validate=None, secret=False):
    while True:
        prompt = label + (f' [{default}]' if default is not None else '') + ': '
        raw = getpass(prompt) if secret else input(prompt)
        if not secret:
            command = raw.strip().casefold()
            if command in ('cancel', ':cancel', 'back', ':back'):
                raise Cancel()
            if command in ('exit', ':exit', 'quit', ':quit'):
                raise Exit()
        value = raw if raw else default
        if choices and value is not None and all(c.isascii() and c.isdecimal() for c in choices):
            candidate = value.strip()
            if candidate.isascii() and candidate.isdecimal():
                value = candidate.lstrip('0') or '0'
        try:
            if value is None or (choices is not None and value not in choices):
                raise ValueError('Choose ' + '/'.join(choices) if choices else 'Enter a value.')
            return validate(value) if validate else value
        except (ValueError, OSError, ArgumentTypeError) as exc:
            print(f'Error: {exc}')

def yes(label, default='y'):
    return ask(label + ' (y/n)', default, ['y','n']) == 'y'

def checked(fn):
    def validate(value):
        fn(value)
        return value
    return validate

def operation(choice, run):
    args = []
    def field(flag, label, default=None, choices=None, validate=None):
        value = ask(label, default, choices, validate)
        if value != '':
            args.extend([flag, value])
        return value
    if choice == '1':
        url = field('--url','Website URL',validate=website)
        print('Website:', url)
    elif choice == '2': field('--text','Text',validate=required)
    elif choice == '3':
        ssid = field('--wifi','Network name',validate=checked(lambda v: payloads.wifi(v, '', 'nopass')))
        security = field('--security','Security','WPA',['WPA','WEP','nopass'])
        if security != 'nopass':
            password = ask('Wi-Fi password', validate=checked(lambda v: payloads.wifi(ssid,v,security)), secret=True)
            args.extend(['--password',password])
        if yes('Hidden network?', 'n'): args.append('--hidden')
    elif choice == '4':
        field('--vcard','Full name',validate=required)
        for flag,label,validator in [('given','Given name',None),('family','Family name',None),('contact-phone','Phone',checked(payloads.phone)),('contact-email','Email',checked(payloads.email)),('organization','Organization',None),('website','Website',website)]:
            field('--'+flag,label,'',validate=(lambda v, fn=validator: fn(v) if v and fn else v))
    elif choice == '5':
        field('--email','Email address',validate=checked(payloads.email)); field('--subject','Subject','',validate=checked(payloads.clean)); field('--body','Message','')
    elif choice in ('6','7'):
        field('--tel' if choice=='6' else '--sms','Telephone number',validate=checked(payloads.phone))
        if choice=='7': field('--body','Message','')
    elif choice=='8':
        args.extend(['--location',ask('Latitude',validate=lambda v:number(v,-90,90)),ask('Longitude',validate=lambda v:number(v,-180,180))])
    elif choice=='9': field('--batch','CSV or JSON path',validate=lambda v:file_path(v,{'.csv','.json'}))
    else:
        print('Enter the path to an existing QR image. Type back to return or exit to quit.')
        field('--decode','Image path',validate=lambda v:file_path(v,image=True))
        if choice=='11': field('--expected','Expected payload',validate=required)
    if choice not in ('10','11'):
        print('Styles: 1. Classic  2. Modern  3. Dots')
        selected = ask('Style','1',['1','2','3',*PRESETS])
        preset = {'1':'classic','2':'modern','3':'dots'}.get(selected,selected)
        args.extend(['--preset',preset])
        field('--logo','Logo path (optional)','',validate=lambda v:file_path(v,image=True) if v else v)
        formats = ['png','svg']; output='output'; name='scanme'; verify=True; overwrite=False
        if not yes('Use recommended settings?'):
            if yes('Custom colours?', 'n'):
                fg=field('--foreground','Foreground','#0E6A73',validate=color)
                def background(v):
                    color(v)
                    if (luminance(v)+.05)/(luminance(fg)+.05)<4.5: raise ValueError('Choose a lighter background (contrast at least 4.5:1).')
                    return v
                field('--background','Background','#FFFFFF',validate=background)
            fmt=ask('Output (png/svg/pdf/both/all)','both',['png','svg','pdf','both','all'])
            formats={'both':['png','svg'],'all':['png','svg','pdf']}.get(fmt,[fmt])
            if 'pdf' in formats:
                field('--paper','Paper','A6',['A4','A5','A6']); field('--title','Title',''); field('--caption','Caption',''); field('--frame','Frame','none',['none','square','rounded']); field('--orientation','Orientation','portrait',['portrait','landscape']); field('--margin','Margin (mm)','10',validate=lambda v:number(v,3,100)); field('--align','Alignment','center',['left','center','right'])
            if choice!='9': name=ask('Filename','scanme',validate=filename)
            output=ask('Output directory','output')
            verify='png' in formats and yes('Verify PNG?')
            overwrite=yes('Overwrite existing files?', 'n')
        # Resolve collisions before confirmation, preserving the selected settings.
        while not overwrite:
            targets = ([Path(output) / 'batch-report.json'] if choice == '9' else
                       [Path(output) / f'{name}.{fmt}' for fmt in formats])
            if not any(p.exists() or p.is_symlink() for p in targets):
                break
            print('Output files already exist.')
            print(' 1. Choose another ' + ('output directory' if choice == '9' else 'filename') + ' (default)')
            print(' 2. Overwrite existing files\n 0. Cancel')
            action = ask('Select', '1', ['0', '1', '2'])
            if action == '0':
                raise Cancel()
            if action == '2':
                overwrite = yes('Confirm overwrite?', 'n')
            elif choice == '9':
                output = ask('Output directory', validate=required)
            else:
                name = ask('Filename', validate=filename)
        args.extend(['--output', output, '--name', name, '--format', *formats])
        if verify: args.append('--verify')
        if overwrite: args.append('--overwrite')
        print(f'Settings: {preset} | {", ".join(formats)} | {output}/{name if choice!="9" else "(batch)"} | verify: {"yes" if verify else "no"} | overwrite: {"yes" if overwrite else "no"}')
    if yes('Proceed?'):
        result=run(args)
        if result: print('Operation completed with failures.')
    else:
        raise Cancel()

def clear_screen():
    """Clear the visible terminal without affecting redirected output."""
    if sys.stdout.isatty():
        print("\033[2J\033[H", end="", flush=True)

def wizard(run):
    options=['Website URL','Plain text','Wi-Fi','Digital business card','Email','Telephone','SMS','Geographic location','Batch generation','Decode QR code','Verify QR code']
    while True:
        in_operation = False
        try:
            width = 43
            border = '=' * width
            title = 'ScanMe'.center(width)
            if sys.stdout.isatty():
                title = '\033[1m' + title + '\033[0m'
            print('\n' + border)
            print(title)
            print(f'v{__version__}'.center(width))
            print('Generate. Scan. Connect.'.center(width))
            print(border + '\n')
            for i,label in enumerate(options,1): print(f'{i:2}. {label}')
            print('\n 0. Exit\n\n' + border)
            print('Type back or cancel to return; exit or quit to close.')
            choice=ask('Select',choices=[str(i) for i in range(12)])
            if choice=='0': return 0
            in_operation = True
            operation(choice,run)
        except Cancel:
            clear_screen()
            print('Operation cancelled. Returning to main menu.')
        except KeyboardInterrupt:
            if not in_operation:
                print('\nExited.'); return 0
            clear_screen()
            print('Operation cancelled. Returning to main menu.')
        except Exit:
            print('Exited.'); return 0
        except EOFError:
            print('\nExited.'); return 0
        except (ValueError,OSError) as exc:
            print(f'Error: {exc}')

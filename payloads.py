"""Offline helpers for common QR payload conventions."""
import math
import re
from urllib.parse import quote, urlencode


def clean(value):
    if any(ord(c) < 32 or ord(c) == 127 for c in value):
        raise ValueError('Control characters are not allowed in this field.')
    return value


def wifi_escape(value):
    return re.sub(r'([\\;,:\"])', r'\\\1', clean(value))


def wifi(ssid, password='', security='WPA', hidden=False):
    if not ssid or security not in ('WPA', 'WEP', 'nopass'):
        raise ValueError('Provide an SSID and supported Wi-Fi security type.')
    if (security == 'nopass') != (not password):
        raise ValueError('Protected Wi-Fi requires a password; open Wi-Fi must omit it.')
    return f'WIFI:T:{security};S:{wifi_escape(ssid)};P:{wifi_escape(password)};H:{str(hidden).lower()};;'


def phone(number):
    if not re.fullmatch(r'\+?[0-9][0-9 ()-]*', number):
        raise ValueError('Provide a valid telephone number.')
    return re.sub(r'[ ()-]', '', number)


def telephone(number):
    return 'tel:' + phone(number)


def sms(number, message=''):
    return 'sms:' + phone(number) + ('?body=' + quote(message, safe='') if message else '')


def email(address, subject='', body=''):
    if not re.fullmatch(r'[^\s@,;<>?&#]+@[^\s@,;<>?&#]+\.[^\s@,;<>?&#]+', clean(address)):
        raise ValueError('Provide one valid email address.')
    fields = {k: v for k, v in [('subject', clean(subject)), ('body', body)] if v}
    return 'mailto:' + quote(address, safe='@') + ('?' + urlencode(fields, quote_via=quote) if fields else '')


def location(latitude, longitude):
    if not (math.isfinite(latitude) and math.isfinite(longitude) and -90 <= latitude <= 90 and -180 <= longitude <= 180):
        raise ValueError('Latitude must be within ±90 and longitude within ±180.')
    return f'geo:{latitude:.10f}'.rstrip('0').rstrip('.') + ',' + f'{longitude:.10f}'.rstrip('0').rstrip('.')


def vescape(value):
    return value.replace('\\', '\\\\').replace('\r\n', '\n').replace('\r', '\n').replace('\n', '\\n').replace(';', '\\;').replace(',', '\\,')


def vcard(name, given='', family='', number='', address='', organization='', website=''):
    if not name.strip():
        raise ValueError('Contact name is required.')
    lines = ['BEGIN:VCARD', 'VERSION:3.0', 'FN:' + vescape(name), 'N:' + vescape(family) + ';' + vescape(given or (name if not family else '')) + ';;;']
    if number: lines.append('TEL:' + phone(number))
    if address:
        email(address)
        lines.append('EMAIL:' + vescape(address))
    if organization: lines.append('ORG:' + vescape(organization))
    if website:
        from urllib.parse import urlsplit
        u = urlsplit(clean(website))
        if u.scheme not in ('http', 'https') or not u.hostname or any(c.isspace() for c in website):
            raise ValueError('Provide a valid contact website URL.')
        lines.append('URL:' + vescape(website))
    return '\r\n'.join(lines + ['END:VCARD', ''])

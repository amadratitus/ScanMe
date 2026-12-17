import unittest
import tempfile
from pathlib import Path
from scanme import payloads
import scanme

class PayloadTests(unittest.TestCase):
    def test_wifi(self):
        self.assertEqual(payloads.wifi('a;b', 'secret'), r'WIFI:T:WPA;S:a\;b;P:secret;H:false;;')
        self.assertEqual(payloads.wifi('Guest', security='nopass'), 'WIFI:T:nopass;S:Guest;P:;H:false;;')
        with self.assertRaises(ValueError): payloads.wifi('Guest')
    def test_email(self):
        self.assertEqual(payloads.email('a@example.com','Hi & bye'), 'mailto:a@example.com?subject=Hi%20%26%20bye')
        with self.assertRaises(ValueError): payloads.email('bad')
    def test_phone_sms(self):
        self.assertEqual(payloads.telephone('+1 (202) 555-0100'), 'tel:+12025550100')
        self.assertEqual(payloads.sms('+12025550100','Hi!'), 'sms:+12025550100?body=Hi%21')
    def test_location(self):
        self.assertEqual(payloads.location(0, -180), 'geo:0,-180')
        for lat in (91, float('nan')):
            with self.assertRaises(ValueError): payloads.location(lat,0)
    def test_vcard(self):
        self.assertIn('FN:Example\\, Person\r\n', payloads.vcard('Example, Person'))
        self.assertTrue(payloads.vcard('Example').endswith('END:VCARD\r\n'))
    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            for i, args in enumerate([['--wifi','Guest','--security','nopass'], ['--email','a@example.com'], ['--tel','+12025550100'], ['--sms','+12025550100'], ['--location','0','0'], ['--vcard','Example Person']]):
                self.assertEqual(scanme.main(args+['--output',tmp,'--name',str(i)]),0)
                self.assertTrue((Path(tmp)/f'{i}.png').exists())
                self.assertTrue((Path(tmp)/f'{i}.svg').exists())

import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image
from scanme import generate, main

class ScanMeTests(unittest.TestCase):
    def test_formats(self):
        with tempfile.TemporaryDirectory() as d:
            png, svg = generate('https://example.com', Path(d))
            with Image.open(png) as im:
                self.assertEqual(im.width, im.height)
                self.assertLessEqual(im.width, 1200)
                self.assertEqual(im.getpixel((0,0)), (255,255,255))
                self.assertIn((14,106,115), [rgb for _, rgb in im.getcolors(maxcolors=256)])
            self.assertEqual(ET.parse(svg).getroot().tag, '{http://www.w3.org/2000/svg}svg')
            with self.assertRaises(FileExistsError):
                generate('other', Path(d))
            generate('other', Path(d), overwrite=True)
    def test_validation(self):
        for kwargs in ({'border': 3}, {'size': 1}, {'name':'../bad'}, {'foreground':'#FFFFFF'}):
            with self.assertRaises(ValueError):
                generate('hello', **kwargs)
        with self.assertRaises(ValueError):
            generate(' ')
    def test_styles(self):
        with tempfile.TemporaryDirectory() as d:
            for style in ('square','rounded','circular'):
                png, svg = generate('https://example.com', Path(d), name=style, style=style, finder='rounded')
                root = ET.parse(svg).getroot()
                self.assertEqual(bool(root.findall('{*}circle')), style == 'circular')
                with Image.open(png) as im:
                    self.assertEqual(im.getpixel((0,0)), (255,255,255))
    def test_logo(self):
        with tempfile.TemporaryDirectory() as d:
            logo = Path(d)/'logo.png'
            Image.new('RGB',(50,50),'red').save(logo)
            _, svg = generate('https://example.com', Path(d), logo=logo)
            self.assertTrue(ET.parse(svg).getroot().find('{*}image').get('href').startswith('data:image/png;base64,'))
            with self.assertRaises(ValueError):
                generate('hello', Path(d), logo=logo, correction='L')
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(main(['--text','hello','--output',d,'--format','svg']),0)
            self.assertTrue((Path(d)/'scanme.svg').exists())

if __name__ == '__main__':
    unittest.main()

"""Printable PDF cards using the existing QR rendering."""
from math import isfinite
from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader

PAPERS = {'A4': (210, 297), 'A5': (148, 210), 'A6': (105, 148)}


def make_pdf(image, foreground, paper='A6', orientation='portrait', margin=10,
             title='', caption='', frame='none', align='center', page_size=None):
    if paper not in PAPERS or orientation not in ('portrait', 'landscape'):
        raise ValueError('Invalid paper or orientation.')
    if frame not in ('none', 'square', 'rounded') or align not in ('left', 'center', 'right'):
        raise ValueError('Invalid frame or alignment.')
    dimensions = page_size if page_size is not None else PAPERS[paper]
    if len(dimensions) != 2 or not all(isfinite(v) and 40 <= v <= 1000 for v in dimensions):
        raise ValueError('Page dimensions must be 40–1000 mm.')
    if not isfinite(margin) or margin < 3:
        raise ValueError('Margin must be at least 3 mm.')
    w, h = sorted(v * mm for v in dimensions)
    if orientation == 'landscape':
        w, h = h, w
    m = margin * mm
    inset = 4 * mm if frame != 'none' else 0
    available = w - 2 * (m + inset)
    height = h - 2 * (m + inset)
    if min(available, height) < 30 * mm:
        raise ValueError('Margins leave insufficient space.')
    paragraphs = []
    for text, size, font in ((title, 18, 'Helvetica-Bold'), (caption, 12, 'Helvetica')):
        if len(text) > 500:
            raise ValueError('Title and caption must be at most 500 characters each.')
        # Built-in PDF fonts support Western European text, not arbitrary Unicode.
        try:
            text.encode('cp1252')
        except UnicodeEncodeError as exc:
            raise ValueError('PDF text must use Western European characters.') from exc
        p = Paragraph(escape(text).replace('\n', '<br/>'), ParagraphStyle('card', fontName=font, fontSize=size, leading=size*1.25, textColor=HexColor('#17262B'), alignment={'left':0,'center':1,'right':2}[align])) if text else None
        ph = p.wrap(available, height)[1] if p else 0
        paragraphs.append((p, ph))
    gap = 4 * mm
    total_text = sum(ph + gap for p, ph in paragraphs if p)
    qr_size = min(available, height-total_text)
    if qr_size < 30 * mm:
        raise ValueError('Text leaves insufficient space for QR code.')
    buffer = BytesIO()
    c = Canvas(buffer, pagesize=(w,h))
    c.setTitle('ScanMe QR card')
    if frame != 'none':
        c.setStrokeColor(HexColor(foreground)); c.setLineWidth(0.8)
        if frame == 'rounded':
            c.roundRect(m,m,w-2*m,h-2*m,3*mm,stroke=1,fill=0)
        else:
            c.rect(m,m,w-2*m,h-2*m,stroke=1,fill=0)
    x = m+inset
    y = (h + qr_size + total_text)/2
    p, ph = paragraphs[0]
    if p:
        y -= ph; p.drawOn(c,x,y); y -= gap
    qx = x + {'left':0,'center':(available-qr_size)/2,'right':available-qr_size}[align]
    y -= qr_size
    c.drawImage(ImageReader(image),qx,y,qr_size,qr_size)
    p, ph = paragraphs[1]
    if p:
        y -= gap+ph; p.drawOn(c,x,y)
    c.showPage(); c.save()
    return buffer.getvalue()

import re

PAT = re.compile(r'(?P<L>\d{2,4})\s*[xX×]\s*(?P<H>\d{2,4})')

def parse_LH(text: str):
    if not text:
        return None
    m = PAT.search(text.replace(' ', ''))
    if not m:
        return None
    L = int(m.group('L'))
    H = int(m.group('H'))
    # Normalizza: L = lato corto, H = lato lungo
    L, H = (L, H) if L <= H else (H, L)
    return L, H

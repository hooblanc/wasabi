"""Tiny SVG helper for detailed block diagrams (wasabi_bd_v6_*)."""
FONT = 'font-family="Noto Sans CJK KR, Malgun Gothic, sans-serif"'
K = {  # kind: fill, stroke, title text
    'pwr': ('#FAECE7', '#993C1D', '#4A1B0C'), 'ctl': ('#EEEDFE', '#534AB7', '#26215C'),
    'ilk': ('#FCEBEB', '#A32D2D', '#501313'), 'sen': ('#E6F1FB', '#185FA5', '#042C53'),
    'iso': ('#E1F5EE', '#0F6E56', '#04342C'), 'ext': ('#F1EFE8', '#5F5E5A', '#2C2C2A'),
    'tec': ('#FAEEDA', '#854F0B', '#412402'), 'wht': ('#FFFFFF', '#5F5E5A', '#2C2C2A')}
NET = {'24v': '#C0392B', '12v': '#D35400', '5v': '#B7950B', '3v3': '#1E8449', 'sig': '#444441',
       'i2c': '#185FA5', 'spi': '#6C3483', 'flt': '#A32D2D', 'ana': '#0F6E56', 'gnd': '#2C2C2A', 'pw': '#993C1D'}


def esc(t):
    return str(t).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


class Page:
    def __init__(self, w, h, title):
        self.w, self.h, self.o = w, h, []
        self.o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
                      f'<rect width="{w}" height="{h}" fill="#fff"/>')
        self.o.append('<defs>' + ''.join(
            f'<marker id="a_{n}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M1 1L9 5L1 9z" fill="{c}"/></marker>' for n, c in NET.items()) + '</defs>')
        self.text(20, 30, title, 18, 500)

    def text(self, x, y, s, size=12, weight=400, color='#2C2C2A', anchor='start'):
        self.o.append(f'<text x="{x}" y="{y}" {FONT} font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{esc(s)}</text>')

    def box(self, x, y, w, h, title, lines=(), kind='ext', dash=False, tsize=13, lsize=11):
        f, s, t = K[kind]
        d = ' stroke-dasharray="6 4"' if dash else ''
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{f}" stroke="{s}" stroke-width="1.1"{d}/>')
        self.text(x + 8, y + 17, title, tsize, 500, t)
        for i, l in enumerate(lines):
            self.text(x + 8, y + 33 + i * 14, l, lsize, 400, s)

    def zone(self, x, y, w, h, title, kind='ext', dash=True):
        f, s, t = K[kind]
        d = ' stroke-dasharray="8 5"' if dash else ''
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" stroke="{s}" stroke-width="1.2"{d}/>')
        self.text(x + 10, y + 16, title, 12, 500, t)

    def wire(self, pts, net='sig', label=None, lx=None, ly=None, width=1.4, arrow='end', dash=False, lcolor=None, lsize=10, anchor='start'):
        c = NET[net]
        d = ' stroke-dasharray="5 3"' if dash else ''
        me = f' marker-end="url(#a_{net})"' if arrow in ('end', 'both') else ''
        ms = f' marker-start="url(#a_{net})"' if arrow in ('start', 'both') else ''
        p = ' '.join(f'{a},{b}' for a, b in pts)
        self.o.append(f'<polyline points="{p}" fill="none" stroke="{c}" stroke-width="{width}"{d}{me}{ms}/>')
        if label is not None:
            if lx is None:
                (x1, y1), (x2, y2) = pts[0], pts[1]
                lx, ly = (x1 + x2) / 2, min(y1, y2) - 4
            self.text(lx, ly, label, lsize, 400, lcolor or c, anchor)

    def dot(self, x, y, net='sig', r=3):
        self.o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{NET[net]}"/>')

    def tag(self, x, y, s, net='24v'):
        c = NET[net]
        w = 8 + 7 * len(s)
        self.o.append(f'<path d="M{x} {y} l8 -8 h{w} v16 h-{w} z" fill="#fff" stroke="{c}" stroke-width="1"/>')
        self.text(x + 12, y + 4, s, 10, 500, c)

    def legend(self, x, y, items):
        for i, (net, s) in enumerate(items):
            yy = y + i * 16
            dash = ' stroke-dasharray="5 3"' if net.endswith('_d') else ''
            n = net.replace('_d', '')
            self.o.append(f'<line x1="{x}" y1="{yy}" x2="{x+28}" y2="{yy}" stroke="{NET[n]}" stroke-width="2"{dash}/>')
            self.text(x + 34, yy + 4, s, 10)

    def save(self, path):
        self.o.append('</svg>')
        open(path, 'w').write('\n'.join(self.o))

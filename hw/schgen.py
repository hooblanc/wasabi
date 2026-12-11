"""Minimal KiCad schematic writer: symbols + pin stubs + net labels.

Connectivity is by local net labels on short wire stubs at every pin, so the
netlist is exactly what the Python description says. Layout is by functional
block frames.
"""
import uuid, math, re
from symlib import flat, pins

G = 1.27
def snap(v): return round(round(v / G) * G, 4)
def U(): return str(uuid.uuid4())

class Sheet:
    def __init__(self, title, paper='A2', project='tec_module', rev='', date='', company='', comments=()):
        self.title, self.paper, self.project = title, paper, project
        self.rev, self.date, self.company, self.comments = rev, date, company, comments
        self.root = U()
        self.libs = {}
        self.items = []
        self.parts = []      # (ref, value, lib_id, footprint, nets dict)
        self.stub_at = set()
        self.nets = {}       # net -> list of (ref,pin)

    # ---------- primitives ----------
    def wire(self, x1, y1, x2, y2):
        self.items.append(f'(wire (pts (xy {x1} {y1}) (xy {x2} {y2})) (stroke (width 0) (type default)) (uuid "{U()}"))')

    def label(self, net, x, y, ang):
        just = {0: 'left bottom', 90: 'left bottom', 180: 'right bottom', 270: 'right bottom'}[ang]
        self.items.append(f'(label "{net}" (at {x} {y} {ang}) (effects (font (size 1.27 1.27)) (justify {just})) (uuid "{U()}"))')

    def noconn(self, x, y):
        self.items.append(f'(no_connect (at {x} {y}) (uuid "{U()}"))')

    def text(self, s, x, y, size=1.5, bold=False):
        s = s.replace('"', '\\"').replace('\n', '\\n')
        b = ' bold' if bold else ''
        self.items.append(f'(text "{s}" (exclude_from_sim no) (at {x} {y} 0) (effects (font (size {size} {size}){b}) (justify left top)) (uuid "{U()}"))')

    def frame(self, x1, y1, x2, y2, title):
        self.items.append(f'(rectangle (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.3) (type dash) (color 72 72 160 1)) (fill (type none)) (uuid "{U()}"))')
        self.text(title, x1 + 2, y1 + 2, size=2.2, bold=True)

    # ---------- symbols ----------
    def sym(self, ref, lib, name, value, x, y, rot=0, nets=None, fp=None, fields=None, stub=2.54, refpos=None, dnp=False):
        lib_id = f'{lib}:{name}'
        if lib_id not in self.libs:
            self.libs[lib_id] = flat(lib, name)
        P = pins(lib, name)
        x, y = snap(x), snap(y)
        nets = nets or {}
        body = re.search(r'"Footprint" "([^"]*)"', self.libs[lib_id])
        fp = fp if fp is not None else (body.group(1) if body else '')
        r = math.radians(rot)
        # reference/value placement
        if refpos is None:
            if name in ('R', 'C', 'C_Polarized', 'L', 'FerriteBead', 'Thermistor_NTC') and rot in (0, 180):
                refpos = ((x + 2.54, y - 1.27, 0, 'left'), (x + 2.54, y + 1.27, 0, 'left'))
            elif name in ('R', 'C', 'C_Polarized', 'L', 'FerriteBead', 'Thermistor_NTC'):
                refpos = ((x, y - 3.3, 0, ''), (x, y + 3.3, 0, ''))
            else:
                xs = [p['x'] for p in P.values()] or [0]
                ys = [p['y'] for p in P.values()] or [0]
                lx, ty = x + min(xs), y - max(ys)
                refpos = ((lx, ty - 1.5, 0, 'right'), (lx, ty + 0.7, 0, 'right'))
        (rx, ry, ra, rj), (vx, vy, va, vj) = refpos
        def prop(k, v, px, py, hide=False, j=''):
            jj = f' (justify {j})' if j else ''
            h = ' (hide yes)' if hide else ''
            v = v.replace('"', '\\"')
            return f'(property "{k}" "{v}" (at {px} {py} 0) (effects (font (size 1.27 1.27)){jj}){h})'
        props = [prop('Reference', ref, rx, ry, j=rj), prop('Value', value, vx, vy, j=vj),
                 prop('Footprint', fp, x, y, hide=True), prop('Datasheet', '', x, y, hide=True)]
        for k, v in (fields or {}).items():
            props.append(prop(k, v, x, y, hide=True))
        units = sorted({p['unit'] for p in P.values() if p['unit'] > 0}) or [1]
        pinlist = ' '.join(f'(pin "{n}" (uuid "{U()}"))' for n in P)
        dn = 'yes' if dnp else 'no'
        for unit in units:
            self.items.append(
                f'(symbol (lib_id "{lib_id}") (at {x} {y} {rot}) (unit {unit}) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp {dn}) (uuid "{U()}") '
                + ' '.join(props) + f' {pinlist} (instances (project "{self.project}" (path "/{self.root}" (reference "{ref}") (unit {unit})))))')
        self.parts.append((ref, value, lib_id, fp, dict(nets)))
        # pins
        for num, p in P.items():
            if p['type'] == 'no_connect' and num not in nets:
                continue
            px = p['x'] * math.cos(r) - p['y'] * math.sin(r)
            py = p['x'] * math.sin(r) + p['y'] * math.cos(r)
            ax, ay = round(x + px, 4), round(y - py, 4)
            out = (p['a'] + rot + 180) % 360
            if num not in nets:
                raise ValueError(f'{ref} pin {num} ({p["name"]}) has no net')
            net = nets[num]
            key = (ax, ay)
            if key in self.stub_at:
                if net is not None:
                    self.nets.setdefault(net, []).append((ref, num))
                continue
            self.stub_at.add(key)
            if net is None:
                self.noconn(ax, ay)
                continue
            self.nets.setdefault(net, []).append((ref, num))
            dx, dy = round(math.cos(math.radians(out)), 6), -round(math.sin(math.radians(out)), 6)
            ex, ey = round(ax + dx * stub, 4), round(ay + dy * stub, 4)
            self.wire(ax, ay, ex, ey)
            self.label(net, ex, ey, out)

    def pwrflag(self, net, x, y):
        n = len([p for p in self.parts if p[0].startswith('#FLG')]) + 1
        self.sym(f'#FLG0{n:02d}', 'power', 'PWR_FLAG', 'PWR_FLAG', x, y, nets={'1': net},
                 refpos=((x, y - 6, 0, ''), (x, y - 4, 0, '')))

    # ---------- output ----------
    def write(self, path):
        cm = ' '.join(f'(comment {i+1} "{c}")' for i, c in enumerate(self.comments))
        libs = '\n'.join(self.libs.values())
        body = '\n'.join(self.items)
        s = f'''(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0")
(uuid "{self.root}")
(paper "{self.paper}")
(title_block (title "{self.title}") (date "{self.date}") (rev "{self.rev}") (company "{self.company}") {cm})
(lib_symbols
{libs}
)
{body}
(sheet_instances (path "/" (page "1")))
(embedded_fonts no)
)
'''
        open(path, 'w').write(s)


def check_pads(sheet, fpdir='/usr/share/kicad/footprints'):
    """REVIEW_018 T-1: every symbol pin number must exist as a footprint pad and vice versa."""
    import os
    errs = []
    for ref, val, lib_id, fp, nets in sheet.parts:
        if ref.startswith('#') or not fp:
            continue
        lib, name = lib_id.split(':')
        spins = set(pins(lib, name))
        flib, fname = fp.split(':')
        f = os.path.join(fpdir, flib + '.pretty', fname + '.kicad_mod')
        if not os.path.exists(f):
            errs.append(f'{ref}: footprint missing {fp}'); continue
        pads = set(re.findall(r'\(pad "([^"]+)"', open(f).read())) - {'', 'MP'}
        if spins != pads:
            errs.append(f'{ref} {name}/{fname}: symbol-only {sorted(spins - pads)} pad-only {sorted(pads - spins)}')
    return errs

# -*- coding: utf-8 -*-
"""Rasterung, Masseflächen, Stitching-Vias, Gerber/Excellon-Ausgabe, unabhängige Prüfung."""
import math, os, sys, zipfile
import numpy as np
from scipy import ndimage
from design import Design, W, H

RES = 0.05                      # mm/Pixel
NX, NY = int(math.ceil(W / RES)), int(math.ceil(H / RES))
CLR_POUR = 0.5                  # Abstand Massefläche zu fremden Netzen
ZONE_NETS = ('AGND', 'DGND')

# ---------------------------------------------------------------- Rasterung
def _bbox(x0, y0, x1, y1):
    i0 = max(0, int((x0) / RES) - 1); i1 = min(NX, int((x1) / RES) + 2)
    j0 = max(0, int((y0) / RES) - 1); j1 = min(NY, int((y1) / RES) + 2)
    return i0, i1, j0, j1

def _grid(i0, i1, j0, j1):
    xs = (np.arange(i0, i1) + 0.5) * RES
    ys = (np.arange(j0, j1) + 0.5) * RES
    return np.meshgrid(xs, ys)          # shape (nj, ni)

def r_circle(m, x, y, r, val=True):
    i0, i1, j0, j1 = _bbox(x - r, y - r, x + r, y + r)
    if i0 >= i1 or j0 >= j1: return
    X, Y = _grid(i0, i1, j0, j1)
    sel = (X - x) ** 2 + (Y - y) ** 2 <= r * r
    m[j0:j1, i0:i1][sel] = val

def r_rect(m, x0, y0, x1, y1, val=True):
    i0, i1, j0, j1 = _bbox(x0, y0, x1, y1)
    if i0 >= i1 or j0 >= j1: return
    X, Y = _grid(i0, i1, j0, j1)
    sel = (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
    m[j0:j1, i0:i1][sel] = val

def r_seg(m, a, b, r, val=True):
    (xa, ya), (xb, yb) = a, b
    i0, i1, j0, j1 = _bbox(min(xa, xb) - r, min(ya, yb) - r, max(xa, xb) + r, max(ya, yb) + r)
    if i0 >= i1 or j0 >= j1: return
    X, Y = _grid(i0, i1, j0, j1)
    dx, dy = xb - xa, yb - ya
    L2 = dx * dx + dy * dy
    if L2 == 0:
        t = np.zeros_like(X)
    else:
        t = np.clip(((X - xa) * dx + (Y - ya) * dy) / L2, 0, 1)
    px, py = xa + t * dx, ya + t * dy
    sel = (X - px) ** 2 + (Y - py) ** 2 <= r * r
    m[j0:j1, i0:i1][sel] = val

def r_pad(m, p, grow=0.0, val=True):
    if p['shape'] == 'R':
        r_rect(m, p['x'] - p['w'] / 2 - grow, p['y'] - p['h'] / 2 - grow,
               p['x'] + p['w'] / 2 + grow, p['y'] + p['h'] / 2 + grow, val)
    else:
        r_circle(m, p['x'], p['y'], p['w'] / 2 + grow, val)

def features(d, layer):
    """Alle Kupferelemente einer Lage als (art, daten, netz)."""
    out = []
    for p in d.pads:
        out.append(('pad', p, p['net']))
    for v in d.vias:
        out.append(('via', v, v['net']))
    for t in d.tracks:
        if t['layer'] == layer:
            out.append(('trk', t, t['net']))
    return out

def r_feature(m, f, grow=0.0, val=True):
    kind, o, net = f
    if kind == 'pad':
        r_pad(m, o, grow, val)
    elif kind == 'via':
        r_circle(m, o['x'], o['y'], o['d'] / 2 + grow, val)
    else:
        pts = o['pts']; r = o['w'] / 2 + grow
        for a, b in zip(pts[:-1], pts[1:]):
            r_seg(m, a, b, r, val)

def pour_mask(d, layer):
    zone = np.zeros((NY, NX), bool)
    for z in d.zones:
        if z['layer'] == layer:
            r_rect(zone, *z['rect'])
    clear = np.zeros((NY, NX), bool)
    for f in features(d, layer):
        if f[2] not in ZONE_NETS:
            r_feature(clear, f, CLR_POUR)
    return zone & ~clear, clear

def copper_model(d, layer, islands=None):
    pour, _ = pour_mask(d, layer)
    if islands:
        for (x0, y0, x1, y1) in islands:
            r_rect(pour, x0, y0, x1, y1, False)
    cu = pour.copy()
    for f in features(d, layer):
        r_feature(cu, f)
    return cu, pour

# ---------------------------------------------------------------- Stitching-Vias
def add_stitching(d):
    clears = {}
    zones = {}
    for L in ('T', 'B'):
        p, c = pour_mask(d, L)
        clears[L] = c
        zones[L] = p
    padpos = [(p['x'], p['y'], p['w'] / 2) for p in d.pads] + [(v['x'], v['y'], v['d'] / 2) for v in d.vias]
    tracks_own = {}
    added = 0
    for net, xs, ys in (('AGND', np.arange(6.5, 41, 5.0), np.arange(5.5, 156, 5.0)),
                        ('DGND', np.arange(46.0, 102, 6.0), np.arange(5.5, 156, 6.0))):
        for x in xs:
            for y in ys:
                ok = True
                for (px, py, pr) in padpos:
                    if (px - x) ** 2 + (py - y) ** 2 < (pr + 0.4 + 0.45) ** 2:
                        ok = False; break
                if not ok: continue
                # alle Spuren (beide Lagen) mit Abstand
                for t in d.tracks:
                    pts = t['pts']
                    for a, b in zip(pts[:-1], pts[1:]):
                        dist = _pseg(x, y, a, b)
                        if dist < t['w'] / 2 + 0.4 + (0.25 if t['net'] == net else CLR_POUR + 0.05):
                            ok = False; break
                    if not ok: break
                if not ok: continue
                i, j = int(x / RES), int(y / RES)
                rr = int((0.4 + 0.1) / RES) + 1
                for L in ('T', 'B'):
                    win = zones[L][j - rr:j + rr + 1, i - rr:i + rr + 1]
                    if win.size == 0 or not win.all():
                        ok = False; break
                if not ok: continue
                d.via(round(x, 3), round(y, 3), net)
                padpos.append((x, y, 0.4))
                added += 1
    return added

def _pseg(x, y, a, b):
    (xa, ya), (xb, yb) = a, b
    dx, dy = xb - xa, yb - ya
    L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((x - xa) * dx + (y - ya) * dy) / L2))
    return math.hypot(x - (xa + t * dx), y - (ya + t * dy))

# ---------------------------------------------------------------- Inseln
def find_islands(d, layer):
    cu, pour = copper_model(d, layer)
    own = np.zeros((NY, NX), bool)
    for f in features(d, layer):
        if f[2] in ZONE_NETS:
            r_feature(own, f)
    lab, n = ndimage.label(cu)
    keep = set(np.unique(lab[own])) - {0}
    isl = []
    for k in range(1, n + 1):
        if k in keep: continue
        mk = (lab == k) & pour
        if not mk.any(): continue
        # zeilenweise Rechtecke
        js = np.where(mk.any(axis=1))[0]
        open_runs = {}
        for j in js:
            row = mk[j]
            idx = np.where(row)[0]
            splits = np.where(np.diff(idx) > 1)[0]
            starts = np.r_[idx[0], idx[splits + 1]]
            ends = np.r_[idx[splits], idx[-1]]
            cur = {}
            for s, e in zip(starts, ends):
                key = (int(s), int(e))
                if key in open_runs and open_runs[key][1] == j - 1:
                    cur[key] = (open_runs[key][0], j)
                else:
                    cur[key] = (j, j)
            for key, (ja, jb) in open_runs.items():
                if key not in cur or cur[key][0] != ja:
                    isl.append((key[0] * RES - 0.03, ja * RES - 0.03, (key[1] + 1) * RES + 0.03, (jb + 1) * RES + 0.03))
            open_runs = cur
        for key, (ja, jb) in open_runs.items():
            isl.append((key[0] * RES - 0.03, ja * RES - 0.03, (key[1] + 1) * RES + 0.03, (jb + 1) * RES + 0.03))
    return isl

# ---------------------------------------------------------------- Text -> Polygone
_text_cache = {}
def text_polys(s, x, y, size, anchor='c', rot=0):
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    fp = FontProperties(family='DejaVu Sans', weight='bold')
    tp = TextPath((0, 0), s, size=size, prop=fp)
    polys = tp.to_polygons(closed_only=True)
    if not polys:
        return [], []
    allp = np.vstack(polys)
    xmin, xmax = allp[:, 0].min(), allp[:, 0].max()
    # vertikal an Kapitälchen ausrichten
    capH = size * 0.73
    if anchor == 'c':
        ox, oy = -(xmin + xmax) / 2, -capH / 2
    elif anchor == 'l':
        ox, oy = -xmin, -capH / 2
    else:
        ox, oy = -xmax, -capH / 2
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    out = []
    for p in polys:
        q = p + [ox, oy]
        qq = np.c_[q[:, 0] * c - q[:, 1] * sn + x, q[:, 0] * sn + q[:, 1] * c + y]
        out.append(qq)
    # Löcher klassifizieren
    from matplotlib.path import Path
    outer, holes = [], []
    for i, p in enumerate(out):
        inside = False
        for k, q in enumerate(out):
            if k == i: continue
            if Path(q).contains_point(p[0]) and abs(_area(q)) > abs(_area(p)):
                inside = not inside
        (holes if inside else outer).append(p)
    return outer, holes

def _area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * (np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))

# ---------------------------------------------------------------- Gerber
class Gerber:
    def __init__(self, name, func):
        self.lines = ['G04 Relaisbox UPA – %s*' % name,
                      '%TF.GenerationSoftware,Claude,relaisbox_cam,1.0*%',
                      '%%TF.FileFunction,%s*%%' % func,
                      '%FSLAX46Y46*%', '%MOMM*%', 'G01*']
        self.ap = {}
        self.body = []
        self.cur = None

    @staticmethod
    def c(v):
        return int(round(v * 1e6))

    def aperture(self, kind, a, b=None):
        key = (kind, round(a, 4), None if b is None else round(b, 4))
        if key not in self.ap:
            code = 10 + len(self.ap)
            self.ap[key] = code
        code = self.ap[key]
        if self.cur != code:
            self.body.append('D%d*' % code)
            self.cur = code

    def pol(self, dark):
        self.body.append('%LPD*%' if dark else '%LPC*%')

    def flash_c(self, x, y, d):
        self.aperture('C', d)
        self.body.append('X%dY%dD03*' % (self.c(x), self.c(y)))

    def flash_r(self, x, y, w, h):
        self.aperture('R', w, h)
        self.body.append('X%dY%dD03*' % (self.c(x), self.c(y)))

    def line(self, pts, w):
        self.aperture('C', w)
        self.body.append('X%dY%dD02*' % (self.c(pts[0][0]), self.c(pts[0][1])))
        for (x, y) in pts[1:]:
            self.body.append('X%dY%dD01*' % (self.c(x), self.c(y)))

    def region(self, pts):
        self.body.append('G36*')
        self.body.append('X%dY%dD02*' % (self.c(pts[0][0]), self.c(pts[0][1])))
        for (x, y) in pts[1:]:
            self.body.append('X%dY%dD01*' % (self.c(x), self.c(y)))
        self.body.append('X%dY%dD01*' % (self.c(pts[0][0]), self.c(pts[0][1])))
        self.body.append('G37*')

    def rect_region(self, x0, y0, x1, y1):
        self.region([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

    def text(self):
        out = list(self.lines)
        for (kind, a, b), code in sorted(self.ap.items(), key=lambda kv: kv[1]):
            if kind == 'C':
                out.append('%%ADD%dC,%.4f*%%' % (code, a))
            else:
                out.append('%%ADD%dR,%.4fX%.4f*%%' % (code, a, b))
        out += self.body
        out.append('M02*')
        return '\n'.join(out) + '\n'

def g_feature(g, f, grow=0.0):
    kind, o, net = f
    if kind == 'pad':
        if o['shape'] == 'R':
            g.flash_r(o['x'], o['y'], o['w'] + 2 * grow, o['h'] + 2 * grow)
        else:
            g.flash_c(o['x'], o['y'], o['w'] + 2 * grow)
    elif kind == 'via':
        g.flash_c(o['x'], o['y'], o['d'] + 2 * grow)
    else:
        g.line(o['pts'], o['w'] + 2 * grow)

def gerber_copper(d, layer, islands):
    g = Gerber('Kupfer ' + ('oben' if layer == 'T' else 'unten'),
               'Copper,L1,Top' if layer == 'T' else 'Copper,L2,Bot')
    g.pol(True)
    for z in d.zones:
        if z['layer'] == layer:
            g.rect_region(*z['rect'])
    g.pol(False)
    for f in features(d, layer):
        if f[2] not in ZONE_NETS:
            g_feature(g, f, CLR_POUR)
    for r in islands:
        g.rect_region(*r)
    g.pol(True)
    for f in features(d, layer):
        g_feature(g, f)
    return g.text()

def gerber_mask(d, layer):
    g = Gerber('Lötstopp ' + ('oben' if layer == 'T' else 'unten'),
               'Soldermask,Top' if layer == 'T' else 'Soldermask,Bot')
    g.pol(True)
    for p in d.pads:
        g_feature(g, ('pad', p, p['net']), 0.05)
    return g.text()

def gerber_silk(d):
    g = Gerber('Bestückungsdruck oben', 'Legend,Top')
    g.pol(True)
    for it in d.silk:
        if it[0] == 'line':
            g.line(it[2], max(it[1], 0.15))
        elif it[0] == 'circle':
            _, x, y, r, w = it
            n = 36
            pts = [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
            g.line(pts, max(w, 0.15))
    for it in d.silk:
        if it[0] == 'text':
            _, x, y, size, s, anchor, rot = it
            if not s: continue
            outer, holes = text_polys(s, x, y, size, anchor, rot)
            g.pol(True)
            for p in outer:
                g.region([tuple(v) for v in p])
            if holes:
                g.pol(False)
                for p in holes:
                    g.region([tuple(v) for v in p])
    g.pol(True)
    return g.text()

def gerber_outline():
    g = Gerber('Platinenumriss', 'Profile,NP')
    g.line([(0, 0), (W, 0), (W, H), (0, H), (0, 0)], 0.1)
    return g.text()

def excellon(d):
    holes = [(p['x'], p['y'], p['drill']) for p in d.pads] + [(v['x'], v['y'], v['drill']) for v in d.vias]
    sizes = sorted(set(h[2] for h in holes))
    out = ['M48', '; Relaisbox UPA – Bohrungen durchkontaktiert (PTH)', 'METRIC,TZ', 'FMAT,2']
    for i, s in enumerate(sizes):
        out.append('T%dC%.3f' % (i + 1, s))
    out += ['%', 'G90', 'G05']
    for i, s in enumerate(sizes):
        out.append('T%d' % (i + 1))
        for (x, y, dd) in holes:
            if dd == s:
                out.append('X%.3fY%.3f' % (x, y))
    out.append('M30')
    return '\n'.join(out) + '\n', holes

# ---------------------------------------------------------------- Gerber-Leser (Prüfung)
def render_gerber(text):
    import re
    from matplotlib.path import Path
    m = np.zeros((NY, NX), bool)
    aps = {}
    for mm in re.finditer(r'%ADD(\d+)([CR]),([\d.]+)(?:X([\d.]+))?\*%', text):
        aps[int(mm.group(1))] = (mm.group(2), float(mm.group(3)), float(mm.group(4)) if mm.group(4) else None)
    dark = True; cur = None; x = y = 0.0; inreg = False; reg = []
    for raw in text.split('\n'):
        ln = raw.strip()
        if not ln or ln.startswith('G04') or ln.startswith('%TF') or ln.startswith('%FS') or ln.startswith('%MO') or ln.startswith('%ADD'):
            continue
        if ln == '%LPD*%': dark = True; continue
        if ln == '%LPC*%': dark = False; continue
        if ln == 'G36*': inreg = True; reg = []; continue
        if ln == 'G37*':
            inreg = False
            poly = np.array(reg)
            x0, y0 = poly.min(0); x1, y1 = poly.max(0)
            i0, i1, j0, j1 = _bbox(x0, y0, x1, y1)
            X, Y = _grid(i0, i1, j0, j1)
            sel = Path(poly).contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape)
            m[j0:j1, i0:i1][sel] = dark
            continue
        mm = re.match(r'^D(\d+)\*$', ln)
        if mm:
            cur = int(mm.group(1)); continue
        mm = re.match(r'^X(-?\d+)Y(-?\d+)D0([123])\*$', ln)
        if mm:
            nx, ny, op = int(mm.group(1)) / 1e6, int(mm.group(2)) / 1e6, int(mm.group(3))
            if inreg:
                reg.append((nx, ny))
            elif op == 3:
                k, a, b = aps[cur]
                if k == 'C': r_circle(m, nx, ny, a / 2, dark)
                else: r_rect(m, nx - a / 2, ny - b / 2, nx + a / 2, ny + b / 2, dark)
            elif op == 1:
                k, a, b = aps[cur]
                r_seg(m, (x, y), (nx, ny), a / 2, dark)
            x, y = nx, ny
            continue
    return m

def verify(d, gtop, gbot, holes, min_clear=0.2):
    rep = []
    cu = {'T': render_gerber(gtop), 'B': render_gerber(gbot)}
    labs = {}
    for L in ('T', 'B'):
        labs[L] = ndimage.label(cu[L])
    # Union-Find über Lagen per Bohrung
    parent = {}
    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb: parent[ra] = rb
    def node(L, x, y):
        j, i = int(y / RES), int(x / RES)
        k = labs[L][0][j, i]
        return (L, int(k))
    for (x, y, dd) in holes:
        a, b = node('T', x, y), node('B', x, y)
        if a[1] == 0 or b[1] == 0:
            rep.append('Bohrung ohne Kupfer bei %.2f/%.2f' % (x, y))
            continue
        union(a, b)
    # Spuren-Endpunkte als zusätzliche Netzpunkte
    netnodes = {}
    for p in d.pads:
        netnodes.setdefault(p['net'], []).append((('%s.%s' % (p['ref'], p['pin'])), node('T', p['x'], p['y'])))
    for t in d.tracks:
        netnodes.setdefault(t['net'], []).append(('Bahn', node(t['layer'], *t['pts'][0])))
    for v in d.vias:
        netnodes.setdefault(v['net'], []).append(('Via', node('T', v['x'], v['y'])))
    roots = {}
    for net, lst in netnodes.items():
        rs = set(find(n) for _, n in lst if n[1] != 0)
        if len(rs) != 1:
            rep.append('UNTERBRECHUNG Netz %s: %d Teile' % (net, len(rs)))
        for r in rs:
            if r in roots and roots[r] != net:
                rep.append('KURZSCHLUSS %s <-> %s' % (roots[r], net))
            roots[r] = net
    # Inseln (Kupfer ohne Netzbezug)
    for L in ('T', 'B'):
        lab, n = labs[L]
        for k in range(1, n + 1):
            if find((L, k)) not in roots:
                sz = (lab == k).sum() * RES * RES
                rep.append('Insel %s Label %d, %.2f mm²' % (L, k, sz))
    # Abstandsprüfung (Netz-übergreifend)
    minfound = {}
    for L in ('T', 'B'):
        lab, n = labs[L]
        setid = np.zeros(n + 1, np.int32)
        idmap = {}
        for k in range(1, n + 1):
            r = find((L, k))
            setid[k] = idmap.setdefault(r, len(idmap) + 1)
        sid = setid[lab]
        dist, (ji, ii) = ndimage.distance_transform_edt(~cu[L], return_indices=True)
        near = sid[ji, ii]
        half = min_clear / 2 / RES
        bad = 0; worst = 99
        for sh in ((0, 1), (1, 0)):
            a = near[:-sh[0] or None, :-sh[1] or None] if sh != (0, 0) else near
            b = near[sh[0]:, sh[1]:]
            da = dist[:-sh[0] or None, :-sh[1] or None]
            db = dist[sh[0]:, sh[1]:]
            diff = (a != b) & (a > 0) & (b > 0)
            gap = (da + db + 1) * RES
            if diff.any():
                g = gap[diff]
                worst = min(worst, g.min())
                bad += int((g < min_clear).sum())
        minfound[L] = worst
        if bad:
            rep.append('ABSTAND < %.2f mm auf %s: %d Stellen (min %.3f mm)' % (min_clear, L, bad, worst))
    return rep, cu, minfound

def prune_vias(d):
    """Stitching-Vias entfernen, die nur abgeschlossene Taschen verbinden."""
    labs = {}
    for L in ('T', 'B'):
        cu, _ = copper_model(d, L)
        labs[L] = ndimage.label(cu)[0]
    parent = {}
    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    def nd(L, x, y):
        return (L, int(labs[L][int(y / RES), int(x / RES)]))
    for p in d.pads:
        a, b = find(nd('T', p['x'], p['y'])), find(nd('B', p['x'], p['y']))
        if a != b: parent[a] = b
    for v in d.vias:
        a, b = find(nd('T', v['x'], v['y'])), find(nd('B', v['x'], v['y']))
        if a != b: parent[a] = b
    good = {}
    for p in d.pads:
        if p['net'] in ZONE_NETS:
            good.setdefault(p['net'], set()).add(find(nd('T', p['x'], p['y'])))
    keep = []
    for v in d.vias:
        r = find(nd('T', v['x'], v['y']))
        if v['net'] not in ZONE_NETS or r in good.get(v['net'], ()):
            keep.append(v)
    removed = len(d.vias) - len(keep)
    d.vias = keep
    return removed

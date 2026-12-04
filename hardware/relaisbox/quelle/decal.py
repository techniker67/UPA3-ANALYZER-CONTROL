# -*- coding: utf-8 -*-
"""Decal-Vorlage (Wasserschiebefolie, Farblaser) 1:1, A4 hoch: Front + Rück, je zweimal."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
from panels import FRONT, REAR, PW, PH

INK = '#1a1a1a'
ACC = '#2E5A88'
PT = 1 / 0.3528          # mm -> pt

def fs(cap_mm):           # Schriftgröße aus Versalhöhe
    return cap_mm / 0.72 * PT

def t(ax, x, y, s, cap=1.6, w='bold', col=INK, ha='center', va='center', rot=0):
    ax.text(x, y, s, fontsize=fs(cap), weight=w, color=col, ha=ha, va=va, rotation=rot,
            family='DejaVu Sans')

LED_TXT = {'K1': 'IN', 'K3': 'OUT', 'K5': 'LEER', 'K7': '4 Ω', '12V': '12 V',
           'K2': 'IN', 'K4': 'OUT', 'K6': 'LEER', 'K8': '4 Ω'}

def holes(ax, cx, cy, items):
    for (kind, typ, x, y, lab, col, dr, fl) in items:
        if typ == 'usb':
            ax.add_patch(Rectangle((cx + x - 5, cy + y - 2), 10, 4, fill=False, lw=0.25, ec='#9a9a9a'))
            continue
        if dr:
            ax.add_patch(Circle((cx + x, cy + y), dr / 2, fill=False, lw=0.25, ec='#9a9a9a'))

def frame(ax, cx, cy):
    # Schnittkante (gestrichelt) + Passkreuze außerhalb
    ax.add_patch(Rectangle((cx - PW / 2, cy - PH / 2), PW, PH, fill=False, lw=0.3, ec='#b0b0b0', ls=(0, (2, 2))))
    for sx in (-1, 1):
        for sy in (-1, 1):
            X, Y = cx + sx * (PW / 2 + 3), cy + sy * (PH / 2 + 3)
            ax.plot([X - 1.5, X + 1.5], [Y, Y], color='#888', lw=0.3)
            ax.plot([X, X], [Y - 1.5, Y + 1.5], color='#888', lw=0.3)
    ax.plot([cx - PW / 2 - 5, cx - PW / 2 - 1], [cy, cy], color='#888', lw=0.3)
    ax.plot([cx + PW / 2 + 1, cx + PW / 2 + 5], [cy, cy], color='#888', lw=0.3)
    ax.plot([cx, cx], [cy + PH / 2 + 1, cy + PH / 2 + 5], color='#888', lw=0.3)
    ax.plot([cx, cx], [cy - PH / 2 - 5, cy - PH / 2 - 1], color='#888', lw=0.3)

def bracket(ax, x0, x1, y, label, up=True):
    d = 1.2 if up else -1.2
    ax.plot([x0, x0, x1, x1], [y - d, y, y, y - d], color=ACC, lw=0.45)
    t(ax, (x0 + x1) / 2, y + (1.4 if up else -1.4), label, 1.35, col=ACC)

def front(ax, cx, cy):
    frame(ax, cx, cy); holes(ax, cx, cy, FRONT)
    for (kind, typ, x, y, lab, col, dr, fl) in FRONT:
        X, Y = cx + x, cy + y
        if typ == 'led':
            t(ax, X, Y + 6.0, LED_TXT[lab], 1.3, w='bold')
            ax.add_patch(Circle((X, Y - 5.0), 0.55, color=col, lw=0))
        elif typ == 'rca':
            t(ax, X, Y + 7.6, lab.replace('DUT ', '').replace(' L', '').replace(' R', ''), 1.45)
        elif typ == 'bnc':
            t(ax, X, Y - 10.2, 'MESSABGRIFF ' + lab.split(' ')[2], 1.2)
        elif typ == 'ban':
            t(ax, X, Y - 8.4, lab.split(' ')[1], 1.9)
    # Gruppen
    bracket(ax, cx - 72, cx - 46, cy + 19.2, 'PRÜFLING L')
    bracket(ax, cx + 46, cx + 72, cy + 19.2, 'PRÜFLING R')
    bracket(ax, cx - 67, cx - 38, cy - 21.3, 'ENDSTUFE L', up=False)
    bracket(ax, cx + 38, cx + 67, cy - 21.3, 'ENDSTUFE R', up=False)
    bracket(ax, cx - 37, cx - 5.5, cy + 18.6, 'KANAL L')
    bracket(ax, cx + 5.5, cx + 37, cy + 18.6, 'KANAL R')
    t(ax, cx, cy - 2.6, 'RELAISBOX', 2.4, col=ACC)
    t(ax, cx, cy - 6.0, 'UPA-ANALYZER-CONTROL', 1.25, w='normal', col=ACC)
    # Kleingedrucktes
    t(ax, cx, cy - 22.6, 'VINTAGE AUDIO REPAIR MAGDEBURG', 0.9, w='normal', col='#555')

def rear(ax, cx, cy):
    frame(ax, cx, cy); holes(ax, cx, cy, REAR)
    for (kind, typ, x, y, lab, col, dr, fl) in REAR:
        X, Y = cx + x, cy + y
        up = y > 0
        if typ == 'ban':
            name = lab.split(' ')
            txt = ' '.join(name[:-1]) if len(name) > 1 else lab
            t(ax, X, Y + (7.8 if up else -7.8), txt, 1.6)
        elif typ == 'bnc':
            t(ax, X, Y + (10.0 if up else -10.0), lab.replace('UPA ', ''), 1.55)
        elif typ == 'usb':
            t(ax, X, Y + 7.6, 'USB  (PC)', 1.5)
        elif typ == 'dc':
            t(ax, X, Y + 9.6, '12 V DC', 1.6)
            t(ax, X, Y - 9.6, '+ innen  2,1 mm', 1.05, w='normal')
        elif typ == 'lug':
            t(ax, X, Y - 4.8, 'AGND', 1.2)
    # Gruppen
    t(ax, cx - 56, cy + 22.0, 'LASTWIDERSTÄNDE', 1.35, col=ACC)
    t(ax, cx - 77.5, cy + 8, 'L', 2.2, col=ACC)
    t(ax, cx - 77.5, cy - 11, 'R', 2.2, col=ACC)
    t(ax, cx + 58, cy + 22.0, 'R&S UPA', 1.35, col=ACC)
    t(ax, cx + 58, cy - 1.4, 'L        R', 1.6, col=ACC)
    t(ax, cx - 3, cy - 18.5, 'RÜCK L/R NIE VERBINDEN', 0.95, w='normal', col='#555')
    t(ax, cx - 3, cy - 21.0, 'AMP − ≠ MASSE (BRÜCKE!)', 0.95, w='normal', col='#555')

def sheet(fn):
    fig = plt.figure(figsize=(210 / 25.4, 297 / 25.4), dpi=600)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(0, 297); ax.axis('off')
    ax.text(10, 290, 'Decal-Vorlage Relaisbox UPA · 1:1 · Front + Rück (je 2×)', fontsize=9, weight='bold')
    ax.text(10, 285.5, 'Drucken: 100 % / tatsächliche Größe, NICHT gespiegelt, Farbe, höchste Qualität. '
            'Prüfmaß rechts unten = 100 mm.', fontsize=6)
    ax.text(10, 282.2, 'Graue Kreise = Bohrungen (verschwinden unter Mutter/Flansch). Gestrichelt = Plattenkante. '
            'Erst bohren, dann Decal, dann Klarlack.', fontsize=6)
    cx = 105
    for i, (fn_, cy) in enumerate(((front, 245), (rear, 182), (front, 119), (rear, 56))):
        fn_(ax, cx, cy)
        ax.text(cx - PW / 2, cy + PH / 2 + 6.2, 'FRONT (von außen)' if fn_ is front else 'RÜCKSEITE (von außen)',
                fontsize=5.5, color='#888')
    ax.plot([100, 200], [12, 12], 'k', lw=0.5)
    for xx in (100, 200): ax.plot([xx, xx], [10.5, 13.5], 'k', lw=0.5)
    ax.text(150, 14.5, 'Prüfmaß 100 mm', fontsize=6, ha='center')
    fig.savefig(fn, dpi=600)
    plt.close(fig)

if __name__ == '__main__':
    sheet('out/Decal_Relaisbox_A4_1zu1.pdf')
    sheet('out/Decal_Relaisbox_A4_1zu1.png')

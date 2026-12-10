"""Bestückungsplan Relaisbox v1 (Var. A) – A4 quer, Platine 1:1, Etappen farbig."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import cam
from design import Design, W, H

MM = 1 / 25.4
PW, PH = 297, 210

ETAPPEN = [
    ('1', 'Versorgung', '#d62728', ['X1', 'F1', 'D1', 'C1', 'C2', 'C3', 'R17', 'R18'], [
        'X1  Schraubklemme 5,08 – eckiges Pad = +12 V',
        'F1  Polyfuse RXEF050',
        'D1  1N5819 – Ring (Kathode) aufs eckige Pad',
        'C2  100 µF/25 V – Plus aufs eckige Pad',
        'C1, C3  100 nF (RM 5,08)',
        'R17 33 kΩ · R18 10 kΩ',
        'Test: 12 V an X1 → R17/R18-Abgriff ≈ 2,8 V',
        '      verpolt: kein Strom'],
    ),
    ('2', 'Treiber + LEDs', '#1f77b4', ['U1', 'RN1', 'R9', 'R10', 'R11', 'R12', 'R13', 'R14', 'R15', 'R16', 'R19', 'J4'], [
        'U1  Fassung DIP-18 (Kerbe wie Aufdruck), dann ULN2803A',
        'RN1 8×10 kΩ – Punkt (Pin 1) aufs eckige Pad',
        'R9–R16, R19  4,7 kΩ',
        'J4  Stiftleiste 1×10 (LED-Kabel Frontplatte)',
        'Test: ULN-Eingang über 1 kΩ an 3,3 V → LED an'],
    ),
    ('3', 'Signalrelais', '#9467bd', ['K1', 'K2', 'K3', 'K4'], [
        'K1–K4  Omron G6K-2P-Y 12 V',
        'Spulenseite (3,2 mm) zum ULN, PLUS aufs eckige Pad',
        'Test: je Relais anziehen, COM 3→NO 4 Durchgang'],
    ),
    ('4', 'Lastteil', '#ff7f0e', ['K5', 'K6', 'K7', 'K8', 'XL5', 'XL6', 'XR5', 'XR6'], [
        'K5–K8  Finder 40.52.9.012 – A1 aufs eckige Pad',
        '(K7/K8 optional, sonst Brücke COM→NC)',
        'XL5, XL6, XR5, XR6  Schraubklemmen 5,08',
        'Test: 12 V, je Relais Durchgang 11→14'],
    ),
    ('5', 'Steuerung', '#2ca02c', ['J1', 'J3', 'J3A'], [
        'J1 + EINE J3-Reihe: Buchsenleiste 1×22',
        'J3 außen = 25,4 mm · J3A innen = 22,86 mm',
        '→ vorher am DevKit messen!',
        'DevKit: Antenne vorn, USB hinten'],
    ),
    ('6', 'Verdrahtung', '#7f7f7f', ['XL1', 'XL2', 'XL3', 'XL4', 'XR1', 'XR2', 'XR3', 'XR4', 'MH1'], [
        'Koax RG174 an S/G (G = Schirm, nur hier anlöten)',
        'MH1  Lötöse M3 = einziger AGND→Gehäuse',
        'AGND ↔ DGND vorher messen: OL'],
    ),
]
STAGE = {r: e for e in ETAPPEN for r in e[3]}


def board(ax, d, isl):
    cu, _ = cam.copper_model(d, 'T', isl['T'])
    img = np.ones(cu.shape + (4,))
    img[..., 3] = 0
    img[cu] = (0.87, 0.87, 0.87, 1)
    ax.imshow(img, origin='lower', extent=(0, W, 0, H), interpolation='nearest')
    for p in d.pads:
        col = STAGE.get(p['ref'], ('', '', '#000000'))[2]
        r = (p.get('d') or max(p.get('w') or 1.6, p.get('h') or 1.6)) / 2
        if p['shape'] == 'R':
            w, h = p.get('w') or 2 * r, p.get('h') or 2 * r
            ax.add_patch(Rectangle((p['x'] - w / 2, p['y'] - h / 2), w, h, color=col, lw=0))
        else:
            ax.add_patch(Circle((p['x'], p['y']), r, color=col, lw=0))
        ax.add_patch(Circle((p['x'], p['y']), p['drill'] / 2, color='white', lw=0))
    for v in d.vias:
        ax.add_patch(Circle((v['x'], v['y']), v['drill'] / 2, color='#999999', lw=0))
    for it in d.silk:
        if it[0] == 'line':
            xs, ys = zip(*it[2])
            ax.plot(xs, ys, color='black', lw=0.5)
        elif it[0] == 'text' and it[4]:
            _, x, y, s, txt, a, rot = it
            ax.text(x, y, txt, fontsize=s * 3.6, ha={'c': 'center', 'l': 'left', 'r': 'right'}[a],
                    va='center', rotation=rot, color='black')
    ax.plot([0, W, W, 0, 0], [0, 0, H, H, 0], 'k-', lw=0.8)
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect('equal'); ax.axis('off')


def page(fn_pdf, fn_png):
    d = Design('A')
    cam.add_stitching(d); cam.prune_vias(d)
    isl = {L: cam.find_islands(d, L) for L in ('T', 'B')}
    fig = plt.figure(figsize=(PW * MM, PH * MM))
    x0, y0 = 8, (PH - H) / 2 + 4
    ax = fig.add_axes([x0 / PW, y0 / PH, W / PW, H / PH])
    board(ax, d, isl)
    fig.text(x0 / PW, (y0 + H + 6) / PH, 'Bestückungsplan Relaisbox UPA v1 · Variante A · Maßstab 1:1 (ohne Skalierung drucken)',
             fontsize=10, weight='bold')
    fig.text(x0 / PW, (y0 - 5) / PH, 'Unten = Frontseite (Prüfling) · 100-mm-Kontrolle:', fontsize=7)
    fig.add_artist(plt.Line2D([(x0 + 62) / PW, (x0 + 162) / PW], [(y0 - 5) / PH] * 2, color='k', lw=1))
    tx, ty = x0 + W + 8, y0 + H
    for nr, name, col, refs, lines in ETAPPEN:
        fig.add_artist(Rectangle((tx / PW, (ty - 3.2) / PH), 4 / PW, 4 / PH, color=col, transform=fig.transFigure))
        fig.text((tx + 6) / PW, (ty - 1.2) / PH, f'Etappe {nr}: {name}', fontsize=8.5, weight='bold', va='center')
        ty -= 5.5
        for ln in lines:
            fig.text((tx + 6) / PW, ty / PH, ln, fontsize=6.6, va='center')
            ty -= 3.7
        ty -= 2.5
    fig.text(tx / PW, (ty - 1) / PH, 'Nach jeder Etappe messen, erst dann weiter.\nEckiges Pad = Pin 1 / Plus / A1.',
             fontsize=7, style='italic', va='top')
    fig.savefig(fn_pdf)
    fig.savefig(fn_png, dpi=200)
    plt.close(fig)


if __name__ == '__main__':
    page('out/Bestueckungsplan_Relaisbox_A4_1zu1.pdf', 'out/Bestueckungsplan_Relaisbox_A4_1zu1.png')

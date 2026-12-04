# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle

BLUE, RED, BLK, BL4, ORG, GRY = '#2E5A88', '#C0504D', '#222222', '#2f6fd6', '#D9822B', '#777777'

fig = plt.figure(figsize=(17, 11), dpi=150)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 340); ax.set_ylim(0, 220); ax.axis('off')

def box(x, y, w, h, title, sub='', ec='#1d2b3a', fc='#f6f7f9', ts=11):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.6,rounding_size=2.5', ec=ec, fc=fc, lw=1.6))
    ax.text(x + w / 2, y + h - 4, title, ha='center', va='top', fontsize=ts, weight='bold', color=ec)
    if sub:
        ax.text(x + w / 2, y + h - 9.5, sub, ha='center', va='top', fontsize=7.5, color='#555')

def jack(x, y, kind, col, label, side='r', fs=7):
    if kind == 'bnc':
        ax.add_patch(Circle((x, y), 2.6, fc='white', ec=BLUE, lw=1.6)); ax.add_patch(Circle((x, y), 0.9, fc=BLUE))
    elif kind == 'rca':
        ax.add_patch(Circle((x, y), 2.4, fc=col, ec='#c9a24a', lw=1.6)); ax.add_patch(Circle((x, y), 0.7, fc='#222'))
    elif kind == 'ban':
        ax.add_patch(Circle((x, y), 2.4, fc=col, ec='#999', lw=1.2)); ax.add_patch(Circle((x, y), 0.9, fc='#111'))
    elif kind == 'term':
        ax.add_patch(Rectangle((x - 2, y - 2), 4, 4, fc=col, ec='#555', lw=1))
    elif kind == 'usb':
        ax.add_patch(Rectangle((x - 3, y - 1.5), 6, 3, fc='#333', ec='#111'))
    elif kind == 'dc':
        ax.add_patch(Circle((x, y), 2.4, fc='#333')); ax.add_patch(Circle((x, y), 0.8, fc='#c9a24a'))
    dx = 4 if side == 'r' else -4
    ax.text(x + dx, y, label, ha='left' if side == 'r' else 'right', va='center', fontsize=fs, color='#1d2b3a')

def wire(pts, col, lw=2.2, ls='-'):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=col, lw=lw, ls=ls, solid_capstyle='round', solid_joinstyle='round', zorder=1)

ax.text(8, 213, 'Verdrahtung Messplatz: UPA · Relaisbox · Prüfling · Lastwiderstände', fontsize=16, weight='bold', color='#1d2b3a')
ax.text(8, 206.5, 'Blau = Messsignal (BNC/Cinch) · Rot/Schwarz/Blau dick = Lastweg 4 mm · gestrichelt = Messabgriff an den Klemmen · Orange = USB/12 V',
        fontsize=9, color='#555', style='italic')

# ---------------- UPA
box(8, 140, 58, 56, 'R&S UPA3', 'Anschluss c (BNC, unsymm.)', ec=BLUE, fc='#f4f7fb')
upa = {'GEN L': (60, 180), 'GEN R': (60, 170), 'IN L': (60, 158), 'IN R': (60, 148)}
for k, (x, y) in upa.items():
    jack(x, y, 'bnc', None, k, side='l')

# ---------------- PC / Netzteil (unten links)
box(8, 60, 58, 20, 'PC', 'UPA-Analyzer-Control', ec=ORG, fc='#fdf3ea', ts=10)
jack(60, 66, 'usb', None, 'USB', side='l')
box(8, 36, 58, 20, 'Steckernetzteil', 'Mean Well 12 V / 1,5 A', ec=ORG, fc='#fdf3ea', ts=10)
jack(60, 42, 'dc', None, '12 V', side='l')

# ---------------- Relaisbox
box(110, 34, 120, 162, 'RELAISBOX', 'links Rückseite · rechts Frontplatte', ec='#1d2b3a', fc='#eef3f9', ts=13)
ax.plot([116, 116], [38, 186], color='#888', lw=3)
ax.plot([224, 224], [38, 186], color='#888', lw=3)
ax.text(119, 189, 'RÜCK', fontsize=8, weight='bold', color='#666')
ax.text(221, 189, 'FRONT', fontsize=8, weight='bold', color='#666', ha='right')
rb = {'UPA GEN L': (116, 180), 'UPA GEN R': (116, 170), 'UPA IN L': (116, 158), 'UPA IN R': (116, 148)}
for k, (x, y) in rb.items():
    jack(x, y, 'bnc', None, k, side='r')
lr = {'8 Ω L': (116, 122, RED), '4 Ω L': (116, 116, BL4), 'RÜCK L': (116, 110, BLK),
      '8 Ω R': (116, 100, RED), '4 Ω R': (116, 94, BL4), 'RÜCK R': (116, 88, BLK)}
for k, (x, y, c) in lr.items():
    jack(x, y, 'ban', c, k, side='r')
jack(116, 76, 'term', '#b08a3a', 'AGND-Lötöse (einziger Gehäusepunkt)', side='r', fs=6)
jack(116, 66, 'usb', None, 'USB-C', side='r')
jack(116, 42, 'dc', None, '12 V DC', side='r')
fb = {'DUT IN L': (224, 176, 'rca', '#f2f2f2'), 'DUT IN R': (224, 166, 'rca', RED),
      'DUT OUT L': (224, 152, 'rca', '#f2f2f2'), 'DUT OUT R': (224, 142, 'rca', RED),
      'DUT OUT L (BNC)': (224, 130, 'bnc', None), 'DUT OUT R (BNC)': (224, 120, 'bnc', None),
      'AMP L+': (224, 104, 'ban', RED), 'AMP L−': (224, 97, 'ban', BLK),
      'AMP R+': (224, 84, 'ban', RED), 'AMP R−': (224, 77, 'ban', BLK)}
for k, (x, y, t, c) in fb.items():
    jack(x, y, t, c, k, side='l')
ax.text(170, 60, 'K1–K4: Generator/Analysator ↔ Loopback oder Prüfling\nK5/K6: Last an/ab · K7/K8: 8 Ω / 4 Ω\nRuhe (alle LEDs aus) = Loopback, Prüflings-\neingang kurzgeschlossen, Last 8 Ω an',
        ha='center', va='center', fontsize=7.5, color='#1d2b3a', linespacing=1.4)
ax.text(170, 44, 'innen: AMP− ↔ RÜCK je Kanal direkt verbunden', ha='center', fontsize=7, color=BLK, style='italic')

# ---------------- Prüfling
box(262, 62, 70, 134, 'Prüfling', 'Verstärker / Vorstufe / Tapedeck', ec='#1d2b3a', fc='#f7f7f7')
dut_in = {'Eingang L': (266, 176), 'Eingang R': (266, 166)}
dut_line = {'Line-Out L': (266, 152), 'Line-Out R': (266, 142)}
for k, (x, y) in {**dut_in, **dut_line}.items():
    jack(x, y, 'rca', '#f2f2f2' if k.endswith('L') else RED, k)
ax.text(297, 115, 'Lautsprecherklemmen\n(nur Endstufen)', ha='center', fontsize=7.5, weight='bold', color='#1d2b3a')
spk = {'LS L+': (266, 104), 'LS L−': (266, 97), 'LS R+': (266, 84), 'LS R−': (266, 77)}
for k, (x, y) in spk.items():
    jack(x, y, 'term', RED if '+' in k else BLK, k)

# ---------------- Lastwiderstände (Mitte links)
box(8, 82, 76, 52, 'Lastwiderstände (RX24 100 W)', '', ec=RED, fc='#faf0ef', ts=10)
def res(x, y, lab):
    ax.add_patch(Rectangle((x, y - 2.2), 18, 4.4, fc='#e6c45a', ec='#8a6d1a', lw=1, zorder=3))
    ax.text(x + 9, y, lab, ha='center', va='center', fontsize=6.5, weight='bold', zorder=4)
for lab, y in (('8 Ω L', 122), ('4 Ω L', 116), ('8 Ω R', 100), ('4 Ω R', 94)):
    res(46, y, lab)

# ---------------- Leitungen
for (a, b) in (('GEN L', 'UPA GEN L'), ('GEN R', 'UPA GEN R'), ('IN L', 'UPA IN L'), ('IN R', 'UPA IN R')):
    x1, y1 = upa[a]; x2, y2 = rb[b]
    wire([(x1 + 2.6, y1), (x2 - 2.6, y2)], BLUE, 2)
ax.text(88, 184, 'BNC-Kabel 0,5 m (4×)', fontsize=7, ha='center', color=BLUE)
wire([(63, 66), (113, 66)], ORG, 2); ax.text(88, 69, 'USB-A → (Isolator) → USB-C', fontsize=6.5, ha='center', color=ORG)
wire([(62.4, 42), (113.6, 42)], ORG, 2); ax.text(88, 45, '12 V Hohlstecker', fontsize=6.5, ha='center', color=ORG)
# Last: Widerstand rechts -> Buchse; linke Enden je Kanal verbunden -> RÜCK
wire([(64, 122), (113.6, 122)], RED, 3.2)
wire([(64, 116), (113.6, 116)], BL4, 3.2)
wire([(64, 100), (113.6, 100)], RED, 3.2)
wire([(64, 94), (113.6, 94)], BL4, 3.2)
wire([(46, 122), (40, 122), (40, 116), (46, 116)], BLK, 2.4)
wire([(40, 119), (36, 119), (36, 110), (113.6, 110)], BLK, 3.2)
wire([(46, 100), (40, 100), (40, 94), (46, 94)], BLK, 2.4)
wire([(40, 97), (36, 97), (36, 88), (113.6, 88)], BLK, 3.2)
ax.text(90, 112.6, 'RÜCK L (gemeinsam)', fontsize=6, ha='center')
ax.text(90, 90.6, 'RÜCK R (gemeinsam)', fontsize=6, ha='center')
# Cinch
for (a, b) in (('DUT IN L', 'Eingang L'), ('DUT IN R', 'Eingang R'), ('DUT OUT L', 'Line-Out L'), ('DUT OUT R', 'Line-Out R')):
    x1, y1 = fb[a][0], fb[a][1]; x2, y2 = {**dut_in, **dut_line}[b]
    wire([(x1 + 2.4, y1), (x2 - 2.4, y2)], BLUE, 2)
ax.text(243, 181, 'Cinch-Kabel', fontsize=7, ha='center', color=BLUE)
ax.text(243, 157, 'nur Line-Geräte', fontsize=6.5, ha='center', color=BLUE)
# Lastweg Front <-> LS
for (a, b, c) in (('AMP L+', 'LS L+', RED), ('AMP L−', 'LS L−', BLK), ('AMP R+', 'LS R+', RED), ('AMP R−', 'LS R−', BLK)):
    x1, y1 = fb[a][0], fb[a][1]; x2, y2 = spk[b]
    wire([(x1 + 2.4, y1), (x2 - 2, y2)], c, 3.2)
ax.text(243, 73.5, '4-mm-Leitungen + Krokoklemmen', fontsize=6.5, ha='center')
# Messabgriff
wire([(226.6, 130), (250, 130), (250, 107.5), (264, 107.5)], BLUE, 1.6, '--')
wire([(226.6, 120), (247, 120), (247, 87.5), (264, 87.5)], BLUE, 1.6, '--')
ax.text(297, 70, 'Abgriff: BNC → 2×4 mm direkt an\nden Klemmen (rot +, Schirm −),\nbei hoher Leistung P78 20:1',
        ha='center', fontsize=6.3, color=BLUE)

# ---------------- Hinweise
notes = ['Generator aus → umschalten → 50 ms → Generator an (macht die Software).',
         'RÜCK L und RÜCK R nie verbinden, AMP L− und R− nie verbinden (Brückenverstärker!).',
         'BTL-Endstufen: Abgriff nicht mit Schirm an „−“ (UPA-Eingang unsymmetrisch).',
         'Röhrenverstärker: „Röhre“ in der Software setzen → Last ab (K5/K6) gesperrt.',
         'Mit K7/K8: 8 Ω, 4 Ω und RÜCK bleiben fest gesteckt – das Relais wählt, nie beide parallel.',
         'Ohne K7/K8: nur rote 8-Ω-Buchse aktiv, für 4 Ω den blauen Stecker dort einstecken.']
ax.text(8, 30, 'Regeln', fontsize=9, weight='bold', color=RED)
for i, n in enumerate(notes):
    ax.text(8, 25.5 - i * 4.0, '• ' + n, fontsize=7, color='#222')

fig.savefig('out/Verdrahtung_Messplatz.png', dpi=150, facecolor='white')

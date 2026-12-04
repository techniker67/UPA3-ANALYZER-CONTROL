# -*- coding: utf-8 -*-
"""Bohrschablone (1:1, A4 quer) und Render für Hammond 1455T2201 Front-/Rückplatte."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, Polygon
import numpy as np

PW, PH = 165.0, 51.5          # Stirnplatte (Annahme = Außenmaß Profil)

# x/y ab Plattenmitte, Ansicht von AUSSEN
# (name, typ, x, y, label, farbe, bohr_richtwert, flansch_d)
FRONT = []
leds = [('K1', '#2f6fd6'), ('K3', '#2f6fd6'), ('K5', '#d23a3a'), ('K7', '#e8c21c'), ('12V', '#2fae4f'),
        ('K2', '#2f6fd6'), ('K4', '#2f6fd6'), ('K6', '#d23a3a'), ('K8', '#e8c21c')]
for i, (lab, col) in enumerate(leds):
    FRONT.append(('LED', 'led', -34 + 8.5 * i, 9, lab, col, 6.4, 8.0))
FRONT += [
    ('Cinch', 'rca', -66, 8, 'DUT IN L', '#f2f2f2', 9.5, 11.0),
    ('Cinch', 'rca', -52, 8, 'DUT OUT L', '#f2f2f2', 9.5, 11.0),
    ('Cinch', 'rca', 52, 8, 'DUT OUT R', '#d23a3a', 9.5, 11.0),
    ('Cinch', 'rca', 66, 8, 'DUT IN R', '#d23a3a', 9.5, 11.0),
    ('4 mm', 'ban', -62, -11, 'AMP L+', '#d23a3a', 8.2, 12.0),
    ('4 mm', 'ban', -43, -11, 'AMP L−', '#222222', 8.2, 12.0),
    ('BNC', 'bnc', -21, -11, 'DUT OUT L (P78)', '#222222', 12.7, 16.0),
    ('BNC', 'bnc', 21, -11, 'DUT OUT R (P78)', '#222222', 12.7, 16.0),
    ('4 mm', 'ban', 43, -11, 'AMP R+', '#d23a3a', 8.2, 12.0),
    ('4 mm', 'ban', 62, -11, 'AMP R−', '#222222', 8.2, 12.0),
]
REAR = [
    ('4 mm', 'ban', -70, 8, '8 Ω L', '#d23a3a', 8.2, 12.0),
    ('4 mm', 'ban', -56, 8, '4 Ω L', '#2f6fd6', 8.2, 12.0),
    ('4 mm', 'ban', -42, 8, 'RÜCK L', '#222222', 8.2, 12.0),
    ('4 mm', 'ban', -70, -11, '8 Ω R', '#d23a3a', 8.2, 12.0),
    ('4 mm', 'ban', -56, -11, '4 Ω R', '#2f6fd6', 8.2, 12.0),
    ('4 mm', 'ban', -42, -11, 'RÜCK R', '#222222', 8.2, 12.0),
    ('USB-C', 'usb', -18, 6, 'USB', '#333333', None, None),
    ('DC', 'dc', 8, 6, '12 V DC', '#333333', 11.0, 14.0),
    ('M3', 'lug', 24, -12, 'AGND', '#b08a3a', 3.2, 7.0),
    ('BNC', 'bnc', 48, 8, 'UPA GEN L', '#222222', 12.7, 16.0),
    ('BNC', 'bnc', 48, -11, 'UPA IN L', '#222222', 12.7, 16.0),
    ('BNC', 'bnc', 68, 8, 'UPA GEN R', '#222222', 12.7, 16.0),
    ('BNC', 'bnc', 68, -11, 'UPA IN R', '#222222', 12.7, 16.0),
]

# ------------------------------------------------------------------ Bohrschablone
def template(fn):
    fig = plt.figure(figsize=(297 / 25.4, 210 / 25.4), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 297); ax.set_ylim(0, 210); ax.axis('off')
    ax.text(10, 202, 'Bohrschablone Relaisbox UPA – Hammond 1455T2201 Stirnplatten (1:1)', fontsize=12, weight='bold')
    ax.text(10, 196.5, 'Drucken mit 100 % / „Tatsächliche Größe“. Prüfmaß unten muss 100,0 mm messen. Ansicht jeweils von AUSSEN.',
            fontsize=7.5)
    ax.text(10, 192.5, 'Kreuz = Körnerpunkt. Erst 3 mm vorbohren, dann Stufenbohrer auf den am Bauteil gemessenen Durchmesser. '
            'Ø-Angaben sind Richtwerte!', fontsize=7.5, color='#b00000')

    def panel(cx, cy, items, title):
        ax.add_patch(Rectangle((cx - PW / 2, cy - PH / 2), PW, PH, fill=False, lw=0.6))
        ax.plot([cx - PW / 2 - 4, cx + PW / 2 + 4], [cy, cy], color='#999', lw=0.3, ls='-.')
        ax.plot([cx, cx], [cy - PH / 2 - 4, cy + PH / 2 + 4], color='#999', lw=0.3, ls='-.')
        ax.text(cx - PW / 2, cy + PH / 2 + 2.5, title, fontsize=8.5, weight='bold')
        ax.text(cx + PW / 2, cy + PH / 2 + 2.5, 'Außenmaß %.1f × %.1f mm (nachmessen, Schablone an Mittellinien ausrichten)' % (PW, PH),
                fontsize=5.5, ha='right')
        for (kind, t, x, y, lab, col, dr, fl) in items:
            X, Y = cx + x, cy + y
            if t == 'usb':
                ax.add_patch(Rectangle((X - 5, Y - 2), 10, 4, fill=False, lw=0.5))
                for dx in (-12, 12):
                    ax.plot([X + dx - 1.5, X + dx + 1.5], [Y, Y], 'k', lw=0.4)
                    ax.plot([X + dx, X + dx], [Y - 1.5, Y + 1.5], 'k', lw=0.4)
                ax.add_patch(Rectangle((X - 16, Y - 5), 32, 10, fill=False, lw=0.3, ls='--', ec='#888'))
                ax.text(X, Y - 7.5, 'USB-C: Ausschnitt + 2×M3\nMaße vom Einbaukabel', fontsize=4.6, ha='center', va='top')
                continue
            if fl:
                ax.add_patch(Circle((X, Y), fl / 2, fill=False, lw=0.3, ls='--', ec='#888'))
            if dr:
                ax.add_patch(Circle((X, Y), dr / 2, fill=False, lw=0.5))
            ax.plot([X - 2, X + 2], [Y, Y], 'k', lw=0.4)
            ax.plot([X, X], [Y - 2, Y + 2], 'k', lw=0.4)
            up = 1 if y > 0 else -1
            ty = Y + up * ((fl or 8) / 2 + 1.2)
            ax.text(X, ty, lab, fontsize=4.6, ha='center', va='bottom' if up > 0 else 'top')
            ax.text(X, ty + up * 2.6, '%s Ø≈%.1f' % (kind, dr), fontsize=3.8, ha='center',
                    va='bottom' if up > 0 else 'top', color='#555')
        # Bemaßung: x-Positionen
        xs = sorted(set(round(it[2], 1) for it in items))
        for xv in xs:
            ax.text(cx + xv, cy - PH / 2 - 2.2, '%+g' % xv, fontsize=3.6, ha='center', va='top', color='#333')
        ys = sorted(set(round(it[3], 1) for it in items))
        for yv in ys:
            ax.text(cx + PW / 2 + 1.5, cy + yv, '%+g' % yv, fontsize=3.6, va='center', color='#333')

    panel(148.5, 152, FRONT, 'FRONTPLATTE (Prüfling)')
    panel(148.5, 78, REAR, 'RÜCKPLATTE (UPA / Last / Versorgung)')
    ax.text(148.5 - PW / 2, 152 - PH / 2 - 6.5, 'Zahlen am Rand: Lochmitte in mm ab Plattenmitte (x waagerecht, y senkrecht).',
            fontsize=4.8)
    # Prüfmaß
    ax.plot([20, 120], [22, 22], 'k', lw=0.8)
    for xx in (20, 120): ax.plot([xx, xx], [20, 24], 'k', lw=0.8)
    ax.text(70, 25, 'Prüfmaß 100,0 mm', fontsize=7, ha='center')
    ax.text(140, 26, 'Richtwerte Bohrung (am Bauteil prüfen):', fontsize=6.5, weight='bold')
    rows = ['LED-Fassung 5 mm Snap-In (TRU TC-10874496): Ø 6,4 lt. Datenblatt prüfen',
            'Cinch REAN NYS367: Ø ≈ 9,5 (max. 3 mm Platte)',
            'BNC Telegärtner J01001A1222, isoliert: Ø ≈ 12,7 mit Isolierscheibe',
            '4-mm-Buchse vollisoliert (eBay): Gewinde messen, ≈ 8,2',
            'Hohlbuchse Lumberg NEB/J 21 R: Ø lt. Bauteil (≈ 11)',
            'AGND-Lötöse: M3, Ø 3,2 – Eloxal innen blank kratzen']
    for i, r in enumerate(rows):
        ax.text(140, 21.5 - i * 3.2, '• ' + r, fontsize=5.6)
    fig.savefig(fn, dpi=300)
    plt.close(fig)

# ------------------------------------------------------------------ Render
def draw_part(ax, t, X, Y, col, s=1.0, lab=None, labcol='#222'):
    if t == 'led':
        ax.add_patch(Circle((X, Y), 4.0 * s, color='#1a1a1a', zorder=3))
        ax.add_patch(Circle((X, Y), 2.6 * s, color=col, zorder=4, alpha=0.9))
        ax.add_patch(Circle((X - 0.8 * s, Y + 0.8 * s), 0.8 * s, color='white', zorder=5, alpha=0.6))
    elif t == 'rca':
        ax.add_patch(Circle((X, Y), 5.6 * s, color='#c9a24a', zorder=3))
        ax.add_patch(Circle((X, Y), 4.4 * s, color=col, zorder=4))
        ax.add_patch(Circle((X, Y), 2.8 * s, color='#d8b25a', zorder=5))
        ax.add_patch(Circle((X, Y), 1.0 * s, color='#222', zorder=6))
    elif t == 'bnc':
        ax.add_patch(Circle((X, Y), 8.0 * s, color='#1c1c1c', zorder=3))
        ax.add_patch(Circle((X, Y), 6.0 * s, color='#c8c8c8', zorder=4))
        ax.add_patch(Circle((X, Y), 4.6 * s, color='#9a9a9a', zorder=5))
        ax.add_patch(Circle((X, Y), 3.2 * s, color='#f0f0f0', zorder=6))
        ax.add_patch(Circle((X, Y), 0.7 * s, color='#c9a24a', zorder=7))
        for a in (0, np.pi):
            ax.add_patch(Circle((X + 5.3 * s * np.cos(a), Y + 5.3 * s * np.sin(a)), 0.6 * s, color='#777', zorder=7))
    elif t == 'ban':
        ax.add_patch(Circle((X, Y), 6.0 * s, color='#b8b8b8', zorder=3))
        ax.add_patch(Circle((X, Y), 5.0 * s, color=col, zorder=4))
        ax.add_patch(Circle((X, Y), 2.3 * s, color='#111', zorder=5))
    elif t == 'usb':
        ax.add_patch(FancyBboxPatch((X - 15 * s, Y - 4.5 * s), 30 * s, 9 * s, boxstyle='round,pad=0.5',
                                    color='#2a2a2a', zorder=3))
        ax.add_patch(FancyBboxPatch((X - 4.5 * s, Y - 1.6 * s), 9 * s, 3.2 * s, boxstyle='round,pad=0.6',
                                    color='#bdbdbd', zorder=4))
        for dx in (-12, 12):
            ax.add_patch(Circle((X + dx * s, Y), 1.6 * s, color='#9a9a9a', zorder=4))
    elif t == 'dc':
        ax.add_patch(Circle((X, Y), 7.0 * s, color='#2a2a2a', zorder=3))
        ax.add_patch(Circle((X, Y), 3.0 * s, color='#111', zorder=4))
        ax.add_patch(Circle((X, Y), 1.0 * s, color='#c9a24a', zorder=5))
    elif t == 'lug':
        ax.add_patch(Circle((X, Y), 2.8 * s, color='#9a9a9a', zorder=3))
        ax.add_patch(Circle((X, Y), 1.2 * s, color='#555', zorder=4))

def brushed(ax, x0, y0, w, h, base=0.80, z=1):
    n = 200
    img = np.tile(np.linspace(-1, 1, n), (int(n * h / w) + 1, 1))
    rng = np.random.default_rng(1)
    noise = rng.normal(0, 0.012, img.shape)
    v = base + 0.06 * np.cos(img * 1.3) + noise
    rgb = np.dstack([v, v * 1.01, v * 1.04]).clip(0, 1)
    ax.imshow(rgb, extent=(x0, x0 + w, y0, y0 + h), zorder=z, aspect='auto')

def oblique(ax, items, title, labels):
    """Kavalierprojektion: Plattenfläche unverzerrt, Gehäusetiefe schräg nach hinten oben."""
    D, ang = 120.0, np.radians(35)   # dargestellte Tiefe (gekürzt)
    dx, dy = D * 0.5 * np.cos(ang), D * 0.5 * np.sin(ang)
    x0, y0 = -PW / 2, -PH / 2
    # Oberseite
    top = Polygon([(x0, y0 + PH), (x0 + PW, y0 + PH), (x0 + PW + dx, y0 + PH + dy), (x0 + dx, y0 + PH + dy)],
                  closed=True, fc='#c7cbd1', ec='#6b6f75', lw=0.8, zorder=1)
    side = Polygon([(x0 + PW, y0), (x0 + PW + dx, y0 + dy), (x0 + PW + dx, y0 + PH + dy), (x0 + PW, y0 + PH)],
                   closed=True, fc='#9da2a9', ec='#6b6f75', lw=0.8, zorder=1)
    ax.add_patch(top); ax.add_patch(side)
    # Rippen des Profils auf der Oberseite
    for f in np.linspace(0.08, 0.92, 9):
        ax.plot([x0 + f * PW, x0 + f * PW + dx], [y0 + PH, y0 + PH + dy], color='#b3b7bd', lw=0.6, zorder=1)
    brushed(ax, x0, y0, PW, PH, 0.83, z=2)
    ax.add_patch(Rectangle((x0, y0), PW, PH, fill=False, ec='#55595f', lw=1.0, zorder=2.5))
    for sx in (-1, 1):
        for sy in (-1, 1):
            ax.add_patch(Circle((sx * (PW / 2 - 4), sy * (PH / 2 - 4)), 1.4, color='#8a8d92', zorder=2.6))
    for (kind, t, x, y, lab, col, dr, fl) in items:
        draw_part(ax, t, x, y, col)
        if labels and t != 'led':
            up = 1 if y > 0 else -1
            r = {'rca': 5.6, 'bnc': 8, 'ban': 6, 'usb': 5, 'dc': 7, 'lug': 2.8}[t]
            ax.text(x, y + up * (r + 1.4), lab, fontsize=5.2, ha='center', va='bottom' if up > 0 else 'top',
                    color='#1b2a3a', weight='bold', zorder=8)
        if t == 'led':
            ax.text(x, y + 5.0, lab, fontsize=4.4, ha='center', va='bottom', color='#1b2a3a', weight='bold', zorder=8)
    if title:
        ax.text(0, PH / 2 - 4.2, title, fontsize=5.0, ha='center', va='center', color='#1b2a3a', weight='bold', zorder=8)
    ax.set_xlim(-PW / 2 - 6, PW / 2 + dx + 6); ax.set_ylim(-PH / 2 - 6, PH / 2 + dy + 6)
    ax.set_aspect('equal'); ax.axis('off')

def render(fn):
    fig = plt.figure(figsize=(14, 10.5), dpi=170, facecolor='white')
    a1 = fig.add_axes([0.02, 0.50, 0.96, 0.47]); a2 = fig.add_axes([0.02, 0.02, 0.96, 0.47])
    oblique(a1, FRONT, None, True)
    oblique(a2, REAR, 'UPA · LAST · VERSORGUNG', True)
    fig.text(0.03, 0.965, 'Frontansicht – Prüfling', fontsize=13, weight='bold')
    fig.text(0.03, 0.475, 'Rückansicht – UPA, Lastwiderstände, Versorgung', fontsize=13, weight='bold')
    fig.savefig(fn, dpi=170, facecolor='white')
    plt.close(fig)

if __name__ == '__main__':
    template('out/Bohrschablone_1455T2201_A4_1zu1.png')
    render('out/Gehaeuse_Render.png')

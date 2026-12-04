# -*- coding: utf-8 -*-
"""
Relaisbox UPA-Analyzer-Control – Platinen-Design (Variante C)
Koordinaten in mm, Ursprung links unten, y=0 Frontseite, y=160 Rückseite (Draufsicht Bestückungsseite).
VARIANT 'A': G6K-Spule Pin 1 = +12 V, Pin 8 = ULN-Ausgang
VARIANT 'B': G6K-Spule Pin 8 = +12 V, Pin 1 = ULN-Ausgang
"""
import math

W, H = 159.5, 160.0

class Design:
    def __init__(self, variant='A'):
        self.variant = variant
        self.pads = []      # dict(ref,pin,x,y,shape,w,h,drill,net)
        self.tracks = []    # dict(layer,w,pts,net)
        self.vias = []      # dict(x,y,net,d,drill)
        self.zones = []     # dict(layer,net,rect=(x0,y0,x1,y1))
        self.silk = []      # ('line', w, pts) | ('text', x, y, size, str, anchor, rot) | ('circle', x,y,r,w)
        self.comps = []     # (ref, value, footprint, x, y, note)
        self._nc = 0
        self.build()

    # ---------- helpers ----------
    def nc(self):
        self._nc += 1
        return 'NC%03d' % self._nc

    def pad(self, ref, pin, x, y, d, drill, net, shape='C', w=None, h=None):
        if net is None:
            net = self.nc()
        self.pads.append(dict(ref=ref, pin=str(pin), x=round(x, 4), y=round(y, 4), shape=shape,
                              w=w if w else d, h=h if h else d, drill=drill, net=net))

    def trk(self, layer, w, pts, net):
        self.tracks.append(dict(layer=layer, w=w, pts=[(round(a, 4), round(b, 4)) for a, b in pts], net=net))

    def trk2(self, w, pts, net):
        self.trk('T', w, pts, net)
        self.trk('B', w, pts, net)

    def via(self, x, y, net, d=0.8, drill=0.4):
        self.vias.append(dict(x=x, y=y, net=net, d=d, drill=drill))

    def sline(self, pts, w=0.15):
        self.silk.append(('line', w, pts))

    def srect(self, x0, y0, x1, y1, w=0.15):
        self.sline([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], w)

    def stext(self, x, y, s, size=1.2, anchor='c', rot=0):
        self.silk.append(('text', x, y, size, s, anchor, rot))

    def scircle(self, x, y, r, w=0.15):
        self.silk.append(('circle', x, y, r, w))

    def comp(self, ref, value, fp, x, y, note=''):
        self.comps.append((ref, value, fp, x, y, note))

    # ---------- footprints ----------
    def g6k(self, ref, ox, oy, nets, label):
        """Omron G6K-2P-Y, 180 Grad gedreht: Spulenpins (1/8) zeigen nach +x.
        Lokale Draufsicht-Koordinaten (Datenblatt Unteransicht gespiegelt):
        1(0,0) 2(3.2,0) 3(5.4,0) 4(7.6,0) / 8(0,5.08) 7(3.2,5.08) 6(5.4,5.08) 5(7.6,5.08)"""
        loc = {1: (0, 0), 2: (3.2, 0), 3: (5.4, 0), 4: (7.6, 0),
               5: (7.6, 5.08), 6: (5.4, 5.08), 7: (3.2, 5.08), 8: (0, 5.08)}
        for p, (lx, ly) in loc.items():
            self.pad(ref, p, ox - lx, oy - ly, 1.5, 0.9, nets.get(p), shape='R' if p == 1 else 'C')
        # Gehäuse 10 x 6.5, Mitte bei lokal (3.8, 2.54)
        cx, cy = ox - 3.8, oy - 2.54
        self.srect(cx - 5.0, cy - 3.25, cx + 5.0, cy + 3.25)
        # Pin-1-Markierung (Orientierungsmarke)
        self.scircle(ox + 0.4, oy + 1.55, 0.25, 0.25)
        self.stext(cx, cy + 4.6, ref, 1.1)
        self.stext(cx, cy - 4.6, label, 0.9)

    def finder(self, ref, ox, oy, nets, label):
        """Finder 40.52 (Draufsicht), Spulenseite bei x=ox.
        A1(0,0) A2(0,7.5) | 12(15,0) 22(15,7.5) | 11(20,0) 21(20,7.5) | 14(25,0) 24(25,7.5)"""
        loc = {'A1': (0, 0), 'A2': (0, 7.5), '12': (15, 0), '22': (15, 7.5),
               '11': (20, 0), '21': (20, 7.5), '14': (25, 0), '24': (25, 7.5)}
        for p, (lx, ly) in loc.items():
            self.pad(ref, p, ox + lx, oy + ly, 3.0, 1.3, nets.get(p), shape='R' if p == 'A1' else 'C')
        self.srect(ox - 2.5, oy - 2.45, ox + 27.5, oy + 9.95)
        self.stext(ox + 6.5, oy + 3.75, ref, 1.6)
        self.stext(ox + 6.5, oy + 1.2, label, 0.9)
        self.stext(ox - 1.0, oy - 1.0 + 0.0, '', 0.9)

    def term2(self, ref, x1, y, net1, net2, label1, label2, label_side=+1):
        """Phoenix MKDS 1,5/2-5,08 – Pins in x-Richtung"""
        self.pad(ref, 1, x1, y, 2.6, 1.3, net1, shape='R')
        self.pad(ref, 2, x1 + 5.08, y, 2.6, 1.3, net2)
        self.srect(x1 - 2.54, y - 3.6, x1 + 5.08 + 2.54, y + 4.0)
        self.stext(x1 + 2.54, y + label_side * 5.2, ref, 1.0)
        if label1:
            self.stext(x1, y - label_side * 4.9, label1, 0.9)
        if label2:
            self.stext(x1 + 5.08, y - label_side * 4.9, label2, 0.9)

    def res(self, ref, x1, y1, x2, y2, n1, n2, val):
        self.pad(ref, 1, x1, y1, 1.8, 0.8, n1)
        self.pad(ref, 2, x2, y2, 1.8, 0.8, n2)
        # Körper
        if abs(x1 - x2) < 0.01:
            ya, yb = sorted([y1, y2])
            self.srect(x1 - 1.1, ya + 1.75, x1 + 1.1, yb - 1.75, 0.12)
            if val:
                self.stext(x1, (ya + yb) / 2, '%s %s' % (ref, val), 0.75, rot=90)
        else:
            xa, xb = sorted([x1, x2])
            self.srect(xa + 1.75, y1 - 1.1, xb - 1.75, y1 + 1.1, 0.12)
            if val:
                self.stext((xa + xb) / 2, y1, '%s %s' % (ref, val), 0.75)

    # ---------- Aufbau ----------
    def build(self):
        A = (self.variant == 'A')
        # ------------------------------------------------------------------
        # Zuordnung ULN-Kanal -> Relais (kreuzungsfreie Führung)
        #   ch1 GPIO4  -> K8   ch2 GPIO5  -> K6   ch3 GPIO6  -> K7   ch4 GPIO7  -> K5
        #   ch5 GPIO15 -> K1   ch6 GPIO16 -> K3   ch7 GPIO17 -> K2   ch8 GPIO18 -> K4
        # ------------------------------------------------------------------
        chmap = {1: 'K8', 2: 'K6', 3: 'K7', 4: 'K5', 5: 'K1', 6: 'K3', 7: 'K2', 8: 'K4'}
        relay_out = {v: 'OUT%d' % k for k, v in chmap.items()}

        # ================= Signalteil (AGND) =================
        for side, dy in (('L', 0.0), ('R', 62.0)):
            gen, ana = ('K1', 'K3') if side == 'L' else ('K2', 'K4')
            GEN, INN = 'GEN_' + side, 'IN_' + side
            DIN, DOUT, LOOP = 'DUTIN_' + side, 'DUTOUT_' + side, 'LOOP_' + side
            # Spulennetze
            def coil(rel):
                o = relay_out[rel]
                return ({1: 'P12', 8: o} if A else {1: o, 8: 'P12'})
            n = coil(gen); n.update({2: LOOP, 3: GEN, 4: DIN, 5: None, 6: DIN, 7: 'AGND'})
            self.g6k(gen, 44, 40 + dy, n, 'Gen ' + side)
            n = coil(ana); n.update({2: LOOP, 3: INN, 4: DOUT, 5: DOUT, 6: INN, 7: LOOP})
            self.g6k(ana, 44, 58 + dy, n, 'Ana ' + side)
            self.comp(gen, 'Omron G6K-2P-Y 12 VDC', 'G6K-2P-Y', 40.2, 37.46 + dy, 'Signal, Generator ' + side)
            self.comp(ana, 'Omron G6K-2P-Y 12 VDC', 'G6K-2P-Y', 40.2, 55.46 + dy, 'Signal, Analysator ' + side)

            # Koax-Anschlusspunkte (Seele, Schirm)
            for name, net, yy, txt in (('X%s1' % side, DIN, 36, 'DUT IN ' + side),
                                       ('X%s2' % side, GEN, 44, 'UPA GEN ' + side),
                                       ('X%s3' % side, DOUT, 54, 'DUT OUT ' + side),
                                       ('X%s4' % side, INN, 62, 'UPA IN ' + side)):
                self.pad(name, 'S', 14, yy + dy, 2.0, 1.0, net)
                self.pad(name, 'G', 9.5, yy + dy, 2.0, 1.0, 'AGND', shape='R')
                self.stext(21.5, yy + dy + 1.9, txt, 1.0)
                self.stext(14, yy + dy - 2.0, 'S', 0.8)
                self.stext(9.5, yy + dy - 2.0, 'G', 0.8)
                self.comp(name, 'Koax RG174 (Seele/Schirm)', 'Lötpunkte 2x Ø1,0', 11.75, yy + dy, txt)

            w = 0.5
            self.trk('T', w, [(14, 44 + dy), (38.6, 44 + dy), (38.6, 40 + dy)], GEN)
            self.trk('T', w, [(36.4, 40 + dy), (36.4, 37.46 + dy), (38.6, 37.46 + dy), (38.6, 34.92 + dy)], DIN)
            self.trk('T', w, [(36.4, 40 + dy), (33, 40 + dy), (33, 36 + dy), (14, 36 + dy)], DIN)
            self.trk('T', w, [(40.8, 40 + dy), (40.8, 58 + dy)], LOOP)
            self.trk('T', w, [(38.6, 52.92 + dy), (38.6, 62 + dy), (14, 62 + dy)], INN)
            self.trk('T', w, [(36.4, 52.92 + dy), (36.4, 58 + dy)], DOUT)
            self.trk('T', w, [(36.4, 54 + dy), (14, 54 + dy)], DOUT)
            self.stext(26, 48 + dy, 'KANAL ' + side, 1.5)

        # Gehäuse-/Sternpunkt AGND
        self.pad('MH1', '1', 10, 150, 6.0, 3.2, 'AGND')
        self.stext(10, 154.6, 'AGND → Gehäuse', 1.0)
        self.comp('MH1', 'M3-Lötöse + Litze zum Gehäuse', 'Bohrung 3,2 mm durchkontaktiert', 10, 150, 'einziger Gehäuse-Massepunkt')

        # ================= Lastteil =================
        for side, dy, r1, r2 in (('L', 0.0, 'K5', 'K7'), ('R', 64.0, 'K6', 'K8')):
            AMP, LS, R8, R4 = 'AMP_' + side, 'LS_' + side, 'R8_' + side, 'R4_' + side
            y0, y1 = 16 + dy, 38 + dy
            self.finder(r1, 108, y0, {'A1': 'P12', 'A2': relay_out[r1], '11': AMP, '21': AMP,
                                      '12': LS, '22': LS, '14': None, '24': None}, 'Last %s ab' % side)
            self.finder(r2, 108, y1, {'A1': 'P12', 'A2': relay_out[r2], '11': LS, '21': LS,
                                      '12': R8, '22': R8, '14': R4, '24': R4}, '%s 8/4 Ω' % side)
            self.comp(r1, 'Finder 40.52.9.012.0000', 'Finder 40.52', 120.5, y0 + 3.75, 'Last %s an/ab' % side)
            self.comp(r2, 'Finder 40.52.9.012.0000', 'Finder 40.52', 120.5, y1 + 3.75, '8/4 Ω %s' % side)
            ta = 'X%s5' % side
            tb = 'X%s6' % side
            self.term2(ta, 125.46, 7 + dy, AMP, AMP, '', '', label_side=-1)
            self.stext(140.5, 7 + dy + 0.6, 'AMP %s+' % side, 1.3, anchor='l')
            self.stext(140.5, 7 + dy - 1.4, '(von Frontbuchse)', 0.8, anchor='l')
            self.term2(tb, 125.46, y1 + 19, R8, R4, '8 Ω', '4 Ω', label_side=+1)
            self.stext(140.5, y1 + 19 + 0.6, 'LAST %s' % side, 1.3, anchor='l')
            self.stext(140.5, y1 + 19 - 1.4, '(zu Rückbuchsen)', 0.8, anchor='l')
            self.comp(ta, 'Phoenix MKDS 1,5/2-5,08', 'Schraubklemme 2-pol 5,08', 128, 7 + dy, 'AMP %s+ (beide Klemmen gleich)' % side)
            self.comp(tb, 'Phoenix MKDS 1,5/2-5,08', 'Schraubklemme 2-pol 5,08', 128, y1 + 19, '8 Ω / 4 Ω %s' % side)
            W3 = 3.0
            self.trk2(W3, [(125.46, 7 + dy), (130.54, 7 + dy)], AMP)
            self.trk2(W3, [(128, 7 + dy), (128, y0), (128, y0 + 7.5)], AMP)
            self.trk2(W3, [(123, y0), (123, y0 + 7.5), (123, y0 + 15), (128, y0 + 15), (128, y1), (128, y1 + 7.5)], LS)
            self.trk2(W3, [(123, y1), (123, y1 + 7.5), (123, y1 + 13), (125.46, y1 + 13), (125.46, y1 + 19)], R8)
            self.trk2(W3, [(133, y1), (133, y1 + 7.5), (133, y1 + 13), (130.54, y1 + 13), (130.54, y1 + 19)], R4)

        # ================= Steuerteil (DGND) =================
        # ULN2803A: IN-Reihe y=60 (Pin1 rechts), OUT-Reihe y=52.38
        def ux(k):
            return 86 - (k - 1) * 2.54
        for k in range(1, 9):
            self.pad('U1', k, ux(k), 60, 1.6, 0.8, 'IN%d' % k, shape='R' if k == 1 else 'C')
            self.pad('U1', 19 - k, ux(k), 52.38, 1.6, 0.8, 'OUT%d' % k)
        self.pad('U1', 9, ux(9), 60, 1.6, 0.8, 'DGND')
        self.pad('U1', 10, ux(9), 52.38, 1.6, 0.8, 'P12')
        self.srect(64.3, 53.5, 87.4, 58.9)
        self.sline([(87.4, 55.5), (86.6, 56.19), (87.4, 56.9)], 0.15)
        self.stext(76, 56.2, 'U1 ULN2803A', 1.1)
        self.comp('U1', 'ULN2803A (DIP-18) + Fassung', 'DIP-18', 75.84, 56.19, 'Relaistreiber')

        # Pulldown-Netzwerk RN1 (SIP-9, gemeinsamer Pin 1 = GND)
        self.pad('RN1', 1, 88.54, 66, 1.6, 0.8, 'DGND', shape='R')
        for k in range(1, 9):
            self.pad('RN1', k + 1, ux(k), 66, 1.6, 0.8, 'IN%d' % k)
        self.srect(66.9, 64.8, 89.8, 67.2)
        self.stext(78, 68.6, 'RN1 8×10k (Pin1 = GND)', 0.9)
        self.comp('RN1', 'Bourns 4609X-101-103LF (8×10 kΩ, SIP-9)', 'SIP-9', 78.38, 66, 'Pulldowns IN1–8')

        # ESP32-S3-DevKitC-1: J1 (rechte Reihe) x=88, Pin1 vorne
        def jy(n):
            return 96.66 + (n - 1) * 2.54
        j1net = {4: 'IN1', 5: 'IN2', 6: 'IN3', 7: 'IN4', 8: 'IN5', 9: 'IN6', 10: 'IN7', 11: 'IN8',
                 12: 'SENSE', 22: 'DGND'}
        j1name = {1: '3V3', 2: '3V3', 3: 'RST', 4: 'IO4', 5: 'IO5', 6: 'IO6', 7: 'IO7', 8: 'IO15', 9: 'IO16',
                  10: 'IO17', 11: 'IO18', 12: 'IO8', 13: 'IO3', 14: 'IO46', 15: 'IO9', 16: 'IO10', 17: 'IO11',
                  18: 'IO12', 19: 'IO13', 20: 'IO14', 21: '5V', 22: 'G'}
        for n in range(1, 23):
            self.pad('J1', n, 88, jy(n), 1.7, 1.0, j1net.get(n), shape='R' if n == 1 else 'C')
            if n in (1, 4, 8, 11, 12, 21, 22):
                self.stext(89.6, jy(n), j1name[n], 0.8, anchor='l')
        for xx, tag in ((62.6, 'J3 (25,4)'), (65.14, 'J3* (22,86)')):
            for n in range(1, 23):
                self.pad('J3' if xx < 64 else 'J3A', n, xx, jy(n), 1.7, 1.0,
                         'DGND' if n in (1, 21, 22) else None, shape='R' if n == 1 else 'C')
        self.srect(61.0, 95.2, 89.6, 151.6, 0.15)
        self.stext(75.3, 153.2, 'ESP32-S3-DevKitC-1  (USB →)', 1.0)
        self.stext(75.3, 93.8, 'Antenne', 0.9)
        self.stext(63.9, 92.0, 'J3: 25,4 mm außen / 22,86 mm innen – nur EINE Reihe bestücken', 0.75)
        self.comp('J1', 'Buchsenleiste 1×22, RM 2,54', '1x22', 88, 123.33, 'ESP32 J1')
        self.comp('J3', 'Buchsenleiste 1×22, RM 2,54', '1x22', 62.6, 123.33, 'ESP32 J3 (Reihe je nach Board)')

        # IN-Bahnen (unten) J1 -> RN1 -> ULN
        for k in range(1, 9):
            yk = jy(k + 3)
            self.trk('B', 0.3, [(88, yk), (ux(k), yk), (ux(k), 60)], 'IN%d' % k)

        # LED-Widerstände (4,7k) + LED-Stecker
        for k in range(1, 9):
            x = ux(k)
            if k % 2 == 1:
                ya, yb = 40.0, 29.84
            else:
                ya, yb = 27.0, 16.84
            self.res('R%d' % (8 + k), x, ya, x, yb, 'OUT%d' % k, 'LED%d' % k, '4k7')
            self.trk('B', 0.4, [(x, 52.38), (x, ya)], 'OUT%d' % k)
            self.trk('B', 0.4, [(x, yb), (x, 8)], 'LED%d' % k)
        self.stext(92.6, 28.0, 'LED-Vorwiderst.', 0.75, rot=90)
        self.comp('R9–R16', '4,7 kΩ 0207', 'Axial 10,16', 77, 28, 'LED-Vorwiderstände')
        hdr = [(88.54, 'P12', '+12'), ] + [(ux(k), 'LED%d' % k, chmap[k]) for k in range(1, 9)] + [(65.68, 'LEDG', '12V')]
        for i, (x, net, lab) in enumerate(hdr):
            self.pad('J4', i + 1, x, 8, 1.7, 1.0, net, shape='R' if i == 0 else 'C')
            self.stext(x, 4.6, lab, 0.75)
        self.srect(64.4, 6.7, 89.8, 9.3)
        self.stext(77.1, 11.2, 'J4 LED-Front (Pin1=+12 V Anoden)', 0.85)
        self.comp('J4', 'Stiftleiste 1×10 RM 2,54 + Crimpgehäuse', '1x10', 77.1, 8, 'LEDs Frontplatte')
        self.res('R19', 65.68, 12.5, 65.68, 22.66, 'LEDG', 'DGND', '4k7')
        self.trk('B', 0.4, [(65.68, 8), (65.68, 12.5)], 'LEDG')
        self.comp('R19', '4,7 kΩ 0207', 'Axial 10,16', 65.68, 17.6, 'Vorwiderstand 12-V-LED')

        # Spannungsversorgung
        self.term2('X1', 53, 10, 'VIN', 'DGND', '+12V', 'GND', label_side=-1)
        self.comp('X1', 'Phoenix MKDS 1,5/2-5,08', 'Schraubklemme 2-pol 5,08', 55.5, 10, '12 V vom Hohlstecker')
        self.pad('F1', 1, 53, 17, 1.8, 0.9, 'VIN')
        self.pad('F1', 2, 53, 22.08, 1.8, 0.9, 'VF')
        self.srect(50.6, 16.0, 55.4, 23.1, 0.12)
        self.stext(56.6, 19.5, 'F1 0,5A', 0.8, anchor='l')
        self.comp('F1', 'Polyfuse 0,5 A hold (Littelfuse RXEF050)', 'radial 5,08', 53, 19.5, '')
        self.pad('D1', 1, 53, 25, 2.0, 1.0, 'VF')          # Anode
        self.pad('D1', 2, 53, 35.16, 2.0, 1.0, 'P12', shape='R')  # Kathode
        self.srect(51.6, 27.5, 54.4, 32.7, 0.12)
        self.sline([(51.6, 31.8), (54.4, 31.8)], 0.3)
        self.stext(55.8, 28.5, 'D1 1N5819', 0.8, anchor='l')
        self.comp('D1', '1N5819', 'DO-41 10,16', 53, 30, 'Verpolschutz')
        self.trk('T', 1.0, [(53, 10), (53, 17)], 'VIN')
        self.trk('T', 1.0, [(53, 22.08), (53, 25)], 'VF')
        # C2 100µ / C3 100n
        self.pad('C2', 1, 58.5, 38.5, 1.6, 0.8, 'P12', shape='R')
        self.pad('C2', 2, 58.5, 41.0, 1.6, 0.8, 'DGND')
        self.scircle(58.5, 39.75, 3.15, 0.12)
        self.stext(58.5, 44.2, 'C2 100µ/25V', 0.8)
        self.stext(56.4, 37.6, '+', 1.2)
        self.comp('C2', '100 µF 25 V Elko radial RM 2,5 Ø6,3', 'radial 2,5', 58.5, 39.75, '')
        self.pad('C3', 1, 63.5, 38.5, 1.6, 0.8, 'P12')
        self.pad('C3', 2, 63.5, 43.58, 1.6, 0.8, 'DGND')
        self.srect(62.3, 39.6, 64.7, 42.5, 0.12)
        self.stext(65.6, 41.0, 'C3 100n', 0.8, anchor='l')
        self.comp('C3', '100 nF RM 5,08', 'radial 5,08', 63.5, 41, '')

        # +12 V Verteilung
        self.trk('T', 0.8, [(53, 35.16), (92, 35.16)], 'P12')
        self.via(92, 35.16, 'P12', d=1.0, drill=0.5)
        self.trk('B', 0.8, [(92, 35.16), (104, 35.16)], 'P12')
        self.trk('T', 0.6, [(58.5, 38.5), (58.5, 35.16)], 'P12')
        self.trk('T', 0.6, [(63.5, 38.5), (63.5, 35.16)], 'P12')
        self.trk('T', 0.6, [(88.54, 35.16), (88.54, 8)], 'P12')
        self.trk('B', 0.8, [(53, 35.16), (51, 35.16), (51, 120)], 'P12')
        self.trk('B', 0.6, [(51, 52.38), (ux(9), 52.38)], 'P12')
        self.trk('B', 0.8, [(104, 16), (104, 128)], 'P12')
        for yy in (16, 38, 80, 102):
            self.trk('B', 0.6, [(104, yy), (108, yy)], 'P12')
        # G6K +12V-Stichleitungen (unten)
        for rel, oy in (('K1', 40), ('K3', 58), ('K2', 102), ('K4', 120)):
            yp = oy if A else oy - 5.08
            self.trk('B', 0.5, [(51, yp), (44, yp)], 'P12')

        # Spulenbahnen West (oben): ch5..8 -> K1,K3,K2,K4
        west = {5: ('K1', 40, 47.5, 46), 6: ('K3', 58, 48.5, 47), 7: ('K2', 102, 49.5, 48), 8: ('K4', 120, 50.5, 49)}
        for ch, (rel, oy, yh, xl) in west.items():
            yo = oy - 5.08 if A else oy
            self.trk('T', 0.5, [(ux(ch), 52.38), (ux(ch), yh), (xl, yh), (xl, yo), (44, yo)], 'OUT%d' % ch)
        # Spulenbahnen Ost (oben): ch1..4 -> K8,K6,K7,K5 (A2)
        self.trk('T', 0.5, [(ux(1), 52.38), (ux(1), 50.5), (97, 50.5), (97, 109.5), (108, 109.5)], 'OUT1')
        self.trk('T', 0.5, [(ux(2), 52.38), (ux(2), 49.5), (98, 49.5), (98, 87.5), (108, 87.5)], 'OUT2')
        self.trk('T', 0.5, [(ux(3), 52.38), (ux(3), 45.5), (108, 45.5)], 'OUT3')
        self.trk('T', 0.5, [(ux(4), 52.38), (ux(4), 44.5), (95, 44.5), (95, 23.5), (108, 23.5)], 'OUT4')

        # 12-V-Überwachung (GPIO8)
        self.res('R17', 104, 128, 93.84, 128, 'P12', 'SENSE', '33k')
        self.res('R18', 93.84, 131.5, 93.84, 141.66, 'SENSE', 'DGND', '10k')
        self.pad('C1', 1, 98, 131.5, 1.6, 0.8, 'SENSE')
        self.pad('C1', 2, 98, 136.58, 1.6, 0.8, 'DGND')
        self.srect(96.8, 132.6, 99.2, 135.5, 0.12)
        self.stext(100.6, 134.0, 'C1 100n', 0.8, anchor='l')
        self.trk('T', 0.4, [(93.84, 128), (93.84, 131.5), (98, 131.5)], 'SENSE')
        self.trk('T', 0.4, [(93.84, 128), (93.84, 124.6), (88, 124.6)], 'SENSE')
        self.comp('R17', '33 kΩ 0207', 'Axial 10,16', 98.9, 128, '12-V-Teiler')
        self.comp('R18', '10 kΩ 0207', 'Axial 10,16', 93.84, 136.6, '12-V-Teiler')
        self.comp('C1', '100 nF RM 5,08', 'radial 5,08', 98, 134, 'Teiler-Filter')

        # ---------------- Zonen ----------------
        for L in ('T', 'B'):
            self.zones.append(dict(layer=L, net='AGND', rect=(4.0, 3.0, 42.0, 157.0)))
        self.zones.append(dict(layer='T', net='DGND', rect=(43.6, 3.0, 116.0, 157.0)))
        self.zones.append(dict(layer='B', net='DGND', rect=(43.6, 3.0, 102.6, 157.0)))

        # ---------------- Beschriftung ----------------
        self.stext(79.75, 157.4, 'RELAISBOX UPA-ANALYZER-CONTROL  v1.0  Var. %s  (G6K Spule +12 V an Pin %s)'
                   % (self.variant, '1' if A else '8'), 1.2)
        self.stext(23, 1.6, 'FRONT (Prüfling)', 1.0)
        self.stext(23, 158.0 - 4.2, 'RÜCK (UPA)', 1.0)
        self.stext(26, 133, 'AUDIO-MASSE', 1.2)
        self.stext(60, 74, 'STEUERUNG', 1.2)
        self.stext(140.5, 153, 'LASTWEG', 1.4)
        self.stext(140.5, 150.2, '2 oz Cu, Bahnen beidseitig', 0.8)
        # Trennlinien der Bereiche
        self.sline([(42.8, 3), (42.8, 92)], 0.2)
        self.sline([(118.5, 3), (118.5, 150)], 0.2)
        # Zuordnungstabelle
        self.stext(140.5, 145.5, 'GPIO → Relais', 1.0)
        tab = ['IO4→K8  IO5→K6', 'IO6→K7  IO7→K5', 'IO15→K1 IO16→K3', 'IO17→K2 IO18→K4', 'IO8 = 12-V-Messung']
        for i, t in enumerate(tab):
            self.stext(140.5, 143.0 - i * 2.0, t, 0.85)

        self.chmap = chmap


if __name__ == '__main__':
    d = Design('A')
    print(len(d.pads), 'pads', len(d.tracks), 'tracks', len(set(p['net'] for p in d.pads)), 'nets')

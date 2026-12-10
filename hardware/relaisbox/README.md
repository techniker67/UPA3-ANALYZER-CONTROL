# Relaisbox für UPA-Analyzer-Control – Hardware v1

Eine Schaltbox mit 8 Relais am USB-Port. Später steuert sie die UPA-Software und
ersetzt damit das Umstecken zwischen den Messschritten: Loopback ↔ Prüfling,
Last an/ab und Last 8 Ω/4 Ω, je Kanal.

> **Status (Dezember 2026):** Platine Variante A festgelegt, Bauteile bestellt, noch
> nicht aufgebaut. **Firmware und Unterstützung in der Software gibt es noch nicht.**
> Sie kommen erst, wenn die Box am echten Messplatz getestet ist.

![Platine, Vorschau Bestückungsseite](zeichnungen/Platine_Vorschau_oben.png)

## Inhalt

| Ordner / Datei | Inhalt |
|---|---|
| [`BOM.md`](BOM.md) · [`BOM.csv`](BOM.csv) | Stückliste mit Bestückungsnamen, Lieferanten, Bestellnummern |
| [`gerber/`](gerber/) | Gerber-ZIP für die Leiterplattenfertigung (z. B. JLCPCB) |
| [`zeichnungen/`](zeichnungen/) | Bestückungsplan, Bohrschablone und Decal (A4, 1:1), Verdrahtungsplan, Gehäuse-Render, Kupferlagen |
| [`quelle/`](quelle/) | Python-Skripte, die Gerber-Dateien und Zeichnungen erzeugen |

## Funktion

| Relais | Typ | Aufgabe |
|---|---|---|
| K1 (L), K2 (R) | Omron G6K-2P-Y 12 V | Generator → Prüfling **oder** → Loopback; in Ruhe: Prüfling-Eingang auf Masse |
| K3 (L), K4 (R) | Omron G6K-2P-Y 12 V | Analysator ← Prüfling **oder** ← Loopback |
| K5 (L), K6 (R) | Finder 40.52 12 V | Last ab (in Ruhe: Last **angeschlossen**) |
| K7 (L), K8 (R) | Finder 40.52 12 V | Last 8 Ω / 4 Ω (in Ruhe: 8 Ω), optional |

**Ruhezustand = sicherer Zustand.** Ohne Strom, bei Absturz oder abgezogenem USB:
Generator auf Loopback, Prüfling-Eingang auf Masse, Endstufe an 8 Ω belastet.
Eine Endstufe hängt also nie ohne Last, wenn die Box ausfällt.

Messsignale laufen über Signalrelais mit Goldkontakten, die Last über Leistungsrelais
(8 A, beide Pole parallel). Steuerung: ESP32-S3-DevKitC-1, ULN2803A, eigenes
12-V-Steckernetzteil für die Spulen.

## Platine

- 159,5 × 160 mm, 2 Lagen, 1,6 mm, 1 oz Kupfer, HASL. Passt in die Nut des
  Hammond 1455T2201.
- Links Signalteil mit Audio-Masse (AGND), Mitte Steuerung (DGND), rechts Lastweg
  ohne Massefläche, Lastbahnen 3 mm auf beiden Lagen (parallel: zusammen etwa 10 A bei
  10 °C Erwärmung; die Finder-Relais begrenzen auf 8 A). 2 oz ist nicht nötig.
- AGND und DGND sind auf der Platine **nicht** verbunden. AGND geht an genau einem
  Punkt ans Gehäuse (Bohrung MH1, Lötöse M3).
- Geprüft (eigener Abgleich der Gerber-Daten): keine Unterbrechung, kein Kurzschluss,
  mindestens 0,5 mm Abstand zwischen Netzen.

**JLCPCB:** Gerber-ZIP hochladen; Layers 2, Thickness 1.6 mm, Outer Copper 1 oz,
HASL. Bestückungsservice ist nicht nötig, alle Bauteile sind bedrahtet.

### GPIO-Zuordnung

| GPIO (J1-Pin) | ULN-Kanal | Relais |
|---|---|---|
| IO4 (4) | 1 | K8 |
| IO5 (5) | 2 | K6 |
| IO6 (6) | 3 | K7 |
| IO7 (7) | 4 | K5 |
| IO15 (8) | 5 | K1 |
| IO16 (9) | 6 | K3 |
| IO17 (10) | 7 | K2 |
| IO18 (11) | 8 | K4 |
| IO8 (12) | – | 12-V-Messung (Teiler 33k/10k) |

Stecker J4 zur Frontplatte (Pin 1 → 10): +12 V (gemeinsame Anoden), K8, K6, K7, K5,
K1, K3, K2, K4, 12-V-LED. Die LED-Vorwiderstände (4,7 kΩ) sitzen auf der Platine.

## Vor dem Einlöten prüfen

Bestückungsplan zum Ausdrucken (A4 quer, 1:1, Etappen farbig, mit Messung nach jeder Etappe):
[`zeichnungen/Bestueckungsplan_Relaisbox_A4_1zu1.pdf`](zeichnungen/Bestueckungsplan_Relaisbox_A4_1zu1.pdf)


- **G6K-Spule ist gepolt:** Spulenseite (größerer Pinabstand, 3,2 mm) zum ULN2803,
  **Plus-Pin auf das eckige Pad** (Pin 1). Bei 12 V zieht er etwa 8 mA.
- **DevKitC-1, Leiste J3:** Die Platine hat zwei Lochreihen (25,4 / 22,86 mm Abstand
  zu J1). Am eigenen Board messen und **nur eine** Reihe bestücken.
- Finder 40.52: Spule ungepolt (12 V, etwa 40 mA), A1 auf dem eckigen Pad.
- RN1 (8 × 10 kΩ): Pin 1 (Punkt) = GND, eckiges Pad.

## Verdrahtung

![Verdrahtung Messplatz](zeichnungen/Verdrahtung_Messplatz.png)

- Koax RG174 von jeder BNC-/Cinch-Buchse zu den Lötpunkten S/G; den Schirm nur an
  der Platine anlöten (G = AGND).
- AMP L+/R+ (Front) → Klemmen XL5/XR5; 8 Ω/4 Ω (Rückseite) ← Klemmen XL6/XR6; 1,5 mm².
- **AMP− ↔ Rück je Kanal direkt verbinden**, nicht über die Platine. Die Kanäle nie
  über die Minusleitung verbinden (Brückenverstärker!).
- Den Messabgriff direkt an den Klemmen der Endstufe abnehmen, nicht an den Lastbuchsen der Box.
- Optional USB-Isolator (ADuM3160) zwischen PC und Box, damit die Steuermasse nicht
  über den PC mit dem UPA-Gehäuse verbunden ist.

## Gehäuse

Hammond 1455T2201, Front- und Rückplatte nach der Bohrschablone
(`zeichnungen/Bohrschablone_1455T2201_A4_1zu1.pdf`, **in Originalgröße drucken**).
Beschriftung über Decal-Folie (`zeichnungen/Decal_Relaisbox_A4_1zu1.pdf`).

![Gehäuse](zeichnungen/Gehaeuse_Render.png)

## Dateien neu erzeugen

Benötigt Python 3 mit `numpy`, `scipy`, `matplotlib`. Im Ordner `quelle/`:

```
mkdir out
python run.py A write    # Gerber-ZIP, Vorschau, Kupferlagen (Variante A)
python panels.py         # Bohrschablone (PNG), Gehäuse-Render
python wiring.py         # Verdrahtungsplan
python decal.py          # Decal
python bestueckung.py    # Bestückungsplan
```

`run.py` prüft vor dem Schreiben Kurzschlüsse, Unterbrechungen und Abstände und bricht
bei einem Fehler ab. Variante B (+12 V an G6K-Pin 8) gab es nur für den Fall einer
anderen Spulenpolarität; sie wird nicht gebraucht.

## Lizenz

MIT, wie das übrige Repository. Nachbau auf eigene Verantwortung, besonders im
Lastweg von Endstufen.

# Relaisbox UPA – Stückliste (BOM)

Hardware v1 · Platine Variante A · Stand 12/2026

Lieferanten und Bestellnummern sind die bei der Erstbestellung verwendeten (Deutschland). eBay-/Amazon-Angebote ändern sich; dort zählt die Beschreibung.

| Pos | Gruppe | Ref | Bauteil | Hersteller / Typ | Menge | Bezug | Bestell-Nr. | Hinweis |
|---|---|---|---|---|---|---|---|---|
| 1 | Platine | PCB | Leiterplatte 159,5×160 mm, 2 Lagen, 1,6 mm, 2 oz Cu, HASL | Eigenes Layout, Gerber Variante A | 1 | JLCPCB | Gerber-ZIP | JLCPCB: 2 Lagen, 1,6 mm, Outer Copper 2 oz, HASL (Mindestmenge 5) |
| 2 | Gehäuse |  | Alu-Gehäuse 220×165×51,5 mm, Nut für 160-mm-Platine | Hammond 1455T2201 | 1 | Reichelt | 1455T2201 | Front-/Rückplatte Alu, Gummifüße liegen bei |
| 3 | Relais | K1–K4 | Signalrelais 2 × UM, Goldkontakte, 12 V | Omron G6K-2P-Y DC12 | 5 | Conrad | 2593900-62 | Spule gepolt: + auf das eckige Pad (Pin 1); Spulenseite zum ULN2803 |
| 4 | Relais | K5–K8 | Lastrelais 2 × UM, 8 A, 12 V | Finder 40.52.9.012.0000 | 4 | Conrad | 502868-62 | K7/K8 optional – ohne sie Drahtbrücke COM→NC (fest 8 Ω) |
| 5 | Steuerung | A1 (auf J1/J3) | ESP32-S3-Entwicklungsboard | Espressif ESP32-S3-DevKitC-1-N8R8 | 1 | Conrad | 938656124-62 | Vor dem Einlöten Reihenabstand messen: J3-Reihe 25,4 oder 22,86 mm |
| 6 | Steuerung | U1 | Darlington-Treiber 8-fach, DIP-18 | ULN2803A (DIP-18) | 1 | Conrad | 171824-62 |  |
| 7 | Steuerung | U1 | IC-Fassung DIP-18 (Präzision) | — | 1 | Conrad | 2521062-62 |  |
| 8 | Steuerung | RN1 | Widerstandsnetzwerk 8 × 10 kΩ, SIP-9, gemeinsamer Pin | Bourns 4609X-101-103LF | 10 | eBay | 800872299644 | 1 benötigt. Pin 1 (Punkt) = GND, eckiges Pad auf der Platine |
| 9 | Steuerung | J1, J3 | Buchsenleiste 1 × 22, RM 2,54 | — | 2 | Conrad | 1303424-62 | J1 + eine J3-Reihe |
| 10 | Steuerung | X1, XL5, XL6, XR5, XR6 | Schraubklemme 2-pol., RM 5,08, 13,5 A | Phoenix MKDS 1,5/2-5,08 | 5 | Bürklin | 63P4164 | Phoenix-Artikelnr. 1715721; X1 (12 V) + 4 × Lastweg |
| 11 | Steuerung | J4 | Stiftleiste 1 × 10 RM 2,54 | — | 1 | Bürklin | 59F6792 | J4 (LED-Stecker Frontplatte) |
|  | Steuerung |  | Dupont-Flachband 40-pol. Buchse–Buchse 20 cm | Typ „20CM Female to Female“ | 1 | eBay | 397463959240 | für J4 → LEDs, 10 Adern abtrennen |
| 12 | Passiv | R9–R16, R19 | Metallfilm 4,7 kΩ 0207 1 % | beliebig | 10 | Bürklin | 29E9414 | R9–R16, R19 (9 benötigt) |
| 13 | Passiv | R17 | Metallfilm 33 kΩ 0207 1 % | beliebig | 10 | Bürklin | 29E9434 | R17 (1 benötigt) |
| 14 | Passiv | R18 | Metallfilm 10 kΩ 0207 1 % | beliebig | 10 | Bürklin | 30E389 | R18 (1 benötigt) |
| 15 | Passiv | C1, C3 | Keramik 100 nF, RM 5,08 | X7R, 50 V, RM 5,08 (z. B. KEMET C322C104K5R5TA) | 10 |  |  | C1, C3 (2 benötigt) |
| 16 | Passiv | C2 | Elko 100 µF 25 V, RM 2,5, Ø 6,3 | Panasonic EEU-FR1E101 | 1 | Conrad | 3063469-62 | C2 |
| 17 | Passiv | D1 | Schottky-Diode 1 A | 1N5819 | 1 | Bürklin | 26S9125 | D1 Verpolschutz |
| 18 | Passiv | F1 | Polyfuse 0,5 A hold | Littelfuse RXEF050 | 1 | Reichelt | LITT RXEF050 | F1 |
| 19 | Front |  | LED 5 mm blau | beliebig | 4 |  |  | K1–K4 (Signal) |
| 20 | Front |  | LED 5 mm rot | beliebig | 2 |  |  | K5/K6 (Last ab) |
|  | Front |  | LED 5 mm gelb | beliebig | 2 |  |  | K7/K8 (4 Ω) |
| 21 | Front |  | LED 5 mm grün | beliebig | 1 |  |  | 12 V |
| 22 | Front |  | LED-Fassung 5 mm, Snap-In, PA66 schwarz | TRU COMPONENTS TC-10874496 | 15 | Conrad | 2718624-62 | Mindestmenge 15. Bohrungsdurchmesser und max. Plattenstärke vor dem Bohren im Datenblatt prüfen |
| 23 | Front |  | Cinch-Einbaubuchse isoliert, weiß (Kanal L) | REAN NYS367-9 | 2 | Bürklin | 60F168 | DUT IN L, DUT OUT L |
| 24 | Front |  | Cinch-Einbaubuchse isoliert, rot (Kanal R) | REAN NYS367-2 | 2 | Bürklin | 60F175 | DUT IN R, DUT OUT R |
| 25 | Front/Rück |  | BNC-Einbaubuchse isoliert, 50 Ω, Lötanschluss | Telegärtner J01001A1222 | 6 | eBay | 267125731261 | Hersteller-Nr. 100023405. 2 × Front (DUT OUT L/R parallel zu Cinch, für P78), 4 × Rück (UPA) |
| 26 | Front/Rück |  | 4-mm-Einbaubuchse vollisoliert, 10er (5 rot, 5 schwarz), Lötfahne | ikarex-shop | 1 | eBay | 224613253005 | rot: AMP L+/R+ (vorn), 8 Ω L/R (hinten); schwarz: AMP L−/R− (vorn), Rück L/R (hinten). Je 1 Reserve. Isolation zum Gehäuse messen (OL) |
| 27 | Front/Rück |  | 4-mm-Einbaubuchse vollisoliert, blau | passend zu Pos. 34 | 2 | eBay | 225599066197 | 4 Ω L/R (hinten) |
| 29 | Rück |  | Hohlstecker-Einbaubuchse 5,5/2,1 mm, isoliert | Lumberg NEB/J 21 R | 1 | Bürklin | 40F1327 |  |
| 30 | Rück |  | USB-C-Einbaubuchse (M3-Schraubflansch) auf Micro-USB-Stecker, 0,3 m | Plinkwirekb (Amazon) | 1 | Amazon |  | Micro-Stecker auf Port „USB“ des DevKit (nicht „UART“); Lieferung ca. 10.12. |
| 31 | Rück |  | Steckernetzteil 12 V / 1,5 A, 5,5/2,1 mm | Mean Well GST18E12-P1J | 1 | Conrad | 1439183-62 | versorgt nur die Relaisspulen |
| 32 | Innen |  | Koaxkabel RG174, 50 Ω (Meter) | beliebig | 3 | Conrad | 600841-62 | 8 Koax-Wege Buchse → Platine, Schirm nur an Platinenseite auf AGND |
| 33 | Innen |  | Litze 1,5 mm² rot (Meter) | beliebig | 2 | Conrad | 608876-62 | Lastweg |
| 34 | Innen |  | Litze 1,5 mm² schwarz (Meter) | beliebig | 2 | Conrad | 608773-62 | AMP− ↔ Rück direkt (nicht über Platine) |
| 35 | Innen |  | Litze 1,5 mm² blau (Meter) | beliebig | 1 | Conrad | 608805-62 | 4-Ω-Wege |
| 36 | Innen |  | Litze 0,25 mm² (Meter) | beliebig | 5 | Conrad | 608136-62 | LEDs, 12 V |
| 37 | Innen |  | Ringkabelschuh M4 für 1,5 mm² | beliebig | 10 |  |  | an den SEB-Buchsen |
| 38 | Innen | MH1 | Lötöse M3 Messing (+ M3-Schraube, Mutter, Zahnscheibe aus Bestand) | beliebig | 1 | Bürklin | 12H526 | einziger Massepunkt AGND → Gehäuse (MH1). Eloxal an der Auflage blank kratzen, Zahnscheibe unter die Öse |
| 39 | Innen |  | Schrumpfschlauch-Sortiment | beliebig | 1 | Bürklin |  |  |
| 40 | Optional |  | USB-Isolator ADuM3160 (USB-A Stecker → USB-A Buchse) | GERUI | 1 | Amazon |  | PC → Isolator → Kabel → Box. Falls Schalter vorhanden: Full Speed (12 Mbit/s). Trennt PC-Masse von der Steuerseite |
| 41 | Zubehör |  | BNC-BNC-Kabel RG59 (75 Ω) 0,5 m | Goobay 50413 | 4 | Conrad | 811279974-62 | UPA GEN/IN ↔ Box; 75 Ω bei Audio egal |
| 42 | Zubehör |  | Cinch-Kabel 1 m (Paar) | beliebig | 2 | Bürklin |  | Box ↔ Prüfling |
| 47 | Zubehör |  | 4-mm-Bananenstecker (Löt- oder Schraubanschluss, für 1,5–2,5 mm²), 4 rot + 2 schwarz | beliebig | 6 | eBay | 178104469261 | 6 Leitungen 1,5 mm² Box-Rückseite → Lastwiderstände (an RX24-Lötfahnen angelötet): 8 Ω L, 4 Ω L, Rück L, dito R. Litze aus Pos. 33–35 (+3 m) |
| 51 | Zubehör |  | USB-Kabel USB-A Stecker ↔ USB-C Stecker, 1–1,5 m | beliebig | 1 | Amazon |  | vom Isolator (USB-A) zur USB-C-Buchse an der Box-Rückwand |

**Nicht enthalten:** Messplatz-Zubehör, das meist schon vorhanden ist (Sicherheitsmessleitungen, Abgreifklemmen, BNC-auf-4-mm-Adapter, DIN-Adapter), sowie die Lastwiderstände. Preise sind bewusst weggelassen.

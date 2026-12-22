#!/usr/bin/env python3
"""Druckbogen (3x3 Karten, auf A4 hochkant um 90° gedreht) mit Aufgabenkarten für Krazy Wordz (inoffiziell).

Querformat 88 x 63 mm (Pokémon-Karte quer), passt vor eine alte Karte in Hüllen 66 x 92 mm.
Wie im Original steht die Aufgabe zweimal auf der Karte, die untere Hälfte auf dem Kopf,
damit man sie von beiden Seiten des Tischs lesen kann.
Aufruf:  python3 karten.py [karten.txt] [ausgabe.pdf] [--leer N]
"""
import argparse
from pathlib import Path

from reportlab import rl_config
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HIER = Path(__file__).parent

# Kategorie -> (Farbe, Symbol, Schriftfarbe auf der Farbfläche)
KATEGORIEN = {
    "Namen": ("#D7263D", "\U0001F464", "#FFFFFF"),
    "Sprachen": ("#1B7FD6", "\U0001F4AC", "#FFFFFF"),
    "Geräusche": ("#F28C28", "\U0001F50A", "#FFFFFF"),
    "Erfindungen": ("#8E44AD", "\U0001F4A1", "#FFFFFF"),
    "Tiere & Pflanzen": ("#2E9E5B", "\U0001F43E", "#FFFFFF"),
    "Essen & Trinken": ("#D63384", "\U0001F374", "#FFFFFF"),
    "Orte": ("#8B5E3C", "\U0001F5FA", "#FFFFFF"),
    "Alltag & Schule": ("#E5A800", "\U0001F392", "#2A2116"),
    "Fantasy & Weltall": ("#3A2E7A", "\U0001F52E", "#FFFFFF"),
    "Sport & Spiel": ("#0FA3A3", "⚽", "#FFFFFF"),
}
LEER = ("#9AA0A6", "✏", "#FFFFFF")
ERSATZ = ["#5C6BC0", "#26A69A", "#EF6C00", "#6D4C41"]

KARTE_B, KARTE_H = 88 * mm, 63 * mm
SPALTEN, ZEILEN = 3, 3
RAND = 2.5 * mm          # weißer Rand rund um die Karte (Schneidetoleranz)
RADIUS = 3.5 * mm
STREIFEN = 5 * mm        # Farbstreifen an der Außenkante jeder Hälfte
TEXT = HexColor("#1D1D2B")

# Schriften liegen im Ordner schriften/ (SIL Open Font License), damit es auf jedem System gleich aussieht.
SCHRIFTEN_ORDNER = HIER / "schriften"
SCHRIFTEN = {
    "Text": "InterDisplay-ExtraBold.ttf",
    "Kopf": "InterDisplay-Black.ttf",
    "Klein": "Inter-SemiBold.ttf",
    "Symbol": "NotoEmoji-Regular.ttf",
}


def schrift_pfad(datei):
    pfad = SCHRIFTEN_ORDNER / datei
    if not pfad.exists():
        raise SystemExit(f"Schrift fehlt: {pfad}")
    return str(pfad)


def schriften_laden():
    for name, datei in SCHRIFTEN.items():
        pdfmetrics.registerFont(TTFont(name, schrift_pfad(datei)))


def karten_lesen(pfad):
    karten, kategorie = [], None
    for zeile in Path(pfad).read_text(encoding="utf-8").splitlines():
        zeile = zeile.strip()
        if zeile.startswith("## "):
            kategorie = zeile[3:].strip()
        elif zeile and not zeile.startswith("#"):
            if kategorie is None:
                raise SystemExit(f"Karte ohne Kategorie: {zeile}")
            karten.append((kategorie, zeile))
    return karten


def stil(kategorie):
    if kategorie in KATEGORIEN:
        return KATEGORIEN[kategorie]
    namen = sorted(set(KATEGORIEN) | {kategorie})
    return (ERSATZ[namen.index(kategorie) % len(ERSATZ)], "★", "#FFFFFF")


def umbrechen(text, groesse, breite):
    """Umbruch an Leerzeichen und nach Bindestrichen (Eishockey-|Torwarts)."""
    teile = []  # (Stück, Leerzeichen davor?)
    for wort in text.split():
        stuecke = wort.split("-")
        for i, st in enumerate(stuecke):
            teile.append((st + ("-" if i < len(stuecke) - 1 else ""), i == 0))
    zeilen, aktuell = [], ""
    for st, leer in teile:
        probe = (aktuell + (" " if leer else "") + st) if aktuell else st
        if aktuell and pdfmetrics.stringWidth(probe, "Text", groesse) > breite:
            zeilen.append(aktuell)
            aktuell = st
        else:
            aktuell = probe
    zeilen.append(aktuell)
    return zeilen


def text_einpassen(text, breite, hoehe, gross=15, klein=8):
    """Größte Schrift, bei der der Text in den Kasten passt, ohne Wörter zu trennen."""
    groesse = gross
    while groesse >= klein:
        zeilen = umbrechen(text, groesse, breite)
        breiteste = max(pdfmetrics.stringWidth(z, "Text", groesse) for z in zeilen)
        if breiteste <= breite and len(zeilen) * groesse * 1.15 <= hoehe:
            return groesse, zeilen
        groesse -= 0.5
    return klein, umbrechen(text, klein, breite)


def haelfte(c, ix, iy, ib, ih, kategorie, text, farbe, kopf_schrift):
    """Obere Hälfte zeichnen: Farbstreifen außen, Aufgabe darunter."""
    # Farbstreifen mit Kategorie
    c.setFillColor(farbe)
    c.rect(ix, iy + ih - STREIFEN, ib, STREIFEN, fill=1, stroke=0)
    c.setFillColor(HexColor(kopf_schrift))
    c.setFont("Kopf", 6)
    c.drawString(ix + 4 * mm, iy + ih - STREIFEN / 2 - 0.75 * mm, kategorie.upper(), charSpace=0.8)

    # Aufgabe zwischen Streifen und Mittellinie
    innen = 5 * mm
    oben = iy + ih - STREIFEN - 1.2 * mm
    unten = iy + ih / 2 + 2.2 * mm
    if text:
        groesse, zeilen = text_einpassen(text, ib - 2 * innen, oben - unten)
        leading = groesse * 1.15
        mitte = (oben + unten) / 2
        start = mitte + (len(zeilen) - 1) * leading / 2 - groesse * 0.36
        c.setFillColor(TEXT)
        c.setFont("Text", groesse)
        for i, z in enumerate(zeilen):
            c.drawCentredString(ix + ib / 2, start - i * leading, z)
    else:
        c.setStrokeColor(HexColor("#C9CDD2"))
        c.setLineWidth(0.6)
        for ly in (oben - 8 * mm, oben - 15 * mm):
            c.line(ix + innen, ly, ix + ib - innen, ly)


def karte(c, x, y, kategorie, text):
    farbe_hex, symbol, kopf_schrift = stil(kategorie)
    farbe = HexColor(farbe_hex)
    ix, iy = x + RAND, y + RAND
    ib, ih = KARTE_B - 2 * RAND, KARTE_H - 2 * RAND
    cx, cy = ix + ib / 2, iy + ih / 2

    c.setFillColor(white)
    c.roundRect(ix, iy, ib, ih, RADIUS, fill=1, stroke=0)

    # beide Hälften, auf die abgerundete Fläche beschnitten
    c.saveState()
    pfad = c.beginPath()
    pfad.roundRect(ix, iy, ib, ih, RADIUS)
    c.clipPath(pfad, stroke=0, fill=0)
    haelfte(c, ix, iy, ib, ih, kategorie, text, farbe, kopf_schrift)
    c.translate(cx, cy)
    c.rotate(180)
    c.translate(-cx, -cy)
    haelfte(c, ix, iy, ib, ih, kategorie, text, farbe, kopf_schrift)
    c.restoreState()

    # Mittellinie mit Symbol
    c.setStrokeColor(farbe)
    c.setLineWidth(0.7)
    luecke = 4.6 * mm
    c.line(ix + 8 * mm, cy, cx - luecke, cy)
    c.line(cx + luecke, cy, ix + ib - 8 * mm, cy)
    c.setFillColor(farbe)
    c.circle(cx, cy, 3.4 * mm, fill=1, stroke=0)
    c.setFillColor(HexColor(kopf_schrift))
    c.setFont("Symbol", 8.5)
    c.drawCentredString(cx, cy - 1.05 * mm, symbol)

    # Rahmen
    c.setStrokeColor(farbe)
    c.setLineWidth(1.6)
    c.roundRect(ix, iy, ib, ih, RADIUS, fill=0, stroke=1)


def schnittmarken(c, x0, y0):
    breite, hoehe = SPALTEN * KARTE_B, ZEILEN * KARTE_H
    c.setStrokeColor(HexColor("#000000"))
    c.setLineWidth(0.3)
    lang, abstand = 5 * mm, 1.5 * mm
    for i in range(SPALTEN + 1):
        x = x0 + i * KARTE_B
        c.line(x, y0 - abstand, x, y0 - abstand - lang)
        c.line(x, y0 + hoehe + abstand, x, y0 + hoehe + abstand + lang)
    for j in range(ZEILEN + 1):
        y = y0 + j * KARTE_H
        c.line(x0 - abstand, y, x0 - abstand - lang, y)
        c.line(x0 + breite + abstand, y, x0 + breite + abstand + lang, y)
    # feine Schnittlinien zwischen den Karten (für die Schere)
    c.setStrokeColor(HexColor("#D5D5D5"))
    c.setLineWidth(0.25)
    for i in range(SPALTEN + 1):
        c.line(x0 + i * KARTE_B, y0, x0 + i * KARTE_B, y0 + hoehe)
    for j in range(ZEILEN + 1):
        c.line(x0, y0 + j * KARTE_H, x0 + breite, y0 + j * KARTE_H)


def fusszeile(c, seite, seiten, seite_b):
    c.setFont("Klein", 7)
    c.setFillColor(HexColor("#777777"))
    y = 4.5 * mm
    c.drawString(15 * mm, y, f"Fankarten für Krazy Wordz (inoffiziell) · Seite {seite}/{seiten} · "
                             "mit 100 % (tatsächliche Größe) drucken")
    # Kontrollmaß 50 mm
    x1, x2 = seite_b - 15 * mm - 50 * mm, seite_b - 15 * mm
    c.setStrokeColor(HexColor("#777777"))
    c.setLineWidth(0.5)
    c.line(x1, y + 1 * mm, x2, y + 1 * mm)
    c.line(x1, y, x1, y + 2 * mm)
    c.line(x2, y, x2, y + 2 * mm)
    c.drawCentredString((x1 + x2) / 2, y + 2 * mm, "50 mm")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("karten", nargs="?", default=HIER / "karten.txt")
    ap.add_argument("ausgabe", nargs="?", default=HIER / "krazy-wordz-fankarten.pdf")
    ap.add_argument("--leer", type=int, default=9, help="Anzahl Leerkarten am Ende (Standard 9)")
    args = ap.parse_args()

    schriften_laden()
    KATEGORIEN["Eigene Idee"] = LEER
    karten = karten_lesen(args.karten) + [("Eigene Idee", "")] * args.leer

    pro_seite = SPALTEN * ZEILEN
    seiten = -(-len(karten) // pro_seite)
    seite_b, seite_h = landscape(A4)
    x0 = (seite_b - SPALTEN * KARTE_B) / 2
    y0 = (seite_h - ZEILEN * KARTE_H) / 2 + 1.5 * mm

    # Nur FlateDecode, kein ASCII85 davor: Der CUPS-Filter pdftopdf (libcupsfilters 2.x) kann
    # verkettete Filter nicht lesen und druckt sonst leere Seiten.
    rl_config.useA85 = 0
    # Die Seite ist A4 hochkant, der Druckbogen darauf um 90° gedreht. So passt sie ohne
    # Einstellung im Druckdialog aufs Papier; ein Querformat-PDF wird je nach Programm und
    # Treiber doppelt gedreht und abgeschnitten.
    c = canvas.Canvas(str(args.ausgabe), pagesize=A4)
    c.setTitle("Fankarten für Krazy Wordz (inoffiziell)")
    for s in range(seiten):
        c.translate(A4[0], 0)
        c.rotate(90)
        schnittmarken(c, x0, y0)
        for i, (kategorie, text) in enumerate(karten[s * pro_seite:(s + 1) * pro_seite]):
            spalte, zeile = i % SPALTEN, i // SPALTEN
            karte(c, x0 + spalte * KARTE_B, y0 + (ZEILEN - 1 - zeile) * KARTE_H, kategorie, text)
        fusszeile(c, s + 1, seiten, seite_b)
        c.showPage()
    c.save()
    print(f"{len(karten)} Karten auf {seiten} Seiten -> {args.ausgabe}")


if __name__ == "__main__":
    main()

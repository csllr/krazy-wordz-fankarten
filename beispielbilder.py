#!/usr/bin/env python3
"""Beispielbilder für die README aus dem fertigen PDF erzeugen.

Aufruf:  python3 beispielbilder.py krazy-wordz-fankarten.pdf <tempordner> docs
Braucht pdftoppm (poppler-utils) und Pillow.
"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PDF, S, DOCS = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
DPI = 300; PX = DPI / 25.4

def karte(nr):
    """Karte Nr. (1-basiert) aus dem PDF ausschneiden, ohne Schneiderand."""
    seite, idx = (nr - 1) // 9 + 1, (nr - 1) % 9
    png = S / f"seite{seite}.png"
    if not png.exists():
        subprocess.run(["pdftoppm", "-r", str(DPI), "-png", "-singlefile", "-f", str(seite), "-l", str(seite),
                        PDF, str(png.with_suffix(""))], check=True)
    im = Image.open(png).rotate(-90, expand=True)  # Seite ist hochkant, der Bogen darauf gedreht
    x0, ytop = (297 - 264) / 2, 210 - ((210 - 189) / 2 + 1.5) - 189
    sp, ze = idx % 3, idx // 3
    x, y = x0 + sp * 88, ytop + ze * 63
    r = 2.5  # weißer Rand
    return im.crop(tuple(round(v * PX) for v in (x + r, y + r, x + 88 - r, y + 63 - r)))

def schrift(gr, fett=True):
    f = "InterDisplay-Bold.ttf" if fett else "Inter-Regular.ttf"
    return ImageFont.truetype(str(Path(__file__).parent / "schriften" / f), gr)

def runde_maske(size, r):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=255)
    return m

def schatten(bild, pos, w, h, r, versatz=8, blur=12):
    sh = Image.new("RGBA", bild.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pos[0] + versatz, pos[1] + versatz, pos[0] + w + versatz, pos[1] + h + versatz), r, fill=(0, 0, 0, 70))
    bild.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))

M = 8  # px pro mm
HG = (247, 245, 240, 255)
DUNKEL = (29, 29, 43)

def gedruckte_karte(nr, hoch=True):
    k = karte(nr).convert("RGBA").resize((83 * M, 58 * M), Image.LANCZOS)
    papier = Image.new("RGBA", (88 * M, 63 * M), (255, 255, 255, 255))
    papier.alpha_composite(k, (round(2.5 * M), round(2.5 * M)))
    return papier.rotate(90, expand=True) if hoch else papier

def platzhalter_rueckseite():
    """Neutraler Platzhalter für die Rückseite einer alten Sammelkarte (keine Original-Grafik)."""
    w, h = 63 * M, 88 * M
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=(32, 74, 150, 255))
    d.rounded_rectangle((22, 22, w - 23, h - 23), 18, fill=(22, 52, 112, 255))
    for i in range(-h, w, 34):
        d.line((i, 22, i + h, h + 22), fill=(28, 62, 128, 255), width=12)
    maske = runde_maske((w, h), 26)
    rahmen = Image.new("RGBA", (w, h), (0, 0, 0, 0)); rahmen.paste(im, (0, 0), maske)
    d = ImageDraw.Draw(rahmen)
    d.rounded_rectangle((22, 22, w - 23, h - 23), 18, outline=(32, 74, 150, 255), width=10)
    for i, (t, g) in enumerate((("Rückseite", 46), ("z. B. alte Pokémon-Karte", 32), ("(Platzhalter)", 26))):
        f = schrift(g, i < 2)
        tw = d.textlength(t, font=f)
        d.text(((w - tw) / 2, h / 2 - 70 + i * 58), t, font=f, fill=(255, 255, 255, 235))
    return rahmen

def huelle(inhalt):
    """Inhalt in eine Hülle 66 x 92 mm setzen (hochkant)."""
    w, h = 66 * M, 92 * M
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    im.alpha_composite(inhalt, ((w - inhalt.width) // 2, h - inhalt.height - 2 * M))
    glanz = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(glanz)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 10, fill=(225, 235, 245, 60), outline=(150, 165, 185, 255), width=3)
    d.polygon([(w * 0.55, 0), (w * 0.75, 0), (w * 0.25, h), (w * 0.05, h)], fill=(255, 255, 255, 45))
    d.line((0, 3, w, 3), fill=(120, 135, 160, 255), width=6)  # Öffnung
    im.alpha_composite(glanz)
    return im

def beschriftung(d, x, y, nummer, titel, text, breite):
    d.ellipse((x, y, x + 54, y + 54), fill=DUNKEL)
    f = schrift(32); tw = d.textlength(nummer, font=f)
    d.text((x + 27 - tw / 2, y + 7), nummer, font=f, fill="white")
    d.text((x + 70, y + 6), titel, font=schrift(36), fill=DUNKEL)
    zy = y + 70
    for zeile in text:
        d.text((x, zy), zeile, font=schrift(26, False), fill=(80, 80, 95)); zy += 36

# ---- Aufbau: Ausdruck, alte Karte, beides in der Hülle (Vorder- und Rückseite)
B, H = 2400, 1130
bild = Image.new("RGBA", (B, H), HG)
d = ImageDraw.Draw(bild)
oben = 230
vorne = gedruckte_karte(64)
hinten = platzhalter_rueckseite()
spalten = [60, 660, 1260, 1840]
for x, teil in ((spalten[0], vorne), (spalten[1], hinten)):
    schatten(bild, (x, oben), teil.width, teil.height, 26)
    bild.alpha_composite(teil, (x, oben))
for x, inhalt in ((spalten[2], vorne), (spalten[3], hinten)):
    hu = huelle(inhalt)
    schatten(bild, (x, oben - 30), hu.width, hu.height, 10)
    bild.alpha_composite(hu, (x, oben - 30))
beschriftung(d, spalten[0], 40, "1", "Ausdruck", ["ausgeschnitten, 88 × 63 mm", "hochkant drehen"], 500)
beschriftung(d, spalten[1], 40, "2", "Alte Sammelkarte", ["z. B. Pokémon, kommt dahinter,", "Rückseite nach außen"], 500)
beschriftung(d, spalten[2], 40, "3", "In der Hülle: vorne", ["Ausdruck zeigt nach vorn"], 500)
beschriftung(d, spalten[3], 40, "4", "… und hinten", ["alle Karten gleich"], 500)
f = schrift(26, False)
d.text((spalten[2], H - 75), "Hülle 66 × 92 mm, Öffnung oben. Auf dem Tisch liegt die Karte quer.", font=f, fill=(80, 80, 95))
bild.convert("RGB").save(DOCS / "aufbau.png", optimize=True)

# ---- Tisch: sechs Karten quer nebeneinander, wie im Spiel
nummern = [7, 22, 38, 64, 77, 146]
kb, kh = 88 * 7, 63 * 7
B2, H2 = 60 + 3 * (kb + 40) + 20, 60 + 2 * (kh + 40) + 20
tisch = Image.new("RGBA", (B2, H2), (38, 30, 28, 255))
for i, nr in enumerate(nummern):
    k = gedruckte_karte(nr, hoch=False).resize((kb, kh), Image.LANCZOS)
    x, y = 60 + (i % 3) * (kb + 40), 60 + (i // 3) * (kh + 40)
    schatten(tisch, (x, y), kb, kh, 12, 6, 10)
    tisch.alpha_composite(k, (x, y))
    rand = Image.new("RGBA", (kb, kh), (0, 0, 0, 0))
    ImageDraw.Draw(rand).rounded_rectangle((0, 0, kb - 1, kh - 1), 8, fill=(225, 235, 245, 40), outline=(170, 180, 195, 255), width=3)
    tisch.alpha_composite(rand, (x, y))
tisch.convert("RGB").save(DOCS / "beispielkarten.png", optimize=True)

# ---- Einzelkarte
karte(51).convert("RGB").save(DOCS / "karte.png", optimize=True)
print("ok")

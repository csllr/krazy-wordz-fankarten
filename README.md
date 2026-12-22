# Eigene Aufgabenkarten für Krazy Wordz: Generator und Beispielset (inoffizielles Fanprojekt)

Mit diesem Generator machst du eigene Aufgabenkarten für das Partyspiel **Krazy Wordz** von Ravensburger. Du schreibst
deine Aufgaben in eine Textdatei, eine pro Zeile, und das Python-Skript baut daraus ein druckfertiges PDF: 9 Karten
pro A4-Seite, mit Schnittmarken und Farben je Kategorie.

Als Beispiel ist ein komplettes Set mit **180 neuen Aufgaben** dabei, geeignet ab etwa 12 Jahren. Du kannst es direkt
[als PDF ausdrucken](krazy-wordz-fankarten.pdf), ohne etwas zu installieren, oder es umschreiben und ergänzen.

![Sechs Karten aus dem Beispielset, so wie sie im Spiel in der Tischmitte liegen](docs/beispielkarten.png)

> Inoffizielles Fanprojekt, nicht von Ravensburger. Du brauchst das Originalspiel (Buchstaben, Tableaus,
> Tippkarten). Die Texte sind neu geschrieben, es sind keine Originalkarten enthalten.

## Was der Generator macht

- **Gleiches Format wie das Original:** Querformat, die Aufgabe steht zweimal darauf, die untere Hälfte auf dem Kopf, damit man
  sie von beiden Seiten des Tischs lesen kann.
- **Text passt sich an:** Lange Aufgaben werden umbrochen und bei Bedarf kleiner gesetzt.
- **Kategorien:** Jede hat eine eigene Farbe und ein Symbol, neue kannst du selbst anlegen.
- **Leere Karten** zum Beschriften von Hand, so viele du willst.
- **Fertiger Druckbogen:** Schnittmarken, feine Schnittlinien und ein Kontrollmaß zum Nachmessen.
- **Format 88 × 63 mm**, so groß wie eine Sammelkarte. In einer Kartenhülle mit einer alten Sammelkarte dahinter wird
  aus dem Ausdruck eine [stabile Karte](#4-stabil-machen).

## 1. Karten erzeugen

Willst du nur das Beispielset drucken? Dann nimm das [fertige PDF](krazy-wordz-fankarten.pdf) und mach bei
[Schritt 2](#2-drucken) weiter.

### Aufgaben schreiben

Am einfachsten änderst du [karten.txt](karten.txt), dort stehen die Texte des Beispielsets. Du kannst auch eine eigene
Datei anlegen, zum Beispiel `meine-karten.txt`. `## ` beginnt eine Kategorie, jede weitere Zeile ist eine Karte:

```text
## Familie
Omas Geheimrezept gegen Schluckauf
Kosename für den Staubsauger

## Orte
Stadt, in der immer Montag ist
```

Leere Zeilen und Zeilen mit `#` am Anfang werden übersprungen.

### PDF bauen

Gebraucht wird Python 3 mit [ReportLab](https://www.reportlab.com/). Die Schriften [Inter](https://rsms.me/inter/)
und [Noto Emoji](https://fonts.google.com/noto/specimen/Noto+Emoji) liegen im Ordner `schriften/` bei, du musst sie
nicht installieren.

#### Linux

```sh
sudo dnf install python3-reportlab      # Fedora
sudo apt install python3-reportlab      # Debian, Ubuntu
python3 karten.py
```

#### Windows (ungetestet)

1. Python von [python.org](https://www.python.org/downloads/) installieren. Im Installer den Haken bei
   **„Add python.exe to PATH“** setzen. Alternativ in der Eingabeaufforderung: `winget install Python.Python.3.13`
2. Dieses Repo herunterladen: oben auf der GitHub-Seite **„Code“ → „Download ZIP“** und entpacken.
3. Im entpackten Ordner mit Rechtsklick **„Im Terminal öffnen“** wählen.
4. Einmalig ReportLab installieren, dann das PDF bauen:

   ```powershell
   py -m pip install -r requirements.txt
   py karten.py
   ```

#### Mac (ungetestet)

1. Python von [python.org](https://www.python.org/downloads/) installieren (oder mit Homebrew: `brew install python`).
2. Dieses Repo herunterladen: **„Code“ → „Download ZIP“** und entpacken.
3. Das Programm **Terminal** öffnen, `cd ` eintippen (mit Leerzeichen), den entpackten Ordner ins Fenster ziehen und
   Enter drücken.
4. Einmalig eine eigene Python-Umgebung mit ReportLab anlegen, dann das PDF bauen:

   ```sh
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   .venv/bin/python karten.py
   ```

   Später reicht `.venv/bin/python karten.py`.

### Optionen

```sh
python3 karten.py                                    # karten.txt -> krazy-wordz-fankarten.pdf
python3 karten.py meine-karten.txt meine-karten.pdf  # eigene Textdatei, eigenes PDF
python3 karten.py --leer 18                          # 18 statt 9 leere Karten, mit 0 keine
```

Unter Windows heißt der Befehl `py` statt `python3`, auf dem Mac `.venv/bin/python`.

### Eigene Kategorien

Eine neue Kategorie funktioniert sofort und bekommt automatisch eine Ersatzfarbe. Farbe und Symbol legst du in
[karten.py](karten.py) unter `KATEGORIEN` fest, in der Reihenfolge Farbe, Symbol, Schriftfarbe im Farbstreifen:

```python
"Musik": ("#C2185B", "🎵", "#FFFFFF"),
```

## Das Beispielset

**[krazy-wordz-fankarten.pdf](krazy-wordz-fankarten.pdf)** (21 Seiten) enthält 180 Aufgaben in 10 Kategorien und
9 leere Karten. Es ist sofort spielbar und zeigt, was für Aufgaben gut funktionieren:

| Kategorie | Beispiele |
|---|---|
| Namen | Name eines finnischen Eishockey-Torwarts · Name eines Piratenkapitäns ohne Schiff |
| Sprachen | „Hallo“ auf Elbisch · Fluch eines Zwergs, der sich auf den Daumen haut |
| Geräusche | Schnarchen eines Drachen · Geräusch, wenn man in Wackelpudding springt |
| Erfindungen | Zahnpasta für Vampire · Energydrink für Omas |
| Tiere & Pflanzen | Mischung aus Hamster und Igel · Kaktus, der Wasser spuckt |
| Essen & Trinken | Mensa-Essen, das keiner isst · Getränk auf einer Raumstation |
| Orte | Haltestelle, an der nie ein Bus hält · Vulkan auf Island |
| Alltag & Schule | Ausrede für vergessene Hausaufgaben · Jugendwort des Jahres 2040 |
| Fantasy & Weltall | Zauberspruch gegen Pickel · Planet, auf dem es nur Kekse gibt |
| Sport & Spiel | Yoga-Übung für Katzen · Wintersport mit Badewanne |

Alle Texte stehen in [karten.txt](karten.txt).

## Was du zum Basteln brauchst

- einen Drucker (Farbe ist schöner, Schwarzweiß geht auch)
- Papier A4, 100–120 g/m², ein Blatt für 9 Karten (normales 80-g-Papier geht auch, die Karte dahinter macht es stabil)
- Schneidemaschine (am schnellsten) oder Lineal, Cutter und Schneidematte, notfalls eine Schere
- etwas, das die Karten stabil macht, zum Beispiel pro Karte eine **Kartenhülle 66 × 92 mm** und eine **alte
  Sammelkarte 63 × 88 mm** als Einlage (mehr dazu und andere Möglichkeiten in [Schritt 4](#4-stabil-machen))

Für das ganze Beispielset sind das 21 Blatt, 189 Hüllen und 189 alte Karten (180 Aufgaben und 9 leere). Du kannst
auch nur einen Teil der Seiten drucken.

## 2. Drucken

Die Seiten im PDF sind A4 hochkant, der Druckbogen liegt darauf gedreht. Am Bildschirm steht er deshalb auf der
Seite, aufs Papier passt er ohne Drehen.

1. Ausrichtung **Hochformat** lassen bzw. **nicht auf Querformat** stellen, sonst wird der Bogen gedreht und
   abgeschnitten.
2. Größe **100 %** bzw. **„Tatsächliche Größe“** wählen, **nicht** „An Seite anpassen“.
3. Nur **einseitig** drucken.
4. Erst eine Probeseite drucken und nachmessen: Die Linie **„50 mm“** am Rand muss genau 5 cm lang sein, eine Karte
   genau 88 × 63 mm. Stimmt das, alle Seiten drucken.

Wo die Einstellung steckt (nicht auf jedem System getestet):

- **Windows, Adobe Acrobat Reader:** Datei → Drucken, unter „Seitenanpassung und Optionen“ **„Tatsächliche Größe“**
  wählen, Ausrichtung **Hochformat** oder **automatisch**.
- **Windows, PDF im Browser (Edge, Chrome, Firefox):** im Druckdialog bei „Skalierung“ bzw. „Größe“ **100** oder
  **„Tatsächliche Größe“** einstellen, nicht „An Seite anpassen“ oder „An druckbaren Bereich anpassen“.
- **Mac, Vorschau:** Ablage → Drucken, „Details einblenden“, **„Skalieren: 100 %“** und Ausrichtung **hoch**. Nicht
  „Größe anpassen: An Seite anpassen“ wählen.
- **Linux, Dokumentenbetrachter (Papers, Evince):** im Reiter „Seitenbehandlung“ **Seitenskalierung „Kein“**,
  Ausrichtung unter „Seite einrichten“ auf **Hochformat** lassen.

![Ein Druckbogen mit 9 Karten und Schnittmarken](docs/bogen.png)

## 3. Schneiden

Die Karten liegen ohne Abstand aneinander. Pro Bogen reichen deshalb **4 Schnitte längs und 4 quer**, jeweils von
Schnittmarke zu Schnittmarke am Rand. Die feinen grauen Linien helfen beim Schneiden mit der Schere. Jede Karte hat
einen weißen Rand von 2,5 mm, ein Millimeter daneben fällt also nicht auf.

Tipp: Mit der Schneidemaschine kann man mehrere Bögen auf einmal schneiden, wenn sie genau übereinanderliegen.

## 4. Stabil machen

Ein Ausdruck auf Papier allein ist zu dünn und scheint durch. Es gibt mehrere Wege, daraus eine richtige Karte zu
machen. Wichtig ist nur, dass am Ende alle Karten von hinten gleich aussehen. Einfach Kartenhüllen im Standardformat **66 × 92 mm** nehmen, vorne der Ausdruck, dahinter eine
alte Sammelkarte im Format **63 × 88 mm**, zum Beispiel aussortierte Pokémon-Karten. Die Karte macht den Ausdruck steif, und ihre Rückseite ist die einheitliche Rückseite des Stapels.

![Aufbau: Ausdruck vorne, alte Sammelkarte dahinter, beides in der Hülle](docs/aufbau.png)

1. Den Ausdruck **hochkant** drehen. Die Hülle ist hochkant, die Karte liegt im Spiel quer.
2. Ausdruck mit der Schrift nach vorn in die Hülle schieben.
3. Die alte Karte dahinter schieben, **mit ihrer Rückseite nach außen**, also Vorderseite an Vorderseite.
4. Fertig: Vorne liest man die Aufgabe, hinten sehen alle Karten gleich aus.

Der Ausdruck ist genau so groß wie eine Sammelkarte im Standardformat und rutscht in der Hülle nicht herum.

### Andere Möglichkeiten

- **Hüllen mit farbiger, blickdichter Rückseite:** Dann ist die Rückseite schon einheitlich. Als Einlage reicht
  irgendeine Karte oder ein Stück Pappe in 63 × 88 mm, damit der Ausdruck steif wird.
- **Ohne Hüllen:** auf dünnen Karton drucken (200–250 g/m², wenn der Drucker das kann) oder den Ausdruck auf Pappe
  kleben. Die Rückseite ist dann einfach weiß.

## 5. Spielen

Gespielt wird nach den normalen Regeln von Krazy Wordz, statt der Originalkarten (oder zusätzlich) nimmst du die neuen.
Die Originalkarten haben eine andere Rückseite. Wer beide Stapel mischen will, steckt sie am besten ebenfalls in
Hüllen mit der gleichen Einlage, sofern sie hineinpassen. Sonst spielt man einfach mit einem Stapel.

Die leeren Karten sind für spontane Ideen am Spieltisch: die Aufgabe in beide Hälften schreiben, die untere auf dem Kopf.

## Mitmachen

Ideen für neue Karten und Verbesserungen am Generator sind willkommen, gern als Issue oder Pull Request.

Die Bilder in `docs/` erzeugt `beispielbilder.py` aus dem PDF des Beispielsets (braucht zusätzlich Pillow und
`pdftoppm` aus Poppler).

## Lizenz

- Kartentexte, PDF und Bilder: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.de),
  also frei zum Ausdrucken, Weitergeben und Verändern, aber nicht zum Verkaufen.
- Programmcode (`karten.py`, `beispielbilder.py`): MIT, siehe [LICENSE](LICENSE).
- Schriften in `schriften/`: SIL Open Font License 1.1, siehe die Lizenzdateien dort.

Krazy Wordz ist eine Marke der Ravensburger Verlag GmbH, Pokémon eine Marke von Nintendo, Creatures und GAME FREAK.
Dieses Projekt steht mit keinem dieser Unternehmen in Verbindung. Die Rückseite in der Abbildung ist ein Platzhalter.

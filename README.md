# Textile Pattern Studio v0.4.0

## Start in PyCharm
Bestehende funktionierende .venv weiterverwenden. Vor dem Austausch die Version 0.3.1 sichern. Die sieben Python-Dateien im bestehenden Projektordner ersetzen. NumPy und Pillow werden direkt verwendet. Vor dem Start im PyCharm-Terminal: python -m pip install -r requirements.txt. main.py starten (Project Default Interpreter). Keine Neuinstallation nötig, wenn py5 bereits funktioniert.

## Bedienung
- Projektname oben anklicken, tippen und mit Enter oder Klick ausserhalb bestätigen. Escape verwirft die Eingabe (sofern py5 Escape nicht selbst abfängt). Stern bedeutet ungespeicherte Änderungen.
- Home: leeres unverändertes Projekt kann ohne Nachfrage ersetzt werden.
- Motiv: Punkte setzen, abschliessen, verschieben; Darstellung umschalten.
- Muster: Schieberegler ziehen, +/- für Einerschritte, Zahlenfeld anklicken und Zahl eingeben. Enter oder Klick ausserhalb übernimmt die Zahl; ungültige Eingaben behalten den bisherigen Wert. Werte werden auf 40–800 px begrenzt.
- Motivgrösse 25–200 %, Ansichtszoom 10–400 %. Zoom verändert keine Projektdaten im Sinne der Sicherheitsabfrage. Zoomzentrum ist die Mitte der Arbeitsfläche.
- Kontur/Füllung gilt in beiden Arbeitsansichten.
- Beenden über die interne Schaltfläche.

## Grenzen
Noch keine Dateispeicherung, mehrere Formen oder vollständige Selbstüberschneidungsprüfung. Fensterkreuz/Escape nicht gegen Datenverlust abgesichert. Bei allen Zoomstufen wird dieselbe Rapportkachel periodisch abgetastet. Sehr kleine Motive können rasterbedingt an Details verlieren; bei hoher Vergrösserung können Rasterkanten sichtbar werden. Version 0.3.1 wurde praktisch getestet; v0.4.0 benötigt einen neuen grafischen Test.

## Neu in v0.2.1
- Zoomregler: linke Hälfte 1–100 %, rechte Hälfte 100–400 %.
- Zoom zurücksetzen: nur Ansicht auf 100 %.
- Muster zurücksetzen: X/Y je 150 px, Motivgrösse und Zoom je 100 %. Motiv, Füllung und Name bleiben erhalten. Keine Sicherheitsabfrage für diesen Reset.
- Vorschau wird nur bei Änderungen neu berechnet; bei kleinen Zoomwerten wird eine Rapportkachel wiederverwendet.

## Neu in v0.2.2
- Einheitlicher Pillow/NumPy-Rasterweg ohne py5 create_graphics oder dispose.
- Kachel wird nur bei Motiv-, Abstands-, Skalierungs- oder Füllungsänderungen neu erzeugt. Zoom verwendet dieselbe Kachel mit Vorfilterung.
- Historisch: DEBUG unter der Vorschau: aktuelle FPS und Dauer der letzten Neuberechnung inklusive Bildübergabe; Kachelzeit ist die letzte Kachelerzeugung.
- Zoom 1–400 % bleibt experimentell bis zum grafischen Test.
- Direkte Mausjustierung und motivbezogene Abstände sind spätere Erweiterungen.

## Neu in v0.2.3
- X (blau), Y (orange), XY (grün) ziehen: Rapportabstände direkt ändern. Mausdelta wird durch den Zoom geteilt. Kein Sprung beim Anklicken.
- Anfasspunkte sind standardmässig sichtbar; Schaltfläche unter der Vorschau blendet sie aus. Bei sehr kleinen/grossen Abständen werden ihre Positionen begrenzt und sind dann schematisch. Bei langen Wegen ggf. erneut anfassen oder Zahlenfeld nutzen.
- F3 schaltet die standardmässig ausgeblendete Diagnose um.
- Zoomregler 10–400 %, Mitte 100 %.
- Aktionsbezogene Sicherheitsdialoge. Rasterberechnung und Reset unverändert.
- Motivbezogene Abstände bleiben geplant.

## Neu in v0.3.0
- In der Musteransicht oben rechts zwischen Farben und Rapport wechseln. Die Vorschau bleibt sichtbar. Vier Farbfelder auswählen und RGB-Regler (0–255) ziehen. Die Füll- und Konturfarbe gelten auch in der Motivansicht.
- Farbvariation einschalten, Intervall 2–8 und Richtung wählen. Jede n-te Spalte (horizontal), Zeile (vertikal) oder Diagonale (Spalte + Zeile) erhält die alternative Füllfarbe. Das zentrale Motiv hat Index 0; die alternative Farbe beginnt bei Index n−1. Im Konturmodus ist die alternative Füllung nicht sichtbar.
- Muster zurücksetzen stellt auch alle Farben, Variation aus, Intervall 3 und Richtung horizontal wieder her. Motivpunkte, Name und Füllmodus bleiben erhalten. Zoom zurücksetzen ändert nur die Ansicht.
- Die Farbkachel umfasst die vollständige Farbperiode. Ihre Rasterdimension ist auf 1600 Pixel je Achse begrenzt; bei grossen Perioden kann die Vorschau deshalb gröber erscheinen. Keine zusätzlichen Bibliotheken.
- Der Hinweistext innerhalb der Vorschau entfällt. Anfasspunkte und F3 bleiben erhalten.

## KI-Deklaration
Der Quellcode wurde mit ChatGPT (OpenAI, GPT-6.2) auf Grundlage der bisherigen KI-unterstützten Versionen erstellt bzw. überarbeitet. Die Projektleitung definiert Anforderungen, trifft Gestaltungsentscheidungen und führt die praktische Validierung durch. Alle Python-Dateien tragen eine KI-Kennzeichnung; neue zentrale Farbcode-Abschnitte sind zusätzlich markiert. Diese Deklaration ersetzt keine allfälligen institutionellen Vorgaben zum Leistungsnachweis.

## Prüfstatus v0.3.1
Syntax und unabhängige Raster-/Logiktests durchgeführt. Grafischer Start und tatsächliche Bedienbarkeit in py5 auf dem Zielrechner bleiben offen.


## Neu in v0.3.1
- Drei Einstellungsbereiche: Rapport, Farben und Drehung. Drehung enthält auch den Versatz.
- Globale Rotation −180 bis +180 Grad, positive Winkel im Uhrzeigersinn. Schnellauswahl −90, 0, 90, 180 Grad.
- Drehregel separat aktivieren: zusätzlicher Winkel, Intervall 2–8, Richtung horizontal, vertikal oder diagonal. Farb- und Drehregel sind unabhängig; Winkel werden addiert.
- Versatz jeder zweiten Zeile (horizontal) oder Spalte (vertikal), 0–100 % des jeweiligen Rapportabstands. Indizes bleiben bei Versatz unverändert. Bei 100 % können sich Farb- und Drehfolgen gegenüber 0 % verschieben.
- Konturdicke 0–10 px, Standard 1 px; 0 blendet die Kontur aus. Dicke skaliert mit Motivgrösse und Zoom. Im Raster können dünne Linien auf mindestens einen Rasterpixel gerundet werden. Ohne Füllung und Kontur ist das Motiv unsichtbar (Punkte bleiben in der Motivansicht bearbeitbar).
- Farben zurücksetzen: vier Farben, Konturdicke und Farbregel; Geometrie und Zoom bleiben erhalten. Muster zurücksetzen: zusätzlich Rotation 0, Drehregel aus, Zusatzwinkel 180, Intervall 2, Richtung horizontal, Versatz 0, Zeilenversatz. Motiv, Name und Füllmodus bleiben erhalten.
- Gemeinsame Rapportperiode aus dem kleinsten gemeinsamen Vielfachen der aktiven Regeln und gegebenenfalls der Versatzperiode 2. Die Kachel bleibt auf 1600 Pixel pro Achse begrenzt. Bei grossen kombinierten Perioden (z.B. 7 und 8 diagonal) kann die Darstellung deutlich gröber werden. Die Regel bleibt mathematisch periodisch. Die Anfasspunkte steuern weiterhin die Grundabstände, nicht die verschobenen Zentren.
- Keine zusätzlichen Bibliotheken. Neue Codeblöcke mit KI-Kennzeichnung und deutschen Kommentaren.

## Neu in v0.4.0
- Die drei Register Rapport, Farben und Ausrichtung haben einheitliche Überschriften und Reset-Schaltflächen. Die Konturdicke erscheint nur bei ausgewählter Kontur.
- Rapport zurücksetzen: Abstände, Motivgrösse und Zoom. Farben zurücksetzen: RGB-Farben, Konturdicke und Farbregel. Ausrichtung zurücksetzen: Drehung, Drehregel und Versatz. Alles zurücksetzen: alle drei Bereiche nach Bestätigung. Name, Motivpunkte und Füllmodus bleiben erhalten. Der separate Zoomreset entfällt.
- Muster-PNG exportiert die sichtbare Musterfläche (760 × 610 Pixel), Kachel-PNG die vollständige periodische Rasterkachel unabhängig vom Zoom (maximal 1600 Pixel pro Achse). Beide enthalten keine Bedienhilfen.
- Dateidialog mit Projektname und passendem Namenszusatz. PNG-Export ist keine Projektspeicherung; der Änderungsstatus bleibt unverändert. Tkinter gehört zur Python-Standardbibliothek, muss aber in der Python-Installation verfügbar sein.
- Die früheren Versionsabschnitte dokumentieren den historischen Entwicklungsstand, nicht die aktuelle Bedienung.

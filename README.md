# Textile Pattern Studio v0.2.2

## Start in PyCharm
Bestehende funktionierende .venv weiterverwenden. Vor dem Austausch die Version 0.2 sichern. Die sieben Python-Dateien im bestehenden Projektordner ersetzen. NumPy und Pillow werden direkt verwendet. Vor dem Start im PyCharm-Terminal: python -m pip install -r requirements.txt. main.py starten (Project Default Interpreter). Keine Neuinstallation nötig, wenn py5 bereits funktioniert.

## Bedienung
- Projektname oben anklicken, tippen und mit Enter oder Klick ausserhalb bestätigen. Escape verwirft die Eingabe (sofern py5 Escape nicht selbst abfängt). Stern bedeutet ungespeicherte Änderungen.
- Home: leeres unverändertes Projekt kann ohne Nachfrage ersetzt werden.
- Motiv: Punkte setzen, abschliessen, verschieben; Darstellung umschalten.
- Muster: Schieberegler ziehen, +/- für Einerschritte, Zahlenfeld anklicken und Zahl eingeben. Enter oder Klick ausserhalb übernimmt die Zahl; ungültige Eingaben behalten den bisherigen Wert. Werte werden auf 40–800 px begrenzt.
- Motivgrösse 25–200 %, Ansichtszoom 1–400 %. Zoom verändert keine Projektdaten im Sinne der Sicherheitsabfrage. Zoomzentrum ist die Mitte der Arbeitsfläche.
- Kontur/Füllung gilt in beiden Arbeitsansichten.
- Beenden über die interne Schaltfläche.

## Grenzen
Noch keine Dateispeicherung, mehrere Formen oder vollständige Selbstüberschneidungsprüfung. Fensterkreuz/Escape nicht gegen Datenverlust abgesichert. Bei allen Zoomstufen wird dieselbe Rapportkachel periodisch abgetastet. Sehr kleine Motive können rasterbedingt an Details verlieren; bei hoher Vergrösserung können Rasterkanten sichtbar werden. Grafischer py5-Start und reale Performance nicht geprüft.

## Neu in v0.2.1
- Zoomregler: linke Hälfte 1–100 %, rechte Hälfte 100–400 %.
- Zoom zurücksetzen: nur Ansicht auf 100 %.
- Muster zurücksetzen: X/Y je 150 px, Motivgrösse und Zoom je 100 %. Motiv, Füllung und Name bleiben erhalten. Keine Sicherheitsabfrage für diesen Reset.
- Vorschau wird nur bei Änderungen neu berechnet; bei kleinen Zoomwerten wird eine Rapportkachel wiederverwendet.

## Neu in v0.2.2
- Einheitlicher Pillow/NumPy-Rasterweg ohne py5 create_graphics oder dispose.
- Kachel wird nur bei Motiv-, Abstands-, Skalierungs- oder Füllungsänderungen neu erzeugt. Zoom verwendet dieselbe Kachel mit Vorfilterung.
- DEBUG unter der Vorschau: aktuelle FPS und Dauer der letzten Neuberechnung inklusive Bildübergabe; Kachelzeit ist die letzte Kachelerzeugung.
- Zoom 1–400 % bleibt experimentell bis zum grafischen Test.
- Direkte Mausjustierung und motivbezogene Abstände sind spätere Erweiterungen.

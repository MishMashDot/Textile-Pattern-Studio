# Textile Pattern Studio v0.2

## Start in PyCharm
Bestehende funktionierende .venv weiterverwenden. Vor dem Austausch die Version 0.1 sichern. Die sieben Python-Dateien im bestehenden Projektordner ersetzen. requirements.txt bleibt unverändert. main.py starten (Project Default Interpreter). Keine Neuinstallation nötig, wenn py5 bereits funktioniert.

## Bedienung
- Projektname oben anklicken, tippen und mit Enter oder Klick ausserhalb bestätigen. Escape verwirft die Eingabe (sofern py5 Escape nicht selbst abfängt). Stern bedeutet ungespeicherte Änderungen.
- Home: leeres unverändertes Projekt kann ohne Nachfrage ersetzt werden.
- Motiv: Punkte setzen, abschliessen, verschieben; Darstellung umschalten.
- Muster: Schieberegler ziehen, +/- für Einerschritte, Zahlenfeld anklicken und Zahl eingeben. Enter oder Klick ausserhalb übernimmt die Zahl; ungültige Eingaben behalten den bisherigen Wert. Werte werden auf 40–800 px begrenzt.
- Motivgrösse 25–200 %, Ansichtszoom 50–200 %. Zoom verändert keine Projektdaten im Sinne der Sicherheitsabfrage. Zoomzentrum ist die Mitte der Arbeitsfläche.
- Kontur/Füllung gilt in beiden Arbeitsansichten.
- Beenden über die interne Schaltfläche.

## Grenzen
Noch keine Dateispeicherung, mehrere Formen oder vollständige Selbstüberschneidungsprüfung. Fensterkreuz/Escape nicht gegen Datenverlust abgesichert. Bei über 5000 Instanzen oder 250000 zu zeichnenden Punkten erscheint ein Hinweis statt der Vorschau. Syntax und simulierte Ereignisse geprüft; grafischer py5-Start nicht geprüft.

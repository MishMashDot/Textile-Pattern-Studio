# Textile Pattern Studio

**Version 1.0.0**

Interaktive Applikation zur digitalen Entwicklung textiler Muster.

## 1\. Projektidee und Motivation

Textile Pattern Studio entstand im Rahmen eines informatischen Leistungsnachweises an der Pädagogischen Hochschule St.Gallen. Die Aufgabenstellung bestand darin, ein Phänomen oder eine Idee aus einem anderen Fachbereich mithilfe einer interaktiven Visualisierung zu verdeutlichen.

Aus der bisherigen Auseinandersetzung mit Processing war mir bekannt, dass sich dieses Framework besonders für interaktive Kunst und Gestaltung eignet. Daraus entstand die Idee, eine Applikation zur digitalen Musterentwicklung für das Fach Textiles Gestalten zu entwickeln.

## 2\. Zielsetzung und Unterrichtsbezug

Die Applikation ermöglicht es, eigene Motive zu zeichnen, diese systematisch zu vervielfältigen und unterschiedliche Musteranordnungen zu erproben.

Da die analoge Musterentwicklung und das Experimentieren mit verschiedenen Musteranordnungen zeitaufwendig sind, soll Textile Pattern Studio einen schnellen visuellen Eindruck möglicher Gestaltungsergebnisse ermöglichen, ohne das Muster zunächst handwerklich herstellen zu müssen.

Die Applikation richtet sich an Schülerinnen und Schüler der Sekundarstufe I sowie an Lehrpersonen und eignet sich insbesondere für Musterexperimente. Durch die unmittelbare visuelle Rückmeldung können unterschiedliche Gestaltungsvarianten mit geringem Aufwand erprobt, verglichen und beurteilt werden.

Die digitale Musterentwicklung ergänzt dabei den analogen und handwerklichen Gestaltungsprozess.

Meine persönlichen informatischen Lernziele lagen insbesondere in folgenden Bereichen:

* Aufbau und Strukturierung einer modularen Applikation
* Entwicklung einer benutzerfreundlichen Benutzeroberfläche
* KI-gestützte Softwareentwicklung

## 3\. Funktionsumfang und Bedienung

### Home – STAGE\_HOME

* Neues Projekt erstellen
* Bestehendes Projekt innerhalb der laufenden Sitzung fortsetzen

### Motiv – STAGE\_DRAW

* Eigenes Motiv durch das Setzen von Punkten zeichnen
* Punkte zu einer geschlossenen Form verbinden
* Bestehende Punkte verschieben
* Motiv löschen und neu zeichnen
* Zwischen gefüllter Form und Konturdarstellung wechseln

### Muster – STAGE\_PATTERN

* Motiv horizontal und vertikal vervielfältigen
* Rapportabstände über Schieberegler, Zahlenfelder oder direkt mit der Maus verändern
* Motivgrösse und Ansichtszoom einstellen
* Füllung, Kontur und Hintergrund farblich gestalten
* Konturdicke verändern
* Regelbasierte Farb- und Rotationsvariationen erzeugen
* Motive drehen sowie Zeilen oder Spalten versetzen
* Einzelne Einstellungsbereiche oder sämtliche Mustereinstellungen zurücksetzen
* Musterfläche oder vollständige Rapportkachel als PNG exportieren

Sämtliche gestalterischen Änderungen werden unmittelbar in der Mustervorschau sichtbar. Ein PNG-Export speichert ein Bild, nicht das bearbeitbare Projekt.

## 4\. Installation und Programmstart

Die Applikation wurde mit Python und dem Framework py5 in der Entwicklungsumgebung PyCharm entwickelt.

Voraussetzungen:

* Python (Quellcode benötigt mindestens Python 3.9; zusätzlich gelten die Anforderungen der installierten py5-Version)
* Java gemäss den Systemanforderungen von py5
* py5, NumPy und Pillow (mindestens 9.1)
* Tkinter für den Dateidialog und eine grafische Desktopumgebung

Die virtuelle Python-Umgebung (venv) ist nicht Bestandteil der Abgabe. Sie muss auf dem jeweiligen Computer eingerichtet werden. Die benötigten Python-Bibliotheken sind in der Datei requirements.txt aufgeführt. Diese können über das Terminal in PyCharm mit folgendem Befehl installiert werden:

```bash

python -m pip install -r requirements.txt

```

Anschliessend wird die Applikation über `main.py` gestartet:

```bash
python main.py
```

## 5\. Programmstruktur

Die Applikation ist modular aufgebaut. Die einzelnen Python-Dateien übernehmen klar abgegrenzte Aufgaben.

|Datei|Aufgabe|
|-|-|
|`main.py`|Programmstart, Navigation und Ereignissteuerung|
|`config.py`|Konstanten und grundlegende Programmeinstellungen|
|`project.py`|Projektdaten, Gestaltungsparameter und Reset-Funktionen|
|`stage\_home.py`|Startoberfläche und Projektauswahl|
|`stage\_draw.py`|Zeichnen und Bearbeiten des Grundmotivs|
|`stage\_pattern.py`|Musterberechnung, Mustervorschau, Gestaltung und Export|
|`ui.py`|Wiederverwendbare Elemente der Benutzeroberfläche|

Zentrale informatische Konzepte sind Zustandssteuerung, Speicherung von Koordinaten und Gestaltungsparametern, ereignisgesteuerte Programmierung, geometrische Transformationen, Modulo-Operationen für regelbasierte Variationen, das kleinste gemeinsame Vielfache zur Bestimmung der gemeinsamen Rapportperiode sowie die Zwischenspeicherung berechneter Rasterdaten zur Verbesserung der Performance.

Die Benutzeroberfläche und die Kommentare im Quellcode sind deutschsprachig. Variablen- und Funktionsnamen sind englischsprachig.

## 6\. Entwicklungsprozess und Einschränkungen

Die Applikation wurde iterativ entwickelt. Ausgehend von einer funktionsfähigen Grundversion wurde der Funktionsumfang schrittweise erweitert. Praktische Tests der Programmversionen dienten als Grundlage für Fehlerkorrekturen, technische Optimierungen und weitere Entwicklungsentscheidungen. In Version 0.4.0 wurden beide PNG-Exportarten grundsätzlich erfolgreich erprobt; einzelne Export- und Regressionstests blieben offen.

Bekannte Einschränkungen:

* Pro Projekt kann ein geschlossenes Grundmotiv mit maximal 200 Punkten erstellt werden. Selbstüberschneidungen werden nicht vollständig geprüft.
* Einzelne Motivinstanzen können nicht unabhängig voneinander bearbeitet werden.
* Projekte können nicht dauerhaft gespeichert und erneut geöffnet werden. Das native Fensterkreuz ist nicht durch die programminterne Sicherheitsabfrage abgesichert.
* Der Musterexport hat eine feste Auflösung von 760 × 610 Pixeln. Die Rapportkachel ist aus Performancegründen auf maximal 1600 Pixel je Achse begrenzt.
* Zwischen der Mustervorschau und der Darstellung exportierter PNG-Dateien können geringfügige Farbabweichungen auftreten.
* Die Bibliotheksversionen sind nicht vollständig fixiert; zukünftige Updates können die Kompatibilität beeinflussen.

Diese Einschränkungen bieten Ansatzpunkte für eine spätere Weiterentwicklung.

## 7\. KI-Deklaration

Für die Entwicklung der Applikation wurde ChatGPT von OpenAI als KI-gestütztes Entwicklungswerkzeug eingesetzt.

Die KI unterstützte insbesondere:

* die Planung und Strukturierung der Softwarearchitektur,
* die Generierung und Überarbeitung des Python-Quellcodes,
* die Entwicklung mathematischer und algorithmischer Lösungsansätze,
* die Fehleranalyse und Performanceoptimierung,
* die Erstellung von Testprotokollen,
* die Kommentierung und Dokumentation des Quellcodes.

Meine Eigenleistung umfasste insbesondere die Entwicklung der Projektidee, die Definition und Priorisierung der Anforderungen, die konzeptionellen und gestalterischen Entscheidungen, die praktische Validierung der Programmversionen sowie die Beurteilung und Weiterentwicklung der vorgeschlagenen Lösungen.

Die Entwicklung erfolgte in einem iterativen Dialog mit der KI. Die KI-generierten beziehungsweise KI-überarbeiteten Programmdateien sind entsprechend gekennzeichnet.


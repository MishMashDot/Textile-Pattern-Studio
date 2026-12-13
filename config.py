# Textile Pattern Studio – Version 1.0.0
#
# KI-Kennzeichnung:
# Der Quellcode wurde mithilfe von ChatGPT (OpenAI)
# generiert, überarbeitet und kommentiert.
#
# Projektidee, Anforderungen, konzeptionelle und
# gestalterische Entscheidungen sowie praktische
# Validierung erfolgten durch die Projektleitung.
#
# Weitere Angaben zur KI-Nutzung: siehe README.md.
# Feste Fenstergrösse und Zeichenfläche: (x, y, Breite, Höhe).
WIDTH, HEIGHT = 1100, 740
CANVAS = (20, 70, 760, 610)
# Bezeichnungen der drei Programmzustände.
STAGE_HOME, STAGE_DRAW, STAGE_PATTERN = 'home', 'draw', 'pattern'
# Grenzwerte für den Abstand zwischen Motivmittelpunkten.
MIN_SPACING, MAX_SPACING = 40, 800

# Ansichtszoom in Prozent; Standardwerte für neue Projekte und Resets.
MIN_ZOOM, MAX_ZOOM = 10, 400
DEFAULT_SPACING = 150
DEFAULT_SCALE = 100
DEFAULT_ZOOM = 100

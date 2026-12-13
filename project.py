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
from config import DEFAULT_SPACING, DEFAULT_SCALE, DEFAULT_ZOOM

# KI-generiert (ChatGPT): Farbparameter und Reset-Erweiterung v0.3.0.
COLOR_DEFAULTS = {'fill_color': (190,175,220), 'stroke_color': (85,60,130),
                  'background_color': (255,255,255), 'alternate_color': (105,155,125),
                  'stroke_width': 1, 'variation': False, 'interval': 3, 'direction': 'horizontal'}

# KI-generiert (ChatGPT): Geometrische Rapportparameter v0.3.1.
GEOMETRY_DEFAULTS = {'rotation': 0, 'rotation_variation': False,
                     'rotation_angle': 180, 'rotation_interval': 2,
                     'rotation_direction': 'horizontal', 'offset': 0,
                     'offset_direction': 'horizontal'}

# Das Projekt bündelt alle veränderlichen Daten einer Sitzung; es gibt keine Dateispeicherung.
class Project:
    # Standardwerte übernehmen und eine leere Punktliste anlegen.
    def __init__(self):
        for attribute, value in (COLOR_DEFAULTS | GEOMETRY_DEFAULTS).items():
            setattr(self, attribute, value)
        self.points = []
        self.name = "Unbenanntes Projekt"
        self.filled = True
        self.scale = DEFAULT_SCALE
        self.zoom = DEFAULT_ZOOM
        self.closed = False
        self.spacing_x = DEFAULT_SPACING
        self.spacing_y = DEFAULT_SPACING
        self.dirty = False
        self.last_stage = 'draw'

    # Die Schuhbändelformel liefert die doppelte orientierte Polygonfläche.
        # Die Prüfung erkennt keine beliebigen Selbstüberschneidungen.
    def valid(self):
        # Flächeninhalt und unterschiedliche Punkte prüfen.
        p = self.points
        if len(p) < 3 or len(set(p)) != len(p):
            return False
        return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))) > 8

    def change(self, attribute, value):
        # Nur tatsächliche Änderungen markieren.
        if getattr(self, attribute) != value:
            setattr(self, attribute, value)
            self.dirty = True

    # KI-generiert (ChatGPT): Bereichsbezogene Reset-Funktionen v0.4.0.
    def reset_rapport(self):
        # Nur Abstände, Grösse und Ansicht zurücksetzen.
        self.change("spacing_x", DEFAULT_SPACING)
        self.change("spacing_y", DEFAULT_SPACING)
        self.change("scale", DEFAULT_SCALE)
        self.zoom = DEFAULT_ZOOM

    # Globaler Reset kombiniert die drei Teilresets; Motiv und Name bleiben erhalten.
    def reset_pattern(self):
        self.reset_rapport()
        self.reset_colors()
        self.reset_geometry()

    def reset_geometry(self):
        # Drehung und Versatz unabhängig von den Farben zurücksetzen.
        for attribute, value in GEOMETRY_DEFAULTS.items():
            self.change(attribute, value)

    def reset_colors(self):
        # Geometrie, Motiv und Ansicht bleiben unverändert.
        for attribute, value in COLOR_DEFAULTS.items():
            self.change(attribute, value)

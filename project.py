# KI-Kennzeichnung: Quellcode KI-generiert bzw. KI-überarbeitet mit ChatGPT (OpenAI).
# Version 0.3.1; fachliche Vorgaben und praktische Validierung durch die Projektleitung.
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

class Project:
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

    def reset_pattern(self):
        # Nur Mustereinstellungen zurücksetzen, nicht das Motiv.
        self.change("spacing_x", DEFAULT_SPACING)
        self.change("spacing_y", DEFAULT_SPACING)
        self.change("scale", DEFAULT_SCALE)
        self.zoom = DEFAULT_ZOOM

        self.reset_colors()
        for attribute, value in GEOMETRY_DEFAULTS.items():
            self.change(attribute, value)

    def reset_colors(self):
        # Geometrie, Motiv und Ansicht bleiben unverändert.
        for attribute, value in COLOR_DEFAULTS.items():
            self.change(attribute, value)

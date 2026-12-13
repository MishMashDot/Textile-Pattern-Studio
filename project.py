from config import DEFAULT_SPACING, DEFAULT_SCALE, DEFAULT_ZOOM

class Project:
    def __init__(self):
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

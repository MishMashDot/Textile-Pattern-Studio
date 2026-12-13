# KI-Kennzeichnung: Quellcode KI-generiert bzw. KI-überarbeitet mit ChatGPT (OpenAI).
# Version 0.4.0; fachliche Vorgaben und praktische Validierung durch die Projektleitung.
import py5 as p

def inside(x,y,rect):
    a,b,w,h = rect
    return a <= x < a+w and b <= y < b+h

def label(text,x,y,size=16):
    p.fill(35); p.text_size(size); p.text(text,x,y)

def button(text,x,y,w=260,h=40,enabled=True):
    p.push_style()
    p.no_stroke()
    p.fill(100,75,145) if enabled else p.fill(170)
    p.rect(x,y,w,h,6)
    p.fill(255)
    p.text_size(15)
    # Text mittig ausrichten und bei schmalen Schaltflächen verkleinern.
    size = 15
    while p.text_width(text) > w-8 and size > 9:
        size -= 1
        p.text_size(size)
    p.text(text,x+(w-p.text_width(text))/2,y+h/2+(p.text_ascent()-p.text_descent())/2)
    p.pop_style()
    return (x,y,w,h)

def hit(rect):
    return inside(p.mouse_x,p.mouse_y,rect)

# Ein gemeinsames Eingabefeld für Name und Zahlen.
class TextField:
    def __init__(self):
        self.attribute = None
        self.text = ''
        self.fresh = False

    def start(self, project, attribute):
        self.attribute = attribute
        self.text = str(getattr(project, attribute))
        self.fresh = True

    def commit(self, project):
        if self.attribute is None:
            return
        if self.attribute == 'name':
            project.change('name', self.text.strip() or 'Unbenanntes Projekt')
        else:
            from config import MIN_SPACING, MAX_SPACING
            try:
                value = max(MIN_SPACING, min(MAX_SPACING, int(self.text)))
                project.change(self.attribute, value)
            except ValueError:
                pass  # Ungültige Eingabe: bisherigen Wert behalten.
        self.attribute = None

    def key(self, project):
        if self.attribute is None:
            return
        key = str(p.key)
        if key in ('\r', '\n', '\t'):
            self.commit(project)
        elif key == '\x1b':
            self.attribute = None
        elif key == '\b':
            self.text = '' if self.fresh else self.text[:-1]
            self.fresh = False
        elif len(key) == 1 and key.isprintable():
            if self.attribute != 'name' and key not in '0123456789':
                return
            if self.fresh:
                self.text = ''
                self.fresh = False
            if len(self.text) < (40 if self.attribute == 'name' else 4):
                self.text += key

    def draw(self, project, attribute, rect):
        x, y, w, h = rect
        active = self.attribute == attribute
        p.fill(255)
        p.stroke(100, 75, 145) if active else p.stroke(180)
        p.rect(x, y, w, h, 4)
        value = self.text if active else str(getattr(project, attribute))
        p.push_style()
        p.text_size(15)
        while value and p.text_width(value) > w - 14:
            value = value[1:] if active else value[:-1]
        label(value, x + 7, y + h/2 + 5, 15)
        p.pop_style()

field = TextField()


def slider(rect, value, low, high):
    x, y, w, h = rect
    p.stroke(180)
    p.stroke_weight(4)
    p.line(x, y+h/2, x+w, y+h/2)
    pos = x+w*(value-low)/(high-low)
    p.stroke(100, 75, 145)
    p.line(x, y+h/2, pos, y+h/2)
    p.stroke_weight(1)
    p.fill(100, 75, 145)
    p.circle(pos, y+h/2, 16)


def slider_value(rect, low, high):
    x, _, w, _ = rect
    return round(low + (high-low)*max(0, min(1, (p.mouse_x-x)/(w-1))))

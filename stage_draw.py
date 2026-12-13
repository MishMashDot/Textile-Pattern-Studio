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
import py5 as p
from config import CANVAS
from ui import label,button,hit,inside

# Index des gezogenen Punkts und ursprüngliche Position für eine mögliche Rücknahme.
selected = None
original = None

# Lokale Motivkoordinaten um den Ursprung der Zeichenfläche verschieben und zeichnen.
def draw(project):
    x,y,w,h = CANVAS
    p.fill(255)
    p.stroke(190)
    p.rect(x,y,w,h)
    if project.points:
        p.stroke(*project.stroke_color)
        # KI-generiert: Konturdicke auch in der Motivansicht übernehmen.
        if project.closed and project.stroke_width == 0:
            p.no_stroke()
        else:
            p.stroke_weight(max(1,project.stroke_width))
        if project.closed and project.filled: p.fill(*project.fill_color)
        else: p.no_fill()
        p.begin_shape()
        for a,b in project.points: p.vertex(x+a,y+b)
        if project.closed: p.end_shape(p.CLOSE)
        else: p.end_shape()
        p.stroke(*project.stroke_color)
        p.stroke_weight(1)
        for a,b in project.points:
            p.fill(255)
            p.circle(x+a,y+b,9)
        p.stroke_weight(1)
    label('Motivgestaltung',810,105,22)
    label(f'{len(project.points)} Punkte',810,140)
    button('Form abschliessen',810,170,enabled=not project.closed and project.valid())
    button('Motiv löschen',810,225,enabled=bool(project.points))
    button('Zum Muster',810,280,enabled=project.closed)
    button('Darstellung: ' + ('Gefüllt' if project.filled else 'Kontur'), 810, 390)
    label('Punkte ziehen' if project.closed else 'Punkte per Klick setzen',810,350)

# Offene Form: Punkte ergänzen. Geschlossene Form: vorhandene Punkte im Trefferkreis auswählen.
def click(project):
    global selected,original
    if hit((810,390,260,40)):
        project.change('filled', not project.filled)
    elif hit((810,170,260,40)) and not project.closed and project.valid():
        project.closed=True
        project.dirty=True
    elif hit((810,225,260,40)) and project.points: return 'clear'
    elif hit((810,280,260,40)) and project.closed: return 'pattern'
    elif hit(CANVAS):
        x,y,_,_=CANVAS
        point=(p.mouse_x-x,p.mouse_y-y)
        if project.closed:
            for i,(a,b) in enumerate(project.points):
                if (a-point[0])**2+(b-point[1])**2 <= 100:
                    selected=i
                    original=project.points[i]
                    break
        elif len(project.points)<200 and point not in project.points:
            project.points.append(point)
            project.dirty=True

# Gezogenen Punkt innerhalb der Zeichenfläche halten.
def drag(project):
    if selected is not None:
        x,y,w,h=CANVAS
        project.points[selected]=(max(0,min(w-1,p.mouse_x-x)),max(0,min(h-1,p.mouse_y-y)))

# Ungültige Punktänderung rückgängig machen; nur echte Änderungen als ungespeichert markieren.
def release(project):
    global selected,original
    if selected is not None:
        if not project.valid(): project.points[selected]=original
        elif project.points[selected]!=original: project.dirty=True
    selected=None
    original=None

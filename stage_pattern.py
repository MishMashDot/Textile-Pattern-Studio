import math
import py5 as p
from config import CANVAS, MIN_SPACING, MAX_SPACING
from ui import label, button, hit, slider, slider_value, field

buffer = None
active_slider = None
# Attribut, Position, Minimal- und Maximalwert
CONTROLS = [('spacing_x', 150, MIN_SPACING, MAX_SPACING),
            ('spacing_y', 255, MIN_SPACING, MAX_SPACING),
            ('scale', 365, 25, 200), ('zoom', 450, 50, 200)]


def track(y):
    return (820, y+12, 241, 24)


def draw(project):
    global buffer
    x, y, w, h = CANVAS
    if buffer is None:
        buffer = p.create_graphics(w, h)
    pts = project.points
    if not pts:
        return
    cx = (min(a for a,b in pts)+max(a for a,b in pts))/2
    cy = (min(b for a,b in pts)+max(b for a,b in pts))/2
    zoom = project.zoom/100
    factor = project.scale/100 * zoom
    # Zoom verändert Motiv und Abstand, Skalierung nur das Motiv.
    dx, dy = project.spacing_x*zoom, project.spacing_y*zoom
    local = [((a-cx)*factor, (b-cy)*factor) for a,b in pts]
    hx = max(abs(a) for a,b in local)
    hy = max(abs(b) for a,b in local)
    buffer.begin_draw()
    buffer.background(255)
    if project.filled:
        buffer.fill(190,175,220)
    else:
        buffer.no_fill()
    buffer.stroke(85,60,130)
    # Auch ausserhalb liegende Zentren berücksichtigen, wenn das Motiv sichtbar ist.
    r0 = math.ceil((-hy-h/2)/dy)
    r1 = math.floor((h+hy-h/2)/dy)
    c0 = math.ceil((-hx-w/2)/dx)
    c1 = math.floor((w+hx-w/2)/dx)
    count = (r1-r0+1)*(c1-c0+1)
    if count <= 5000 and count*len(local) <= 250000:
        for row in range(r0, r1+1):
            for col in range(c0, c1+1):
                ox, oy = w/2+col*dx, h/2+row*dy
                buffer.begin_shape()
                for a,b in local:
                    buffer.vertex(ox+a, oy+b)
                buffer.end_shape(p.CLOSE)
    else:
        buffer.fill(35)
        buffer.text_size(18)
        buffer.text('Zu viele Motivpunkte: Abstand oder Zoom erhöhen.', 20, 40)
    buffer.end_draw()
    p.image(buffer,x,y)
    label('Musterentwicklung',810,105,22)
    names = ['Rapportabstand X', 'Rapportabstand Y', 'Motivgrösse', 'Ansichtszoom']
    for (attr, yy, low, high), name in zip(CONTROLS, names):
        value = getattr(project, attr)
        label(name + (' (px)' if attr.startswith('spacing') else f': {value} %'),810,yy)
        slider(track(yy), value, low, high)
        if attr.startswith('spacing'):
            button('-',810,yy+42,50,32)
            field.draw(project,attr,(870,yy+42,120,32))
            button('+',1000,yy+42,70,32)
    button('Darstellung: '+('Gefüllt' if project.filled else 'Kontur'),810,510)
    button('Motiv bearbeiten',810,565)
    button('Zoom zurücksetzen',810,620)


def update(project, attr, value):
    if attr == 'zoom':
        project.zoom = value  # Reine Ansicht, keine Projektänderung.
    else:
        project.change(attr,value)


def click(project):
    global active_slider
    for attr, y, low, high in CONTROLS:
        if hit(track(y)):
            active_slider = (attr,y,low,high)
            drag(project)
            return
        if attr.startswith('spacing'):
            if hit((870,y+42,120,32)):
                field.start(project,attr)
                return
            for x,w,delta in [(810,50,-1),(1000,70,1)]:
                if hit((x,y+42,w,32)):
                    update(project,attr,max(low,min(high,getattr(project,attr)+delta)))
                    return
    if hit((810,510,260,40)):
        project.change('filled',not project.filled)
    elif hit((810,565,260,40)):
        return 'draw'
    elif hit((810,620,260,40)):
        project.zoom = 100


def drag(project):
    if active_slider is not None:
        attr,y,low,high = active_slider
        update(project,attr,slider_value(track(y),low,high))


def release():
    global active_slider
    active_slider = None

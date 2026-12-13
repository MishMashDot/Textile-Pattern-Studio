import py5 as p
from config import CANVAS
from ui import label,button,hit

buffer=None

def draw(project):
    global buffer
    x,y,w,h=CANVAS
    if buffer is None: buffer=p.create_graphics(w,h)
    pts=project.points
    if not pts: return
    # Motivzentrum aus der umschliessenden Rechteckfläche bestimmen.
    cx=(min(a for a,b in pts)+max(a for a,b in pts))/2
    cy=(min(b for a,b in pts)+max(b for a,b in pts))/2
    hx=max(abs(a-cx) for a,b in pts); hy=max(abs(b-cy) for a,b in pts)
    dx,dy=project.spacing_x,project.spacing_y
    buffer.begin_draw(); buffer.background(255); buffer.fill(190,175,220); buffer.stroke(85,60,130)
    # Auch Motive am Rand zeichnen; die Grafikfläche schneidet sie ab.
    for row in range(-int(h/dy)-1,int(h/dy)+2):
        for col in range(-int(w/dx)-1,int(w/dx)+2):
            ox=w/2+col*dx; oy=h/2+row*dy
            if not (-hx <= ox <= w+hx and -hy <= oy <= h+hy): continue
            buffer.begin_shape()
            for a,b in pts: buffer.vertex(ox+a-cx,oy+b-cy)
            buffer.end_shape(p.CLOSE)
    buffer.end_draw(); p.image(buffer,x,y)
    label('Musterentwicklung',810,105,22)
    label(f'Abstand X: {dx} px',810,155)
    button('−',810,170,120); button('+',950,170,120)
    label(f'Abstand Y: {dy} px',810,245)
    button('−',810,260,120); button('+',950,260,120)
    button('Motiv bearbeiten',810,335)

def click(project):
    for attr,y in [('spacing_x',170),('spacing_y',260)]:
        for x,delta in [(810,-10),(950,10)]:
            if hit((x,y,120,40)):
                old=getattr(project,attr); new=max(40,min(800,old+delta))
                setattr(project,attr,new); project.dirty |= old!=new
    if hit((810,335,260,40)): return 'draw'

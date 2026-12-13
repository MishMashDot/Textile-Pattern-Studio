import py5 as p

def inside(x,y,rect):
    a,b,w,h = rect
    return a <= x < a+w and b <= y < b+h

def label(text,x,y,size=16):
    p.fill(35); p.text_size(size); p.text(text,x,y)

def button(text,x,y,w=260,h=40,enabled=True):
    p.no_stroke(); p.fill(100,75,145) if enabled else p.fill(170)
    p.rect(x,y,w,h,6); p.fill(255); p.text_size(15); p.text(text,x+12,y+25)
    return (x,y,w,h)

def hit(rect):
    return inside(p.mouse_x,p.mouse_y,rect)

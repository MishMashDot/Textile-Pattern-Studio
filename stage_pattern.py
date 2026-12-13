import math
from time import perf_counter
import numpy as np
from PIL import Image, ImageDraw
import py5 as p
from config import CANVAS, MIN_SPACING, MAX_SPACING, MIN_ZOOM, MAX_ZOOM, DEFAULT_ZOOM
from ui import label, button, hit, slider, slider_value, field

preview = None
preview_key = None
tile_pixels = None
tile_key = None
filtered_tiles = {}
render_ms = 0.0
tile_ms = 0.0
active_slider = None
CONTROLS = [('spacing_x', 150, MIN_SPACING, MAX_SPACING),
            ('spacing_y', 255, MIN_SPACING, MAX_SPACING),
            ('scale', 365, 25, 200), ('zoom', 450, MIN_ZOOM, MAX_ZOOM)]


def track(y):
    return (820, y+12, 241, 24)


def motif_points(project):
    # Motiv um den Mittelpunkt seiner Begrenzungsbox zentrieren.
    pts = project.points
    cx = (min(a for a,b in pts)+max(a for a,b in pts))/2
    cy = (min(b for a,b in pts)+max(b for a,b in pts))/2
    factor = project.scale/100
    return [((a-cx)*factor, (b-cy)*factor) for a,b in pts]


def render_tile(project, key):
    global tile_pixels, tile_key, tile_ms
    if key == tile_key:
        return tile_pixels
    start = perf_counter()
    dx, dy = project.spacing_x, project.spacing_y
    local = motif_points(project)
    # Zweifache Auflösung für geglättete Kanten. Keine Java-Grafikpuffer.
    resolution = 2
    image = Image.new('RGB', (dx*resolution, dy*resolution), 'white')
    painter = ImageDraw.Draw(image)
    hx = max(abs(a) for a,b in local)+1
    hy = max(abs(b) for a,b in local)+1
    # Nur Nachbarn zeichnen, deren Begrenzungsbox die Kachel berührt.
    for row in range(math.ceil(-hy/dy), math.floor((dy+hy)/dy)+1):
        for col in range(math.ceil(-hx/dx), math.floor((dx+hx)/dx)+1):
            points = [((a+col*dx)*resolution, (b+row*dy)*resolution) for a,b in local]
            if project.filled:
                painter.polygon(points, fill=(190,175,220))
            painter.line(points+[points[0]], fill=(85,60,130), width=resolution)
    tile_pixels = image
    tile_key = key
    filtered_tiles.clear()
    tile_ms = (perf_counter()-start)*1000
    return image


def resample_tile(tile, w, h, zoom):
    # Vorfilterung gegen Flimmern: bei kleinem Zoom kleinere Kachel verwenden.
    # Die exakte Rapportperiode bleibt unabhängig von der Rasterauflösung.
    tw, th = tile.size
    dx, dy = tw/2, th/2
    level = max(0, math.floor(math.log2(1/zoom)))
    if level not in filtered_tiles:
        factor = 2**level
        size = (max(1, round(tw/factor)), max(1, round(th/factor)))
        filtered_tiles[level] = np.asarray(tile.resize(size, Image.Resampling.BOX), dtype=np.float32)
    pixels = filtered_tiles[level]
    nh, nw = pixels.shape[:2]
    # Periodische bilineare Interpolation, auch über Kachelgrenzen hinweg.
    # Aufwand hängt von der Bildschirmfläche ab, nicht von der Motivanzahl.
    xx = ((np.arange(w)+.5-w/2)/zoom/dx*nw-.5) % nw
    yy = ((np.arange(h)+.5-h/2)/zoom/dy*nh-.5) % nh
    ix = np.floor(xx).astype(int)
    iy = np.floor(yy).astype(int)
    fx = (xx-ix).astype(np.float32)[None,:,None]
    fy = (yy-iy).astype(np.float32)[:,None,None]
    # Erst horizontal, dann vertikal interpolieren.
    horizontal = pixels[:,ix]*(1-fx)+pixels[:,(ix+1)%nw]*fx
    result = horizontal[iy]*(1-fy)+horizontal[(iy+1)%nh]*fy
    return np.ascontiguousarray(np.clip(result+.5,0,255).astype(np.uint8))


def draw_preview(project):
    global preview, preview_key, render_ms
    x,y,w,h = CANVAS
    if not project.points:
        return
    key = (tuple(project.points),project.spacing_x,project.spacing_y,project.scale,project.filled)
    full_key = (key,project.zoom)
    if full_key != preview_key:
        start = perf_counter()
        tile = render_tile(project,key)
        pixels = resample_tile(tile,w,h,project.zoom/100)
        if preview is None:
            preview = p.create_image(w,h,p.RGB)
        preview.set_np_pixels(pixels,bands='RGB')
        preview_key = full_key
        render_ms = (perf_counter()-start)*1000
    p.image(preview,x,y)
    label(f'DEBUG | Zoom {project.zoom} % | FPS {p.get_frame_rate():.1f} | Vorschau {render_ms:.1f} ms | Kachel {tile_ms:.1f} ms',20,704,13)
    label(f'Rapportkachel: {project.spacing_x} x {project.spacing_y} px | Zeiten: letzte Neuberechnung',20,722,12)


def zoom_position(value):
    # Die linke Hälfte des Reglers ist für kleine Zoomwerte reserviert.
    return (value-1)/99*50 if value<=100 else 50+(value-100)/300*50


def zoom_value(rect):
    pos = slider_value(rect,0,100)
    return round(1+pos/50*99) if pos<=50 else round(100+(pos-50)/50*300)


def draw(project):
    draw_preview(project)
    label('Musterentwicklung',810,105,22)
    names = ['Rapportabstand X','Rapportabstand Y','Motivgrösse','Ansichtszoom']
    for (attr,yy,low,high),name in zip(CONTROLS,names):
        value = getattr(project,attr)
        label(name+(' (px)' if attr.startswith('spacing') else f': {value} %'),810,yy)
        if attr == 'zoom':
            slider(track(yy),zoom_position(value),0,100)
        else:
            slider(track(yy),value,low,high)
        if attr.startswith('spacing'):
            button('-',810,yy+42,50,32)
            field.draw(project,attr,(870,yy+42,120,32))
            button('+',1000,yy+42,70,32)
    button('Darstellung: '+('Gefüllt' if project.filled else 'Kontur'),810,510)
    button('Motiv bearbeiten',810,565)
    button('Zoom zurücksetzen',810,620)
    button('Muster zurücksetzen',810,670)


def update(project,attr,value):
    if attr == 'zoom':
        project.zoom = value
    else:
        project.change(attr,value)


def click(project):
    global active_slider
    for attr,y,low,high in CONTROLS:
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
        project.zoom = DEFAULT_ZOOM
    elif hit((810,670,260,40)):
        project.reset_pattern()


def drag(project):
    if active_slider is not None:
        attr,y,low,high = active_slider
        value = zoom_value(track(y)) if attr=='zoom' else slider_value(track(y),low,high)
        update(project,attr,value)


def release():
    global active_slider
    active_slider = None

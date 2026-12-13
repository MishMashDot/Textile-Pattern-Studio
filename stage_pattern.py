# KI-Kennzeichnung: Quellcode KI-generiert bzw. KI-überarbeitet mit ChatGPT (OpenAI).
# Version 0.3.0; fachliche Vorgaben und praktische Validierung durch die Projektleitung.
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
active_handle = None
show_handles = True
show_debug = False
color_panel = False
color_target = "fill_color"
active_channel = None
COLOR_TARGETS = [("fill_color", "Füllung"), ("stroke_color", "Kontur"),
                 ("background_color", "Hintergrund"), ("alternate_color", "Alternativfarbe")]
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
    # KI-generiert: periodische Farbkachel. Auflösung bei grossen Perioden
    # begrenzen, damit auch Intervall 8 keinen riesigen Bildpuffer erzeugt.
    nx = project.interval if project.variation and project.direction != 'vertical' else 1
    ny = project.interval if project.variation and project.direction != 'horizontal' else 1
    width, height = dx*nx, dy*ny
    resolution = min(2, 1600/max(width,height))
    image = Image.new('RGB', (max(1,round(width*resolution)), max(1,round(height*resolution))), project.background_color)
    painter = ImageDraw.Draw(image)
    rx, ry = image.width/width, image.height/height
    hx = max(abs(a) for a,b in local)+1
    hy = max(abs(b) for a,b in local)+1
    for row in range(math.ceil(-hy/dy), math.floor((height+hy)/dy)+1):
        for col in range(math.ceil(-hx/dx), math.floor((width+hx)/dx)+1):
            points = [((a+col*dx)*rx, (b+row*dy)*ry) for a,b in local]
            index = col if project.direction == 'horizontal' else row if project.direction == 'vertical' else col+row
            alternate = project.variation and index % project.interval == project.interval-1
            if project.filled:
                painter.polygon(points, fill=project.alternate_color if alternate else project.fill_color)
            painter.line(points+[points[0]], fill=project.stroke_color, width=max(1,round(min(rx,ry))))
    tile_pixels = image
    tile_key = key
    filtered_tiles.clear()
    tile_ms = (perf_counter()-start)*1000
    return image


def resample_tile(tile, w, h, zoom, period=None):
    # Vorfilterung gegen Flimmern: bei kleinem Zoom kleinere Kachel verwenden.
    # Die exakte Rapportperiode bleibt unabhängig von der Rasterauflösung.
    tw, th = tile.size
    dx, dy = period if period is not None else (tw/2, th/2)
    level = max(0, math.floor(math.log2(min(tw/dx,th/dy)/(2*zoom))))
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
    key = (tuple(project.points),project.spacing_x,project.spacing_y,project.scale,project.filled,
           project.fill_color,project.stroke_color,project.background_color,
           project.alternate_color,project.variation,project.interval,project.direction)
    full_key = (key,project.zoom)
    if full_key != preview_key:
        start = perf_counter()
        tile = render_tile(project,key)
        nx = project.interval if project.variation and project.direction != "vertical" else 1
        ny = project.interval if project.variation and project.direction != "horizontal" else 1
        pixels = resample_tile(tile,w,h,project.zoom/100,(project.spacing_x*nx,project.spacing_y*ny))
        if preview is None:
            preview = p.create_image(w,h,p.RGB)
        preview.set_np_pixels(pixels,bands='RGB')
        preview_key = full_key
        render_ms = (perf_counter()-start)*1000
    p.image(preview,x,y)


def zoom_position(value):
    # Die linke Hälfte des Reglers ist für kleine Zoomwerte reserviert.
    return (value-MIN_ZOOM)/(100-MIN_ZOOM)*50 if value<=100 else 50+(value-100)/300*50


def zoom_value(rect):
    pos = slider_value(rect,0,100)
    return round(MIN_ZOOM+pos/50*(100-MIN_ZOOM)) if pos<=50 else round(100+(pos-50)/50*300)


def draw(project):
    draw_preview(project)
    if show_handles:
        draw_handles(project)
    button("Anfasspunkte: " + ("Ein" if show_handles else "Aus"),20,690,190,36)
    if show_debug:
        label(f"FPS {p.get_frame_rate():.1f} | Vorschau {render_ms:.1f} ms | Kachel {tile_ms:.1f} ms",230,705,13)
        label(f"Zoom {project.zoom} % | Kachel {project.spacing_x} x {project.spacing_y} px",230,723,12)
    else:
        label("F3: Diagnose einblenden",230,712,13)
    button('Rapport' if color_panel else 'Farben',950,75,120,36)
    if color_panel:
        draw_colors(project)
        return
    label('Muster',810,105,22)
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


# Die Bedienhilfe bleibt innerhalb der Fläche und hat eine Mindestgrösse.
# Bei extremen Abständen ist sie eine schematische Steuerung, keine Masslinie.
def handle_layout(project):
    x, y, w, h = CANVAS
    cx, cy = x+w/2, y+h/2
    zoom = project.zoom/100
    dx = max(48, min(w/2-24, project.spacing_x*zoom))
    dy = max(48, min(h/2-24, project.spacing_y*zoom))
    return cx, cy, dx, dy


def draw_handles(project):
    cx, cy, dx, dy = handle_layout(project)
    p.push_style()
    p.stroke(100)
    p.stroke_weight(1)
    p.no_fill()
    p.rect(cx, cy, dx, dy)
    p.fill(50)
    p.no_stroke()
    p.circle(cx, cy, 7)
    for axis, hx, hy, color in handle_positions(project):
        p.fill(*color)
        p.stroke(255)
        p.stroke_weight(2)
        p.circle(hx, hy, 28)
        p.fill(255)
        p.no_stroke()
        p.text_size(12)
        p.text(axis.upper(), hx-(8 if axis == 'xy' else 4), hy+4)
    p.pop_style()


def handle_positions(project):
    cx, cy, dx, dy = handle_layout(project)
    return [('x',cx+dx,cy,(53,109,166)),
            ('y',cx,cy+dy,(180,91,55)),
            ('xy',cx+dx,cy+dy,(66,119,99))]


def toggle_debug():
    global show_debug
    show_debug = not show_debug


def update(project,attr,value):
    if attr == 'zoom':
        project.zoom = value
    else:
        project.change(attr,value)


def click(project):
    global active_slider, active_handle, show_handles, color_panel
    if hit((950,75,120,36)):
        color_panel = not color_panel
        return
    if hit((20,690,190,36)):
        show_handles = not show_handles
        return
    if show_handles:
        for axis, hx, hy, color in handle_positions(project):
            if math.hypot(p.mouse_x-hx, p.mouse_y-hy) <= 16:
                active_handle = (axis,p.mouse_x,p.mouse_y,project.spacing_x,project.spacing_y,project.zoom/100)
                return
    if color_panel:
        click_colors(project)
        return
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
    if active_channel is not None:
        update_color(project, active_channel)
    elif active_handle is not None:
        axis, mx, my, sx, sy, zoom = active_handle
        if "x" in axis:
            update(project,"spacing_x",max(MIN_SPACING,min(MAX_SPACING,round(sx+(p.mouse_x-mx)/zoom))))
        if "y" in axis:
            update(project,"spacing_y",max(MIN_SPACING,min(MAX_SPACING,round(sy+(p.mouse_y-my)/zoom))))
    elif active_slider is not None:
        attr,y,low,high = active_slider
        value = zoom_value(track(y)) if attr=='zoom' else slider_value(track(y),low,high)
        update(project,attr,value)


def release():
    global active_slider, active_handle, active_channel
    active_channel = None
    active_slider = None
    active_handle = None


# KI-generiert: kompakter RGB-Einstellungsbereich mit Live-Vorschau.
def draw_colors(project):
    label('Farben',810,105,22)
    for i,(attribute,name) in enumerate(COLOR_TARGETS):
        y = 125+i*39
        button(('> ' if attribute == color_target else '')+name,810,y,205,34)
        p.stroke(120)
        p.fill(*getattr(project,attribute))
        p.rect(1025,y,45,34,4)
    rgb = getattr(project,color_target)
    for i,name in enumerate(('Rot','Grün','Blau')):
        y = 300+i*48
        label(f'{name}: {rgb[i]}',810,y,15)
        slider((812,y+5,256,22),rgb[i],0,255)
    button('Farbvariation: '+('Ein' if project.variation else 'Aus'),810,445)
    label(f'Jedes {project.interval}. Motiv',810,508)
    button('-',810,517,55,34,enabled=project.interval>2)
    button('+',1015,517,55,34,enabled=project.interval<8)
    label(str(project.interval),935,540)
    for i,(direction,name) in enumerate((('horizontal','Horizontal'),('vertical','Vertikal'),('diagonal','Diagonal'))):
        button(('> ' if project.direction == direction else '')+name,810,560+i*35,260,32)
    button('Muster zurücksetzen',810,670)


def update_color(project, channel):
    rgb = list(getattr(project,color_target))
    rgb[channel] = slider_value((812,305+channel*48,256,22),0,255)
    project.change(color_target,tuple(rgb))


def click_colors(project):
    global color_target, active_channel
    for i,(attribute,name) in enumerate(COLOR_TARGETS):
        if hit((810,125+i*39,260,34)):
            color_target = attribute
            return
    for i in range(3):
        if hit((812,305+i*48,256,22)):
            active_channel = i
            update_color(project,i)
            return
    if hit((810,445,260,40)):
        project.change('variation',not project.variation)
    elif hit((810,517,55,34)):
        project.change('interval',max(2,project.interval-1))
    elif hit((1015,517,55,34)):
        project.change('interval',min(8,project.interval+1))
    elif hit((810,670,260,40)):
        project.reset_pattern()
    else:
        for i,direction in enumerate(('horizontal','vertical','diagonal')):
            if hit((810,560+i*35,260,32)):
                project.change('direction',direction)
                return

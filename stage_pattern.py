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
import math
from time import perf_counter
from pathlib import Path
import re
import numpy as np
from PIL import Image, ImageDraw
import py5 as p
from config import CANVAS, MIN_SPACING, MAX_SPACING, MIN_ZOOM, MAX_ZOOM
from ui import label, button, hit, slider, slider_value, field

# Zwischenspeicher für Rapportkachel, gefilterte Raster und sichtbare Vorschau.
preview = None
preview_key = None
tile_pixels = None
tile_key = None
filtered_tiles = {}
render_ms = 0.0
tile_ms = 0.0
# Temporäre Bedienzustände; sie gehören nicht zu den gespeicherten Projektdaten.
active_slider = None
active_handle = None
show_handles = True
show_debug = False
panel = "rapport"
export_status = ""
active_geometry = None
color_target = "fill_color"
active_channel = None
# Zuordnung der Farbwahl zu Projektattributen und deutschen Beschriftungen.
COLOR_TARGETS = [("fill_color", "Füllung"), ("stroke_color", "Kontur"),
                 ("background_color", "Hintergrund"), ("alternate_color", "Alternativfarbe")]
# Gemeinsame Reglerdefinitionen für Darstellung und Eingabeverarbeitung.
CONTROLS = [('spacing_x', 150, MIN_SPACING, MAX_SPACING),
            ('spacing_y', 255, MIN_SPACING, MAX_SPACING),
            ('scale', 365, 25, 200), ('zoom', 450, MIN_ZOOM, MAX_ZOOM)]


# Trefferrechteck eines Rapportreglers aus seiner vertikalen Position ableiten.
def track(y):
    return (820, y+12, 241, 24)


def motif_points(project):
    # Motiv um den Mittelpunkt seiner Begrenzungsbox zentrieren.
    pts = project.points
    cx = (min(a for a,b in pts)+max(a for a,b in pts))/2
    cy = (min(b for a,b in pts)+max(b for a,b in pts))/2
    factor = project.scale/100
    return [((a-cx)*factor, (b-cy)*factor) for a,b in pts]


# KI-generiert (ChatGPT): Gemeinsame Periode und geometrische Transformation.
# Das kgV kombiniert die Wiederholungsintervalle je Achse. Diagonale Regeln betreffen beide Achsen; Versatz benötigt eine gerade Anzahl auf der Gegenachse.
def period_counts(project):
    nx, ny = 1, 1
    for enabled, interval, direction in (
        (project.variation, project.interval, project.direction),
        (project.rotation_variation, project.rotation_interval, project.rotation_direction)
    ):
        if enabled:
            if direction != 'vertical':
                nx = math.lcm(nx, interval)
            if direction != 'horizontal':
                ny = math.lcm(ny, interval)
    if project.offset:
        if project.offset_direction == 'horizontal':
            ny = math.lcm(ny, 2)
        else:
            nx = math.lcm(nx, 2)
    return nx, ny


# Modulo prüft, ob die Zeilen-, Spalten- oder Diagonalnummer zur Variationsregel passt.
def matches(row, col, interval, direction):
    index = col if direction == 'horizontal' else row if direction == 'vertical' else row+col
    return index % interval == interval-1


def rotated(points, angle):
    # Positive Winkel drehen im Bildschirmkoordinatensystem im Uhrzeigersinn.
    angle = math.radians(angle)
    c, s = math.cos(angle), math.sin(angle)
    return [(a*c-b*s, a*s+b*c) for a,b in points]


# Nur bei geänderten Gestaltungsparametern eine neue periodische RGB-Kachel berechnen.
def render_tile(project, key):
    global tile_pixels, tile_key, tile_ms
    if key == tile_key:
        return tile_pixels
    start = perf_counter()
    dx, dy = project.spacing_x, project.spacing_y
    nx, ny = period_counts(project)
    width, height = dx*nx, dy*ny
    # Rastergrösse begrenzen, damit auch grosse gemeinsame Perioden handhabbar bleiben.
    resolution = min(2, 1600/max(width,height))
    image = Image.new('RGB', (max(1,round(width*resolution)), max(1,round(height*resolution))), project.background_color)
    painter = ImageDraw.Draw(image)
    rx, ry = image.width/width, image.height/height
    local = motif_points(project)
    normal = rotated(local, project.rotation)
    alternate = rotated(local, project.rotation+project.rotation_angle)
    # Beide Ausrichtungen vorab berechnen. Randmotive werden mitgezeichnet,
    # damit überlappende Formen an den periodischen Grenzen erhalten bleiben.
    stroke = project.stroke_width*project.scale/100
    hx = max(abs(a) for a,b in normal+alternate)+stroke+1
    hy = max(abs(b) for a,b in normal+alternate)+stroke+1
    # Versatz ist relativ zum Abstand; negative Indizes folgen derselben Regel.
    ox = dx*project.offset/100 if project.offset_direction == 'horizontal' else 0
    oy = dy*project.offset/100 if project.offset_direction == 'vertical' else 0
    line_width = max(1,round(stroke*min(rx,ry)))
    # Motivmittelpunkte im Raster platzieren; auch über den Rand ragende Motive berücksichtigen.
    for row in range(math.ceil((-hy-oy)/dy), math.floor((height+hy)/dy)+1):
        for col in range(math.ceil((-hx-ox)/dx), math.floor((width+hx)/dx)+1):
            cx = col*dx + (row%2)*ox
            cy = row*dy + (col%2)*oy
            if cx+hx < 0 or cx-hx > width or cy+hy < 0 or cy-hy > height:
                continue
            turn = project.rotation_variation and matches(row,col,project.rotation_interval,project.rotation_direction)
            points = [((a+cx)*rx,(b+cy)*ry) for a,b in (alternate if turn else normal)]
            color = project.variation and matches(row,col,project.interval,project.direction)
            if project.filled:
                painter.polygon(points, fill=project.alternate_color if color else project.fill_color)
            if stroke > 0:
                painter.line(points+[points[0]], fill=project.stroke_color, width=line_width)
    # Neue Kachel ersetzt den bisherigen Cache; alte Filterstufen sind nicht mehr gültig.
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


def pattern_key(project):
    # Alle rasterrelevanten Parameter bilden den Schlüssel des Zwischenspeichers.
    return (tuple(project.points),project.spacing_x,project.spacing_y,project.scale,project.filled,
           project.fill_color,project.stroke_color,project.background_color,
           project.alternate_color,project.variation,project.interval,project.direction,
           project.stroke_width,project.rotation,project.rotation_variation,
           project.rotation_angle,project.rotation_interval,project.rotation_direction,
           project.offset,project.offset_direction)
    

# Nur bei geändertem Muster oder Zoom neu berechnen; sonst das vorhandene Bild zeichnen.
def draw_preview(project):
    global preview, preview_key, render_ms
    x,y,w,h = CANVAS
    if not project.points:
        return
    key = pattern_key(project)
    full_key = (key,project.zoom)
    if full_key != preview_key:
        start = perf_counter()
        tile = render_tile(project,key)
        nx, ny = period_counts(project)
        pixels = resample_tile(tile,w,h,project.zoom/100,(project.spacing_x*nx,project.spacing_y*ny))
        if preview is None:
            preview = p.create_image(w,h,p.RGB)
        preview.set_np_pixels(pixels,bands='RGB')
        preview_key = full_key
        render_ms = (perf_counter()-start)*1000
    p.image(preview,x,y)


# KI-generiert (ChatGPT): PNG-Export direkt aus den Rasterdaten, ohne UI.
# Kachelexport nutzt die vollständige Periode; Musterexport berechnet den aktuellen Ausschnitt ohne UI.
def export_image(project, kind):
    tile = render_tile(project, pattern_key(project))
    if kind == "tile":
        return tile.copy()
    nx, ny = period_counts(project)
    _, _, w, h = CANVAS
    pixels = resample_tile(tile,w,h,project.zoom/100,(project.spacing_x*nx,project.spacing_y*ny))
    return Image.fromarray(pixels)


def export_png(project, kind):
    # Nativer Dateidialog; auch Abbruch und Schreibfehler werden abgefangen.
    root = None
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        # Für Windows ungeeignete Dateinamenzeichen ersetzen.
        name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", project.name).strip(" .") or "Muster"
        suffix = "_Rapportkachel" if kind == "tile" else "_Muster"
        path = filedialog.asksaveasfilename(parent=root, title="PNG exportieren", initialfile=name+suffix+".png", defaultextension=".png", filetypes=[("PNG-Bild", "*.png")], confirmoverwrite=True)
        if not path:
            return "Export abgebrochen."
        if Path(path).suffix.lower() != ".png":
            path += ".png"
            if Path(path).exists() and not messagebox.askyesno("Datei ersetzen?", "Die PNG-Datei existiert bereits. Ersetzen?", parent=root):
                return "Export abgebrochen."
        image = export_image(project, kind)
        image.save(path, format="PNG")
        messagebox.showinfo("PNG exportiert", f"{image.width} × {image.height} Pixel\n{path}", parent=root)
        return "PNG erfolgreich exportiert."
    except Exception as error:
        if root is not None:
            try:
                messagebox.showerror("Export fehlgeschlagen", str(error), parent=root)
            except Exception:
                pass
        return "Export fehlgeschlagen: " + str(error)
    # Das temporäre Tk-Fenster auch bei Abbruch oder Fehler zuverlässig schliessen.
    finally:
        if root is not None:
            try:
                root.destroy()
            except Exception:
                pass


def zoom_position(value):
    # Die linke Hälfte des Reglers ist für kleine Zoomwerte reserviert.
    return (value-MIN_ZOOM)/(100-MIN_ZOOM)*50 if value<=100 else 50+(value-100)/300*50


# Stückweise lineare Umrechnung: feinere Steuerung unterhalb von 100 Prozent.
def zoom_value(rect):
    pos = slider_value(rect,0,100)
    return round(MIN_ZOOM+pos/50*(100-MIN_ZOOM)) if pos<=50 else round(100+(pos-50)/50*300)


# Vorschau, Bedienhilfen und gemeinsame Schaltflächen zeichnen; danach das gewählte Register.
def draw(project):
    draw_preview(project)
    if show_handles:
        draw_handles(project)
    button("Anfasspunkte: " + ("Ein" if show_handles else "Aus"),20,690,190,36)
    if show_debug:
        label(f"FPS {p.get_frame_rate():.1f} | Vorschau {render_ms:.1f} ms | Kachel {tile_ms:.1f} ms",480,694,11)
        nx, ny = period_counts(project)
        label(f"Zoom {project.zoom} % | Periode {project.spacing_x*nx} x {project.spacing_y*ny} px",480,707,11)
    else:
        label("F3: Diagnose einblenden",480,707,12)
    for i, (value, name) in enumerate(PANELS):
        button(name,810+i*88,70,86,30,tab_active=panel == value)
    button('Muster-PNG',220,690,125,36)
    button('Kachel-PNG',350,690,125,36)
    if export_status:
        label(export_status[:48],480,725,11)
    button({'rapport':'Rapport','colors':'Farben','geometry':'Ausrichtung'}[panel]+' zurücksetzen',810,642,260,34)
    button('Alles zurücksetzen',810,684,260,34)
    if panel == 'colors':
        draw_colors(project)
        return
    if panel == 'geometry':
        draw_geometry(project)
        return
    label('Rapport',810,125,22)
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


# Die Bedienhilfe bleibt innerhalb der Fläche und hat eine Mindestgrösse.
# Bei extremen Abständen ist sie eine schematische Steuerung, keine Masslinie.
def handle_layout(project):
    x, y, w, h = CANVAS
    cx, cy = x+w/2, y+h/2
    zoom = project.zoom/100
    dx = max(48, min(w/2-24, project.spacing_x*zoom))
    dy = max(48, min(h/2-24, project.spacing_y*zoom))
    return cx, cy, dx, dy


# Bedienhilfen separat über das Raster zeichnen, damit sie nicht im Export erscheinen.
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


# X, Y und XY steuern jeweils eine oder beide Abstandsrichtungen.
def handle_positions(project):
    cx, cy, dx, dy = handle_layout(project)
    return [('x',cx+dx,cy,(53,109,166)),
            ('y',cx,cy+dy,(180,91,55)),
            ('xy',cx+dx,cy+dy,(66,119,99))]


# Diagnoseanzeige umschalten, ohne das Projekt zu verändern.
def toggle_debug():
    global show_debug
    show_debug = not show_debug


# Zoom ist nur eine Ansichtseinstellung; andere Änderungen markieren das Projekt als verändert.
def update(project,attr,value):
    if attr == 'zoom':
        project.zoom = value
    else:
        project.change(attr,value)


# Gemeinsame Bedienelemente zuerst prüfen, dann Klicks an das aktive Register weitergeben.
def click(project):
    global active_slider, active_handle, show_handles, panel, export_status
    for i,(value,name) in enumerate(PANELS):
        if hit((810+i*88,70,86,30)):
            panel = value
            release()
            return
    if hit((20,690,190,36)):
        show_handles = not show_handles
        return
    if hit((220,690,125,36)) or hit((350,690,125,36)):
        export_status = export_png(project, 'view' if p.mouse_x < 345 else 'tile')
        return
    if hit((810,642,260,34)):
        {'rapport':project.reset_rapport,'colors':project.reset_colors,'geometry':project.reset_geometry}[panel]()
        return
    if hit((810,684,260,34)):
        return 'reset'
    if show_handles:
        for axis, hx, hy, color in handle_positions(project):
            if math.hypot(p.mouse_x-hx, p.mouse_y-hy) <= 16:
                # Ausgangsposition und Zoom merken, damit beim Ziehen kein Sprung entsteht.
                active_handle = (axis,p.mouse_x,p.mouse_y,project.spacing_x,project.spacing_y,project.zoom/100)
                return
    if panel == 'colors':
        click_colors(project)
        return
    if panel == 'geometry':
        click_geometry(project)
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


# Je nach aktivem Ziehzustand den passenden Parameter aktualisieren.
def drag(project):
    if active_geometry is not None:
        attr, rect, low, high = active_geometry
        project.change(attr, slider_value(rect,low,high))
    elif active_channel is not None:
        update_color(project, active_channel)
    elif active_handle is not None:
        # Bildschirmbewegung durch den Zoom teilen, um den Abstand in Musterkoordinaten zu ändern.
        axis, mx, my, sx, sy, zoom = active_handle
        if "x" in axis:
            update(project,"spacing_x",max(MIN_SPACING,min(MAX_SPACING,round(sx+(p.mouse_x-mx)/zoom))))
        if "y" in axis:
            update(project,"spacing_y",max(MIN_SPACING,min(MAX_SPACING,round(sy+(p.mouse_y-my)/zoom))))
    elif active_slider is not None:
        attr,y,low,high = active_slider
        value = zoom_value(track(y)) if attr=='zoom' else slider_value(track(y),low,high)
        update(project,attr,value)


# Alle Ziehezustände beenden, auch beim Wechsel des Registers.
def release():
    global active_slider, active_handle, active_channel, active_geometry
    active_geometry = None
    active_channel = None
    active_slider = None
    active_handle = None


# KI-generiert: kompakter RGB-Einstellungsbereich mit Live-Vorschau.
def draw_colors(project):
    label('Farben',810,125,22)
    for i,(attribute,name) in enumerate(COLOR_TARGETS):
        y = 138+i*29
        button(('> ' if attribute == color_target else '')+name,810,y,205,26)
        p.stroke(120)
        p.fill(*getattr(project,attribute))
        p.rect(1025,y,45,26,4)
    rgb = getattr(project,color_target)
    for i,name in enumerate(('Rot','Grün','Blau')):
        y = 265+i*40
        label(f'{name}: {rgb[i]}',810,y,15)
        slider((812,y+5,256,22),rgb[i],0,255)
    if color_target == "stroke_color":
        label(f'Konturdicke: {project.stroke_width} px',810,390,15)
        slider((812,395,256,22),project.stroke_width,0,10)
    button('Farbvariation: '+('Ein' if project.variation else 'Aus'),810,425)
    label(f'Jedes {project.interval}. Motiv',810,482)
    button('-',810,490,55,34,enabled=project.interval>2)
    button('+',1015,490,55,34,enabled=project.interval<8)
    label(str(project.interval),935,513)
    for i,(direction,name) in enumerate((('horizontal','Horizontal'),('vertical','Vertikal'),('diagonal','Diagonal'))):
        button(('> ' if project.direction == direction else '')+name,810,530+i*35,260,32)


# Nur den gewählten RGB-Kanal ersetzen; die anderen Kanäle bleiben unverändert.
def update_color(project, channel):
    rgb = list(getattr(project,color_target))
    rgb[channel] = slider_value((812,270+channel*40,256,22),0,255)
    project.change(color_target,tuple(rgb))


# Farbziel, RGB-Regler, Konturdicke und Variationsregel bedienen.
def click_colors(project):
    global color_target, active_channel, active_geometry
    for i,(attribute,name) in enumerate(COLOR_TARGETS):
        if hit((810,138+i*29,260,26)):
            color_target = attribute
            return
    for i in range(3):
        if hit((812,270+i*40,256,22)):
            active_channel = i
            update_color(project,i)
            return
    if color_target == "stroke_color" and hit((812,395,256,22)):
        active_geometry = ('stroke_width',(812,395,256,22),0,10)
        drag(project)
        return
    if hit((810,425,260,40)):
        project.change('variation',not project.variation)
    elif hit((810,490,55,34)):
        project.change('interval',max(2,project.interval-1))
    elif hit((1015,490,55,34)):
        project.change('interval',min(8,project.interval+1))
    else:
        for i,direction in enumerate(('horizontal','vertical','diagonal')):
            if hit((810,530+i*35,260,32)):
                project.change('direction',direction)
                return


# KI-generiert (ChatGPT): Bedienbereich für Ausrichtung und Versatz.
# Register und Geometrieregler gemeinsam für Zeichnung und Trefferprüfung definieren.
PANELS = [('rapport','Rapport'),('colors','Farben'),('geometry','Ausrichtung')]
GEOMETRY_SLIDERS = [('rotation',(812,150,256,24),-180,180),
                    ('rotation_angle',(812,310,256,24),-180,180),
                    ('offset',(812,575,256,24),0,100)]


# Globale Drehung, zusätzliche regelbasierte Drehung und Versatz anzeigen.
def draw_geometry(project):
    label('Ausrichtung',810,125,22)
    label(f'Rotation: {project.rotation}°',810,145,15)
    slider(GEOMETRY_SLIDERS[0][1],project.rotation,-180,180)
    for i,angle in enumerate((-90,0,90,180)):
        button(f'{angle}°',810+i*66,182,64,32)
    button('Drehregel: '+('Ein' if project.rotation_variation else 'Aus'),810,235)
    label(f'Zusatzwinkel: {project.rotation_angle}°',810,303,15)
    slider(GEOMETRY_SLIDERS[1][1],project.rotation_angle,-180,180)
    label(f'Jedes {project.rotation_interval}. Motiv',810,359,15)
    button('-',810,370,55,32)
    button('+',1015,370,55,32)
    label(str(project.rotation_interval),935,393)
    for i,(direction,name) in enumerate((('horizontal','Horizontal'),('vertical','Vertikal'),('diagonal','Diagonal'))):
        button(('> ' if project.rotation_direction == direction else '')+name,810,412+i*35,260,32)
    label(f'Rapportversatz: {project.offset} %',810,568,15)
    slider(GEOMETRY_SLIDERS[2][1],project.offset,0,100)
    for i,(direction,name) in enumerate((('horizontal','Zeilen'),('vertical','Spalten'))):
        button(('> ' if project.offset_direction == direction else '')+name,810+i*132,604,128,32)


# Geometrieparameter über Regler, Schnellauswahl und Schaltflächen ändern.
def click_geometry(project):
    global active_geometry
    for attr,rect,low,high in GEOMETRY_SLIDERS:
        if hit(rect):
            active_geometry = (attr,rect,low,high)
            drag(project)
            return
    for i,angle in enumerate((-90,0,90,180)):
        if hit((810+i*66,182,64,32)):
            project.change('rotation',angle)
            return
    if hit((810,235,260,40)):
        project.change('rotation_variation',not project.rotation_variation)
    elif hit((810,370,55,32)):
        project.change('rotation_interval',max(2,project.rotation_interval-1))
    elif hit((1015,370,55,32)):
        project.change('rotation_interval',min(8,project.rotation_interval+1))
    else:
        for i,direction in enumerate(('horizontal','vertical','diagonal')):
            if hit((810,412+i*35,260,32)):
                project.change('rotation_direction',direction)
                return
        for i,direction in enumerate(('horizontal','vertical')):
            if hit((810+i*132,604,128,32)):
                project.change('offset_direction',direction)
                return

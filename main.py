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
from config import WIDTH, HEIGHT
from project import Project
import stage_home, stage_draw, stage_pattern
from ui import button, label, hit, field

# Gemeinsamer Sitzungszustand: ein Projekt, eine aktive Ansicht und ggf. ein offener Dialog.
stage = 'home'
project = None
pending = None
NAME_RECT = (260, 10, 270, 40)


# py5 benötigt die Fenstergrösse in settings(), vor der eigentlichen Initialisierung.
def settings():
    p.size(WIDTH, HEIGHT)


# Einmalige Initialisierung nach dem Erstellen des Fensters.
def setup():
    p.frame_rate(30)
    p.window_title('Textile Pattern Studio v1.0.0')


# Wiederkehrender Zeichenzyklus: Kopfzeile, aktive Ansicht und zuletzt den modalen Dialog zeichnen.
def draw():
    p.background(240,239,245)
    label('Textile Pattern Studio',20,35,21)
    if project is not None:
        field.draw(project,'name',NAME_RECT)
        if project.dirty:
            label('*',532,35)
    button('Home',550,10,100)
    button('Motiv',660,10,100,enabled=project is not None)
    button('Muster',770,10,110,enabled=project is not None and project.closed)
    button('Beenden',960,10,120)
    if stage == 'home':
        stage_home.draw(project)
    elif stage == 'draw':
        stage_draw.draw(project)
    else:
        stage_pattern.draw(project)
    if pending:
        p.no_stroke()
        p.fill(0,150)
        p.rect(0,0,WIDTH,HEIGHT)
        p.fill(255)
        p.rect(270,250,560,190,8)
        titles = {'clear':'Motiv wirklich löschen?', 'new':'Neues Projekt erstellen?', 'exit':'Programm beenden?', 'reset':'Alle Einstellungen zurücksetzen?'}
        messages = {'clear':'Das gezeichnete Motiv geht verloren.',
                    'new':'Ungespeicherte Änderungen gehen verloren.',
                    'exit':'Es gibt ein ungespeichertes Projekt.',
                    'reset':'Alle Mustereinstellungen werden zurückgesetzt.'}
        actions = {'clear':'Löschen', 'new':'Neues Projekt', 'exit':'Beenden', 'reset':'Zurücksetzen'}
        label(titles[pending],300,290,23)
        label(messages[pending],300,322,16)
        if pending == 'exit':
            label('Soll das Programm wirklich beendet werden?',300,344,16)
        button('Abbrechen',300,360,230)
        button(actions[pending],550,360,230)


# Ansicht wechseln und die letzte Arbeitsansicht für das Fortsetzen merken.
def navigate(target):
    global stage
    stage_pattern.release()
    stage = target
    if project is not None and target != 'home':
        project.last_stage = target


# Bestätigte Aktionen zentral ausführen; Ansichten ändern Projektdaten nicht eigenständig beim Löschen.
def perform(action):
    global project, pending
    pending = None
    if action == 'new':
        project = Project()
        navigate('draw')
    elif action == 'clear':
        project.points.clear()
        project.closed = False
        project.dirty = True
        navigate('draw')
    elif action == 'reset':
        project.reset_pattern()
    elif action == 'exit':
        p.exit_sketch()


# Globaler Reset immer bestätigen; andere Aktionen nur bei drohendem Datenverlust.
def request(action):
    global pending
    if action == 'reset' or project is not None and (project.dirty or (action=='clear' and project.points)):
        pending = action
    else:
        perform(action)


# Mausklicks nach Priorität behandeln: Dialog, Eingabefeld, Navigation, aktive Ansicht.
def mouse_pressed():
    global pending
    if p.mouse_button != p.LEFT:
        return
    if pending:
        if hit((300,360,230,40)):
            pending = None
        elif hit((550,360,230,40)):
            perform(pending)
        return
    if project is not None:
        field.commit(project)
        if hit(NAME_RECT):
            field.start(project,'name')
            return
    if hit((960,10,120,40)):
        request('exit')
        return
    if hit((550,10,100,40)):
        navigate('home')
        return
    if project is not None:
        if hit((660,10,100,40)):
            navigate('draw')
            return
        if hit((770,10,110,40)) and project.closed:
            navigate('pattern')
            return
    if stage == 'home':
        action = stage_home.click(project)
        if action == 'new':
            request('new')
        elif action == 'continue':
            navigate(project.last_stage)
    elif stage == 'draw':
        action = stage_draw.click(project)
        if action == 'clear':
            request('clear')
        elif action == 'pattern':
            navigate('pattern')
    else:
        action = stage_pattern.click(project)
        if action == 'draw':
            navigate('draw')
        elif action == 'reset':
            request('reset')


# Ziehereignisse nur an die aktive Arbeitsansicht weitergeben, sofern kein Dialog offen ist.
def mouse_dragged():
    if not pending:
        if stage == 'draw':
            stage_draw.drag(project)
        elif stage == 'pattern':
            stage_pattern.drag(project)


# Bearbeitung abschliessen und temporäre Ziehezustände freigeben.
def mouse_released():
    if stage == 'draw' and not pending:
        stage_draw.release(project)
    stage_pattern.release()


# F3 schaltet die Diagnose um; andere Tasten gehen an das gemeinsame Eingabefeld.
def key_pressed():
    if not pending and p.key == p.CODED and p.key_code == 114:
        stage_pattern.toggle_debug()
        return
    if project is not None and not pending:
        field.key(project)


if __name__ == '__main__':
    p.run_sketch()

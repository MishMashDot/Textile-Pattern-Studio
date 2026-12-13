# KI-Kennzeichnung: Quellcode KI-generiert bzw. KI-überarbeitet mit ChatGPT (OpenAI).
# Version 0.4.0; fachliche Vorgaben und praktische Validierung durch die Projektleitung.
import py5 as p
from config import WIDTH, HEIGHT
from project import Project
import stage_home, stage_draw, stage_pattern
from ui import button, label, hit, field

stage = 'home'
project = None
pending = None
NAME_RECT = (260, 10, 270, 40)


def settings():
    p.size(WIDTH, HEIGHT)


def setup():
    p.frame_rate(30)
    p.window_title('Textile Pattern Studio v0.4.0')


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


def navigate(target):
    global stage
    stage_pattern.release()
    stage = target
    if project is not None and target != 'home':
        project.last_stage = target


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


def request(action):
    global pending
    if action == 'reset' or project is not None and (project.dirty or (action=='clear' and project.points)):
        pending = action
    else:
        perform(action)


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


def mouse_dragged():
    if not pending:
        if stage == 'draw':
            stage_draw.drag(project)
        elif stage == 'pattern':
            stage_pattern.drag(project)


def mouse_released():
    if stage == 'draw' and not pending:
        stage_draw.release(project)
    stage_pattern.release()


def key_pressed():
    if not pending and p.key == p.CODED and p.key_code == 114:
        stage_pattern.toggle_debug()
        return
    if project is not None and not pending:
        field.key(project)


if __name__ == '__main__':
    p.run_sketch()

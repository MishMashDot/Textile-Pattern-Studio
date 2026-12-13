# KI-Kennzeichnung: Quellcode KI-generiert bzw. KI-überarbeitet mit ChatGPT (OpenAI).
# Version 0.3.1; fachliche Vorgaben und praktische Validierung durch die Projektleitung.
from ui import label, button, hit


def draw(project):
    label('Was willst du heute machen?', 320, 240, 30)
    button('Neues Projekt', 400, 290)
    button('Aktuelles Projekt fortsetzen', 400, 345, enabled=project is not None)
    if project is not None:
        label('Aktuell: ' + project.name, 400, 420)
        label('Ungespeicherte Änderungen' if project.dirty else 'Keine Änderungen', 400, 450)


def click(project):
    if hit((400, 290, 260, 40)):
        return 'new'
    if project is not None and hit((400, 345, 260, 40)):
        return 'continue'

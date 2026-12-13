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
from ui import label, button, hit


# Startseite zeigt den Sitzungsstatus; Fortsetzen ist nur mit vorhandenem Projekt möglich.
def draw(project):
    label('Was willst du heute machen?', 320, 240, 30)
    button('Neues Projekt', 400, 290)
    button('Aktuelles Projekt fortsetzen', 400, 345, enabled=project is not None)
    if project is not None:
        label('Aktuell: ' + project.name, 400, 420)
        label('Ungespeicherte Änderungen' if project.dirty else 'Keine Änderungen', 400, 450)


# Aktion an main.py zurückmelden, damit dort die Sicherheitsabfrage erfolgen kann.
def click(project):
    if hit((400, 290, 260, 40)):
        return 'new'
    if project is not None and hit((400, 345, 260, 40)):
        return 'continue'

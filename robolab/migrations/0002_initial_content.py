"""Conținutul preluat de pe robolab.ro (decembrie 2026). Se editează apoi din admin."""
from datetime import time

from django.db import migrations

PRIMII_PASI = {
    'title': 'Primii pași în programare și dezvoltarea abilităților digitale',
    'short_description': 'Curs dedicat copiilor între 7 și 10 ani, la primele interacțiuni cu programarea și calculatorul',
    'description': (
        "Obiectivul principal al cursului este crearea unei relații de prietenie între copil și calculator, "
        "ca cei mici să devină creatori de conținut, nu doar simpli consumatori.\n\n"
        "Cursul îmbină noțiuni de programare cu dezvoltarea abilităților digitale. Plecăm de la înțelegerea modului "
        "în care funcționează calculatorul, folosirea corectă a tastaturii și a mouse-ului și ideea de instrucțiune, "
        "program și algoritm. Apoi învățăm să codăm în limbaje de programare vizuală precum CodeMonkey, Code.org, "
        "ScratchJR sau Scratch, în funcție de vârsta celor mici.\n\n"
        "Vârsta recomandată este între 7 și 10 ani, dar lucrăm foarte bine și cu copiii de 6 ani și jumătate. "
        "Pentru copiii de 7-8 ani, care învață să citească, folosim grafică și simboluri ușor de recunoscut. "
        "Pentru cei de 8-10 ani, care știu să citească, instrucțiunile conțin text.\n\n"
        "Cursul se întinde pe întreaga durată a anului școlar și cuprinde 32 de lecții, împărțite în module de câte 8."
    ),
    'outcomes': (
        "Să explice ce este o instrucțiune, un program și un algoritm\n"
        "Să urmeze și să dea instrucțiuni într-o ordine logică, anticipând rezultatul final\n"
        "Să scrie cod cu comenzi vizuale, pe baza algoritmilor creați anterior\n"
        "Să recunoască și să folosească bucle, condiții și variabile\n"
        "Să creeze jocuri simple în ScratchJR și Scratch\n"
        "Să navigheze în siguranță pe internet\n"
        "Să redacteze documente, prezentări și tabele\n"
        "Să creeze artă digitală\n"
        "Să folosească în siguranță fișiere și documente în cloud"
    ),
    'short_title': 'Primii pași în programare', 'picture': 'fata', 'prerequisites': 'Nu sunt', 'order': 1,
}
MINECRAFT = {
    'title': 'Programare Minecraft Modding în Java',
    'short_description': 'Copiii învață Java în timp ce se joacă Minecraft',
    'description': (
        "Copilul tău este pasionat de Minecraft? Copiii creează propriile mod-uri în Minecraft Java Edition în timp ce "
        "învață să programeze, folosind un editor special pentru începători care face trecerea de la programarea "
        "vizuală, cu drag-and-drop, la linii de cod text în Java.\n\n"
        "Copiii învață astfel Java, unul dintre cele mai populare limbaje de programare. În fiecare lecție își creează "
        "propriile mod-uri și învață fundamentele programării, precum metode și condiționale.\n\n"
        "Pentru a participa la curs este nevoie de o licență Minecraft Java Edition."
    ),
    'outcomes': (
        "Să folosească sintaxa Java pentru a scrie metode, condiționale și bucle\n"
        "Să creeze propriile mod-uri în Minecraft Java"
    ),
    'short_title': 'Minecraft Modding în Java', 'picture': 'cuburi', 'order': 2,
}

# Pe scurt, din aceeași descriere.
HIGHLIGHTS = {
    'primii-pasi-programare': (
        ('blocuri', 'Scrie cod cu blocuri', 'Bucle, condiții și variabile, cu comenzi vizuale'),
        ('joc', 'Creează jocuri simple', 'În ScratchJR și Scratch'),
        ('arta', 'Face artă digitală', 'Dar și documente, prezentări și tabele'),
        ('scut', 'Navighează în siguranță', 'Pe internet și în cloud'),
    ),
    'minecraft-modding-java': (
        ('cub', 'Creează mod-uri proprii', 'În Minecraft Java Edition, la fiecare lecție'),
        ('trepte', 'Trece de la blocuri la text', 'Cu un editor special pentru începători'),
        ('cod', 'Scrie cod în Java', 'Metode, condiționale și bucle'),
    ),
}


def load(apps, schema_editor):
    def model(name):
        return apps.get_model('robolab', name).objects.using(schema_editor.connection.alias)

    ages = {lo: model('AgeGroup').create(min_age=lo, max_age=hi) for lo, hi in ((7, 10), (10, 12), (12, 14))}
    cats = {slug: model('Category').create(
        name=name, slug=slug, order=i, picture=picture, description=description)
        for i, (name, slug, picture, description) in enumerate([
            ('Game Dev', 'game-dev', 'cuburi',
             'Copiii își codează propriile jocuri video și colaborează pentru a crea lumi noi.'),
            ('Coding', 'coding', 'fata',
             'Copiii parcurg traseul de la programarea prin blocuri vizuale la programarea text.'),
            ('Makeri', 'makeri', 'robot', ''),
            ('Creator', 'creator', 'creion',
             'Copiii produc conținut video, design 3D sau muzică digitală.'),
        ])}
    buc = model('Location').create(name='București', address='Str. Mitropolit Varlaam 127, Sector 1', order=1)
    plo = model('Location').create(name='Ploiești', address='Str. Democrației 27', order=2)
    onl = model('Location').create(name='Online', kind='online', order=3)
    reqs = {n: model('TechRequirement').create(name=n, icon=icon) for n, icon in (
        ('Laptop sau PC', 'laptop'), ('Tabletă', ''), ('Cameră web', 'webcam'), ('Internet', 'wifi'),
        ('Microfon', 'casti'), ('Acces la browser', ''), ('Descărcare software', ''),
        ('Licență Minecraft Java Edition', 'cub'))}

    # Aceleași intervale demo ca pe site-ul vechi.
    for place, slots in ((buc, ((4, 18, 0), (6, 10, 0), (7, 11, 30))),
                         (plo, ((2, 18, 0), (6, 11, 0))),
                         (onl, ((1, 19, 0), (3, 19, 0), (7, 10, 0)))):
        for day, hour, minute in slots:
            model('DemoSlot').create(location=place, weekday=day, start_time=time(hour, minute))

    minecraft = model('Course').create(slug='minecraft-modding-java', category=cats['game-dev'], **MINECRAFT)
    primii = model('Course').create(slug='primii-pasi-programare', category=cats['coding'], **PRIMII_PASI)

    for course in (primii, minecraft):
        for order, (icon, title, text) in enumerate(HIGHLIGHTS[course.slug]):
            model('Highlight').create(course=course, icon=icon, title=title, text=text, order=order)

    edition = model('Edition').create(course=primii, level='initiere', seats=8)
    edition.ages.add(ages[7])
    edition.locations.add(onl, buc)
    edition.requirements.add(reqs['Laptop sau PC'])

    edition = model('Edition').create(course=minecraft, level='intermediari', seats=8)
    edition.ages.add(ages[12])
    edition.locations.add(onl)
    edition.requirements.add(reqs['Laptop sau PC'], reqs['Internet'], reqs['Licență Minecraft Java Edition'])


class Migration(migrations.Migration):
    dependencies = [('robolab', '0001_initial')]
    operations = [migrations.RunPython(load, migrations.RunPython.noop)]

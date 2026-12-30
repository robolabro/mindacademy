from django.db import models
from django.urls import reverse


class Picture(models.TextChoices):
    """Ilustrațiile proprii: static/robolab/ill/<valoare>.svg."""
    GIRL = 'fata', 'Fata la laptop (portocaliu)'
    BOY = 'baiat', 'Băiatul cu robotul (galben)'
    CUBES = 'cuburi', 'Robotul în lumea din cuburi (albastru)'
    PENCIL = 'creion', 'Fata cu creionul uriaș (verde)'
    ROBOT = 'robot', 'Robotul (mov)'


class Icon(models.TextChoices):
    """Iconițele: static/robolab/ill/i-<valoare>.svg."""
    BLOCKS = 'blocuri', 'Blocuri'
    GAME = 'joc', 'Joc'
    CODE = 'cod', 'Cod'
    CUBE = 'cub', 'Cub'
    STEPS = 'trepte', 'Trepte'
    ART = 'arta', 'Artă'
    SHIELD = 'scut', 'Siguranță'
    LAPTOP = 'laptop', 'Calculator'
    WIFI = 'wifi', 'Internet'
    WEBCAM = 'webcam', 'Cameră web'
    HEADSET = 'casti', 'Căști cu microfon'


class AgeGroup(models.Model):
    min_age = models.PositiveSmallIntegerField("Vârstă minimă")
    max_age = models.PositiveSmallIntegerField("Vârstă maximă")

    class Meta:
        verbose_name = "Grupă de vârstă"
        verbose_name_plural = "Grupe de vârstă"
        ordering = ['min_age', 'max_age']

    @property
    def code(self):
        return f"{self.min_age}-{self.max_age}"

    def __str__(self):
        return f"{self.code} ani"


class Category(models.Model):
    name = models.CharField("Nume", max_length=60)
    slug = models.SlugField(unique=True, help_text="Adresa: /cursuri/<slug>. Diferit de slug-urile cursurilor.")
    description = models.CharField("Descriere", max_length=250, blank=True)
    picture = models.CharField("Ilustrație", max_length=10, choices=Picture.choices, default=Picture.ROBOT)
    order = models.PositiveSmallIntegerField("Ordine", default=0)

    class Meta:
        verbose_name = "Categorie"
        verbose_name_plural = "Categorii"
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Location(models.Model):
    class Kind(models.TextChoices):
        ONLINE = 'online', 'Online'
        ADDRESS = 'adresa', 'Adresă'
        AFTERSCHOOL = 'afterschool', 'Afterschool'

    name = models.CharField("Nume", max_length=80)
    kind = models.CharField("Tip", max_length=12, choices=Kind.choices, default=Kind.ADDRESS)
    address = models.CharField("Adresă", max_length=200, blank=True)
    is_active = models.BooleanField("Activă", default=True)
    order = models.PositiveSmallIntegerField("Ordine", default=0)

    class Meta:
        verbose_name = "Locație"
        verbose_name_plural = "Locații"
        ordering = ['order', 'name']

    def __str__(self):
        return f"{self.name}, {self.address}" if self.address else self.name


class TechRequirement(models.Model):
    name = models.CharField("Nume", max_length=60, unique=True)
    icon = models.CharField("Iconiță", max_length=10, choices=Icon.choices, blank=True)

    class Meta:
        verbose_name = "Cerință tehnică"
        verbose_name_plural = "Cerințe tehnice"
        ordering = ['name']

    def __str__(self):
        return self.name


class Course(models.Model):
    class Activity(models.TextChoices):
        COURSE = 'curs', 'Curs'
        WORKSHOP = 'atelier', 'Atelier'
        CAMP = 'tabara', 'Tabără'

    class Language(models.TextChoices):
        RO = 'ro', 'Română'
        EN = 'en', 'Engleză'

    activity = models.CharField("Tip activitate", max_length=10, choices=Activity.choices, default=Activity.COURSE)
    is_active = models.BooleanField(
        "Activ", default=True,
        help_text="Un curs inactiv dispare de pe site, dar înscrierile lui rămân în admin.")
    title = models.CharField("Titlu", max_length=120, help_text="Titlul complet, pentru Google și emailuri.")
    short_title = models.CharField("Titlu scurt", max_length=50, blank=True,
                                   help_text="Titlul mare de pe pagină. Gol = titlul complet.")
    slug = models.SlugField(unique=True, max_length=80, help_text="Adresa: /cursuri/<slug>")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='courses', verbose_name="Categorie")
    short_description = models.CharField("Descriere scurtă", max_length=150)
    description = models.TextField("Descriere", help_text="Un rând liber desparte paragrafele.")
    outcomes = models.TextField("Ce vom învăța, pe larg", blank=True,
                                help_text="Câte o idee pe rând. Apare sub „Descrierea completă”.")
    prerequisites = models.CharField("Cunoștințe necesare", max_length=250, blank=True,
                                     help_text="Gol = nu apare pe site.")
    language = models.CharField("Limba de predare", max_length=2, choices=Language.choices, default=Language.RO)
    picture = models.CharField("Ilustrație", max_length=10, choices=Picture.choices, default=Picture.GIRL)
    next_course = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True,
                                    verbose_name="Următorul curs recomandat")
    demo_email_text = models.TextField(
        "Text în emailul de confirmare demo", blank=True,
        help_text="Apare doar în emailul pentru acest curs. Gol = textul standard.")
    order = models.PositiveSmallIntegerField("Ordine", default=0)

    class Meta:
        verbose_name = "Curs"
        verbose_name_plural = "Cursuri"
        ordering = ['order', 'title']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('course', args=[self.slug])

    @property
    def name(self):
        return self.short_title or self.title

    @property
    def outcome_list(self):
        return [line.strip() for line in self.outcomes.splitlines() if line.strip()]

    @property
    def active_editions(self):
        return [e for e in self.editions.all() if e.is_active]

    @property
    def level(self):
        """Nivelurile edițiilor active, ex. „Începători, Intermediari”."""
        return ', '.join(dict.fromkeys(e.get_level_display() for e in self.active_editions if e.level))

    @property
    def requirements(self):
        return list({r.pk: r for e in self.active_editions for r in e.requirements.all()}.values())

    @property
    def age_groups(self):
        """Grupele de vârstă ale edițiilor active, fără dubluri."""
        found = {a.pk: a for e in self.active_editions for a in e.ages.all()}
        return sorted(found.values(), key=lambda a: (a.min_age, a.max_age))


class Highlight(models.Model):
    """Un cartonaș din „Ce va ști copilul”: iconiță și câteva cuvinte."""
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='highlights', verbose_name="Curs")
    icon = models.CharField("Iconiță", max_length=10, choices=Icon.choices, default=Icon.BLOCKS)
    title = models.CharField("Titlu", max_length=40)
    text = models.CharField("Text", max_length=90, blank=True)
    order = models.PositiveSmallIntegerField("Ordine", default=0)

    class Meta:
        verbose_name = "Cartonaș „ce va ști copilul”"
        verbose_name_plural = "Cartonașe „ce va ști copilul” (ideal 3-4)"
        ordering = ['order', 'id']

    def __str__(self):
        return self.title


class Edition(models.Model):
    class Level(models.TextChoices):
        INIT = 'initiere', 'Inițiere'
        BEGINNER = 'incepatori', 'Începători'
        INTERMEDIATE = 'intermediari', 'Intermediari'
        ADVANCED = 'avansati', 'Avansați'

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='editions', verbose_name="Curs")
    is_active = models.BooleanField("Activă", default=True)
    ages = models.ManyToManyField(AgeGroup, verbose_name="Vârste recomandate")
    level = models.CharField("Nivel", max_length=15, choices=Level.choices, blank=True)
    locations = models.ManyToManyField(Location, verbose_name="Locații")
    seats = models.PositiveSmallIntegerField("Număr locuri", default=8)
    requirements = models.ManyToManyField(TechRequirement, blank=True, verbose_name="Cerințe tehnice")
    examples = models.TextField("Exemple de proiecte", blank=True, help_text="Câte un link pe rând.")

    class Meta:
        verbose_name = "Ediție"
        verbose_name_plural = "Ediții"
        ordering = ['id']

    def __str__(self):
        ages = ', '.join(a.code for a in self.ages.all())
        level = f", {self.get_level_display()}" if self.level else ''
        return f"{self.course.title} ({ages} ani{level})"

    @property
    def example_list(self):
        return [u.strip() for u in self.examples.splitlines() if u.strip().startswith(('http://', 'https://'))]


class Weekday(models.IntegerChoices):
    MON = 1, 'Luni'
    TUE = 2, 'Marți'
    WED = 3, 'Miercuri'
    THU = 4, 'Joi'
    FRI = 5, 'Vineri'
    SAT = 6, 'Sâmbătă'
    SUN = 7, 'Duminică'


class Session(models.Model):
    """Un interval orar. Luni și miercuri la 18:00 = două rânduri."""
    edition = models.ForeignKey(Edition, on_delete=models.CASCADE, related_name='sessions', verbose_name="Ediție")
    weekday = models.PositiveSmallIntegerField("Zi", choices=Weekday.choices)
    start_time = models.TimeField("Ora începerii")

    class Meta:
        verbose_name = "Interval orar"
        verbose_name_plural = "Intervale orare"
        ordering = ['weekday', 'start_time']

    def __str__(self):
        return f"{self.get_weekday_display()} {self.start_time:%H:%M}"


class DemoSlot(models.Model):
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='demo_slots', verbose_name="Locație")
    weekday = models.PositiveSmallIntegerField("Zi", choices=Weekday.choices)
    start_time = models.TimeField("Ora începerii")
    is_active = models.BooleanField("Activ", default=True)

    class Meta:
        verbose_name = "Interval lecție demo"
        verbose_name_plural = "Intervale lecții demo"
        ordering = ['location', 'weekday', 'start_time']

    def __str__(self):
        return f"{self.get_weekday_display()} {self.start_time:%H:%M}, {self.location.name}"


class Lead(models.Model):
    class Kind(models.TextChoices):
        DEMO = 'demo', 'Lecție demo'
        ENROLL = 'inscriere', 'Înscriere curs'
        CONTACT = 'contact', 'Mesaj de contact'

    class MailStatus(models.TextChoices):
        PENDING = 'pending', 'Netrimis'
        SENT = 'sent', 'Trimis'
        FAILED = 'failed', 'Eșuat'

    kind = models.CharField("Tip", max_length=10, choices=Kind.choices)
    created_at = models.DateTimeField("Primit la", auto_now_add=True)
    contacted = models.BooleanField("Contactat", default=False)

    parent_first_name = models.CharField("Prenume părinte", max_length=64)
    parent_last_name = models.CharField("Nume părinte", max_length=64)
    email = models.EmailField("Email")
    phone = models.CharField("Telefon", max_length=10)
    child_first_name = models.CharField("Prenume copil", max_length=64, blank=True)
    child_age = models.PositiveSmallIntegerField("Vârsta copilului", null=True, blank=True)

    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Curs")
    location = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Locație")
    schedule = models.CharField("Zi și oră", max_length=120, blank=True)
    address = models.CharField("Adresă (str, nr, bl, ap, et)", max_length=200, blank=True)
    city = models.CharField("Localitate", max_length=80, blank=True)
    county = models.CharField("Județ", max_length=40, blank=True)
    message = models.TextField("Mesaj", blank=True, max_length=2000)
    marketing_agreement = models.BooleanField("Acord marketing", default=False)

    notify_status = models.CharField("Notificare către noi", max_length=8, choices=MailStatus.choices,
                                     default=MailStatus.PENDING)
    confirm_status = models.CharField("Confirmare către părinte", max_length=8, choices=MailStatus.choices,
                                      default=MailStatus.PENDING)
    mail_error = models.CharField("Eroare email", max_length=300, blank=True)

    class Meta:
        verbose_name = "Înscriere / mesaj"
        verbose_name_plural = "Înscrieri și mesaje"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_kind_display()}: {self.parent_first_name} {self.parent_last_name}"

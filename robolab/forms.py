import re

from django import forms

from .models import Course, DemoSlot, Lead, Location


class LeadForm(forms.ModelForm):
    # Capcană pentru roboți: câmp ascuns, pe care un om nu îl completează.
    website = forms.CharField(required=False, widget=forms.TextInput(
        attrs={'tabindex': '-1', 'autocomplete': 'off'}))

    kind = None

    class Meta:
        model = Lead
        fields = ['parent_first_name', 'parent_last_name', 'email', 'phone']
        widgets = {
            'parent_first_name': forms.TextInput(attrs={'autocomplete': 'given-name'}),
            'parent_last_name': forms.TextInput(attrs={'autocomplete': 'family-name'}),
            'email': forms.EmailInput(attrs={'autocomplete': 'email'}),
            'phone': forms.TextInput(attrs={'type': 'tel', 'autocomplete': 'tel', 'placeholder': '07xx xxx xxx'}),
            'message': forms.Textarea(attrs={'rows': 4}),
            'address': forms.TextInput(attrs={'autocomplete': 'street-address'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Django ar pune implicit limita modelului (max 10) și ar tăia „+40 7xx…”.
        self.fields['phone'] = forms.CharField(
            label='Telefon', max_length=20, widget=self.fields['phone'].widget)
        self.fields['phone'].widget.attrs['maxlength'] = 20

    def full_clean(self):
        super().full_clean()
        for name in self._errors or ():
            if name in self.fields:
                self.fields[name].widget.attrs.update(
                    {'aria-invalid': 'true', 'aria-describedby': f'err_{name}'})

    def clean_phone(self):
        digits = re.sub(r'[\s().\-]', '', self.cleaned_data['phone'])
        digits = re.sub(r'^(\+40|0040)', '0', digits)
        if not re.fullmatch(r'0\d{9}', digits):
            raise forms.ValidationError('Numărul de telefon trebuie să aibă 10 cifre, de exemplu 0712 345 678.')
        return digits

    @property
    def is_spam(self):
        return bool(self.cleaned_data.get('website'))

    def save(self, commit=True):
        self.instance.kind = self.kind
        return super().save(commit)


class ChildForm(LeadForm):
    """Câmpurile comune lecției demo și înscrierii."""
    child_first_name = forms.CharField(label='Prenume copil', max_length=64)
    child_age = forms.IntegerField(label='Vârsta copilului', min_value=5, max_value=18)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['location'].queryset = Location.objects.filter(is_active=True)
        self.fields['location'].empty_label = 'Alege locația'
        self.fields['location'].required = True


class DemoForm(ChildForm):
    kind = Lead.Kind.DEMO
    slot = forms.ModelChoiceField(label='Interval preferat', queryset=DemoSlot.objects.none(),
                                  required=False, empty_label='Oricare / stabilim la telefon')

    class Meta(LeadForm.Meta):
        fields = ['course', 'location', 'child_first_name', 'child_age', *LeadForm.Meta.fields,
                  'message', 'marketing_agreement']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['course'].queryset = Course.objects.filter(is_active=True)
        self.fields['course'].empty_label = 'Nu știu încă, am nevoie de o recomandare'
        self.fields['slot'].queryset = DemoSlot.objects.filter(
            is_active=True, location__is_active=True).select_related('location')
        self.order_fields(['course', 'location', 'slot'])

    def clean(self):
        data = super().clean()
        slot, location = data.get('slot'), data.get('location')
        if slot and location and slot.location_id != location.pk:
            self.add_error('slot', 'Intervalul ales este la altă locație.')
        return data

    def save(self, commit=True):
        slot = self.cleaned_data.get('slot')
        self.instance.schedule = str(slot) if slot else ''
        return super().save(commit)


class EnrollForm(ChildForm):
    kind = Lead.Kind.ENROLL
    schedule = forms.ChoiceField(label='Zi și oră')

    class Meta(LeadForm.Meta):
        fields = ['location', 'schedule', 'child_first_name', 'child_age', *LeadForm.Meta.fields,
                  'address', 'city', 'county', 'message', 'marketing_agreement']

    def __init__(self, *args, course, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.course = course
        editions = course.active_editions
        self.fields['location'].queryset = Location.objects.filter(
            is_active=True, edition__in=editions).distinct()
        # O ediție cu două zile pe săptămână apare ca o singură opțiune.
        schedules = [' și '.join(str(s) for s in e.sessions.all()) for e in editions]
        schedules = [s for s in dict.fromkeys(schedules) if s]
        self.fields['schedule'].choices = [('', 'Alege intervalul'), *[(s, s) for s in schedules]]
        if not schedules:
            del self.fields['schedule']
        for name in ('address', 'city', 'county'):
            self.fields[name].required = True


class ContactForm(LeadForm):
    kind = Lead.Kind.CONTACT

    class Meta(LeadForm.Meta):
        fields = [*LeadForm.Meta.fields, 'message']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['message'].required = True

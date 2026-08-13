from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import Allergy, Appointment, MedicalHistoryRecord, Medication

BASE_WIDGET_ATTRS = {"class": "hw-input"}


class StyledAuthenticationForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={**BASE_WIDGET_ATTRS, "autofocus": True}))
    password = forms.CharField(widget=forms.PasswordInput(attrs=BASE_WIDGET_ATTRS))


class MedicalHistoryForm(forms.ModelForm):
    class Meta:
        model = MedicalHistoryRecord
        fields = ["title", "category", "date", "notes"]
        widgets = {
            "title": forms.TextInput(attrs={**BASE_WIDGET_ATTRS, "placeholder": "e.g. Hypertension"}),
            "category": forms.Select(attrs=BASE_WIDGET_ATTRS),
            "date": forms.DateInput(attrs={**BASE_WIDGET_ATTRS, "type": "date"}),
            "notes": forms.Textarea(attrs={**BASE_WIDGET_ATTRS, "rows": 3, "placeholder": "Optional notes"}),
        }


class MedicationForm(forms.ModelForm):
    class Meta:
        model = Medication
        fields = ["name", "dosage", "frequency", "start_date", "status", "notes"]
        widgets = {
            "name": forms.TextInput(attrs={**BASE_WIDGET_ATTRS, "placeholder": "e.g. Atorvastatin"}),
            "dosage": forms.TextInput(attrs={**BASE_WIDGET_ATTRS, "placeholder": "e.g. 20mg"}),
            "frequency": forms.TextInput(attrs={**BASE_WIDGET_ATTRS, "placeholder": "e.g. Once daily"}),
            "start_date": forms.DateInput(attrs={**BASE_WIDGET_ATTRS, "type": "date"}),
            "status": forms.Select(attrs=BASE_WIDGET_ATTRS),
            "notes": forms.Textarea(attrs={**BASE_WIDGET_ATTRS, "rows": 3, "placeholder": "Optional notes"}),
        }


class MedicationQuickAddForm(forms.ModelForm):
    """A trimmed-down version of MedicationForm used only by the Enhanced
    version's inline quick-add row (Chapter 3, Section 3.2.4: Efficiency)."""

    class Meta:
        model = Medication
        fields = ["name", "dosage", "frequency", "start_date"]
        widgets = {
            "name": forms.TextInput(attrs={**BASE_WIDGET_ATTRS, "placeholder": "Medication name"}),
            "dosage": forms.TextInput(attrs={**BASE_WIDGET_ATTRS, "placeholder": "Dosage"}),
            "frequency": forms.TextInput(attrs={**BASE_WIDGET_ATTRS, "placeholder": "Frequency"}),
            "start_date": forms.DateInput(attrs={**BASE_WIDGET_ATTRS, "type": "date"}),
        }


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["provider", "reason", "date", "time", "location", "status"]
        widgets = {
            "provider": forms.TextInput(attrs={**BASE_WIDGET_ATTRS, "placeholder": "e.g. Dr Smith"}),
            "reason": forms.TextInput(attrs={**BASE_WIDGET_ATTRS, "placeholder": "e.g. Annual check-up"}),
            "date": forms.DateInput(attrs={**BASE_WIDGET_ATTRS, "type": "date"}),
            "time": forms.TimeInput(attrs={**BASE_WIDGET_ATTRS, "type": "time"}),
            "location": forms.TextInput(attrs={**BASE_WIDGET_ATTRS, "placeholder": "Optional"}),
            "status": forms.Select(attrs=BASE_WIDGET_ATTRS),
        }


class AllergyForm(forms.ModelForm):
    reaction_severity = forms.ChoiceField(
        choices=[("", "Select severity\u2026")] + Allergy.SEVERITY_CHOICES,
        widget=forms.Select(attrs=BASE_WIDGET_ATTRS),
        required=True,
        error_messages={"required": "Please select a reaction severity before saving."},
    )

    class Meta:
        model = Allergy
        fields = ["allergen", "reaction_severity", "date_identified", "notes"]
        widgets = {
            "allergen": forms.TextInput(attrs={**BASE_WIDGET_ATTRS, "placeholder": "e.g. Penicillin"}),
            "date_identified": forms.DateInput(attrs={**BASE_WIDGET_ATTRS, "type": "date"}),
            "notes": forms.Textarea(attrs={**BASE_WIDGET_ATTRS, "rows": 3, "placeholder": "Optional notes"}),
        }

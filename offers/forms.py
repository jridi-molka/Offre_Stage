from django import forms
from django.utils import timezone

from .models import Company, Offer


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ["name", "city", "website", "description"]
        labels = {"name": "Nom de l’entreprise", "city": "Ville", "website": "Site web"}


class OfferForm(forms.ModelForm):
    class Meta:
        model = Offer
        fields = ["title", "description", "city", "type", "duration_months",
                  "skills", "deadline", "status"]
        labels = {
            "title": "Titre", "city": "Ville", "type": "Type de stage",
            "duration_months": "Durée en mois", "skills": "Compétences",
            "deadline": "Date limite", "status": "Statut",
        }
        widgets = {
            "deadline": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "skills": forms.CheckboxSelectMultiple(),
            "duration_months": forms.NumberInput(attrs={"min": 1}),
        }

    def clean_deadline(self):
        deadline = self.cleaned_data["deadline"]
        if self.instance._state.adding and deadline < timezone.localdate():
            raise forms.ValidationError("La date limite est déjà passée.")
        return deadline

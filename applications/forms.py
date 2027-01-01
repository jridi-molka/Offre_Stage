from django import forms
from .models import Application


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ('cv', 'message')
        labels = {'cv': 'Votre CV (PDF, 2 Mo maximum)', 'message': 'Message (facultatif)'}
        widgets = {'cv': forms.FileInput(attrs={'accept': '.pdf'})}
        error_messages = {'cv': {'required': 'N’oubliez pas votre CV.'}}
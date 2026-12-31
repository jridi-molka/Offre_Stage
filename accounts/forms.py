from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

User = get_user_model()


class SignupForm(UserCreationForm):
    email = forms.EmailField(label='Adresse e-mail')
    role = forms.ChoiceField(label='Je suis', widget=forms.RadioSelect,
                             initial=User.Role.STUDENT, choices=[
                                 (User.Role.STUDENT, 'Étudiant'),
                                 (User.Role.COMPANY, 'Entreprise'),
                             ])
    error_messages = {'password_mismatch': 'Les deux mots de passe sont différents.'}

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'role')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.error_messages['required'] = 'N’oubliez pas ce champ.'
        self.fields['username'].help_text = 'Sans espace. Exemple : jridi_molka'
        self.fields['username'].error_messages.update({
            'invalid': 'Pas d’espace ici. Essayez par exemple jridi_molka.',
            'unique': 'Ce nom est déjà pris.',
        })
        self.fields['email'].error_messages.update({
            'invalid': 'Cet e-mail semble incomplet.',
            'unique': 'Un compte utilise déjà cet e-mail.',
        })
        self.fields['role'].error_messages['invalid_choice'] = 'Ce rôle n’est pas autorisé.'


class LoginForm(AuthenticationForm):
    error_messages = {
        'invalid_login': 'Nom ou mot de passe incorrect. Réessayez.',
        'inactive': 'Ce compte est désactivé.',
    }
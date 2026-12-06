from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from datetime import date
from .age import MIN_SIGNUP_AGE, compute_age

User = get_user_model()

class SignUpForm(forms.ModelForm):
    password1 = forms.CharField(label="Mot de passe", widget=forms.PasswordInput(attrs={"autocomplete":"new-password","placeholder":"Entrez votre mot de passe"}), strip=False)
    password2 = forms.CharField(label="Confirmer le mot de passe", widget=forms.PasswordInput(attrs={"autocomplete":"new-password","placeholder":"Confirmez votre mot de passe"}), strip=False)
    accept_terms = forms.BooleanField(label="J’accepte les conditions d’utilisation et la politique de confidentialité.")

    class Meta:
        model = User
        fields = ("username", "email", "birth_date")
        labels = {"username":"Nom d’utilisateur", "email":"Adresse e-mail", "birth_date":"Date de naissance"}
        widgets = {"username":forms.TextInput(attrs={"autocomplete":"username","placeholder":"Entrez votre nom d’utilisateur"}),"email":forms.EmailInput(attrs={"autocomplete":"email","placeholder":"Entrez votre adresse e-mail"}),"birth_date":forms.DateInput(format="%Y-%m-%d",attrs={"type":"date","autocomplete":"bday"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["birth_date"].required = True
        self.fields["birth_date"].widget.attrs["max"] = date.today().isoformat()

    def clean_birth_date(self):
        value = self.cleaned_data["birth_date"]
        age = compute_age(value)
        if value > date.today():
            raise ValidationError("La date de naissance ne peut pas être dans le futur.")
        if age > 120:
            raise ValidationError("Veuillez saisir une date de naissance valide.")
        if age < MIN_SIGNUP_AGE:
            raise ValidationError(f"Vous devez avoir au moins {MIN_SIGNUP_AGE} ans pour créer un compte.")
        return value

    def clean_username(self):
        value = self.cleaned_data["username"].strip()
        if not value.replace("_", "").replace(".", "").isalnum():
            raise ValidationError("Utilisez uniquement des lettres, chiffres, points ou tirets bas.")
        if User.objects.filter(username__iexact=value).exists():
            raise ValidationError("Ce nom d’utilisateur est déjà pris.")
        return value

    def clean_email(self):
        value = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise ValidationError("Un compte utilise déjà cette adresse e-mail.")
        return value

    def clean(self):
        cleaned = super().clean()
        first, second = cleaned.get("password1"), cleaned.get("password2")
        if first and second and first != second:
            self.add_error("password2", "Les deux mots de passe ne correspondent pas.")
        if first:
            try:
                validate_password(first, User(username=cleaned.get("username", ""), email=cleaned.get("email", "")))
            except ValidationError as exc:
                self.add_error("password1", exc)
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user

class EmailLoginForm(AuthenticationForm):
    username = forms.CharField(label="Adresse e-mail ou nom d’utilisateur", widget=forms.TextInput(attrs={"autocomplete":"username","autofocus":True,"placeholder":"Adresse e-mail ou nom d’utilisateur"}))
    password = forms.CharField(label="Mot de passe", strip=False, widget=forms.PasswordInput(attrs={"autocomplete":"current-password","placeholder":"Mot de passe"}))

class VocialaPasswordResetForm(PasswordResetForm):
    email = forms.EmailField(label="Adresse e-mail", widget=forms.EmailInput(attrs={"autocomplete":"email","placeholder":"vous@exemple.com"}))

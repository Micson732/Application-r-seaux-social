from django.test import TestCase,override_settings
from django.core import mail
from django.urls import reverse
from .models import User
from .forms import SignUpForm

@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class AccountFlowTests(TestCase):
    def test_signup_requires_terms_and_matching_passwords(self):
        form=SignUpForm(data={"username":"amina","email":"amina@example.com","password1":"Strong-Pass-24!","password2":"different","accept_terms":"on","birth_date":"2000-01-01"})
        self.assertFalse(form.is_valid())
        self.assertIn("password2",form.errors)
    def test_signup_activates_and_signs_in_without_email_confirmation(self):
        response=self.client.post(reverse("accounts:signup"),{"username":"amina","email":"amina@example.com","password1":"Strong-Pass-24!","password2":"Strong-Pass-24!","accept_terms":"on","birth_date":"2000-01-01"})
        self.assertRedirects(response,reverse("core:home"))
        user=User.objects.get(username="amina")
        self.assertTrue(user.is_active)
        self.assertEqual(int(self.client.session["_auth_user_id"]),user.pk)
        self.assertEqual(mail.outbox,[])
    def test_signup_returns_to_the_public_page_that_invited_registration(self):
        response=self.client.post(reverse("accounts:signup"),{"username":"amina","email":"amina@example.com","password1":"Strong-Pass-24!","password2":"Strong-Pass-24!","accept_terms":"on","birth_date":"2000-01-01","next":"/recherche/"})
        self.assertRedirects(response,"/recherche/")
    def test_login_redirects_to_feed_for_active_user(self):
        user=User.objects.create_user(username="amina",email="amina@example.com",password="Strong-Pass-24!",is_active=True)
        response=self.client.post(reverse("accounts:login"),{"username":user.email,"password":"Strong-Pass-24!"})
        self.assertRedirects(response,reverse("core:home"))

class AgeTests(TestCase):
    base={"username":"amina","email":"amina@example.com","password1":"Strong-Pass-24!","password2":"Strong-Pass-24!","accept_terms":"on"}
    def test_signup_requires_birth_date(self):
        form=SignUpForm(data=self.base)
        self.assertFalse(form.is_valid())
        self.assertIn("birth_date",form.errors)
    def test_signup_refuses_under_minimum_age(self):
        from datetime import date
        recent=date.today().replace(year=date.today().year-10).isoformat()
        form=SignUpForm(data={**self.base,"birth_date":recent})
        self.assertFalse(form.is_valid())
        self.assertIn("birth_date",form.errors)
    def test_signup_refuses_future_date(self):
        form=SignUpForm(data={**self.base,"birth_date":"2999-01-01"})
        self.assertFalse(form.is_valid())
    def test_age_and_adult_flag(self):
        from datetime import date
        from .age import compute_age
        self.assertEqual(compute_age(date(2008,12,7),today=date(2026,12,6)),17)
        self.assertEqual(compute_age(date(2008,12,6),today=date(2026,12,6)),18)
        self.assertFalse(User(username="x",email="x@e.com").is_adult)
        adult=User(username="y",email="y@e.com",birth_date=date(1990,1,1))
        self.assertTrue(adult.is_adult)

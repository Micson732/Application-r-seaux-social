from django.contrib.auth.models import AbstractUser
from django.db import models
from .age import ADULT_AGE, compute_age

class User(AbstractUser):
    email = models.EmailField("adresse e-mail", unique=True)
    is_verified = models.BooleanField("badge vérifié", default=False)
    bio = models.CharField("biographie", max_length=180, blank=True)
    avatar = models.ImageField("photo de profil", upload_to="avatars/%Y/%m/", blank=True)
    is_private = models.BooleanField("compte privé", default=False)
    is_banned = models.BooleanField("banni définitivement", default=False)
    suspended_until = models.DateTimeField("suspendu jusqu’au", null=True, blank=True)
    birth_date = models.DateField("date de naissance", null=True, blank=True)
    created_at = models.DateTimeField("créé le", auto_now_add=True)

    class Meta:
        ordering = ["username"]
        indexes = [models.Index(fields=["username"]), models.Index(fields=["email"])]

    @property
    def age(self):
        return compute_age(self.birth_date)

    @property
    def is_adult(self):
        """Faux si la date de naissance est inconnue : par prudence, le compte est traité comme mineur."""
        age = self.age
        return age is not None and age >= ADULT_AGE

    def __str__(self):
        return f"@{self.username}"

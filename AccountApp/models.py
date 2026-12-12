from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MinLengthValidator, RegexValidator
from django.db import models
from django.utils import timezone


phone_validator = RegexValidator(
    regex=r'^\d{8}$',
    message='Le telephone doit contenir exactement 8 chiffres.'
)


def validate_past_date(value):
    if value >= timezone.localdate():
        raise ValidationError(
            "La date de naissance doit etre anterieure a aujourd'hui."
        )


class User(AbstractUser):
    pass


class Specialty(models.Model):
    class Meta:
        verbose_name = 'Spécialité'
        verbose_name_plural = 'Spécialités'

    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Doctor(User):
    class Meta:
        verbose_name = 'Médecin'
        verbose_name_plural = 'Médecins'

    license_number = models.CharField(
        max_length=6,
        unique=True,
        validators=[MinLengthValidator(6)]
    )
    phone = models.CharField(
        max_length=8,
        validators=[phone_validator]
    )
    specialties = models.ManyToManyField(Specialty)

    def __str__(self):
        return self.get_full_name() or self.username


class Patient(User):
    class Meta:
        verbose_name = 'Patient'
        verbose_name_plural = 'Patients'

    national_id = models.CharField(
        max_length=8,
        unique=True,
        validators=[RegexValidator(r'^\d{8}$')]
    )
    phone = models.CharField(
        max_length=8,
        validators=[phone_validator]
    )
    birth_date = models.DateField(
        validators=[validate_past_date]
    )

    def __str__(self):
        return self.get_full_name() or self.username
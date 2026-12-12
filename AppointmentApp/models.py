from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'En attente'
        CONFIRMED = 'CONFIRMED', 'Confirme'
        CANCELLED = 'CANCELLED', 'Annule'

    doctor = models.ForeignKey(
        'AccountApp.Doctor',
        on_delete=models.PROTECT,
        related_name='appointments'
    )
    patient = models.ForeignKey(
        'AccountApp.Patient',
        on_delete=models.PROTECT,
        related_name='appointments'
    )
    appointment_date = models.DateTimeField()
    reason = models.TextField()
    prescription = models.FileField(
        upload_to='prescriptions/',
        blank=True,
        validators=[FileExtensionValidator(['pdf'])]
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING
    )
    duration_minutes = models.PositiveIntegerField(default=30)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['appointment_date']
        constraints = [
            models.UniqueConstraint(
                fields=['doctor', 'appointment_date'],
                name='unique_doctor_appointment_date'
            )
        ]

    def clean(self):
        super().clean()

        if self.appointment_date is None:
            return

        previous_date = None

        if self.pk:
            previous_date = (
                type(self).objects.filter(pk=self.pk)
                .values_list('appointment_date', flat=True)
                .first()
            )

        if previous_date is None or previous_date != self.appointment_date:
            if self.appointment_date <= timezone.now():
                raise ValidationError({
                    'appointment_date': 'Le rendez-vous doit etre dans le futur.'
                })

    def __str__(self):
        return f'{self.patient} - {self.doctor} - {self.appointment_date}'

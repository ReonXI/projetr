from datetime import timedelta

from django.contrib import admin
from django.utils import timezone

from .models import Appointment


class DateRangeFilter(admin.SimpleListFilter):
    title = 'Date du rendez-vous'
    parameter_name = 'periode'

    def lookups(self, request, model_admin):
        return (
            ('today', "Aujourd'hui"),
            ('week', 'Cette semaine'),
            ('future', 'A venir'),
        )

    def queryset(self, request, queryset):
        today = timezone.localdate()

        if self.value() == 'today':
            return queryset.filter(appointment_date__date=today)

        if self.value() == 'week':
            monday = today - timedelta(days=today.weekday())
            next_monday = monday + timedelta(days=7)
            return queryset.filter(
                appointment_date__date__gte=monday,
                appointment_date__date__lt=next_monday,
            )

        if self.value() == 'future':
            return queryset.filter(appointment_date__gt=timezone.now())

        return queryset


class AppointmentInline(admin.StackedInline):
    model = Appointment
    fk_name = 'patient'
    extra = 0
    show_change_link = True


@admin.action(description='Confirmer les rendez-vous selectionnes')
def confirm_appointments(modeladmin, request, queryset):
    queryset.update(status=Appointment.Status.CONFIRMED)


@admin.action(description='Annuler les rendez-vous selectionnes')
def cancel_appointments(modeladmin, request, queryset):
    queryset.update(status=Appointment.Status.CANCELLED)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        'appointment_date',
        'doctor',
        'patient',
        'duration_minutes',
        'status',
    )

    list_filter = ('status', 'doctor', DateRangeFilter)

    search_fields = (
        'patient__last_name',
        'patient__national_id',
        'doctor__last_name',
        'doctor__license_number',
    )

    ordering = ('-appointment_date',)

    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Participants', {
            'fields': ('doctor', 'patient'),
        }),
        ('Planification', {
            'fields': ('appointment_date', 'duration_minutes', 'status'),
        }),
        ('Dossier', {
            'fields': ('reason', 'prescription'),
        }),
        ('Suivi', {
            'fields': ('created_at', 'updated_at'),
        }),
    )

    actions = [confirm_appointments, cancel_appointments]

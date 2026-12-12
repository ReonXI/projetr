from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.utils.html import escape
from django.views.generic import ListView

from .models import Doctor, Patient


def bonjour(request, classe):
    return HttpResponse(f"Bonjour {escape(classe)}")


class ListMedecin(ListView):
    model = Doctor
    template_name = 'AccountApp/list_medecins.html'
    context_object_name = 'medecins'

    def get_queryset(self):
        return Doctor.objects.order_by(
            'username'
        ).prefetch_related('specialties')


def DetailMedecin(request, doctor_id):
    doctor = get_object_or_404(Doctor, pk=doctor_id)

    return render(
        request,
        'AccountApp/detail_medecin.html',
        {
            'doctor': doctor,
            'specialties': doctor.specialties.all(),
            'appointments': doctor.appointments.select_related('patient'),
        }
    )


class ListPatient(ListView):
    model = Patient
    template_name = 'AccountApp/list_patients.html'
    context_object_name = 'patients'
    ordering = ['last_name']

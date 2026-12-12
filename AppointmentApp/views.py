from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.generic import CreateView, DetailView, ListView

from AccountApp.models import Patient
from .models import Appointment


def ListeRdvParStatut(request, status):
    status_mapping = {
        'en-attente': Appointment.Status.PENDING,
        'confirme': Appointment.Status.CONFIRMED,
        'annule': Appointment.Status.CANCELLED,
    }

    rendez_vous = (
        Appointment.objects
        .filter(status=status_mapping[status])
        .select_related('doctor', 'patient')
        .order_by('appointment_date')
    )

    return render(
        request,
        'AppointmentApp/rdv_par_statut.html',
        {'rendez_vous': rendez_vous, 'status': status}
    )


def MesRdv(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id)

    rendez_vous = (
        Appointment.objects
        .filter(patient=patient)
        .select_related('doctor')
        .order_by('appointment_date')
    )

    return render(
        request,
        'AppointmentApp/mes_rdv.html',
        {'patient': patient, 'rendez_vous': rendez_vous}
    )


def DetailRdv(request, patient_id, rdv_id):
    rdv = get_object_or_404(
        Appointment.objects.select_related('doctor', 'patient'),
        pk=rdv_id,
        patient_id=patient_id
    )

    return render(
        request,
        'AppointmentApp/detail_rdv.html',
        {'rdv': rdv}
    )


class AppointmentListView(ListView):
    model = Appointment
    template_name = 'AppointmentApp/appointment_list.html'
    context_object_name = 'rendez_vous'

    def get_queryset(self):
        return Appointment.objects.select_related('doctor', 'patient')


class AppointmentDetailView(DetailView):
    model = Appointment
    template_name = 'AppointmentApp/appointment_detail.html'
    context_object_name = 'rdv'


class PrendreRdv(CreateView):
    model = Appointment
    fields = ['doctor', 'appointment_date', 'reason']
    template_name = 'AppointmentApp/appointment_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(
            Patient,
            pk=kwargs['patient_id']
        )
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patient'] = self.patient
        return context

    def form_valid(self, form):
        form.instance.patient = self.patient
        form.instance.status = Appointment.Status.PENDING
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('mes_rdv', kwargs={
            'patient_id': self.patient.pk
        })


from django.views.generic import UpdateView


class UpdateRdv(UpdateView):
    model = Appointment
    fields = ['appointment_date', 'reason']
    template_name = 'AppointmentApp/appointment_update.html'
    pk_url_kwarg = 'rdv_id'

    def get_queryset(self):
        return Appointment.objects.filter(
            patient_id=self.kwargs['patient_id'],
            status=Appointment.Status.PENDING
        )

    def get_success_url(self):
        return reverse('mes_rdv', kwargs={
            'patient_id': self.kwargs['patient_id']
        })


from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import DeleteView


@require_POST
def AnnulerRdv(request, patient_id, rdv_id):
    rdv = get_object_or_404(
        Appointment,
        pk=rdv_id,
        patient_id=patient_id
    )

    if rdv.status != Appointment.Status.CANCELLED:
        Appointment.objects.filter(pk=rdv.pk).update(
            status=Appointment.Status.CANCELLED
        )

    return redirect('mes_rdv', patient_id=patient_id)


class DeleteRdv(DeleteView):
    model = Appointment
    template_name = 'AppointmentApp/appointment_confirm_delete.html'
    pk_url_kwarg = 'rdv_id'
    success_url = reverse_lazy('liste_patients')

    def get_queryset(self):
        return Appointment.objects.filter(
            patient_id=self.kwargs['patient_id']
        )

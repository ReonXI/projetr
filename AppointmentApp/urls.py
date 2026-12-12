from django.urls import path, re_path
from . import views

urlpatterns = [
    path('', views.AppointmentListView.as_view(), name='liste_rdv'),

    path(
        'detail/<int:pk>/',
        views.AppointmentDetailView.as_view(),
        name='rdv_detail'
    ),

    re_path(
        r'^rendez-vous/(?P<status>en-attente|confirme|annule)/$',
        views.ListeRdvParStatut,
        name='rdv_par_statut'
    ),

    path(
        '<int:patient_id>/nouveau/',
        views.PrendreRdv.as_view(),
        name='prendre_rdv'
    ),

    path(
        '<int:patient_id>/<int:rdv_id>/modifier/',
        views.UpdateRdv.as_view(),
        name='update_rdv'
    ),

    path(
        '<int:patient_id>/<int:rdv_id>/annuler/',
        views.AnnulerRdv,
        name='annuler_rdv'
    ),

    path(
        '<int:patient_id>/<int:rdv_id>/supprimer/',
        views.DeleteRdv.as_view(),
        name='delete_rdv'
    ),

    path('<int:patient_id>/', views.MesRdv, name='mes_rdv'),

    path(
        '<int:patient_id>/<int:rdv_id>/',
        views.DetailRdv,
        name='detail_rdv'
    ),
]

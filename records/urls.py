from django.urls import path

from . import views

app_name = "records"

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("", views.dashboard, name="dashboard"),
    path("search/", views.search, name="search"),

    path("medical-history/", views.medical_history_list, name="medical_history"),
    path("medical-history/add/", views.medical_history_add, name="medical_history_add"),
    path("medical-history/<int:pk>/edit/", views.medical_history_edit, name="medical_history_edit"),
    path("medical-history/<int:pk>/delete/", views.medical_history_delete, name="medical_history_delete"),
    path("medical-history/<int:pk>/undo/", views.medical_history_undo, name="medical_history_undo"),

    path("medications/", views.medications_list, name="medications"),
    path("medications/add/", views.medication_add, name="medication_add"),
    path("medications/<int:pk>/edit/", views.medication_edit, name="medication_edit"),
    path("medications/<int:pk>/delete/", views.medication_delete, name="medication_delete"),
    path("medications/<int:pk>/undo/", views.medication_undo, name="medication_undo"),

    path("appointments/", views.appointments_list, name="appointments"),
    path("appointments/add/", views.appointment_add, name="appointment_add"),
    path("appointments/<int:pk>/edit/", views.appointment_edit, name="appointment_edit"),
    path("appointments/<int:pk>/delete/", views.appointment_delete, name="appointment_delete"),
    path("appointments/<int:pk>/undo/", views.appointment_undo, name="appointment_undo"),

    path("allergies/", views.allergies_list, name="allergies"),
    path("allergies/add/", views.allergy_add, name="allergy_add"),
    path("allergies/<int:pk>/delete/", views.allergy_delete, name="allergy_delete"),
    path("allergies/<int:pk>/undo/", views.allergy_undo, name="allergy_undo"),

    path("test-results/", views.test_results_list, name="test_results"),
]

from datetime import date

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.html import format_html

from .forms import (
    AllergyForm,
    AppointmentForm,
    MedicalHistoryForm,
    MedicationForm,
    MedicationQuickAddForm,
    StyledAuthenticationForm,
)
from .models import Allergy, Appointment, MedicalHistoryRecord, Medication, TestResult


def login_view(request):
    if request.user.is_authenticated:
        return redirect("records:dashboard")
    form = StyledAuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        auth_login(request, form.get_user())
        return redirect("records:dashboard")
    return render(request, "records/login.html", {"form": form})


@login_required
def logout_view(request):
    auth_logout(request)
    return redirect("records:login")


def _success(request, message):
    """Only show a confirmation banner in the Enhanced version (Error
    Prevention / Visibility feature). The Basic version saves silently and
    relies on the item simply appearing (or disappearing) from the list."""
    if settings.FEATURES["success_messages"]:
        messages.success(request, message)


def _handle_delete(request, model, pk, list_url_name, undo_url_name, type_label, label_getter):
    """Shared delete logic for all four record types, branching on the
    undo_delete feature flag (Chapter 3, Error Prevention category):

    - Basic version: no confirmation step. The list page's Delete button
      submits directly by POST and the record is permanently removed on
      that single click - matching "the entry is removed immediately on
      confirmation click" in the Basic/Enhanced interface design.
    - Enhanced version: clicking Delete navigates to a confirmation page
      (GET). Confirming (POST) soft-deletes the record - it disappears
      from every list immediately, matching the Basic version's outcome -
      but a success banner with an "Undo" link is shown, which restores it.
    """
    obj = get_object_or_404(model, pk=pk, patient=request.user, is_deleted=False)

    if not settings.FEATURES["undo_delete"]:
        if request.method == "POST":
            label = label_getter(obj)
            obj.delete()
            _success(request, f"\u201c{label}\u201d was removed.")
        return redirect(list_url_name)

    if request.method == "POST":
        label = label_getter(obj)
        obj.is_deleted = True
        obj.save(update_fields=["is_deleted"])
        undo_url = reverse(undo_url_name, args=[obj.pk])
        _success(
            request,
            format_html(
                '\u201c{}\u201d was removed. <a href="{}" class="hw-undo-link">Undo</a>',
                label, undo_url,
            ),
        )
        return redirect(list_url_name)

    return render(request, "records/confirm_delete.html", {"object": obj, "type_label": type_label})


def _handle_undo(request, model, pk, list_url_name):
    """Restore a soft-deleted record. Only reachable when undo_delete is
    enabled, since only then are records ever soft- rather than hard-deleted."""
    obj = get_object_or_404(model, pk=pk, patient=request.user, is_deleted=True)
    obj.is_deleted = False
    obj.save(update_fields=["is_deleted"])
    _success(request, "The item was restored.")
    return redirect(list_url_name)


@login_required
def dashboard(request):
    user = request.user
    history_qs = MedicalHistoryRecord.objects.filter(patient=user, is_deleted=False)
    medications_qs = Medication.objects.filter(patient=user, is_deleted=False)
    appointments_qs = Appointment.objects.filter(patient=user, is_deleted=False)
    allergies_qs = Allergy.objects.filter(patient=user, is_deleted=False)
    test_results_qs = TestResult.objects.filter(patient=user, is_deleted=False)

    medication_count = medications_qs.filter(status="active").count()
    upcoming_appointments = appointments_qs.filter(status="upcoming").order_by("date", "time")
    history_count = history_qs.count()
    allergy_count = allergies_qs.count()

    # A lightweight "record completeness" measure, only surfaced as a
    # progress indicator in the Enhanced version (Visibility feature).
    sections_present = sum([
        history_count > 0,
        medication_count > 0,
        upcoming_appointments.exists(),
        allergy_count > 0,
    ])
    completeness_percent = int((sections_present / 4) * 100)

    context = {
        "history_count": history_count,
        "medication_count": medication_count,
        "upcoming_appointments": upcoming_appointments[:3],
        "next_appointment": upcoming_appointments.first(),
        "allergy_count": allergy_count,
        "completeness_percent": completeness_percent,
        "recent_history": history_qs[:3],
        "recent_test_results": test_results_qs[:3],
    }
    return render(request, "records/dashboard.html", context)


@login_required
def search(request):
    """Global search across all record types. Only reachable in the
    Enhanced version (Efficiency feature) - the URL is still routable in
    Basic for safety, but no template links to it and it is not part of
    the Basic version's intended navigation."""
    query = request.GET.get("q", "").strip()
    results = {"history": [], "medications": [], "appointments": [], "allergies": []}
    if query:
        results["history"] = MedicalHistoryRecord.objects.filter(
            patient=request.user, is_deleted=False, title__icontains=query
        )
        results["medications"] = Medication.objects.filter(
            patient=request.user, is_deleted=False, name__icontains=query
        )
        results["appointments"] = Appointment.objects.filter(
            patient=request.user, is_deleted=False, provider__icontains=query
        )
        results["allergies"] = Allergy.objects.filter(
            patient=request.user, is_deleted=False, allergen__icontains=query
        )
    return render(request, "records/search_results.html", {"query": query, "results": results})


# ---------------------------------------------------------------------------
# Medical history
# ---------------------------------------------------------------------------

@login_required
def medical_history_list(request):
    records = MedicalHistoryRecord.objects.filter(patient=request.user, is_deleted=False)
    return render(request, "records/medical_history_list.html", {"records": records})


@login_required
def medical_history_add(request):
    form = MedicalHistoryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        record = form.save(commit=False)
        record.patient = request.user
        record.save()
        _success(request, f"\u201c{record.title}\u201d was added to your medical history.")
        return redirect("records:medical_history")
    return render(request, "records/medical_history_form.html", {"form": form, "mode": "add"})


@login_required
def medical_history_edit(request, pk):
    record = get_object_or_404(MedicalHistoryRecord, pk=pk, patient=request.user, is_deleted=False)
    form = MedicalHistoryForm(request.POST or None, instance=record)
    if request.method == "POST" and form.is_valid():
        form.save()
        _success(request, f"\u201c{record.title}\u201d was updated.")
        return redirect("records:medical_history")
    return render(request, "records/medical_history_form.html", {"form": form, "mode": "edit", "record": record})


@login_required
def medical_history_delete(request, pk):
    return _handle_delete(
        request, MedicalHistoryRecord, pk,
        "records:medical_history", "records:medical_history_undo",
        "medical history entry", lambda o: o.title,
    )


@login_required
def medical_history_undo(request, pk):
    return _handle_undo(request, MedicalHistoryRecord, pk, "records:medical_history")


# ---------------------------------------------------------------------------
# Medications
# ---------------------------------------------------------------------------

@login_required
def medications_list(request):
    medications = Medication.objects.filter(patient=request.user, is_deleted=False)
    quick_add_form = MedicationQuickAddForm()
    if request.method == "POST" and settings.FEATURES["quick_add"]:
        quick_add_form = MedicationQuickAddForm(request.POST)
        if quick_add_form.is_valid():
            medication = quick_add_form.save(commit=False)
            medication.patient = request.user
            medication.save()
            _success(request, f"\u201c{medication.name}\u201d was added to your medications.")
            return redirect("records:medications")
    return render(
        request,
        "records/medications_list.html",
        {"medications": medications, "quick_add_form": quick_add_form},
    )


@login_required
def medication_add(request):
    form = MedicationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        medication = form.save(commit=False)
        medication.patient = request.user
        medication.save()
        _success(request, f"\u201c{medication.name}\u201d was added to your medications.")
        return redirect("records:medications")
    return render(request, "records/medication_form.html", {"form": form, "mode": "add"})


@login_required
def medication_edit(request, pk):
    medication = get_object_or_404(Medication, pk=pk, patient=request.user, is_deleted=False)
    form = MedicationForm(request.POST or None, instance=medication)
    if request.method == "POST" and form.is_valid():
        form.save()
        _success(request, f"\u201c{medication.name}\u201d was updated.")
        return redirect("records:medications")
    return render(request, "records/medication_form.html", {"form": form, "mode": "edit", "medication": medication})


@login_required
def medication_delete(request, pk):
    return _handle_delete(
        request, Medication, pk,
        "records:medications", "records:medication_undo",
        "medication", lambda o: o.name,
    )


@login_required
def medication_undo(request, pk):
    return _handle_undo(request, Medication, pk, "records:medications")


# ---------------------------------------------------------------------------
# Appointments
# ---------------------------------------------------------------------------

@login_required
def appointments_list(request):
    appointments = Appointment.objects.filter(patient=request.user, is_deleted=False)
    return render(request, "records/appointments_list.html", {"appointments": appointments, "today": date.today()})


@login_required
def appointment_add(request):
    form = AppointmentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        appointment = form.save(commit=False)
        appointment.patient = request.user
        appointment.save()
        _success(request, f"Appointment with {appointment.provider} was added.")
        return redirect("records:appointments")
    return render(request, "records/appointment_form.html", {"form": form, "mode": "add"})


@login_required
def appointment_edit(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk, patient=request.user, is_deleted=False)
    form = AppointmentForm(request.POST or None, instance=appointment)
    if request.method == "POST" and form.is_valid():
        form.save()
        _success(request, f"Appointment with {appointment.provider} was updated.")
        return redirect("records:appointments")
    return render(
        request, "records/appointment_form.html", {"form": form, "mode": "edit", "appointment": appointment}
    )


@login_required
def appointment_delete(request, pk):
    return _handle_delete(
        request, Appointment, pk,
        "records:appointments", "records:appointment_undo",
        "appointment", lambda o: f"{o.provider} on {o.date}",
    )


@login_required
def appointment_undo(request, pk):
    return _handle_undo(request, Appointment, pk, "records:appointments")


# ---------------------------------------------------------------------------
# Allergies
# ---------------------------------------------------------------------------

@login_required
def allergies_list(request):
    allergies = Allergy.objects.filter(patient=request.user, is_deleted=False)
    return render(request, "records/allergies_list.html", {"allergies": allergies})


@login_required
def allergy_add(request):
    form = AllergyForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        allergy = form.save(commit=False)
        allergy.patient = request.user
        allergy.save()
        _success(request, f"\u201c{allergy.allergen}\u201d was added to your allergies.")
        return redirect("records:allergies")
    return render(request, "records/allergy_form.html", {"form": form, "mode": "add"})


@login_required
def allergy_delete(request, pk):
    return _handle_delete(
        request, Allergy, pk,
        "records:allergies", "records:allergy_undo",
        "allergy", lambda o: o.allergen,
    )


@login_required
def allergy_undo(request, pk):
    return _handle_undo(request, Allergy, pk, "records:allergies")


# ---------------------------------------------------------------------------
# Test results
# ---------------------------------------------------------------------------
# Read-only: results come from a lab/clinician rather than being entered by
# the patient, so this section is pre-seeded with its own table (see
# management/commands/seed_data.py) and has no add/edit/delete views, and no
# search or filter controls.

@login_required
def test_results_list(request):
    results = TestResult.objects.filter(patient=request.user, is_deleted=False)
    return render(request, "records/test_results_list.html", {"results": results})

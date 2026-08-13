from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse


class MedicalHistoryRecord(models.Model):
    """A past diagnosis or procedure in the patient's medical history."""

    CATEGORY_CHOICES = [
        ("diagnosis", "Diagnosis"),
        ("procedure", "Procedure"),
        ("condition", "Ongoing condition"),
    ]

    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="history_records")
    title = models.CharField(max_length=150)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="diagnosis")
    date = models.DateField()
    notes = models.TextField(blank=True)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.title} ({self.date})"

    def get_absolute_url(self):
        return reverse("records:medical_history")


class Medication(models.Model):
    """A medication the patient is taking or has taken."""

    STATUS_CHOICES = [
        ("active", "Active"),
        ("completed", "Completed"),
        ("paused", "Paused"),
    ]

    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="medications")
    name = models.CharField(max_length=150)
    dosage = models.CharField(max_length=80, help_text="e.g. 20mg")
    frequency = models.CharField(max_length=80, help_text="e.g. Once daily")
    start_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    notes = models.TextField(blank=True)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} {self.dosage}"

    def get_absolute_url(self):
        return reverse("records:medications")


class Appointment(models.Model):
    """An upcoming or past appointment with a healthcare provider."""

    STATUS_CHOICES = [
        ("upcoming", "Upcoming"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="appointments")
    provider = models.CharField(max_length=150, help_text="e.g. Dr Smith")
    reason = models.CharField(max_length=150, help_text="e.g. Annual check-up")
    date = models.DateField()
    time = models.TimeField()
    location = models.CharField(max_length=150, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="upcoming")
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "time"]

    def __str__(self):
        return f"{self.provider} on {self.date}"

    def get_absolute_url(self):
        return reverse("records:appointments")


class Allergy(models.Model):
    """A known allergy or adverse reaction."""

    SEVERITY_CHOICES = [
        ("mild", "Mild"),
        ("moderate", "Moderate"),
        ("severe", "Severe"),
    ]

    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="allergies")
    allergen = models.CharField(max_length=150)
    reaction_severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    date_identified = models.DateField()
    notes = models.TextField(blank=True)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "allergies"

    def __str__(self):
        return self.allergen

    def get_absolute_url(self):
        return reverse("records:allergies")


class TestResult(models.Model):
    """A lab or diagnostic test result. Read-only from the patient's point of
    view - these are produced by a clinician/lab, not entered by the patient -
    so unlike the other record types this one ships pre-seeded with its own
    table and has no add/edit UI."""

    STATUS_CHOICES = [
        ("normal", "Normal"),
        ("abnormal", "Abnormal"),
    ]

    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="test_results")
    test_name = models.CharField(max_length=150, help_text="e.g. Complete Blood Count (CBC)")
    result_summary = models.CharField(max_length=200, help_text="e.g. Within normal range")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="normal")
    date = models.DateField()
    provider = models.CharField(max_length=150, help_text="e.g. Dr Ahmed or City Health Centre")
    notes = models.TextField(blank=True)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "id"]

    def __str__(self):
        return f"{self.test_name} ({self.date})"

    def get_absolute_url(self):
        return reverse("records:test_results")

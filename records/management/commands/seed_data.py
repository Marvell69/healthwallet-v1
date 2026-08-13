from datetime import date, time, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from records.models import Allergy, Appointment, MedicalHistoryRecord, Medication, TestResult


class Command(BaseCommand):
    help = (
        "Seed HealthWallet with fictional, synthetic demo data (no real "
        "personal or health information). Run once per version database, "
        "e.g. HEALTHWALLET_VERSION=basic python manage.py seed_data and "
        "HEALTHWALLET_VERSION=enhanced python manage.py seed_data, so both "
        "versions start from an identical baseline."
    )

    def handle(self, *args, **options):
        user, created = User.objects.get_or_create(
            username="testuser",
            defaults={"first_name": "Alex", "last_name": "Morgan", "email": "testuser@example.invalid"},
        )
        if created:
            user.set_password("Testpass123!")
            user.save()
            self.stdout.write(self.style.SUCCESS("Created demo user 'testuser' / 'Testpass123!'"))
        else:
            self.stdout.write("Demo user 'testuser' already exists \u2014 re-seeding their records.")

        # Clear any existing records for a clean, repeatable seed.
        MedicalHistoryRecord.objects.filter(patient=user).delete()
        Medication.objects.filter(patient=user).delete()
        Appointment.objects.filter(patient=user).delete()
        Allergy.objects.filter(patient=user).delete()
        TestResult.objects.filter(patient=user).delete()

        today = date.today()

        MedicalHistoryRecord.objects.bulk_create([
            MedicalHistoryRecord(
                patient=user, title="Hypertension", category="condition",
                date=date(today.year - 3, 3, 14),
                notes="Diagnosed during a routine check-up; managed with medication and diet.",
            ),
            MedicalHistoryRecord(
                patient=user, title="Type 2 Diabetes", category="condition",
                date=date(today.year - 2, 9, 2),
                notes="Diagnosed following routine bloodwork.",
            ),
            MedicalHistoryRecord(
                patient=user, title="Appendectomy", category="procedure",
                date=date(today.year - 6, 6, 21),
                notes="Laparoscopic procedure, no complications.",
            ),
        ])

        Medication.objects.bulk_create([
            Medication(
                patient=user, name="Lisinopril", dosage="10mg", frequency="Once daily",
                start_date=today - timedelta(days=180), status="active",
                notes="For blood pressure management.",
            ),
            Medication(
                patient=user, name="Metformin", dosage="500mg", frequency="Twice daily",
                start_date=today - timedelta(days=200), status="active",
                notes="For blood sugar management.",
            ),
            Medication(
                patient=user, name="Amoxicillin", dosage="250mg", frequency="Three times daily",
                start_date=today - timedelta(days=400), status="completed",
                notes="Short course for a chest infection.",
            ),
        ])

        # A concrete "15th November" appointment, matching the study's Task 2 scenario.
        target_year = today.year if (today.month, today.day) <= (11, 15) else today.year + 1
        Appointment.objects.bulk_create([
            Appointment(
                patient=user, provider="Dr Smith", reason="Follow-up consultation",
                date=date(target_year, 11, 15), time=time(10, 30), location="Riverside Clinic, Room 4",
                status="upcoming",
            ),
            Appointment(
                patient=user, provider="Dr Chen", reason="Annual eye examination",
                date=today + timedelta(days=10), time=time(14, 0), location="City Health Centre",
                status="upcoming",
            ),
            Appointment(
                patient=user, provider="Dr Ahmed", reason="Blood test review",
                date=today - timedelta(days=45), time=time(9, 15), location="Riverside Clinic",
                status="completed",
            ),
        ])

        Allergy.objects.bulk_create([
            Allergy(
                patient=user, allergen="Peanuts", reaction_severity="mild",
                date_identified=date(today.year - 10, 5, 1),
                notes="Mild skin reaction reported in childhood.",
            ),
        ])

        # Test results are read-only for the patient, so - unlike the other
        # sections - they exist only as pre-seeded demo data in their own
        # table (no add/edit UI).
        TestResult.objects.bulk_create([
            TestResult(
                patient=user, test_name="Complete Blood Count (CBC)",
                result_summary="Within normal range", status="normal",
                date=date(2026, 6, 24), provider="Dr Ahmed",
            ),
            TestResult(
                patient=user, test_name="HbA1c (Hemoglobin A1c)",
                result_summary="7.2% \u2014 above target", status="abnormal",
                date=date(2026, 6, 24), provider="Dr Ahmed",
                notes="Consistent with existing Type 2 Diabetes diagnosis; discuss management plan at next review.",
            ),
            TestResult(
                patient=user, test_name="Lipid Panel",
                result_summary="LDL 3.4 mmol/L \u2014 borderline high", status="abnormal",
                date=date(2026, 1, 20), provider="Dr Smith",
            ),
            TestResult(
                patient=user, test_name="Thyroid Panel (TSH)",
                result_summary="1.8 mIU/L \u2014 normal", status="normal",
                date=date(2026, 1, 20), provider="Dr Smith",
            ),
            TestResult(
                patient=user, test_name="Chest X-Ray",
                result_summary="No acute findings", status="normal",
                date=date(2025, 7, 4), provider="City Health Centre",
            ),
        ])

        self.stdout.write(self.style.SUCCESS(
            "Seeded synthetic demo data for 'testuser' (medical history, medications, "
            "appointments, allergies, and test results). No real personal or health "
            "data was used."
        ))

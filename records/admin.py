from django.contrib import admin

from .models import Allergy, Appointment, MedicalHistoryRecord, Medication, TestResult

admin.site.register(MedicalHistoryRecord)
admin.site.register(Medication)
admin.site.register(Appointment)
admin.site.register(Allergy)
admin.site.register(TestResult)

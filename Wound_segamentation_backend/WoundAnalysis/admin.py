from django.contrib import admin
from .models import Patient, WoundRecord, HealingProgress


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('patient_id', 'name', 'age', 'gender', 'created_by', 'created_at')
    search_fields = ('patient_id', 'name')
    list_filter = ('gender', 'created_at')


@admin.register(WoundRecord)
class WoundRecordAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient', 'wound_area_cm', 'wound_max_length', 'wound_max_width', 'confidence_score', 'recorded_at')
    search_fields = ('patient__name', 'patient__patient_id')
    list_filter = ('recorded_at',)
    date_hierarchy = 'recorded_at'


@admin.register(HealingProgress)
class HealingProgressAdmin(admin.ModelAdmin):
    list_display = ('patient', 'from_date', 'to_date', 'area_change_percent', 'healing_status')
    search_fields = ('patient__name', 'patient__patient_id')
    list_filter = ('healing_status',)

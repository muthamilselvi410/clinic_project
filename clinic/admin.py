from django.contrib import admin
from django.utils.html import format_html
from .models import (Doctor, DoctorSchedule, Appointment, Specialization,
                     ClinicImage, Testimonial, ClinicInfo)


@admin.register(Specialization)
class SpecializationAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'description']
    search_fields = ['name']


class DoctorScheduleInline(admin.TabularInline):
    model = DoctorSchedule
    extra = 1
    fields = ['day_of_week', 'start_time', 'end_time', 'slot_duration', 'max_appointments', 'is_active']


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['name', 'specialization', 'experience_years', 'consultation_fee',
                    'rating', 'is_available', 'photo_preview']
    list_filter = ['specialization', 'is_available']
    search_fields = ['name', 'qualification']
    list_editable = ['is_available', 'consultation_fee']
    inlines = [DoctorScheduleInline]
    fieldsets = (
        ('Basic Info', {
            'fields': ('name', 'specialization', 'qualification', 'experience_years', 'bio')
        }),
        ('Photo & Contact', {
            'fields': ('photo', 'phone', 'email')
        }),
        ('Settings', {
            'fields': ('consultation_fee', 'rating', 'is_available')
        }),
    )

    def photo_preview(self, obj):
        if obj.photo:
            return format_html('<img src="{}" style="width:50px;height:50px;border-radius:50%;object-fit:cover;">', obj.photo.url)
        return "No Photo"
    photo_preview.short_description = 'Photo'


@admin.register(DoctorSchedule)
class DoctorScheduleAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'day_of_week', 'start_time', 'end_time', 'slot_duration', 'is_active']
    list_filter = ['doctor', 'day_of_week', 'is_active']
    list_editable = ['is_active']


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['patient_name', 'doctor', 'appointment_date', 'appointment_time',
                    'status', 'patient_phone', 'created_at']
    list_filter = ['status', 'doctor', 'appointment_date']
    search_fields = ['patient_name', 'patient_email', 'patient_phone']
    list_editable = ['status']
    readonly_fields = ['token', 'created_at', 'updated_at']
    fieldsets = (
        ('Patient Info', {
            'fields': ('patient_name', 'patient_email', 'patient_phone', 'patient_age', 'patient_gender')
        }),
        ('Appointment Details', {
            'fields': ('doctor', 'appointment_date', 'appointment_time', 'reason', 'status')
        }),
        ('Notes & System', {
            'fields': ('notes', 'reminder_sent', 'token', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    actions = ['confirm_appointments', 'cancel_appointments', 'send_reminders']

    def confirm_appointments(self, request, queryset):
        updated = queryset.update(status='confirmed')
        self.message_user(request, f'{updated} appointment(s) confirmed.')
    confirm_appointments.short_description = 'Confirm selected appointments'

    def cancel_appointments(self, request, queryset):
        updated = queryset.update(status='cancelled')
        self.message_user(request, f'{updated} appointment(s) cancelled.')
    cancel_appointments.short_description = 'Cancel selected appointments'

    def send_reminders(self, request, queryset):
        from .utils import send_appointment_reminder
        count = 0
        for appointment in queryset.filter(status='confirmed'):
            send_appointment_reminder(appointment)
            count += 1
        self.message_user(request, f'Reminders sent for {count} appointment(s).')
    send_reminders.short_description = 'Send email reminders'


@admin.register(ClinicImage)
class ClinicImageAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'order', 'is_active', 'image_preview']
    list_filter = ['category', 'is_active']
    list_editable = ['order', 'is_active', 'category']

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width:80px;height:50px;object-fit:cover;border-radius:4px;">', obj.image.url)
        return "No Image"
    image_preview.short_description = 'Preview'


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['patient_name', 'doctor', 'rating', 'is_active', 'created_at']
    list_filter = ['rating', 'is_active']
    list_editable = ['is_active']


@admin.register(ClinicInfo)
class ClinicInfoAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Basic Info', {
            'fields': ('clinic_name', 'tagline', 'logo', 'about_text')
        }),
        ('Contact', {
            'fields': ('address', 'phone', 'email', 'emergency_phone')
        }),
        ('Social Media', {
            'fields': ('facebook', 'instagram', 'twitter')
        }),
    )

    def has_add_permission(self, request):
        return not ClinicInfo.objects.exists()


# Customize admin site
admin.site.site_header = '🏥 HealthCare Clinic Admin'
admin.site.site_title = 'Clinic Admin'
admin.site.index_title = 'Clinic Management Dashboard'
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import datetime


class Specialization(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, default='fas fa-stethoscope', help_text='FontAwesome icon class')
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=200)
    specialization = models.ForeignKey(Specialization, on_delete=models.SET_NULL, null=True)
    qualification = models.CharField(max_length=300)
    experience_years = models.PositiveIntegerField(default=0)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to='doctors/', blank=True, null=True)
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2, default=500)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=4.5)
    is_available = models.BooleanField(default=True)
    phone = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)

    def __str__(self):
        return f"Dr. {self.name}"

    class Meta:
        ordering = ['name']


DAYS_OF_WEEK = [
    (0, 'Monday'),
    (1, 'Tuesday'),
    (2, 'Wednesday'),
    (3, 'Thursday'),
    (4, 'Friday'),
    (5, 'Saturday'),
    (6, 'Sunday'),
]


class DoctorSchedule(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='schedules')
    day_of_week = models.IntegerField(choices=DAYS_OF_WEEK)
    start_time = models.TimeField()
    end_time = models.TimeField()
    slot_duration = models.IntegerField(default=30, help_text='Slot duration in minutes')
    max_appointments = models.IntegerField(default=10)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Dr. {self.doctor.name} - {self.get_day_of_week_display()} {self.start_time}-{self.end_time}"

    def get_time_slots(self):
        """Generate all time slots for this schedule"""
        slots = []
        current = datetime.datetime.combine(datetime.date.today(), self.start_time)
        end = datetime.datetime.combine(datetime.date.today(), self.end_time)
        delta = datetime.timedelta(minutes=self.slot_duration)
        while current < end:
            slots.append(current.time())
            current += delta
        return slots

    class Meta:
        unique_together = ['doctor', 'day_of_week']
        ordering = ['day_of_week', 'start_time']


class ClinicImage(models.Model):
    """Gallery images uploadable from admin"""
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='clinic/')
    category = models.CharField(max_length=50, choices=[
        ('hero', 'Hero Banner'),
        ('facility', 'Facility'),
        ('team', 'Team'),
        ('gallery', 'Gallery'),
    ], default='gallery')
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['order', 'title']


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    patient_name = models.CharField(max_length=200)
    patient_email = models.EmailField()
    patient_phone = models.CharField(max_length=15)
    patient_age = models.PositiveIntegerField()
    patient_gender = models.CharField(max_length=10, choices=[
        ('male', 'Male'), ('female', 'Female'), ('other', 'Other')
    ])
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    reason = models.TextField(help_text='Reason for visit')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True, help_text='Doctor notes (optional)')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    reminder_sent = models.BooleanField(default=False)
    token = models.CharField(max_length=64, unique=True, blank=True)

    def __str__(self):
        return f"{self.patient_name} - Dr. {self.doctor.name} - {self.appointment_date}"

    def save(self, *args, **kwargs):
        if not self.token:
            import uuid
            self.token = uuid.uuid4().hex
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['-appointment_date', '-appointment_time']


class Testimonial(models.Model):
    patient_name = models.CharField(max_length=200)
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, blank=True)
    message = models.TextField()
    rating = models.IntegerField(default=5, choices=[(i, i) for i in range(1, 6)])
    photo = models.ImageField(upload_to='testimonials/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient_name} - {self.rating}★"

    class Meta:
        ordering = ['-created_at']


class ClinicInfo(models.Model):
    """Singleton model for clinic settings"""
    clinic_name = models.CharField(max_length=200, default='HealthCare Clinic')
    tagline = models.CharField(max_length=300, default='Your Health, Our Priority')
    address = models.TextField()
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    logo = models.ImageField(upload_to='clinic/', blank=True, null=True)
    about_text = models.TextField(blank=True)
    facebook = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    twitter = models.URLField(blank=True)
    emergency_phone = models.CharField(max_length=15, blank=True)
    hero_image = models.ImageField(upload_to='clinic/', blank=True, null=True)
    def __str__(self):
        return self.clinic_name

    class Meta:
        verbose_name = 'Clinic Info'
        verbose_name_plural = 'Clinic Info'
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.utils import timezone
from .models import (Doctor, DoctorSchedule, Appointment, Specialization,
                     ClinicImage, Testimonial, ClinicInfo)
from .forms import AppointmentForm, ContactForm
from .utils import send_appointment_confirmation, send_cancellation_email
import datetime
import json


def get_clinic_info():
    return ClinicInfo.objects.first()


def home(request):
    doctors = Doctor.objects.filter(is_available=True).select_related('specialization')[:6]
    specializations = Specialization.objects.all()
    testimonials = Testimonial.objects.filter(is_active=True)[:6]
    hero_images = ClinicImage.objects.filter(category='hero', is_active=True)
    facility_images = ClinicImage.objects.filter(category='facility', is_active=True)[:4]
    gallery_images = ClinicImage.objects.filter(category='gallery', is_active=True)[:8]
    clinic_info = get_clinic_info()

    # Stats
    stats = {
        'doctors': Doctor.objects.filter(is_available=True).count(),
        'appointments': Appointment.objects.filter(status='completed').count(),
        'specializations': Specialization.objects.count(),
        'years': 15,
    }

    return render(request, 'clinic/home.html', {
        'doctors': doctors,
        'specializations': specializations,
        'testimonials': testimonials,
        'hero_images': hero_images,
        'facility_images': facility_images,
        'gallery_images': gallery_images,
        'clinic_info': clinic_info,
        'stats': stats,
    })


def doctors_list(request):
    specialization_id = request.GET.get('specialization')
    doctors = Doctor.objects.filter(is_available=True).select_related('specialization')
    if specialization_id:
        doctors = doctors.filter(specialization_id=specialization_id)
    specializations = Specialization.objects.all()
    return render(request, 'clinic/doctors.html', {
        'doctors': doctors,
        'specializations': specializations,
        'selected_spec': specialization_id,
        'clinic_info': get_clinic_info(),
    })


def doctor_detail(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk, is_available=True)
    schedules = doctor.schedules.filter(is_active=True).order_by('day_of_week')
    return render(request, 'clinic/doctor_detail.html', {
        'doctor': doctor,
        'schedules': schedules,
        'clinic_info': get_clinic_info(),
    })


def book_appointment(request, doctor_id=None):
    initial = {}
    if doctor_id:
        initial['doctor'] = doctor_id

    if request.method == 'POST':
        doctor_id_post = request.POST.get('doctor')
        date_post = request.POST.get('appointment_date')
        form = AppointmentForm(request.POST, doctor_id=doctor_id_post, selected_date=date_post)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.status = 'pending'
            appointment.save()
            # Send confirmation email
            send_appointment_confirmation(appointment)
            messages.success(request, f'Appointment booked successfully! Booking ID: {appointment.token[:8].upper()}')
            return redirect('appointment_success', token=appointment.token)
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = AppointmentForm(initial=initial)

    doctors = Doctor.objects.filter(is_available=True).select_related('specialization')
    return render(request, 'clinic/book_appointment.html', {
        'form': form,
        'doctors': doctors,
        'clinic_info': get_clinic_info(),
    })


def appointment_success(request, token):
    appointment = get_object_or_404(Appointment, token=token)
    return render(request, 'clinic/appointment_success.html', {
        'appointment': appointment,
        'clinic_info': get_clinic_info(),
    })


def check_appointment(request):
    appointment = None
    if request.method == 'POST':
        token = request.POST.get('token', '').strip().upper()
        email = request.POST.get('email', '').strip()
        # Try token first 8 chars or full token
        try:
            if len(token) == 8:
                appointment = Appointment.objects.filter(
                    token__startswith=token.lower(), patient_email=email
                ).first()
            else:
                appointment = Appointment.objects.filter(
                    token=token.lower(), patient_email=email
                ).first()
            if not appointment:
                messages.error(request, 'No appointment found with these details.')
        except Exception:
            messages.error(request, 'Invalid details.')

    return render(request, 'clinic/check_appointment.html', {
        'appointment': appointment,
        'clinic_info': get_clinic_info(),
    })


def cancel_appointment(request, token):
    appointment = get_object_or_404(Appointment, token=token)
    if request.method == 'POST':
        if appointment.status in ['pending', 'confirmed']:
            appointment.status = 'cancelled'
            appointment.save()
            send_cancellation_email(appointment)
            messages.success(request, 'Your appointment has been cancelled.')
            return redirect('home')
        else:
            messages.error(request, 'This appointment cannot be cancelled.')
    return render(request, 'clinic/cancel_appointment.html', {
        'appointment': appointment,
        'clinic_info': get_clinic_info(),
    })


# AJAX endpoint for time slots
def get_time_slots(request):
    doctor_id = request.GET.get('doctor_id')
    date_str = request.GET.get('date')
    if not doctor_id or not date_str:
        return JsonResponse({'slots': [], 'error': 'Missing parameters'})
    try:
        date = datetime.date.fromisoformat(date_str)
        day_of_week = date.weekday()
        schedule = DoctorSchedule.objects.filter(
            doctor_id=doctor_id, day_of_week=day_of_week, is_active=True
        ).first()
        if not schedule:
            return JsonResponse({'slots': [], 'message': 'Doctor not available on this day'})
        booked = set(Appointment.objects.filter(
            doctor_id=doctor_id, appointment_date=date,
            status__in=['pending', 'confirmed']
        ).values_list('appointment_time', flat=True))
        slots = []
        for t in schedule.get_time_slots():
            t_str = str(t)
            if t not in booked:
                slots.append({'value': t_str, 'label': datetime.datetime.strptime(t_str[:5], '%H:%M').strftime('%I:%M %p')})
        return JsonResponse({'slots': slots, 'total': len(slots)})
    except Exception as e:
        return JsonResponse({'slots': [], 'error': str(e)})


def services(request):
    specializations = Specialization.objects.all()
    return render(request, 'clinic/services.html', {
        'specializations': specializations,
        'clinic_info': get_clinic_info(),
    })


def gallery(request):
    images = ClinicImage.objects.filter(is_active=True)
    return render(request, 'clinic/gallery.html', {
        'images': images,
        'clinic_info': get_clinic_info(),
    })


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            messages.success(request, 'Message sent! We will get back to you soon.')
            return redirect('contact')
    else:
        form = ContactForm()
    return render(request, 'clinic/contact.html', {
        'form': form,
        'clinic_info': get_clinic_info(),
    })
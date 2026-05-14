from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


def send_appointment_confirmation(appointment):
    """Send confirmation email to patient"""
    subject = f'Appointment Confirmed - {appointment.appointment_date}'
    context = {
        'appointment': appointment,
        'clinic_name': 'HealthCare Clinic',
    }
    html_message = render_to_string('clinic/emails/confirmation.html', context)
    text_message = f"""
Dear {appointment.patient_name},

Your appointment has been booked successfully!

Details:
- Doctor: Dr. {appointment.doctor.name}
- Date: {appointment.appointment_date}
- Time: {appointment.appointment_time.strftime('%I:%M %p')}
- Booking ID: {appointment.token[:8].upper()}

Please arrive 10 minutes early.

HealthCare Clinic
    """
    try:
        msg = EmailMultiAlternatives(subject, text_message, settings.DEFAULT_FROM_EMAIL, [appointment.patient_email])
        msg.attach_alternative(html_message, "text/html")
        msg.send()
        logger.info(f"Confirmation email sent to {appointment.patient_email}")
        return True
    except Exception as e:
        logger.error(f"Failed to send confirmation email: {e}")
        return False


def send_appointment_reminder(appointment):
    """Send reminder email 24h before appointment"""
    subject = f'Reminder: Appointment Tomorrow - Dr. {appointment.doctor.name}'
    context = {
        'appointment': appointment,
        'clinic_name': 'HealthCare Clinic',
    }
    html_message = render_to_string('clinic/emails/reminder.html', context)
    text_message = f"""
Dear {appointment.patient_name},

This is a reminder for your appointment TOMORROW.

- Doctor: Dr. {appointment.doctor.name}
- Date: {appointment.appointment_date}
- Time: {appointment.appointment_time.strftime('%I:%M %p')}

Please arrive 10 minutes early. To cancel, contact us immediately.

HealthCare Clinic
    """
    try:
        msg = EmailMultiAlternatives(subject, text_message, settings.DEFAULT_FROM_EMAIL, [appointment.patient_email])
        msg.attach_alternative(html_message, "text/html")
        msg.send()
        appointment.reminder_sent = True
        appointment.save(update_fields=['reminder_sent'])
        logger.info(f"Reminder sent to {appointment.patient_email}")
        return True
    except Exception as e:
        logger.error(f"Failed to send reminder: {e}")
        return False


def send_cancellation_email(appointment):
    """Send cancellation confirmation"""
    subject = f'Appointment Cancelled - {appointment.appointment_date}'
    message = f"""
Dear {appointment.patient_name},

Your appointment with Dr. {appointment.doctor.name} on {appointment.appointment_date} 
at {appointment.appointment_time.strftime('%I:%M %p')} has been cancelled.

If you did not request this cancellation, please contact us immediately.

HealthCare Clinic
    """
    try:
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [appointment.patient_email])
        return True
    except Exception as e:
        logger.error(f"Failed to send cancellation email: {e}")
        return False
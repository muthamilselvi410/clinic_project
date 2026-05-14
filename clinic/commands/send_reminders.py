"""
Management command to send appointment reminders.
Run with: python manage.py send_reminders
Schedule with cron: 0 9 * * * /path/to/python manage.py send_reminders
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from clinic.models import Appointment
from clinic.utils import send_appointment_reminder
import datetime


class Command(BaseCommand):
    help = 'Send email reminders for appointments scheduled for tomorrow'

    def handle(self, *args, **options):
        tomorrow = timezone.now().date() + datetime.timedelta(days=1)
        appointments = Appointment.objects.filter(
            appointment_date=tomorrow,
            status='confirmed',
            reminder_sent=False
        )
        
        count = 0
        for appt in appointments:
            success = send_appointment_reminder(appt)
            if success:
                count += 1
                self.stdout.write(f'  ✓ Reminder sent to {appt.patient_name} ({appt.patient_email})')
            else:
                self.stdout.write(f'  ✗ Failed: {appt.patient_name}')
        
        self.stdout.write(
            self.style.SUCCESS(f'\nDone! {count} reminder(s) sent for {tomorrow}')
        )
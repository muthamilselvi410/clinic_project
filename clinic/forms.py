from django import forms
from .models import Appointment, Doctor
import datetime


class AppointmentForm(forms.ModelForm):
    appointment_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
            'min': datetime.date.today().isoformat()
        })
    )
    appointment_time = forms.ChoiceField(
        choices=[],
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Appointment
        fields = ['patient_name', 'patient_email', 'patient_phone', 'patient_age',
                  'patient_gender', 'doctor', 'appointment_date', 'appointment_time', 'reason']
        widgets = {
            'patient_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'patient_email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'}),
            'patient_phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number'}),
            'patient_age': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 120}),
            'patient_gender': forms.Select(attrs={'class': 'form-control'}),
            'doctor': forms.Select(attrs={'class': 'form-control', 'id': 'id_doctor'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Brief reason for visit...'}),
        }

    def __init__(self, *args, **kwargs):
        doctor_id = kwargs.pop('doctor_id', None)
        selected_date = kwargs.pop('selected_date', None)
        super().__init__(*args, **kwargs)
        self.fields['doctor'].queryset = Doctor.objects.filter(is_available=True)
        self.fields['appointment_time'].choices = [('', '-- Select Date & Doctor First --')]
        if doctor_id and selected_date:
            self._populate_time_slots(doctor_id, selected_date)

    def _populate_time_slots(self, doctor_id, date_str):
        try:
            from .models import DoctorSchedule
            date = datetime.date.fromisoformat(date_str)
            day_of_week = date.weekday()
            schedule = DoctorSchedule.objects.filter(
                doctor_id=doctor_id, day_of_week=day_of_week, is_active=True
            ).first()
            if schedule:
                booked = Appointment.objects.filter(
                    doctor_id=doctor_id,
                    appointment_date=date,
                    status__in=['pending', 'confirmed']
                ).values_list('appointment_time', flat=True)
                slots = [(str(t), t.strftime('%I:%M %p')) for t in schedule.get_time_slots()
                         if t not in booked]
                self.fields['appointment_time'].choices = slots if slots else [('', 'No slots available')]
            else:
                self.fields['appointment_time'].choices = [('', 'Doctor not available on this day')]
        except Exception:
            self.fields['appointment_time'].choices = [('', 'Please select date and doctor')]

    def clean(self):
        cleaned_data = super().clean()
        doctor = cleaned_data.get('doctor')
        date = cleaned_data.get('appointment_date')
        time_str = cleaned_data.get('appointment_time')
        if doctor and date and time_str:
            # Check if slot is still available
            exists = Appointment.objects.filter(
                doctor=doctor, appointment_date=date,
                appointment_time=time_str, status__in=['pending', 'confirmed']
            ).exists()
            if exists:
                raise forms.ValidationError('This slot is already booked. Please choose another time.')
        return cleaned_data


class ContactForm(forms.Form):
    name = forms.CharField(max_length=200, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your Name'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Your Email'}))
    phone = forms.CharField(max_length=15, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number'}))
    message = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Your Message...'}))
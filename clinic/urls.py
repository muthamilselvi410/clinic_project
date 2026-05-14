from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('doctors/', views.doctors_list, name='doctors'),
    path('doctors/<int:pk>/', views.doctor_detail, name='doctor_detail'),
    path('book/', views.book_appointment, name='book_appointment'),
    path('book/<int:doctor_id>/', views.book_appointment, name='book_appointment_doctor'),
    path('appointment/success/<str:token>/', views.appointment_success, name='appointment_success'),
    path('appointment/check/', views.check_appointment, name='check_appointment'),
    path('appointment/cancel/<str:token>/', views.cancel_appointment, name='cancel_appointment'),
    path('services/', views.services, name='services'),
    path('gallery/', views.gallery, name='gallery'),
    path('contact/', views.contact, name='contact'),
    # AJAX
    path('ajax/slots/', views.get_time_slots, name='get_time_slots'),
]
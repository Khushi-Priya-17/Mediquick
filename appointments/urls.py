from django.urls import path
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

app_name = 'appointments'

@login_required
def appointments_placeholder(request):
    return render(request, 'appointments/placeholder.html')

urlpatterns = [
    path('', appointments_placeholder, name='list'),
]

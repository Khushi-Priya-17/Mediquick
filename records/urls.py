from django.urls import path
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

app_name = 'records'

@login_required
def records_placeholder(request):
    return render(request, 'records/placeholder.html')

urlpatterns = [
    path('', records_placeholder, name='list'),
]

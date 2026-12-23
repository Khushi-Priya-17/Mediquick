from django.urls import path
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

app_name = 'medicines'

@login_required
def medicines_placeholder(request):
    return render(request, 'medicines/placeholder.html')

urlpatterns = [
    path('', medicines_placeholder, name='list'),
]

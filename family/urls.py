from django.urls import path
from . import views

app_name = 'family'

urlpatterns = [
    path('', views.family_list, name='list'),
    path('add/', views.family_create, name='create'),
    path('<int:pk>/', views.family_detail, name='detail'),
    path('<int:pk>/edit/', views.family_edit, name='edit'),
    path('<int:pk>/delete/', views.family_delete, name='delete'),
    path('<int:pk>/allergies/', views.family_update_allergies, name='update_allergies'),
    
    # Emergency Contacts
    path('contacts/add/', views.emergency_contact_create, name='contact_create'),
    path('contacts/<int:pk>/edit/', views.emergency_contact_edit, name='contact_edit'),
    path('contacts/<int:pk>/delete/', views.emergency_contact_delete, name='contact_delete'),
]

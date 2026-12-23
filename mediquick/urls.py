"""
URL configuration for mediquick project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts import views as accounts_views
from dashboard import views as dashboard_views

urlpatterns = [
    # Root landing / redirect
    path('', dashboard_views.landing_page, name='landing'),

    # Direct auth shortcuts matching settings.LOGIN_URL
    path('login/', accounts_views.login_view, name='login'),
    path('logout/', accounts_views.logout_view, name='logout'),
    path('register/', accounts_views.register_view, name='register'),

    # Core MediQuick Apps
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('dashboard/', include('dashboard.urls', namespace='dashboard')),
    path('family/', include('family.urls', namespace='family')),
    path('records/', include('records.urls', namespace='records')),
    path('medicines/', include('medicines.urls', namespace='medicines')),
    path('appointments/', include('appointments.urls', namespace='appointments')),

    # Admin
    path('admin/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import F
from datetime import date, timedelta
from family.models import FamilyMember, EmergencyContact
from medicines.models import Medicine
from appointments.models import Appointment
from records.models import HealthRecord

@login_required
def dashboard_home(request):
    """
    Main MediQuick Dashboard.
    Fetches real-time, user-specific healthcare statistics from the database.
    Strictly isolated to request.user.
    """
    user = request.user
    today = date.today()

    # 1. Dynamic Counts (All from DB for current user)
    family_members_qs = FamilyMember.objects.filter(user=user)
    total_family_members = family_members_qs.count()

    active_medicines_qs = Medicine.objects.filter(user=user, is_active=True)
    active_medicines_count = active_medicines_qs.count()

    low_stock_medicines_qs = active_medicines_qs.filter(current_stock__lte=F('low_stock_threshold'))
    low_stock_count = low_stock_medicines_qs.count()

    upcoming_appointments_qs = Appointment.objects.filter(
        user=user,
        status='Scheduled',
        appointment_date__gte=today
    )
    upcoming_appointments_count = upcoming_appointments_qs.count()

    total_records_count = HealthRecord.objects.filter(user=user).count()

    # 2. Family Members Summary List
    family_members = family_members_qs.prefetch_related(
        'medicines', 'appointments', 'health_records'
    )[:8]

    # 3. Urgent Health & Stock Alerts
    low_stock_medicines = low_stock_medicines_qs.select_related('family_member')[:5]

    # 4. Next Upcoming Appointments
    upcoming_appointments = upcoming_appointments_qs.select_related(
        'family_member'
    ).order_by('appointment_date', 'appointment_time')[:5]

    # 5. Quick Emergency Contacts
    emergency_contacts = EmergencyContact.objects.filter(user=user).order_by('-is_primary', 'contact_name')[:4]

    # 6. Recent Health Records
    recent_records = HealthRecord.objects.filter(user=user).select_related('family_member').order_by('-document_date', '-created_at')[:4]

    context = {
        'total_family_members': total_family_members,
        'active_medicines_count': active_medicines_count,
        'low_stock_count': low_stock_count,
        'upcoming_appointments_count': upcoming_appointments_count,
        'total_records_count': total_records_count,
        'family_members': family_members,
        'low_stock_medicines': low_stock_medicines,
        'upcoming_appointments': upcoming_appointments,
        'emergency_contacts': emergency_contacts,
        'recent_records': recent_records,
        'today': today,
    }
    return render(request, 'dashboard/home.html', context)


def landing_page(request):
    """
    Public landing page for visitors. Redirects logged in users to dashboard.
    """
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    return render(request, 'landing.html')

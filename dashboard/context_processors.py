from datetime import date
from django.db.models import F

def mediquick_global_context(request):
    context = {
        'APP_NAME': 'MediQuick',
        'APP_TAGLINE': 'One Family. One Health Space.',
        'CURRENT_YEAR': date.today().year,
        'low_stock_count': 0,
        'upcoming_appointments_count': 0,
    }
    if request.user.is_authenticated:
        try:
            from medicines.models import Medicine
            from appointments.models import Appointment
            
            # Low stock medicines count for this user
            context['low_stock_count'] = Medicine.objects.filter(
                user=request.user,
                is_active=True,
                current_stock__lte=F('low_stock_threshold')
            ).count()
            
            # Upcoming appointments count
            context['upcoming_appointments_count'] = Appointment.objects.filter(
                user=request.user,
                status='Scheduled',
                appointment_date__gte=date.today()
            ).count()
        except Exception:
            pass
            
    return context

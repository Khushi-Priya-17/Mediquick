from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import FamilyMember, EmergencyContact
from .forms import FamilyMemberForm, EmergencyContactForm
import re
from datetime import date

COMMON_ALLERGY_FAMILIES = {
    'penicillin': {
        'label': 'Penicillin Family (Beta-Lactams)',
        'type': 'Drug Allergen',
        'badge_class': 'danger',
        'icon': 'bi-capsule-pill',
        'related': ['penicillin', 'amoxicillin', 'ampicillin', 'augmentin', 'piperacillin', 'methicillin', 'amoxil', 'clavamox', 'ticarcillin', 'oxacillin']
    },
    'sulfa': {
        'label': 'Sulfa / Sulfonamides',
        'type': 'Drug Allergen',
        'badge_class': 'danger',
        'icon': 'bi-capsule',
        'related': ['sulfa', 'sulfonamide', 'sulfamethoxazole', 'bactrim', 'septra', 'sulfasalazine', 'trimethoprim-sulfamethoxazole']
    },
    'nsaid': {
        'label': 'NSAIDs (Nonsteroidal Anti-inflammatory)',
        'type': 'Drug Allergen',
        'badge_class': 'danger',
        'icon': 'bi-prescription2',
        'related': ['nsaid', 'aspirin', 'ibuprofen', 'naproxen', 'diclofenac', 'ketorolac', 'advil', 'motrin', 'aleve', 'celecoxib', 'indomethacin']
    },
    'cephalosporin': {
        'label': 'Cephalosporins',
        'type': 'Drug Allergen',
        'badge_class': 'warning',
        'icon': 'bi-capsule',
        'related': ['cephalosporin', 'cefalexin', 'keflex', 'cefuroxime', 'ceftriaxone', 'cefdinir', 'cefaclor']
    },
    'macrolide': {
        'label': 'Macrolides',
        'type': 'Drug Allergen',
        'badge_class': 'warning',
        'icon': 'bi-capsule',
        'related': ['azithromycin', 'erythromycin', 'clarithromycin', 'zithromax', 'biaxin']
    },
    'opioid': {
        'label': 'Opioids / Narcotics',
        'type': 'Drug Allergen',
        'badge_class': 'danger',
        'icon': 'bi-shield-exclamation',
        'related': ['codeine', 'morphine', 'tramadol', 'oxycodone', 'hydrocodone', 'fentanyl', 'pethidine']
    },
    'peanut': {
        'label': 'Peanuts & Legumes',
        'type': 'Food Allergen',
        'badge_class': 'warning',
        'icon': 'bi-egg-fried',
        'related': ['peanut', 'peanuts', 'arachis', 'arachis oil', 'groundnut']
    },
    'dairy': {
        'label': 'Dairy & Lactose',
        'type': 'Food Allergen',
        'badge_class': 'info',
        'icon': 'bi-cup-hot',
        'related': ['milk', 'dairy', 'lactose', 'casein', 'whey', 'cheese']
    },
    'egg': {
        'label': 'Eggs',
        'type': 'Food Allergen',
        'badge_class': 'warning',
        'icon': 'bi-egg',
        'related': ['egg', 'eggs', 'albumin', 'ovalbumin']
    },
    'soy': {
        'label': 'Soy',
        'type': 'Food Allergen',
        'badge_class': 'info',
        'icon': 'bi-flower2',
        'related': ['soy', 'soya', 'soybean', 'lecithin', 'edamame']
    },
    'latex': {
        'label': 'Latex & Rubber',
        'type': 'Environmental / Contact',
        'badge_class': 'secondary',
        'icon': 'bi-hand-index-thumb',
        'related': ['latex', 'natural rubber', 'gloves']
    },
    'dust': {
        'label': 'Dust & Mites',
        'type': 'Environmental Allergen',
        'badge_class': 'secondary',
        'icon': 'bi-wind',
        'related': ['dust', 'dust mite', 'dust mites', 'mite', 'mites', 'pollen']
    }
}


def categorize_allergen(allergen_str):
    """
    Categorize an allergen string into Food, Drug, or Environmental with icon and badge class.
    """
    cleaned = allergen_str.strip().lower()
    for fam_key, fam_data in COMMON_ALLERGY_FAMILIES.items():
        if any(term in cleaned or cleaned in term for term in fam_data['related']):
            return {
                'name': allergen_str.strip(),
                'type': fam_data['type'],
                'badge_class': fam_data['badge_class'],
                'icon': fam_data['icon'],
                'family_label': fam_data['label']
            }
    # Heuristic fallback
    if any(k in cleaned for k in ['nut', 'fish', 'gluten', 'wheat', 'berry', 'shellfish', 'shrimp', 'crab']):
        return {'name': allergen_str.strip(), 'type': 'Food Allergen', 'badge_class': 'warning', 'icon': 'bi-cup-straw', 'family_label': 'Food Allergy'}
    elif any(k in cleaned for k in ['cillin', 'mycin', 'statin', 'pril', 'lol', 'mab', 'prazole', 'drug', 'medicine']):
        return {'name': allergen_str.strip(), 'type': 'Drug Allergen', 'badge_class': 'danger', 'icon': 'bi-capsule-pill', 'family_label': 'Medication Allergy'}
    return {'name': allergen_str.strip(), 'type': 'Health Warning / Allergen', 'badge_class': 'secondary', 'icon': 'bi-exclamation-triangle', 'family_label': 'Allergen'}


def check_allergy_conflict(substance_name, allergy_list):
    """
    Check if a medicine name or ingredient conflicts with the member's allergy list.
    Returns dict with conflict status and explanation.
    """
    if not substance_name or not allergy_list:
        return {'conflict': False}

    sub_clean = substance_name.strip().lower()

    for allergen in allergy_list:
        all_clean = allergen.strip().lower()
        if not all_clean:
            continue

        # Direct exact or substring match
        if all_clean in sub_clean or sub_clean in all_clean:
            return {
                'conflict': True,
                'severity': 'high',
                'matched_allergen': allergen,
                'reason': f"Direct match with recorded allergy '{allergen}'."
            }

        # Check cross-reactivity families
        for fam_key, fam_data in COMMON_ALLERGY_FAMILIES.items():
            allergy_in_family = any(term in all_clean or all_clean in term for term in fam_data['related'])
            substance_in_family = any(term in sub_clean or sub_clean in term for term in fam_data['related'])
            if allergy_in_family and substance_in_family:
                return {
                    'conflict': True,
                    'severity': 'high',
                    'matched_allergen': allergen,
                    'reason': f"Cross-reactivity risk: '{substance_name}' belongs to the {fam_data['label']}, conflicting with '{allergen}'."
                }

    return {'conflict': False}


@login_required
def family_list(request):
    """
    List all family members belonging to the authenticated user.
    Includes search and relationship filtering.
    """
    query = request.GET.get('q', '').strip()
    relationship_filter = request.GET.get('relationship', '').strip()

    members = FamilyMember.objects.filter(user=request.user).prefetch_related(
        'medicines', 'appointments', 'health_records', 'emergency_contacts'
    )

    if query:
        members = members.filter(
            Q(full_name__icontains=query) |
            Q(allergies__icontains=query) |
            Q(medical_notes__icontains=query)
        )

    if relationship_filter:
        members = members.filter(relationship=relationship_filter)

    emergency_contacts = EmergencyContact.objects.filter(user=request.user)

    context = {
        'members': members,
        'emergency_contacts': emergency_contacts,
        'search_query': query,
        'selected_relationship': relationship_filter,
        'relationship_choices': FamilyMember.RELATIONSHIP_CHOICES,
        'total_members_count': members.count(),
    }
    return render(request, 'family/family_list.html', context)


@login_required
def family_create(request):
    """
    Add a new family member under the current user's account.
    """
    if request.method == 'POST':
        form = FamilyMemberForm(request.POST, request.FILES)
        if form.is_valid():
            member = form.save(commit=False)
            member.user = request.user
            member.save()
            messages.success(request, f"Family profile for {member.full_name} created successfully!")
            return redirect('family:detail', pk=member.pk)
        else:
            messages.error(request, "Unable to save family member. Please review the highlighted errors below.")
    else:
        form = FamilyMemberForm()

    return render(request, 'family/family_form.html', {
        'form': form,
        'title': 'Add New Family Member',
        'is_edit': False,
    })


@login_required
def family_detail(request, pk):
    """
    Display comprehensive 360-degree health overview for a specific family member.
    Enforces user data isolation. Shows both member-specific and household emergency contacts.
    """
    member = get_object_or_404(FamilyMember, pk=pk, user=request.user)

    # Fetch both member-specific contacts AND general household contacts for this user
    contacts = EmergencyContact.objects.filter(
        Q(family_member=member) | Q(family_member__isnull=True),
        user=request.user
    ).order_by('-is_primary', 'family_member_id', 'contact_name')

    medicines = member.medicines.all()
    active_medicines = medicines.filter(is_active=True)

    # Cross-check prescribed medicines against member's allergies
    allergy_list = member.allergy_list
    for med in medicines:
        med.allergy_check = check_allergy_conflict(med.name, allergy_list)

    # Categorize member allergies for visual interactive pills
    categorized_allergies = [categorize_allergen(a) for a in allergy_list]

    today = date.today()
    upcoming_appointments = member.appointments.filter(
        status='Scheduled',
        appointment_date__gte=today
    ).order_by('appointment_date', 'appointment_time')
    past_appointments = member.appointments.exclude(
        status='Scheduled',
        appointment_date__gte=today
    ).order_by('-appointment_date')[:5]

    records = member.health_records.all().order_by('-document_date', '-created_at')[:10]

    context = {
        'member': member,
        'contacts': contacts,
        'medicines': medicines,
        'active_medicines': active_medicines,
        'categorized_allergies': categorized_allergies,
        'allergy_list': allergy_list,
        'upcoming_appointments': upcoming_appointments,
        'past_appointments': past_appointments,
        'records': records,
        'today': today,
    }
    return render(request, 'family/family_detail.html', context)


@login_required
def family_edit(request, pk):
    """
    Edit an existing family member profile belonging to the current user.
    """
    member = get_object_or_404(FamilyMember, pk=pk, user=request.user)

    if request.method == 'POST':
        form = FamilyMemberForm(request.POST, request.FILES, instance=member)
        if form.is_valid():
            form.save()
            messages.success(request, f"Profile for {member.full_name} updated successfully.")
            return redirect('family:detail', pk=member.pk)
        else:
            messages.error(request, "Please fix the errors below to update the profile.")
    else:
        form = FamilyMemberForm(instance=member)

    return render(request, 'family/family_form.html', {
        'form': form,
        'member': member,
        'title': f"Edit Profile: {member.full_name}",
        'is_edit': True,
    })


@login_required
def family_delete(request, pk):
    """
    Safely delete a family member profile belonging to the current user.
    """
    member = get_object_or_404(FamilyMember, pk=pk, user=request.user)

    if request.method == 'POST':
        member_name = member.full_name
        member.delete()
        messages.success(request, f"Family profile for {member_name} has been removed.")
        return redirect('family:list')

    return render(request, 'family/family_confirm_delete.html', {
        'member': member,
    })


@login_required
def emergency_contact_create(request):
    """
    Add a new emergency contact for the user or linked to a family member.
    """
    return_member_id = request.GET.get('member') or request.POST.get('return_member')
    initial_member = None
    if return_member_id:
        initial_member = FamilyMember.objects.filter(pk=return_member_id, user=request.user).first()

    if request.method == 'POST':
        form = EmergencyContactForm(request.POST, user=request.user)
        if form.is_valid():
            contact = form.save(commit=False)
            contact.user = request.user
            # Ensure family_member belongs to this user if provided
            if contact.family_member and contact.family_member.user != request.user:
                messages.error(request, "Invalid family member selected.")
                return redirect('family:list')
            contact.save()
            messages.success(request, f"Emergency contact '{contact.contact_name}' saved.")
            if contact.family_member:
                return redirect('family:detail', pk=contact.family_member.pk)
            elif initial_member:
                return redirect('family:detail', pk=initial_member.pk)
            return redirect('family:list')
        else:
            messages.error(request, "Please check the contact form errors below.")
    else:
        initial_data = {}
        if initial_member:
            initial_data['family_member'] = initial_member
        form = EmergencyContactForm(user=request.user, initial=initial_data)

    return render(request, 'family/emergency_contact_form.html', {
        'form': form,
        'title': 'Add Emergency Contact',
        'is_edit': False,
        'return_member': initial_member,
    })


@login_required
def emergency_contact_edit(request, pk):
    """
    Edit an existing emergency contact belonging to current user.
    """
    contact = get_object_or_404(EmergencyContact, pk=pk, user=request.user)
    return_member_id = request.GET.get('member') or request.POST.get('return_member')
    return_member = None
    if return_member_id:
        return_member = FamilyMember.objects.filter(pk=return_member_id, user=request.user).first()
    elif contact.family_member:
        return_member = contact.family_member

    if request.method == 'POST':
        form = EmergencyContactForm(request.POST, instance=contact, user=request.user)
        if form.is_valid():
            contact = form.save()
            messages.success(request, f"Emergency contact '{contact.contact_name}' updated.")
            if contact.family_member:
                return redirect('family:detail', pk=contact.family_member.pk)
            elif return_member:
                return redirect('family:detail', pk=return_member.pk)
            return redirect('family:list')
        else:
            messages.error(request, "Please correct the errors in the emergency contact form.")
    else:
        form = EmergencyContactForm(instance=contact, user=request.user)

    return render(request, 'family/emergency_contact_form.html', {
        'form': form,
        'contact': contact,
        'title': f"Edit Contact: {contact.contact_name}",
        'is_edit': True,
        'return_member': return_member,
    })


@login_required
def emergency_contact_delete(request, pk):
    """
    Delete an emergency contact.
    """
    contact = get_object_or_404(EmergencyContact, pk=pk, user=request.user)
    return_member_id = request.GET.get('member') or request.POST.get('return_member')
    target_member = contact.family_member
    if not target_member and return_member_id:
        target_member = FamilyMember.objects.filter(pk=return_member_id, user=request.user).first()

    if request.method == 'POST':
        contact_name = contact.contact_name
        contact.delete()
        messages.success(request, f"Emergency contact '{contact_name}' removed.")
        if target_member:
            return redirect('family:detail', pk=target_member.pk)
        return redirect('family:list')

    return render(request, 'family/emergency_contact_confirm_delete.html', {
        'contact': contact,
        'return_member': target_member,
    })


@login_required
def family_update_allergies(request, pk):
    """
    Quick update or add/remove allergen directives directly for a family member.
    """
    member = get_object_or_404(FamilyMember, pk=pk, user=request.user)
    if request.method == 'POST':
        action = request.POST.get('action', 'save_all')
        if action == 'add':
            new_allergen = request.POST.get('new_allergen', '').strip()
            if new_allergen:
                current_list = member.allergy_list
                if not any(a.lower() == new_allergen.lower() for a in current_list):
                    current_list.append(new_allergen)
                    member.allergies = ", ".join(current_list)
                    member.save()
                    messages.success(request, f"Added allergy alert for '{new_allergen}'.")
                else:
                    messages.info(request, f"'{new_allergen}' is already recorded in the allergy list.")
        elif action == 'remove':
            allergen_to_remove = request.POST.get('allergen', '').strip()
            if allergen_to_remove:
                current_list = [a for a in member.allergy_list if a.lower() != allergen_to_remove.lower()]
                member.allergies = ", ".join(current_list)
                member.save()
                messages.success(request, f"Removed allergy alert for '{allergen_to_remove}'.")
        elif action == 'save_all':
            allergies_text = request.POST.get('allergies', '').strip()
            member.allergies = allergies_text
            member.save()
            messages.success(request, f"Allergies & warnings updated for {member.full_name}.")
    return redirect('family:detail', pk=member.pk)

from django.shortcuts import render, redirect, get_object_or_404
from .forms import EnrollmentForm
from .models import Enrollment
from core.permissions import admin_required, get_member
from django.contrib.auth.decorators import login_required

# Create your views here.

@admin_required
def add_enrollment(request):
    template_name = 'enrollment/add_enrollment.html'
    context = {}
    if request.method == 'POST':
        form = EnrollmentForm(request.POST)
        if form.is_valid():
            f = form.save(commit=False)
            f.save()
            form.save_m2m()
            return redirect('enrollment:list_enrollments')
    else:
        form = EnrollmentForm()
    context['form'] = form
    return render(request, template_name, context)

@login_required
def list_enrollments(request):
    template_name = 'enrollment/list_enrollments.html'
    if request.user.is_superuser:
        enrollments = Enrollment.objects.all()
    else:
        # usuário comum: só a matrícula dele
        member = get_member(request.user)
        if member:
            enrollments = Enrollment.objects.filter(member=member)
        else:
            enrollments = Enrollment.objects.none()
    context = {
        'enrollments': enrollments,
    }
    return render(request, template_name, context)

@admin_required
def edit_enrollment(request, id_enrollment):
    template_name = 'enrollment/add_enrollment.html'
    context = {}
    enrollment = get_object_or_404(Enrollment, id=id_enrollment)
    if request.method == 'POST':
        form = EnrollmentForm(request.POST, instance=enrollment)
        if form.is_valid():
            form.save()
            return redirect('enrollment:list_enrollments')
    else:
        form = EnrollmentForm(instance=enrollment)
    context['form'] = form
    return render(request, template_name, context)

@admin_required
def delete_enrollment(request, id_enrollment):
    enrollment = Enrollment.objects.get(id=id_enrollment)
    enrollment.delete()
    return redirect('enrollment:list_enrollments')

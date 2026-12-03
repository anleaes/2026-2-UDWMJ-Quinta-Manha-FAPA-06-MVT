from django.shortcuts import render, get_object_or_404, redirect
from .forms import AssessmentForm
from .models import Assessment
from django.contrib.auth.decorators import login_required
from core.permissions import admin_required

@login_required
def list_assessments(request):
    template_name = 'assessment/assessment_list.html'
    assessments = Assessment.objects.all()
    context = {
        'assessments': assessments,
    }
    return render(request, template_name, context)

@admin_required
def add_assessment(request):
    template_name = 'assessment/assessment_form.html'
    context = {}
    if request.method == 'POST':
        form = AssessmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('assessment:list_assessments')
    form = AssessmentForm()
    context['form'] = form
    return render(request, template_name, context)

@admin_required
def edit_assessment(request, id_assessment):
    template_name = 'assessment/assessment_form.html'
    context = {}
    assessment = get_object_or_404(Assessment, id=id_assessment)
    if request.method == 'POST':
        form = AssessmentForm(request.POST, instance=assessment)
        if form.is_valid():
            form.save()
            return redirect('assessment:list_assessments')
    form = AssessmentForm(instance=assessment)
    context['form'] = form
    return render(request, template_name, context)

@admin_required
def delete_assessment(request, id_assessment):
    assessment = get_object_or_404(Assessment, id=id_assessment)
    assessment.delete()
    return redirect('assessment:list_assessments')

@login_required
def list_assessments(request):
    template_name = 'assessment/assessment_list.html'
    assessments = Assessment.objects.all()

    for assessment in assessments:
        if assessment.weight and assessment.height and assessment.height > 0:
            imc = float(assessment.weight) / (float(assessment.height) ** 2)
            assessment.imc = round(imc, 2)

            if imc < 18.5:
                assessment.imc_status = "Abaixo do peso"
            elif imc < 25:
                assessment.imc_status = "Peso normal"
            elif imc < 30:
                assessment.imc_status = "Sobrepeso"
            else:
                assessment.imc_status = "Obesidade"
        else:
            assessment.imc = None
            assessment.imc_status = "-"

    context = {
        'assessments': assessments,
    }
    return render(request, template_name, context)
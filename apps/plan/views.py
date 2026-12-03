from django.shortcuts import render, get_object_or_404, redirect
from .forms import PlanForm
from .models import Plan
from core.permissions import admin_required
from django.contrib.auth.decorators import login_required


@admin_required
def add_plan(request):
    template_name = 'plan/add_plan.html'
    context = {}
    if request.method == 'POST':
        form = PlanForm(request.POST)
        if form.is_valid():
            f = form.save(commit=False)
            f.save()
            form.save_m2m()
            return redirect('plan:list_plans')
    else:
        form = PlanForm()
    context['form'] = form
    return render(request, template_name, context)


@login_required
def list_plans(request):
    template_name = 'plan/list_plans.html'
    plans = Plan.objects.prefetch_related('modalities')
    if not request.user.is_superuser:
        plans = plans.filter(is_active=True)

    plans = list(plans)

    # destaque = plano com mais modalidades
    destaque = max(plans, key=lambda p: len(p.modalities.all()), default=None)

    context = {
        'plans': plans,
        'destaque_id': destaque.id if destaque else None,
    }
    return render(request, template_name, context)


@admin_required
def edit_plan(request, id_plan):
    template_name = 'plan/add_plan.html'
    context = {}
    plan = get_object_or_404(Plan, id=id_plan)
    if request.method == 'POST':
        form = PlanForm(request.POST, instance=plan)
        if form.is_valid():
            form.save()
            return redirect('plan:list_plans')
    else:
        form = PlanForm(instance=plan)
    context['form'] = form
    return render(request, template_name, context)


@admin_required
def delete_plan(request, id_plan):
    plan = get_object_or_404(Plan, id=id_plan)
    plan.delete()
    return redirect('plan:list_plans')
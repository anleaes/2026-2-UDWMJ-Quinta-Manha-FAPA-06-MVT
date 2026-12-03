from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from core.permissions import admin_required
from django.contrib.auth.decorators import login_required
from django.db.models import Count, F, IntegerField, OuterRef, Subquery
from django.db.models.functions import Coalesce
from classbooking.models import ClassBooking
from .forms import ClassSessionForm
from .models import ClassSession

@admin_required    
def add_class_session(request):
    template_name = 'class_sessions/add_class_session.html'

    if request.method == 'POST':
        form = ClassSessionForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('class_sessions:list_class_sessions')
    else:
        form = ClassSessionForm()

    context = {'form': form}
    return render(request, template_name, context)

@login_required
def list_class_sessions(request):
    template_name = 'class_sessions/list_class_sessions.html'

    # conta as reservas de cada sessão numa subconsulta (evita GROUP BY com campo NCLOB)
    reservas = (
        ClassBooking.objects
        .filter(
            class_sessions=OuterRef('pk'),
            status__in=['CONFIRMED', 'PENDING'],
        )
        .order_by()
        .values('class_sessions')
        .annotate(total=Count('pk'))
        .values('total')
    )

    class_sessions = (
        ClassSession.objects
        .select_related('modality', 'room', 'instructor')
        .annotate(reservas=Coalesce(
            Subquery(reservas, output_field=IntegerField()), 0
        ))
        .annotate(vagas=F('room__capacity') - F('reservas'))
    )

    context = {
        'class_sessions': class_sessions,
    }
    return render(request, template_name, context)

@admin_required
def edit_class_session(request, id_class_session):
    template_name = 'class_sessions/add_class_session.html'
    class_session = get_object_or_404(
        ClassSession, id=id_class_session
    )

    if request.method == 'POST':
        form = ClassSessionForm(
            request.POST, instance=class_session
        )
        if form.is_valid():
            form.save()
            return redirect('class_sessions:list_class_sessions')
    else:
        form = ClassSessionForm(instance=class_session)

    context = {'form': form}
    return render(request, template_name, context)


@admin_required
@require_POST
def delete_class_session(request, id_class_session):
    class_session = get_object_or_404(
        ClassSession, id=id_class_session
    )
    class_session.delete()
    return redirect('class_sessions:list_class_sessions')

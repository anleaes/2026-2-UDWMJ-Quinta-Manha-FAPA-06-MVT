from django.shortcuts import render, get_object_or_404, redirect
from .forms import ClassBookingForm
from .models import ClassBooking
from core.permissions import admin_required
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.contrib import messages
from core.permissions import get_member
from class_sessions.models import ClassSession
from django.views.decorators.http import require_POST


@login_required
def list_class_bookings(request):
    template_name = 'classbooking/list_class_bookings.html'
    if request.user.is_superuser:
        bookings = ClassBooking.objects.all()
    else:
        member = get_member(request.user)
        if member:
            bookings = ClassBooking.objects.filter(member=member)
        else:
            bookings = ClassBooking.objects.none()
    context = {
        'bookings': bookings,
    }
    return render(request, template_name, context)

@admin_required
def add_class_booking(request):
    template_name = 'classbooking/add_class_booking.html'
    if request.method == 'POST':
        form = ClassBookingForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('classbooking:list_class_bookings')
    else:
        form = ClassBookingForm()
    context = {
        'form': form,
    }
    return render(request, template_name, context)

@admin_required
def edit_class_booking(request, pk):
    template_name = 'classbooking/add_class_booking.html'
    booking = get_object_or_404(ClassBooking, pk=pk)
    if request.method == 'POST':
        form = ClassBookingForm(request.POST, instance=booking)
        if form.is_valid():
            form.save()
            return redirect('classbooking:list_class_bookings')
    else:
        form = ClassBookingForm(instance=booking)
    context = {
        'form': form,
    }
    return render(request, template_name, context)

@admin_required
def delete_class_booking(request, pk):
    booking = get_object_or_404(ClassBooking, pk=pk)
    booking.delete()
    return redirect('classbooking:list_class_bookings')

@login_required
@require_POST
def book_session(request, id_session):
    member = get_member(request.user)
    if member is None:
        messages.error(request, 'Complete seu cadastro de aluno antes de agendar.')
        return redirect('member:add_member')

    with transaction.atomic():
        session = get_object_or_404(ClassSession, id=id_session)

        ja_agendou = ClassBooking.objects.filter(
            member=member, class_sessions=session,
            status__in=['CONFIRMED', 'PENDING'],
        ).exists()
        if ja_agendou:
            messages.info(request, 'Você já agendou esta aula.')
            return redirect('class_sessions:list_class_sessions')

        reservas = ClassBooking.objects.filter(
            class_sessions=session, status__in=['CONFIRMED', 'PENDING'],
        ).count()
        if reservas >= session.room.capacity:
            messages.error(request, 'Esta sessão não tem mais vagas.')
            return redirect('class_sessions:list_class_sessions')

        ClassBooking.objects.create(
            member=member,
            class_sessions=session,
            status='CONFIRMED',
        )

    messages.success(request, 'Aula agendada com sucesso!')
    return redirect('classbooking:list_class_bookings')
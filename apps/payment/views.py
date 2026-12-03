from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from datetime import date
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone
from core.permissions import admin_required, get_member
from employee.models import Employee
from enrollment.models import Enrollment
from plan.models import Plan
from .forms import PaymentForm
from .models import Payment
import calendar


def add_months(d, months):
    """Soma meses a uma data (ex.: 31/01 + 1 mês = 28/02)."""
    indice = d.month - 1 + months
    ano = d.year + indice // 12
    mes = indice % 12 + 1
    dia = min(d.day, calendar.monthrange(ano, mes)[1])
    return date(ano, mes, dia)

@login_required
def add_payment(request):
    template_name = 'payment/add_payment.html'
    context = {}

    member = get_member(request.user)
    if member is None:
        messages.error(request, 'Complete seu cadastro de aluno antes de pagar.')
        return redirect('member:add_member')

    plan = None
    plan_id = request.GET.get('plano')
    if plan_id and plan_id.isdigit():
        plan = Plan.objects.filter(id=plan_id, is_active=True).first()

    enrollment = Enrollment.objects.filter(member=member).first()

    if enrollment is None:
        if plan is None:
            messages.error(request, 'Escolha um plano para se inscrever.')
            return redirect('plan:list_plans')
        if not Employee.objects.exists():
            messages.error(request, 'Não há funcionário cadastrado para registrar a matrícula.')
            return redirect('plan:list_plans')

    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            if enrollment is None:
                # primeira inscrição: guarda os dados e vai para o contrato
                request.session['pagamento_pendente'] = {
                    'plan_id': plan.id,
                    'due_date': form.cleaned_data['due_date'].isoformat(),
                    'amount': str(form.cleaned_data['amount']),
                    'method': form.cleaned_data['method'],
                }
                return redirect('contract:new_contract')

            # já é aluno matriculado: paga direto
            f = form.save(commit=False)
            f.enrollment = enrollment
            f.paid_at = timezone.now()
            f.save()
            messages.success(request, 'Pagamento realizado com sucesso!')
            return redirect('payment:list_payments')
    else:
        initial = {'amount': plan.monthly_price} if plan else {}
        form = PaymentForm(initial=initial)

    context['form'] = form
    context['plan'] = plan
    context['member'] = member
    context['nova_matricula'] = enrollment is None
    return render(request, template_name, context)

@login_required
def list_payments(request):
    template_name = 'payment/list_payments.html'
    if request.user.is_superuser:
        payments = Payment.objects.all()
    else:
        member = get_member(request.user)
        if member:
            payments = Payment.objects.filter(enrollment__member=member)
        else:
            payments = Payment.objects.none()
    context = {
        'payments': payments,
    }
    return render(request, template_name, context)


@admin_required
def edit_payment(request, id_payment):
    template_name = 'payment/add_payment.html'
    context = {}
    payment = get_object_or_404(Payment, id=id_payment)
    if request.method == 'POST':
        form = PaymentForm(request.POST, instance=payment)
        if form.is_valid():
            form.save()
            return redirect('payment:list_payments')
    else:
        form = PaymentForm(instance=payment)
    context['form'] = form
    context['member'] = payment.enrollment.member
    return render(request, template_name, context)


@admin_required
def delete_payment(request, id_payment):
    payment = get_object_or_404(Payment, id=id_payment)
    payment.delete()
    return redirect('payment:list_payments')


@login_required
def view_receipt(request, id_payment):
    """Comprovante simples, gerado na hora a partir dos dados do pagamento."""
    template_name = 'payment/view_receipt.html'
    payment = get_object_or_404(Payment, id=id_payment)

    if not request.user.is_superuser:
        member = get_member(request.user)
        if member is None or payment.enrollment.member_id != member.pk:
            raise PermissionDenied

    enrollment = payment.enrollment
    context = {
        'payment': payment,
        'enrollment': enrollment,
        'member': enrollment.member,
        'plan': enrollment.plan,
    }
    return render(request, template_name, context)
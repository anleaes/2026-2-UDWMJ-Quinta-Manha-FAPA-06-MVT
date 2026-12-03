from django.shortcuts import render, redirect, get_object_or_404
from .forms import ContractForm
from .models import Contract
from core.permissions import admin_required
from django.contrib.auth.decorators import login_required
import calendar
import uuid
from datetime import date
from decimal import Decimal
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from core.permissions import admin_required, get_member
from employee.models import Employee
from enrollment.models import Enrollment
from payment.models import Payment
from plan.models import Plan
# Create your views here.

@admin_required
def add_contract(request):
    template_name = 'contract/add_contract.html'
    context = {}
    if request.method == 'POST':
        form = ContractForm(request.POST, request.FILES)
        if form.is_valid():
            f = form.save(commit=False)
            f.save()
            form.save_m2m()
            return redirect('contract:list_contracts')
    else:
        form = ContractForm()
    context['form'] = form
    return render(request, template_name, context)

@login_required
def list_contracts(request):
    template_name = 'contract/list_contracts.html'
    contracts = Contract.objects.select_related('member', 'plan', 'enrollment')
    if not request.user.is_superuser:
        member = get_member(request.user)
        if member:
            contracts = contracts.filter(Q(member=member) | Q(enrollment__member=member))
        else:
            contracts = contracts.none()
    context = {
        'contracts': contracts,
    }
    return render(request, template_name, context)

@admin_required
def edit_contract(request, id_contract):
    template_name = 'contract/add_contract.html'
    context = {}
    contract = get_object_or_404(Contract, id=id_contract)
    if request.method == 'POST':
        form = ContractForm(request.POST, request.FILES, instance=contract)
        if form.is_valid():
            form.save()
            return redirect('contract:list_contracts')
    else:
        form = ContractForm(instance=contract)
    context['form'] = form
    return render(request, template_name, context)

@admin_required
def delete_contract(request, id_contract):
    contract = Contract.objects.get(id=id_contract)
    contract.delete()
    return redirect('contract:list_contracts')

def add_months(d, months):
    """Soma meses a uma data (ex.: 31/01 + 1 mês = 28/02)."""
    indice = d.month - 1 + months
    ano = d.year + indice // 12
    mes = indice % 12 + 1
    dia = min(d.day, calendar.monthrange(ano, mes)[1])
    return date(ano, mes, dia)


@login_required
def new_contract(request):
    """Contrato da primeira inscrição: o aluno assina ou cancela."""
    template_name = 'contract/review_contract.html'

    member = get_member(request.user)
    dados = request.session.get('pagamento_pendente')
    if member is None or not dados:
        messages.error(request, 'Escolha um plano e preencha o pagamento para continuar.')
        return redirect('plan:list_plans')

    plan = Plan.objects.filter(id=dados['plan_id'], is_active=True).first()
    if plan is None:
        request.session.pop('pagamento_pendente', None)
        messages.error(request, 'O plano escolhido não está mais disponível.')
        return redirect('plan:list_plans')

    hoje = timezone.localdate()

    if request.method == 'POST':
        acao = request.POST.get('acao')
        numero = f'GF{hoje:%Y%m%d}-{uuid.uuid4().hex[:6].upper()}'

        if acao == 'assinar':
            employee = Employee.objects.order_by('pk').first()
            if employee is None:
                messages.error(request, 'Não há funcionário cadastrado para registrar a matrícula.')
                return redirect('plan:list_plans')

            with transaction.atomic():
                enrollment = Enrollment.objects.filter(member=member).first()
                if enrollment is None:
                    enrollment = Enrollment.objects.create(
                        member=member,
                        plan=plan,
                        employee=employee,
                        start_date=hoje,
                        end_date=add_months(hoje, plan.duration_months),
                        status='active',
                        total=plan.monthly_price * plan.duration_months,
                    )
                Payment.objects.create(
                    enrollment=enrollment,
                    due_date=date.fromisoformat(dados['due_date']),
                    amount=Decimal(dados['amount']),
                    method=dados['method'],
                    paid_at=timezone.now(),
                )
                Contract.objects.create(
                    number=numero,
                    is_signed=True,
                    signed_at=hoje,
                    enrollment=enrollment,
                    member=member,
                    plan=plan,
                )
            request.session.pop('pagamento_pendente', None)
            messages.success(request, 'Contrato assinado! Matrícula e pagamento realizados. O comprovante está em Pagamentos.')
            return redirect('contract:list_contracts')

        if acao == 'cancelar':
            Contract.objects.create(
                number=numero,
                is_signed=False,
                signed_at=None,
                enrollment=None,
                member=member,
                plan=plan,
            )
            request.session.pop('pagamento_pendente', None)
            messages.info(request, 'Contrato não assinado. Nenhuma matrícula ou pagamento foi criado.')
            return redirect('contract:list_contracts')

    context = {
        'modo': 'novo',
        'member': member,
        'plan': plan,
        'valor': Decimal(dados['amount']),
        'forma': dict(Payment.METHOD_CHOICES).get(dados['method'], dados['method']),
        'data_assinatura': hoje,
    }
    return render(request, template_name, context)


@login_required
def view_contract(request, id_contract):
    """Mostra um contrato já gravado (somente leitura)."""
    template_name = 'contract/review_contract.html'
    contract = get_object_or_404(Contract, id=id_contract)

    member = contract.member or (contract.enrollment.member if contract.enrollment else None)
    if not request.user.is_superuser:
        own = get_member(request.user)
        if own is None or member is None or own.pk != member.pk:
            raise PermissionDenied

    plan = contract.plan or (contract.enrollment.plan if contract.enrollment else None)
    payment = contract.enrollment.payment_set.order_by('pk').first() if contract.enrollment else None

    context = {
        'modo': 'ver',
        'contract': contract,
        'member': member,
        'plan': plan,
        'valor': payment.amount if payment else None,
        'forma': payment.get_method_display() if payment else None,
        'data_assinatura': contract.signed_at,
    }
    return render(request, template_name, context)
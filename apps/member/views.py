from django.shortcuts import  get_object_or_404, redirect, render
from .models import Member
from .forms import MemberForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from core.permissions import admin_required, get_member

# Create your views here.

@admin_required
def list_members(request):
    template_name = 'member/list_members.html'
    members = Member.objects.filter()
    context = {
        'members': members,
    }
    return render(request, template_name, context)

@login_required
def add_member(request):
    template_name = 'member/add_member.html'
    admin = request.user.is_superuser

    # usuário comum só cadastra a si mesmo, uma vez
    if not admin and get_member(request.user):
        messages.info(request, 'Você já tem seu cadastro de aluno.')
        return redirect('core:home')

    # e-mail do usuário comum é sempre o do login, travado
    initial = {} if admin else {'email': request.user.email}

    if request.method == 'POST':
        form = MemberForm(request.POST, request.FILES, initial=initial)
    else:
        form = MemberForm(initial=initial)

    if not admin:
        form.fields['email'].disabled = True

    if request.method == 'POST' and form.is_valid():
        form.save()
        if admin:
            return redirect('member:list_members')
        messages.success(request, 'Cadastro concluído! Bem-vindo à GymFit.')
        return redirect('core:home')

    context = {
        'form': form,
    }
    return render(request, template_name, context)

@login_required
def edit_member(request, id_member):
    template_name = 'member/add_member.html'
    member = get_object_or_404(Member, id=id_member)
    admin = request.user.is_superuser

    # usuário comum só edita o próprio cadastro
    if not admin:
        own = get_member(request.user)
        if own is None or own.pk != member.pk:
            raise PermissionDenied

    if request.method == 'POST':
        form = MemberForm(request.POST, request.FILES, instance=member)
    else:
        form = MemberForm(instance=member)

    if not admin:
        form.fields['email'].disabled = True   # e-mail é o elo com o login

    if request.method == 'POST' and form.is_valid():
        form.save()
        if admin:
            return redirect('member:list_members')
        messages.success(request, 'Dados atualizados.')
        return redirect('member:my_profile')

    context = {
        'form': form,
        'member': member,
    }
    return render(request, template_name, context)

@admin_required
def delete_member(request, id_member):
    member = get_object_or_404(Member, id=id_member)
    if request.method in ('POST', 'GET'):
        member.delete(keep_parents=True)
    return redirect('member:list_members')

@login_required
def my_profile(request):
    """Perfil do aluno logado: dados pessoais e dados da conta."""
    member = get_member(request.user)
    if member is None:
        messages.info(request, 'Complete seu cadastro de aluno para ver seu perfil.')
        return redirect('member:add_member')
    return render(request, 'member/my_profile.html', {'member': member})

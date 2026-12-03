from django.contrib.auth import login
from django.contrib.auth.decorators import login_not_required
from django.shortcuts import render, redirect
from .forms import SignUpForm
from .permissions import get_member
from plan.models import Plan

# Create your views here.
def home(request):
    planos = list(
        Plan.objects.filter(is_active=True)
        .prefetch_related('modalities')
        .order_by('monthly_price')[:3]
    )
    destaque_id = None
    if planos:
        destaque_id = max(planos, key=lambda p: len(p.modalities.all())).id
    return render(request, 'core/home.html', {
        'planos': planos,
        'destaque_id': destaque_id,
    })

@login_not_required
def signup(request):
    """Qualquer pessoa pode criar conta. Depois vai preencher os dados de aluno."""
    if request.user.is_authenticated:
        return redirect('core:home')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)    # já entra logado
            if get_member(user):
                return redirect('core:home')       # já era aluno cadastrado
            return redirect('member:add_member')   # completa o cadastro
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})
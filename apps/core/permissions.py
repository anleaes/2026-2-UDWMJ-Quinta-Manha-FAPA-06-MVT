from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

from member.models import Member


def admin_required(view):
    """Só o administrador (superusuário) entra.

    - Quem não está logado é enviado para a tela de login.
    - Quem está logado mas não é admin recebe 403 (acesso negado).
    """
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not request.user.is_superuser:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper


def get_member(user):
    """Devolve o aluno (Member) que tem o mesmo e-mail do usuário logado.

    Se o usuário não estiver logado, não tiver e-mail ou não existir um
    aluno com esse e-mail, devolve None.
    """
    if not user.is_authenticated or not user.email:
        return None
    return Member.objects.filter(email__iexact=user.email).first() 
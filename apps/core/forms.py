import re

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from member.models import Member

User = get_user_model()


def so_digitos(texto):
    return re.sub(r'\D', '', texto or '')


class SignUpForm(UserCreationForm):
    email = forms.EmailField(label='E-mail')
    cpf = forms.CharField(
        label='CPF (só se você já é aluno cadastrado)',
        max_length=14,
        required=False,
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email')

    def clean(self):
        cleaned = super().clean()
        email = cleaned.get('email')
        if email:
            if User.objects.filter(email__iexact=email).exists():
                raise forms.ValidationError('Já existe uma conta com este e-mail.')

            # e-mail já é de um aluno cadastrado: confirma pelo CPF
            member = Member.objects.filter(email__iexact=email).first()
            if member and so_digitos(member.cpf) != so_digitos(cleaned.get('cpf')):
                raise forms.ValidationError(
                    'Este e-mail já está cadastrado como aluno. '
                    'Informe também o CPF cadastrado para confirmar.'
                )
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user
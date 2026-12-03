from django import forms
from .models import Plan
from modality.models import Modality


class PlanForm(forms.ModelForm):
    modalities = forms.ModelMultipleChoiceField(
        label='Modalidades',
        queryset=Modality.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=True,
        error_messages={'required': 'Escolha pelo menos uma modalidade.'},
    )

    class Meta:
        model = Plan
        exclude = ()
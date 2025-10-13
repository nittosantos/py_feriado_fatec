from django import forms
from datetime import date
from .models import FeriadoModel

class FeriadoForm(forms.Form):
    """Versão original - Form manual"""
    nome = forms.CharField(label='Nome do Feriado')
    data = forms.DateField(label='Data do Feriado')

    def clean_data(self):
        data = self.cleaned_data['data']

        # Validação mais realista para feriados
        if data.year < 1900:
            raise forms.ValidationError('A data do feriado não pode ser anterior a 1900')

        if data.year > 2100:
            raise forms.ValidationError('A data do feriado não pode ser posterior a 2100')

        return data


class FeriadoModelForm(forms.ModelForm):
    """Versão ModelForm - Automática baseada no modelo"""
    class Meta:
        model = FeriadoModel
        fields = ['nome', 'data']
        labels = {
            'nome': 'Nome do Feriado',
            'data': 'Data do Feriado'
        }
        widgets = {
            'data': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
        }

    def clean_data(self):
        data = self.cleaned_data['data']

        # Validação mais realista para feriados
        if data.year < 1900:
            raise forms.ValidationError('A data do feriado não pode ser anterior a 1900')

        if data.year > 2100:
            raise forms.ValidationError('A data do feriado não pode ser posterior a 2100')

        return data
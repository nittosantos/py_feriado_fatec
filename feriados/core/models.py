from django.db import models
from django.core.exceptions import ValidationError

class FeriadoModel(models.Model):
    nome = models.CharField('Feriado', max_length=100)
    dia = models.IntegerField('Data')
    mes = models.IntegerField('Mês')
    modificado_em = models.DateTimeField(verbose_name='modificado em', auto_now=True, auto_now_add=False)

    class Meta:
        verbose_name = 'Feriado'
        verbose_name_plural = 'Feriados'
        ordering = ['mes', 'dia']

    def clean(self):
        # Validação do dia
        if self.dia < 1 or self.dia > 31:
            raise ValidationError({'dia': 'O dia deve estar entre 1 e 31.'})

        # Validação do mês
        if self.mes < 1 or self.mes > 12:
            raise ValidationError({'mes': 'O mês deve estar entre 1 e 12.'})

        # Validação de dias por mês
        dias_por_mes = {
            1: 31, 2: 29, 3: 31, 4: 30, 5: 31, 6: 30,
            7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31
        }

        if self.dia > dias_por_mes.get(self.mes, 31):
            raise ValidationError({'dia': f'O mês {self.mes} não possui {self.dia} dias.'})

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nome} - {self.dia}/{self.mes}"

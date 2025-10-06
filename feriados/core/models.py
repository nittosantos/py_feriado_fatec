from django.db import models
from django.core.exceptions import ValidationError
from datetime import date

class FeriadoModel(models.Model):
    nome = models.CharField('Feriado', max_length=100)
    data = models.DateField('Data do Feriado')
    modificado_em = models.DateTimeField(verbose_name='modificado em', auto_now=True, auto_now_add=False)

    class Meta:
        verbose_name = 'Feriado'
        verbose_name_plural = 'Feriados'
        ordering = ['data']

    def clean(self):
        # Validação básica - Django já valida se é uma data válida
        # Podemos adicionar validações específicas se necessário
        if self.data:
            # Verificar se não é uma data muito antiga ou muito futura
            if self.data.year < 1900:
                raise ValidationError({'data': 'Data não pode ser anterior a 1900.'})
            if self.data.year > 2100:
                raise ValidationError({'data': 'Data não pode ser posterior a 2100.'})

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nome} - {self.data.strftime('%d/%m')}"

    # Propriedades para compatibilidade com código antigo (se necessário)
    @property
    def dia(self):
        return self.data.day

    @property
    def mes(self):
        return self.data.month

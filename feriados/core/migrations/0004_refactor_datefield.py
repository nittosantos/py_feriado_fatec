# Generated manually for data migration

from django.db import migrations, models
from datetime import date


def migrate_data_forward(apps, schema_editor):
    """
    Migra dados de dia/mes para o campo data
    """
    FeriadoModel = apps.get_model('core', 'FeriadoModel')

    # Para cada feriado existente, criar uma data usando o ano atual
    for feriado in FeriadoModel.objects.all():
        # Usar ano atual para manter a funcionalidade
        ano_atual = date.today().year
        try:
            # Criar a data a partir de dia e mes
            nova_data = date(ano_atual, feriado.mes, feriado.dia)
            feriado.data = nova_data
            feriado.save()
        except ValueError:
            # Se a data for inválida (ex: 29/02 em ano não bissexto), usar 1º de janeiro
            feriado.data = date(ano_atual, 1, 1)
            feriado.save()


def migrate_data_reverse(apps, schema_editor):
    """
    Migra dados de data para dia/mes (caso precise reverter)
    """
    FeriadoModel = apps.get_model('core', 'FeriadoModel')

    for feriado in FeriadoModel.objects.all():
        if feriado.data:
            feriado.dia = feriado.data.day
            feriado.mes = feriado.data.month
            feriado.save()


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0003_alter_feriadomodel_options_and_more'),
    ]

    operations = [
        # 1. Adicionar o novo campo data (nullable temporariamente)
        migrations.AddField(
            model_name='feriadomodel',
            name='data',
            field=models.DateField(null=True, blank=True, verbose_name='Data do Feriado'),
        ),

        # 2. Migrar os dados existentes
        migrations.RunPython(migrate_data_forward, migrate_data_reverse),

        # 3. Remover os campos antigos
        migrations.RemoveField(
            model_name='feriadomodel',
            name='dia',
        ),
        migrations.RemoveField(
            model_name='feriadomodel',
            name='mes',
        ),

        # 4. Tornar o campo data obrigatório
        migrations.AlterField(
            model_name='feriadomodel',
            name='data',
            field=models.DateField(verbose_name='Data do Feriado'),
        ),
    ]

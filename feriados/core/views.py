from django.shortcuts import render
from .models import FeriadoModel
from datetime import datetime

def verificar_feriado(request):
    """
    Verifica se hoje é feriado baseado na data atual
    """
    # 1. Pegar a data atual
    hoje = datetime.now()
    dia_atual = hoje.day
    mes_atual = hoje.month

    # 2. Buscar no banco se existe feriado para hoje
    feriado_hoje = FeriadoModel.objects.filter(dia=dia_atual, mes=mes_atual).first()

    # 3. Preparar o contexto para o template
    context = {
        'dia_atual': dia_atual,
        'mes_atual': mes_atual,
        'feriado_hoje': feriado_hoje,
        'eh_feriado': feriado_hoje is not None
    }

    return render(request, 'verificar_feriado.html', context)

def lista_feriados(request):
    feriados = FeriadoModel.objects.all()
    context = {
        'feriados': feriados
    }
    return render(request, 'lista_feriados.html', context)
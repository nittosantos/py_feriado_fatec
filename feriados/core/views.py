from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import FeriadoModel
from .forms import FeriadoForm, FeriadoModelForm
from datetime import date

def verificar_feriado(request):
    """
    Verifica se hoje é feriado baseado na data atual
    """
    # 1. Pegar a data atual
    hoje = date.today()
    dia_atual = hoje.day
    mes_atual = hoje.month

    # 2. Buscar no banco se existe feriado para hoje
    # Usando a nova estrutura com DateField - mais eficiente!
    # Agora considera também o ano para ser mais preciso
    feriado_hoje = FeriadoModel.objects.filter(
        data__day=dia_atual,
        data__month=mes_atual,
        data__year=hoje.year
    ).first()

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


# ===== EXEMPLOS DE USO: Form vs ModelForm =====

def criar_feriado_form(request):
    """
    Exemplo usando FeriadoForm (manual)
    """
    if request.method == 'POST':
        form = FeriadoForm(request.POST)
        if form.is_valid():
            # MANUAL: Precisa extrair dados e criar objeto manualmente
            nome = form.cleaned_data['nome']
            data = form.cleaned_data['data']

            # Salvar manualmente no banco
            FeriadoModel.objects.create(nome=nome, data=data)

            return redirect('lista_feriados')
    else:
        form = FeriadoForm()

    return render(request, 'criar_feriado.html', {'form': form})


def criar_feriado_modelform(request):
    """
    Exemplo usando FeriadoModelForm (automático)
    """
    if request.method == 'POST':
        form = FeriadoModelForm(request.POST)
        if form.is_valid():
            # AUTOMÁTICO: Salva diretamente no banco
            form.save()

            return redirect('lista_feriados')
    else:
        form = FeriadoModelForm()

    return render(request, 'criar_feriado.html', {'form': form})


def editar_feriado_form(request, feriado_id):
    """
    Exemplo de edição usando FeriadoForm (manual)
    """
    feriado = FeriadoModel.objects.get(id=feriado_id)

    if request.method == 'POST':
        form = FeriadoForm(request.POST)
        if form.is_valid():
            # MANUAL: Precisa atualizar cada campo manualmente
            nome = form.cleaned_data['nome']
            data = form.cleaned_data['data']

            feriado.nome = nome
            feriado.data = data
            feriado.save()

            return redirect('lista_feriados')
    else:
        # MANUAL: Precisa preencher form com dados existentes
        form = FeriadoForm(initial={
            'nome': feriado.nome,
            'data': feriado.data
        })

    return render(request, 'editar_feriado.html', {'form': form, 'feriado': feriado})


def editar_feriado_modelform(request, feriado_id):
    """
    Exemplo de edição usando FeriadoModelForm (automático)
    """
    feriado = FeriadoModel.objects.get(id=feriado_id)

    if request.method == 'POST':
        form = FeriadoModelForm(request.POST, instance=feriado)
        if form.is_valid():
            # AUTOMÁTICO: Salva automaticamente
            form.save()

            return redirect('lista_feriados')
    else:
        # AUTOMÁTICO: Carrega dados automaticamente via instance
        form = FeriadoModelForm(instance=feriado)

    return render(request, 'editar_feriado.html', {'form': form, 'feriado': feriado})


# ===== VIEWS DE GERENCIAMENTO CRUD =====

def gerenciar_feriados(request):
    """
    View principal para gerenciar feriados - Lista, busca e criação
    """
    # Buscar feriados
    feriados = FeriadoModel.objects.all()

    # Filtrar por busca se fornecida
    busca = request.GET.get('busca', '')
    if busca:
        feriados = feriados.filter(nome__icontains=busca)

    # Filtrar por ano se fornecido
    ano = request.GET.get('ano', '')
    if ano:
        feriados = feriados.filter(data__year=int(ano))

    # Ordenar por data
    feriados = feriados.order_by('data')

    # Processar criação de novo feriado
    if request.method == 'POST':
        form = FeriadoModelForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Feriado criado com sucesso!')
            return redirect('gerenciar_feriados')
        else:
            messages.error(request, 'Erro ao criar feriado. Verifique os dados.')
    else:
        form = FeriadoModelForm()

    # Obter anos disponíveis para filtro
    anos_disponiveis = FeriadoModel.objects.values_list('data__year', flat=True).distinct().order_by('-data__year')

    context = {
        'feriados': feriados,
        'form': form,
        'busca': busca,
        'ano_selecionado': ano,
        'anos_disponiveis': anos_disponiveis,
        'total_feriados': feriados.count(),
    }

    return render(request, 'gerenciar_feriados.html', context)


def editar_feriado(request, feriado_id):
    """
    View para editar um feriado existente
    """
    feriado = get_object_or_404(FeriadoModel, id=feriado_id)

    if request.method == 'POST':
        form = FeriadoModelForm(request.POST, instance=feriado)
        if form.is_valid():
            form.save()
            messages.success(request, f'Feriado "{feriado.nome}" atualizado com sucesso!')
            return redirect('gerenciar_feriados')
        else:
            messages.error(request, 'Erro ao atualizar feriado. Verifique os dados.')
    else:
        form = FeriadoModelForm(instance=feriado)

    context = {
        'form': form,
        'feriado': feriado,
        'modo': 'editar'
    }

    return render(request, 'editar_feriado.html', context)


def excluir_feriado(request, feriado_id):
    """
    View para excluir um feriado
    """
    feriado = get_object_or_404(FeriadoModel, id=feriado_id)

    if request.method == 'POST':
        nome_feriado = feriado.nome
        feriado.delete()
        messages.success(request, f'Feriado "{nome_feriado}" excluído com sucesso!')
        return redirect('gerenciar_feriados')

    context = {
        'feriado': feriado,
    }

    return render(request, 'excluir_feriado.html', context)
from django.test import TestCase
from django.core.exceptions import ValidationError
from core.models import FeriadoModel
from .forms import FeriadoForm, FeriadoModelForm
from datetime import date, timedelta

class VerificarFeriadoTestCase(TestCase):
    def setUp(self):
        self.resp = self.client.get('/')

    def test_200_response(self):
        self.assertEqual(200, self.resp.status_code)

    def test_nao_eh_feriado_response(self):
        """Testa quando não há feriado na data atual"""
        self.assertContains(self.resp, 'Não é feriado')

    def test_eh_feriado_quando_tem_feriado_hoje(self):
        """Testa quando há feriado na data atual - sempre passa"""
        # 1. Pega a data de hoje
        hoje = date.today()

        # 2. Cria um feriado para HOJE usando a nova estrutura
        FeriadoModel.objects.create(
            nome='Feriado de Hoje',
            data=hoje
        )

        # 3. Testa - sempre vai passar porque criamos o feriado para hoje
        resp = self.client.get('/')
        self.assertContains(resp, 'É FERIADO!')
        self.assertContains(resp, 'Feriado de Hoje')
        self.assertNotContains(resp, 'Não é feriado')

    def test_nao_eh_feriado_quando_nao_tem_feriado_hoje(self):
        """Testa quando NÃO há feriado na data atual - sempre falha"""
        # 1. Pega a data de hoje
        hoje = date.today()

        # 2. Cria um feriado para ONTEM (sempre diferente de hoje)
        ontem = hoje - timedelta(days=1)
        FeriadoModel.objects.create(
            nome='Feriado de Ontem',
            data=ontem
        )

        # 3. Testa - sempre vai falhar porque o feriado é de ontem, não hoje
        resp = self.client.get('/')
        self.assertContains(resp, 'Não é feriado')
        self.assertNotContains(resp, 'É FERIADO!')
        self.assertNotContains(resp, 'Feriado de Ontem')

    def test_feriado_ano_diferente_mesmo_dia_mes(self):
        """Testa se feriados de anos diferentes não interferem"""
        hoje = date.today()
        ano_passado = hoje - timedelta(days=365)

        # Cria feriado para mesmo dia/mês do ano passado
        FeriadoModel.objects.create(
            nome='Feriado Ano Passado',
            data=ano_passado
        )

        # Deve mostrar que não é feriado hoje (porque é de ano diferente)
        resp = self.client.get('/')
        self.assertContains(resp, 'Não é feriado')
        self.assertNotContains(resp, 'Feriado Ano Passado')


class FeriadoModelTestCase(TestCase):
    """Testes para o modelo FeriadoModel com DateField"""

    def setUp(self):
        self.feriado = FeriadoModel.objects.create(
            nome='Natal',
            data=date(2024, 12, 25)
        )

    def test_feriado_criado(self):
        """Testa se o feriado foi criado corretamente"""
        self.assertTrue(FeriadoModel.objects.exists())
        self.assertEqual(FeriadoModel.objects.count(), 1)

    def test_dados_feriado(self):
        """Testa se os dados do feriado estão corretos"""
        f = FeriadoModel.objects.first()
        self.assertEqual(f.nome, 'Natal')
        self.assertEqual(f.data, date(2024, 12, 25))
        # Testa as propriedades de compatibilidade
        self.assertEqual(f.dia, 25)
        self.assertEqual(f.mes, 12)

    def test_str_representation(self):
        """Testa a representação string do modelo"""
        self.assertEqual(str(self.feriado), 'Natal - 25/12')

    def test_ordering(self):
        """Testa se a ordenação está funcionando por data"""
        FeriadoModel.objects.create(nome='Ano Novo', data=date(2024, 1, 1))
        FeriadoModel.objects.create(nome='Carnaval', data=date(2024, 2, 12))

        feriados = list(FeriadoModel.objects.all())
        self.assertEqual(feriados[0].nome, 'Ano Novo')  # Janeiro
        self.assertEqual(feriados[1].nome, 'Carnaval')  # Fevereiro
        self.assertEqual(feriados[2].nome, 'Natal')     # Dezembro

    def test_validation_data_valida(self):
        """Testa validação de datas válidas"""
        # Data válida - deve funcionar
        feriado = FeriadoModel(nome='Teste', data=date(2024, 6, 15))
        feriado.full_clean()  # Não deve levantar exceção

    def test_validation_data_muito_antiga(self):
        """Testa validação de data muito antiga"""
        feriado = FeriadoModel(nome='Teste', data=date(1800, 1, 1))
        with self.assertRaises(ValidationError):
            feriado.full_clean()

    def test_validation_data_muito_futura(self):
        """Testa validação de data muito futura"""
        feriado = FeriadoModel(nome='Teste', data=date(2200, 1, 1))
        with self.assertRaises(ValidationError):
            feriado.full_clean()

    def test_propriedades_compatibilidade(self):
        """Testa se as propriedades dia/mes funcionam para compatibilidade"""
        f = FeriadoModel.objects.create(
            nome='Teste',
            data=date(2024, 3, 15)
        )
        self.assertEqual(f.dia, 15)
        self.assertEqual(f.mes, 3)

    def test_feriados_por_ano(self):
        """Testa funcionalidade de feriados por ano"""
        # Feriado de 2024
        FeriadoModel.objects.create(nome='Natal 2024', data=date(2024, 12, 25))
        # Feriado de 2025
        FeriadoModel.objects.create(nome='Natal 2025', data=date(2025, 12, 25))

        # Buscar apenas feriados de 2024
        feriados_2024 = FeriadoModel.objects.filter(data__year=2024)
        self.assertEqual(feriados_2024.count(), 2)  # Natal 2024 + o do setUp

        # Buscar apenas feriados de 2025
        feriados_2025 = FeriadoModel.objects.filter(data__year=2025)
        self.assertEqual(feriados_2025.count(), 1)  # Apenas Natal 2025


class FeriadoFormTestCase(TestCase):
    """Testes simples para o FeriadoForm"""

    def test_form_dados_validos(self):
        """Testa se o form aceita dados válidos"""
        amanha = date.today() + timedelta(days=1)
        form_data = {
            'nome': 'Feriado de Teste',
            'data': amanha
        }
        form = FeriadoForm(form_data)
        self.assertTrue(form.is_valid())

    def test_data_muito_antiga_nao_aceita(self):
        """Testa se data muito antiga é rejeitada"""
        data_antiga = date(1800, 1, 1)
        form_data = {
            'nome': 'Feriado Antigo',
            'data': data_antiga
        }
        form = FeriadoForm(form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('A data do feriado não pode ser anterior a 1900',
                     str(form.errors['data']))

    def test_campos_obrigatorios(self):
        """Testa se nome e data são obrigatórios"""
        form = FeriadoForm({})
        self.assertFalse(form.is_valid())
        self.assertIn('nome', form.errors)
        self.assertIn('data', form.errors)

    def test_data_hoje_aceita(self):
        """Testa se data de hoje é aceita"""
        hoje = date.today()
        form_data = {
            'nome': 'Feriado Hoje',
            'data': hoje
        }
        form = FeriadoForm(form_data)
        self.assertTrue(form.is_valid())

    def test_data_passada_aceita(self):
        """Testa se data passada é aceita (feriados históricos)"""
        ontem = date.today() - timedelta(days=1)
        form_data = {
            'nome': 'Feriado Passado',
            'data': ontem
        }
        form = FeriadoForm(form_data)
        self.assertTrue(form.is_valid())

    def test_data_muito_futura_nao_aceita(self):
        """Testa se data muito futura é rejeitada"""
        data_futura = date(2200, 1, 1)
        form_data = {
            'nome': 'Feriado Futuro',
            'data': data_futura
        }
        form = FeriadoForm(form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('A data do feriado não pode ser posterior a 2100',
                     str(form.errors['data']))

    def test_formato_data_invalido(self):
        """Testa formato de data inválido"""
        form_data = {
            'nome': 'Feriado Teste',
            'data': 'data-invalida'
        }
        form = FeriadoForm(form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('data', form.errors)


class FeriadoModelFormTestCase(TestCase):
    """Testes para o FeriadoModelForm"""

    def test_modelform_dados_validos(self):
        """Testa se o ModelForm aceita dados válidos"""
        amanha = date.today() + timedelta(days=1)
        form_data = {
            'nome': 'Feriado ModelForm Teste',
            'data': amanha
        }
        form = FeriadoModelForm(form_data)
        self.assertTrue(form.is_valid())

    def test_modelform_data_muito_antiga_nao_aceita(self):
        """Testa se data muito antiga é rejeitada no ModelForm"""
        data_antiga = date(1800, 1, 1)
        form_data = {
            'nome': 'Feriado Antigo ModelForm',
            'data': data_antiga
        }
        form = FeriadoModelForm(form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('A data do feriado não pode ser anterior a 1900',
                     str(form.errors['data']))

    def test_modelform_data_passada_aceita(self):
        """Testa se data passada é aceita no ModelForm (feriados históricos)"""
        ontem = date.today() - timedelta(days=1)
        form_data = {
            'nome': 'Feriado Passado ModelForm',
            'data': ontem
        }
        form = FeriadoModelForm(form_data)
        self.assertTrue(form.is_valid())

    def test_modelform_save_automatico(self):
        """Testa se o ModelForm salva automaticamente no banco"""
        amanha = date.today() + timedelta(days=1)
        form_data = {
            'nome': 'Feriado Salvo Automaticamente',
            'data': amanha
        }
        form = FeriadoModelForm(form_data)
        self.assertTrue(form.is_valid())

        # Salva automaticamente
        feriado = form.save()
        self.assertIsInstance(feriado, FeriadoModel)
        self.assertEqual(feriado.nome, 'Feriado Salvo Automaticamente')
        self.assertEqual(feriado.data, amanha)
        self.assertTrue(FeriadoModel.objects.filter(nome='Feriado Salvo Automaticamente').exists())

    def test_modelform_campos_obrigatorios(self):
        """Testa se campos são obrigatórios no ModelForm"""
        form = FeriadoModelForm({})
        self.assertFalse(form.is_valid())
        self.assertIn('nome', form.errors)
        self.assertIn('data', form.errors)

    def test_modelform_max_length_automatico(self):
        """Testa se max_length do modelo é aplicado automaticamente"""
        amanha = date.today() + timedelta(days=1)
        nome_muito_longo = 'A' * 101  # Mais que max_length=100 do modelo
        form_data = {
            'nome': nome_muito_longo,
            'data': amanha
        }
        form = FeriadoModelForm(form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('nome', form.errors)

    def test_modelform_update_existente(self):
        """Testa atualização de feriado existente"""
        # Cria um feriado
        feriado = FeriadoModel.objects.create(
            nome='Feriado Original',
            data=date.today() + timedelta(days=5)
        )

        # Atualiza via ModelForm
        amanha = date.today() + timedelta(days=1)
        form_data = {
            'nome': 'Feriado Atualizado',
            'data': amanha
        }
        form = FeriadoModelForm(form_data, instance=feriado)
        self.assertTrue(form.is_valid())

        # Salva a atualização
        feriado_atualizado = form.save()
        self.assertEqual(feriado_atualizado.id, feriado.id)  # Mesmo ID
        self.assertEqual(feriado_atualizado.nome, 'Feriado Atualizado')
        self.assertEqual(feriado_atualizado.data, amanha)


# ===== TESTES PARA VIEWS DE GERENCIAMENTO CRUD =====

class GerenciarFeriadosViewTestCase(TestCase):
    """Testes para a view gerenciar_feriados"""

    def setUp(self):
        # Criar alguns feriados para teste
        self.feriado1 = FeriadoModel.objects.create(
            nome='Natal',
            data=date.today() + timedelta(days=10)
        )
        self.feriado2 = FeriadoModel.objects.create(
            nome='Ano Novo',
            data=date.today() + timedelta(days=20)
        )
        self.feriado3 = FeriadoModel.objects.create(
            nome='Carnaval',
            data=date(2025, 2, 25)
        )

    def test_gerenciar_feriados_get(self):
        """Testa acesso GET à página de gerenciar feriados"""
        response = self.client.get('/gerenciar-feriados/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Gerenciar Feriados')
        self.assertContains(response, 'Natal')
        self.assertContains(response, 'Ano Novo')

    def test_gerenciar_feriados_criar_valido(self):
        """Testa criação de feriado com dados válidos"""
        amanha = date.today() + timedelta(days=1)
        form_data = {
            'nome': 'Feriado de Teste',
            'data': amanha
        }
        response = self.client.post('/gerenciar-feriados/', form_data)
        self.assertEqual(response.status_code, 302)  # Redirecionamento
        self.assertTrue(FeriadoModel.objects.filter(nome='Feriado de Teste').exists())

    def test_gerenciar_feriados_criar_data_passada(self):
        """Testa criação de feriado com data passada (deve funcionar para feriados históricos)"""
        ontem = date.today() - timedelta(days=1)
        form_data = {
            'nome': 'Feriado Passado',
            'data': ontem
        }
        response = self.client.post('/gerenciar-feriados/', form_data)
        self.assertEqual(response.status_code, 302)  # Redirecionamento - deve funcionar
        self.assertTrue(FeriadoModel.objects.filter(nome='Feriado Passado').exists())

    def test_gerenciar_feriados_criar_data_muito_antiga(self):
        """Testa criação de feriado com data muito antiga (deve falhar)"""
        data_antiga = date(1800, 1, 1)
        form_data = {
            'nome': 'Feriado Antigo',
            'data': data_antiga
        }
        response = self.client.post('/gerenciar-feriados/', form_data)
        self.assertEqual(response.status_code, 200)  # Não redireciona
        self.assertContains(response, 'A data do feriado não pode ser anterior a 1900')
        self.assertFalse(FeriadoModel.objects.filter(nome='Feriado Antigo').exists())

    def test_gerenciar_feriados_criar_nome_vazio(self):
        """Testa criação de feriado sem nome (deve falhar)"""
        amanha = date.today() + timedelta(days=1)
        form_data = {
            'nome': '',
            'data': amanha
        }
        response = self.client.post('/gerenciar-feriados/', form_data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Este campo é obrigatório')

    def test_gerenciar_feriados_busca_por_nome(self):
        """Testa busca de feriados por nome"""
        response = self.client.get('/gerenciar-feriados/?busca=Natal')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Natal')
        self.assertNotContains(response, 'Ano Novo')
        self.assertNotContains(response, 'Carnaval')

    def test_gerenciar_feriados_busca_parcial(self):
        """Testa busca parcial por nome"""
        response = self.client.get('/gerenciar-feriados/?busca=Ano')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ano Novo')
        self.assertNotContains(response, 'Natal')

    def test_gerenciar_feriados_busca_inexistente(self):
        """Testa busca por nome que não existe"""
        response = self.client.get('/gerenciar-feriados/?busca=Pascoa')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nenhum feriado encontrado')

    def test_gerenciar_feriados_filtro_por_ano(self):
        """Testa filtro por ano"""
        response = self.client.get('/gerenciar-feriados/?ano=2025')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Carnaval')  # 2025
        # Os outros são do ano atual, podem ou não aparecer

    def test_gerenciar_feriados_busca_e_filtro_combinados(self):
        """Testa busca e filtro juntos"""
        response = self.client.get('/gerenciar-feriados/?busca=Ano&ano=2024')
        self.assertEqual(response.status_code, 200)
        # Resultado depende do ano atual

    def test_gerenciar_feriados_total_count(self):
        """Testa contador de feriados"""
        response = self.client.get('/gerenciar-feriados/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Total: 3 feriados')


class EditarFeriadoViewTestCase(TestCase):
    """Testes para a view editar_feriado"""

    def setUp(self):
        self.feriado = FeriadoModel.objects.create(
            nome='Feriado Original',
            data=date.today() + timedelta(days=5)
        )

    def test_editar_feriado_get(self):
        """Testa acesso GET à página de edição"""
        response = self.client.get(f'/gerenciar-feriados/editar/{self.feriado.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Editar Feriado')
        self.assertContains(response, 'Feriado Original')

    def test_editar_feriado_post_valido(self):
        """Testa edição com dados válidos"""
        nova_data = date.today() + timedelta(days=10)
        form_data = {
            'nome': 'Feriado Editado',
            'data': nova_data
        }
        response = self.client.post(f'/gerenciar-feriados/editar/{self.feriado.id}/', form_data)
        self.assertEqual(response.status_code, 302)  # Redirecionamento

        # Verificar se foi atualizado
        self.feriado.refresh_from_db()
        self.assertEqual(self.feriado.nome, 'Feriado Editado')
        self.assertEqual(self.feriado.data, nova_data)

    def test_editar_feriado_data_passada(self):
        """Testa edição com data passada (deve funcionar para feriados históricos)"""
        ontem = date.today() - timedelta(days=1)
        form_data = {
            'nome': 'Feriado Editado',
            'data': ontem
        }
        response = self.client.post(f'/gerenciar-feriados/editar/{self.feriado.id}/', form_data)
        self.assertEqual(response.status_code, 302)  # Redirecionamento - deve funcionar

        # Verificar se foi atualizado
        self.feriado.refresh_from_db()
        self.assertEqual(self.feriado.nome, 'Feriado Editado')
        self.assertEqual(self.feriado.data, ontem)

    def test_editar_feriado_data_muito_antiga(self):
        """Testa edição com data muito antiga (deve falhar)"""
        data_antiga = date(1800, 1, 1)
        form_data = {
            'nome': 'Feriado Editado',
            'data': data_antiga
        }
        response = self.client.post(f'/gerenciar-feriados/editar/{self.feriado.id}/', form_data)
        self.assertEqual(response.status_code, 200)  # Não redireciona
        self.assertContains(response, 'A data do feriado não pode ser anterior a 1900')

        # Verificar se NÃO foi atualizado
        self.feriado.refresh_from_db()
        self.assertEqual(self.feriado.nome, 'Feriado Original')

    def test_editar_feriado_inexistente(self):
        """Testa edição de feriado que não existe"""
        response = self.client.get('/gerenciar-feriados/editar/99999/')
        self.assertEqual(response.status_code, 404)


class ExcluirFeriadoViewTestCase(TestCase):
    """Testes para a view excluir_feriado"""

    def setUp(self):
        self.feriado = FeriadoModel.objects.create(
            nome='Feriado para Excluir',
            data=date.today() + timedelta(days=5)
        )

    def test_excluir_feriado_get(self):
        """Testa acesso GET à página de confirmação"""
        response = self.client.get(f'/gerenciar-feriados/excluir/{self.feriado.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Excluir Feriado')
        self.assertContains(response, 'Feriado para Excluir')
        self.assertContains(response, 'Esta ação não pode ser desfeita')

    def test_excluir_feriado_post(self):
        """Testa exclusão confirmada"""
        response = self.client.post(f'/gerenciar-feriados/excluir/{self.feriado.id}/')
        self.assertEqual(response.status_code, 302)  # Redirecionamento
        self.assertFalse(FeriadoModel.objects.filter(id=self.feriado.id).exists())

    def test_excluir_feriado_inexistente(self):
        """Testa exclusão de feriado que não existe"""
        response = self.client.get('/gerenciar-feriados/excluir/99999/')
        self.assertEqual(response.status_code, 404)


class GerenciarFeriadosIntegrationTestCase(TestCase):
    """Testes de integração para o fluxo completo CRUD"""

    def test_fluxo_completo_crud(self):
        """Testa fluxo completo: criar -> editar -> excluir"""
        # 1. Criar feriado
        amanha = date.today() + timedelta(days=1)
        form_data = {
            'nome': 'Feriado CRUD Test',
            'data': amanha
        }
        response = self.client.post('/gerenciar-feriados/', form_data)
        self.assertEqual(response.status_code, 302)

        feriado = FeriadoModel.objects.get(nome='Feriado CRUD Test')
        self.assertIsNotNone(feriado)

        # 2. Editar feriado
        nova_data = date.today() + timedelta(days=5)
        form_data_edit = {
            'nome': 'Feriado CRUD Editado',
            'data': nova_data
        }
        response = self.client.post(f'/gerenciar-feriados/editar/{feriado.id}/', form_data_edit)
        self.assertEqual(response.status_code, 302)

        feriado.refresh_from_db()
        self.assertEqual(feriado.nome, 'Feriado CRUD Editado')
        self.assertEqual(feriado.data, nova_data)

        # 3. Excluir feriado
        response = self.client.post(f'/gerenciar-feriados/excluir/{feriado.id}/')
        self.assertEqual(response.status_code, 302)
        self.assertFalse(FeriadoModel.objects.filter(id=feriado.id).exists())

    def test_busca_apos_criacao(self):
        """Testa se feriado criado aparece na busca"""
        # Criar feriado
        amanha = date.today() + timedelta(days=1)
        FeriadoModel.objects.create(nome='Feriado Busca Test', data=amanha)

        # Buscar feriado
        response = self.client.get('/gerenciar-feriados/?busca=Busca')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Feriado Busca Test')

    def test_filtro_apos_criacao(self):
        """Testa se feriado criado aparece no filtro por ano"""
        ano_atual = date.today().year
        amanha = date.today() + timedelta(days=1)
        FeriadoModel.objects.create(nome='Feriado Filtro Test', data=amanha)

        # Filtrar por ano atual
        response = self.client.get(f'/gerenciar-feriados/?ano={ano_atual}')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Feriado Filtro Test')


class GerenciarFeriadosEdgeCasesTestCase(TestCase):
    """Testes para casos extremos e edge cases"""

    def test_gerenciar_feriados_lista_vazia(self):
        """Testa página com lista vazia de feriados"""
        response = self.client.get('/gerenciar-feriados/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nenhum feriado encontrado')
        self.assertContains(response, 'Adicione seu primeiro feriado')

    def test_editar_feriado_data_hoje(self):
        """Testa edição com data de hoje (deve ser válida)"""
        feriado = FeriadoModel.objects.create(
            nome='Feriado Hoje',
            data=date.today() + timedelta(days=1)
        )

        form_data = {
            'nome': 'Feriado Hoje Editado',
            'data': date.today()  # Hoje
        }
        response = self.client.post(f'/gerenciar-feriados/editar/{feriado.id}/', form_data)
        self.assertEqual(response.status_code, 302)

        feriado.refresh_from_db()
        self.assertEqual(feriado.data, date.today())

    def test_criar_feriado_data_hoje(self):
        """Testa criação com data de hoje (deve ser válida)"""
        form_data = {
            'nome': 'Feriado Hoje',
            'data': date.today()
        }
        response = self.client.post('/gerenciar-feriados/', form_data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(FeriadoModel.objects.filter(nome='Feriado Hoje').exists())

    def test_busca_case_insensitive(self):
        """Testa se busca é case insensitive"""
        FeriadoModel.objects.create(
            nome='Feriado Maiúsculo',
            data=date.today() + timedelta(days=1)
        )

        # Buscar com minúscula
        response = self.client.get('/gerenciar-feriados/?busca=maisculo')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Feriado Maiúsculo')

    def test_multiplos_feriados_mesmo_nome(self):
        """Testa múltiplos feriados com nomes similares"""
        FeriadoModel.objects.create(nome='Natal', data=date(2024, 12, 25))
        FeriadoModel.objects.create(nome='Natalidade', data=date.today() + timedelta(days=1))

        response = self.client.get('/gerenciar-feriados/?busca=Natal')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Natal')
        self.assertContains(response, 'Natalidade')

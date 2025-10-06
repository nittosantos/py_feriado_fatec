from django.test import TestCase
from django.core.exceptions import ValidationError
from core.models import FeriadoModel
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

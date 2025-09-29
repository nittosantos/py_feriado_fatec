from django.test import TestCase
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

        # 2. Cria um feriado para HOJE
        FeriadoModel.objects.create(
            nome='Feriado de Hoje',
            dia=hoje.day,
            mes=hoje.month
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
            dia=ontem.day,
            mes=ontem.month
        )

        # 3. Testa - sempre vai falhar porque o feriado é de ontem, não hoje
        resp = self.client.get('/')
        self.assertContains(resp, 'Não é feriado')
        self.assertNotContains(resp, 'É FERIADO!')
        self.assertNotContains(resp, 'Feriado de Ontem')

class FeriadoModelTestCase(TestCase):
    """Testes para o modelo FeriadoModel"""

    def setUp(self):
        self.feriado = FeriadoModel.objects.create(nome='Natal', dia=25, mes=12)

    def test_feriado_criado(self):
        """Testa se o feriado foi criado corretamente"""
        self.assertTrue(FeriadoModel.objects.exists())
        self.assertEqual(FeriadoModel.objects.count(), 1)

    def test_dados_feriado(self):
        """Testa se os dados do feriado estão corretos"""
        f = FeriadoModel.objects.first()
        self.assertEqual(f.nome, 'Natal')
        self.assertEqual(f.dia, 25)
        self.assertEqual(f.mes, 12)

    def test_str_representation(self):
        """Testa a representação string do modelo"""
        self.assertEqual(str(self.feriado), 'Natal - 25/12')

    def test_ordering(self):
        """Testa se a ordenação está funcionando (mês, dia)"""
        FeriadoModel.objects.create(nome='Ano Novo', dia=1, mes=1)
        FeriadoModel.objects.create(nome='Carnaval', dia=12, mes=2)

        feriados = list(FeriadoModel.objects.all())
        self.assertEqual(feriados[0].nome, 'Ano Novo')  # Janeiro
        self.assertEqual(feriados[1].nome, 'Carnaval')  # Fevereiro
        self.assertEqual(feriados[2].nome, 'Natal')     # Dezembro

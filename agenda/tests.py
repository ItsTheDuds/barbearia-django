from datetime import timedelta

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Agendamento, Horario


class AgendaTests(TestCase):
    """Exercita os modelos e os dois perfis em um banco temporário."""

    @classmethod
    def setUpTestData(cls):
        cls.barbeiro = User.objects.create_superuser("leo", password="teste-local")
        cls.ana = User.objects.create_user("ana")
        cls.bia = User.objects.create_user("bia")
        cls.amanha = (timezone.localtime() + timedelta(days=1)).replace(
            hour=10, minute=0, second=0, microsecond=0
        )
        cls.vaga = Horario.objects.create(inicio=cls.amanha)

    def reservar(self):
        return Agendamento.objects.create(
            cliente=self.ana, horario=self.vaga, servico="corte"
        )

    def test_validacao_de_horario(self):
        for data in [
            self.amanha - timedelta(days=2),
            self.amanha.replace(minute=15),
            self.amanha,
        ]:
            with self.assertRaises(ValidationError):
                Horario(inicio=data).full_clean()

    def test_banco_impede_reserva_dupla(self):
        self.assertIn("Corte de cabelo", str(self.reservar()))
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.reservar()

    def test_visitante_precisa_entrar(self):
        self.assertRedirects(self.client.get("/"), "/entrar/?next=/")

    def test_cadastro_login_e_saida(self):
        senha = "Exemplo-3927-Central"
        self.client.post(
            "/cadastro/", {"username": "rui", "password1": senha, "password2": senha}
        )
        self.assertFalse(User.objects.get(username="rui").is_staff)
        resposta = self.client.post(
            "/entrar/", {"username": "rui", "password": senha}, follow=True
        )
        self.assertContains(resposta, "Horários disponíveis")
        self.assertRedirects(self.client.post("/sair/"), "/entrar/")

    def test_crud_do_barbeiro(self):
        self.client.force_login(self.barbeiro)
        self.assertContains(self.client.get("/"), "Minha agenda")
        self.assertEqual(self.client.get("/admin/").status_code, 200)
        data = self.amanha.replace(hour=11)
        self.client.post(
            "/horarios/novo/", {"data": data.strftime("%d/%m/%Y"), "hora": "11:00"}
        )
        vaga = Horario.objects.get(inicio=data)
        self.client.post(
            reverse("editar_horario", args=[vaga.pk]),
            {"data": data.strftime("%d/%m/%Y"), "hora": "12:30"},
        )
        vaga.refresh_from_db()
        self.assertEqual(vaga.inicio, data.replace(hour=12, minute=30))
        self.client.post(reverse("excluir_horario", args=[vaga.pk]))
        self.assertEqual(Horario.objects.count(), 1)

    def test_crud_do_cliente(self):
        self.client.force_login(self.ana)
        dados = {"horario": self.vaga.pk, "servico": "corte", "cliente": self.bia.pk}
        self.assertRedirects(self.client.post("/agendar/", dados), "/")
        reserva = Agendamento.objects.get()
        self.assertEqual(reserva.cliente, self.ana)
        self.assertContains(self.client.get("/"), "Corte de cabelo")
        outra = Horario.objects.create(inicio=self.amanha.replace(hour=14))
        self.client.post(
            reverse("editar", args=[reserva.pk]),
            {"horario": outra.pk, "servico": "barba"},
        )
        reserva.refresh_from_db()
        self.assertEqual(reserva.horario, outra)
        self.assertEqual(reserva.servico, "barba")
        url = reverse("cancelar", args=[reserva.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url)
        self.assertFalse(Agendamento.objects.exists())
        self.assertEqual(self.client.get("/").context["livres"].count(), 2)

    def test_isolamento_de_clientes(self):
        reserva = self.reservar()
        self.client.force_login(self.bia)
        self.assertContains(self.client.get("/"), "Sem vagas")
        for nome in ["editar", "cancelar"]:
            self.assertEqual(
                self.client.post(reverse(nome, args=[reserva.pk])).status_code, 404
            )
        self.assertEqual(self.client.get("/horarios/novo/").status_code, 403)
        self.assertEqual(
            self.client.post(
                "/agendar/", {"horario": self.vaga.pk, "servico": "barba"}
            ).status_code,
            200,
        )
        self.assertEqual(Agendamento.objects.count(), 1)

    def test_barbeiro_nao_muda_vaga_ocupada(self):
        self.reservar()
        self.client.force_login(self.barbeiro)
        self.assertContains(self.client.get("/"), "ana")
        for nome in ["editar_horario", "excluir_horario"]:
            self.assertEqual(
                self.client.post(reverse(nome, args=[self.vaga.pk])).status_code, 404
            )

    def test_dados_invalidos(self):
        self.client.force_login(self.ana)
        resposta = self.client.post("/agendar/", {"horario": "abc", "servico": "outro"})
        self.assertTrue(resposta.context["form"].errors)
        self.client.force_login(self.barbeiro)
        resposta = self.client.post(
            "/horarios/novo/", {"data": "ontem", "hora": "10:00"}
        )
        self.assertTrue(resposta.context["form"].errors)

    def test_csrf(self):
        navegador = Client(enforce_csrf_checks=True)
        navegador.force_login(self.ana)
        self.assertEqual(navegador.post("/agendar/").status_code, 403)

    def test_edicao_exibe_data_brasileira_e_meias_horas(self):
        self.client.force_login(self.barbeiro)
        resposta = self.client.get(reverse("editar_horario", args=[self.vaga.pk]))
        self.assertContains(resposta, self.amanha.strftime("%d/%m/%Y"))
        self.assertContains(resposta, 'value="10:00" selected')
        self.assertContains(resposta, 'value="15:30"')
        self.assertNotContains(resposta, 'value="15:31"')
        self.assertContains(resposta, "<option ", count=49)

    def test_bloqueia_minutos_invalidos_data_invertida_e_duplicidade(self):
        self.client.force_login(self.barbeiro)
        data = self.amanha.strftime("%d/%m/%Y")
        for dia, hora in [(data, "15:31"), ("12/20/2099", "15:30"), (data, "10:00")]:
            resposta = self.client.post("/horarios/novo/", {"data": dia, "hora": hora})
            self.assertTrue(resposta.context["form"].errors)
        self.assertEqual(Horario.objects.count(), 1)

    def test_conclusao_e_historico_por_cliente(self):
        reserva = self.reservar()
        Horario.objects.filter(pk=self.vaga.pk).update(
            inicio=self.amanha - timedelta(days=2)
        )
        url = reverse("concluir", args=[reserva.pk])
        self.client.force_login(self.ana)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.client.force_login(self.barbeiro)
        self.assertContains(self.client.get("/"), "Concluir atendimento")
        self.assertEqual(self.client.get(url).status_code, 405)
        resposta = self.client.post(url, follow=True)
        self.assertContains(resposta, "Atendimentos concluídos")
        self.assertNotContains(resposta, "Concluir atendimento")
        self.assertEqual(self.client.post(url).status_code, 404)
        self.client.force_login(self.ana)
        self.assertContains(self.client.get("/"), "Concluído")
        self.client.force_login(self.bia)
        self.assertNotContains(self.client.get("/"), "Concluído")

    def test_reserva_futura_nao_pode_ser_concluida(self):
        self.client.force_login(self.ana)
        self.assertContains(self.client.get("/agendar/"), "Confirmar agendamento")
        reserva = self.reservar()
        self.client.force_login(self.barbeiro)
        url = reverse("concluir", args=[reserva.pk])
        self.assertEqual(self.client.post(url).status_code, 404)
        reserva.refresh_from_db()
        self.assertFalse(reserva.concluido)

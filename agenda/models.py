from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Horario(models.Model):
    """Vaga que o único barbeiro oferece para um atendimento."""

    inicio = models.DateTimeField("data e hora", unique=True)

    class Meta:
        ordering = ["inicio"]
        verbose_name = "horário"

    def clean(self):
        """Aceita apenas vagas futuras de meia em meia hora."""
        if self.inicio:
            if self.inicio <= timezone.now():
                raise ValidationError("Escolha uma data e hora futuras.")
            if (
                self.inicio.minute not in (0, 30)
                or self.inicio.second
                or self.inicio.microsecond
            ):
                raise ValidationError(
                    "Escolha uma hora cheia ou meia hora, como 09:30."
                )
        if self.pk and hasattr(self, "reserva"):
            raise ValidationError("Um horário reservado não pode ser alterado.")

    def __str__(self):
        return timezone.localtime(self.inicio).strftime("%d/%m/%Y às %H:%M")


class Agendamento(models.Model):
    """Reserva de um horário por um cliente."""

    concluido = models.BooleanField("concluído", default=False, editable=False)
    SERVICOS = [("corte", "Corte de cabelo"), ("barba", "Barba")]
    cliente = models.ForeignKey(
        User, on_delete=models.PROTECT, limit_choices_to={"is_staff": False}
    )
    horario = models.OneToOneField(
        Horario,
        on_delete=models.PROTECT,
        related_name="reserva",
        verbose_name="horário",
    )
    servico = models.CharField("serviço", max_length=10, choices=SERVICOS)

    class Meta:
        ordering = ["horario__inicio"]

    def clean(self):
        """Impede reservar vagas passadas, inclusive pelo admin."""
        if (
            self.horario_id
            and Horario.objects.filter(
                pk=self.horario_id, inicio__lte=timezone.now()
            ).exists()
        ):
            raise ValidationError("Este horário já passou.")

    def __str__(self):
        return f"{self.cliente} · {self.get_servico_display()} · {self.horario}"

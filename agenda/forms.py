from django import forms
from django.db.models import Q
from django.utils import timezone

from .models import Agendamento, Horario


class HorarioForm(forms.ModelForm):
    """Usa o seletor de data e hora do navegador."""

    class Meta:
        model = Horario
        fields = ["inicio"]
        widgets = {
            "inicio": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local", "step": 1800}
            )
        }
        help_texts = {
            "inicio": "Use minutos 00 ou 30. Cada atendimento dura 30 minutos."
        }


class AgendamentoForm(forms.ModelForm):
    """Oferece vagas livres e, na edição, a vaga atual do cliente."""

    class Meta:
        model = Agendamento
        fields = ["servico", "horario"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        vagas = Horario.objects.filter(inicio__gt=timezone.now())
        self.fields["horario"].queryset = vagas.filter(
            Q(reserva__isnull=True) | Q(pk=self.instance.horario_id)
        )

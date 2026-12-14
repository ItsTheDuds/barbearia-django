from datetime import datetime, time

from django import forms
from django.db.models import Q
from django.utils import timezone

from .models import Agendamento, Horario


class HorarioForm(forms.ModelForm):
    """Mostra data e hora separadas e salva um único início."""

    data = forms.DateField(
        label="Data (DD/MM/AAAA)",
        input_formats=["%d/%m/%Y"],
        widget=forms.DateInput(format="%d/%m/%Y", attrs={"placeholder": "DD/MM/AAAA"}),
    )
    horas = [f"{hora:02d}:{minuto:02d}" for hora in range(24) for minuto in (0, 30)]
    hora = forms.ChoiceField(
        label="Horário",
        choices=[("", "Selecione o horário")] + [(h, h) for h in horas],
        help_text="Cada atendimento dura 30 minutos.",
    )

    class Meta:
        model = Horario
        fields = ["data", "hora"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            inicio = timezone.localtime(self.instance.inicio)
            self.initial["data"] = inicio.date()
            self.initial["hora"] = inicio.strftime("%H:%M")

    def clean(self):
        """Combina os campos no fuso local e evita repetir uma vaga."""
        dados = super().clean()
        if dados.get("data") and dados.get("hora"):
            local = datetime.combine(dados["data"], time.fromisoformat(dados["hora"]))
            inicio = timezone.make_aware(local)
            if (
                Horario.objects.filter(inicio=inicio)
                .exclude(pk=self.instance.pk)
                .exists()
            ):
                raise forms.ValidationError("Esse horário já existe.")
            self.instance.inicio = inicio
        return dados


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

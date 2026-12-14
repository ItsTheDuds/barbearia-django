from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import IntegrityError, transaction
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import AgendamentoForm, HorarioForm
from .models import Agendamento, Horario


def cadastro(request):
    """Cria uma conta comum com as regras de senha do Django."""
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Conta criada. Entre para agendar.")
        return redirect("login")
    return render(request, "form.html", {"form": form, "titulo": "Criar conta"})


@login_required
def inicio(request):
    """Mostra a agenda do barbeiro ou as reservas do cliente conectado."""
    agora = timezone.now()
    vagas = Horario.objects.filter(inicio__gt=agora)
    anteriores = (
        Agendamento.objects.filter(horario__inicio__lte=agora)
        .select_related("horario", "cliente")
        .order_by("-horario__inicio")
    )
    if request.user.is_staff:
        return render(
            request,
            "barbeiro.html",
            {
                "horarios": vagas.select_related("reserva__cliente"),
                "pendentes": anteriores.filter(concluido=False),
                "historico": anteriores.filter(concluido=True),
            },
        )
    reservas = Agendamento.objects.filter(
        cliente=request.user, horario__inicio__gt=timezone.now()
    ).select_related("horario")
    return render(
        request,
        "cliente.html",
        {
            "reservas": reservas,
            "livres": vagas.filter(reserva__isnull=True),
            "historico": anteriores.filter(cliente=request.user, concluido=True),
        },
    )


@login_required
def horario(request, pk=None):
    """Cadastra uma vaga ou altera uma vaga ainda livre."""
    if not request.user.is_staff:
        return HttpResponseForbidden("Área do barbeiro.")
    vaga = None
    if pk is not None:
        vaga = get_object_or_404(
            Horario, pk=pk, reserva__isnull=True, inicio__gt=timezone.now()
        )
    form = HorarioForm(
        request.POST if request.method == "POST" else None, instance=vaga
    )
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            form.add_error(None, "Esse horário já existe.")
        else:
            messages.success(request, "Horário salvo.")
            return redirect("inicio")
    titulo = "Editar horário" if vaga else "Abrir horário"
    return render(request, "form.html", {"form": form, "titulo": titulo})


@login_required
@require_POST
def excluir_horario(request, pk):
    """Remove somente uma vaga livre e futura."""
    if not request.user.is_staff:
        return HttpResponseForbidden("Área do barbeiro.")
    vaga = get_object_or_404(
        Horario, pk=pk, reserva__isnull=True, inicio__gt=timezone.now()
    )
    vaga.delete()
    messages.success(request, "Horário excluído.")
    return redirect("inicio")


@login_required
def agendar(request, pk=None):
    """O cliente vem da sessão e nunca de um campo enviado pelo navegador."""
    if request.user.is_staff:
        return HttpResponseForbidden("Área do cliente.")
    reserva = None
    if pk is not None:
        reserva = get_object_or_404(
            Agendamento, pk=pk, cliente=request.user, horario__inicio__gt=timezone.now()
        )
    if request.method == "POST":
        form = AgendamentoForm(request.POST, instance=reserva)
        if form.is_valid():
            form.instance.cliente = request.user
            try:
                with transaction.atomic():
                    form.save()
            except IntegrityError:
                form.add_error(None, "Vaga indisponível. Escolha outro horário.")
            else:
                messages.success(request, "Agendamento confirmado.")
                return redirect("inicio")
    else:
        form = AgendamentoForm(
            instance=reserva,
            initial={"horario": request.GET.get("vaga")} if not reserva else {},
        )
    titulo = "Editar agendamento" if reserva else "Agendar serviço"
    botao = "Salvar alterações" if reserva else "Confirmar agendamento"
    return render(
        request, "form.html", {"form": form, "titulo": titulo, "botao": botao}
    )


@login_required
@require_POST
def cancelar(request, pk):
    """Ao apagar a reserva, a vaga fica disponível outra vez."""
    reserva = get_object_or_404(
        Agendamento, pk=pk, cliente=request.user, horario__inicio__gt=timezone.now()
    )
    reserva.delete()
    messages.success(request, "Agendamento cancelado.")
    return redirect("inicio")


@login_required
@require_POST
def concluir(request, pk):
    """Permite ao barbeiro finalizar uma reserva a partir do horário marcado."""
    if not request.user.is_staff:
        return HttpResponseForbidden("Área do barbeiro.")
    reserva = get_object_or_404(
        Agendamento, pk=pk, concluido=False, horario__inicio__lte=timezone.now()
    )
    reserva.concluido = True
    reserva.save(update_fields=["concluido"])
    messages.success(request, "Atendimento concluído.")
    return redirect("inicio")

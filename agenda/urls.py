from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views

urlpatterns = [
    path("reservas/<int:pk>/concluir/", views.concluir, name="concluir"),
    path("", views.inicio, name="inicio"),
    path("entrar/", LoginView.as_view(template_name="login.html"), name="login"),
    path("sair/", LogoutView.as_view(), name="logout"),
    path("cadastro/", views.cadastro, name="cadastro"),
    path("horarios/novo/", views.horario, name="novo_horario"),
    path("horarios/<int:pk>/editar/", views.horario, name="editar_horario"),
    path("horarios/<int:pk>/excluir/", views.excluir_horario, name="excluir_horario"),
    path("agendar/", views.agendar, name="agendar"),
    path("reservas/<int:pk>/editar/", views.agendar, name="editar"),
    path("reservas/<int:pk>/cancelar/", views.cancelar, name="cancelar"),
]

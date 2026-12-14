from django.contrib import admin

from .models import Agendamento, Horario

admin.site.register(Horario)
admin.site.register(Agendamento)

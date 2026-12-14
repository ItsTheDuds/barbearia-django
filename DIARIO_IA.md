# Diário de uso de IA

A IA gerou código, testes e documentação a partir dos requisitos e ajustes solicitados.

| Etapa | Pedido resumido | Resultado | Decisão do estudante |
| --- | --- | --- | --- |
| Agenda · `models.py` | Organizar as vagas e reservas da barbearia. | Cada horário aceita uma única reserva. | Mantive a separação entre horário e agendamento para saber quais vagas estão livres e quais já foram ocupadas. O horário indica quando o barbeiro pode atender, e o agendamento confirma a reserva do cliente. |
| Data e hora · `forms.py` | Mostrar dia, mês e ano e oferecer horários de meia em meia hora. | O formulário exibe a data em DD/MM/AAAA e só aceita minutos 00 ou 30. | Pedi o formato DD/MM/AAAA porque é o que usamos no Brasil. Escolhi intervalos de 30 minutos para facilitar a visualização do início e da duração de cada atendimento pelo barbeiro. |
| Conclusão · `views.py` | Permitir concluir o atendimento. | O barbeiro marca o serviço como concluído e a reserva fica no histórico. | Preferi liberar a conclusão só a partir do horário marcado. Assim, o barbeiro consegue separar os próximos atendimentos dos que já realizou e manter a agenda organizada. |

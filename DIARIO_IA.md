# Diário de bordo de uso de IA

O desafio exige ao menos três interações reais. Há três registradas até aqui. Preencha a decisão pessoal depois de revisar o código e executar os testes.

## 1. Planejamento e implementação da agenda

**Pedido enviado** (sem o marcador da integração GitHub)

> utilizando as regras desse desafio final de conclusão da UC do senai, faremos um projeto em django sobre uma barbearia. quero que o projeto seja o mais simples possivel, tanto em front quanto em backend para a apresentacao. Tambem quero documentado corretamente e utilizando o sistema do proprio github do readme quero que mostre o modelamento do banco de dados e explique cada parte do projeto. Quero que utilize o proprio login do django, junto de seu admin. Quero o maximo de clareza possivel para explicar.
>
> Sobre o projeto, vai ser so de agendamento de uma barbearia, vamos criar o repositorio e faze-lo funcionar. Vai ter a parte do cliente e do barbeiro, com seus respectivos servicos
>
> Cliente vai marcar o corte baseado no horario disponivel que o barbeiro deixar

**Resposta resumida** — A IA gerou a implementação, os testes e a documentação. Propôs uma agenda única, vagas de 30 minutos, dois serviços fixos, login nativo e relação um para um entre vaga e reserva.

**Ponto para avaliar** — A agenda única simplifica a demonstração, mas todos os usuários de equipe compartilham os mesmos horários. Verifique se esse limite atende ao tema.

**Minha decisão e justificativa** — A preencher pelo estudante.

## 2. Formulário do barbeiro em agenda/forms.py

**Pedido enviado**

> tem como colocar dia mes ano? e so dar a opcao de escolher de meia em meia hora?

**Resposta resumida** — A IA separou a data em DD/MM/AAAA e a lista de horários em intervalos de 30 minutos. O formulário combina os dois valores antes de salvar no campo inicio. Testes verificam a edição e a rejeição de minutos inválidos.

**Ponto para avaliar** — O navegador da captura exibia mês antes do dia e permitia digitar 15:31. Compare o campo anterior com a lista e explique por que a validação no servidor continua importante.

**Minha decisão e justificativa** — A preencher pelo estudante.

## 3. Conclusão do atendimento em models.py e views.py

**Pedido enviado**

> e para concluir o agendamento?

**Resposta resumida** — A IA diferenciou a confirmação da reserva pelo cliente da conclusão do serviço pelo barbeiro. Criou o campo concluido, uma ação POST e o histórico por perfil.

**Ponto para avaliar** — Compare concluir com cancelar. Por que guardar o registro depois do atendimento? Como a aplicação impede que um cliente conclua uma reserva ou veja o histórico de outra pessoa?

**Minha decisão e justificativa** — A preencher pelo estudante.

# Barbearia Central

Agenda de uma barbearia com um profissional. O barbeiro abre horários de 30 minutos. O cliente escolhe uma vaga e um serviço, corte de cabelo ou barba. A vaga sai da lista assim que a reserva é salva.

**SENAI Aparecida de Goiânia · Programação de Aplicativos · N3**

| Identificação | Dados |
| --- | --- |
| Estudante | Eduardo dos Santos Martins |
| Curso | Técnico em Desenvolvimento de Sistemas |
| Data de entrega | 14/12/2026 |

[Instalação](#como-executar) · [Banco de dados](#banco-de-dados) · [Conclusão do atendimento](#como-concluir-um-atendimento) · [Testes](#testes-e-checklist) · [Roteiro da defesa](#roteiro-da-defesa) · [Diário de IA](DIARIO_IA.md)

## Como executar

O projeto usa Python 3.12, Django 5.2, SQLite e Bootstrap 5. O CSS está incluído no repositório para a demonstração funcionar offline após a instalação.

### Obter o projeto

Com o Git instalado, execute em um terminal

```bash
git clone https://github.com/ItsTheDuds/barbearia-django.git
cd barbearia-django
```

Também é possível [baixar o ZIP](https://github.com/ItsTheDuds/barbearia-django/archive/refs/heads/main.zip), extrair e abrir o terminal na pasta que contém `manage.py`. Escolha abaixo os comandos do seu sistema.

### Windows com PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

### Linux ou macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### Primeiro acesso

1. O ambiente virtual isola as bibliotecas. O comando `migrate` cria as tabelas no arquivo local `db.sqlite3`.
2. Em `createsuperuser`, escolha o nome e a senha do barbeiro. A senha fica invisível durante a digitação. Guarde-a fora do repositório.
3. Abra [a agenda](http://127.0.0.1:8000/) e entre com o superusuário. Para abrir ou editar uma vaga, digite a data em `DD/MM/AAAA` e selecione o horário em formato de 24 horas. A lista vai de 00:00 a 23:30 em intervalos de 30 minutos. Crie uma vaga futura antes de testar como cliente.
4. Em uma janela anônima, abra [o cadastro](http://127.0.0.1:8000/cadastro/) e crie uma conta de cliente. Entre e escolha uma vaga.
5. Use [o Django Admin](http://127.0.0.1:8000/admin/) com o superusuário para conferir os dados.

Para parar, pressione **Ctrl+C**. Nas próximas vezes, execute apenas a linha de `runserver` usando o mesmo ambiente virtual. O banco continua salvo. Para atualizar uma cópia clonada, pare o servidor, execute `git pull --ff-only origin main`, repita os comandos de instalação das dependências e de migração e reinicie o servidor.

> Projeto local de demonstração com DEBUG ativo. A chave de sessão é gerada em `.chave` no primeiro uso. Banco, chave e ambiente virtual ficam fora do Git. O superusuário tem acesso total ao admin e deve ficar com o responsável pela demonstração.

## Banco de dados

O GitHub renderiza o diagrama Mermaid abaixo. Ele mostra as tabelas da agenda e os campos relevantes do usuário nativo do Django.

```mermaid
erDiagram
    auth_user ||--o{ agenda_agendamento : realiza
    agenda_horario ||--o| agenda_agendamento : recebe
    auth_user {
        int id PK
        string username UK
        string password
        boolean is_staff
    }
    agenda_horario {
        int id PK
        datetime inicio UK
    }
    agenda_agendamento {
        int id PK
        int cliente_id FK
        int horario_id FK, UK
        string servico
        boolean concluido
    }
```

**PK** identifica uma linha. **FK** aponta para uma linha de outra tabela. **UK** impede repetição.

| Modelo | Papel na agenda | Regra |
| --- | --- | --- |
| User | Guarda a conta e o hash da senha | O cadastro público cria um cliente. A aplicação usa `is_staff` para identificar o profissional. |
| Horario | Representa a vaga aberta pelo barbeiro | `inicio` é único. Só aceita horários futuros com minutos 00 ou 30. |
| Agendamento | Liga um cliente, um horário e um serviço | `ForeignKey` permite várias reservas por cliente. `OneToOneField` limita cada vaga a uma reserva. |

**Exemplo.** Amanhã às 10h existe a vaga 7. Ana agenda corte. O Django grava uma reserva com o identificador de Ana, `horario_id=7` e `servico="corte"`. A consulta `reserva__isnull=True` passa a excluir a vaga 7. Se Ana cancelar, somente o agendamento é removido e a vaga volta à lista.

- `PROTECT` bloqueia a exclusão do horário ou do usuário enquanto existir uma reserva vinculada.
- `choices` define os dois serviços diretamente no código. Ambos ocupam uma vaga. A agenda usa o fuso de Brasília.
- `__str__` define o texto mostrado nas listas do admin e no seletor de horários.
- O painel separa horários futuros e atendimentos concluídos. O barbeiro também vê reservas passadas pendentes. Cancelamentos apagam a reserva, sem histórico de cancelamento.
- Há uma agenda única compartilhada pelas contas de equipe. Para vários barbeiros independentes seria preciso associar cada vaga ao profissional e tornar único o par profissional e início.

## Como o Django monta a página

Ao abrir a página inicial, o Django procura a rota em `config/urls.py`, encontra `inicio` em `agenda/urls.py` e chama a função correspondente em `views.py`. A função consulta os modelos pelo ORM e entrega os resultados ao template do perfil conectado.

| Arquivo | O que explicar |
| --- | --- |
| [manage.py](manage.py) e [requirements.txt](requirements.txt) | Executam comandos do Django e especificam a dependência do projeto. |
| [config/settings.py](config/settings.py) | Ativa o app, autenticação, idioma, SQLite e redirecionamentos. |
| [config/urls.py](config/urls.py) e [agenda/urls.py](agenda/urls.py) | Ligam URLs às views, incluindo LoginView e LogoutView nativas. |
| [agenda/models.py](agenda/models.py) | **Model** define campos, relações e validação em clean(). |
| [agenda/migrations](agenda/migrations) | Guarda as instruções versionadas para criar as tabelas. |
| [agenda/views.py](agenda/views.py) | **View** verifica o usuário, consulta o banco, salva dados e envia mensagens. |
| [agenda/forms.py](agenda/forms.py) | ModelForm valida os campos. Na edição, Q combina as vagas livres com a vaga atual. |
| [agenda/templates](agenda/templates) | **Template** gera HTML. base.html contém navegação e mensagens. login.html, form.html, cliente.html e barbeiro.html preenchem o bloco de conteúdo. Os dois painéis incluem historico.html. |
| [agenda/static](agenda/static) | Bootstrap 5.3.3 com licença MIT e estilo.css para ajustes locais. |
| [agenda/admin.py](agenda/admin.py) | Registra os dois modelos no painel administrativo nativo. |
| [agenda/tests.py](agenda/tests.py) | TestCase simula requisições e verifica o banco temporário. |

## CRUD e permissões

CRUD reúne as quatro operações básicas sobre os dados. O perfil conectado define o que pode ser feito na página inicial.

| Ação | Barbeiro | Cliente |
| --- | --- | --- |
| Criar | Abre uma vaga em /horarios/novo/ | Escolhe o serviço e a vaga em /agendar/ |
| Listar | Vê horários livres e ocupados em / | Vê suas reservas e as vagas livres em / |
| Editar | Altera uma vaga livre | Troca o serviço ou remarca sua reserva |
| Excluir | Apaga uma vaga livre | Cancela sua reserva e libera a vaga |

**Por que o cliente não consegue reservar para outra pessoa?** A view usa `request.user`, obtido da sessão. O formulário aceita apenas serviço e horário. A edição e o cancelamento procuram a reserva pelo identificador e pelo dono com `get_object_or_404`.

**O que acontece se duas pessoas abrirem a mesma vaga?** O formulário verifica a disponibilidade no envio. O banco também exige um horário único por reserva. Se um conflito de integridade ocorrer ao salvar, a transação é desfeita e a tela orienta o cliente a escolher outro horário.

**Como o formulário é protegido?** Toda operação que altera dados usa POST com `{% csrf_token %}`. O Django confere o token. As views protegidas exigem login. O servidor verifica as permissões mesmo se alguém digitar a URL manualmente.

## Como concluir um atendimento

1. O cliente escolhe a vaga e o serviço, clica em **Confirmar agendamento** e confere a reserva em **Meus agendamentos**.
2. A partir da hora marcada, o barbeiro atualiza a agenda. A reserva aparece em **Atendimentos pendentes**. Depois de realizar o serviço, ele clica em **Concluir atendimento**.
3. A função `concluir` verifica a permissão, o horário e o estado da reserva. Ela salva `concluido=True` e mantém o registro no banco. Ambos os perfis podem consultar **Atendimentos concluídos**. Cada cliente vê apenas os seus.

| O que aparece para o barbeiro | Como o sistema decide | Ação disponível na agenda |
| --- | --- | --- |
| Livre | A vaga é futura e ainda não tem reserva | Editar ou excluir a vaga |
| Reservado | Existe uma reserva e o horário ainda não chegou | Consultar cliente e serviço |
| Atendimentos pendentes | O horário chegou e a reserva ainda está aberta | Concluir atendimento |
| Atendimentos concluídos | O barbeiro registrou a conclusão | Consultar o histórico |

**Por que o botão ainda não aparece?** Uma reserva das 15h30 fica em **Próximos horários** até as 15h29. A partir das 15h30, no horário de Brasília, atualize a página do barbeiro. O botão aparece em **Atendimentos pendentes**, acima dos próximos horários.

Apenas a conclusão precisa de um campo próprio. O sistema identifica as outras situações pela hora atual e pela existência da reserva.

Ao atualizar uma instalação anterior, execute `python manage.py migrate` antes de iniciar o servidor. A migração 0002 mantém as reservas existentes como pendentes até o barbeiro concluir os atendimentos.

## Testes e checklist

No Windows, substitua `python` por `.\.venv\Scripts\python.exe` se o ambiente estiver desativado.

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

O primeiro comando verifica a configuração. O segundo procura mudanças sem migração. O terceiro executa 14 testes em um banco temporário. O resultado esperado é **OK**.

| Critério do desafio | Verificação | Evidência |
| --- | --- | --- |
| MVT e ORM | Sim | models.py, views.py, urls.py e templates/ |
| Modelos relacionados e representação legível | Sim | Horario e Agendamento em models.py |
| Herança, Bootstrap e rotas nomeadas | Sim | base.html, extends, block e url |
| POST, CSRF e validação | Sim | templates, forms.py e test_csrf |
| Busca segura e arquivos locais protegidos | Sim | views.py e [.gitignore](.gitignore) |
| Formatação e nomes | Sim | Quatro espaços, funções em snake_case e classes em PascalCase |
| Docstrings | Sim | Classes e funções principais em models.py, forms.py e views.py |
| TestCase | Sim | Testes de acesso, CRUD, dados inválidos, CSRF e duplicidade |
| Documentação | Sim | Instalação, diagrama e explicações neste README |

## Roteiro da defesa

1. **Problema.** “O barbeiro decide quando pode atender. O cliente só escolhe entre as vagas abertas.” Mostre o diagrama e explique a diferença entre vaga e reserva.
2. **Barbeiro.** Abra duas vagas amanhã, às 10h e 11h. Edite a segunda para 11h30. Tente cadastrar 10h de novo e mostre o erro.
3. **Cliente.** Em janela anônima, reserve corte às 10h. Atualize a janela do barbeiro e mostre o nome do cliente e a ausência dos botões de edição daquela vaga.
4. **Remarcação.** Troque para 11h30 e mostre que 10h voltou à lista. Confira a relação no admin. Cancele como cliente e exclua uma vaga livre como barbeiro.
5. **Conclusão.** Para mostrar o botão ao vivo, abra e reserve uma terceira vaga antes da apresentação. Escolha um horário que já tenha chegado no momento da defesa. Atualize o painel do barbeiro, clique em **Concluir atendimento** e mostre o histórico nos dois perfis.
6. **Código.** Abra `agendar` em [views.py](agenda/views.py), localize `request.user` e explique como a sessão identifica o cliente. Mostre a verificação de horário em `concluir`.

Se não houver uma reserva pendente, demonstre a regra com dois testes. O primeiro simula um horário passado e verifica o histórico. O segundo verifica que o servidor bloqueia a conclusão antecipada.

```bash
python manage.py test agenda.tests.AgendaTests.test_conclusao_e_historico_por_cliente agenda.tests.AgendaTests.test_reserva_futura_nao_pode_ser_concluida
```

## Uso de IA

O [diário de uso de IA](DIARIO_IA.md) reúne os pedidos resumidos, os resultados e as justificativas do estudante para as decisões tomadas.

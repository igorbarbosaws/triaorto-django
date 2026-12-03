# TriaOrto+ — Tela de Profissionais (Administrador) em Django

Atividade individual do **Projeto Integrador Saúde na Palma da Mão**, aplicação **TriaOrto+**.

| | |
|---|---|
| **Aluno** | Igor Barbosa |
| **Tela desenvolvida** | Profissionais (perfil Administrador) |
| **Framework** | Django 5 (Python) |
| **Banco de dados** | SQLite |

---

## Sumário

1. [Sobre o projeto](#1-sobre-o-projeto)
2. [Tela escolhida e funcionalidade](#2-tela-escolhida-e-funcionalidade)
3. [Integração com o banco de dados](#3-integração-com-o-banco-de-dados)
4. [Organização do código no Django](#4-organização-do-código-no-django)
5. [Rotas](#5-rotas)
6. [Como executar](#6-como-executar)
7. [Como testar a tela](#7-como-testar-a-tela)
8. [Capturas de tela](#8-capturas-de-tela)

---

## 1. Sobre o projeto

O **TriaOrto+** é uma aplicação de triagem e agendamento ortopédico. Ela conecta pacientes, profissionais
(ortopedistas) e clínicas. O sistema tem três perfis: **Paciente**, **Profissional** e **Administrador**.

Nesta atividade, o projeto foi organizado na estrutura do Django e eu implementei a tela de
**Profissionais** do perfil **Administrador**.

## 2. Tela escolhida e funcionalidade

Na tela **Profissionais**, o administrador gerencia os ortopedistas que atendem nas clínicas cadastradas.

| Funcionalidade | Descrição |
|---|---|
| **Listar** | Mostra os profissionais em cartões com iniciais, nome, especialidade, registro (CRM), clínica e status (Ativo/Inativo). |
| **Buscar** | Filtra enquanto o usuário digita, por nome, especialidade, registro ou clínica, sem diferenciar acentos. |
| **Cadastrar** | O formulário pede nome, CPF, conselho (CRM, CREFITO ou CRO), registro, especialidades, telefone, e-mail, clínicas vinculadas e status. |
| **Editar** | Usa o mesmo formulário, já preenchido com os dados salvos no banco. |
| **Ativar / Desativar** | Muda o status do profissional. Antes de desativar, a tela pede confirmação. |

**Validações do formulário:**
- O CPF precisa ser válido (dígitos verificadores) e não pode estar cadastrado para outro profissional.
- O e-mail precisa ser válido e único no sistema.
- O registro deve seguir o formato `12345-PE` (número e UF).
- O profissional precisa ter ao menos uma especialidade e uma clínica.
- O telefone é opcional. Se for preenchido, precisa estar completo.

## 3. Integração com o banco de dados

Os models seguem as tabelas usadas no back-end do PI:

| Model | Tabela | Principais campos |
|---|---|---|
| `Usuario` | `usuario` | nome, email, senha_hash, telefone, tipo_usuario |
| `Profissional` | `profissional` | usuario, cpf, conselho, registro_profissional, uf_registro, ativo |
| `Clinica` | `clinica` | nome, cidade, ativo |
| `Especialidade` | `especialidade` | nome, ativo |
| `ProfissionalClinica` | `profissional_clinica` | profissional, clinica, ativo |
| `ProfissionalEspecialidade` | `profissional_especialidade` | profissional, especialidade |

**Consultado no banco**
- A lista traz os profissionais com o nome do usuário, as especialidades e a clínica do vínculo ativo.
  Os dados relacionados são carregados com `select_related` e `prefetch_related`.
- O formulário lista as clínicas e especialidades cadastradas para seleção.

**Armazenado no banco**
- Ao cadastrar, tudo é gravado numa única transação (`transaction.atomic`):
  1. o `Usuario`, com tipo **PROFISSIONAL** e senha inicial igual ao CPF (somente números), salva com hash;
  2. o `Profissional`;
  3. os vínculos com as clínicas escolhidas;
  4. as especialidades escolhidas.

**Atualizado no banco**
- A edição atualiza os dados do usuário e do profissional e sincroniza clínicas e especialidades.
  Quando uma clínica é desmarcada, o vínculo é **desativado** em vez de apagado, para preservar o histórico.
- O botão Ativar/Desativar altera o campo `ativo` do profissional.

## 4. Organização do código no Django

```
triaorto-django/
├── manage.py
├── requirements.txt
├── triaorto/                         configuração do projeto
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── administrador/                    app do perfil Administrador
    ├── models.py                     models e tabelas
    ├── forms.py                      formulário e validações
    ├── views.py                      lógica das telas
    ├── urls.py                       rotas do app
    ├── utils.py                      máscaras, validação de CPF e busca sem acentos
    ├── admin.py                      registro no Django Admin
    ├── templatetags/triaorto.py      filtros de iniciais e cor do avatar
    ├── management/commands/
    │   └── popular_dados.py          comando para popular o banco
    ├── templates/administrador/
    │   ├── base.html                 layout e barra de navegação
    │   ├── inicio.html               painel do administrador
    │   ├── em_construcao.html
    │   └── profissionais/
    │       ├── lista.html            listagem, busca e desativação
    │       └── form.html             cadastro e edição
    └── static/administrador/css/
        └── style.css
```

## 5. Rotas

| Método | URL | View | Descrição |
|---|---|---|---|
| GET | `/` | `inicio` | Painel do administrador com totais e atalho para Profissionais |
| GET | `/profissionais/?q=termo` | `profissionais_lista` | Lista e busca |
| GET/POST | `/profissionais/novo/` | `profissional_criar` | Cadastro |
| GET/POST | `/profissionais/<id>/editar/` | `profissional_editar` | Edição |
| POST | `/profissionais/<id>/ativo/` | `profissional_alterar_ativo` | Ativar ou desativar |
| GET | `/django-admin/` | Django Admin | Conferência dos registros no banco |

**Navegação:** a tela é acessada pelo card **Profissionais** no painel inicial (`/`). A barra inferior
(Início, Clínicas, Notificações e Perfil) leva às outras áreas do administrador, que são desenvolvidas por
outros integrantes da equipe.

## 6. Como executar

**Pré-requisito:** Python 3.10 ou superior.

```bash
# 1. Clonar o repositório
git clone https://github.com/igorbarbosaws/triaorto-django.git
cd triaorto-django

# 2. Criar e ativar o ambiente virtual
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux / macOS

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Criar as tabelas no banco
python manage.py makemigrations administrador
python manage.py migrate

# 5. Popular o banco com clínicas, especialidades e profissionais de exemplo
python manage.py popular_dados

# 6. (Opcional) Criar um usuário para acessar o Django Admin
python manage.py createsuperuser

# 7. Iniciar o servidor
python manage.py runserver
```

Depois, acesse **http://127.0.0.1:8000/**.

## 7. Como testar a tela

1. No painel inicial, clique em **Profissionais**.
2. Digite `joelho` ou `cláudio` na busca e veja a lista sendo filtrada.
3. Clique em **Adicionar**, preencha o formulário e salve. Um CPF válido para teste é `529.982.247-25`.
   O novo profissional aparece na lista com a mensagem *"Profissional cadastrado."*
4. Clique em **Editar** em qualquer cartão, altere um dado e salve.
5. Clique em **Desativar**, confirme na janela e veja o selo mudar para **Inativo**. Clique em **Ativar** para reverter.
6. Em `/django-admin/`, confira os registros gravados nas tabelas.

## 8. Capturas de tela

| Descrição | Imagem |
|---|---|
| Painel inicial (acesso à tela) | ![Painel](docs/prints/01-painel.png) |
| Lista de profissionais | ![Lista](docs/prints/02-lista.png) |
| Busca em funcionamento | ![Busca](docs/prints/03-busca.png) |
| Cadastro de profissional | ![Cadastro](docs/prints/04-cadastro.png) |
| Profissional cadastrado na lista | ![Cadastrado](docs/prints/05-cadastrado.png) |
| Confirmação de desativação | ![Desativar](docs/prints/06-desativar.png) |
| Registros no banco (Django Admin) | ![Banco](docs/prints/07-registros.png) |

---

**Igor Barbosa** — Projeto Integrador Saúde na Palma da Mão · TriaOrto+

from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import ProfissionalForm
from .models import Clinica, Especialidade, Profissional, ProfissionalClinica, ProfissionalEspecialidade, Usuario
from .utils import formatar_cpf, formatar_telefone, normalizar, so_digitos


def inicio(request):
    contexto = {
        "total_profissionais": Profissional.objects.count(),
        "profissionais_ativos": Profissional.objects.filter(ativo=True).count(),
        "total_clinicas": Clinica.objects.count(),
        "total_especialidades": Especialidade.objects.count(),
        "aba": "inicio",
    }
    return render(request, "administrador/inicio.html", contexto)


def profissionais_lista(request):
    busca = request.GET.get("q", "").strip()
    profissionais = (
        Profissional.objects.select_related("usuario")
        .prefetch_related("especialidades", "vinculos__clinica")
        .order_by("id")
    )
    todos = list(profissionais)

    termo = normalizar(busca)
    lista = [
        p for p in todos
        if not termo
        or termo in normalizar(f"{p.nome} {p.especialidades_texto} {p.registro_formatado} {p.clinica_texto}")
    ]

    contexto = {
        "profissionais": lista,
        "busca": busca,
        "total_cadastrados": len(todos),
        "aba": "inicio",
    }
    return render(request, "administrador/profissionais/lista.html", contexto)


def profissional_criar(request):
    return _formulario(request, profissional=None)


def profissional_editar(request, pk):
    profissional = get_object_or_404(Profissional.objects.select_related("usuario"), pk=pk)
    return _formulario(request, profissional=profissional)


@require_POST
def profissional_alterar_ativo(request, pk):
    profissional = get_object_or_404(Profissional.objects.select_related("usuario"), pk=pk)
    profissional.ativo = request.POST.get("ativo") == "1"
    profissional.save(update_fields=["ativo"])
    messages.success(request, "Profissional ativado." if profissional.ativo else "Profissional desativado.")
    busca = request.POST.get("q", "").strip()
    url = reverse("administrador:profissionais")
    return redirect(f"{url}?{urlencode({'q': busca})}" if busca else url)


def em_construcao(request, titulo, aba):
    return render(request, "administrador/em_construcao.html", {"titulo": titulo, "aba": aba})


def _formulario(request, profissional):
    if request.method == "POST":
        form = ProfissionalForm(request.POST, profissional=profissional)
        if form.is_valid():
            _salvar(form.cleaned_data, profissional)
            messages.success(request, "Profissional atualizado." if profissional else "Profissional cadastrado.")
            return redirect("administrador:profissionais")
    else:
        inicial = {}
        if profissional:
            u = profissional.usuario
            inicial = {
                "nome": u.nome,
                "cpf": formatar_cpf(profissional.cpf),
                "conselho": profissional.conselho,
                "registro": _registro_para_campo(profissional),
                "especialidades": profissional.especialidades.all(),
                "telefone": formatar_telefone(u.telefone),
                "email": u.email,
                "clinicas": Clinica.objects.filter(vinculos__profissional=profissional, vinculos__ativo=True),
                "ativo": profissional.ativo,
            }
        form = ProfissionalForm(initial=inicial, profissional=profissional)

    contexto = {"form": form, "profissional": profissional, "aba": "inicio"}
    return render(request, "administrador/profissionais/form.html", contexto)


def _registro_para_campo(p):
    numero, uf = p.registro_profissional or "", (p.uf_registro or "").upper()
    if not numero or not uf or numero.upper().endswith((f"-{uf}", f"/{uf}")):
        return numero
    return f"{numero}-{uf}"


@transaction.atomic
def _salvar(dados, profissional):
    numero, uf = dados["registro"]

    if profissional is None:
        usuario = Usuario.objects.create(
            nome=dados["nome"],
            email=dados["email"],
            telefone=dados["telefone"],
            tipo_usuario=Usuario.Tipo.PROFISSIONAL,
            senha_hash=make_password(so_digitos(dados["cpf"])),
        )
        profissional = Profissional(usuario=usuario)
    else:
        usuario = profissional.usuario
        usuario.nome = dados["nome"]
        usuario.email = dados["email"]
        usuario.telefone = dados["telefone"]
        usuario.save()

    profissional.cpf = dados["cpf"]
    profissional.conselho = dados["conselho"]
    profissional.registro_profissional = numero
    profissional.uf_registro = uf
    profissional.ativo = dados["ativo"]
    profissional.save()

    ids_marcados = {c.id for c in dados["clinicas"]}
    for clinica_id in ids_marcados:
        vinculo, _ = ProfissionalClinica.objects.get_or_create(profissional=profissional, clinica_id=clinica_id)
        if not vinculo.ativo:
            vinculo.ativo = True
            vinculo.save(update_fields=["ativo"])
    ProfissionalClinica.objects.filter(profissional=profissional, ativo=True).exclude(
        clinica_id__in=ids_marcados
    ).update(ativo=False)

    ids_esp = {e.id for e in dados["especialidades"]}
    ProfissionalEspecialidade.objects.filter(profissional=profissional).exclude(especialidade_id__in=ids_esp).delete()
    for esp_id in ids_esp:
        ProfissionalEspecialidade.objects.get_or_create(profissional=profissional, especialidade_id=esp_id)

    return profissional

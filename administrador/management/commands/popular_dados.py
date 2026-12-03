from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand
from django.db import transaction

from administrador.models import (
    Clinica, Especialidade, Profissional, ProfissionalClinica, ProfissionalEspecialidade, Usuario,
)
from administrador.utils import formatar_cpf, normalizar

CLINICAS = [
    ("Clínica Ortopédica do Recife", "Recife"),
    ("OrtoVida Olinda", "Olinda"),
    ("Centro de Traumato-Ortopedia Jaboatão", "Jaboatão dos Guararapes"),
]

ESPECIALIDADES = ["Coluna vertebral", "Joelho", "Mão", "Ombro e cotovelo", "Pé e tornozelo", "Quadril"]

PROFISSIONAIS = [
    ("André Gomes", "Ombro e cotovelo", "13519", "81991110001"),
    ("André Pires", "Mão", "22725", "81991110002"),
    ("Cláudio Costa Neto", "Coluna vertebral", "24099", "81991110003"),
    ("Cleber Maciel", "Ombro e cotovelo", "15671", "81991110004"),
    ("Diego Pires", "Joelho", "19864", "81991110005"),
    ("Filipe Lima", "Quadril", "16656", "81991110006"),
]


def gerar_cpf(base9):
    d = [int(x) for x in base9]
    for tamanho in (9, 10):
        soma = sum(d[i] * (tamanho + 1 - i) for i in range(tamanho))
        resto = (soma * 10) % 11
        d.append(0 if resto == 10 else resto)
    return "".join(map(str, d))


class Command(BaseCommand):
    help = "Popula o banco com clínicas, especialidades e profissionais de exemplo."

    @transaction.atomic
    def handle(self, *args, **options):
        clinicas = [Clinica.objects.get_or_create(nome=n, defaults={"cidade": c})[0] for n, c in CLINICAS]
        especialidades = {n: Especialidade.objects.get_or_create(nome=n)[0] for n in ESPECIALIDADES}

        criados = 0
        for i, (nome, esp, crm, tel) in enumerate(PROFISSIONAIS, start=1):
            email = normalizar(nome).replace(" ", ".") + "@triaorto.com"
            if Usuario.objects.filter(email=email).exists():
                continue
            cpf = gerar_cpf(f"{100000000 + i * 1234567:09d}"[:9])
            usuario = Usuario.objects.create(
                nome=nome, email=email, telefone=tel,
                tipo_usuario=Usuario.Tipo.PROFISSIONAL, senha_hash=make_password(cpf),
            )
            prof = Profissional.objects.create(
                usuario=usuario, cpf=formatar_cpf(cpf), conselho="CRM",
                registro_profissional=crm, uf_registro="PE", ativo=True,
            )
            ProfissionalClinica.objects.create(profissional=prof, clinica=clinicas[0])
            ProfissionalEspecialidade.objects.create(profissional=prof, especialidade=especialidades[esp])
            criados += 1

        self.stdout.write(self.style.SUCCESS(
            f"Pronto: {len(clinicas)} clínicas, {len(especialidades)} especialidades, {criados} profissionais novos."
        ))

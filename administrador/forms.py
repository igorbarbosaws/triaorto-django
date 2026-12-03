from django import forms

from .models import Clinica, Especialidade, Profissional, Usuario
from .utils import cpf_valido, formatar_cpf, ler_registro, so_digitos


class ProfissionalForm(forms.Form):
    nome = forms.CharField(label="Nome completo", max_length=150)
    cpf = forms.CharField(
        label="CPF", max_length=14,
        widget=forms.TextInput(attrs={"placeholder": "000.000.000-00", "inputmode": "numeric", "data-mascara": "cpf"}),
    )
    conselho = forms.ChoiceField(
        label="Conselho", choices=Profissional.Conselho.choices, initial="CRM", widget=forms.RadioSelect
    )
    registro = forms.CharField(
        label="Registro profissional", max_length=16,
        widget=forms.TextInput(attrs={"placeholder": "Ex: 12345-PE", "style": "text-transform: uppercase"}),
    )
    especialidades = forms.ModelMultipleChoiceField(
        label="Especialidades", queryset=Especialidade.objects.none(), widget=forms.CheckboxSelectMultiple,
        error_messages={"required": "Selecione ao menos uma especialidade."},
    )
    telefone = forms.CharField(
        label="Telefone", max_length=15, required=False,
        widget=forms.TextInput(attrs={"placeholder": "(81) 99999-9999", "inputmode": "tel", "data-mascara": "telefone"}),
    )
    email = forms.EmailField(label="E-mail", max_length=150, error_messages={"invalid": "Informe um e-mail válido."})
    clinicas = forms.ModelMultipleChoiceField(
        label="Clínicas vinculadas", queryset=Clinica.objects.none(), widget=forms.CheckboxSelectMultiple,
        error_messages={"required": "Selecione ao menos uma clínica."},
    )
    ativo = forms.BooleanField(label="Status ativo", required=False, initial=True)

    def __init__(self, *args, profissional=None, **kwargs):
        self.profissional = profissional
        super().__init__(*args, **kwargs)
        self.fields["nome"].error_messages["required"] = "Informe o nome completo."

        ids_esp, ids_cli = [], []
        if profissional:
            ids_esp = list(profissional.especialidades.values_list("id", flat=True))
            ids_cli = list(profissional.vinculos.filter(ativo=True).values_list("clinica_id", flat=True))
        self.fields["especialidades"].queryset = (
            Especialidade.objects.filter(ativo=True) | Especialidade.objects.filter(id__in=ids_esp)
        ).distinct().order_by("nome")
        self.fields["clinicas"].queryset = (
            Clinica.objects.filter(ativo=True) | Clinica.objects.filter(id__in=ids_cli)
        ).distinct().order_by("id")

    def clean_nome(self):
        return self.cleaned_data["nome"].strip()

    def clean_cpf(self):
        digitos = so_digitos(self.cleaned_data["cpf"])
        original = so_digitos(self.profissional.cpf) if self.profissional else None
        if len(digitos) != 11 or (digitos != original and not cpf_valido(digitos)):
            raise forms.ValidationError("CPF inválido.")
        cpf = formatar_cpf(digitos)
        repetido = Profissional.objects.filter(cpf__in=[cpf, digitos])
        if self.profissional:
            repetido = repetido.exclude(pk=self.profissional.pk)
        if repetido.exists():
            raise forms.ValidationError("Já existe um profissional com este CPF.")
        return cpf

    def clean_registro(self):
        lido = ler_registro(self.cleaned_data["registro"])
        if not lido:
            raise forms.ValidationError("Use o formato 12345-PE (número e UF).")
        return lido

    def clean_telefone(self):
        tel = so_digitos(self.cleaned_data.get("telefone"))
        if tel and len(tel) < 10:
            raise forms.ValidationError("Telefone incompleto.")
        return self.cleaned_data.get("telefone", "").strip()

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        repetido = Usuario.objects.filter(email__iexact=email)
        if self.profissional:
            repetido = repetido.exclude(pk=self.profissional.usuario_id)
        if repetido.exists():
            raise forms.ValidationError("Já existe um cadastro com este e-mail.")
        return email

from django.db import models


class Usuario(models.Model):
    class Tipo(models.TextChoices):
        PACIENTE = "PACIENTE", "Paciente"
        PROFISSIONAL = "PROFISSIONAL", "Profissional"
        ADMINISTRADOR = "ADMINISTRADOR", "Administrador"

    nome = models.CharField(max_length=150)
    email = models.EmailField(max_length=150, unique=True)
    senha_hash = models.CharField(max_length=255)
    telefone = models.CharField(max_length=20, blank=True)
    tipo_usuario = models.CharField(max_length=20, choices=Tipo.choices)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "usuario"
        verbose_name = "usuário"

    def __str__(self):
        return f"{self.nome} ({self.tipo_usuario})"


class Clinica(models.Model):
    nome = models.CharField(max_length=150)
    cidade = models.CharField(max_length=100, blank=True)
    ativo = models.BooleanField(default=True)

    class Meta:
        db_table = "clinica"
        verbose_name = "clínica"
        ordering = ["id"]

    def __str__(self):
        return self.nome


class Especialidade(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    ativo = models.BooleanField(default=True)

    class Meta:
        db_table = "especialidade"
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Profissional(models.Model):
    class Conselho(models.TextChoices):
        CRM = "CRM", "CRM"
        CREFITO = "CREFITO", "CREFITO"
        CRO = "CRO", "CRO"

    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name="profissional")
    cpf = models.CharField(max_length=14, unique=True)
    conselho = models.CharField(max_length=10, choices=Conselho.choices, default=Conselho.CRM)
    registro_profissional = models.CharField(max_length=20)
    uf_registro = models.CharField(max_length=2)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    clinicas = models.ManyToManyField(Clinica, through="ProfissionalClinica", related_name="profissionais")
    especialidades = models.ManyToManyField(
        Especialidade, through="ProfissionalEspecialidade", related_name="profissionais"
    )

    class Meta:
        db_table = "profissional"
        verbose_name_plural = "profissionais"
        ordering = ["usuario__nome"]

    def __str__(self):
        return self.usuario.nome

    @property
    def nome(self):
        return self.usuario.nome

    @property
    def registro_formatado(self):
        numero = self.registro_profissional or ""
        uf = (self.uf_registro or "").upper()
        if numero and uf and not numero.upper().endswith(f"-{uf}"):
            numero = f"{numero}-{uf}"
        return " ".join(x for x in [self.conselho, numero] if x)

    @property
    def especialidades_texto(self):
        return ", ".join(e.nome for e in self.especialidades.all())

    @property
    def clinica_texto(self):
        vinculos = list(self.vinculos.all())
        vinculo = next((v for v in vinculos if v.ativo), vinculos[0] if vinculos else None)
        return vinculo.clinica.nome if vinculo else ""


class ProfissionalClinica(models.Model):

    profissional = models.ForeignKey(Profissional, on_delete=models.CASCADE, related_name="vinculos")
    clinica = models.ForeignKey(Clinica, on_delete=models.CASCADE, related_name="vinculos")
    ativo = models.BooleanField(default=True)

    class Meta:
        db_table = "profissional_clinica"
        unique_together = [("profissional", "clinica")]
        verbose_name = "vínculo profissional x clínica"


class ProfissionalEspecialidade(models.Model):
    profissional = models.ForeignKey(Profissional, on_delete=models.CASCADE)
    especialidade = models.ForeignKey(Especialidade, on_delete=models.CASCADE)

    class Meta:
        db_table = "profissional_especialidade"
        unique_together = [("profissional", "especialidade")]
        verbose_name = "especialidade do profissional"

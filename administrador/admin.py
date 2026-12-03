from django.contrib import admin

from .models import Clinica, Especialidade, Profissional, ProfissionalClinica, ProfissionalEspecialidade, Usuario


class VinculoInline(admin.TabularInline):
    model = ProfissionalClinica
    extra = 0


class EspecialidadeInline(admin.TabularInline):
    model = ProfissionalEspecialidade
    extra = 0


@admin.register(Profissional)
class ProfissionalAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "conselho", "registro_profissional", "uf_registro", "ativo")
    list_filter = ("ativo", "conselho")
    search_fields = ("usuario__nome", "cpf", "registro_profissional")
    inlines = [VinculoInline, EspecialidadeInline]


admin.site.register(Usuario)
admin.site.register(Clinica)
admin.site.register(Especialidade)

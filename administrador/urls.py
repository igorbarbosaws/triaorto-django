from django.urls import path

from . import views

app_name = "administrador"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("profissionais/", views.profissionais_lista, name="profissionais"),
    path("profissionais/novo/", views.profissional_criar, name="profissional_criar"),
    path("profissionais/<int:pk>/editar/", views.profissional_editar, name="profissional_editar"),
    path("profissionais/<int:pk>/ativo/", views.profissional_alterar_ativo, name="profissional_alterar_ativo"),
    path("clinicas/", views.em_construcao, {"titulo": "Clínicas", "aba": "clinicas"}, name="clinicas"),
    path("notificacoes/", views.em_construcao, {"titulo": "Notificações", "aba": "notificacoes"}, name="notificacoes"),
    path("perfil/", views.em_construcao, {"titulo": "Perfil", "aba": "perfil"}, name="perfil"),
]

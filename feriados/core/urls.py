from django.urls import path
from . import views

urlpatterns = [
    path('', views.verificar_feriado, name='verificar_feriado'),
    path('feriados/', views.lista_feriados, name='lista_feriados'),

    # URLs para gerenciar feriados (CRUD completo)
    path('gerenciar-feriados/', views.gerenciar_feriados, name='gerenciar_feriados'),
    path('gerenciar-feriados/editar/<int:feriado_id>/', views.editar_feriado, name='editar_feriado'),
    path('gerenciar-feriados/excluir/<int:feriado_id>/', views.excluir_feriado, name='excluir_feriado'),
]
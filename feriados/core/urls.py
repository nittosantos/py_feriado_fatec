from django.urls import path
from . import views

urlpatterns = [
    path('', views.verificar_feriado, name='verificar_feriado'),
    path('feriados/', views.lista_feriados, name='lista_feriados'),
]
from django.contrib import admin
from .models import FeriadoModel

@admin.register(FeriadoModel)
class FeriadoAdmin(admin.ModelAdmin):
    list_display = ['id', 'nome', 'dia', 'mes', 'modificado_em']
    list_filter = ['mes']
    search_fields = ['nome']
    ordering = ['mes', 'dia']

    # Campos editáveis no formulário
    fields = ['nome', 'dia', 'mes']

    # Campos que aparecem na lista de edição
    list_editable = ['dia', 'mes']

    # Permite edição inline na lista
    list_display_links = ['nome']

    # Adiciona permissões explícitas
    def has_add_permission(self, request):
        return True

    def has_change_permission(self, request, obj=None):
        return True

    def has_delete_permission(self, request, obj=None):
        return True

    def has_view_permission(self, request, obj=None):
        return True
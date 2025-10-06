from django.contrib import admin
from .models import FeriadoModel

@admin.register(FeriadoModel)
class FeriadoAdmin(admin.ModelAdmin):
    list_display = ['id', 'nome', 'data', 'dia_mes', 'modificado_em']
    list_filter = ['data']
    search_fields = ['nome']
    ordering = ['data']

    # Campos editáveis no formulário
    fields = ['nome', 'data']

    # Campos que aparecem na lista de edição
    list_editable = ['data']

    # Permite edição inline na lista
    list_display_links = ['nome']

    # Método personalizado para exibir dia/mês na lista
    def dia_mes(self, obj):
        return obj.data.strftime('%d/%m')
    dia_mes.short_description = 'Dia/Mês'
    dia_mes.admin_order_field = 'data'

    # Adiciona permissões explícitas
    def has_add_permission(self, request):
        return True

    def has_change_permission(self, request, obj=None):
        return True

    def has_delete_permission(self, request, obj=None):
        return True

    def has_view_permission(self, request, obj=None):
        return True
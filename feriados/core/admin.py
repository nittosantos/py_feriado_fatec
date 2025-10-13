from django.contrib import admin
from .models import FeriadoModel
from datetime import datetime

@admin.register(FeriadoModel)
class FeriadoAdmin(admin.ModelAdmin):
    list_display = ['id', 'nome', 'data', 'modificado_em', 'register_this_month']
    list_filter = ['data']
    search_fields = ['nome']
    ordering = ['data']

    # Campos editáveis no formulário
    fields = ['nome', 'data']

    # Campos que aparecem na lista de edição
    list_editable = ['data']

    # Permite edição inline na lista
    list_display_links = ['nome']

    # Verificar se o feriado é do mês corrente
    def register_this_month(self, obj):
        hoje = datetime.now()
        return obj.data.month == hoje.month and obj.data.year == hoje.year
    register_this_month.short_description = 'Mês Atual'
    register_this_month.boolean = True  # Mostra como ícone ✓/✗
    register_this_month.admin_order_field = 'data'

    # Adiciona permissões explícitas
    def has_add_permission(self, request):
        return True

    def has_change_permission(self, request, obj=None):
        return True

    def has_delete_permission(self, request, obj=None):
        return True

    def has_view_permission(self, request, obj=None):
        return True
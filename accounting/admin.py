from django.contrib import admin
from .models import (
    ChartOfAccounts, CostCenter, AccountingPolicy,
    ThirdParty, JournalEntry, JournalLine, Budget, AccountingPeriod
)


@admin.register(ChartOfAccounts)
class ChartOfAccountsAdmin(admin.ModelAdmin):
    """Admin para Plan de Cuentas"""
    
    list_display = ('code', 'name', 'account_type', 'nature', 'level', 'active', 'is_fixed_cost', 'is_variable_cost')
    list_filter = ('account_type', 'nature', 'active', 'is_fixed_cost', 'is_variable_cost', 'level')
    search_fields = ('code', 'name', 'fiscal_code')
    ordering = ('code',)
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('code', 'name', 'account_type', 'nature', 'parent', 'level', 'active')
        }),
        ('Clasificación de Costos', {
            'fields': ('is_fixed_cost', 'is_variable_cost')
        }),
        ('Clasificación Fiscal y Gerencial', {
            'fields': ('fiscal_code', 'reporting_group'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CostCenter)
class CostCenterAdmin(admin.ModelAdmin):
    """Admin para Centros de Costo"""
    
    list_display = ('code', 'name', 'category', 'active', 'created_at')
    list_filter = ('category', 'active')
    search_fields = ('code', 'name', 'description')
    ordering = ('code',)
    
    fieldsets = (
        (None, {
            'fields': ('code', 'name', 'category', 'description', 'active')
        }),
    )


@admin.register(AccountingPolicy)
class AccountingPolicyAdmin(admin.ModelAdmin):
    """Admin para Políticas Contables"""
    
    list_display = ('key', 'value', 'updated_at', 'updated_by')
    search_fields = ('key', 'value', 'description')
    readonly_fields = ('updated_at', 'updated_by')
    ordering = ('key',)
    
    fieldsets = (
        (None, {
            'fields': ('key', 'value', 'description')
        }),
        ('Control de Cambios', {
            'fields': ('updated_at', 'updated_by'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Auto-asignar usuario que modifica"""
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(ThirdParty)
class ThirdPartyAdmin(admin.ModelAdmin):
    """Admin para Terceros"""
    
    list_display = ('tax_id', 'name', 'type', 'customer', 'active', 'created_at')
    list_filter = ('type', 'active')
    search_fields = ('tax_id', 'name')
    ordering = ('name',)
    
    fieldsets = (
        (None, {
            'fields': ('tax_id', 'name', 'type', 'active')
        }),
        ('Integración', {
            'fields': ('customer',),
            'description': 'Vincular con cliente existente si aplica'
        }),
    )


class JournalLineInline(admin.TabularInline):
    """Inline para líneas de asiento"""
    model = JournalLine
    extra = 2
    fields = ('account', 'debit', 'credit', 'third_party', 'cost_center', 'description')
    autocomplete_fields = ['account', 'third_party', 'cost_center']


@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    """Admin para Asientos Contables"""
    
    list_display = ('reference', 'entry_date', 'status', 'document_type', 'created_by', 'posted_at')
    list_filter = ('status', 'document_type', 'entry_date', 'source_module')
    search_fields = ('reference', 'description', 'document_number')
    readonly_fields = ('created_by', 'created_at', 'posted_by', 'posted_at')
    ordering = ('-entry_date', '-created_at')
    inlines = [JournalLineInline]
    
    fieldsets = (
        ('Información General', {
            'fields': ('entry_date', 'reference', 'description', 'status')
        }),
        ('Documento', {
            'fields': ('document_type', 'document_number')
        }),
        ('Origen Automático', {
            'fields': ('source_module', 'source_id'),
            'classes': ('collapse',)
        }),
        ('Control', {
            'fields': ('locked', 'created_by', 'created_at', 'posted_by', 'posted_at'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Auto-asignar usuario creador"""
        if not obj.created_by_id:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
    
    actions = ['post_entries']
    
    def post_entries(self, request, queryset):
        """Acción para contabilizar múltiples asientos"""
        posted = 0
        errors = []
        
        for entry in queryset.filter(status='DRAFT'):
            try:
                entry.post(request.user)
                posted += 1
            except Exception as e:
                errors.append(f"{entry.reference}: {str(e)}")
        
        if posted:
            self.message_user(request, f'{posted} asientos contabilizados exitosamente')
        if errors:
            self.message_user(request, f'Errores: {", ".join(errors)}', level='error')
    
    post_entries.short_description = "Contabilizar asientos seleccionados"


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    """Admin para Presupuestos"""
    
    list_display = ('year', 'month', 'account', 'cost_center', 'budgeted_amount', 'version', 'is_active')
    list_filter = ('year', 'month', 'is_active', 'version')
    search_fields = ('account__code', 'account__name', 'cost_center__code')
    ordering = ('-year', '-month', 'account')
    
    fieldsets = (
        ('Período', {
            'fields': ('year', 'month', 'version', 'is_active')
        }),
        ('Asignación', {
            'fields': ('account', 'cost_center', 'budgeted_amount')
        }),
        ('Notas', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Auto-asignar usuario creador"""
        if not obj.created_by_id:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(AccountingPeriod)
class AccountingPeriodAdmin(admin.ModelAdmin):
    """Admin para Períodos Contables"""
    
    list_display = ('year', 'month', 'closed', 'closed_at', 'closed_by')
    list_filter = ('closed', 'year')
    ordering = ('-year', '-month')
    
    fieldsets = (
        (None, {
            'fields': ('year', 'month')
        }),
        ('Cierre', {
            'fields': ('closed', 'closed_at', 'closed_by'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('closed_at', 'closed_by')


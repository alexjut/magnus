"""
Serializers para módulo de contabilidad.
Expone modelos contables vía REST API.
"""

from rest_framework import serializers
from .models import (
    ChartOfAccounts, CostCenter, AccountingPolicy,
    ThirdParty, JournalEntry, JournalLine, Budget, AccountingPeriod
)


class ChartOfAccountsSerializer(serializers.ModelSerializer):
    """Serializer para Plan de Cuentas"""
    
    parent_name = serializers.CharField(source='parent.name', read_only=True, allow_null=True)
    
    class Meta:
        model = ChartOfAccounts
        fields = [
            'code', 'name', 'account_type', 'nature', 'parent', 'parent_name',
            'level', 'active', 'is_fixed_cost', 'is_variable_cost',
            'fiscal_code', 'reporting_group'
        ]


class CostCenterSerializer(serializers.ModelSerializer):
    """Serializer para Centros de Costo"""
    
    class Meta:
        model = CostCenter
        fields = ['code', 'name', 'description', 'category', 'active', 'created_at']
        read_only_fields = ['created_at']


class AccountingPolicySerializer(serializers.ModelSerializer):
    """Serializer para Políticas Contables"""
    
    updated_by_name = serializers.CharField(source='updated_by.username', read_only=True)
    
    class Meta:
        model = AccountingPolicy
        fields = ['key', 'value', 'description', 'updated_at', 'updated_by', 'updated_by_name']
        read_only_fields = ['updated_at', 'updated_by']


class ThirdPartySerializer(serializers.ModelSerializer):
    """Serializer para Terceros"""
    
    customer_name = serializers.CharField(source='customer.name', read_only=True, allow_null=True)
    
    class Meta:
        model = ThirdParty
        fields = ['id', 'tax_id', 'name', 'type', 'customer', 'customer_name', 'active', 'created_at']
        read_only_fields = ['id', 'created_at']


class JournalLineSerializer(serializers.ModelSerializer):
    """Serializer para Líneas de Asiento"""
    
    account_name = serializers.CharField(source='account.name', read_only=True)
    third_party_name = serializers.CharField(source='third_party.name', read_only=True, allow_null=True)
    cost_center_name = serializers.CharField(source='cost_center.name', read_only=True, allow_null=True)
    
    class Meta:
        model = JournalLine
        fields = [
            'id', 'account', 'account_name', 'debit', 'credit',
            'third_party', 'third_party_name', 'cost_center', 'cost_center_name',
            'description'
        ]
        read_only_fields = ['id']


class JournalEntrySerializer(serializers.ModelSerializer):
    """Serializer para Asientos Contables"""
    
    lines = JournalLineSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    posted_by_name = serializers.CharField(source='posted_by.username', read_only=True, allow_null=True)
    
    # Para escritura de líneas
    lines_data = JournalLineSerializer(many=True, write_only=True, required=False)
    
    class Meta:
        model = JournalEntry
        fields = [
            'id', 'entry_date', 'reference', 'description', 'status',
            'document_type', 'document_number', 'source_module', 'source_id',
            'created_by', 'created_by_name', 'created_at',
            'posted_by', 'posted_by_name', 'posted_at',
            'locked', 'lines', 'lines_data'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'posted_by', 'posted_at', 'locked']
    
    def create(self, validated_data):
        """Crear asiento con líneas"""
        lines_data = validated_data.pop('lines_data', [])
        
        # Usuario actual
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            validated_data['created_by'] = request.user
        
        entry = JournalEntry.objects.create(**validated_data)
        
        # Crear líneas
        for line_data in lines_data:
            JournalLine.objects.create(journal_entry=entry, **line_data)
        
        return entry


class BudgetSerializer(serializers.ModelSerializer):
    """Serializer para Presupuestos"""
    
    account_name = serializers.CharField(source='account.name', read_only=True)
    cost_center_name = serializers.CharField(source='cost_center.name', read_only=True, allow_null=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = Budget
        fields = [
            'id', 'year', 'month', 'account', 'account_name',
            'cost_center', 'cost_center_name', 'budgeted_amount',
            'version', 'is_active', 'notes',
            'created_at', 'created_by', 'created_by_name'
        ]
        read_only_fields = ['id', 'created_at', 'created_by']


class AccountingPeriodSerializer(serializers.ModelSerializer):
    """Serializer para Períodos Contables"""
    
    closed_by_name = serializers.CharField(source='closed_by.username', read_only=True, allow_null=True)
    
    class Meta:
        model = AccountingPeriod
        fields = ['year', 'month', 'closed', 'closed_at', 'closed_by', 'closed_by_name']
        read_only_fields = ['closed_at', 'closed_by']

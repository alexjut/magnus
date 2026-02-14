"""
ViewSets para módulo de contabilidad.
Expone APIs REST para frontend Angular.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny  # Cambiado para QA
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import (
    ChartOfAccounts, CostCenter, AccountingPolicy,
    ThirdParty, JournalEntry, JournalLine, Budget, AccountingPeriod
)
from .serializers import (
    ChartOfAccountsSerializer, CostCenterSerializer, AccountingPolicySerializer,
    ThirdPartySerializer, JournalEntrySerializer, BudgetSerializer, AccountingPeriodSerializer
)


class ChartOfAccountsViewSet(viewsets.ModelViewSet):
    """
    ViewSet para Plan de Cuentas.
    
    Permite CRUD completo de cuentas contables.
    """
    queryset = ChartOfAccounts.objects.all()
    serializer_class = ChartOfAccountsSerializer
    permission_classes = [AllowAny]  # QA: Sin autenticación
    filter_backends = [SearchFilter, OrderingFilter]  # Removido DjangoFilterBackend
    search_fields = ['code', 'name']
    ordering_fields = ['code', 'name']
    ordering = ['code']


class CostCenterViewSet(viewsets.ModelViewSet):
    """
    ViewSet para Centros de Costo.
    
    Permite CRUD de centros de costo para análisis de rentabilidad.
    """
    queryset = CostCenter.objects.all()
    serializer_class = CostCenterSerializer
    permission_classes = [AllowAny]  # QA: Sin autenticación
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'active']
    search_fields = ['code', 'name']
    ordering_fields = ['code', 'name']
    ordering = ['code']


class AccountingPolicyViewSet(viewsets.ModelViewSet):
    """
    ViewSet para Políticas Contables.
    
    Permite CRUD de políticas NIIF.
    """
    queryset = AccountingPolicy.objects.all()
    serializer_class = AccountingPolicySerializer
    permission_classes = [AllowAny]  # QA: Sin autenticación
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['key', 'value']
    ordering = ['key']
    
    def perform_create(self, serializer):
        serializer.save(updated_by=self.request.user)
    
    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)


class ThirdPartyViewSet(viewsets.ModelViewSet):
    """
    ViewSet para Terceros.
    
    Gestión de clientes, proveedores, empleados.
    """
    queryset = ThirdParty.objects.all()
    serializer_class = ThirdPartySerializer
    permission_classes = [AllowAny]  # QA: Sin autenticación
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['type', 'active']
    search_fields = ['tax_id', 'name']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']


class JournalEntryViewSet(viewsets.ModelViewSet):
    """
    ViewSet para Asientos Contables.
    
    Permite CRUD de asientos con acciones especiales:
    - post: Contabilizar asiento
    - cancel: Anular asiento
    """
    queryset = JournalEntry.objects.select_related('created_by', 'posted_by').prefetch_related('lines')
    serializer_class = JournalEntrySerializer
    permission_classes = [AllowAny]  # QA: Sin autenticación
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'document_type', 'source_module']  # Removido 'locked'
    search_fields = ['reference', 'description', 'document_number']
    ordering_fields = ['entry_date', 'created_at', 'reference']
    ordering = ['-entry_date', '-created_at']
    
    @action(detail=True, methods=['post'])
    def post_entry(self, request, pk=None):
        """
        Contabilizar asiento (cambiar de DRAFT a POSTED).
        
        Valida que cuadre (débito = crédito) antes de contabilizar.
        """
        entry = self.get_object()
        
        try:
            entry.post(request.user)
            serializer = self.get_serializer(entry)
            return Response(serializer.data)
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'])
    def cancel_entry(self, request, pk=None):
        """Anular asiento"""
        entry = self.get_object()
        
        try:
            entry.cancel(request.user)
            serializer = self.get_serializer(entry)
            return Response(serializer.data)
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class BudgetViewSet(viewsets.ModelViewSet):
    """
    ViewSet para Presupuestos.
    
    Permite CRUD de presupuestos con versionado.
    """
    queryset = Budget.objects.select_related('account', 'cost_center', 'created_by')
    serializer_class = BudgetSerializer
    permission_classes = [AllowAny]  # QA: Sin autenticación
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['year', 'month', 'is_active', 'version']
    ordering_fields = ['year', 'month']
    ordering = ['-year', '-month']
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class AccountingPeriodViewSet(viewsets.ModelViewSet):
    """
    ViewSet para Períodos Contables.
    
    Gestión de cierres mensuales.
    """
    queryset = AccountingPeriod.objects.all()
    serializer_class = AccountingPeriodSerializer
    permission_classes = [AllowAny]  # QA: Sin autenticación
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['closed', 'year']
    ordering_fields = ['year', 'month']
    ordering = ['-year', '-month']

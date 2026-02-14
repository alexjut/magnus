from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Q, Sum
from django.utils import timezone
import uuid

User = get_user_model()


class ChartOfAccounts(models.Model):
    """
    Plan Único de Cuentas (PUC) adaptado para Magnus ERP.
    Sigue normativa colombiana con mejoras profesionales.
    """
    
    class AccountType(models.TextChoices):
        ASSET = 'ASSET', 'Activo'
        LIABILITY = 'LIABILITY', 'Pasivo'
        EQUITY = 'EQUITY', 'Patrimonio'
        INCOME = 'INCOME', 'Ingreso'
        COST = 'COST', 'Costo'
        EXPENSE = 'EXPENSE', 'Gasto'
    
    class Nature(models.TextChoices):
        DEBIT = 'D', 'Débito'
        CREDIT = 'C', 'Crédito'
    
    code = models.CharField(max_length=20, primary_key=True, verbose_name="Código")
    name = models.CharField(max_length=200, verbose_name="Nombre")
    account_type = models.CharField(
        max_length=20, 
        choices=AccountType.choices,
        verbose_name="Tipo de Cuenta"
    )
    nature = models.CharField(
        max_length=1, 
        choices=Nature.choices,
        verbose_name="Naturaleza"
    )
    parent = models.ForeignKey(
        'self', 
        null=True, 
        blank=True, 
        on_delete=models.CASCADE,
        related_name='children',
        verbose_name="Cuenta Padre"
    )
    level = models.IntegerField(verbose_name="Nivel", help_text="Nivel en jerarquía (1=clase, 2=grupo, etc.)")
    active = models.BooleanField(default=True, verbose_name="Activa")
    
    # Clasificación para Punto de Equilibrio
    is_fixed_cost = models.BooleanField(
        default=False, 
        verbose_name="Costo Fijo",
        help_text="Marcado si es costo fijo (arriendo, nómina base)"
    )
    is_variable_cost = models.BooleanField(
        default=False,
        verbose_name="Costo Variable", 
        help_text="Marcado si es costo variable (materia prima, tercerización)"
    )
    
    # Clasificación Fiscal vs Gerencial
    fiscal_code = models.CharField(
        max_length=20, 
        blank=True,
        verbose_name="Código Fiscal",
        help_text="Código según clasificación DIAN"
    )
    reporting_group = models.CharField(
        max_length=50, 
        blank=True,
        verbose_name="Grupo Gerencial",
        help_text="Agrupación para reportes gerenciales"
    )
    
    class Meta:
        verbose_name = "Cuenta Contable"
        verbose_name_plural = "Plan de Cuentas"
        ordering = ['code']
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class CostCenter(models.Model):
    """
    Centro de costos para análisis de rentabilidad por línea de negocio.
    
    Ejemplos Magnus:
    - Producción propia (camisetas, mugs)
    - Tercerización (pedidos fútbol, uniformes)
    - Personalización (prom, eventos)
    """
    
    code = models.CharField(max_length=20, unique=True, verbose_name="Código")
    name = models.CharField(max_length=200, verbose_name="Nombre")
    description = models.TextField(blank=True, verbose_name="Descripción")
    category = models.CharField(
        max_length=50, 
        blank=True,
        verbose_name="Categoría",
        help_text="Ej: PRODUCCION, TERCERIZACION, ADMINISTRACION"
    )
    active = models.BooleanField(default=True, verbose_name="Activo")
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Centro de Costo"
        verbose_name_plural = "Centros de Costo"
        ordering = ['code']
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class AccountingPolicy(models.Model):
    """
    Políticas contables para cumplimiento NIIF.
    
    Define criterios contables clave como:
    - Método de inventario (PROMEDIO, FIFO, etc.)
    - Reconocimiento de ingresos (FACTURA, ENTREGA)
    - Depreciación (LÍNEA RECTA, ACELERADA)
    """
    
    key = models.CharField(
        max_length=100, 
        unique=True,
        verbose_name="Clave",
        help_text="Identificador único de la política"
    )
    value = models.TextField(verbose_name="Valor")
    description = models.TextField(
        blank=True,
        verbose_name="Descripción",
        help_text="Explicación detallada de la política"
    )
    
    # Control de cambios
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Última Actualización")
    updated_by = models.ForeignKey(
        User, 
        on_delete=models.PROTECT,
        verbose_name="Actualizado Por"
    )
    
    class Meta:
        verbose_name = "Política Contable"
        verbose_name_plural = "Políticas Contables"
        ordering = ['key']
    
    def __str__(self):
        return f"{self.key}: {self.value}"


class ThirdParty(models.Model):
    """
    Terceros: Clientes, Proveedores, Empleados, Otros.
    
    Reutiliza Customer de sales cuando sea cliente para evitar duplicación.
    """
    
    class ThirdPartyType(models.TextChoices):
        CUSTOMER = 'CUSTOMER', 'Cliente'
        SUPPLIER = 'SUPPLIER', 'Proveedor'
        EMPLOYEE = 'EMPLOYEE', 'Empleado'
        OTHER = 'OTHER', 'Otro'
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, verbose_name="ID")
    tax_id = models.CharField(max_length=50, unique=True, verbose_name="NIT/Cédula")
    name = models.CharField(max_length=200, verbose_name="Nombre")
    type = models.CharField(
        max_length=20, 
        choices=ThirdPartyType.choices,
        verbose_name="Tipo"
    )
    
    # Relación opcional con Customer existente
    customer = models.OneToOneField(
        'sales.Customer', 
        null=True, 
        blank=True,
        on_delete=models.SET_NULL,
        verbose_name="Cliente Vinculado",
        help_text="Si es cliente, vincularlo aquí"
    )
    
    active = models.BooleanField(default=True, verbose_name="Activo")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Tercero"
        verbose_name_plural = "Terceros"
        ordering = ['name']
    
    def __str__(self):
        return f"{self.tax_id} - {self.name}"


class JournalEntry(models.Model):
    """
    Asiento contable con controles de auditoría.
    
    Representa un movimiento contable completo (debe cuadrar débito = crédito).
    Puede ser manual o generado automáticamente desde operaciones.
    """
    
    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'Borrador'
        POSTED = 'POSTED', 'Contabilizado'
        CANCELLED = 'CANCELLED', 'Anulado'
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    entry_date = models.DateField(verbose_name="Fecha del Asiento")
    reference = models.CharField(max_length=100, verbose_name="Referencia")
    description = models.TextField(verbose_name="Descripción")
    status = models.CharField(
        max_length=20, 
        choices=Status.choices, 
        default='DRAFT',
        verbose_name="Estado"
    )
    
    # Control de documentos (Auditoría)
    document_type = models.CharField(
        max_length=50, 
        blank=True,
        verbose_name="Tipo de Documento",
        help_text="FACTURA, COMPRA, AJUSTE, NOMINA, etc."
    )
    document_number = models.CharField(
        max_length=50, 
        blank=True,
        verbose_name="Número de Documento"
    )
    
    # Automático desde módulos
    source_module = models.CharField(
        max_length=50, 
        blank=True,
        verbose_name="Módulo Origen",
        help_text="inventory, sales, quotations, etc."
    )
    source_id = models.UUIDField(
        null=True, 
        blank=True,
        verbose_name="ID del Registro Origen"
    )
    
    # Trazabilidad
    created_by = models.ForeignKey(
        User, 
        related_name='entries_created', 
        on_delete=models.PROTECT,
        verbose_name="Creado Por"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    
    posted_by = models.ForeignKey(
        User, 
        null=True, 
        blank=True, 
        related_name='entries_posted', 
        on_delete=models.PROTECT,
        verbose_name="Contabilizado Por"
    )
    posted_at = models.DateTimeField(
        null=True, 
        blank=True,
        verbose_name="Fecha de Contabilización"
    )
    
    # Períodos cerrados
    locked = models.BooleanField(
        default=False, 
        verbose_name="Bloqueado",
        help_text="Bloquea modificaciones después de contabilizar"
    )
    
    class Meta:
        verbose_name = "Asiento Contable"
        verbose_name_plural = "Asientos Contables"
        ordering = ['-entry_date', '-created_at']
        indexes = [
            models.Index(fields=['entry_date', 'status']),
            models.Index(fields=['source_module', 'source_id']),
        ]
    
    def __str__(self):
        return f"{self.reference} - {self.entry_date}"
    
    def post(self, user):
        """Contabilizar asiento (solo si cuadra)"""
        if self.status != 'DRAFT':
            raise ValidationError('Solo se pueden contabilizar asientos en borrador')
        
        if self.locked:
            raise ValidationError('Asiento bloqueado, no se puede modificar')
        
        # Validar que cuadre
        total_debit = self.lines.aggregate(Sum('debit'))['debit__sum'] or 0
        total_credit = self.lines.aggregate(Sum('credit'))['credit__sum'] or 0
        
        if total_debit != total_credit:
            raise ValidationError(
                f'Asiento descuadrado: Débito={total_debit}, Crédito={total_credit}'
            )
        
        if not self.lines.exists():
            raise ValidationError('El asiento debe tener al menos una línea')
        
        self.status = 'POSTED'
        self.posted_by = user
        self.posted_at = timezone.now()
        self.locked = True
        self.save()
    
    def cancel(self, user):
        """Anular asiento"""
        if self.status == 'CANCELLED':
            raise ValidationError('El asiento ya está anulado')
        
        self.status = 'CANCELLED'
        self.save()


class JournalLine(models.Model):
    """
    Línea individual de asiento contable.
    
    Cada línea representa un débito o crédito a una cuenta específica.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    journal_entry = models.ForeignKey(
        JournalEntry, 
        related_name='lines', 
        on_delete=models.CASCADE,
        verbose_name="Asiento"
    )
    account = models.ForeignKey(
        ChartOfAccounts, 
        on_delete=models.PROTECT,
        verbose_name="Cuenta"
    )
    
    debit = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        default=0,
        verbose_name="Débito"
    )
    credit = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        default=0,
        verbose_name="Crédito"
    )
    
    third_party = models.ForeignKey(
        ThirdParty, 
        null=True, 
        blank=True, 
        on_delete=models.PROTECT,
        verbose_name="Tercero"
    )
    
    # Centro de costos para rentabilidad
    cost_center = models.ForeignKey(
        CostCenter, 
        null=True, 
        blank=True, 
        on_delete=models.PROTECT,
        verbose_name="Centro de Costo"
    )
    
    description = models.CharField(
        max_length=200, 
        blank=True,
        verbose_name="Descripción"
    )
    
    class Meta:
        verbose_name = "Línea de Asiento"
        verbose_name_plural = "Líneas de Asiento"
        constraints = [
            models.CheckConstraint(
                check=Q(debit__gte=0) & Q(credit__gte=0),
                name='positive_amounts'
            ),
            models.CheckConstraint(
                check=~(Q(debit__gt=0) & Q(credit__gt=0)),
                name='debit_or_credit_not_both'
            )
        ]
    
    def __str__(self):
        amount = self.debit if self.debit > 0 else self.credit
        type_label = "D" if self.debit > 0 else "C"
        return f"{self.account.code} - {type_label} ${amount}"


class Budget(models.Model):
    """
    Presupuesto mensual por cuenta con versionado (reforecast).
    
    Permite planificar y comparar presupuesto vs real.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    year = models.IntegerField(verbose_name="Año")
    month = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        verbose_name="Mes"
    )
    account = models.ForeignKey(
        ChartOfAccounts, 
        on_delete=models.PROTECT,
        verbose_name="Cuenta"
    )
    cost_center = models.ForeignKey(
        CostCenter, 
        null=True, 
        blank=True, 
        on_delete=models.PROTECT,
        verbose_name="Centro de Costo"
    )
    
    budgeted_amount = models.DecimalField(
        max_digits=12, 
        decimal_places=2,
        verbose_name="Monto Presupuestado"
    )
    
    # Versionado (para reforecast)
    version = models.IntegerField(
        default=1,
        verbose_name="Versión",
        help_text="1=original, 2+=reforecast"
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Versión Activa",
        help_text="Solo una versión puede estar activa por período"
    )
    
    notes = models.TextField(blank=True, verbose_name="Notas")
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        User, 
        on_delete=models.PROTECT,
        verbose_name="Creado Por"
    )
    
    class Meta:
        verbose_name = "Presupuesto"
        verbose_name_plural = "Presupuestos"
        unique_together = ('year', 'month', 'account', 'cost_center', 'version')
        ordering = ['-year', '-month', 'account']
        indexes = [
            models.Index(fields=['year', 'month', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.year}-{self.month:02d} {self.account.code} v{self.version}"


class AccountingPeriod(models.Model):
    """
    Control de períodos contables (cierre mensual).
    
    Permite cerrar períodos para evitar modificaciones.
    """
    
    year = models.IntegerField(verbose_name="Año")
    month = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        verbose_name="Mes"
    )
    closed = models.BooleanField(default=False, verbose_name="Cerrado")
    closed_at = models.DateTimeField(
        null=True, 
        blank=True,
        verbose_name="Fecha de Cierre"
    )
    closed_by = models.ForeignKey(
        User, 
        null=True, 
        blank=True, 
        on_delete=models.PROTECT,
        verbose_name="Cerrado Por"
    )
    
    class Meta:
        verbose_name = "Período Contable"
        verbose_name_plural = "Períodos Contables"
        unique_together = ('year', 'month')
        ordering = ['-year', '-month']
    
    def __str__(self):
        status = "Cerrado" if self.closed else "Abierto"
        return f"{self.year}-{self.month:02d} ({status})"


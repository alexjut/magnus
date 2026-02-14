from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.http import FileResponse
from .models import Quotation, QuotationItem
from .serializers import QuotationSerializer, QuotationListSerializer, QuotationItemSerializer


class QuotationViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de cotizaciones.
    
    Endpoints:
    - GET /quotations/ - Listar todas
    - POST /quotations/ - Crear nueva
    - GET /quotations/{id}/ - Ver detalle
    - PUT/PATCH /quotations/{id}/ - Actualizar
    - DELETE /quotations/{id}/ - Eliminar (soft delete)
    - POST /quotations/{id}/send/ - Enviar al cliente
    - POST /quotations/{id}/accept/ - Aceptar
    - POST /quotations/{id}/reject/ - Rechazar
    - GET /quotations/{id}/pdf/ - Descargar PDF
    """
    
    queryset = Quotation.objects.all().order_by('-quotation_date')
    permission_classes = [AllowAny]  # TODO: Cambiar a IsAuthenticated
    
    def get_serializer_class(self):
        """Usar serializer ligero para listados"""
        if self.action == 'list':
            return QuotationListSerializer
        return QuotationSerializer
    
    def perform_create(self, serializer):
        """Asignar usuario creador"""
        # TODO: Descomentar cuando tengamos auth
        # serializer.save(created_by=self.request.user)
        serializer.save()
    
    @action(detail=True, methods=['post'])
    def send(self, request, pk=None):
        """Enviar cotización al cliente por email"""
        quotation = self.get_object()
        
        try:
            # Cambiar estado a SENT
            quotation.send()  # FSM transition
            quotation.save()  # Persistir cambio de estado explícitamente
            
            # Enviar email con PDF adjunto
            from django.core.mail import EmailMessage
            from .services import QuotationService
            
            # Generar PDF
            pdf_buffer = QuotationService.generate_pdf(quotation)
            
            # Email del destinatario (usa el de la cotización o el de prueba)
            to_email = quotation.customer_email or 'ingaguilarsistemas@gmail.com'
            
            # Crear email
            email = EmailMessage(
                subject=f'Cotización {quotation.reference} - Magnus ERP',
                body=f'''
Estimado/a {quotation.get_customer_display()},

Adjunto encontrarás la cotización {quotation.reference} con los detalles solicitados.

Detalles de la cotización:
- Referencia: {quotation.reference}
- Fecha: {quotation.quotation_date}
- Válida hasta: {quotation.valid_until}
- Total: ${quotation.total_amount:,.0f} COP

Forma de pago: {quotation.payment_terms}
Tiempo de entrega: {quotation.delivery_time}

Quedamos atentos a cualquier consulta.

Saludos cordiales,
Magnus ERP
                ''',
                from_email='magnusinova800@gmail.com',
                to=[to_email]
            )
            
            # Adjuntar PDF
            email.attach(
                f'cotizacion-{quotation.reference}.pdf',
                pdf_buffer.getvalue(),
                'application/pdf'
            )
            
            # Enviar
            email.send(fail_silently=False)
            
            return Response({
                'status': quotation.status,
                'detail': f'Cotización {quotation.reference} enviada a {to_email}'
            })
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        """Aceptar cotización"""
        quotation = self.get_object()
        
        try:
            quotation.accept()  # FSM transition
            quotation.save()  # Persistir cambio de estado explícitamente
            return Response({
                'status': quotation.status,
                'detail': f'Cotización {quotation.reference} aceptada'
            })
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Rechazar cotización"""
        quotation = self.get_object()
        
        try:
            quotation.reject()  # FSM transition
            quotation.save()  # Persistir cambio de estado explícitamente
            return Response({
                'status': 'rejected',
                'detail': f'Cotización {quotation.reference} rechazada'
            })
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def pdf(self, request, pk=None):
        """Generar y descargar PDF de cotización"""
        quotation = self.get_object()
        
        try:
            from .services import QuotationService
            pdf_buffer = QuotationService.generate_pdf(quotation)
            
            response = FileResponse(pdf_buffer, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="cotizacion-{quotation.reference}.pdf"'
            return response
            
        except Exception as e:
            return Response({
                'error': f'Error generando PDF: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'])
    def from_products(self, request):
        """
        Crear cotización desde lista de productos.
        
        Payload:
        {
            "customer_id": "uuid",  // opcional
            "customer_name": "Cliente Temporal",  // si no hay customer_id
            "customer_tax_id": "123456",
            "products": [
                {"product_id": "uuid", "quantity": 60},
                {"product_id": "uuid", "quantity": 100}
            ]
        }
        """
        from .services import QuotationService
        
        try:
            quotation = QuotationService.create_from_products(
                customer_id=request.data.get('customer_id'),
                customer_data=request.data,
                products_data=request.data.get('products', [])
            )
            
            serializer = self.get_serializer(quotation)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)


class QuotationItemViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar items de cotización individualmente.
    Normalmente se manejan como nested dentro de Quotation,
    pero este endpoint permite CRUD individual si es necesario.
    """
    
    queryset = QuotationItem.objects.all()
    serializer_class = QuotationItemSerializer
    permission_classes = [AllowAny]

"""
Generador de PDF para cotizaciones Magnus ERP.
Usa ReportLab para crear PDFs profesionales.
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from io import BytesIO
from django.conf import settings
import os


class QuotationPDFGenerator:
    """Generador de PDF para cotizaciones"""
    
    @staticmethod
    def generate(quotation):
        """
        Generar PDF de cotización Magnus.
        
        Args:
            quotation: Instancia de Quotation
        
        Returns:
            BytesIO buffer con PDF
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.5*inch,
            leftMargin=0.5*inch,
            topMargin=0.5*inch,
            bottomMargin=0.5*inch
        )
        
        elements = []
        styles = getSampleStyleSheet()
        
        # Estilo personalizado para títulos
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=14,
            textColor=colors.HexColor('#2c3e50'),
            alignment=TA_CENTER,
            spaceAfter=12
        )
        
        # --- LOGO MAGNUS ---
        logo_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'magnus-logo.png')
        if os.path.exists(logo_path):
            logo = Image(logo_path, width=1.5*inch, height=1*inch)
            logo.hAlign = 'LEFT'
        else:
            logo = Paragraph('<b>MAGNUS ERP</b>', title_style)
        
        # --- ENCABEZADO MAGNUS ---
        header_data = [
            [
                logo,
                Paragraph('<b>COTIZACIÓN</b>', title_style),
                f'NO. {quotation.reference}'
            ],
            [
                'NIT 901706753-7',
                Paragraph('<b>FECHA</b>', styles['Normal']),
                quotation.quotation_date.strftime('%d/%m/%Y')
            ],
            [
                'Cel: 312 307 3700',
                Paragraph('<b>VÁLIDA HASTA</b>', styles['Normal']),
                quotation.valid_until.strftime('%d/%m/%Y')
            ],
            [
                '310 863 9670',
                '',
                ''
            ],
            [
                'magnusinova800@gmail.com',
                '',
                ''
            ]
        ]
        
        header_table = Table(header_data, colWidths=[2.5*inch, 2.5*inch, 2*inch])
        header_table.setStyle(TableStyle([
            # Estilo para celda de COTIZACIÓN
            ('BACKGROUND', (1, 0), (2, 0), colors.HexColor('#5a6c7d')),
            ('TEXTCOLOR', (1, 0), (2, 0), colors.whitesmoke),
            ('ALIGN', (1, 0), (2, 0), 'CENTER'),
            
            # Bordes
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('SPAN', (0, 0), (0, 0)),  # Logo ocupa su celda
        ]))
        elements.append(header_table)
        elements.append(Spacer(1, 0.2*inch))
        
        # --- DATOS DEL CLIENTE ---
        client_data = [
            ['CLIENTE', quotation.customer_name or '', 'CIUDAD', quotation.customer_city or ''],
            ['TELÉFONO', quotation.customer_phone or '', 'EMAIL', quotation.customer_email or ''],
            ['CÉDULA', quotation.customer_tax_id or '', 'OBSERVACIÓN', quotation.observations or ''],
        ]
        
        client_table = Table(client_data, colWidths=[1.2*inch, 2.5*inch, 1.2*inch, 2.1*inch])
        client_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
            ('BACKGROUND', (2, 0), (2, -1), colors.HexColor('#ecf0f1')),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(client_table)
        elements.append(Spacer(1, 0.2*inch))
        
        # --- ITEMS DE COTIZACIÓN ---
        items_data = [
            ['UNIDAD', 'DESCRIPCIÓN', 'CANTIDAD', 'VALOR UNIT.', 'TOTAL']
        ]
        
        for item in quotation.items.all().order_by('order'):
            items_data.append([
                item.unit,
                item.description,
                str(item.quantity),
                f'${item.unit_price:,.0f}',
                f'${item.line_total:,.0f}'
            ])
        
        items_table = Table(
            items_data,
            colWidths=[0.8*inch, 3*inch, 0.9*inch, 1.2*inch, 1.1*inch]
        )
        items_table.setStyle(TableStyle([
            # Encabezado
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#5a6c7d')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            
            # Datos
            ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(items_table)
        elements.append(Spacer(1, 0.2*inch))
        
        # --- TOTALES ---
        totals_data = [
            ['', '', '', 'SUBTOTAL', f'${quotation.subtotal:,.0f}'],
            ['', '', '', f'IVA {quotation.iva_percentage}%', f'${quotation.iva_amount:,.0f}'],
            ['', '', '', 'TOTAL', f'${quotation.total_amount:,.0f}'],
        ]
        
        totals_table = Table(
            totals_data,
            colWidths=[0.8*inch, 3*inch, 0.9*inch, 1.2*inch, 1.1*inch]
        )
        totals_table.setStyle(TableStyle([
            ('ALIGN', (3, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (3, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (3, -1), (-1, -1), 11),
            ('BACKGROUND', (3, -1), (-1, -1), colors.HexColor('#ecf0f1')),
            ('GRID', (3, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 0), (-1, -2), 8),
        ]))
        elements.append(totals_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # --- TÉRMINOS Y CONDICIONES ---
        terms_style = ParagraphStyle(
            'Terms',
            parent=styles['Normal'],
            fontSize=7,
            leading=10
        )
        
        elements.append(Paragraph(
            f"<b>VIGENCIA DE PRECIOS:</b> 15 Días",
            terms_style
        ))
        elements.append(Spacer(1, 0.05*inch))
        
        elements.append(Paragraph(
            f"<b>TIEMPO DE ENTREGA:</b> {quotation.delivery_time}",
            terms_style
        ))
        elements.append(Spacer(1, 0.05*inch))
        
        elements.append(Paragraph(
            f"<b>FORMA DE PAGO:</b> {quotation.payment_terms}",
            terms_style
        ))
        elements.append(Spacer(1, 0.05*inch))
        
        elements.append(Paragraph(
            "<b>CONSIGNACIONES O TRANSFERENCIAS:</b> BANCO COLPATRIA CTA ahorro #4532016690",
            terms_style
        ))
        elements.append(Spacer(1, 0.05*inch))
        
        elements.append(Paragraph(
            "DAVIPLATA: # 310 863 9670 NEQUI:# 3108639670 COLPATRIA CTA ahorro #4532016690",
            terms_style
        ))
        
        # Generar PDF
        doc.build(elements)
        
        # Resetear pointer del buffer
        buffer.seek(0)
        return buffer

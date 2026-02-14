import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { V1Service } from '../../../../api';

@Component({
    selector: 'app-quotation-list',
    standalone: true,
    imports: [CommonModule, RouterModule],
    templateUrl: './quotation-list.component.html',
    styleUrls: ['./quotation-list.component.scss']
})
export class QuotationListComponent implements OnInit {
    private v1Service = inject(V1Service);

    quotations: any[] = [];
    loading = true;

    ngOnInit() {
        this.loadQuotations();
    }

    loadQuotations() {
        this.loading = true;
        this.v1Service.v1QuotationsList().subscribe({
            next: (data: any) => {
                // Manejar respuesta paginada de Django REST Framework
                // Si data tiene 'results', es una respuesta paginada
                this.quotations = Array.isArray(data) ? data : (data.results || []);
                this.loading = false;
            },
            error: (err: any) => {
                console.error('Error loading quotations:', err);
                this.loading = false;
            }
        });
    }

    getStatusClass(status: string): string {
        const statusClasses: Record<string, string> = {
            'DRAFT': 'status-draft',
            'SENT': 'status-sent',
            'ACCEPTED': 'status-accepted',
            'REJECTED': 'status-rejected',
            'EXPIRED': 'status-expired'
        };
        return statusClasses[status] || '';
    }

    downloadPDF(quotationId: string) {
        // Descarga directa usando fetch (bypass del API client)
        const url = `http://localhost:8000/api/v1/quotations/${quotationId}/pdf/`;

        fetch(url)
            .then(response => {
                if (!response.ok) {
                    throw new Error('Error al descargar PDF');
                }
                return response.blob();
            })
            .then(blob => {
                const blobUrl = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = blobUrl;
                a.download = `cotizacion-${quotationId}.pdf`;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(blobUrl);
            })
            .catch((err: any) => {
                console.error('Error downloading PDF:', err);
                alert('Error al descargar PDF: ' + err.message);
            });
    }

    sendQuotation(quotationId: string) {
        if (confirm('¿Enviar cotización al cliente?')) {
            this.v1Service.v1QuotationsSendCreate(quotationId, {} as any).subscribe({
                next: () => {
                    alert('Cotización enviada correctamente');
                    this.loadQuotations();
                },
                error: (err: any) => {
                    console.error('Error sending quotation:', err);
                    alert('Error al enviar cotización');
                }
            });
        }
    }

    deleteQuotation(quotationId: string) {
        if (confirm('¿Eliminar esta cotización?')) {
            this.v1Service.v1QuotationsDestroy(quotationId).subscribe({
                next: () => {
                    this.loadQuotations();
                },
                error: (err: any) => {
                    console.error('Error deleting quotation:', err);
                    alert('Error al eliminar cotización');
                }
            });
        }
    }
}

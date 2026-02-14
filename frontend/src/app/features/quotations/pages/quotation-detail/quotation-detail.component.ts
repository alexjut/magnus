import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterModule } from '@angular/router';
import { V1Service } from '../../../../api';

@Component({
    selector: 'app-quotation-detail',
    standalone: true,
    imports: [CommonModule, RouterModule],
    templateUrl: './quotation-detail.component.html',
    styleUrls: ['./quotation-detail.component.scss']
})
export class QuotationDetailComponent implements OnInit {
    private v1Service = inject(V1Service);
    private route = inject(ActivatedRoute);

    quotation: any = null;
    loading = true;

    ngOnInit() {
        const id = this.route.snapshot.paramMap.get('id');
        if (id) {
            this.loadQuotation(id);
        }
    }

    loadQuotation(id: string) {
        this.loading = true;
        this.v1Service.v1QuotationsRetrieve(id).subscribe({
            next: (data) => {
                this.quotation = data;
                this.loading = false;
            },
            error: (err: any) => {
                console.error('Error loading quotation:', err);
                this.loading = false;
                alert('Error al cargar cotización');
            }
        });
    }

    downloadPDF() {
        if (!this.quotation) return;

        const url = `http://localhost:8000/api/v1/quotations/${this.quotation.id}/pdf/`;

        fetch(url)
            .then(response => {
                if (!response.ok) throw new Error('Error al descargar PDF');
                return response.blob();
            })
            .then(blob => {
                const blobUrl = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = blobUrl;
                a.download = `cotizacion-${this.quotation.reference}.pdf`;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(blobUrl);
            })
            .catch((err: any) => {
                console.error('Error downloading PDF:', err);
                alert('Error al descargar PDF');
            });
    }
}

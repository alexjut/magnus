import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { V1Service, Quotation } from '../../../api';

@Component({
    selector: 'app-quotation-list',
    standalone: true,
    imports: [CommonModule],
    templateUrl: './quotation-list.component.html',
})
export class QuotationListComponent implements OnInit {
    private apiService = inject(V1Service);
    quotations: Quotation[] = [];

    ngOnInit() {
        this.apiService.v1List().subscribe({
            next: (data: Quotation[]) => this.quotations = data,
            error: (err: any) => console.error('Failed to load quotations', err)
        });
    }
}

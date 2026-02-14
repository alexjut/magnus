import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { V1Service } from '../../../../api';

interface QuotationItem {
    product_id?: string;
    description: string;
    quantity: number;
    unit_price: number;
    line_total: number;
    unit: string;
}

@Component({
    selector: 'app-quotation-form',
    standalone: true,
    imports: [CommonModule, RouterModule, FormsModule],
    templateUrl: './quotation-form.component.html',
    styleUrls: ['./quotation-form.component.scss']
})
export class QuotationFormComponent implements OnInit {
    private v1Service = inject(V1Service);
    private router = inject(Router);

    customers: any[] = [];
    products: any[] = [];

    quotation = {
        customer: null as string | null,
        customer_name: '',
        customer_tax_id: '',
        customer_phone: '',
        customer_email: '',
        customer_city: '',
        payment_terms: '50% anticipo, 50% contra entrega',
        delivery_time: 'Según tiempo de producción (mínimo 20 días, máximo 75 días)',
        observations: '',
        iva_percentage: 19
    };

    items: QuotationItem[] = [];

    // Para agregar nuevos items
    newItem = {
        product: null as string | null,
        quantity: 1
    };

    subtotal = 0;
    iva = 0;
    total = 0;

    ngOnInit() {
        this.loadCustomers();
        this.loadProducts();
    }

    loadCustomers() {
        this.v1Service.v1SalesCustomersList().subscribe({
            next: (data: any) => this.customers = Array.isArray(data) ? data : (data.results || []),
            error: (err) => console.error('Error loading customers:', err)
        });
    }

    loadProducts() {
        this.v1Service.v1ProductsList().subscribe({
            next: (data: any) => this.products = Array.isArray(data) ? data : (data.results || []),
            error: (err) => console.error('Error loading products:', err)
        });
    }

    addProduct() {
        if (!this.newItem.product || this.newItem.quantity <= 0) {
            alert('Selecciona un producto y cantidad válida');
            return;
        }

        const product = this.products.find(p => p.id === this.newItem.product);
        if (!product) return;

        const item: QuotationItem = {
            product_id: product.id,
            description: product.name,
            quantity: this.newItem.quantity,
            unit_price: product.sale_price || 0,
            line_total: this.newItem.quantity * (product.sale_price || 0),
            unit: 'Unidad'
        };

        this.items.push(item);
        this.calculateTotals();

        // Reset
        this.newItem = { product: null, quantity: 1 };
    }

    removeItem(index: number) {
        this.items.splice(index, 1);
        this.calculateTotals();
    }

    calculateTotals() {
        this.subtotal = this.items.reduce((sum, item) => sum + item.line_total, 0);
        this.iva = this.subtotal * (this.quotation.iva_percentage / 100);
        this.total = this.subtotal + this.iva;
    }

    saveQuotation() {
        if (this.items.length === 0) {
            alert('Agrega al menos un producto a la cotización');
            return;
        }

        const payload = {
            ...this.quotation,
            items_data: this.items
        };

        this.v1Service.v1QuotationsCreate(payload as any).subscribe({
            next: (quotation) => {
                alert('Cotización creada correctamente');
                this.router.navigate(['/quotations']);
            },
            error: (err) => {
                console.error('Error creating quotation:', err);
                alert('Error al crear cotización');
            }
        });
    }
}

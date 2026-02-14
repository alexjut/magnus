import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { SalesService, Customer } from '../../services/sales.service';

@Component({
    selector: 'app-customer-list',
    standalone: true,
    imports: [CommonModule, FormsModule],
    templateUrl: './customer-list.component.html',
    styleUrls: ['./customer-list.component.scss']
})
export class CustomerListComponent implements OnInit {
    customers: Customer[] = [];
    isLoading = false;
    searchTerm = '';

    // Modal
    showModal = false;
    modalMode: 'create' | 'edit' = 'create';
    currentCustomer: Partial<Customer> = { customer_type: 'RETAIL' };

    constructor(private salesService: SalesService) { }

    ngOnInit(): void {
        this.loadCustomers();
    }

    loadCustomers(): void {
        this.isLoading = true;
        this.salesService.getCustomers().subscribe({
            next: (data: any) => {
                this.customers = Array.isArray(data) ? data : (data.results || []);
                this.isLoading = false;
            },
            error: (err) => {
                console.error(err);
                this.isLoading = false;
            }
        });
    }

    get filteredCustomers() {
        if (!this.searchTerm) return this.customers;
        const term = this.searchTerm.toLowerCase();
        return this.customers.filter(c =>
            c.name.toLowerCase().includes(term) ||
            c.tax_id.toLowerCase().includes(term)
        );
    }

    openCreateModal() {
        this.modalMode = 'create';
        this.currentCustomer = { customer_type: 'RETAIL' };
        this.showModal = true;
    }

    editCustomer(customer: Customer) {
        this.modalMode = 'edit';
        this.currentCustomer = { ...customer };
        this.showModal = true;
    }

    deleteCustomer(id: number) {
        if (confirm('Are you sure you want to delete this customer?')) {
            this.salesService.deleteCustomer(id).subscribe(() => this.loadCustomers());
        }
    }

    saveCustomer() {
        if (this.modalMode === 'create') {
            this.salesService.createCustomer(this.currentCustomer).subscribe(() => {
                this.closeModal();
                this.loadCustomers();
            });
        } else {
            if (this.currentCustomer.id) {
                this.salesService.updateCustomer(this.currentCustomer.id, this.currentCustomer).subscribe(() => {
                    this.closeModal();
                    this.loadCustomers();
                });
            }
        }
    }

    closeModal() {
        this.showModal = false;
    }
}

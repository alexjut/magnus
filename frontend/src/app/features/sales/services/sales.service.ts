import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import { environment } from '../../../../environments/environment';

// const environment = { apiUrl: '/api/v1' };

export interface Customer {
    id: number;
    name: string;
    tax_id: string;
    email?: string;
    phone?: string;
    customer_type: 'RETAIL' | 'WHOLESALE';
    address?: string;
    created_at?: string;
}

@Injectable({
    providedIn: 'root'
})
export class SalesService {
    private apiUrl = `${environment.apiUrl}/api/v1/sales`;

    constructor(private http: HttpClient) { }

    getCustomers(): Observable<Customer[]> {
        return this.http.get<Customer[]>(`${this.apiUrl}/customers/`);
    }

    createCustomer(customer: Partial<Customer>): Observable<Customer> {
        return this.http.post<Customer>(`${this.apiUrl}/customers/`, customer);
    }

    updateCustomer(id: number, customer: Partial<Customer>): Observable<Customer> {
        return this.http.patch<Customer>(`${this.apiUrl}/customers/${id}/`, customer);
    }

    deleteCustomer(id: number): Observable<void> {
        return this.http.delete<void>(`${this.apiUrl}/customers/${id}/`);
    }
}

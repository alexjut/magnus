import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../../environments/environment';

export interface Category {
    id: string;
    name: string;
    sku_prefix: string;
    description?: string;
}

export interface Color {
    id: string;
    name: string;
    hex_code: string;
    sku_code: string;
}

export interface Size {
    id: string;
    name: string;
    sku_code: string;
}

@Injectable({
    providedIn: 'root'
})
export class SkuService {
    private apiUrl = `${environment.apiUrl}`; // Assuming environment.apiUrl exists, usually /api/v1 or similar

    constructor(private http: HttpClient) { }

    getCategories(): Observable<Category[]> {
        return this.http.get<Category[]>(`${this.apiUrl}/api/v1/inventory/categories/`);
    }

    createCategory(category: Partial<Category>): Observable<Category> {
        return this.http.post<Category>(`${this.apiUrl}/api/v1/inventory/categories/`, category);
    }

    deleteCategory(id: string): Observable<void> {
        return this.http.delete<void>(`${this.apiUrl}/api/v1/inventory/categories/${id}/`);
    }

    getColors(): Observable<Color[]> {
        return this.http.get<Color[]>(`${this.apiUrl}/api/v1/inventory/colors/`);
    }

    createColor(color: Partial<Color>): Observable<Color> {
        return this.http.post<Color>(`${this.apiUrl}/api/v1/inventory/colors/`, color);
    }

    deleteColor(id: string): Observable<void> {
        return this.http.delete<void>(`${this.apiUrl}/api/v1/inventory/colors/${id}/`);
    }

    getSizes(): Observable<Size[]> {
        return this.http.get<Size[]>(`${this.apiUrl}/api/v1/inventory/sizes/`);
    }

    createSize(size: Partial<Size>): Observable<Size> {
        return this.http.post<Size>(`${this.apiUrl}/api/v1/inventory/sizes/`, size);
    }

    deleteSize(id: string): Observable<void> {
        return this.http.delete<void>(`${this.apiUrl}/api/v1/inventory/sizes/${id}/`);
    }
}

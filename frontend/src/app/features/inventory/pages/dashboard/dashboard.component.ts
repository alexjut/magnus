import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { V1Service } from '../../../../api';
import { RouterModule } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { environment } from '../../../../../environments/environment';

interface DashboardSummary {
    total_items: number;
    active_locations: number;
    inventory_value_cost: number;
    inventory_value_sale: number;
    potential_margin: number;
    raw_material_cost: number;
    low_stock_count: number;
    raw_materials_at_risk: number;
}

interface ProductionRisk {
    type: string;
    severity: 'HIGH' | 'MEDIUM' | 'LOW';
    message: string;
    affected_items: number;
}

interface CustomStats {
    customizable: {
        count: number;
        inventory_value_cost: number;
        margin_percentage: number;
    };
    standard: {
        count: number;
        inventory_value_cost: number;
        margin_percentage: number;
    };
    comparison: {
        customizable_margin_advantage: number;
    };
}

interface Insight {
    type: string;
    icon: string;
    message: string;
    priority: string;
}

@Component({
    selector: 'app-inventory-dashboard',
    standalone: true,
    imports: [CommonModule, RouterModule],
    templateUrl: './dashboard.component.html',
    styleUrls: ['./dashboard.component.scss']
})
export class InventoryDashboardComponent implements OnInit {
    private http = inject(HttpClient);

    // KPIs
    summary: DashboardSummary = {
        total_items: 0,
        active_locations: 0,
        inventory_value_cost: 0,
        inventory_value_sale: 0,
        potential_margin: 0,
        raw_material_cost: 0,
        low_stock_count: 0,
        raw_materials_at_risk: 0
    };

    // Production Risks
    productionRisks: ProductionRisk[] = [];

    // Custom Stats
    customStats: CustomStats | null = null;

    // Insights
    insights: Insight[] = [];

    // Top Movers
    topMovers: any[] = [];

    // Recent Movements
    recentMovements: any[] = [];

    // Loading
    loading = true;

    ngOnInit() {
        this.loadDashboardData();
    }

    loadDashboardData() {
        const baseUrl = `${environment.apiUrl}/api/v1/inventory/dashboard`;

        // Load Summary
        this.http.get<DashboardSummary>(`${baseUrl}/summary/?mode=sales`).subscribe({
            next: (data) => {
                this.summary = data;
            },
            error: (err) => console.error('Error loading summary:', err)
        });

        // Load Production Risks
        this.http.get<{ risks: ProductionRisk[] }>(`${baseUrl}/production-risks/`).subscribe({
            next: (data) => {
                this.productionRisks = data.risks;
            },
            error: (err) => console.error('Error loading risks:', err)
        });

        // Load Custom Stats
        this.http.get<CustomStats>(`${baseUrl}/custom-stats/`).subscribe({
            next: (data) => {
                this.customStats = data;
            },
            error: (err) => console.error('Error loading custom stats:', err)
        });

        // Load Insights
        this.http.get<{ insights: Insight[] }>(`${baseUrl}/insights/?type=sales`).subscribe({
            next: (data) => {
                this.insights = data.insights;
            },
            error: (err) => console.error('Error loading insights:', err)
        });

        // Load Top Movers
        this.http.get<any>(`${baseUrl}/top-movers/?type=sales&period=30d`).subscribe({
            next: (data) => {
                this.topMovers = Array.isArray(data) ? data : (data.results || []);
                this.loading = false;
            },
            error: (err) => {
                console.error('Error loading top movers:', err);
                this.loading = false;
            }
        });

        // Load Recent Movements
        this.http.get<any>(`${baseUrl}/recent-movements/?limit=5`).subscribe({
            next: (data) => {
                this.recentMovements = Array.isArray(data) ? data : (data.results || []);
            },
            error: (err) => console.error('Error loading movements:', err)
        });
    }

    getSeverityClass(severity: string): string {
        const map: { [key: string]: string } = {
            'HIGH': 'severity-high',
            'MEDIUM': 'severity-medium',
            'LOW': 'severity-low'
        };
        return map[severity] || 'severity-low';
    }

    getSeverityIcon(severity: string): string {
        const map: { [key: string]: string } = {
            'HIGH': '🔴',
            'MEDIUM': '🟡',
            'LOW': '🟢'
        };
        return map[severity] || '⚪';
    }

    getInsightClass(type: string): string {
        const map: { [key: string]: string } = {
            'success': 'insight-success',
            'warning': 'insight-warning',
            'info': 'insight-info',
            'error': 'insight-error'
        };
        return map[type] || 'insight-info';
    }
}

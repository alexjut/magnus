import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { TableModule } from 'primeng/table';
import { ButtonModule } from 'primeng/button';
import { TagModule } from 'primeng/tag';

@Component({
    selector: 'app-periods-list',
    standalone: true,
    imports: [CommonModule, TableModule, ButtonModule, TagModule],
    template: `
    <div class="page-container">
      <div class="page-header">
        <h1><i class="pi pi-calendar"></i> Períodos Contables</h1>
        <p class="subtitle">Control de cierres mensuales</p>
      </div>

      <div class="toolbar">
        <p-button label="Nuevo Período" icon="pi pi-plus" styleClass="p-button-success"></p-button>
      </div>

      <p-table [value]="periods" [loading]="loading" styleClass="p-datatable-sm" [paginator]="true" [rows]="12">
        <ng-template pTemplate="header">
          <tr>
            <th>Año</th>
            <th>Mes</th>
            <th>Estado</th>
            <th>Cerrado Por</th>
            <th>Fecha de Cierre</th>
            <th>Acciones</th>
          </tr>
        </ng-template>
        <ng-template pTemplate="body" let-period>
          <tr>
            <td><strong>{{ period.year }}</strong></td>
            <td>{{ getMonthName(period.month) }}</td>
            <td>
              <p-tag [value]="period.closed ? 'Cerrado' : 'Abierto'" 
                     [severity]="period.closed ? 'danger' : 'success'"></p-tag>
            </td>
            <td>{{ period.closed_by || '-' }}</td>
            <td>{{ period.closed_at ? (period.closed_at | date:'short') : '-' }}</td>
            <td>
              <p-button icon="pi pi-lock" styleClass="p-button-rounded p-button-text" 
                        [disabled]="period.closed"></p-button>
            </td>
          </tr>
        </ng-template>
        <ng-template pTemplate="emptymessage">
          <tr><td colspan="6" class="text-center">No hay períodos registrados</td></tr>
        </ng-template>
      </p-table>
    </div>
  `,
    styles: [`
    .page-container { padding: 2rem; }
    .page-header { margin-bottom: 2rem; }
    .page-header h1 { font-size: 2rem; font-weight: 700; color: var(--text-color); margin: 0 0 0.5rem 0; }
    .page-header h1 i { color: var(--primary-color); margin-right: 0.5rem; }
    .subtitle { color: var(--text-color-secondary); margin: 0; }
    .toolbar { margin-bottom: 1.5rem; }
    .text-center { text-align: center; padding: 2rem; color: var(--text-color-secondary); }
  `]
})
export class PeriodsListComponent implements OnInit {
    periods: any[] = [];
    loading = true;

    ngOnInit() {
        this.loadPeriods();
    }

    async loadPeriods() {
        try {
            const response = await fetch('http://localhost:8000/api/v1/accounting/periods/');
            this.periods = await response.json();
            this.loading = false;
        } catch (error) {
            console.error('Error loading periods:', error);
            this.loading = false;
        }
    }

    getMonthName(month: number): string {
        const months = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
            'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'];
        return months[month - 1] || month.toString();
    }
}

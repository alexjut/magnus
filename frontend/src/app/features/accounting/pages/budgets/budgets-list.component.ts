import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { TableModule } from 'primeng/table';
import { ButtonModule } from 'primeng/button';
import { TagModule } from 'primeng/tag';

@Component({
    selector: 'app-budgets-list',
    standalone: true,
    imports: [CommonModule, TableModule, ButtonModule, TagModule],
    template: `
    <div class="page-container">
      <div class="page-header">
        <h1><i class="pi pi-dollar"></i> Presupuestos</h1>
        <p class="subtitle">Planificación y control presupuestal</p>
      </div>

      <div class="toolbar">
        <p-button label="Nuevo Presupuesto" icon="pi pi-plus" styleClass="p-button-success"></p-button>
      </div>

      <p-table [value]="budgets" [loading]="loading" styleClass="p-datatable-sm" [paginator]="true" [rows]="10">
        <ng-template pTemplate="header">
          <tr>
            <th>Año</th>
            <th>Mes</th>
            <th>Cuenta</th>
            <th>Centro de Costo</th>
            <th>Monto Presupuestado</th>
            <th>Versión</th>
            <th>Estado</th>
            <th>Acciones</th>
          </tr>
        </ng-template>
        <ng-template pTemplate="body" let-budget>
          <tr>
            <td><strong>{{ budget.year }}</strong></td>
            <td>{{ getMonthName(budget.month) }}</td>
            <td>{{ budget.account }}</td>
            <td>{{ budget.cost_center || '-' }}</td>
            <td>{{ budget.budgeted_amount | currency:'COP':'symbol-narrow':'1.0-0' }}</td>
            <td>v{{ budget.version }}</td>
            <td>
              <p-tag [value]="budget.is_active ? 'Activa' : 'Inactiva'" 
                     [severity]="budget.is_active ? 'success' : 'secondary'"></p-tag>
            </td>
            <td>
              <p-button icon="pi pi-pencil" styleClass="p-button-rounded p-button-text"></p-button>
            </td>
          </tr>
        </ng-template>
        <ng-template pTemplate="emptymessage">
          <tr><td colspan="8" class="text-center">No hay presupuestos configurados</td></tr>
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
export class BudgetsListComponent implements OnInit {
    budgets: any[] = [];
    loading = true;

    ngOnInit() {
        this.loadBudgets();
    }

    async loadBudgets() {
        try {
            const response = await fetch('http://localhost:8000/api/v1/accounting/budgets/');
            this.budgets = await response.json();
            this.loading = false;
        } catch (error) {
            console.error('Error loading budgets:', error);
            this.loading = false;
        }
    }

    getMonthName(month: number): string {
        const months = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
            'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'];
        return months[month - 1] || month.toString();
    }
}

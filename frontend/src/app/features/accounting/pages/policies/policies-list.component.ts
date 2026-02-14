import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { TableModule } from 'primeng/table';
import { ButtonModule } from 'primeng/button';
import { CardModule } from 'primeng/card';

@Component({
    selector: 'app-policies-list',
    standalone: true,
    imports: [CommonModule, TableModule, ButtonModule, CardModule],
    template: `
    <div class="page-container">
      <div class="page-header">
        <h1><i class="pi pi-cog"></i> Políticas Contables</h1>
        <p class="subtitle">Configuración de criterios NIIF</p>
      </div>

      <div class="toolbar">
        <p-button label="Nueva Política" icon="pi pi-plus" styleClass="p-button-success"></p-button>
      </div>

      <p-table [value]="policies" [loading]="loading" styleClass="p-datatable-sm">
        <ng-template pTemplate="header">
          <tr>
            <th>Clave</th>
            <th>Valor</th>
            <th>Descripción</th>
            <th>Última Actualización</th>
            <th>Acciones</th>
          </tr>
        </ng-template>
        <ng-template pTemplate="body" let-policy>
          <tr>
            <td><strong>{{ policy.key }}</strong></td>
            <td>{{ policy.value }}</td>
            <td>{{ policy.description || '-' }}</td>
            <td>{{ policy.updated_at | date:'short' }}</td>
            <td>
              <p-button icon="pi pi-pencil" styleClass="p-button-rounded p-button-text"></p-button>
            </td>
          </tr>
        </ng-template>
        <ng-template pTemplate="emptymessage">
          <tr><td colspan="5" class="text-center">No hay políticas configuradas</td></tr>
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
export class PoliciesListComponent implements OnInit {
    policies: any[] = [];
    loading = true;

    ngOnInit() {
        this.loadPolicies();
    }

    async loadPolicies() {
        try {
            const response = await fetch('http://localhost:8000/api/v1/accounting/policies/');
            this.policies = await response.json();
            this.loading = false;
        } catch (error) {
            console.error('Error loading policies:', error);
            this.loading = false;
        }
    }
}

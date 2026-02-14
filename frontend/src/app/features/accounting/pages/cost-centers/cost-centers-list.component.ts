import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { TableModule } from 'primeng/table';
import { ButtonModule } from 'primeng/button';
import { InputTextModule } from 'primeng/inputtext';
import { TagModule } from 'primeng/tag';

@Component({
    selector: 'app-cost-centers-list',
    standalone: true,
    imports: [CommonModule, FormsModule, TableModule, ButtonModule, InputTextModule, TagModule],
    template: `
    <div class="page-container">
      <div class="page-header">
        <h1><i class="pi pi-chart-pie"></i> Centros de Costo</h1>
        <p class="subtitle">{{ centros.length }} centros de costo activos</p>
      </div>

      <div class="toolbar">
        <span class="p-input-icon-left">
          <i class="pi pi-search"></i>
          <input pInputText type="text" [(ngModel)]="searchTerm" placeholder="Buscar centro de costo..." />
        </span>
        <p-button label="Nuevo Centro" icon="pi pi-plus" styleClass="p-button-success"></p-button>
      </div>

      <p-table [value]="centros" [loading]="loading" styleClass="p-datatable-sm" [paginator]="true" [rows]="10">
        <ng-template pTemplate="header">
          <tr>
            <th>Código</th>
            <th>Nombre</th>
            <th>Categoría</th>
            <th>Descripción</th>
            <th>Estado</th>
            <th>Acciones</th>
          </tr>
        </ng-template>
        <ng-template pTemplate="body" let-centro>
          <tr>
            <td><strong>{{ centro.code }}</strong></td>
            <td>{{ centro.name }}</td>
            <td><p-tag [value]="centro.category || 'Sin categoría'" severity="info"></p-tag></td>
            <td>{{ centro.description || '-' }}</td>
            <td>
              <p-tag [value]="centro.active ? 'Activo' : 'Inactivo'" [severity]="centro.active ? 'success' : 'danger'"></p-tag>
            </td>
            <td>
              <p-button icon="pi pi-pencil" styleClass="p-button-rounded p-button-text"></p-button>
            </td>
          </tr>
        </ng-template>
        <ng-template pTemplate="emptymessage">
          <tr><td colspan="6" class="text-center">No se encontraron centros de costo</td></tr>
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
    .toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; gap: 1rem; }
    .toolbar input { width: 300px; }
    .text-center { text-align: center; padding: 2rem; color: var(--text-color-secondary); }
  `]
})
export class CostCentersListComponent implements OnInit {
    centros: any[] = [];
    loading = true;
    searchTerm = '';

    ngOnInit() {
        this.loadCentros();
    }

    async loadCentros() {
        try {
            const response = await fetch('http://localhost:8000/api/v1/accounting/cost-centers/');
            this.centros = await response.json();
            this.loading = false;
        } catch (error) {
            console.error('Error loading cost centers:', error);
            this.loading = false;
        }
    }
}

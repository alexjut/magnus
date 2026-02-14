import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { TableModule } from 'primeng/table';
import { ButtonModule } from 'primeng/button';
import { InputTextModule } from 'primeng/inputtext';
import { TagModule } from 'primeng/tag';

@Component({
  selector: 'app-third-parties-list',
  standalone: true,
  imports: [CommonModule, FormsModule, TableModule, ButtonModule, InputTextModule, TagModule],
  template: `
    <div class="page-container">
      <div class="page-header">
        <h1><i class="pi pi-users"></i> Terceros</h1>
        <p class="subtitle">{{ terceros.length }} terceros registrados</p>
      </div>

      <div class="toolbar">
        <span class="p-input-icon-left">
          <i class="pi pi-search"></i>
          <input pInputText type="text" [(ngModel)]="searchTerm" placeholder="Buscar por NIT o nombre..." />
        </span>
        <p-button label="Nuevo Tercero" icon="pi pi-plus" styleClass="p-button-success"></p-button>
      </div>

      <p-table [value]="terceros" [loading]="loading" styleClass="p-datatable-sm" [paginator]="true" [rows]="10">
        <ng-template pTemplate="header">
          <tr>
            <th>NIT/Cédula</th>
            <th>Nombre</th>
            <th>Tipo</th>
            <th>Estado</th>
            <th>Acciones</th>
          </tr>
        </ng-template>
        <ng-template pTemplate="body" let-tercero>
          <tr>
            <td><strong>{{ tercero.tax_id }}</strong></td>
            <td>{{ tercero.name }}</td>
            <td>
              <p-tag [value]="getTypeLabel(tercero.type)" [severity]="getTypeSeverity(tercero.type)"></p-tag>
            </td>
            <td>
              <p-tag [value]="tercero.active ? 'Activo' : 'Inactivo'" [severity]="tercero.active ? 'success' : 'danger'"></p-tag>
            </td>
            <td>
              <p-button icon="pi pi-pencil" styleClass="p-button-rounded p-button-text"></p-button>
            </td>
          </tr>
        </ng-template>
        <ng-template pTemplate="emptymessage">
          <tr><td colspan="5" class="text-center">No se encontraron terceros</td></tr>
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
export class ThirdPartiesListComponent implements OnInit {
  terceros: any[] = [];
  loading = true;
  searchTerm = '';

  ngOnInit() {
    this.loadTerceros();
  }

  async loadTerceros() {
    try {
      const response = await fetch('http://localhost:8000/api/v1/accounting/third-parties/');
      this.terceros = await response.json();
      this.loading = false;
    } catch (error) {
      console.error('Error loading terceros:', error);
      this.loading = false;
    }
  }

  getTypeLabel(type: string): string {
    const labels: any = {
      'CUSTOMER': 'Cliente',
      'SUPPLIER': 'Proveedor',
      'EMPLOYEE': 'Empleado',
      'OTHER': 'Otro'
    };
    return labels[type] || type;
  }

  getTypeSeverity(type: string): 'success' | 'info' | 'warning' | 'secondary' {
    const severities: Record<string, 'success' | 'info' | 'warning' | 'secondary'> = {
      'CUSTOMER': 'success',
      'SUPPLIER': 'info',
      'EMPLOYEE': 'warning',
      'OTHER': 'secondary'
    };
    return severities[type] || 'secondary';
  }
}

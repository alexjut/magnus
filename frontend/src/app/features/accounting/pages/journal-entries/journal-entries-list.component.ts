import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-journal-entries-list',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule],
  template: `
    <div class="page-container">
      <div class="page-header">
        <h1>📝 Asientos Contables</h1>
        <p class="subtitle">{{ filteredEntries.length }} asientos registrados</p>
      </div>
      
      <div class="filters">
        <input 
          type="text" 
          [(ngModel)]="searchTerm" 
          (input)="filterEntries()"
          placeholder="Buscar por referencia..."
          class="search-input"
        />
        
        <select [(ngModel)]="selectedStatus" (change)="filterEntries()" class="filter-select">
          <option value="">Todos los estados</option>
          <option value="DRAFT">Borrador</option>
          <option value="POSTED">Contabilizado</option>
          <option value="CANCELLED">Anulado</option>
        </select>
      </div>

      <div class="entries-table" *ngIf="!loading">
        <table>
          <thead>
            <tr>
              <th>Referencia</th>
              <th>Fecha</th>
              <th>Descripción</th>
              <th>Estado</th>
              <th>Creado Por</th>
            </tr>
          </thead>
          <tbody>
            <tr *ngFor="let entry of filteredEntries">
              <td><strong>{{ entry.reference }}</strong></td>
              <td>{{ entry.entry_date }}</td>
              <td>{{ entry.description }}</td>
              <td>
                <span class="status-badge" [class]="'status-' + entry.status.toLowerCase()">
                  {{ getStatusLabel(entry.status) }}
                </span>
              </td>
              <td>{{ entry.created_by_name }}</td>
            </tr>
          </tbody>
        </table>
        
        <p *ngIf="filteredEntries.length === 0" class="no-results">
          No se encontraron asientos contables
        </p>
      </div>

      <div class="loading" *ngIf="loading">
        <p>Cargando asientos...</p>
      </div>
    </div>
  `,
  styles: [`
    .page-container {
      padding: 32px;
      max-width: 1600px;
      margin: 0 auto;
    }

    .page-header {
      margin-bottom: 32px;
    }

    .page-header h1 {
      color: #f8fafc;
      margin: 0 0 8px 0;
      font-size: 32px;
      font-weight: 700;
    }

    .subtitle {
      color: #94a3b8;
      margin: 0;
      font-size: 16px;
    }

    .filters {
      display: flex;
      gap: 16px;
      margin-bottom: 24px;
    }

    .search-input,
    .filter-select {
      padding: 12px 16px;
      border: 1px solid rgba(255, 255, 255, 0.1);
      border-radius: 8px;
      font-size: 14px;
      background: rgba(30, 41, 59, 0.5);
      color: #f8fafc;
      transition: all 0.2s ease;
    }

    .search-input:focus,
    .filter-select:focus {
      outline: none;
      border-color: #6366f1;
      background: rgba(30, 41, 59, 0.8);
    }

    .search-input::placeholder {
      color: #64748b;
    }

    .search-input {
      flex: 1;
    }

    .filter-select {
      min-width: 200px;
    }

    .filter-select option {
      background: #1e293b;
      color: #f8fafc;
    }

    .entries-table {
      background: #1e293b;
      border-radius: 12px;
      overflow: hidden;
      border: 1px solid rgba(255, 255, 255, 0.1);
    }

    table {
      width: 100%;
      border-collapse: collapse;
    }

    thead {
      background: #0f172a;
    }

    th {
      padding: 16px 20px;
      text-align: left;
      font-weight: 600;
      font-size: 13px;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: #94a3b8;
      border-bottom: 2px solid rgba(99, 102, 241, 0.3);
    }

    td {
      padding: 16px 20px;
      text-align: left;
      color: #e2e8f0;
      border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    }

    tbody tr {
      transition: all 0.2s ease;
    }

    tbody tr:hover {
      background: rgba(99, 102, 241, 0.1);
    }

    tbody tr:last-child td {
      border-bottom: none;
    }

    td strong {
      color: #6366f1;
      font-weight: 700;
    }

    .status-badge {
      padding: 6px 12px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 600;
      display: inline-block;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }

    .status-draft {
      background: rgba(251, 146, 60, 0.2);
      color: #fb923c;
      border: 1px solid rgba(251, 146, 60, 0.3);
    }

    .status-posted {
      background: rgba(34, 197, 94, 0.2);
      color: #4ade80;
      border: 1px solid rgba(34, 197, 94, 0.3);
    }

    .status-cancelled {
      background: rgba(100, 116, 139, 0.2);
      color: #94a3b8;
      border: 1px solid rgba(100, 116, 139, 0.3);
    }

    .no-results {
      padding: 60px;
      text-align: center;
      color: #64748b;
      font-size: 16px;
    }

    .loading {
      text-align: center;
      padding: 80px;
      color: #94a3b8;
      font-size: 16px;
    }

    @media (max-width: 768px) {
      .page-container {
        padding: 16px;
      }

      .filters {
        flex-direction: column;
      }

      table {
        font-size: 13px;
      }

      th, td {
        padding: 12px;
      }
    }
  `]
})
export class JournalEntriesListComponent implements OnInit {
  entries: any[] = [];
  filteredEntries: any[] = [];
  loading = true;
  searchTerm = '';
  selectedStatus = '';

  ngOnInit() {
    this.loadEntries();
  }

  async loadEntries() {
    try {
      const response = await fetch('http://localhost:8000/api/v1/accounting/journal-entries/');
      const data = await response.json();
      this.entries = data;
      this.filteredEntries = data;
      this.loading = false;
    } catch (error) {
      console.error('Error loading journal entries:', error);
      this.loading = false;
      alert('Error al cargar asientos contables');
    }
  }

  filterEntries() {
    this.filteredEntries = this.entries.filter(entry => {
      const matchesSearch = entry.reference.toLowerCase().includes(this.searchTerm.toLowerCase()) ||
        entry.description.toLowerCase().includes(this.searchTerm.toLowerCase());
      const matchesStatus = !this.selectedStatus || entry.status === this.selectedStatus;
      return matchesSearch && matchesStatus;
    });
  }

  getStatusLabel(status: string): string {
    const labels: any = {
      'DRAFT': 'Borrador',
      'POSTED': 'Contabilizado',
      'CANCELLED': 'Anulado'
    };
    return labels[status] || status;
  }
}

import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-chart-of-accounts-list',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule],
  template: `
    <div class="page-container">
      <div class="page-header">
        <h1>📊 Plan de Cuentas</h1>
        <p class="subtitle">{{ filteredAccounts.length }} cuentas contables</p>
      </div>
      
      <div class="filters">
        <input 
          type="text" 
          [(ngModel)]="searchTerm" 
          (input)="filterAccounts()"
          placeholder="Buscar cuenta..."
          class="search-input"
        />
        
        <select [(ngModel)]="selectedType" (change)="filterAccounts()" class="filter-select">
          <option value="">Todos los tipos</option>
          <option value="ASSET">Activo</option>
          <option value="LIABILITY">Pasivo</option>
          <option value="EQUITY">Patrimonio</option>
          <option value="INCOME">Ingreso</option>
          <option value="COST">Costo</option>
          <option value="EXPENSE">Gasto</option>
        </select>
      </div>

      <div class="accounts-table" *ngIf="!loading">
        <table>
          <thead>
            <tr>
              <th>Código</th>
              <th>Nombre</th>
              <th>Tipo</th>
              <th>Naturaleza</th>
              <th>Nivel</th>
              <th>Estado</th>
              <th>Acciones</th>
            </tr>
          </thead>
          <tbody>
            <tr *ngFor="let account of filteredAccounts">
              <td><strong>{{ account.code }}</strong></td>
              <td>{{ account.name }}</td>
              <td>
                <span class="badge" [class]="'badge-' + account.account_type.toLowerCase()">
                  {{ getTypeLabel(account.account_type) }}
                </span>
              </td>
              <td>{{ account.nature === 'D' ? 'Débito' : 'Crédito' }}</td>
              <td>{{ account.level }}</td>
              <td>
                <span class="status" [class.active]="account.active">
                  {{ account.active ? 'Activa' : 'Inactiva' }}
                </span>
              </td>
              <td>
                <button class="btn-edit" (click)="editAccount(account)" title="Editar">
                  ✏️
                </button>
              </td>
            </tr>
          </tbody>
        </table>
        
        <p *ngIf="filteredAccounts.length === 0" class="no-results">
          No se encontraron cuentas
        </p>
      </div>

      <div class="loading" *ngIf="loading">
        <p>Cargando plan de cuentas...</p>
      </div>

      <!-- Edit Modal -->
      <div class="modal-overlay" *ngIf="showEditModal" (click)="closeModal()">
        <div class="modal-content" (click)="$event.stopPropagation()">
          <div class="modal-header">
            <h2>Editar Cuenta</h2>
            <button class="btn-close" (click)="closeModal()">×</button>
          </div>

          <div class="modal-body" *ngIf="editingAccount">
            <div class="form-field">
              <label>Código:</label>
              <input type="text" [(ngModel)]="editingAccount.code" disabled />
            </div>

            <div class="form-field">
              <label>Nombre:</label>
              <input type="text" [(ngModel)]="editingAccount.name" />
            </div>

            <div class="form-field">
              <label>Tipo:</label>
              <select [(ngModel)]="editingAccount.account_type">
                <option value="ASSET">Activo</option>
                <option value="LIABILITY">Pasivo</option>
                <option value="EQUITY">Patrimonio</option>
                <option value="INCOME">Ingreso</option>
                <option value="COST">Costo</option>
                <option value="EXPENSE">Gasto</option>
              </select>
            </div>

            <div class="form-field">
              <label>Naturaleza:</label>
              <select [(ngModel)]="editingAccount.nature">
                <option value="D">Débito</option>
                <option value="C">Crédito</option>
              </select>
            </div>

            <div class="form-field">
              <label>Nivel:</label>
              <input type="number" [(ngModel)]="editingAccount.level" />
            </div>

            <div class="form-field checkbox-field">
              <input type="checkbox" id="active" [(ngModel)]="editingAccount.active" />
              <label for="active">Activa</label>
            </div>
          </div>

          <div class="modal-footer">
            <button class="btn-cancel" (click)="closeModal()">Cancelar</button>
            <button class="btn-save" (click)="saveAccount()">Guardar</button>
          </div>
        </div>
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

    .accounts-table {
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

    .badge {
      padding: 6px 12px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 600;
      display: inline-block;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }

    .badge-asset { 
      background: rgba(59, 130, 246, 0.2); 
      color: #60a5fa; 
      border: 1px solid rgba(59, 130, 246, 0.3);
    }
    
    .badge-liability { 
      background: rgba(239, 68, 68, 0.2); 
      color: #f87171; 
      border: 1px solid rgba(239, 68, 68, 0.3);
    }
    
    .badge-equity { 
      background: rgba(168, 85, 247, 0.2); 
      color: #c084fc; 
      border: 1px solid rgba(168, 85, 247, 0.3);
    }
    
    .badge-income { 
      background: rgba(34, 197, 94, 0.2); 
      color: #4ade80; 
      border: 1px solid rgba(34, 197, 94, 0.3);
    }
    
    .badge-cost { 
      background: rgba(249, 115, 22, 0.2); 
      color: #fb923c; 
      border: 1px solid rgba(249, 115, 22, 0.3);
    }
    
    .badge-expense { 
      background: rgba(220, 38, 38, 0.2); 
      color: #ef4444; 
      border: 1px solid rgba(220, 38, 38, 0.3);
    }

    .status {
      color: #64748b;
      font-weight: 500;
    }

    .status.active {
      color: #22c55e;
      font-weight: 600;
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

    /* Edit Button */
    .btn-edit {
      background: transparent;
      border: none;
      cursor: pointer;
      font-size: 18px;
      padding: 8px;
      transition: transform 0.2s;
    }

    .btn-edit:hover {
      transform: scale(1.2);
    }

    /* Modal Styles */
    .modal-overlay {
      position: fixed;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: rgba(0, 0, 0, 0.7);
      display: flex;
      align-items: center;
      justify-content: center;
      z-index: 1000;
    }

    .modal-content {
      background: #1e293b;
      border-radius: 12px;
      width: 90%;
      max-width: 600px;
      max-height: 90vh;
      overflow-y: auto;
      box-shadow: 0 25px 50px rgba(0, 0, 0, 0.5);
    }

    .modal-header {
      padding: 24px;
      border-bottom: 1px solid #334155;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .modal-header h2 {
      margin: 0;
      color: #f1f5f9;
      font-size: 24px;
    }

    .btn-close {
      background: transparent;
      border: none;
      color: #94a3b8;
      font-size: 32px;
      cursor: pointer;
      padding: 0;
      width: 32px;
      height: 32px;
      display: flex;
      align-items: center;
      justify-content: center;
      border-radius: 4px;
      transition: all 0.2s;
    }

    .btn-close:hover {
      background: #334155;
      color: #f1f5f9;
    }

    .modal-body {
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 20px;
    }

    .form-field {
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    .form-field label {
      color: #cbd5e1;
      font-weight: 600;
      font-size: 14px;
    }

    .form-field input,
    .form-field select {
      background: #0f172a;
      border: 1px solid #334155;
      border-radius: 8px;
      padding: 12px;
      color: #f1f5f9;
      font-size: 16px;
    }

    .form-field input:disabled {
      opacity: 0.5;
      cursor: not-allowed;
    }

    .form-field input:focus,
    .form-field select:focus {
      outline: none;
      border-color: #6366f1;
    }

    .checkbox-field {
      flex-direction: row;
      align-items: center;
      gap: 12px;
    }

    .checkbox-field input[type="checkbox"] {
      width: 20px;
      height: 20px;
      cursor: pointer;
    }

    .checkbox-field label {
      margin: 0;
      cursor: pointer;
    }

    .modal-footer {
      padding: 24px;
      border-top: 1px solid #334155;
      display: flex;
      justify-content: flex-end;
      gap: 12px;
    }

    .btn-cancel,
    .btn-save {
      padding: 12px 24px;
      border-radius: 8px;
      font-size: 16px;
      font-weight: 600;
      cursor: pointer;
      border: none;
      transition: all 0.2s;
    }

    .btn-cancel {
      background: #334155;
      color: #cbd5e1;
    }

    .btn-cancel:hover {
      background: #475569;
    }

    .btn-save {
      background: #6366f1;
      color: white;
    }

    .btn-save:hover {
      background: #4f46e5;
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

      .modal-content {
        width: 95%;
      }
    }
  `]
})
export class ChartOfAccountsListComponent implements OnInit {
  accounts: any[] = [];
  filteredAccounts: any[] = [];
  loading = true;
  searchTerm = '';
  selectedType = '';

  // Modal state
  showEditModal = false;
  editingAccount: any = null;

  ngOnInit() {
    this.loadAccounts();
  }

  async loadAccounts() {
    try {
      const response = await fetch('http://localhost:8000/api/v1/accounting/chart-of-accounts/');
      const data = await response.json();
      this.accounts = data;
      this.filteredAccounts = data;
      this.loading = false;
    } catch (error) {
      console.error('Error loading accounts:', error);
      this.loading = false;
      alert('Error al cargar el plan de cuentas');
    }
  }

  filterAccounts() {
    this.filteredAccounts = this.accounts.filter(account => {
      const matchesSearch = account.code.toLowerCase().includes(this.searchTerm.toLowerCase()) ||
        account.name.toLowerCase().includes(this.searchTerm.toLowerCase());
      const matchesType = !this.selectedType || account.account_type === this.selectedType;
      return matchesSearch && matchesType;
    });
  }

  getTypeLabel(type: string): string {
    const labels: any = {
      'ASSET': 'Activo',
      'LIABILITY': 'Pasivo',
      'EQUITY': 'Patrimonio',
      'INCOME': 'Ingreso',
      'COST': 'Costo',
      'EXPENSE': 'Gasto'
    };
    return labels[type] || type;
  }

  editAccount(account: any) {
    this.editingAccount = { ...account };
    this.showEditModal = true;
  }

  closeModal() {
    this.showEditModal = false;
    this.editingAccount = null;
  }

  async saveAccount() {
    if (!this.editingAccount) return;

    try {
      const response = await fetch(
        `http://localhost:8000/api/v1/accounting/chart-of-accounts/${this.editingAccount.code}/`,
        {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(this.editingAccount)
        }
      );

      if (response.ok) {
        const updatedAccount = await response.json();
        const index = this.accounts.findIndex(a => a.code === updatedAccount.code);
        if (index !== -1) {
          this.accounts[index] = updatedAccount;
        }
        this.filterAccounts();
        this.closeModal();
        alert('Cuenta actualizada correctamente');
      } else {
        alert('Error al actualizar la cuenta');
      }
    } catch (error) {
      console.error('Error saving account:', error);
      alert('Error al guardar los cambios');
    }
  }
}

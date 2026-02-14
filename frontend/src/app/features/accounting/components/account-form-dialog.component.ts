import { Component, EventEmitter, Input, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { DialogModule } from 'primeng/dialog';
import { ButtonModule } from 'primeng/button';
import { InputTextModule } from 'primeng/inputtext';
import { DropdownModule } from 'primeng/dropdown';
import { CheckboxModule } from 'primeng/checkbox';

@Component({
    selector: 'app-account-form-dialog',
    standalone: true,
    imports: [CommonModule, FormsModule, DialogModule, ButtonModule, InputTextModule, DropdownModule, CheckboxModule],
    template: `
    <p-dialog 
      [header]="account?.code ? 'Editar Cuenta' : 'Nueva Cuenta'" 
      [(visible)]="visible" 
      [modal]="true"
      [style]="{width: '600px'}"
      (onHide)="onCancel()">
      
      <div class="form-grid">
        <div class="field">
          <label for="code">Código *</label>
          <input pInputText id="code" [(ngModel)]="formData.code" [disabled]="isEdit" class="w-full" />
        </div>

        <div class="field">
          <label for="name">Nombre *</label>
          <input pInputText id="name" [(ngModel)]="formData.name" class="w-full" />
        </div>

        <div class="field">
          <label for="type">Tipo de Cuenta *</label>
          <p-dropdown 
            id="type"
            [(ngModel)]="formData.account_type" 
            [options]="accountTypes" 
            optionLabel="label" 
            optionValue="value"
            placeholder="Seleccione tipo"
            class="w-full">
          </p-dropdown>
        </div>

        <div class="field">
          <label for="nature">Naturaleza *</label>
          <p-dropdown 
            id="nature"
            [(ngModel)]="formData.nature" 
            [options]="natures" 
            optionLabel="label" 
            optionValue="value"
            placeholder="Seleccione naturaleza"
            class="w-full">
          </p-dropdown>
        </div>

        <div class="field">
          <label for="level">Nivel</label>
          <input pInputText id="level" type="number" [(ngModel)]="formData.level" class="w-full" />
        </div>

        <div class="field checkbox-field">
          <p-checkbox id="active" [(ngModel)]="formData.active" [binary]="true"></p-checkbox>
          <label for="active">Activa</label>
        </div>

        <div class="field checkbox-field">
          <p-checkbox id="fixed" [(ngModel)]="formData.is_fixed_cost" [binary]="true"></p-checkbox>
          <label for="fixed">Costo Fijo</label>
        </div>

        <div class="field checkbox-field">
          <p-checkbox id="variable" [(ngModel)]="formData.is_variable_cost" [binary]="true"></p-checkbox>
          <label for="variable">Costo Variable</label>
        </div>
      </div>

      <ng-template pTemplate="footer">
        <p-button label="Cancelar" icon="pi pi-times" (onClick)="onCancel()" styleClass="p-button-text"></p-button>
        <p-button label="Guardar" icon="pi pi-check" (onClick)="onSave()" [loading]="saving"></p-button>
      </ng-template>
    </p-dialog>
  `,
    styles: [`
    .form-grid {
      display: grid;
      gap: 1.5rem;
    }

    .field {
      display: flex;
      flex-direction: column;
      gap: 0.5rem;
    }

    .checkbox-field {
      flex-direction: row;
      align-items: center;
      gap: 0.75rem;
    }

    .checkbox-field label {
      margin: 0;
    }

    label {
      font-weight: 600;
      color: var(--text-color);
    }

    ::ng-deep .w-full {
      width: 100%;
    }
  `]
})
export class AccountFormDialogComponent {
    @Input() visible = false;
    @Input() account: any = null;
    @Output() visibleChange = new EventEmitter<boolean>();
    @Output() onSaved = new EventEmitter<any>();

    formData: any = {};
    saving = false;
    isEdit = false;

    accountTypes = [
        { label: 'Activo', value: 'ASSET' },
        { label: 'Pasivo', value: 'LIABILITY' },
        { label: 'Patrimonio', value: 'EQUITY' },
        { label: 'Ingreso', value: 'INCOME' },
        { label: 'Costo', value: 'COST' },
        { label: 'Gasto', value: 'EXPENSE' }
    ];

    natures = [
        { label: 'Débito', value: 'D' },
        { label: 'Crédito', value: 'C' }
    ];

    ngOnChanges() {
        if (this.account) {
            this.formData = { ...this.account };
            this.isEdit = true;
        } else {
            this.formData = {
                code: '',
                name: '',
                account_type: 'ASSET',
                nature: 'D',
                level: 1,
                active: true,
                is_fixed_cost: false,
                is_variable_cost: false,
                fiscal_code: '',
                reporting_group: ''
            };
            this.isEdit = false;
        }
    }

    async onSave() {
        this.saving = true;
        try {
            const url = this.isEdit
                ? `http://localhost:8000/api/v1/accounting/chart-of-accounts/${this.formData.code}/`
                : 'http://localhost:8000/api/v1/accounting/chart-of-accounts/';

            const method = this.isEdit ? 'PUT' : 'POST';

            const response = await fetch(url, {
                method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(this.formData)
            });

            if (response.ok) {
                const data = await response.json();
                this.onSaved.emit(data);
                this.visible = false;
                this.visibleChange.emit(false);
            } else {
                alert('Error al guardar la cuenta');
            }
        } catch (error) {
            console.error('Error saving account:', error);
            alert('Error al guardar la cuenta');
        } finally {
            this.saving = false;
        }
    }

    onCancel() {
        this.visible = false;
        this.visibleChange.emit(false);
    }
}

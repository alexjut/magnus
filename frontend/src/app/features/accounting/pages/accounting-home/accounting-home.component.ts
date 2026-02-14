import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { CardModule } from 'primeng/card';
import { ButtonModule } from 'primeng/button';
import { TagModule } from 'primeng/tag';

interface AccountingSection {
    key: string;
    name: string;
    description: string;
    icon: string;
    route: string;
    status: 'active' | 'coming-soon';
}

@Component({
    selector: 'app-accounting-home',
    standalone: true,
    imports: [CommonModule, RouterModule, CardModule, ButtonModule, TagModule],
    template: `
    <div class="accounting-home">
      <div class="header">
        <h1><i class="pi pi-book"></i> Contabilidad</h1>
        <p class="subtitle">Gestión contable y financiera</p>
      </div>

      <div class="sections-grid">
        <p-card *ngFor="let section of sections" styleClass="section-card">
          <ng-template pTemplate="header">
            <div class="card-header">
              <i [class]="'pi ' + section.icon"></i>
            </div>
          </ng-template>
          
          <div class="card-content">
            <h3>{{ section.name }}</h3>
            <p>{{ section.description }}</p>
            
            <p-tag *ngIf="section.status === 'coming-soon'" 
                   value="Próximamente" 
                   severity="warning"
                   styleClass="mt-2"></p-tag>
          </div>
          
          <ng-template pTemplate="footer">
            <p-button 
              label="Acceder" 
              icon="pi pi-arrow-right"
              [routerLink]="section.route"
              [disabled]="section.status === 'coming-soon'"
              styleClass="w-full">
            </p-button>
          </ng-template>
        </p-card>
      </div>
    </div>
  `,
    styles: [`
    .accounting-home {
      padding: 2rem;
      max-width: 1400px;
      margin: 0 auto;
    }

    .header {
      text-align: center;
      margin-bottom: 3rem;
    }

    .header h1 {
      font-size: 2.5rem;
      font-weight: 700;
      color: var(--text-color);
      margin: 0 0 0.5rem 0;
    }

    .header h1 i {
      color: var(--primary-color);
      margin-right: 0.5rem;
    }

    .subtitle {
      color: var(--text-color-secondary);
      font-size: 1.2rem;
      margin: 0;
    }

    .sections-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
      gap: 2rem;
    }

    ::ng-deep .section-card {
      height: 100%;
      transition: all 0.3s ease;
    }

    ::ng-deep .section-card:hover {
      transform: translateY(-8px);
      box-shadow: 0 12px 24px rgba(99, 102, 241, 0.2);
    }

    .card-header {
      background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-600) 100%);
      padding: 2rem;
      display: flex;
      align-items: center;
      justify-content: center;
      min-height: 120px;
    }

    .card-header i {
      font-size: 3.5rem;
      color: white;
    }

    .card-content {
      min-height: 140px;
    }

    .card-content h3 {
      font-size: 1.25rem;
      font-weight: 700;
      color: var(--text-color);
      margin: 0 0 0.75rem 0;
    }

    .card-content p {
      color: var(--text-color-secondary);
      font-size: 0.95rem;
      line-height: 1.5;
      margin: 0;
    }

    ::ng-deep .w-full {
      width: 100% !important;
    }

    ::ng-deep .mt-2 {
      margin-top: 0.5rem;
    }

    @media (max-width: 768px) {
      .accounting-home {
        padding: 1rem;
      }

      .header h1 {
        font-size: 2rem;
      }

      .sections-grid {
        grid-template-columns: 1fr;
        gap: 1.5rem;
      }
    }
  `]
})
export class AccountingHomeComponent implements OnInit {
    sections: AccountingSection[] = [];

    ngOnInit() {
        this.loadSections();
    }

    loadSections() {
        this.sections = [
            {
                key: 'chart-of-accounts',
                name: 'Plan de Cuentas',
                description: 'Catálogo de cuentas contables (PUC)',
                icon: 'pi-list',
                route: '/contabilidad/plan-de-cuentas',
                status: 'active'
            },
            {
                key: 'journal-entries',
                name: 'Asientos Contables',
                description: 'Registro de movimientos contables',
                icon: 'pi-pencil',
                route: '/contabilidad/asientos-contables',
                status: 'active'
            },
            {
                key: 'third-parties',
                name: 'Terceros',
                description: 'Clientes, proveedores y empleados',
                icon: 'pi-users',
                route: '/contabilidad/terceros',
                status: 'active'
            },
            {
                key: 'cost-centers',
                name: 'Centros de Costo',
                description: 'Análisis de rentabilidad por línea',
                icon: 'pi-chart-pie',
                route: '/contabilidad/centros-de-costo',
                status: 'active'
            },
            {
                key: 'policies',
                name: 'Políticas Contables',
                description: 'Configuración de criterios NIIF',
                icon: 'pi-cog',
                route: '/contabilidad/politicas',
                status: 'active'
            },
            {
                key: 'periods',
                name: 'Períodos Contables',
                description: 'Control de cierres mensuales',
                icon: 'pi-calendar',
                route: '/contabilidad/periodos',
                status: 'active'
            },
            {
                key: 'budgets',
                name: 'Presupuestos',
                description: 'Planificación y control presupuestal',
                icon: 'pi-dollar',
                route: '/contabilidad/presupuestos',
                status: 'active'
            },
            {
                key: 'reports',
                name: 'Reportes Contables',
                description: 'Balance, P&L, flujo de caja',
                icon: 'pi-chart-bar',
                route: '/contabilidad/reportes',
                status: 'coming-soon'
            }
        ];
    }
}

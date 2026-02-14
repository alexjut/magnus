import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { ButtonModule } from 'primeng/button';
import { CardModule } from 'primeng/card';
import { RippleModule } from 'primeng/ripple';

interface ModuleCard {
  id: string;
  title: string;
  subtitle: string;
  icon: string;
  route: string;
  gradient: string;
  iconColor: string;
}

@Component({
  selector: 'app-home-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule, ButtonModule, CardModule, RippleModule],
  template: `
    <div class="home-dashboard">
      <!-- Header -->
      <div class="dashboard-header">
        <h1 class="title">Sistema de Gestión Empresarial</h1>
        <p class="subtitle">Magnus ERP</p>
      </div>

      <!-- Module Cards Grid -->
      <div class="modules-grid">
        <div 
          *ngFor="let module of modules; let i = index" 
          class="module-card-wrapper"
          [style.animation-delay]="(i * 0.1) + 's'"
        >
          <div class="module-card" [style.background]="module.gradient">
            <div class="card-content">
              <div class="icon-container">
                <i [class]="'pi ' + module.icon" [style.color]="module.iconColor"></i>
              </div>
              <h3 class="card-title">{{ module.title }}</h3>
              <p class="card-subtitle">{{ module.subtitle }}</p>
            </div>
            <div class="card-footer">
              <p-button
                label="ACCEDER"
                [routerLink]="module.route"
                styleClass="p-button-lg w-full"
                [style]="{'background': 'rgba(255, 255, 255, 0.2)', 'border': '1px solid rgba(255, 255, 255, 0.3)'}"
              ></p-button>
            </div>
          </div>
        </div>
      </div>

      <!-- Quick Stats -->
      <div class="stats-section">
        <h2 class="section-title">
          <i class="pi pi-chart-bar"></i> Resumen Rápido
        </h2>
        <div class="stats-grid">
          <p-card styleClass="stat-card">
            <div class="stat-content">
              <i class="pi pi-box stat-icon"></i>
              <div class="stat-value">{{ stats.products }}</div>
              <div class="stat-label">Productos</div>
            </div>
          </p-card>
          <p-card styleClass="stat-card">
            <div class="stat-content">
              <i class="pi pi-file stat-icon"></i>
              <div class="stat-value">{{ stats.quotations }}</div>
              <div class="stat-label">Cotizaciones</div>
            </div>
          </p-card>
          <p-card styleClass="stat-card">
            <div class="stat-content">
              <i class="pi pi-users stat-icon"></i>
              <div class="stat-value">{{ stats.customers }}</div>
              <div class="stat-label">Clientes</div>
            </div>
          </p-card>
          <p-card styleClass="stat-card">
            <div class="stat-content">
              <i class="pi pi-book stat-icon"></i>
              <div class="stat-value">{{ stats.accounts }}</div>
              <div class="stat-label">Cuentas Contables</div>
            </div>
          </p-card>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .home-dashboard {
      padding: 2rem;
      max-width: 1400px;
      margin: 0 auto;
      animation: fadeIn 0.5s ease;
    }

    @keyframes fadeIn {
      from { opacity: 0; transform: translateY(20px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .dashboard-header {
      text-align: center;
      margin-bottom: 3rem;
    }

    .title {
      font-size: 2.5rem;
      font-weight: 700;
      margin: 0 0 0.5rem 0;
      background: linear-gradient(135deg, var(--primary-color) 0%, var(--pink-500) 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }

    .subtitle {
      color: var(--text-color-secondary);
      font-size: 1.2rem;
      margin: 0;
    }

    .modules-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 2rem;
      margin-bottom: 3rem;
    }

    .module-card-wrapper {
      animation: slideUp 0.6s ease backwards;
    }

    @keyframes slideUp {
      from { opacity: 0; transform: translateY(30px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .module-card {
      border-radius: 20px;
      padding: 2rem;
      height: 100%;
      display: flex;
      flex-direction: column;
      transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
      box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
      position: relative;
      overflow: hidden;
    }

    .module-card::before {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: linear-gradient(180deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0) 100%);
      pointer-events: none;
    }

    .module-card:hover {
      transform: translateY(-12px) scale(1.02);
      box-shadow: 0 20px 60px rgba(0, 0, 0, 0.4);
    }

    .card-content {
      flex: 1;
      position: relative;
      z-index: 1;
    }

    .icon-container {
      width: 90px;
      height: 90px;
      background: rgba(255, 255, 255, 0.95);
      border-radius: 20px;
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 0 auto 1.5rem;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
    }

    .icon-container i {
      font-size: 3rem;
    }

    .card-title {
      font-size: 1.5rem;
      font-weight: 700;
      color: white;
      margin: 0 0 0.5rem 0;
      text-align: center;
      text-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
    }

    .card-subtitle {
      color: rgba(255, 255, 255, 0.9);
      text-align: center;
      margin: 0 0 1.5rem 0;
      font-size: 0.95rem;
    }

    .card-footer {
      position: relative;
      z-index: 1;
    }

    ::ng-deep .w-full {
      width: 100% !important;
    }

    ::ng-deep .module-card .p-button {
      font-weight: 700;
      letter-spacing: 0.5px;
      transition: all 0.3s ease;
    }

    ::ng-deep .module-card .p-button:hover {
      background: rgba(255, 255, 255, 0.3) !important;
      transform: scale(1.05);
    }

    /* Stats Section */
    .stats-section {
      margin-top: 3rem;
    }

    .section-title {
      font-size: 1.75rem;
      font-weight: 700;
      color: var(--text-color);
      margin-bottom: 1.5rem;
      display: flex;
      align-items: center;
      gap: 0.75rem;
    }

    .section-title i {
      color: var(--primary-color);
    }

    .stats-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 1.5rem;
    }

    ::ng-deep .stat-card {
      background: var(--surface-card);
      border: 1px solid var(--surface-border);
      transition: all 0.3s ease;
    }

    ::ng-deep .stat-card:hover {
      transform: translateY(-4px);
      box-shadow: 0 8px 24px rgba(99, 102, 241, 0.2);
    }

    ::ng-deep .stat-card .p-card-body {
      padding: 1.5rem;
    }

    .stat-content {
      text-align: center;
    }

    .stat-icon {
      font-size: 2.5rem;
      color: var(--primary-color);
      margin-bottom: 1rem;
      display: block;
    }

    .stat-value {
      font-size: 2.5rem;
      font-weight: 800;
      color: var(--primary-color);
      margin-bottom: 0.5rem;
    }

    .stat-label {
      color: var(--text-color-secondary);
      font-weight: 500;
      font-size: 0.95rem;
    }

    @media (max-width: 768px) {
      .home-dashboard {
        padding: 1rem;
      }

      .title {
        font-size: 2rem;
      }

      .modules-grid {
        grid-template-columns: 1fr;
        gap: 1.5rem;
      }

      .module-card {
        padding: 1.5rem;
      }
    }
  `]
})
export class HomeDashboardComponent {
  modules: ModuleCard[] = [
    {
      id: 'dashboard',
      title: 'Dashboard General',
      subtitle: 'Vista general del sistema',
      icon: 'pi-chart-line',
      route: '/inventory/dashboard',
      gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      iconColor: '#667eea'
    },
    {
      id: 'payments',
      title: 'Tu Pago',
      subtitle: 'Gestión de pagos',
      icon: 'pi-wallet',
      route: '/quotations',
      gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
      iconColor: '#f5576c'
    },
    {
      id: 'contracts',
      title: 'Gestión Interna de Contrato',
      subtitle: 'Administración de contratos',
      icon: 'pi-file-edit',
      route: '/sales/customers',
      gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
      iconColor: '#00f2fe'
    },
    {
      id: 'certificates',
      title: 'Certificados',
      subtitle: 'Documentos y certificaciones',
      icon: 'pi-verified',
      route: '/accounting/chart-of-accounts',
      gradient: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
      iconColor: '#38f9d7'
    }
  ];

  stats = {
    products: 150,
    quotations: 23,
    customers: 45,
    accounts: 40
  };

  ngOnInit() {
    // TODO: Load real stats from APIs
  }
}

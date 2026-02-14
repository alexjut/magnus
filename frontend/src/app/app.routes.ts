import { Routes } from '@angular/router';
import { MainLayoutComponent } from './layout/main-layout/main-layout.component';
import { QuotationListComponent } from './features/quotations/pages/quotation-list/quotation-list.component';
import { QuotationFormComponent } from './features/quotations/pages/quotation-form/quotation-form.component';
import { QuotationDetailComponent } from './features/quotations/pages/quotation-detail/quotation-detail.component';
import { ChartOfAccountsListComponent } from './features/accounting/pages/chart-of-accounts/chart-of-accounts-list.component';
import { JournalEntriesListComponent } from './features/accounting/pages/journal-entries/journal-entries-list.component';
import { LoginComponent } from './features/auth/login/login.component';
import { RegisterComponent } from './features/auth/register/register.component';
import { authGuard } from './core/auth/auth.guard';
import { LocationListComponent } from './features/inventory/pages/location-list/location-list.component';
import { StockLedgerComponent } from './features/inventory/pages/stock-ledger/stock-ledger.component';
import { SkuConfigComponent } from './features/inventory/pages/sku-config/sku-config.component';
import { CustomerListComponent } from './features/sales/pages/customer-list/customer-list.component';

export const routes: Routes = [
    {
        path: 'login',
        component: LoginComponent
    },
    {
        path: 'register',
        component: RegisterComponent
    },
    {
        path: '',
        component: MainLayoutComponent,
        canActivate: [authGuard],
        children: [
            {
                path: '',
                redirectTo: 'home',
                pathMatch: 'full'
            },
            {
                path: 'home',
                loadComponent: () => import('./features/home/pages/home-dashboard/home-dashboard.component')
                    .then(m => m.HomeDashboardComponent)
            },
            {
                path: 'inventory/dashboard',
                loadComponent: () => import('./features/inventory/pages/dashboard/dashboard.component')
                    .then(m => m.InventoryDashboardComponent)
            },
            {
                path: 'inventory',
                redirectTo: 'inventory/dashboard',
                pathMatch: 'full'
            },
            {
                path: 'inventory/items',
                loadComponent: () => import('./features/inventory/pages/list/inventory-list.component')
                    .then(m => m.InventoryListComponent)
            },
            { path: 'inventory/locations', component: LocationListComponent },
            { path: 'inventory/stock', component: StockLedgerComponent },
            { path: 'inventory/configuration', component: SkuConfigComponent },
            { path: 'sales/customers', component: CustomerListComponent },
            { path: 'quotations', component: QuotationListComponent },
            { path: 'quotations/new', component: QuotationFormComponent },
            { path: 'quotations/:id', component: QuotationDetailComponent },

            // 🆕 CONTABILIDAD (Módulo completo en español)
            {
                path: 'contabilidad',
                children: [
                    {
                        path: '',
                        loadComponent: () => import('./features/accounting/pages/accounting-home/accounting-home.component')
                            .then(m => m.AccountingHomeComponent)
                    },
                    {
                        path: 'plan-de-cuentas',
                        component: ChartOfAccountsListComponent
                    },
                    {
                        path: 'asientos-contables',
                        component: JournalEntriesListComponent
                    },
                    {
                        path: 'terceros',
                        loadComponent: () => import('./features/accounting/pages/third-parties/third-parties-list.component')
                            .then(m => m.ThirdPartiesListComponent)
                    },
                    {
                        path: 'centros-de-costo',
                        loadComponent: () => import('./features/accounting/pages/cost-centers/cost-centers-list.component')
                            .then(m => m.CostCentersListComponent)
                    },
                    {
                        path: 'politicas',
                        loadComponent: () => import('./features/accounting/pages/policies/policies-list.component')
                            .then(m => m.PoliciesListComponent)
                    },
                    {
                        path: 'periodos',
                        loadComponent: () => import('./features/accounting/pages/periods/periods-list.component')
                            .then(m => m.PeriodsListComponent)
                    },
                    {
                        path: 'presupuestos',
                        loadComponent: () => import('./features/accounting/pages/budgets/budgets-list.component')
                            .then(m => m.BudgetsListComponent)
                    }
                ]
            },

            // Rutas antiguas (compatibilidad) - redirigen a las nuevas
            { path: 'accounting/chart-of-accounts', redirectTo: 'contabilidad/plan-de-cuentas' },
            { path: 'accounting/journal-entries', redirectTo: 'contabilidad/asientos-contables' }
        ]
    }
];

import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { V1Service, StockLedger, InventoryLocation, InventoryItem } from '../../../../api';
import { ActivatedRoute } from '@angular/router';
import { ToastService } from '../../../../shared/services/toast.service';

@Component({
    selector: 'app-stock-ledger',
    standalone: true,
    imports: [CommonModule, FormsModule],
    templateUrl: './stock-ledger.component.html',
    styleUrls: ['./stock-ledger.component.scss']
})
export class StockLedgerComponent implements OnInit {
    private v1Service = inject(V1Service);
    private route = inject(ActivatedRoute);
    private toast = inject(ToastService);

    movements: StockLedger[] = [];
    loading = true;

    // New Movement Modal
    showModal = false;
    items: InventoryItem[] = [];
    locations: InventoryLocation[] = [];

    newMovement = {
        item: '',
        location: '',
        quantity: 0,
        movement_type: 'IN', // IN, OUT, TRANSFER, ADJUST
        description: '',
        reference_type: 'Manual',
        reference_id: ''
    };

    movementTypes = [
        { value: 'PURCHASE', label: 'Compra (Entrada)' },
        { value: 'SALE', label: 'Venta (Salida)' },
        { value: 'ADJUSTMENT', label: 'Ajuste' },
        { value: 'PRODUCTION_IN', label: 'Producción (Entrada)' },
        { value: 'PRODUCTION_OUT', label: 'Producción (Salida)' },
        { value: 'TRANSFER_IN', label: 'Transferencia Entrada' },
        { value: 'TRANSFER_OUT', label: 'Transferencia Salida' }
    ];

    ngOnInit() {
        this.route.queryParams.subscribe(params => {
            if (params['item_id']) {
                this.newMovement.item = params['item_id'];
                if (params['type']) this.newMovement.movement_type = params['type'];
                this.openModal(); // Auto open for "Reponer" action
            }
            // TODO: Filter list by item_id if API supports it (requires django-filter)
            this.loadMovements();
        });

        this.loadResources();
    }

    loadMovements() {
        this.loading = true;
        this.v1Service.v1StockList().subscribe({
            next: (data: any) => {
                this.movements = Array.isArray(data) ? data : (data.results || []);
                this.loading = false;
            },
            error: (err: any) => console.error(err)
        });
    }

    loadResources() {
        // Need items and locations for dropdowns
        this.v1Service.v1InventoryItemsList().subscribe((data: any) => this.items = Array.isArray(data) ? data : (data.results || []));
        this.v1Service.v1InventoryLocationsList().subscribe((data: any) => this.locations = Array.isArray(data) ? data : (data.results || []));
    }

    openModal() {
        this.newMovement = {
            item: '', location: '', quantity: 0,
            movement_type: 'IN', description: '', reference_type: 'Manual', reference_id: ''
        };
        this.showModal = true;
    }

    closeModal() {
        this.showModal = false;
    }

    submitMovement() {
        // Build payload with correct field names expected by backend
        const payload = {
            item_id: this.newMovement.item,  // Backend expects item_id not item
            location_id: this.newMovement.location,  // Backend expects location_id not location
            quantity: this.newMovement.quantity,
            movement_type: this.newMovement.movement_type,
            description: this.newMovement.description,
            reference_type: this.newMovement.reference_type,
            reference_id: this.newMovement.reference_id || ''
        };

        // Adjust quantity for OUT movements (backend may expect negative)
        if (payload.movement_type.includes('OUT') || payload.movement_type === 'SALE') {
            if (payload.quantity > 0) {
                payload.quantity = -payload.quantity;
            }
        }

        // Call the correct endpoint: POST /api/v1/inventory/stock/movement/
        // Note: Using 'as any' because generated types expect full StockLedger object
        // but the backend endpoint expects item_id/location_id format
        this.v1Service.v1InventoryStockMovementCreate(payload as any).subscribe({
            next: () => {
                this.closeModal();
                this.loadMovements();
                this.toast.success('Movimiento registrado correctamente');
            },
            error: (err: any) => {
                console.error('Error al registrar movimiento:', err);
                // Show more specific error if available
                const message = err?.error?.error || 'Error al registrar movimiento. Verifique los datos.';
                this.toast.error(message);
            }
        });
    }

    toNumber(val: any): number {
        return Number(val);
    }
}

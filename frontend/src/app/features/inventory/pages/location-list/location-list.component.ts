import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { V1Service, InventoryLocation } from '../../../../api';

@Component({
    selector: 'app-location-list',
    standalone: true,
    imports: [CommonModule, RouterModule, FormsModule],
    templateUrl: './location-list.component.html',
    styleUrls: ['./location-list.component.scss']
})
export class LocationListComponent implements OnInit {
    private v1Service = inject(V1Service);

    locations: InventoryLocation[] = [];
    filteredLocations: InventoryLocation[] = [];
    searchTerm = '';
    loading = true;

    // Modal
    showModal = false;
    modalMode: 'create' | 'edit' = 'create';

    currentLocation: any = {
        name: '',
        slug: '',
        type: 'WAREHOUSE', // Must match backend enum
        is_active: true
    };

    // Backend enum values from InventoryLocation.LocationType
    locationTypes = [
        { value: 'WAREHOUSE', label: 'Almacén' },
        { value: 'STORE', label: 'Tienda' },
        { value: 'PRODUCTION', label: 'Piso de Producción' },
        { value: 'SUPPLIER', label: 'Proveedor' },
        { value: 'CUSTOMER', label: 'Cliente' },
        { value: 'LOSS', label: 'Pérdida/Daño' }
    ];

    ngOnInit() {
        this.loadLocations();
    }

    loadLocations() {
        this.loading = true;
        this.v1Service.v1InventoryLocationsList().subscribe({
            next: (data: any) => {
                this.locations = Array.isArray(data) ? data : (data.results || []);
                this.filterItems();
                this.loading = false;
            },
            error: (err) => {
                console.error(err);
                this.loading = false;
            }
        });
    }

    filterItems() {
        this.filteredLocations = this.locations.filter(loc =>
            loc.name.toLowerCase().includes(this.searchTerm.toLowerCase())
        );
    }

    openCreateModal() {
        this.modalMode = 'create';
        this.currentLocation = { name: '', slug: '', type: 'WAREHOUSE', is_active: true };
        this.showModal = true;
    }

    openEditModal(loc: InventoryLocation) {
        this.modalMode = 'edit';
        this.currentLocation = { ...loc };
        this.showModal = true;
    }

    closeModal() {
        this.showModal = false;
    }

    saveLocation() {
        if (this.modalMode === 'create') {
            this.v1Service.v1InventoryLocationsCreate(this.currentLocation).subscribe(() => {
                this.closeModal();
                this.loadLocations();
            });
        } else {
            this.v1Service.v1InventoryLocationsPartialUpdate(this.currentLocation.id, this.currentLocation).subscribe(() => {
                this.closeModal();
                this.loadLocations();
            });
        }
    }

    deleteLocation(id: string) {
        if (confirm('¿Eliminar ubicación? Esto podría afectar stock existente.')) {
            this.v1Service.v1InventoryLocationsDestroy(id).subscribe(() => {
                this.loadLocations();
            });
        }
    }
}

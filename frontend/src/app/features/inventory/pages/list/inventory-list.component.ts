import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { V1Service, InventoryItem, RawMaterial, Product } from '../../../../api';
import { SkuService, Category, Color, Size } from '../../services/sku.service';

@Component({
    selector: 'app-inventory-list',
    standalone: true,
    imports: [CommonModule, RouterModule, FormsModule],
    templateUrl: './inventory-list.component.html',
    styleUrls: ['./inventory-list.component.scss']
})
export class InventoryListComponent implements OnInit {
    private v1Service = inject(V1Service);
    private skuService = inject(SkuService);

    items: any[] = [];
    filteredItems: any[] = [];
    searchTerm = '';

    // Attributes for Form
    categories: Category[] = [];
    colors: Color[] = [];
    sizes: Size[] = [];

    locations: string[] = [];
    loading = true;

    // View State
    activeTab: 'all' | 'material' | 'product' = 'all';
    showModal = false;
    modalMode: 'create' | 'edit' = 'create';
    selectedType: 'material' | 'product' = 'product';
    currentItem: any = {};

    // ...

    ngOnInit() {
        this.loadItems();
        this.loadAttributes();
    }

    loadAttributes() {
        this.skuService.getCategories().subscribe(c => this.categories = c);
        this.skuService.getColors().subscribe(c => this.colors = c);
        this.skuService.getSizes().subscribe(s => this.sizes = s);
    }

    loadItems() {
        this.loading = true;
        this.v1Service.v1InventoryItemsList().subscribe({
            next: (data: any) => {
                // Manejar respuesta paginada
                this.items = Array.isArray(data) ? data : (data.results || []);
                this.filterItems();
                this.loading = false;
            },
            error: (err) => {
                console.error(err);
                this.loading = false;
            }
        });
    }

    setTab(tab: 'all' | 'material' | 'product') {
        this.activeTab = tab;
        this.filterItems();
    }

    filterItems() {
        let temp = this.items;

        // 1. Tab Filter
        if (this.activeTab !== 'all') {
            temp = temp.filter(i => {
                // Check type from backend or infer
                if (this.activeTab === 'material') {
                    // Startswith match or explicit type check if available
                    // My modified serializer has 'type' field now!
                    return (i as any).type === 'material';
                } else {
                    return (i as any).type === 'product';
                }
            });
        }

        // 2. Search Filter
        if (this.searchTerm) {
            const term = this.searchTerm.toLowerCase();
            temp = temp.filter(item =>
                item.name.toLowerCase().includes(term) ||
                item.sku.toLowerCase().includes(term)
            );
        }

        this.filteredItems = temp;
    }

    openCreateModal() {
        this.modalMode = 'create';
        this.currentItem = { sku: '', name: '', description: '', reorder_level: 10, lead_time_days: 7, is_sellable: true, is_producible: false };
        this.showModal = true;
    }

    closeModal() {
        this.showModal = false;
    }

    editItem(item: any) {
        this.modalMode = 'edit';
        this.selectedType = item.type === 'product' ? 'product' : 'material';
        this.currentItem = { ...item };
        // Populate specific fields if missing from base list (if list returns full obj, great. If not, might need fetch)
        // Since list serializer is Polymorphic-ish (ItemSerializer), it might NOT have reorder_level unless I updated ItemSerializer to include everything or use polymorphic serializer.
        // My ItemSerializer only had base fields + type. 
        // So I should fetch details:
        if (item.type === 'product') {
            this.v1Service.v1ProductsRetrieve(item.id).subscribe(fullItem => {
                this.currentItem = fullItem;
                this.showModal = true;
            });
        } else {
            // Default to material
            this.v1Service.v1RawMaterialsRetrieve(item.id).subscribe(fullItem => {
                this.currentItem = fullItem;
                this.showModal = true;
            });
        }
    }

    deleteItem(item: any) {
        if (confirm(`¿Estás seguro de eliminar ${item.name}?`)) {
            let obs;
            if (item.type === 'product') {
                obs = this.v1Service.v1ProductsDestroy(item.id);
            } else {
                obs = this.v1Service.v1RawMaterialsDestroy(item.id);
            }

            obs.subscribe({
                next: () => {
                    this.loadItems();
                },
                error: (err) => alert('Error al eliminar: ' + err.message)
            });
        }
    }

    saveItem() {
        if (this.modalMode === 'create') {
            this.createItem();
        } else {
            this.updateItem();
        }
    }

    createItem() {
        const payload: any = {
            sku: this.currentItem.sku, // Optional, can be empty for auto-gen
            name: this.currentItem.name,
            description: this.currentItem.description,
            category: this.currentItem.category,
            color: this.currentItem.color,
            size: this.currentItem.size,
            cost: this.currentItem.cost || 0  // Add cost
        };

        if (this.selectedType === 'material') {
            payload.reorder_level = this.currentItem.reorder_level;
            payload.lead_time_days = this.currentItem.lead_time_days;
            payload.sale_price = 0;  // Materials don't have sale price

            this.v1Service.v1RawMaterialsCreate(payload).subscribe(() => {
                this.closeModal();
                this.loadItems();
            });
        } else {
            payload.sale_price = this.currentItem.sale_price || 0;  // Add sale price for products
            payload.is_sellable = this.currentItem.is_sellable;
            payload.is_producible = this.currentItem.is_producible;
            payload.variants = [];

            this.v1Service.v1ProductsCreate(payload).subscribe(() => {
                this.closeModal();
                this.loadItems();
            });
        }
    }

    updateItem() {
        if (this.selectedType === 'material') {
            this.v1Service.v1RawMaterialsPartialUpdate(this.currentItem.id, this.currentItem).subscribe(() => {
                this.closeModal();
                this.loadItems();
            });
        } else {
            this.v1Service.v1ProductsPartialUpdate(this.currentItem.id, this.currentItem).subscribe(() => {
                this.closeModal();
                this.loadItems();
            });
        }
    }
}

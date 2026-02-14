import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { SkuService, Category, Color, Size } from '../../services/sku.service';

@Component({
    selector: 'app-sku-config',
    standalone: true,
    imports: [CommonModule, FormsModule],
    templateUrl: './sku-config.component.html',
    styleUrls: ['./sku-config.component.scss']
})
export class SkuConfigComponent implements OnInit {
    categories: Category[] = [];
    colors: Color[] = [];
    sizes: Size[] = [];

    newCategory: Partial<Category> = {};
    newColor: Partial<Color> = {};
    newSize: Partial<Size> = {};

    isLoading = false;

    constructor(private skuService: SkuService) { }

    ngOnInit(): void {
        this.loadData();
    }

    loadData(): void {
        this.isLoading = true;
        this.skuService.getCategories().subscribe(cats => this.categories = cats);
        this.skuService.getColors().subscribe(cols => this.colors = cols);
        this.skuService.getSizes().subscribe(sz => {
            this.sizes = sz;
            this.isLoading = false;
        });
    }

    addCategory(): void {
        if (!this.newCategory.name || !this.newCategory.sku_prefix) return;
        this.skuService.createCategory(this.newCategory).subscribe(() => {
            this.newCategory = {};
            this.loadData();
        });
    }

    addColor(): void {
        if (!this.newColor.name || !this.newColor.sku_code) return;
        this.skuService.createColor(this.newColor).subscribe(() => {
            this.newColor = {};
            this.loadData();
        });
    }

    addSize(): void {
        if (!this.newSize.name || !this.newSize.sku_code) return;
        this.skuService.createSize(this.newSize).subscribe(() => {
            this.newSize = {};
            this.loadData();
        });
    }

    deleteCategory(id: string): void {
        if (confirm('Are you sure?')) {
            this.skuService.deleteCategory(id).subscribe(() => this.loadData());
        }
    }

    deleteColor(id: string): void {
        if (confirm('Are you sure?')) {
            this.skuService.deleteColor(id).subscribe(() => this.loadData());
        }
    }

    deleteSize(id: string): void {
        if (confirm('Are you sure?')) {
            this.skuService.deleteSize(id).subscribe(() => this.loadData());
        }
    }
}

import { Injectable, signal } from '@angular/core';

export interface Toast {
    id: number;
    message: string;
    type: 'success' | 'error' | 'info' | 'warning';
}

@Injectable({
    providedIn: 'root'
})
export class ToastService {
    toasts = signal<Toast[]>([]);
    private counter = 0;

    show(message: string, type: 'success' | 'error' | 'info' | 'warning' = 'info') {
        const id = this.counter++;
        const newToast: Toast = { id, message, type };
        this.toasts.update(toasts => [...toasts, newToast]);

        // Auto dismiss after 5 seconds
        setTimeout(() => this.remove(id), 5000);
    }

    error(message: string) {
        this.show(message, 'error');
    }

    success(message: string) {
        this.show(message, 'success');
    }

    remove(id: number) {
        this.toasts.update(toasts => toasts.filter(t => t.id !== id));
    }
}

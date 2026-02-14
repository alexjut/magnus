import { Injectable, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { AuthService as AutoAuthService } from '../../api/api/auth.service';
import { HttpClient } from '@angular/common/http';
import { tap } from 'rxjs/operators';
import { environment } from '../../../environments/environment';

@Injectable({
    providedIn: 'root'
})
export class AuthService {
    private autoAuth = inject(AutoAuthService);
    private router = inject(Router);
    private http = inject(HttpClient);

    // Signals for reactive state
    currentUser = signal<any>(null);
    isAuthenticated = signal<boolean>(this.hasToken());

    constructor() {
        // Check if token exists on init
        if (this.hasToken()) {
            this.isAuthenticated.set(true);
            this.fetchUser();
        }
    }

    login(credentials: { email: string; password: string }) {
        return this.autoAuth.authLoginCreate(credentials).pipe(
            tap((response: any) => {
                this.setSession(response);
                this.fetchUser();
            })
        );
    }

    fetchUser() {
        // Call /api/v1/me/ to get user info
        this.http.get(`${environment.apiUrl}/me/`).subscribe({
            next: (user) => {
                this.currentUser.set(user);
            },
            error: () => {
                // If fetch fails (token expired), could logout
                // this.logout();
            }
        });
    }

    logout() {
        // No backend logout endpoint needed for JWT
        this.clearSession();
        this.router.navigate(['/login']);
    }

    refreshAccessToken(refreshToken: string) {
        return this.http.post(`${environment.apiUrl}/auth/refresh/`, {
            refresh: refreshToken
        }).pipe(
            tap((tokens: any) => {
                localStorage.setItem('access_token', tokens.access);
            })
        );
    }

    private setSession(authResult: any) {
        if (authResult.access) {
            localStorage.setItem('access_token', authResult.access);
            if (authResult.refresh) {
                localStorage.setItem('refresh_token', authResult.refresh);
            }
            this.isAuthenticated.set(true);
        }
    }

    private clearSession() {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        this.isAuthenticated.set(false);
        this.currentUser.set(null);
    }

    private hasToken(): boolean {
        return !!localStorage.getItem('access_token');
    }

    getToken(): string | null {
        return localStorage.getItem('access_token');
    }

    getRefreshToken(): string | null {
        return localStorage.getItem('refresh_token');
    }
}

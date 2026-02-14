import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, Validators } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { AuthService } from '../../../core/auth/auth.service';
// import { Login } from '../../../api';  // Model no longer needed with new OpenAPI schema

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterModule],
  template: `
    <div class="auth-container">
      <div class="card auth-card">
        <h2 class="auth-title">Bienvenido a Magnus</h2>
        <p class="auth-subtitle">Inicia sesión en tu cuenta</p>

        <form [formGroup]="loginForm" (ngSubmit)="onSubmit()">
          <div class="form-group">
            <label for="email">Correo Electrónico</label>
            <input id="email" type="email" formControlName="email" placeholder="nombre@empresa.com">
          </div>

          <div class="form-group">
            <label for="password">Contraseña</label>
            <input id="password" type="password" formControlName="password" placeholder="••••••••">
          </div>

          <div class="error-message" *ngIf="errorMessage">
            {{ errorMessage }}
          </div>

          <button type="submit" class="btn-primary" [disabled]="loginForm.invalid || isLoading">
            <span *ngIf="isLoading">Cargando...</span>
            <span *ngIf="!isLoading">Iniciar Sesión</span>
          </button>

          <div class="auth-footer">
            <a routerLink="/register">Crear una cuenta</a>
            <a routerLink="/forgot-password">¿Olvidaste tu contraseña?</a>
          </div>
        </form>
      </div>
    </div>
  `,
  styles: [`
    @import 'variables';
    @import 'mixins';

    .auth-container {
      @include flex-center;
      min-height: 100vh;
      width: 100%;
    }

    .auth-card {
      width: 100%;
      max-width: 400px;
      backdrop-filter: blur(20px);
      background: rgba(30, 41, 59, 0.4);
    }

    .auth-title {
      font-size: 1.8rem;
      font-weight: 700;
      margin-bottom: $spacing-unit;
      text-align: center;
      background: linear-gradient(to right, #fff, $primary-color);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    .auth-subtitle {
      text-align: center;
      color: $text-muted;
      margin-bottom: $spacing-unit * 4;
    }

    .btn-primary {
      width: 100%;
      margin-top: $spacing-unit * 2;
    }

    .auth-footer {
      margin-top: $spacing-unit * 3;
      display: flex;
      justify-content: space-between;
      font-size: 0.9rem;
      
      a {
        color: $text-muted;
        text-decoration: none;
        transition: color 0.3s;

        &:hover {
          color: $primary-color;
        }
      }
    }

    .error-message {
      color: $error-color;
      background: rgba($error-color, 0.1);
      padding: $spacing-unit;
      border-radius: 4px;
      font-size: 0.9rem;
      margin-bottom: $spacing-unit * 2;
      text-align: center;
    }
  `]
})
export class LoginComponent {
  private fb = inject(FormBuilder);
  private authService = inject(AuthService);
  private router = inject(Router);

  loginForm = this.fb.group({
    email: ['', [Validators.required, Validators.email]],
    password: ['', Validators.required]
  });

  isLoading = false;
  errorMessage = '';

  onSubmit() {
    if (this.loginForm.valid) {
      this.isLoading = true;
      this.errorMessage = '';

      const credentials = {
        email: this.loginForm.value.email!,
        password: this.loginForm.value.password!
      };

      this.authService.login(credentials).subscribe({
        next: () => {
          this.router.navigate(['/inventory']);
        },
        error: (err) => {
          this.isLoading = false;
          this.errorMessage = 'Correo o contraseña inválidos';
          console.error(err);
        }
      });
    }
  }
}

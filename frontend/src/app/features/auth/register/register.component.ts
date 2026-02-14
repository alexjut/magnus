import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, Validators } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { AuthService } from '../../../api/api/auth.service';
// import { Register } from '../../../api';  // Not available - removed with dj-rest-auth

@Component({
  selector: 'app-register',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterModule],
  template: `
    <div class="auth-container">
      <div class="auth-card">
        <h1>Create Account</h1>
        <p class="subtitle">Join our platform today</p>

        <div *ngIf="errorMessage" class="error-message">
          {{ errorMessage }}
        </div>

        <form [formGroup]="registerForm" (ngSubmit)="onSubmit()">
          <div class="form-group">
            <label for="email">Email</label>
            <input 
              id="email" 
              type="email" 
              formControlName="email"
              placeholder="you@example.com"
            />
            <div class="error" *ngIf="registerForm.get('email')?.invalid && registerForm.get('email')?.touched">
              Please enter a valid email
            </div>
          </div>

          <div class="form-group">
            <label for="password1">Password</label>
            <input 
              id="password1" 
              type="password" 
              formControlName="password1"
              placeholder="••••••••"
            />
            <div class="error" *ngIf="registerForm.get('password1')?.invalid && registerForm.get('password1')?.touched">
              Password is required
            </div>
          </div>

          <div class="form-group">
            <label for="password2">Confirm Password</label>
            <input 
              id="password2" 
              type="password" 
              formControlName="password2"
              placeholder="••••••••"
            />
            <div class="error" *ngIf="passwordsDoNotMatch()">
              Passwords do not match
            </div>
          </div>

          <button type="submit" [disabled]="!registerForm.valid || isLoading">
            <span *ngIf="!isLoading">Create Account</span>
            <span *ngIf="isLoading">Creating...</span>
          </button>
        </form>

        <div class="auth-footer">
          <p>Already have an account? <a routerLink="/login">Sign in</a></p>
        </div>
      </div>
    </div>
  `,
  styles: [`
    @import 'variables';
    @import 'mixins';

    .auth-container {
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: var(--spacing-md);
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }

    .auth-card {
      background: white;
      border-radius: var(--border-radius-lg);
      padding: var(--spacing-xl);
      width: 100%;
      max-width: 400px;
      box-shadow: var(--shadow-xl);
    }

    h1 {
      color: var(--primary-color);
      margin-bottom: var(--spacing-xs);
      font-size: 1.75rem;
    }

    .subtitle {
      color: var(--text-secondary);
      margin-bottom: var(--spacing-lg);
    }

    .error-message {
      background: #fee;
      color: var(--danger-color);
      padding: var(--spacing-md);
      border-radius: var(--border-radius-md);
      margin-bottom: var(--spacing-md);
    }

    .form-group {
      margin-bottom: var(--spacing-md);
    }

    label {
      display: block;
      margin-bottom: var(--spacing-xs);
      font-weight: 500;
      color: var(--text-primary);
    }

    input {
      width: 100%;
      padding: var(--spacing-sm);
      border: 1px solid var(--border-color);
      border-radius: var(--border-radius-md);
      font-size: 1rem;

      &:focus {
        outline: none;
        border-color: var(--primary-color);
      }
    }

    .error {
      color: var(--danger-color);
      font-size: 0.875rem;
      margin-top: var(--spacing-xs);
    }

    button {
      width: 100%;
      padding: var(--spacing-md);
      background: var(--primary-color);
      color: white;
      border: none;
      border-radius: var(--border-radius-md);
      font-size: 1rem;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.2s;

      &:hover:not(:disabled) {
        background: var(--primary-color-dark);
      }

      &:disabled {
        opacity: 0.6;
        cursor: not-allowed;
      }
    }

    .auth-footer {
      margin-top: var(--spacing-lg);
      text-align: center;

      a {
        color: var(--primary-color);
        text-decoration: none;
        font-weight: 600;

        &:hover {
          text-decoration: underline;
        }
      }
    }
  `]
})
export class RegisterComponent {
  private fb = inject(FormBuilder);
  private router = inject(Router);
  private authService = inject(AuthService);

  registerForm = this.fb.group({
    email: ['', [Validators.required, Validators.email]],
    password1: ['', [Validators.required, Validators.minLength(8)]],
    password2: ['', [Validators.required]]
  });

  isLoading = false;
  errorMessage = '';

  passwordsDoNotMatch(): boolean {
    const pass1 = this.registerForm.get('password1')?.value;
    const pass2 = this.registerForm.get('password2')?.value;
    return !!pass1 && !!pass2 && pass1 !== pass2 && this.registerForm.get('password2')?.touched || false;
  }

  onSubmit() {
    if (this.registerForm.valid) {
      this.isLoading = true;
      this.errorMessage = '';

      // TODO: Create /api/v1/auth/register/ endpoint in Django backend
      // For now, users must be created via Django admin
      this.errorMessage = 'Registration not available. Please contact administrator.';
      this.isLoading = false;
    }
  }
}

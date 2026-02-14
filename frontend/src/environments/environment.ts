/**
 * Development Environment Configuration
 * 
 * For LOCAL development (ng serve):
 * - Use http://localhost:8000 (Django runserver local)
 * 
 * For DOCKER development:
 * - Use http://localhost:8001 (Docker maps to 172.20.0.20:8000)
 * 
 * Current: Configured for LOCAL development
 */
export const environment = {
    production: false,
    apiUrl: 'http://localhost:8000',  // Local Django dev server
    // apiUrl: 'http://localhost:8001',  // Uncomment for Docker
};

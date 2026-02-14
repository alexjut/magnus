/**
 * Production Environment Configuration
 * 
 * Uses relative paths - Nginx will proxy API requests to backend
 * Nginx configuration should proxy /api/* to http://172.20.0.20:8000
 */
export const environment = {
    production: true,
    apiUrl: '',  // Empty = relative paths (proxied by Nginx)
};

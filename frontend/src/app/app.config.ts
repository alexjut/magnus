import { ApplicationConfig, importProvidersFrom } from '@angular/core';
import { provideRouter } from '@angular/router';
import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { provideAnimations } from '@angular/platform-browser/animations';
import { routes } from './app.routes';
import { ApiModule } from './api/api.module';
import { Configuration } from './api/configuration';
import { authInterceptor } from './core/auth/auth.interceptor';

import { environment } from '../environments/environment';

export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(routes),
    provideHttpClient(withInterceptors([authInterceptor])),
    provideAnimations(),
    // Configure API Client
    importProvidersFrom(ApiModule.forRoot(() => new Configuration({
      basePath: environment.apiUrl
    }))),
    { provide: Configuration, useValue: new Configuration({ basePath: environment.apiUrl }) }
  ]
};

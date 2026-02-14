export * from './auth.service';
import { AuthService } from './auth.service';
export * from './v1.service';
import { V1Service } from './v1.service';
export const APIS = [AuthService, V1Service];

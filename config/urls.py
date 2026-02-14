"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from core.serializers import EmailTokenObtainPairSerializer

urlpatterns = [
    path("admin/", admin.site.urls),
    
    # API v1 - EVERYTHING under this prefix
    path("api/v1/", include([
        # Auth
        path("auth/login/", 
             TokenObtainPairView.as_view(serializer_class=EmailTokenObtainPairSerializer), 
             name="jwt-login"),
        path("auth/refresh/", 
             TokenRefreshView.as_view(), 
             name="jwt-refresh"),
        
        # Core (me, health)
        path("", include("core.urls")),
        
        # Business apps - Standard paths
        path("inventory/", include("inventory.urls")),  # /api/v1/inventory/products/, etc
        path("quotations/", include("quotations.urls")),
        path("sales/", include("sales.urls")),
        path("accounting/", include("accounting.urls")),  # 🆕 Accounting
        path("admin/", include("admin_module.urls")),  # 🆕 Admin & RBAC
    ])),
    
    # Bulletproof aliases - in case frontend calls without /inventory/ prefix
    # This prevents 404s when OpenAPI client regenerates with wrong paths
    path("api/v1/", include("inventory.urls")),  # Alias: /api/v1/products/, /api/v1/categories/, etc
    
    # OpenAPI Schema
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/schema/swagger-ui/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/schema/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]


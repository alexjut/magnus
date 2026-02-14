from django.conf import settings
from rest_framework.routers import DefaultRouter, SimpleRouter
from inventory.urls import router as inventory_router
from quotations.urls import router as quotations_router

if settings.DEBUG:
    router = DefaultRouter()
else:
    router = SimpleRouter()

# We extend the main router registry with the app-specific routers
router.registry.extend(inventory_router.registry)
router.registry.extend(quotations_router.registry)

urlpatterns = router.urls

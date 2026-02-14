from rest_framework.routers import DefaultRouter
from .views import (
    LocationViewSet, ItemViewSet, StockLedgerViewSet, ProductViewSet,
    RawMaterialViewSet, CategoryViewSet, ColorViewSet, SizeViewSet,
    DashboardViewSet
)

router = DefaultRouter()
router.register(r'locations', LocationViewSet)
router.register(r'items', ItemViewSet)
router.register(r'products', ProductViewSet)
router.register(r'raw-materials', RawMaterialViewSet)
router.register(r'stock', StockLedgerViewSet)
router.register(r'categories', CategoryViewSet)
router.register(r'colors', ColorViewSet)
router.register(r'sizes', SizeViewSet)
router.register(r'dashboard', DashboardViewSet, basename='dashboard')

urlpatterns = router.urls

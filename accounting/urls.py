"""
URLs para módulo de contabilidad.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'chart-of-accounts', views.ChartOfAccountsViewSet, basename='chartofaccounts')
router.register(r'cost-centers', views.CostCenterViewSet, basename='costcenter')
router.register(r'policies', views.AccountingPolicyViewSet, basename='accountingpolicy')
router.register(r'third-parties', views.ThirdPartyViewSet, basename='thirdparty')
router.register(r'journal-entries', views.JournalEntryViewSet, basename='journalentry')
router.register(r'budgets', views.BudgetViewSet, basename='budget')
router.register(r'periods', views.AccountingPeriodViewSet, basename='accountingperiod')

urlpatterns = [
    path('', include(router.urls)),
]

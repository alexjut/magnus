from django.urls import path
from . import views
from . import modules_api

urlpatterns = [
    path("me/", views.me, name="me"),
    path("me/modules/", views.modules, name="me-modules"),
    path("health/", views.health, name="health"),
]

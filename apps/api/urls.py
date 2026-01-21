from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'wilayah', views.WilayahViewSet, basename='wilayah')
router.register(r'boundary', views.BoundaryViewSet, basename='boundary')
router.register(r'pulau', views.PulauViewSet, basename='pulau')

urlpatterns = [
    path('', include(router.urls)),
]
